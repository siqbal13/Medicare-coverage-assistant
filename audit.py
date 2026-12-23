#!/usr/bin/env python3
"""Extract page text and compare numbered body headings with the printed contents."""

import hashlib
import json
import re
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parent
SNAPSHOTS = ROOT / "data" / "snapshots"
OUTPUT = ROOT / "data" / "extracted"
REPORT = ROOT / "reports" / "milestone-1.md"
SAMPLES = ROOT / "reports" / "sample-pages.md"
TOC_PAGES = {1: 4, 2: 3, 3: 2, 4: 4}
SAMPLE_PAGES = {1: [6], 2: [4], 3: [3], 4: [5, 106]}
HEADING = re.compile(r"^\s*(\d{2,3}(?:\.\d+){0,4})\s*(?:[-–—]\s*|\s+)(\S.*)")
REVISION = re.compile(r"^\s*\(Rev[.: ]", re.IGNORECASE)
RETIRED_MARKER = re.compile(r"\(\s*retired\s*\)", re.IGNORECASE)


def lines_with_offsets(text):
    offset = 0
    for line in text.splitlines(keepends=True):
        yield offset, line.rstrip("\r\n")
        offset += len(line)


def toc_entries(pages):
    entries = []
    current = None
    for page in pages:
        for _, line in lines_with_offsets(page["text"]):
            match = HEADING.match(line)
            if match:
                current = {"id": match.group(1), "title": match.group(2).strip(),
                           "toc_pdf_page": page["pdf_page"]}
                entries.append(current)
            elif current and line.strip():
                current["title"] += " " + line.strip()
    return entries


def body_candidates(pages, start, end, entries):
    toc_titles = defaultdict(list)
    for entry in entries:
        toc_titles[entry["id"]].append(entry["title"])
    candidates = []
    for page in pages[start:end]:
        lines = list(lines_with_offsets(page["text"]))
        for index, (offset, line) in enumerate(lines):
            match = HEADING.match(line)
            if not match:
                continue
            title = [match.group(2).strip()]
            revision = False
            for _, following in lines[index + 1:index + 7]:
                if REVISION.match(following):
                    revision = True
                    break
                if HEADING.match(following) or not following.strip():
                    break
                title.append(following.strip())
            title = " ".join(title)
            title_match = max((similarity(title, expected)
                               for expected in toc_titles[match.group(1)]), default=0)
            if revision or title_match >= 0.7:
                candidates.append({"id": match.group(1), "title": title,
                                   "pdf_page": page["pdf_page"], "offset": offset,
                                   "revision_on_page": revision})
    return candidates


def similarity(left, right):
    def normalized(value):
        return " ".join(re.findall(r"[a-z0-9]+", value.lower()))
    left, right = normalized(left), normalized(right)
    if left and right and (left in right or right in left):
        return 1.0
    return round(SequenceMatcher(None, left, right).ratio(), 3)


def section_page_texts(section, pages):
    start, end = section["start"], section["end_exclusive"]
    for page in pages:
        number = page["pdf_page"]
        if start["pdf_page"] <= number <= end["pdf_page"]:
            first = start["offset"] if number == start["pdf_page"] else 0
            last = end["offset"] if number == end["pdf_page"] else len(page["text"])
            if first < last:
                yield number, page["text"][first:last]


