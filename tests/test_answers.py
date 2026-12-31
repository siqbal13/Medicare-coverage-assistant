import io
import contextlib
import copy
import json
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

import answers
import audit
import demo_report
import numpy as np
import section_catalog


class FakeRetriever:
    def __init__(self, passages, retired=None, notice=None):
        self.retired = retired
        self.notice = notice
        self.sections = []
        self.section_map = {}
        graphics = {}
        for item in passages:
            pages = [{"pdf_page": number, "text": "", "image_count": 0}
                     for number in range(1, item["pdf_page"] + 1)]
            pages[-1]["text"] = item["text"]
            section = {"id": item["section_id"], "title": item["title"],
                       "policy_status": {"value": item["policy_status"],
                                         "snapshot_answering_allowed": item["policy_status"] == "unknown",
                                         "current_policy_presentation_allowed": False},
                       "start": {"pdf_page": item["pdf_page"], "offset": 0},
                       "end_exclusive": {"pdf_page": item["pdf_page"], "offset": len(item["text"])}}
            key = (item["part"], item["section_id"])
            doc = {"source_url": item["source_url"], "sha256": "fixture-pdf"}
            self.section_map[key] = (section, pages, doc)
            self.sections.append((item["part"], section, pages, doc))
            graphics[(item["part"], item["pdf_page"])] = {"images": 0, "drawings": 0}
        self.catalog = section_catalog.SectionCatalog(self.sections, graphics)
        self.passages = [answers.candidate_for_section(
            self.catalog, (item["part"], item["section_id"]), item["id"], item["text"])
            for item in passages]

    def candidates(self, question):
        return self.passages, self.retired

    def retired_notice(self, retired):
        return self.notice

    def passages_relevant(self, question, passages):
        return True

    def resolve_sections(self, passages):
        return answers.sections_for_selection(passages, self.catalog)


