#!/usr/bin/env python3
"""Snapshot the four public CMS NCD Chapter 1 PDFs."""

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

import pymupdf

ROOT = Path(__file__).resolve().parent
SNAPSHOTS = ROOT / "data" / "snapshots"
BASE_URL = "https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads"
CATALOG_URL = "https://www.cms.gov/regulations-and-guidance/guidance/manuals/internet-only-manuals-ioms-items/cms014961"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true", help="replace existing snapshots")
    args = parser.parse_args()
    targets = [SNAPSHOTS / f"part{part}.pdf" for part in range(1, 5)]
    manifest_path = SNAPSHOTS / "manifest.json"
    if not args.force and any(path.exists() for path in [*targets, manifest_path]):
        parser.error("snapshots already exist; use --force to replace them")
    SNAPSHOTS.mkdir(parents=True, exist_ok=True)
    entries = []
    pending = []
    for part, target in enumerate(targets, 1):
        source = f"{BASE_URL}/ncd103c1_part{part}.pdf"
        request = Request(source, headers={"User-Agent": "Medicare-coverage-assistant/1.0"})
        with urlopen(request, timeout=120) as response:
            data = response.read()
            final_url = response.geturl()
            last_modified = response.headers.get("Last-Modified")
            etag = response.headers.get("ETag")
            content_type = response.headers.get("Content-Type")
        if not data.startswith(b"%PDF-"):
            raise ValueError(f"{source} did not return a PDF")
        with pymupdf.open(stream=data, filetype="pdf") as doc:
            if doc.is_encrypted:
                raise ValueError(f"{source} is encrypted")
            entry = {
                "part": part,
                "file": target.name,
                "source_url": source,
                "resolved_url": final_url,
                "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
                "sha256": hashlib.sha256(data).hexdigest(),
                "bytes": len(data),
                "http_last_modified": last_modified,
                "http_etag": etag,
                "http_content_type": content_type,
                "pdf_header": data.splitlines()[0].decode("ascii", errors="replace"),
                "pdf_metadata": doc.metadata,
                "pdf_pages": len(doc),
            }
        pending.append((target, data))
        entries.append(entry)
        print(f"Part {part}: {entry['pdf_pages']} pages, SHA-256 {entry['sha256']}")
    for target, data in pending:
        target.write_bytes(data)
    manifest_path.write_text(
        json.dumps({"catalog_url": CATALOG_URL, "documents": entries}, indent=2) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
