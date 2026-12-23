import unittest

import audit


class AuditTests(unittest.TestCase):
    def test_retirement_evidence_and_unknown(self):
        pages = [{"pdf_page": 2, "text": "40.5 - Treatment\nPlease note section 40.5 has been removed from the NCD Manual."}]
        section = {"id": "40.5", "title": "Treatment",
                   "start": {"pdf_page": 2, "offset": 0},
                   "end_exclusive": {"pdf_page": 3, "offset": 0}}
        status = audit.policy_status(section, [], pages)
        self.assertEqual(status["value"], "retired")
        self.assertEqual(status["evidence"][0]["pdf_page"], 2)
        pages[0]["text"] = "40.5 - Treatment\nSection 40.6 has been removed from the NCD Manual."
        self.assertEqual(audit.policy_status(section, [], pages)["value"], "unknown")
        section["title"] = "Treatment (RETIRED)"
        self.assertEqual(audit.policy_status(section, [], pages)["value"], "retired")

    def test_explicit_replacement_and_no_unrelated_removal(self):
        pages = [{"pdf_page": 2, "text": "40.5 - Treatment\nSection 40.5 has been "
                  "removed from the NCD Manual and incorporated into NCD 100.1."}]
        section = {"id": "40.5", "title": "Treatment",
                   "start": {"pdf_page": 2, "offset": 0},
                   "end_exclusive": {"pdf_page": 3, "offset": 0}}
        status = audit.policy_status(section, [], pages)
        self.assertEqual(status["value"], "retired")
        self.assertFalse(status["snapshot_answering_allowed"])
        self.assertEqual(status["replacements"][0]["section_id"], "100.1")
        pages[0]["text"] = ("Section 40.6 has been removed from the NCD Manual "
                            "and incorporated into NCD 40.5.")
        status = audit.policy_status(section, [], pages)
        self.assertEqual(status["value"], "unknown")
        self.assertTrue(status["snapshot_answering_allowed"])
        self.assertEqual(status["replacements"], [])
        pages[0]["text"] = "CMS removed NCD 40.5, ending coverage."
        self.assertEqual(audit.policy_status(section, [], pages)["value"], "retired")
        pages[0]["text"] = "Section C has been removed from NCD 40.5."
        self.assertEqual(audit.policy_status(section, [], pages)["value"], "unknown")
        pages = [{"pdf_page": 2, "text": "Section 40.5 has been removed"},
                 {"pdf_page": 3, "text": "from the NCD Manual and incorporated into NCD 100.1."}]
        section["end_exclusive"] = {"pdf_page": 4, "offset": 0}
        status = audit.policy_status(section, [], pages)
        self.assertEqual(status["value"], "retired")
        self.assertEqual(status["replacements"][0]["section_id"], "100.1")

    def test_toc_wraps_and_heading_detection_handles_no_revision(self):
        pages = [
            {"pdf_page": 1, "text": "Table of Contents\n170.1 - An Example\ncontinued title\n"},
            {"pdf_page": 2, "text": "170.2 - Another heading\n"},
            {"pdf_page": 3, "text": "170.1 - An Example\ncontinued title\n"
             "(Rev. 1)\nBody\n170.2 - Another heading\nA. General\n"},
        ]
        entries = audit.toc_entries(pages[:2])
        self.assertEqual(entries[0]["title"], "An Example continued title")
        candidates = audit.body_candidates(pages, 2, 3, entries)
        self.assertEqual([item["id"] for item in candidates], ["170.1", "170.2"])
        self.assertFalse(candidates[1]["revision_on_page"])
        self.assertEqual(pages[2]["text"][candidates[1]["offset"]:][:5], "170.2")

    def test_reports_missing_duplicate_and_extra_and_orders_boundaries(self):
        pages = [
            {"pdf_page": 1, "text": "Table of Contents\n170.1 - One\n170.2 - Two\n"},
            {"pdf_page": 2, "text": "170.3 - Missing\n"},
            {"pdf_page": 3, "text": "170.1 - One\n(Rev. 1)\nFirst\n"
             "170.1 - One\n(Rev. 2)\nSecond\n170.2 - Two\n(Rev. 1)\n"
             "170.9 - Extra\n(Rev. 1)\n"},
            {"pdf_page": 4, "text": "Transmittals Issued for this Chapter\n"},
        ]
        result = audit.analyze(3, pages)
        self.assertEqual([entry["status"] for entry in result["entries"]],
                         ["ambiguous", "matched", "missing"])
        self.assertEqual([item["id"] for item in result["extras"]], ["170.9"])
        boundaries = result["sections"]
        self.assertEqual(boundaries[0]["end_exclusive"], boundaries[1]["start"])
        self.assertEqual(boundaries[-1]["end_exclusive"], {"pdf_page": 4, "offset": 0})

    def test_rejects_missing_appendix_marker(self):
        pages = [{"pdf_page": 1, "text": "Table of Contents\n170 - Example\n"},
                 {"pdf_page": 2, "text": ""}, {"pdf_page": 3, "text": "No appendix"}]
        with self.assertRaisesRegex(ValueError, "appendix marker"):
            audit.analyze(3, pages)


if __name__ == "__main__":
    unittest.main()
