#!/usr/bin/env python3
"""Run a resumable fixed-overlap vs section-aware Gemini comparison."""

import argparse
import hashlib
import json
import os
import re
import subprocess
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

import answers
import audit
import retrieval
import section_catalog

STRATEGIES = ("fixed_overlap", "section_aware")
MAX_REQUESTS = 60
MAX_TOTAL_REQUESTS = 70
MIN_REQUEST_INTERVAL_SECONDS = 60
HTTP_503_RETRY_WAIT_SECONDS = 120
JOURNAL_DIR = audit.ROOT / ".cache" / "gemini-chunk-comparison"
JOURNAL_PATH = JOURNAL_DIR / "run.json"
EVALUATION_PATH = audit.ROOT / "reports" / "evaluation-set-draft.md"


class ComparisonError(Exception):
    """A comparison cannot safely continue."""


def _utc_now():
    return datetime.now(timezone.utc).isoformat()


def load_questions(path=EVALUATION_PATH):
    text = Path(path).read_text(encoding="utf-8")
    answer_heading = re.search(r"(?m)^## Answerable questions\b", text)
    refusal_heading = re.search(r"(?m)^## Proposed refusals\b", text)
    if not answer_heading or not refusal_heading or answer_heading.start() >= refusal_heading.start():
        raise ComparisonError("Evaluation set must have answerable and refusal groups.")
    records = []
    headings = list(re.finditer(r"(?m)^### (\d+)\. (.+)$", text))
    for index, match in enumerate(headings):
        number = int(match.group(1))
        end = headings[index + 1].start() if index + 1 < len(headings) else len(text)
        block = text[match.start():end]
        question = re.search(r"(?m)^\*\*Question:\*\* (.+)$", block)
        status = re.search(r"(?m)^\*\*Status:\*\* (.+)$", block)
        section = re.search(r"(?m)^\*\*Section:\*\* (.+)$", block)
        if not question or not status or not status.group(1).startswith(
                "VERIFIED — reviewed by user on 2026-12-28"):
            raise ComparisonError(f"Question {number} is missing the required verified review label.")
        expected = "answer" if match.start() < refusal_heading.start() else "abstain"
        section_ids = (re.findall(r"\bNCD\s+(\d+(?:\.\d+)*)", section.group(1))
                       if section else [])
        records.append({
            "question_id": number,
            "title": match.group(2),
            "question": question.group(1),
            "expected_outcome": expected,
            "expected_sections": section_ids,
            "review_status": status.group(1),
        })
    if [record["question_id"] for record in records] != list(range(1, 31)):
        raise ComparisonError("The evaluation set must contain questions 1 through 30 exactly once.")
    if sum(record["expected_outcome"] == "answer" for record in records) != 20:
        raise ComparisonError("The evaluation set must contain 20 answer cases.")
    if sum(record["expected_outcome"] == "abstain" for record in records) != 10:
        raise ComparisonError("The evaluation set must contain 10 proposed refusals.")
    return records


def pair_id(question_id, strategy):
    if strategy not in STRATEGIES:
        raise ValueError(f"Unknown strategy: {strategy}")
    return f"q{question_id:02d}:{strategy}"


def citation_links(markdown):
    return [{"text": label, "url": url}
            for label, url in re.findall(r"\[([^\]]+)\]\(([^)]+)\)", markdown)]


def _evidence_result(passages, sections, retired_notice):
    return {"status": "evidence", "reason": None, "passages": passages,
            "sections": sections, "retired_notice": retired_notice}


def _abstention_result(reason, retired_notice):
    return {"status": "abstained", "reason": reason, "passages": [],
            "retired_notice": retired_notice}


def relevance_scores(question, passages, model):
    """Return the same cosine scores used by LocalRetriever.passages_relevant."""
    if not passages:
        return []
    query = np.asarray(next(iter(model.query_embed(question))), dtype=np.float32)
    vectors = np.asarray(list(model.embed([item["retrieval_text"] for item in passages])),
                         dtype=np.float32)
    if query.ndim != 1 or vectors.ndim != 2 or vectors.shape != (len(passages), len(query)):
        raise ValueError("Invalid answer relevance embedding dimensions")
    query_norm = np.linalg.norm(query)
    norms = np.linalg.norm(vectors, axis=1)
    if (query_norm == 0 or np.any(norms == 0)
            or not np.isfinite(query).all() or not np.isfinite(vectors).all()):
        raise ValueError("Invalid answer relevance embeddings")
    return (vectors @ query / (norms * query_norm)).astype(float).tolist()


