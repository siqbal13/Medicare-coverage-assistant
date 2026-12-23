import re
import unittest

import retrieval


class Encoding:
    def __init__(self, offsets):
        self.offsets = offsets
        self.word_ids = list(range(len(offsets)))


class WordTokenizer:
    def encode(self, text, add_special_tokens=False):
        return Encoding([match.span() for match in re.finditer(r"\S+", text)])


class SplitWordTokenizer:
    def encode(self, text, add_special_tokens=False):
        offsets, word_ids = [], []
        for word_id, match in enumerate(re.finditer(r"\S+", text)):
            for start in range(match.start(), match.end(), 2):
                offsets.append((start, min(start + 2, match.end())))
                word_ids.append(word_id)
        encoded = Encoding(offsets)
        encoded.word_ids = word_ids
        return encoded


class RetrievalTests(unittest.TestCase):
    def setUp(self):
        self.tokenizer = WordTokenizer()

    def test_fixed_window_overlap_and_limits(self):
        text = "one two three four five six seven"
        spans = retrieval.fixed_windows(text, self.tokenizer, maximum=3, overlap=1)
        self.assertEqual([text[start:end] for start, end in spans],
                         ["one two three", "three four five", "five six seven"])
        with self.assertRaises(ValueError):
            retrieval.fixed_windows(text, self.tokenizer, maximum=3, overlap=3)

    def test_fixed_window_does_not_split_subword_tokens(self):
        text = "alpha bravo charlie delta"
        spans = retrieval.fixed_windows(text, SplitWordTokenizer(), maximum=7, overlap=2)
        chunks = [text[start:end] for start, end in spans]
        self.assertEqual(chunks, ["alpha bravo", "bravo charlie", "charlie delta"])
        self.assertTrue(all(not text[start:end].startswith(("pha", "avo"))
                            for start, end in spans))

    def test_section_aware_groups_paragraphs_and_splits_long_paragraph(self):
        text = "one two\n\nthree four\n\nfive six seven eight nine"
        spans = retrieval.section_aware_windows(text, self.tokenizer, maximum=4)
        self.assertEqual([text[start:end] for start, end in spans],
                         ["one two\n\nthree four", "five six seven eight", "nine"])
        text = "one two  \n \nthree four \n \n"
        spans = retrieval.section_aware_windows(text, self.tokenizer, maximum=3)
        self.assertEqual([text[start:end] for start, end in spans], ["one two", "three four"])

    def test_chunks_preserve_pages_and_policy_status(self):
        pages = [{"pdf_page": 2, "text": "old heading\none two"},
                 {"pdf_page": 3, "text": "three four\nnext heading"}]
        section = {"id": "70.2.1", "title": "Example",
                   "start": {"pdf_page": 2, "offset": 12},
                   "end_exclusive": {"pdf_page": 3, "offset": 10},
                   "policy_status": {"value": "unknown", "evidence": [],
                                     "snapshot_answering_allowed": True, "replacements": [], "referrals": [],
                                     "current_policy_presentation_allowed": False}}
        for strategy in ("fixed_overlap", "section_aware"):
            chunks = retrieval.make_chunks(1, section, pages, self.tokenizer, strategy)
            self.assertEqual(len(chunks), 1)
            self.assertEqual(chunks[0]["text"].split(), ["one", "two", "three", "four"])
            self.assertEqual(chunks[0]["pdf_pages"], [2, 3])
            self.assertEqual(chunks[0]["policy_status"]["value"], "unknown")
            self.assertFalse(chunks[0]["policy_status"]["current_policy_presentation_allowed"])
            self.assertTrue(chunks[0]["embedding_text"].startswith("70.2.1 - Example\n"))

    def test_heading_attached_to_all_chunks_in_both_strategies(self):
        text = " ".join(f"word{i}" for i in range(240))
        pages = [{"pdf_page": 2, "text": text}]
        section = {"id": "70.2.1", "title": "Example",
                   "start": {"pdf_page": 2, "offset": 0},
                   "end_exclusive": {"pdf_page": 3, "offset": 0},
                   "policy_status": {"value": "unknown", "evidence": [],
                                     "snapshot_answering_allowed": True, "replacements": [], "referrals": [],
                                     "current_policy_presentation_allowed": False}}
        for strategy in ("fixed_overlap", "section_aware"):
            chunks = retrieval.make_chunks(1, section, pages, self.tokenizer, strategy)
            self.assertGreater(len(chunks), 1)
            self.assertTrue(all(c["embedding_text"] == c["heading"] + "\n" + c["text"]
                                and c["token_count"] <= retrieval.MAX_TOKENS for c in chunks))


if __name__ == "__main__":
    unittest.main()
