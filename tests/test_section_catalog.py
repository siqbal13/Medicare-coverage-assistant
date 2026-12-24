import copy
import hashlib
import json
import unittest
from unittest import mock

import answers
import audit
import qualification_report
import section_catalog


def catalog_for(specifications):
    records = []
    graphics = {}
    for spec in specifications:
        part = spec["part"]
        texts = spec["pages"]
        images = spec.get("images", {})
        drawings = spec.get("drawings", {})
        pages = [{"pdf_page": index, "text": text, "image_count": images.get(index, 0)}
                 for index, text in enumerate(texts, 1)]
        for page in pages:
            graphics[(part, page["pdf_page"])] = {
                "images": page["image_count"], "drawings": drawings.get(page["pdf_page"], 0)}
        status = spec.get("status", "unknown")
        section = {"id": spec["id"], "title": spec["id"],
                   "start": {"pdf_page": 1, "offset": 0},
                   "end_exclusive": {"pdf_page": len(pages), "offset": len(texts[-1])},
                   "policy_status": {"value": status,
                                     "snapshot_answering_allowed": status == "unknown",
                                     "current_policy_presentation_allowed": False,
                                     "replacements": []}}
        document = {"source_url": f"https://example.test/part{part}.pdf", "sha256": "fixture"}
        records.append((part, section, pages, document))
    return section_catalog.SectionCatalog(records, graphics)