def evaluate_selection(question, retriever, candidates, selection, retired_notice):
    """Apply validation and gate once, then prepare both counterfactual outcomes."""
    chosen, validation_reason = answers.validate_passage_ids(selection, candidates)
    result = {
        "selection": selection,
        "validation_reason": validation_reason,
        "selected_passages": chosen,
        "selected_ids": [item["id"] for item in chosen],
        "gate": {"threshold": answers.MIN_SCORE, "status": "not_run",
                 "scores": [], "passed": False},
        "gated_result": None,
        "ungated_result": None,
    }
    if not chosen:
        abstention = _abstention_result(validation_reason, retired_notice)
        result["gated_result"] = abstention
        result["ungated_result"] = abstention
        return result

    scores = relevance_scores(question, chosen, retriever.model)
    passed = all(score >= answers.MIN_SCORE for score in scores)
    result["gate"] = {
        "threshold": answers.MIN_SCORE,
        "status": "passed" if passed else "rejected",
        "scores": [{"passage_id": passage["id"], "score": score}
                   for passage, score in zip(chosen, scores)],
        "passed": passed,
    }
    try:
        sections = retriever.resolve_sections(chosen)
    except answers.EvidenceError as error:
        abstention = _abstention_result(str(error), retired_notice)
        result["gated_result"] = abstention
        result["ungated_result"] = abstention
        result["post_selection_blocker"] = str(error)
        return result
    missing = answers.missing_material_required(question, sections)
    if missing:
        abstention = _abstention_result(missing, retired_notice)
        result["gated_result"] = abstention
        result["ungated_result"] = abstention
        result["post_selection_blocker"] = missing
        return result

    evidence = _evidence_result(chosen, sections, retired_notice)
    result["ungated_result"] = evidence
    result["gated_result"] = (
        evidence if passed else
        _abstention_result("Selected text did not meet the local relevance threshold.",
                           retired_notice))
    return result