def policy_status(section, toc, pages):
    """Only explicit section-specific retirement/removal establishes retired status."""
    evidence = []
    if RETIRED_MARKER.search(section["title"]):
        evidence.append({"source": "body_heading", "pdf_page": section["start"]["pdf_page"],
                         "text": section["title"]})
    for entry in toc:
        if entry["id"] == section["id"] and RETIRED_MARKER.search(entry["title"]):
            evidence.append({"source": "toc", "pdf_page": entry["toc_pdf_page"],
                             "text": entry["title"]})
    identifier = re.escape(section["id"])
    subject = rf"(?:this (?:section|ncd)(?: of the ncd manual)?|(?:section|ncd)\s+{identifier}(?!\d|\.\d))"
    removal = re.compile(
        rf"\b{subject}\s+(?:(?:has been|was|is)\s+)?(?:removed|retired|repealed|deleted)\b"
        rf"|\b(?:cms|centers for medicare & medicaid services)\s+"
        rf"(?:has\s+)?(?:removed|retired|repealed|deleted)\s+(?:the\s+)?"
        rf"(?:section|ncd)\s+{identifier}(?!\d|\.\d)",
        re.IGNORECASE,
    )
    replacement = re.compile(
        rf"\b{subject}\s+(?:(?:has been|was|is)\s+)?"
        r"(?:removed|retired|repealed|deleted)\b"
        r"(?:(?!\.\s+[A-Z]).){0,180}?"
        r"\b(?:incorporated into|replaced (?:with|by)|merged (?:with|into))\s+"
        r"(?:ncd|section)\s+(\d{2,3}(?:\.\d+){1,4})(?!\d|\.\d)",
        re.IGNORECASE,
    )
    external_referral = re.compile(
        r"\binstead,\s*refer to\s+pub\.\s*(\d{3}-\d{2}),\s*"
        r"chapter\s+(\d+),\s*section\s+(\d+(?:\.\d+)*)",
        re.IGNORECASE,
    )
    replacements = []
    referrals = []
    fragments = [(page, " ".join(text.split())) for page, text in section_page_texts(section, pages)]
    for index, (page, normalized) in enumerate(fragments):
        if index + 1 < len(fragments):
            normalized += " " + fragments[index + 1][1]
        for match in removal.finditer(normalized):
            if match.start() >= len(fragments[index][1]):
                continue
            evidence.append({"source": "body_text", "pdf_page": page,
                             "text": normalized[max(0, match.start() - 30):match.end() + 80]})
        for match in replacement.finditer(normalized):
            if match.start() >= len(fragments[index][1]):
                continue
            replacements.append({"section_id": match.group(1), "pdf_page": page,
                                 "evidence": match.group(0)})
        for match in external_referral.finditer(normalized):
            if match.start() < len(fragments[index][1]):
                referrals.append({"publication": match.group(1), "chapter": match.group(2),
                                  "section_id": match.group(3), "pdf_page": page,
                                  "evidence": match.group(0)})
    return {"value": "retired" if evidence else "unknown", "evidence": evidence,
            "replacements": replacements, "referrals": referrals if evidence else [],
            "snapshot_answering_allowed": not bool(evidence),
            "current_policy_presentation_allowed": False}


def analyze(part, pages):
    toc_count = TOC_PAGES[part]
    if "Table of Contents" not in pages[0]["text"]:
        raise ValueError(f"Part {part}: table of contents marker not found")
    appendix = next((i for i in range(toc_count, len(pages))
                     if "Transmittals Issued for this Chapter" in pages[i]["text"]), None)
    if appendix is None:
        raise ValueError(f"Part {part}: transmittal appendix marker not found")
    entries = toc_entries(pages[:toc_count])
    if not entries:
        raise ValueError(f"Part {part}: no table of contents entries detected")
    candidates = body_candidates(pages, toc_count, appendix, entries)
    by_id = defaultdict(list)
    for candidate in candidates:
        by_id[candidate["id"]].append(candidate)
    counts = Counter(entry["id"] for entry in entries)
    for entry in entries:
        matches = by_id.get(entry["id"], [])
        entry["candidates"] = [
            {**candidate, "title_similarity": similarity(entry["title"], candidate["title"])}
            for candidate in matches
        ]
        if not matches:
            entry["status"] = "missing"
        elif len(matches) > 1 or counts[entry["id"]] > 1:
            entry["status"] = "ambiguous"
        elif entry["candidates"][0]["title_similarity"] < 0.6:
            entry["status"] = "title_mismatch"
        else:
            entry["status"] = "matched"

    extras = [candidate for candidate in candidates if candidate["id"] not in counts]
    boundaries = sorted(candidates, key=lambda x: (x["pdf_page"], x["offset"]))
    sections = []
    foreword = None
    if part == 1:
        for page in pages[toc_count:appendix]:
            match = re.search(r"(?m)^\s*Foreword\s*[-–—]\s*Purpose", page["text"])
            if match:
                foreword = {"id": "Foreword", "title": "Purpose for National Coverage Determinations (NCD) Manual",
                            "start": {"pdf_page": page["pdf_page"], "offset": match.start()},
                            "end_exclusive": {"pdf_page": boundaries[0]["pdf_page"],
                                              "offset": boundaries[0]["offset"]}}
                sections.append(foreword)
                break
        if not foreword:
            raise ValueError("Part 1: foreword body heading not found")
    for index, candidate in enumerate(boundaries):
        end_point = ({"pdf_page": boundaries[index + 1]["pdf_page"],
                      "offset": boundaries[index + 1]["offset"]}
                     if index + 1 < len(boundaries)
                     else {"pdf_page": appendix + 1, "offset": 0})
        sections.append({**candidate, "start": {"pdf_page": candidate["pdf_page"],
                                                 "offset": candidate["offset"]},
                         "end_exclusive": end_point})
    for section in sections:
        section["policy_status"] = policy_status(section, entries, pages)
        if part == 4 and section["id"] == "280.3":
            section["source_use_constraints"] = {
                "written_text_only_for_answers": True,
                "flowchart_pdf_page": 106,
                "no_individual_eligibility_decisions": True,
            }
    return {"part": part, "toc_pdf_pages": [1, toc_count],
            "body_pdf_pages": [toc_count + 1, appendix],
            "appendix_start_pdf_page": appendix + 1, "entries": entries,
            "duplicate_toc_ids": {key: count for key, count in counts.items() if count > 1},
            "extras": extras, "foreword": foreword, "sections": sections}


