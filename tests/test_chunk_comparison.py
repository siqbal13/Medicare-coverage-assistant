import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

import answers
import chunk_comparison


class FakeRetriever:
    def __init__(self):
        self.model = mock.Mock()
        self.sections = []

    def resolve_sections(self, passages):
        return []


class ChunkComparisonTests(unittest.TestCase):
    def setUp(self):
        self.candidate = {
            "id": "p1",
            "part": 1,
            "section_id": "20.1",
            "title": "Example",
            "pdf_page": 6,
            "source_url": "https://example.test/part1.pdf",
            "text": "Stored section text.",
            "retrieval_text": "The stored page passage.",
            "policy_status": "unknown",
            "sections": [],
        }

    def test_loads_exactly_30_user_verified_questions(self):
        records = chunk_comparison.load_questions()
        self.assertEqual(len(records), 30)
        self.assertEqual([item["question_id"] for item in records], list(range(1, 31)))
        self.assertTrue(all(item["review_status"].startswith(
            "VERIFIED — reviewed by user on 2026-12-28") for item in records))
        self.assertEqual(sum(item["expected_outcome"] == "answer" for item in records), 20)
        self.assertEqual(sum(item["expected_outcome"] == "abstain" for item in records), 10)

    def test_invalid_chunk_strategy_is_rejected_before_loading_data(self):
        with self.assertRaisesRegex(ValueError, "Unknown chunk strategy"):
            answers.LocalRetriever(chunk_strategy="other")

    def test_one_low_scoring_selected_passage_blocks_gate_but_not_no_gate_result(self):
        retriever = FakeRetriever()
        selection = {"passage_ids": ["p1"]}
        with mock.patch.object(chunk_comparison, "relevance_scores", return_value=[0.44]):
            result = chunk_comparison.evaluate_selection(
                "General question", retriever, [self.candidate], selection, None)
        self.assertEqual(result["gate"]["status"], "rejected")
        self.assertFalse(result["gate"]["passed"])
        self.assertEqual(result["gated_result"]["status"], "abstained")
        self.assertEqual(result["ungated_result"]["status"], "evidence")

    def test_passing_gate_preserves_same_evidence_in_both_outcomes(self):
        retriever = FakeRetriever()
        with mock.patch.object(chunk_comparison, "relevance_scores", return_value=[0.8]):
            result = chunk_comparison.evaluate_selection(
                "General question", retriever, [self.candidate],
                {"passage_ids": ["p1"]}, None)
        self.assertTrue(result["gate"]["passed"])
        self.assertEqual(result["gated_result"]["status"], "evidence")
        self.assertEqual(result["ungated_result"]["status"], "evidence")
        self.assertEqual(result["gated_result"]["passages"],
                         result["ungated_result"]["passages"])

    def test_invalid_selection_does_not_run_gate_or_create_no_gate_answer(self):
        retriever = FakeRetriever()
        with mock.patch.object(chunk_comparison, "relevance_scores") as score:
            result = chunk_comparison.evaluate_selection(
                "General question", retriever, [self.candidate],
                {"passage_ids": ["not-provided"]}, None)
        score.assert_not_called()
        self.assertEqual(result["gate"]["status"], "not_run")
        self.assertEqual(result["gated_result"]["status"], "abstained")
        self.assertEqual(result["ungated_result"]["status"], "abstained")

    def test_cosine_scores_match_gate_threshold_calculation(self):
        model = mock.Mock()
        model.query_embed.return_value = iter([np.array([1.0, 0.0], dtype=np.float32)])
        model.embed.return_value = iter([np.array([0.6, 0.8], dtype=np.float32)])
        score = chunk_comparison.relevance_scores(
            "question", [{"retrieval_text": "passage"}], model)
        self.assertEqual(len(score), 1)
        self.assertAlmostEqual(score[0], 0.6, places=6)

    def test_journal_persists_completed_pairs_and_refuses_low_quota(self):
        questions = chunk_comparison.load_questions()
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "run.json"
            with mock.patch.object(chunk_comparison.subprocess, "run",
                                   return_value=mock.Mock(returncode=0)):
                journal = chunk_comparison.RunJournal(
                    path, questions, remaining_free_requests=493)
                journal.update(1, "fixed_overlap",
                               {"status": "completed", "request_attempts": 1},
                               secret="never-store-this")
                with self.assertRaisesRegex(chunk_comparison.ComparisonError,
                                            "At least 60"):
                    chunk_comparison.RunJournal(
                        Path(directory) / "low-quota.json", questions,
                        remaining_free_requests=59)
            saved = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(saved["entries"]["q01:fixed_overlap"]["status"], "completed")
            self.assertNotIn("never-store-this", path.read_text(encoding="utf-8"))
            resumed = chunk_comparison.RunJournal(path, questions, resume=True)
            self.assertEqual(resumed.entry(1, "fixed_overlap")["status"], "completed")

    def test_token_usage_is_captured_when_present_and_null_when_absent(self):
        response = {"usageMetadata": {
            "promptTokenCount": 100,
            "candidatesTokenCount": 12,
            "totalTokenCount": 112,
        }}
        self.assertEqual(chunk_comparison._token_usage(response), {
            "promptTokenCount": 100,
            "candidatesTokenCount": 12,
            "totalTokenCount": 112,
            "thoughtsTokenCount": None,
            "cachedContentTokenCount": None,
        })
        self.assertIsNone(chunk_comparison._token_usage({}))

    def test_interrupted_request_is_marked_uncertain_and_never_resent(self):
        questions = chunk_comparison.load_questions()
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "run.json"
            with mock.patch.object(chunk_comparison.subprocess, "run",
                                   return_value=mock.Mock(returncode=0)):
                journal = chunk_comparison.RunJournal(
                    path, questions, remaining_free_requests=493)
                journal.update(1, "fixed_overlap", {
                    "status": "request_started", "request_attempts": 1,
                    "request_started_at_utc": "2026-12-28T12:00:00+00:00",
                }, secret="never-store-this")
                question = questions[0]
                with mock.patch.object(answers, "post_json") as request:
                    chunk_comparison._run_pair(
                        question, "fixed_overlap", None, "test-secret", journal)
                request.assert_not_called()
                self.assertEqual(journal.entry(1, "fixed_overlap")["status"],
                                 "uncertain_no_retry")

    def test_approved_retry_archives_failure_and_increases_request_cap(self):
        questions = chunk_comparison.load_questions()
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "run.json"
            with mock.patch.object(chunk_comparison.subprocess, "run",
                                   return_value=mock.Mock(returncode=0)):
                journal = chunk_comparison.RunJournal(
                    path, questions, remaining_free_requests=493)
                journal.update(2, "fixed_overlap", {
                    "status": "request_failed",
                    "request_attempts": 1,
                    "request_started_at_utc": "2026-12-28T12:00:00+00:00",
                    "response_time_seconds": 0.65,
                    "error_type": "ProviderError",
                    "error": "Backend request failed (HTTP 503).",
                }, secret="never-store-this")

                journal.authorize_retry("q02:fixed_overlap", "never-store-this")

            saved_text = path.read_text(encoding="utf-8")
            saved = json.loads(saved_text)
            entry = saved["entries"]["q02:fixed_overlap"]
            self.assertEqual(saved["max_requests"], 61)
            self.assertEqual(saved["retry_authorizations"][0]["pair_id"],
                             "q02:fixed_overlap")
            self.assertEqual(entry["status"], "pending")
            self.assertEqual(entry["request_attempts"], 1)
            self.assertEqual(entry["attempt_history"][0]["error_type"], "ProviderError")
            self.assertEqual(entry["attempt_history"][0]["http_status"], 503)
            self.assertIn("HTTP 503", entry["attempt_history"][0]["error"])
            self.assertEqual(entry["retry_delay_seconds"], 120)
            self.assertEqual(saved["retry_authorizations"][0]["wait_seconds"], 120)
            self.assertNotIn("never-store-this", saved_text)

    def test_retry_ceilings_stop_at_70_total_requests(self):
        questions = chunk_comparison.load_questions()
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "run.json"
            with mock.patch.object(chunk_comparison.subprocess, "run",
                                   return_value=mock.Mock(returncode=0)):
                journal = chunk_comparison.RunJournal(
                    path, questions, remaining_free_requests=493)
                entry = journal.entry(2, "fixed_overlap")
                for attempt in range(1, 11):
                    entry.update({
                        "status": "request_failed",
                        "request_attempts": attempt,
                        "error_type": "ProviderError",
                        "error": "Recorded failure.",
                    })
                    journal.save(secret=None)
                    journal.authorize_retry("q02:fixed_overlap", secret=None)
                self.assertEqual(journal.data["max_requests"], 70)
                entry.update({"status": "request_failed", "request_attempts": 11})
                journal.save(secret=None)
                with self.assertRaisesRegex(chunk_comparison.ComparisonError, "70"):
                    journal.authorize_retry("q02:fixed_overlap", secret=None)

    def test_http_503_is_retried_once_after_two_minutes_and_archived(self):
        questions = chunk_comparison.load_questions()
        response = {"candidates": []}
        prepared = {
            "retrieved_candidates": [self.candidate],
            "submitted_candidates": [self.candidate],
            "excluded_candidates": [],
            "retired_notice": None,
            "prompt": "selection prompt",
            "prompt_sha256": "prompt-hash",
            "prompt_utf8_bytes": 16,
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "run.json"
            with mock.patch.object(chunk_comparison.subprocess, "run",
                                   return_value=mock.Mock(returncode=0)):
                journal = chunk_comparison.RunJournal(
                    path, questions, remaining_free_requests=493)
                intervals = []
                with (
                    mock.patch.object(chunk_comparison, "prepare_pair",
                                      return_value=(prepared, None)),
                    mock.patch.object(chunk_comparison, "_rate_limit_wait",
                                      side_effect=lambda journal, interval: intervals.append(interval)),
                    mock.patch.object(answers, "post_json", side_effect=[
                        answers.ProviderError("HTTP 503", status_code=503), response
                    ]) as request,
                    mock.patch.object(chunk_comparison, "_finish_response")
                ):
                    chunk_comparison._run_pair(
                        questions[0], "fixed_overlap", mock.Mock(),
                        "test-secret", journal)

            entry = journal.entry(1, "fixed_overlap")
            self.assertEqual(request.call_count, 2)
            self.assertEqual(intervals, [60, 120])
            self.assertEqual(journal.attempts(), 2)
            self.assertEqual(journal.data["max_requests"], 61)
            self.assertEqual(entry["status"], "response_saved")
            self.assertEqual(entry["request_attempts"], 2)
            self.assertEqual(entry["attempt_history"][0]["http_status"], 503)
            self.assertEqual(journal.data["retry_authorizations"][0]["type"],
                             "automatic_http_503")

    def test_second_http_503_pauses_without_a_second_automatic_retry(self):
        questions = chunk_comparison.load_questions()
        prepared = {
            "retrieved_candidates": [self.candidate],
            "submitted_candidates": [self.candidate],
            "excluded_candidates": [],
            "retired_notice": None,
            "prompt": "selection prompt",
            "prompt_sha256": "prompt-hash",
            "prompt_utf8_bytes": 16,
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "run.json"
            with mock.patch.object(chunk_comparison.subprocess, "run",
                                   return_value=mock.Mock(returncode=0)):
                journal = chunk_comparison.RunJournal(
                    path, questions, remaining_free_requests=493)
                intervals = []
                with (
                    mock.patch.object(chunk_comparison, "prepare_pair",
                                      return_value=(prepared, None)),
                    mock.patch.object(chunk_comparison, "_rate_limit_wait",
                                      side_effect=lambda journal, interval: intervals.append(interval)),
                    mock.patch.object(answers, "post_json", side_effect=[
                        answers.ProviderError("HTTP 503", status_code=503),
                        answers.ProviderError("HTTP 503", status_code=503),
                    ]) as request,
                ):
                    with self.assertRaisesRegex(
                            chunk_comparison.ComparisonError, "approval is required"):
                        chunk_comparison._run_pair(
                            questions[0], "fixed_overlap", mock.Mock(),
                            "test-secret", journal)

            entry = journal.entry(1, "fixed_overlap")
            self.assertEqual(request.call_count, 2)
            self.assertEqual(intervals, [60, 120])
            self.assertEqual(journal.attempts(), 2)
            self.assertEqual(entry["status"], "request_failed")
            self.assertEqual(entry["request_attempts"], 2)
            self.assertEqual(entry["attempt_history"][0]["http_status"], 503)
            self.assertEqual(entry["http_status"], 503)

    def test_non_503_error_is_not_retried(self):
        questions = chunk_comparison.load_questions()
        prepared = {
            "retrieved_candidates": [self.candidate],
            "submitted_candidates": [self.candidate],
            "excluded_candidates": [],
            "retired_notice": None,
            "prompt": "selection prompt",
            "prompt_sha256": "prompt-hash",
            "prompt_utf8_bytes": 16,
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "run.json"
            with mock.patch.object(chunk_comparison.subprocess, "run",
                                   return_value=mock.Mock(returncode=0)):
                journal = chunk_comparison.RunJournal(
                    path, questions, remaining_free_requests=493)
                with (
                    mock.patch.object(chunk_comparison, "prepare_pair",
                                      return_value=(prepared, None)),
                    mock.patch.object(chunk_comparison, "_rate_limit_wait"),
                    mock.patch.object(
                        answers, "post_json",
                        side_effect=answers.ProviderError("HTTP 429", status_code=429)
                    ) as request,
                ):
                    with self.assertRaisesRegex(
                            chunk_comparison.ComparisonError, "approval is required"):
                        chunk_comparison._run_pair(
                            questions[0], "fixed_overlap", mock.Mock(),
                            "test-secret", journal)
            self.assertEqual(request.call_count, 1)
            self.assertEqual(journal.attempts(), 1)
            self.assertEqual(journal.entry(1, "fixed_overlap")["http_status"], 429)

    def test_failed_request_pauses_resume_without_an_approved_retry(self):
        questions = chunk_comparison.load_questions()
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "run.json"
            with mock.patch.object(chunk_comparison.subprocess, "run",
                                   return_value=mock.Mock(returncode=0)):
                journal = chunk_comparison.RunJournal(
                    path, questions, remaining_free_requests=493)
                journal.data["request_attempts"] = 1
                journal.update(2, "fixed_overlap", {
                    "status": "request_failed",
                    "request_attempts": 1,
                    "error_type": "ProviderError",
                    "error": "Backend request failed.",
                }, secret=None)
                with (
                    mock.patch.object(chunk_comparison, "JOURNAL_PATH", path),
                    mock.patch.object(answers, "post_json") as request,
                    self.assertRaisesRegex(
                        chunk_comparison.ComparisonError, "paused")
                ):
                    chunk_comparison.run_comparison(
                        resume=True, remaining_free_requests=493)
                request.assert_not_called()


if __name__ == "__main__":
    unittest.main()