class RunJournal:
    def __init__(self, path, questions, resume=False, remaining_free_requests=None):
        self.path = Path(path)
        self.questions = questions
        self.question_hash = hashlib.sha256(json.dumps(
            questions, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
        if self.path.exists():
            if not resume:
                raise ComparisonError("Comparison journal already exists; use --resume.")
            self.data = json.loads(self.path.read_text(encoding="utf-8"))
            expected = {
                "question_set_sha256": self.question_hash,
                "model": answers.GEMINI_MODEL,
                "embedding_model": retrieval.MODEL,
                "embedding_revision": retrieval.MODEL_REVISION,
                "threshold": answers.MIN_SCORE,
                "strategies": list(STRATEGIES),
            }
            if any(self.data.get(key) != value for key, value in expected.items()):
                raise ComparisonError("Existing journal does not match this comparison configuration.")
        else:
            if resume:
                raise ComparisonError("No comparison journal exists to resume.")
            if remaining_free_requests is None or remaining_free_requests < MAX_REQUESTS:
                raise ComparisonError("At least 60 currently available free-tier requests must be confirmed.")
            entries = {}
            for question in questions:
                for strategy in STRATEGIES:
                    key = pair_id(question["question_id"], strategy)
                    entries[key] = {
                        "question_id": question["question_id"],
                        "question": question["question"],
                        "expected_outcome": question["expected_outcome"],
                        "expected_sections": question["expected_sections"],
                        "strategy": strategy,
                        "status": "pending",
                        "request_attempts": 0,
                    }
            self.data = {
                "schema_version": 1,
                "created_at_utc": _utc_now(),
                "question_set_sha256": self.question_hash,
                "model": answers.GEMINI_MODEL,
                "embedding_model": retrieval.MODEL,
                "embedding_revision": retrieval.MODEL_REVISION,
                "threshold": answers.MIN_SCORE,
                "strategies": list(STRATEGIES),
                "max_requests": MAX_REQUESTS,
                "retry_authorizations": [],
                "minimum_request_interval_seconds": MIN_REQUEST_INTERVAL_SECONDS,
                "user_reported_remaining_free_requests": remaining_free_requests,
                "request_attempts": 0,
                "entries": entries,
            }
            self.save(secret=None)

    def save(self, secret):
        serialized = json.dumps(self.data, ensure_ascii=False, indent=2) + "\n"
        if secret and secret in serialized:
            raise ComparisonError("Secret detected in comparison journal; refusing to persist.")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        ignored = subprocess.run(
            ["git", "check-ignore", "-q", str(self.path)],
            cwd=audit.ROOT, check=False)
        if ignored.returncode != 0:
            raise ComparisonError("Comparison journal path is not Git-ignored.")
        descriptor, temporary = tempfile.mkstemp(prefix=".run-", suffix=".tmp",
                                                   dir=str(self.path.parent))
        try:
            with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
                handle.write(serialized)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary, self.path)
        finally:
            if os.path.exists(temporary):
                os.unlink(temporary)

    def entry(self, question_id, strategy):
        return self.data["entries"][pair_id(question_id, strategy)]

    def update(self, question_id, strategy, changes, secret):
        self.entry(question_id, strategy).update(changes)
        self.save(secret)

    def authorize_retry(self, key, secret, authorization_type="user_approved",
                        wait_seconds=None):
        entries = self.data["entries"]
        if key not in entries:
            raise ComparisonError("Retry authorization must name a pair in this journal.")
        entry = entries[key]
        if entry.get("status") != "request_failed":
            raise ComparisonError("Only a recorded failed request can be retried.")
        authorizations = self.data.setdefault("retry_authorizations", [])
        current_cap = self.data.get("max_requests")
        if (current_cap != MAX_REQUESTS + len(authorizations)
                or current_cap >= MAX_TOTAL_REQUESTS):
            raise ComparisonError("The approved retry limit of 70 total requests is reached.")

        attempt = entry.get("request_attempts", 0)
        if attempt < 1:
            raise ComparisonError("Failed request has no recorded attempt to preserve.")
        http_status = entry.get("http_status")
        if http_status is None:
            match = re.search(r"\bHTTP (\d{3})\b", str(entry.get("error", "")))
            http_status = int(match.group(1)) if match else None
        if wait_seconds is None:
            wait_seconds = (HTTP_503_RETRY_WAIT_SECONDS if http_status == 503
                            else MIN_REQUEST_INTERVAL_SECONDS)
        if wait_seconds not in (MIN_REQUEST_INTERVAL_SECONDS,
                                HTTP_503_RETRY_WAIT_SECONDS):
            raise ComparisonError("Retry delay must preserve the configured pacing.")
        entry.setdefault("attempt_history", []).append({
            "attempt": attempt,
            "status": "request_failed",
            "request_started_at_utc": entry.get("request_started_at_utc"),
            "response_time_seconds": entry.get("response_time_seconds"),
            "http_status": http_status,
            "error_type": entry.get("error_type"),
            "error": entry.get("error"),
        })
        authorization = {
            "pair_id": key,
            "type": authorization_type,
            "authorized_at_utc": _utc_now(),
            "retry_of_attempt": attempt,
            "cap_before": current_cap,
            "cap_after": current_cap + 1,
            "wait_seconds": wait_seconds,
        }
        authorizations.append(authorization)
        self.data["max_requests"] = current_cap + 1
        entry["status"] = "pending"
        entry["retry_delay_seconds"] = wait_seconds
        for field in ("error_type", "error", "response_time_seconds",
                      "http_status", "raw_response", "model_response_error",
                      "token_counts"):
            entry.pop(field, None)
        self.save(secret)

    def attempts(self):
        return self.data["request_attempts"]


def _safe_candidates(candidates, retriever):
    output = []
    scores = getattr(retriever, "last_candidate_scores", {})
    for item in candidates:
        record = dict(item)
        record["retrieval_chunk_score"] = scores.get((item["part"], item["section_id"]))
        output.append(record)
    return output


def _parse_model_selection(response):
    try:
        candidate = response["candidates"][0]
        finish_reason = candidate.get("finishReason")
        if finish_reason not in (None, "STOP"):
            return None, None, f"Gemini did not complete the request ({finish_reason})."
        text = candidate["content"]["parts"][0]["text"]
    except (KeyError, IndexError, TypeError):
        return None, None, "Gemini returned no usable candidate."
    try:
        return json.loads(text), text, None
    except (TypeError, ValueError):
        return None, text, "Gemini returned invalid JSON."


def _token_usage(response):
    usage = response.get("usageMetadata")
    if not isinstance(usage, dict):
        return None
    return {
        "promptTokenCount": usage.get("promptTokenCount"),
        "candidatesTokenCount": usage.get("candidatesTokenCount"),
        "totalTokenCount": usage.get("totalTokenCount"),
        "thoughtsTokenCount": usage.get("thoughtsTokenCount"),
        "cachedContentTokenCount": usage.get("cachedContentTokenCount"),
    }


def _render_outcomes(question, evaluation, retriever):
    output = {}
    for mode in ("gated_result", "ungated_result"):
        markdown = answers.render(question, evaluation[mode], retriever)
        output[mode] = {
            "status": evaluation[mode]["status"],
            "reason": evaluation[mode]["reason"],
            "markdown": markdown,
            "citations": citation_links(markdown),
        }
    return output


def _local_abstention(question, retriever, reason, retired_notice):
    result = _abstention_result(reason, retired_notice)
    rendered = answers.render(question, result, retriever)
    return {
        "status": "completed_no_request",
        "request_attempts": 0,
        "gate": {"threshold": answers.MIN_SCORE, "status": "not_run",
                 "scores": [], "passed": False},
        "selected_ids_before_gate": None,
        "validation_reason": None,
        "final_with_gate": {"status": "abstained", "reason": reason,
                            "markdown": rendered, "citations": citation_links(rendered)},
        "final_without_gate": {"status": "abstained", "reason": reason,
                               "markdown": rendered, "citations": citation_links(rendered)},
    }


def prepare_pair(question, retriever):
    text = question["question"]
    if answers.individual_question(text):
        return None, _local_abstention(
            text, retriever, "Individual coverage or eligibility decisions are outside scope.", None)
    candidates, retired = retriever.candidates(text)
    notice = retriever.retired_notice(retired)
    retrieved = _safe_candidates(candidates, retriever)
    if not candidates:
        reason = getattr(retriever, "candidate_failure", None) or (
            "No sufficiently relevant snapshot passage was found.")
        return None, {
            "retrieved_candidates": retrieved,
            "retired_notice": notice,
        } | _local_abstention(text, retriever, reason, notice)
    blocked = [answers.missing_material_required(text, passage["sections"])
               for passage in candidates]
    excluded = [{"id": passage["id"], "reason": reason}
                for passage, reason in zip(candidates, blocked) if reason]
    submitted = [passage for passage, reason in zip(candidates, blocked) if reason is None]
    if not submitted:
        reason = next((item["reason"] for item in excluded), "Required source material is unavailable.")
        return None, {
            "retrieved_candidates": retrieved,
            "excluded_candidates": excluded,
            "retired_notice": notice,
        } | _local_abstention(text, retriever, reason, notice)
    prompt = answers.selector_prompt(text, submitted)
    if len(prompt.encode("utf-8")) > getattr(
            retriever, "context_limit", section_catalog.MAX_CONTEXT_BYTES):
        reason = "Complete source sections exceed the context limit."
        return None, {
            "retrieved_candidates": retrieved,
            "submitted_candidates": submitted,
            "excluded_candidates": excluded,
            "retired_notice": notice,
        } | _local_abstention(text, retriever, reason, notice)
    return {
        "retrieved_candidates": retrieved,
        "submitted_candidates": submitted,
        "excluded_candidates": excluded,
        "retired_notice": notice,
        "prompt": prompt,
        "prompt_sha256": hashlib.sha256(prompt.encode("utf-8")).hexdigest(),
        "prompt_utf8_bytes": len(prompt.encode("utf-8")),
    }, None


def _rate_limit_wait(journal, minimum_interval_seconds=MIN_REQUEST_INTERVAL_SECONDS):
    start_times = [
        entry["request_started_at_utc"]
        for entry in journal.data["entries"].values()
        if entry.get("request_started_at_utc")
    ]
    if not start_times:
        return
    most_recent = max(datetime.fromisoformat(value).timestamp() for value in start_times)
    remaining = minimum_interval_seconds - (time.time() - most_recent)
    if remaining > 0:
        time.sleep(remaining)


def _gemini_payload(prompt):
    return {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0,
            "maxOutputTokens": 4096,
            "responseFormat": {
                "text": {"mimeType": "APPLICATION_JSON", "schema": answers.SCHEMA},
            },
        },
    }