def pdf_link(url, page):
    return f"{url}#page={page}"


def main():
    manifest = json.loads((SNAPSHOTS / "manifest.json").read_text(encoding="utf-8"))
    OUTPUT.mkdir(parents=True, exist_ok=True)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    reports = []
    samples = []
    for document in manifest["documents"]:
        part = document["part"]
        pdf = SNAPSHOTS / document["file"]
        actual = hashlib.sha256(pdf.read_bytes()).hexdigest()
        if actual != document["sha256"]:
            raise ValueError(f"Part {part}: snapshot SHA-256 does not match manifest")
        pages = []
        with pymupdf.open(pdf) as doc:
            for index, page in enumerate(doc):
                pages.append({"pdf_page": index + 1, "pdf_page_label": page.get_label() or None,
                              "image_count": len(page.get_images()),
                              "text": page.get_text("text")})
        analysis = analyze(part, pages)
        analysis["empty_text_pdf_pages"] = [p["pdf_page"] for p in pages if not p["text"].strip()]
        analysis["image_only_pdf_pages"] = [p["pdf_page"] for p in pages
                                             if not p["text"].strip() and p["image_count"]]
        (OUTPUT / f"part{part}-pages.json").write_text(
            json.dumps(pages, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (OUTPUT / f"part{part}-sections.json").write_text(
            json.dumps(analysis, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        reports.append((document, analysis))
        for page in SAMPLE_PAGES[part]:
            samples.append((document, pages[page - 1]))
        print(f"Part {part}: {len(analysis['entries'])} contents entries, "
              f"{len(analysis['sections'])} section boundaries (including any foreword)")
    write_reports(reports, samples)


def write_reports(reports, samples):
    statuses = Counter(entry["status"] for _, result in reports for entry in result["entries"])
    total = sum(len(result["entries"]) for _, result in reports)
    lines = [
        "# Milestone 1: CMS Chapter 1 extraction audit", "",
        "Snapshots retrieved from the [CMS publication catalog]"
        "(https://www.cms.gov/regulations-and-guidance/guidance/manuals/internet-only-manuals-ioms-items/cms014961). "
        "Links below point to the live CMS PDFs, which may change; compare against the included snapshots and hashes.", "",
        "**Scope and limits:** This is a machine-assisted heading comparison, not a clinical or "
        "human-verified completeness assessment. It checks numbered TOC entries against headings "
        "identified by title similarity or a following revision line; it cannot guarantee correct reading order, tables, symbols, "
        "omitted text, or semantic boundaries. The Part 1 foreword is outside the numbered count. "
        "The transmittal appendix is excluded from section boundaries but retained in page text. "
        "Sections with missing or ambiguous headings can affect neighboring boundaries. "
        "A title mismatch means similarity below 0.6; differences below 0.85 are listed for review. "
        "Extra headings without a revision line may not be detected.", "",
        "Page references are **1-based PDF page positions**, not printed page numbers; "
        "the snapshots expose no embedded page labels. Character offsets in the JSON are "
        "zero-based Python string offsets into extracted page text, with end positions exclusive.", "",
        f"**Total:** {total} numbered TOC entries; {statuses['matched']} matched by ID and heuristic title similarity, "
        f"{statuses['missing']} missing, {statuses['ambiguous']} ambiguous, "
        f"{statuses['title_mismatch']} below the title similarity threshold; "
        f"{sum(len(r['sections']) - (1 if r['foreword'] else 0) for _, r in reports)} "
        f"numbered body heading candidates, including "
        f"{sum(len(r['extras']) for _, r in reports)} extra, "
        f"plus the unnumbered Foreword. "
        f"{sum(len(r['empty_text_pdf_pages']) for _, r in reports)} page returned empty text. "
        "No page extraction exceptions were raised.", "",
        "**Known extraction gap:** [Part 4, PDF page 106]"
        "(https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=106) "
        "is an image-only clinical-criteria flowchart; its contents are not in the extracted text. "
        "No OCR or diagram interpretation was performed.", "",
        "[Compare representative extracted pages](sample-pages.md). "
        "All raw page text and machine-readable boundaries are in `data/extracted/`; "
        "source metadata and hashes are in `data/snapshots/manifest.json`.", "",
    ]
    for document, result in reports:
        part = document["part"]
        entries = result["entries"]
        counts = Counter(e["status"] for e in entries)
        body_counts = Counter(section["id"] for section in result["sections"]
                              if section["id"] != "Foreword")
        body_duplicates = {key: count for key, count in body_counts.items() if count > 1}
        url = document["source_url"]
        lines += [
            f"## Part {part}", "",
            f"- [CMS PDF]({url}) | {document['pdf_pages']} PDF pages | "
            f"TOC PDF pages {result['toc_pdf_pages'][0]}–{result['toc_pdf_pages'][1]} | "
            f"body PDF pages {result['body_pdf_pages'][0]}–{result['body_pdf_pages'][1]} | "
            f"transmittal appendix starts at PDF page {result['appendix_start_pdf_page']}.",
            f"- Retrieved {document['retrieved_at_utc']}; SHA-256 `{document['sha256']}`.",
            f"- {document['pdf_metadata']['format']}; created "
            f"`{document['pdf_metadata']['creationDate']}`, modified "
            f"`{document['pdf_metadata']['modDate']}`; HTTP Last-Modified "
            f"`{document['http_last_modified']}`.",
            f"- {len(entries)} numbered TOC entries: {counts['matched']} matched, "
            f"{counts['missing']} missing, {counts['ambiguous']} ambiguous, "
            f"{counts['title_mismatch']} below the title similarity threshold. "
            f"{len(result['sections']) - (1 if result['foreword'] else 0)} numbered body heading candidates, including "
            f"{len(result['extras'])} extra; duplicate TOC IDs: "
            f"{result['duplicate_toc_ids'] or 'none'}; duplicate body IDs: "
            f"{body_duplicates or 'none'}; empty-text PDF pages: "
            f"{result['empty_text_pdf_pages'] or 'none'}; image-only PDF pages: "
            f"{result['image_only_pdf_pages'] or 'none'} (no OCR performed).", "",
        ]
        if result["foreword"]:
            foreword_page = result["foreword"]["start"]["pdf_page"]
            lines += [f"- The unnumbered Foreword is also extracted, beginning at "
                      f"[PDF page {foreword_page}]({pdf_link(url, foreword_page)}).", ""]
        if result["extras"]:
            lines += ["**Extra body heading candidates not listed in the TOC:**"]
            for extra in result["extras"]:
                lines.append(f"- {extra['id']} – {extra['title']} "
                             f"([PDF page {extra['pdf_page']}]({pdf_link(url, extra['pdf_page'])}))")
            lines.append("")
        differences = [entry for entry in entries if len(entry["candidates"]) == 1
                       and entry["candidates"][0]["title_similarity"] < 0.85]
        if differences:
            lines += ["**Title differences to review:**"]
            for entry in differences:
                candidate = entry["candidates"][0]
                lines.append(f"- {entry['id']}: TOC “{entry['title']}”; body "
                             f"“{candidate['title']}” "
                             f"([PDF page {candidate['pdf_page']}]({pdf_link(url, candidate['pdf_page'])})).")
            lines.append("")
        lines += ["**TOC entries and detected body headings**", "",
                  "| ID | TOC title | Result / body PDF page |", "|---|---|---|"]
        for entry in entries:
            candidates = entry["candidates"]
            loc = ", ".join(f"[{c['pdf_page']}]({pdf_link(url, c['pdf_page'])})"
                            for c in candidates) or "—"
            title = entry["title"].replace("|", "&#124;")
            detail = entry["status"].replace("_", " ")
            if entry["status"] == "title_mismatch":
                detail += f": {candidates[0]['title'].replace('|', '&#124;')}"
            lines.append(f"| {entry['id']} | {title} | {detail}; {loc} |")
        lines.append("")
    REPORT.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    sample_lines = [
        "# Representative extracted PDF pages", "",
        "These are complete PDF page text extractions with trailing whitespace removed, not section summaries. "
        "PDF page positions are 1-based; printed page numbering is not established. "
        "The CMS links are live and can differ from the included snapshots.", "",
    ]
    for document, page in samples:
        n = page["pdf_page"]
        sample_lines += [
            f"## Part {document['part']}, PDF page {n}", "",
            f"[Open CMS PDF at page {n}]({pdf_link(document['source_url'], n)}) "
            f"· snapshot SHA-256 `{document['sha256']}`", "", "```text",
            "\n".join(line.rstrip() for line in page["text"].strip().splitlines()) if page["text"].strip() else
            "[No text extracted: inspect the image in the linked PDF.]",
            "```", "",
        ]
    SAMPLES.write_text("\n".join(sample_lines), encoding="utf-8")


if __name__ == "__main__":
    main()