class SectionCatalogTests(unittest.TestCase):
    def test_full_recursive_sections_and_pages_are_sent_and_rendered(self):
        catalog = catalog_for([
            {"part": 1, "id": "30.3",
             "pages": ["30.3 - Acupuncture\nSee section 30.3.3 for criteria.\n"]},
            {"part": 2, "id": "30.3.3",
             "pages": ["30.3.3 - Criteria\nFirst condition.\n", "Second condition. See NCD 40.1.\n"]},
            {"part": 3, "id": "40.1",
             "pages": ["40.1 - More criteria\nThird condition. See section 30.3.\n"]},
        ])
        candidate = answers.candidate_for_section(catalog, (1, "30.3"), "p1")
        prompt = answers.selector_prompt("Question", [candidate])
        for section in candidate["sections"]:
            for page in section["pages"]:
                self.assertIn(page["text"].replace("\n", "\\n"), prompt)
        self.assertEqual([item["section_id"] for item in candidate["sections"]],
                         ["30.3", "30.3.3", "40.1"])
        self.assertEqual([page["pdf_page"] for page in candidate["sections"][1]["pages"]], [1, 2])
        self.assertEqual(answers.sections_for_selection([candidate], catalog), candidate["sections"])
        self.assertNotIn("preceding_page_context", prompt)

    def test_reference_lists_and_trailing_punctuation_are_resolved(self):
        catalog = catalog_for([
            {"part": 1, "id": "10", "pages": ["See sections 20.1, 30.2 and 40.3."]},
            {"part": 2, "id": "20.1", "pages": ["A."]},
            {"part": 3, "id": "30.2", "pages": ["B."]},
            {"part": 4, "id": "40.3", "pages": ["C."]},
        ])
        self.assertEqual([s["section_id"] for s in catalog.resolve([(1, "10")])],
                         ["10", "20.1", "30.2", "40.3"])

    def test_missing_ambiguous_retired_and_external_references_are_flagged(self):
        cases = [
            ([], "missing or ambiguous"),
            ([{"part": 2, "id": "20.1", "pages": ["Target"], "status": "retired"}],
             "marked retired or removed"),
            ([{"part": 2, "id": "20.1", "pages": ["Target"]},
              {"part": 3, "id": "20.1", "pages": ["Duplicate"]}],
             "missing or ambiguous"),
        ]
        for extra, message in cases:
            with self.subTest(message=message):
                catalog = catalog_for([{"part": 1, "id": "10", "pages": ["See section 20.1."]}]
                                      + extra)
                result = catalog.resolve([(1, "10")])
                self.assertEqual(len(result), 1)
                self.assertIn(message, " ".join(result[0]["omissions"]))
        for text in [
                "See 42 CFR section 10.1.",
                "See CFR section 10.1.",
                "Subject to applicable state regulations.",
                "Refer to the applicable CMS website for criteria.",
                "Conditions are described in the durable medical equipment policy."]:
            catalog = catalog_for([{"part": 1, "id": "10", "pages": [text]}])
            with self.subTest(text=text):
                result = catalog.resolve([(1, "10")])
                self.assertTrue(result[0]["omissions"])
                self.assertEqual(result[0]["pages"][0]["text"], text)
        with self.assertRaises(section_catalog.EvidenceError):
            catalog_for([{"part": 1, "id": "10",
                          "pages": ["See sections 20.1 through 20.5."]}]).resolve([(1, "10")])

    def test_nontext_and_incomplete_pages_are_flagged(self):
        for additions in ({"images": {2: 1}}, {"drawings": {2: 1}}, {}):
            pages = ["First page.", "Second page."] if additions else ["First page.", " \n"]
            catalog = catalog_for([{"part": 1, "id": "10", "pages": pages, **additions}])
            with self.subTest(additions=additions):
                result = catalog.resolve([(1, "10")])
                self.assertTrue(result[0]["pages"][1]["omissions"])
                self.assertEqual(result[0]["pages"][1]["text"], pages[1])
        catalog = catalog_for([{"part": 1, "id": "10", "pages": [" \n"]}])
        with self.assertRaises(section_catalog.EvidenceError):
            catalog.resolve([(1, "10")])

    def test_graphics_exception_requires_matching_explicit_visual_review(self):
        catalog = catalog_for([{"part": 1, "id": "10", "pages": ["Source text."],
                                "drawings": {1: 1}}])
        section, pages, document = catalog.sections[0][1:]
        fragments = list(audit.section_page_texts(section, pages))
        digest = hashlib.sha256(json.dumps(fragments, ensure_ascii=False,
                                            separators=(",", ":")).encode()).hexdigest()
        catalog.reviews[(1, "10")] = {"pdf_sha256": document["sha256"],
                                       "page_fragments_sha256": digest, "pdf_pages": [1]}
        self.assertEqual(catalog.resolve([(1, "10")])[0]["pages"][0]["text"], "Source text.")
        catalog.reviews[(1, "10")]["pdf_sha256"] = "different"
        self.assertTrue(catalog.resolve([(1, "10")])[0]["pages"][0]["omissions"])

    def test_actual_decorations_and_table_geometry(self):
        sections, _ = answers.verified_sections()
        reviews = json.loads((audit.ROOT / "data" / "reviewed_sections.json").read_text())["sections"]
        catalog = section_catalog.SectionCatalog(
            sections, section_catalog.snapshot_graphics(sections), reviews)
        foot, _ = catalog.source((1, "70.2.1"))
        self.assertTrue(foot["omissions"])
        self.assertFalse(any(page.get("omissions") for page in foot["pages"]))
        pet, _ = catalog.source((4, "220.6.17"))
        tables = {page["pdf_page"]: page["tables"][0] for page in pet["pages"]
                  if page.get("tables")}
        self.assertEqual(set(tables), {48, 49})
        self.assertEqual(tables[49]["continued_from_pdf_page"], 48)
        self.assertIn(["Non-small cell lung", "Cover", "Cover"], tables[49]["rows"])
        self.assertEqual(pet["historical_references"][0]["status"], "retired")
        mobility, _ = catalog.source((4, "280.3"))
        self.assertTrue(next(page for page in mobility["pages"]
                             if page["pdf_page"] == 106)["flowchart_only"])

    def test_unsatisfied_external_or_graphic_question_abstains_before_selector(self):
        catalog = catalog_for([{"part": 1, "id": "10",
                                "pages": ["Supervision is required under 42 CFR section 410.26."],
                                "images": {1: 1}}])
        candidate = answers.candidate_for_section(catalog, (1, "10"), "p1")
        retriever = mock.Mock()
        retriever.candidates.return_value = ([candidate], None)
        retriever.retired_notice.return_value = None
        selector = mock.Mock()
        for question in ("What does 42 CFR require?", "What does the image show?",
                         "What level of supervision is required?"):
            result = answers.answer(question, retriever, selector)
            self.assertEqual(result["status"], "abstained")
        selector.assert_not_called()
        self.assertIsNone(answers.missing_material_required(
            "What does the manual say about supervision?", candidate["sections"]))

    def test_flagged_source_can_be_selected_with_visible_warning(self):
        catalog = catalog_for([{"part": 1, "id": "10",
                                "pages": ["Written text cites 42 CFR section 410.26."],
                                "images": {1: 1}}])
        candidate = answers.candidate_for_section(catalog, (1, "10"), "p1")
        retriever = mock.Mock()
        retriever.candidates.return_value = ([candidate], None)
        retriever.passages_relevant.return_value = True
        retriever.retired_notice.return_value = None
        retriever.resolve_sections.side_effect = lambda selected: answers.sections_for_selection(
            selected, catalog)
        result = answers.answer("What does the manual say?", retriever,
                                lambda question, passages: {"passage_ids": ["p1"]})
        self.assertEqual(result["status"], "evidence")
        output = answers.render("What does the manual say?", result, retriever)
        self.assertIn("External statutes", output)
        self.assertIn("image or unclassified graphic", output)
        self.assertIn("https://example.test/part1.pdf#page=1", output)
        self.assertIn("Written text cites 42 CFR section 410.26.", output)

    def test_question_about_missing_referenced_section_abstains(self):
        catalog = catalog_for([{"part": 1, "id": "10",
                                "pages": ["See section 20.1 for criteria."]}])
        candidate = answers.candidate_for_section(catalog, (1, "10"), "p1")
        retriever = mock.Mock()
        retriever.candidates.return_value = ([candidate], None)
        retriever.retired_notice.return_value = None
        selector = mock.Mock()
        result = answers.answer("What does section 20.1 require?", retriever, selector)
        self.assertEqual(result["status"], "abstained")
        self.assertIn("not included", result["reason"])
        selector.assert_not_called()

    def test_special_flowchart_is_not_passed_or_displayed_as_written_text(self):
        texts = ["unused"] * 104 + ["280.3 written text.", " \n", "More written text."]
        catalog = catalog_for([{"part": 4, "id": "280.3", "pages": texts,
                                "images": {106: 1}}])
        section = catalog.sections[0][1]
        section["start"] = {"pdf_page": 105, "offset": 0}
        catalog.baseline[(4, "280.3")] = section_catalog.fingerprint(
            section, catalog.sections[0][2], catalog.sections[0][3])
        candidate = answers.candidate_for_section(catalog, (4, "280.3"), "p1")
        self.assertTrue(candidate["sections"][0]["pages"][1]["flowchart_only"])
        retriever = mock.Mock()
        retriever.resolve_sections.side_effect = lambda items: answers.sections_for_selection(items, catalog)
        output = answers.render("Question", {"status": "evidence", "retired_notice": None,
                                              "passages": [candidate],
                                              "sections": candidate["sections"]}, retriever)
        self.assertIn("image-only flowchart; not extracted", output)
        self.assertIn("#page=106", output)
        self.assertIn("not for individual eligibility decisions", output)

    def test_modified_candidate_or_context_limit_abstains_without_request(self):
        catalog = catalog_for([{"part": 1, "id": "10", "pages": ["A full source section."]}])
        candidate = answers.candidate_for_section(catalog, (1, "10"), "p1")
        tampered = copy.deepcopy(candidate)
        tampered["sections"][0]["pages"][0]["text"] = "Altered"
        with self.assertRaises(answers.EvidenceError):
            answers.sections_for_selection([tampered], catalog)
        retriever = mock.Mock()
        retriever.candidates.return_value = ([candidate], None)
        selector = mock.Mock()
        result = answers.answer("x" * section_catalog.MAX_CONTEXT_BYTES, retriever, selector)
        self.assertEqual(result["status"], "abstained")
        self.assertIn("context limit", result["reason"])
        selector.assert_not_called()

    def test_snapshot_qualification_report_is_reproducible_offline(self):
        sections, _ = answers.verified_sections()
        reviews = json.loads((audit.ROOT / "data" / "reviewed_sections.json").read_text())["sections"]
        catalog = section_catalog.SectionCatalog(
            sections, section_catalog.snapshot_graphics(sections), reviews)
        report = qualification_report.build_report(sections, catalog)
        self.assertEqual(report, qualification_report.REPORT.read_text())
        self.assertEqual(len(sections), 394)
        self.assertIn("## eligible", report)


if __name__ == "__main__":
    unittest.main()