def _run_pair(question, strategy, retriever, key, journal):
    qid = question["question_id"]
    existing = journal.entry(qid, strategy)
    if existing["status"] in {"completed", "completed_no_request", "request_failed",
                              "uncertain_no_retry"}:
        return
    if existing["status"] == "request_started":
        journal.update(qid, strategy, {
            "status": "uncertain_no_retry",
            "error": "A prior attempt started but its response was not durably recorded; not retried.",
        }, key)
        return
    if existing["status"] == "response_saved":
        prepared = existing["prepared"]
        response = existing["raw_response"]
        response_time = existing["response_time_seconds"]
        _finish_response(question, strategy, retriever, prepared, response,
                         response_time, journal, key)
        return

    prepared, local_result = prepare_pair(question, retriever)
    if local_result is not None:
        journal.update(qid, strategy, {
            "status": "completed_no_request",
            "request_attempts": 0,
            **local_result,
        }, key)
        return

    allow_503_retry = not existing.get("attempt_history") and not existing.get(
        "request_attempts", 0)
    while True:
        attempt_count = journal.attempts()
        request_limit = journal.data["max_requests"]
        if attempt_count >= request_limit:
            raise ComparisonError(f"The {request_limit}-request ceiling has been reached.")
        _rate_limit_wait(
            journal, existing.get("retry_delay_seconds", MIN_REQUEST_INTERVAL_SECONDS))
        started_at = _utc_now()
        journal.data["request_attempts"] += 1
        pair_attempt = existing.get("request_attempts", 0) + 1
        journal.update(qid, strategy, {
            "status": "request_started",
            "request_attempts": pair_attempt,
            "request_started_at_utc": started_at,
            "retrieved_candidates": prepared["retrieved_candidates"],
            "submitted_candidates": prepared["submitted_candidates"],
            "excluded_candidates": prepared["excluded_candidates"],
            "selector_prompt": prepared["prompt"],
            "selector_prompt_sha256": prepared["prompt_sha256"],
            "selector_prompt_utf8_bytes": prepared["prompt_utf8_bytes"],
        }, key)
        start = time.perf_counter()
        try:
            response = answers.post_json(
                answers.GEMINI_URL, _gemini_payload(prepared["prompt"]),
                {"x-goog-api-key": key})
        except Exception as error:
            message = str(error).replace(key, "[REDACTED]") if key else ""
            if len(message) > 500:
                message = message[:500]
            http_status = getattr(error, "status_code", None)
            journal.update(qid, strategy, {
                "status": "request_failed",
                "http_status": http_status,
                "error_type": type(error).__name__,
                "error": message or "Request did not return a response.",
                "response_time_seconds": time.perf_counter() - start,
            }, key)
            if http_status == 503 and allow_503_retry:
                allow_503_retry = False
                journal.authorize_retry(
                    pair_id(qid, strategy), key,
                    authorization_type="automatic_http_503",
                    wait_seconds=HTTP_503_RETRY_WAIT_SECONDS)
                existing = journal.entry(qid, strategy)
                continue
            raise ComparisonError(
                f"Stopped after a failed request for Q{qid} {strategy}; "
                "approval is required before another attempt.") from None
        response_time = time.perf_counter() - start
        journal.update(qid, strategy, {
            "status": "response_saved",
            "http_status": 200,
            "response_time_seconds": response_time,
            "token_counts": _token_usage(response),
            "raw_response": response,
            "prepared": prepared,
        }, key)
        _finish_response(question, strategy, retriever, prepared, response,
                         response_time, journal, key)
        return


