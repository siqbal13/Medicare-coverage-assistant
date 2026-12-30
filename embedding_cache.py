"""Fingerprint local source inputs and cache normalized document embeddings."""

import hashlib
import importlib.metadata
import json
import os
import platform
import tempfile
import warnings
import zipfile
from pathlib import Path

import numpy as np

import audit
import retrieval

CACHE_DIR = audit.ROOT / ".cache" / "document-embeddings"


def _update_file(digest, path):
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)


def input_context():
    """Hash the files and runtime that determine local retrieval."""
    model_path, model_hashes = retrieval.model_files(local_only=True)
    manifest_path = audit.SNAPSHOTS / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    paths = [manifest_path, audit.ROOT / "data" / "reviewed_sections.json"]
    for doc in manifest["documents"]:
        part = doc["part"]
        pdf = (audit.SNAPSHOTS / doc["file"]).resolve()
        if not pdf.is_relative_to(audit.SNAPSHOTS.resolve()):
            raise ValueError("Snapshot path is outside the snapshot directory")
        paths.extend((pdf, audit.ROOT / "data" / "extracted" / f"part{part}-pages.json",
                      audit.ROOT / "data" / "extracted" / f"part{part}-sections.json"))
    paths.extend(audit.ROOT / name for name in (
        "answers.py", "retrieval.py", "audit.py", "section_catalog.py", "embedding_cache.py"))
    runtime = {
        "model": retrieval.MODEL, "repository": retrieval.MODEL_REPOSITORY,
        "revision": retrieval.MODEL_REVISION, "model_hashes": model_hashes,
        "platform": platform.platform(), "machine": platform.machine(),
        "packages": {name: importlib.metadata.version(name) for name in (
            "fastembed", "onnxruntime", "numpy", "tokenizers", "PyMuPDF")},
    }
    digest = hashlib.sha256(json.dumps(runtime, sort_keys=True).encode("utf-8"))
    for path in sorted({path.resolve() for path in paths}):
        digest.update(str(path.relative_to(audit.ROOT.resolve())).encode("utf-8"))
        digest.update(b"\0")
        _update_file(digest, path)
    return digest.hexdigest(), model_path, model_hashes


def cache_key(input_digest, strategy, chunks):
    digest = hashlib.sha256()
    digest.update(json.dumps([input_digest, strategy], separators=(",", ":")).encode())
    for chunk in chunks:
        encoded = json.dumps([chunk["chunk_id"], chunk["embedding_text"]],
                             ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        digest.update(len(encoded).to_bytes(8, "big"))
        digest.update(encoded)
    return digest.hexdigest()


def load(path, key, shape):
    if not path.exists():
        return None
    try:
        data = np.load(path, allow_pickle=False)
        if not isinstance(data, np.lib.npyio.NpzFile):
            raise ValueError("Invalid cached embeddings file")
        with data:
            if str(data["key"].item()) != key:
                return None
            vectors = data["vectors"]
            checksum = str(data["checksum"].item())
        if (vectors.dtype != np.float32 or vectors.shape != shape
                or not np.isfinite(vectors).all()
                or not np.allclose(np.linalg.norm(vectors, axis=1), 1.0, atol=1e-5)
                or hashlib.sha256(vectors.tobytes()).hexdigest() != checksum):
            raise ValueError("Invalid cached embeddings")
        return vectors
    except (OSError, EOFError, KeyError, ValueError, zipfile.BadZipFile):
        warnings.warn("Saved document embeddings could not be read; rebuilding them.",
                      RuntimeWarning, stacklevel=2)
        return None


def save(path, key, vectors):
    path.parent.mkdir(parents=True, exist_ok=True)
    checksum = hashlib.sha256(vectors.tobytes()).hexdigest()
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".embeddings-", delete=False) as output:
            temporary = Path(output.name)
            np.savez(output, key=key, checksum=checksum, vectors=vectors)
        os.replace(temporary, path)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()
