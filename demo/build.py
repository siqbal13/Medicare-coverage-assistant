#!/usr/bin/env python3
"""Build demo/index.html from the reviewed data behind "See the 30 test questions".

Run from the repository root: .venv/bin/python demo/build.py
Offline; it loads no model and calls no provider. Passages, warnings, wording and
results come from the same code and files as the app.
"""

import base64
import hashlib
import html
import json
import re
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import answers  # noqa: E402
import app  # noqa: E402
import audit  # noqa: E402
import chunk_comparison  # noqa: E402
import section_catalog  # noqa: E402
import web_support  # noqa: E402

OUTPUT = ROOT / "demo" / "index.html"
TEMPLATE = ROOT / "demo" / "template.html"
REPOSITORY_URL = "https://github.com/siqbal13/Medicare-coverage-assistant"
SOURCE_FILES = (
    chunk_comparison.EVALUATION_PATH,
    web_support.REFERENCE_PATH,
    ROOT / "data" / "reviewed_sections.json",
    ROOT / "data" / "snapshots" / "manifest.json",
)
WARNING_LINK = re.compile(r"\[([^\[\]]+)\]\((https://[^()\s]+)\)")


def load_source():
    """The verified snapshot, without the embedding model the app also loads."""
    sections, manifest = answers.verified_sections()
    reviewed = json.loads((ROOT / "data" / "reviewed_sections.json").read_text(
        encoding="utf-8"))["sections"]
    source = SimpleNamespace(
        sections=sections,
        section_map={(part, section["id"]): (section, pages, doc)
                     for part, section, pages, doc in sections},
        catalog=section_catalog.SectionCatalog(
            sections, section_catalog.snapshot_graphics(sections), reviewed))
    return source, manifest


def warning_parts(message):
    """Split one app warning into plain text and links, so the page needs no Markdown."""
    pieces = WARNING_LINK.split(message)
    parts = []
    for index in range(0, len(pieces), 3):
        if pieces[index]:
            parts.append({"text": pieces[index]})
        if index + 2 < len(pieces):
            parts.append({"text": pieces[index + 1], "url": pieces[index + 2]})
    return parts


def app_warnings(sections, source):
    with mock.patch.object(app.st, "warning") as shown:
        app.show_warnings({"sections": sections}, source)
    return [warning_parts(line.removeprefix("- "))
            for call in shown.call_args_list
            for line in call.args[0].split("\n\n")]


def question_records(source):
    records = []
    for number, entry in web_support.reference_questions().items():
        record = {"number": number, "question": entry["question"],
                  "passages": [], "warnings": []}
        if entry["spans"]:
            passages, sections = web_support.reference_passage(entry, source)
            for passage in passages:
                record["passages"].append({
                    "part": passage["part"], "ncd": passage["section_id"],
                    "title": passage["title"],
                    "pages": [{"pdf_page": page["pdf_page"], "url": page["url"],
                               "paragraphs": app.format_passage(page["text"]).split("\n\n")}
                              for page in passage["pages"]]})
            record["warnings"] = app_warnings(sections, source)
        records.append(record)
    return records


def result_cards():
    cards = re.findall(r"<strong>(.*?)</strong><span>(.*?)</span>", app.TEST_CARDS)
    if len(cards) != 3:
        raise ValueError("The app's test cards changed; update the demo generator")
    return "".join(f"<div><strong>{value}</strong><span>{label}</span></div>"
                   for value, label in cards)


def example_buttons(records):
    """The app's example buttons, each tied to the reviewed question with the same wording."""
    numbers = {record["question"]: record["number"] for record in records}
    return "\n".join(f'<button type="button" data-question="{numbers[question]}" '
                     f'aria-pressed="false">{html.escape(label)}</button>'
                     for label, question in app.EXAMPLES)


def provenance(manifest):
    rows = [(path.relative_to(ROOT).as_posix(),
             hashlib.sha256(path.read_bytes()).hexdigest()) for path in SOURCE_FILES]
    for doc in manifest["documents"]:
        path = audit.SNAPSHOTS / doc["file"]
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != doc["sha256"]:
            raise ValueError(f"{doc['file']} does not match the snapshot manifest")
        rows.append((path.relative_to(ROOT).as_posix(), digest))
    return "".join(f"<li><code>{html.escape(name)}</code><br>SHA-256 <code>{digest}</code></li>"
                   for name, digest in rows)


def csp_hash(page, tag):
    """Allow only this page's own inline block, so nothing else can load or run."""
    body = re.search(rf"<{tag}>(.*?)</{tag}>", page, re.DOTALL)[1]
    return base64.b64encode(hashlib.sha256(body.encode("utf-8")).digest()).decode("ascii")


def build():
    source, manifest = load_source()
    data = {"reference_label": app.REFERENCE_LABEL, "reference_scope": app.REFERENCE_SCOPE,
            "refusal": app.REFERENCE_REFUSAL, "questions": question_records(source)}
    # "<" is escaped so source text can never close the script element.
    encoded = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    values = {
        "REPOSITORY_URL": REPOSITORY_URL,
        "TAGLINE": html.escape(app.TAGLINE),
        "STATUS_LINE": html.escape(app.STATUS_LINE),
        "EXAMPLES": example_buttons(data["questions"]),
        "CARDS": result_cards(),
        "TEST_SCOPE": html.escape(app.TEST_SCOPE),
        "TEST_NOTE": html.escape(app.TEST_NOTE),
        "TEST_CONTEXT": html.escape(app.TEST_CONTEXT),
        "SNAPSHOT_TERM": html.escape(app.USAGE_TERMS[1]),
        "PROVENANCE": provenance(manifest),
    }
    page = TEMPLATE.read_text(encoding="utf-8")
    for name, value in values.items():
        page = page.replace("{{" + name + "}}", value)
    page = page.replace("{{STYLE_HASH}}", csp_hash(page, "style"))
    page = page.replace("{{SCRIPT_HASH}}", csp_hash(page, "script"))
    if re.search(r"\{\{[A-Z_]+\}\}", page):
        raise ValueError("Unfilled template value")
    # Last, so that source text is never treated as a template value.
    return page.replace("<!--DATA-->", encoded)


if __name__ == "__main__":
    OUTPUT.write_text(build(), encoding="utf-8")
    print(f"Wrote {OUTPUT}")