def _finish_response(question, strategy, retriever, prepared, response,
                     response_time, journal, key):
    qid = question["question_id"]
    selection, selection_text, model_error = _parse_model_selection(response)
    evaluation = evaluate_selection(
        question["question"], retriever, prepared["submitted_candidates"],
        selection, prepared["retired_notice"])
    if model_error:
        evaluation = evaluate_selection(
            question["question"], retriever, prepared["submitted_candidates"],
            None, prepared["retired_notice"])
        evaluation["model_response_error"] = model_error
    rendered = _render_outcomes(question["question"], evaluation, retriever)
    result = {
        "status": "completed",
        "request_attempts": journal.entry(qid, strategy).get("request_attempts", 1),
        "http_status": 200,
        "response_time_seconds": response_time,
        "token_counts": _token_usage(response),
        "retrieved_candidates": prepared["retrieved_candidates"],
        "submitted_candidates": prepared["submitted_candidates"],
        "excluded_candidates": prepared["excluded_candidates"],
        "retired_notice": prepared["retired_notice"],
        "selector_prompt_sha256": prepared["prompt_sha256"],
        "selector_prompt_utf8_bytes": prepared["prompt_utf8_bytes"],
        "raw_response": response,
        "model_selection_text_before_gate": selection_text,
        "selected_ids_before_gate": evaluation["selected_ids"],
        "validation_reason": evaluation["validation_reason"],
        "model_response_error": model_error,
        "gate": evaluation["gate"],
        "selected_sections": evaluation["ungated_result"].get("sections", []),
        "final_with_gate": rendered["gated_result"],
        "final_without_gate": rendered["ungated_result"],
    }
    journal.update(qid, strategy, result, key)


