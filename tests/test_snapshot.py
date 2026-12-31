import hashlib
import json
import unittest
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[1]


class SnapshotTests(unittest.TestCase):
    def test_hashes_pages_and_section_boundaries(self):
        manifest = json.loads((ROOT / "data/snapshots/manifest.json").read_text())
        self.assertEqual(len(manifest["documents"]), 4)
        for doc in manifest["documents"]:
            part = doc["part"]
            pdf = ROOT / "data/snapshots" / doc["file"]
            self.assertEqual(hashlib.sha256(pdf.read_bytes()).hexdigest(), doc["sha256"])
            pages = json.loads((ROOT / f"data/extracted/part{part}-pages.json").read_text())
            analysis = json.loads((ROOT / f"data/extracted/part{part}-sections.json").read_text())
            with pymupdf.open(pdf) as source:
                self.assertEqual(len(pages), len(source))
                for index, page in enumerate(pages):
                    self.assertEqual(page["text"], source[index].get_text("text"))
            for section in analysis["sections"]:
                start = section["start"]
                end = section["end_exclusive"]
                text = pages[start["pdf_page"] - 1]["text"]
                self.assertEqual(text[start["offset"]:].lstrip()[:len(section["id"])],
                                 section["id"])
                self.assertLess((start["pdf_page"], start["offset"]),
                                (end["pdf_page"], end["offset"]))
            self.assertEqual(len(analysis["entries"]),
                             sum(len([entry for entry in analysis["entries"]
                                      if entry["status"] == status])
                                 for status in ("matched", "missing", "ambiguous", "title_mismatch")))
            sections = {section["id"]: section for section in analysis["sections"]}
            self.assertTrue(all(not s["policy_status"]["current_policy_presentation_allowed"]
                                for s in sections.values()))
            if part == 1:
                self.assertIn("70.2.1", sections)
                self.assertNotIn("70.2.1", {entry["id"] for entry in analysis["entries"]})
                self.assertEqual(sections["40.5"]["policy_status"]["value"], "retired")
                self.assertEqual(sections["40.5"]["policy_status"]["replacements"][0]["section_id"], "100.1")
                self.assertEqual(sections["20.10"]["policy_status"]["referrals"][0]["publication"], "100-04")
                self.assertEqual(sections["20.10"]["policy_status"]["referrals"][0]["section_id"], "140")
            if part == 4:
                self.assertEqual(sections["220.6.2"]["policy_status"]["value"], "retired")
                self.assertEqual(sections["220.6.2"]["policy_status"]["replacements"][0]["section_id"], "220.6.17")
                self.assertEqual(sections["280.3"]["policy_status"]["value"], "unknown")
                self.assertEqual(sections["280.3"]["source_use_constraints"],
                                 {"written_text_only_for_answers": True, "flowchart_pdf_page": 106,
                                  "no_individual_eligibility_decisions": True})


if __name__ == "__main__":
    unittest.main()
