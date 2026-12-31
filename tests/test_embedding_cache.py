import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

import answers
import embedding_cache


class EmbeddingCacheTests(unittest.TestCase):
    def test_cached_vectors_round_trip_and_reject_mismatch_or_corruption(self):
        vectors = np.array([[1.0, 0.0], [0.0, 1.0]], dtype=np.float32)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "vectors.npz"
            self.assertIsNone(embedding_cache.load(path, "key", (2, 2)))
            embedding_cache.save(path, "key", vectors)
            self.assertTrue(np.array_equal(embedding_cache.load(path, "key", (2, 2)), vectors))
            self.assertIsNone(embedding_cache.load(path, "different", (2, 2)))
            with self.assertWarns(RuntimeWarning):
                self.assertIsNone(embedding_cache.load(path, "key", (3, 2)))
            path.write_bytes(b"corrupted")
            with self.assertWarns(RuntimeWarning):
                self.assertIsNone(embedding_cache.load(path, "key", (2, 2)))

    def test_key_changes_with_order_chunk_text_strategy_or_inputs(self):
        chunks = [{"chunk_id": "a", "embedding_text": "first"},
                  {"chunk_id": "b", "embedding_text": "second"}]
        original = embedding_cache.cache_key("pdf-and-model", "section_aware", chunks)
        for digest, strategy, items in (
                ("changed-pdf-or-model", "section_aware", chunks),
                ("pdf-and-model", "fixed_overlap", chunks),
                ("pdf-and-model", "section_aware", chunks[::-1]),
                ("pdf-and-model", "section_aware",
                 [{"chunk_id": "a", "embedding_text": "changed"}, chunks[1]])):
            self.assertNotEqual(original, embedding_cache.cache_key(digest, strategy, items))

    def test_source_chunking_and_model_changes_invalidate_input_context(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            snapshots = root / "data" / "snapshots"
            extracted = root / "data" / "extracted"
            snapshots.mkdir(parents=True)
            extracted.mkdir(parents=True)
            (snapshots / "manifest.json").write_text(json.dumps({
                "documents": [{"part": 1, "file": "part1.pdf"}]
            }))
            pdf = snapshots / "part1.pdf"
            pdf.write_bytes(b"original pdf")
            for path in (root / "data" / "reviewed_sections.json",
                         extracted / "part1-pages.json", extracted / "part1-sections.json"):
                path.write_text("{}")
            for name in ("answers.py", "retrieval.py", "audit.py", "section_catalog.py",
                         "embedding_cache.py"):
                (root / name).write_text(name)
            with (
                mock.patch.object(embedding_cache.audit, "ROOT", root),
                mock.patch.object(embedding_cache.audit, "SNAPSHOTS", snapshots),
                mock.patch.object(embedding_cache.retrieval, "model_files",
                                  return_value=(root, {"model.onnx": "original"})) as model_files,
            ):
                initial = embedding_cache.input_context()[0]
                pdf.write_bytes(b"changed pdf")
                changed_pdf = embedding_cache.input_context()[0]
                self.assertNotEqual(initial, changed_pdf)
                (root / "retrieval.py").write_text("different chunking")
                changed_chunking = embedding_cache.input_context()[0]
                self.assertNotEqual(changed_pdf, changed_chunking)
                model_files.return_value = (root, {"model.onnx": "changed"})
                self.assertNotEqual(changed_chunking, embedding_cache.input_context()[0])

    def test_retriever_reuses_vectors_then_rebuilds_for_changed_inputs_or_chunks(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "data").mkdir()
            (root / "data" / "reviewed_sections.json").write_text('{"sections":[]}')
            section = {"id": "1", "title": "Example"}
            document = {"source_url": "https://example.test"}
            sections = [(1, section, [], document)]
            chunks = [{"chunk_id": "chunk", "embedding_text": "source text"}]
            model = mock.Mock()
            model.embedding_size = 2
            model.embed.side_effect = lambda *args, **kwargs: iter([
                np.array([3.0, 4.0], dtype=np.float32)])
            tokenizer = mock.Mock()
            with (
                mock.patch.object(answers.audit, "ROOT", root),
                mock.patch.object(embedding_cache, "CACHE_DIR", root / "cache"),
                mock.patch.object(answers, "verified_sections", return_value=(sections, {})),
                mock.patch.object(answers.section_catalog, "SectionCatalog"),
                mock.patch.object(answers.section_catalog, "snapshot_graphics", return_value={}),
                mock.patch.object(answers.Tokenizer, "from_file", return_value=tokenizer),
                mock.patch.object(answers, "TextEmbedding", return_value=model),
                mock.patch.object(answers.retrieval, "make_chunks", return_value=chunks),
            ):
                first = answers.LocalRetriever(cache_context=("original", root, {}))
                second = answers.LocalRetriever(cache_context=("original", root, {}))
                self.assertEqual(model.embed.call_count, 1)
                self.assertTrue(np.array_equal(first.vectors, second.vectors))
                answers.LocalRetriever(cache_context=("changed-pdf-or-model", root, {}))
                self.assertEqual(model.embed.call_count, 2)
                chunks[0]["embedding_text"] = "changed chunk"
                answers.LocalRetriever(cache_context=("changed-pdf-or-model", root, {}))
                self.assertEqual(model.embed.call_count, 3)


if __name__ == "__main__":
    unittest.main()