def run_comparison(resume=False, remaining_free_requests=None,
                   retry_failed_pair=None):
    questions = load_questions()
    journal = RunJournal(JOURNAL_PATH, questions, resume=resume,
                         remaining_free_requests=remaining_free_requests)
    request_limit = journal.data.get("max_requests")
    authorizations = journal.data.get("retry_authorizations", [])
    if (not isinstance(request_limit, int)
            or request_limit != MAX_REQUESTS + len(authorizations)
            or request_limit > MAX_TOTAL_REQUESTS):
        raise ComparisonError("Journal has an invalid request limit or retry history.")
    if journal.attempts() > request_limit:
        raise ComparisonError("Journal exceeds its approved request ceiling.")
    failed_pairs = [
        key for key, entry in journal.data["entries"].items()
        if entry.get("status") == "request_failed"
    ]
    key = None
    if retry_failed_pair:
        if failed_pairs != [retry_failed_pair]:
            raise ComparisonError(
                "Retry approval must name the only currently failed pair in the journal.")
        key = answers.load_key()
        journal.authorize_retry(retry_failed_pair, key)
    elif failed_pairs:
        raise ComparisonError(
            "A prior request failed. The run is paused; obtain user approval before continuing.")
    if resume:
        for entry in journal.data["entries"].values():
            if entry["status"] == "request_started":
                entry.update({
                    "status": "uncertain_no_retry",
                    "error": "Attempt was in flight at interruption; not retried.",
                })
        journal.save(secret=None)
    pending = [
        (question, strategy)
        for question in questions for strategy in STRATEGIES
        if journal.entry(question["question_id"], strategy)["status"]
        not in {"completed", "completed_no_request", "request_failed", "uncertain_no_retry"}
    ]
    if not pending:
        return journal.path
    pending_requests = sum(
        journal.entry(question["question_id"], strategy)["status"] == "pending"
        for question, strategy in pending)
    if pending_requests and (
            remaining_free_requests is None or remaining_free_requests < pending_requests):
        raise ComparisonError(
            f"Current free-tier capacity for at least {pending_requests} pending requests "
            "must be confirmed before resuming.")
    if pending_requests and key is None:
        key = answers.load_key()
    retrievers = {}
    for strategy in STRATEGIES:
        if any(s == strategy for _, s in pending) or any(
                entry.get("status") == "response_saved" and entry["strategy"] == strategy
                for entry in journal.data["entries"].values()):
            retrievers[strategy] = answers.LocalRetriever(chunk_strategy=strategy)
    for question, strategy in pending:
        _run_pair(question, strategy, retrievers[strategy], key, journal)
        entry = journal.entry(question["question_id"], strategy)
        print(f"Q{question['question_id']:02d} {strategy}: {entry['status']} "
              f"(requests attempted: {journal.attempts()}/"
              f"{journal.data['max_requests']})", flush=True)
    return journal.path


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--resume", action="store_true",
                      help="resume the existing journal without repeating completed pairs")
    mode.add_argument("--start", action="store_true",
                      help="create a new journal and start the approved comparison")
    parser.add_argument("--remaining-free-requests", type=int,
                        help="user-confirmed current remaining Gemini free-tier request quota; required before requests")
    parser.add_argument("--retry-failed", metavar="PAIR_ID",
                        help="retry one user-authorized failed pair (adds one request to the 60-request cap, up to 70)")
    args = parser.parse_args(argv)
    if not args.resume and not args.start:
        parser.error("Choose --start or --resume.")
    try:
        path = run_comparison(
            resume=args.resume,
            remaining_free_requests=args.remaining_free_requests,
            retry_failed_pair=args.retry_failed)
    except (ComparisonError, answers.ProviderError, ValueError) as error:
        parser.exit(1, f"Comparison stopped safely: {str(error)}\n")
    print(f"Comparison journal: {path}")


if __name__ == "__main__":
    main()