class AnswerTests(unittest.TestCase):
    def setUp(self):
        self.passage = {
            "id": "p1", "part": 4, "section_id": "280.3", "title": "Mobility",
            "pdf_page": 104, "source_url": "https://example.test/part4.pdf",
            "text": "Exact source text includes the applicable policy condition.", "policy_status": "unknown",
        }

    def test_selects_only_supplied_unretired_evidence(self):
        retriever = FakeRetriever([self.passage])
        selected = answers.answer("What does the manual say?", retriever,
                                  lambda q, p: {"passage_ids": ["p1"]})
        self.assertEqual(selected["sections"][0]["pages"][0]["text"], self.passage["text"])
        for invalid in (
                {"passage_ids": ["invented"]},
                {"passage_ids": ["p1", "p1"]},
                {"passage_ids": ["p1"], "answer": "fabricated"},
                {"passage_ids": [1]},
                {"passage_ids": ["p1", "invented"]},
                {"extracts": [{"passage_id": "p1", "quote": self.passage["text"]}]},
                None):
            with self.subTest(invalid=invalid):
                result = answers.answer("What does the manual say?", retriever,
                                        lambda q, p: invalid)
                self.assertEqual(result["status"], "abstained")
                self.assertEqual(result["passages"], [])
        retired = {**self.passage, "policy_status": "retired"}
        self.assertEqual(answers.validate_passage_ids({"passage_ids": ["p1"]}, [retired])[0], [])
        self.assertEqual(answers.validate_passage_ids({"passage_ids": ["p1"]},
                                                      [self.passage, self.passage])[0], [])

    def test_validation_reports_exact_failure_without_changing_acceptance(self):
        passage = self.passage
        models = [
            {"passage_ids": []},
            {"passage_ids": ["missing"]},
            {"passage_ids": ["p1", "p1"]},
            {"passage_ids": ["p1"]},
        ]
        expected = ["empty passage_ids", "not supplied", "duplicated", "eligible"]
        for model, message in zip(models, expected):
            with self.subTest(model=model):
                chosen, reason = answers.validate_passage_ids(model, [passage])
                self.assertIn(message, reason)
                self.assertEqual(bool(chosen), message == "eligible")

    def test_irrelevant_passages_abstain(self):
        retriever = FakeRetriever([self.passage])
        retriever.passages_relevant = mock.Mock(return_value=False)
        selector = lambda q, p: {"passage_ids": ["p1"]}
        result = answers.answer("What does the manual say?", retriever, selector)
        self.assertEqual(result["status"], "abstained")
        self.assertIn("relevance", result["reason"])
        self.assertEqual(result["passages"], [])

    def test_warning_mode_keeps_valid_low_score_evidence(self):
        retriever = FakeRetriever([self.passage])
        retriever.passages_relevant = mock.Mock(return_value=False)
        result = answers.answer("What does the manual say?", retriever,
                                lambda q, p: {"passage_ids": ["p1"]},
                                warn_on_irrelevant=True)
        self.assertEqual(result["status"], "evidence")
        self.assertTrue(result["relevance_warning"])
        self.assertEqual(result["sections"][0]["pages"][0]["text"], self.passage["text"])
        retriever.passages_relevant.return_value = True
        result = answers.answer("What does the manual say?", retriever,
                                lambda q, p: {"passage_ids": ["p1"]},
                                warn_on_irrelevant=True)
        self.assertFalse(result["relevance_warning"])

    def test_warning_mode_does_not_accept_invalid_ids_or_missing_evidence(self):
        retriever = FakeRetriever([self.passage])
        with self.assertRaises(answers.ProviderError):
            answers.answer("What does the manual say?", retriever,
                           lambda q, p: {"passage_ids": ["bad"]},
                           warn_on_irrelevant=True)
        result = answers.answer("What does the manual say?", retriever,
                                lambda q, p: {"passage_ids": []},
                                warn_on_irrelevant=True)
        self.assertEqual(result["status"], "abstained")
        self.assertIn("empty passage_ids", result["reason"])
        retriever.resolve_sections = mock.Mock(
            side_effect=answers.EvidenceError("incomplete_text", "Source is incomplete."))
        result = answers.answer("What does the manual say?", retriever,
                                lambda q, p: {"passage_ids": ["p1"]},
                                warn_on_irrelevant=True)
        self.assertEqual(result["status"], "abstained")
        self.assertIn("incomplete", result["reason"])

    def test_answer_displays_complete_reviewed_section(self):
        first = "The source describes a specific policy with an applicable condition."
        second = " Other source text is not part of this selected answer."
        passage = {**self.passage, "text": first + second}
        retriever = FakeRetriever([passage])
        result = answers.answer("What does the manual say?", retriever,
                                lambda q, p: {"passage_ids": ["p1"]})
        output = answers.render("Question", result, retriever)
        self.assertIn(first, output)
        self.assertIn(second.strip(), output)
        self.assertIn("reference detection", output)

    def test_real_relevance_gate_rejects_low_similarity(self):
        retriever = answers.LocalRetriever.__new__(answers.LocalRetriever)
        retriever.model = mock.Mock()
        retriever.model.query_embed.return_value = iter([np.array([1.0, 0.0])])
        retriever.model.embed.return_value = iter([np.array([0.0, 1.0])])
        passages = [{"retrieval_text": "A complete but unrelated sentence."}]
        self.assertFalse(retriever.passages_relevant("Question", passages))

    def test_warning_mode_keeps_the_retrieval_cutoff(self):
        retriever = answers.LocalRetriever.__new__(answers.LocalRetriever)
        retriever.model = mock.Mock()
        retriever.model.query_embed.return_value = iter([np.array([1.0, 0.0])])
        retriever.vectors = np.array([[0.4, 0.0]], dtype=np.float32)
        retriever.chunks = [{"chunk_id": "low", "part": 1, "section_id": "20.1"}]
        selector = mock.Mock()
        result = answers.answer("What does the manual say?", retriever, selector,
                                warn_on_irrelevant=True)
        self.assertEqual(result["status"], "abstained")
        selector.assert_not_called()

    def test_unrelated_and_individual_eligibility_questions_do_not_call_selector(self):
        selector = mock.Mock(side_effect=AssertionError("must not call backend"))
        result = answers.answer("How do I renew a passport?", FakeRetriever([]), selector)
        self.assertEqual(result["status"], "abstained")
        self.assertIn("No sufficiently relevant", result["reason"])
        result = answers.answer("Am I eligible for a wheelchair?", FakeRetriever([self.passage]), selector)
        self.assertEqual(result["status"], "abstained")
        self.assertIn("Individual coverage", result["reason"])
        self.assertTrue(answers.individual_question("Will Medicare cover my wheelchair?"))
        self.assertTrue(answers.individual_question("Am I covered for a wheelchair?"))
        self.assertTrue(answers.individual_question("Is my wheelchair covered?"))
        self.assertFalse(answers.individual_question("How do I get coverage for acupuncture?"))
        selector.assert_not_called()

    def test_general_first_person_questions_are_not_blocked(self):
        selector = mock.Mock(return_value={"passage_ids": ["p1"]})
        result = answers.answer("What should I know about wheelchair rules?",
                                FakeRetriever([self.passage]), selector)
        self.assertEqual(result["status"], "evidence")
        selector.assert_called_once()

    def test_citations_and_ncd_280_3_flowchart(self):
        retriever = FakeRetriever([self.passage])
        result = answers.answer("What does the manual say?", retriever,
                                lambda q, p: {"passage_ids": ["p1"]})
        rendered = answers.render("Question", result, retriever)
        self.assertIn("NCD 280.3", rendered)
        self.assertIn("https://example.test/part4.pdf#page=104", rendered)
        self.assertIn(self.passage["text"], rendered)
        self.assertIn("verbatim", rendered)
        self.assertIn("ncd103c1_part4.pdf#page=106", rendered)
        self.assertIn("not for individual eligibility decisions", rendered)
        self.assertIn("not independently verified as current", rendered)

    def test_retired_section_notice_links_explicit_replacement(self):
        notice = {"part": 4, "section_id": "220.6.2", "pdf_page": 43,
                  "source_url": "https://example.test/part4.pdf",
                  "text": "This section is retired and replaced with section 220.6.17.",
                  "replacements": [{"section_id": "220.6.17"}], "referrals": []}
        retriever = FakeRetriever([], retired={"id": "220.6.2"}, notice=notice)
        retriever.sections = [(4, {"id": "220.6.17", "start": {"pdf_page": 47}},
                               [], {"source_url": "https://example.test/part4.pdf"})]
        result = answers.answer("What does the manual say?", retriever, lambda q, p: None)
        output = answers.render("Question", result, retriever)
        self.assertIn("Historical notice", output)
        self.assertIn("https://example.test/part4.pdf#page=43", output)
        self.assertIn("[NCD 220.6.17](https://example.test/part4.pdf#page=47)", output)
        self.assertIn("I don't know", output)

    def test_page_passages_are_exact_and_stay_inside_section(self):
        retriever = answers.LocalRetriever.__new__(answers.LocalRetriever)
        pages = [{"pdf_page": 1, "text": "Outside. A" + " useful source text." * 4 + " End."}]
        section = {"id": "100.1", "policy_status": {"value": "unknown"},
                   "start": {"pdf_page": 1, "offset": 9},
                   "end_exclusive": {"pdf_page": 1, "offset": len(pages[0]["text"]) - 5}}
        retriever.section_map = {(1, "100.1"): (section, pages, {"source_url": "https://example.test/1.pdf"})}
        text, _ = answers.retrieval.section_text(section, pages)
        retriever.chunks = [{"part": 1, "section_id": "100.1", "section_title": "Title",
                             "section_char_start": 0, "section_char_end": len(text)}]
        result = retriever.page_passages([0])
        self.assertEqual(result[0]["text"], text)
        self.assertIn(result[0]["text"], pages[0]["text"])
        self.assertNotIn("Outside", result[0]["text"])
        self.assertNotIn("End.", result[0]["text"])

    def acupuncture_retriever(self):
        sections, _ = answers.verified_sections()
        retriever = answers.LocalRetriever.__new__(answers.LocalRetriever)
        retriever.sections = sections
        retriever.section_map = {(part, section["id"]): (section, pages, doc)
                                 for part, section, pages, doc in sections}
        reviews = json.loads((answers.audit.ROOT / "data" / "reviewed_sections.json").read_text())["sections"]
        retriever.catalog = section_catalog.SectionCatalog(
            sections, section_catalog.snapshot_graphics(sections), reviews)
        section, pages, doc = retriever.section_map[(1, "30.3")]
        text = next(text for page, text in audit.section_page_texts(section, pages) if page == 103)
        candidate = {"id": "p3", "part": 1, "section_id": "30.3",
                     "pdf_page": 103, "text": text, "source_url": doc["source_url"],
                     "policy_status": "unknown"}
        retriever.candidates = mock.Mock(return_value=([candidate], None))
        retriever.passages_relevant = mock.Mock(return_value=True)
        return retriever, candidate

    def test_saved_legacy_response_is_rejected_then_id_is_explicitly_simulated(self):
        fixture_path = Path(__file__).parent / "fixtures" / "acupuncture-legacy-selection.json"
        fixture = json.loads(fixture_path.read_text())
        self.assertIn("not a response from the new ID-only prompt", fixture["provenance"])
        diagnostic = answers.audit.ROOT / ".cache" / "gemini-acupuncture-diagnostic.json"
        if diagnostic.exists():
            saved = json.loads(diagnostic.read_text())
            self.assertEqual(fixture["selection"], saved["parsed_model_selection"])
        legacy = fixture["selection"]
        retriever = FakeRetriever([{**self.passage, "id": "p3"}])
        chosen, reason = answers.validate_passage_ids(legacy, retriever.passages)
        self.assertEqual(chosen, [])
        self.assertIn("Invalid selection", reason)
        simulated_ids = {"passage_ids": [legacy["extracts"][0]["passage_id"]]}
        result = answers.answer("Question?", retriever, lambda q, p: simulated_ids)
        self.assertEqual(result["status"], "evidence")
        retriever, _ = self.acupuncture_retriever()
        real = answers.candidate_for_section(retriever.catalog, (1, "30.3"), "p3")
        self.assertEqual([section["section_id"] for section in real["sections"]],
                         ["30.3", "30.3.3"])
        self.assertTrue(real["sections"][1]["omissions"])

    def test_tampered_source_and_incomplete_page_abstain(self):
        for change in ("source", "image", "retired", "truncated"):
            with self.subTest(change=change):
                retriever = FakeRetriever([self.passage])
                candidate = retriever.passages[0]
                section, pages, _ = retriever.section_map[(4, "280.3")]
                if change == "source":
                    candidate["text"] += " fabricated"
                elif change == "image":
                    pages[-1]["image_count"] = 1
                elif change == "retired":
                    section["policy_status"]["value"] = "retired"
                else:
                    section["end_exclusive"]["offset"] = 1
                result = answers.answer("Acupuncture?", retriever,
                                        lambda q, p: {"passage_ids": ["p1"]})
                self.assertEqual(result["status"], "abstained")
                self.assertEqual(result["passages"], [])

    def test_source_change_after_answer_cannot_be_rendered(self):
        retriever = FakeRetriever([self.passage])
        result = answers.answer("Question?", retriever, lambda q, p: {"passage_ids": ["p1"]})
        self.assertEqual(result["status"], "evidence")
        retriever.section_map[(4, "280.3")][1][-1]["text"] += "changed"
        with self.assertRaises(answers.EvidenceError):
            answers.render("Question?", result, retriever)

    def test_explicit_replacement_is_available_but_retired_text_is_excluded(self):
        retriever = answers.LocalRetriever.__new__(answers.LocalRetriever)
        retriever.model = mock.Mock()
        retriever.model.query_embed.return_value = iter([np.array([1.0, 0.0])])
        retriever.vectors = np.array([[0.9, 0.0], [0.2, 0.0]], dtype=np.float32)
        retriever.chunks = [
            {"chunk_id": "retired", "section_id": "220.6.2", "text": "lung",
             "policy_status": {"value": "retired", "replacements": [{"section_id": "220.6.17"}]}},
            {"chunk_id": "replacement", "section_id": "220.6.17", "text": "lung",
             "policy_status": {"value": "unknown", "snapshot_answering_allowed": True}},
        ]
        retriever.page_passages = mock.Mock(return_value=[])
        _, retired = retriever.candidates("What about lung cancer?")
        self.assertEqual(retired["section_id"], "220.6.2")
        retriever.page_passages.assert_called_once_with([1])

    def test_missing_key_and_env_file_precedence(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / ".env"
            with self.assertRaises(answers.ProviderError):
                answers.load_key({}, path)
            path.write_text('GEMINI_API_KEY="test-value"\n', encoding="utf-8")
            self.assertEqual(answers.load_key({}, path), "test-value")
            self.assertEqual(answers.load_key({"GEMINI_API_KEY": "env-value"}, path), "env-value")

    def test_gemini_and_ollama_use_explicit_distinct_backends(self):
        response = {"candidates": [{"finishReason": "STOP",
                                     "content": {"parts": [{"text": '{"passage_ids": []}'}]}}]}
        with mock.patch.object(answers, "post_json", return_value=response) as post:
            self.assertEqual(answers.select_with_gemini("Question", FakeRetriever([self.passage]).passages, "test-value"),
                             {"passage_ids": []})
            self.assertEqual(post.call_args.args[0], answers.GEMINI_URL)
            self.assertEqual(post.call_args.args[2], {"x-goog-api-key": "test-value"})
            prompt = post.call_args.args[1]["contents"][0]["parts"][0]["text"]
            self.assertIn("Return only a JSON object with the array passage_ids", prompt)
        with mock.patch.object(answers, "post_json", return_value={"response": '{"passage_ids": []}'}) as post:
            self.assertEqual(answers.select_with_ollama("Question", FakeRetriever([self.passage]).passages), {"passage_ids": []})
            self.assertEqual(post.call_args.args[0], answers.OLLAMA_URL)
            self.assertTrue(post.call_args.kwargs["local"])
            self.assertEqual(post.call_args.args[1]["model"], "llama3.2:3b")

    def test_provider_errors_are_not_abstentions(self):
        blocked = {"candidates": [{"finishReason": "SAFETY"}]}
        with mock.patch.object(answers, "post_json", return_value=blocked):
            with self.assertRaises(answers.ProviderError):
                answers.select_with_gemini("Question", FakeRetriever([self.passage]).passages, "test-value")
        failure = urllib.error.HTTPError(answers.GEMINI_URL, 429, "quota", {}, io.BytesIO(b"secret"))
        with mock.patch("urllib.request.urlopen", side_effect=failure):
            with self.assertRaisesRegex(answers.ProviderError, "quota or rate limit") as raised:
                answers.post_json(answers.GEMINI_URL, {})
        self.assertEqual(raised.exception.status_code, 429)
        unavailable = urllib.error.HTTPError(
            answers.GEMINI_URL, 503, "unavailable", {}, io.BytesIO(b""))
        with mock.patch("urllib.request.urlopen", side_effect=unavailable):
            with self.assertRaisesRegex(answers.ProviderError, "HTTP 503") as raised:
                answers.post_json(answers.GEMINI_URL, {})
        self.assertEqual(raised.exception.status_code, 503)
        retriever = FakeRetriever([self.passage])
        with self.assertRaises(answers.ProviderError):
            answers.answer("Question", retriever, mock.Mock(side_effect=answers.ProviderError("quota")))

    def test_no_billing_confirmation_required_before_api_request(self):
        with mock.patch.object(answers, "post_json") as post:
            with contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit):
                    answers.main(["--demo"])
            post.assert_not_called()

    def test_demo_records_backend_failure_and_stops(self):
        retriever = FakeRetriever([self.passage])
        selector = mock.Mock(side_effect=[{"passage_ids": ["p1"]},
                                          answers.ProviderError("quota exceeded")])
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "reports").mkdir()
            reviewed_report = root / "reports" / "milestone-3.md"
            original_results = root / "reports" / "milestone-3-results.json"
            reviewed_report.write_text("reviewed", encoding="utf-8")
            original_results.write_text("original", encoding="utf-8")
            with mock.patch.object(answers.audit, "ROOT", root), \
                 mock.patch.object(answers, "load_key", return_value="test-value"), \
                 mock.patch.object(answers, "LocalRetriever", return_value=retriever), \
                 mock.patch.object(answers, "select_with_gemini", selector), \
                 contextlib.redirect_stdout(io.StringIO()):
                result = answers.main(["--demo", "--confirm-unbilled-project"])
            self.assertEqual(result, 2)
            report = (root / "reports" / "milestone-3-latest-evidence.md").read_text(encoding="utf-8")
            self.assertIn("Backend error; no answer generated", report)
            self.assertIn("Not run", report)
            self.assertEqual(selector.call_count, 2)
            self.assertEqual(reviewed_report.read_text(), "reviewed")
            self.assertEqual(original_results.read_text(), "original")

    def test_curated_demo_is_reproducible_and_requires_verified_selections(self):
        root = answers.audit.ROOT
        results = json.loads((root / "reports" / "milestone-3-results.json").read_text())
        sections, _ = answers.verified_sections()
        report = demo_report.build_report(results, sections)
        self.assertEqual(report, (root / "reports" / "milestone-3.md").read_text())
        self.assertEqual(report.count("**Answer:**"), 5)
        self.assertEqual(report.count("**I don't know.**"), 2)
        self.assertIn("manually curated", report)
        self.assertIn("not associated with pregnancy", report)
        self.assertIn("expires three years", report)
        self.assertIn("220.6.2 is retired/removed", report)
        self.assertIn("ncd103c1_part4.pdf#page=106", report)
        self.assertLess(len(report), 15000)
        tampered = copy.deepcopy(results)
        tampered["questions"][0]["result"]["passages"][0]["text"] = "invented"
        with self.assertRaises(ValueError):
            demo_report.build_report(tampered, sections)


if __name__ == "__main__":
    unittest.main()
