#!/usr/bin/env python3
"""Conservative, offline source-section and cross-reference checks."""

import copy
import hashlib
import json
import re
from collections import defaultdict

import pymupdf

import audit

MAX_CONTEXT_BYTES = 196608
OLLAMA_CONTEXT_BYTES = 16384
NUMBER = r"\d+(?:\.\d+)*"
CITATION = re.compile(
    rf"(?i)(?:\b(?:sections?|ncds?)\b|§{{1,2}})\s*"
    rf"(?:nos?\.?\s*)?(?:ncd\s*)?({NUMBER})(?!\d|\.\d)"
)
BARE_REFERENCE = re.compile(
    rf"(?i)\b(?:see|refer(?:ence)?\s+to)\s+({NUMBER})(?!\d|\.\d)"
)
EXTERNAL = re.compile(
    r"(?i)\b(?:C\.?F\.?R|U\.?S\.?C|"
    r"social security act|the act|pub(?:lication)?\.?\s*\d|"
    r"chapters?\s+\d+|(?:state|federal)\s+(?:laws?|regulations?|requirements)|"
    r"(?:statutory|regulatory)\s+requirements|"
    r"medicare (?:benefit policy|claims processing) manual)\b"
)
STATUTORY_AUTHORITY = re.compile(
    r"(?i)\bunder\s+(?:(?:section\s+|§\s*))?"
    r"1862\(a\)\(1\)\([ae]\)\s+of\s+"
    r"(?:the\s+social security act|the act)(?:\s*\(the act\))?"
)
REFERRAL = re.compile(r"(?i)\b(?:see|refer(?:ence)?\s+to)\b")
INDIRECT_REFERENCE = re.compile(
    r"(?i)\b(?:criteria|requirements|conditions)\s+(?:are\s+)?"
    r"(?:specified|described|defined|outlined|listed|found|set forth)\s+(?:in|under|at)\b"
)
EXTERNAL_GUIDELINES = re.compile(
    r"(?i)\b(?:using|according\s+to|in\s+accordance\s+with|comply\s+with)\s+"
    r"(?:the\s+)?(?:established\s+)?(?:[a-z][a-z-]*\s+){0,12}guidelines\b"
)
LIST_TAIL = re.compile(
    rf"(?i)^\s*(?:,\s*(?:(?:and|or)\s+)?|(?:and|or)\s+)"
    rf"(?:(?:section|ncd)\s+)?({NUMBER})(?!\d|\.\d)"
)
RANGE_TAIL = re.compile(rf"(?i)^\s*(?:through|to|[-–—])\s*{NUMBER}\b")
HISTORICAL_RECONSIDERATION = re.compile(
    rf"(?i)\b(?:was|were)\s+asked\s+by\s+[^.;]{{1,120}}?\s+to\s+"
    rf"reconsider\s+section\s+({NUMBER})(?!\d|\.\d)"
)


class EvidenceError(Exception):
    """A source or its dependencies cannot safely be included."""

    def __init__(self, code, detail):
        super().__init__(detail)
        self.code = code


def fingerprint(section, pages, document):
    start = section["start"]["pdf_page"]
    end = section["end_exclusive"]["pdf_page"]
    data = {"section": section, "document": document,
            "pages": pages[start - 1:end]}
    return hashlib.sha256(json.dumps(data, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":")).encode()).hexdigest()


def references(text, identifier):
    """Resolve detected Chapter 1 references and flag omitted external material."""
    normalized = " ".join(text.split())
    historical = [match.group(1) for match in HISTORICAL_RECONSIDERATION.finditer(normalized)]
    for match in reversed(list(HISTORICAL_RECONSIDERATION.finditer(normalized))):
        normalized = (normalized[:match.start(1)] + " " * len(match.group(1))
                      + normalized[match.end(1):])
    authorities = list(STATUTORY_AUTHORITY.finditer(normalized))
    for authority in reversed(authorities):
        normalized = (normalized[:authority.start()] + " " * (authority.end() - authority.start())
                      + normalized[authority.end():])
    omissions = []
    if EXTERNAL.search(normalized) or EXTERNAL_GUIDELINES.search(normalized):
        omissions.append("External statutes, regulations, manuals or guidelines cited in the "
                         "written text are not included or independently verified.")
    matches = sorted([*CITATION.finditer(normalized), *BARE_REFERENCE.finditer(normalized)],
                     key=lambda match: match.start())
    internal_matches = []
    boundaries = [match.end() for match in re.finditer(r"(?<=[.!?])\s+(?=[A-Z(])", normalized)]
    for match in matches:
        start = max((value for value in boundaries if value <= match.start()), default=0)
        end = min((value for value in boundaries if value > match.end()), default=len(normalized))
        before = normalized[start:match.start()]
        after = normalized[match.end():end]
        external_before = EXTERNAL.search(before) is not None
        external_after = re.match(
            r"(?i)(?:\s*(?:C\.?F\.?R|U\.?S\.?C)\b|"
            r"(?:\s*\([a-z0-9]+\))*"
            r"(?:\s+and\s+\(?\d{4}(?:\([a-z0-9]+\))*)?"
            r"\s+of\s+(?:the\s+)?(?:social security act|act)\b)", after) is not None
        if external_before or external_after:
            if not omissions:
                omissions.append("An external legal citation is not included or independently verified.")
        else:
            internal_matches.append(match)
    referrals = [*REFERRAL.finditer(normalized), *INDIRECT_REFERENCE.finditer(normalized)]
    for referral in referrals:
        following = normalized[referral.end():referral.end() + 100]
        sentence = re.split(r"\.\s+(?=[A-Z])", following, maxsplit=1)[0]
        local = re.match(
            r"\s+(?:(?:above|below|preceding|following)\b|"
            r"(?:the\s+)?table\s+at\s+the\s+end\s+of\s+this\s+section\b)",
            sentence, re.IGNORECASE)
        if not local and not any(referral.start() <= item.start()
                                 < referral.end() + len(sentence) for item in matches):
            message = "A referenced document or passage could not be resolved automatically."
            if message not in omissions:
                omissions.append(message)
    identifiers = []
    for match in internal_matches:
        cursor = match.end()
        found = [match.group(1)]
        while continuation := LIST_TAIL.match(normalized[cursor:]):
            found.append(continuation.group(1))
            cursor += continuation.end()
        if RANGE_TAIL.match(normalized[cursor:]):
            raise EvidenceError("unparsed_reference",
                                f"NCD {identifier} has a section range requiring review.")
        for value in found:
            if value != identifier and value not in identifiers:
                identifiers.append(value)
    return identifiers, bool(authorities), historical, omissions


def structured_tables(page, lines, drawings, image_info):
    """Recognize only fully bounded text grids whose borders explain all drawings."""
    if image_info or len(drawings) < 4:
        return []
    if any(drawing["type"] != "f" or len(drawing["items"]) != 1
           or drawing["items"][0][0] != "re"
           or min(drawing["rect"].width, drawing["rect"].height) > 1
           for drawing in drawings):
        return []
    if (sum(drawing["rect"].width > 3 for drawing in drawings) < 2
            or sum(drawing["rect"].height > 3 for drawing in drawings) < 2):
        return []
    tables = page.find_tables().tables
    results = []
    edges = []
    for table in tables:
        if table.row_count < 2 or table.col_count < 2:
            return []
        rows = table.extract()
        if len(rows) != table.row_count:
            return []
        table_chars = [char for line in lines for char in line["chars"]
                       if table.bbox[0] <= (char["bbox"][0] + char["bbox"][2]) / 2 < table.bbox[2]
                       and table.bbox[1] <= (char["bbox"][1] + char["bbox"][3]) / 2 < table.bbox[3]
                       and char["c"].strip()]
        used = set()
        column_edges = None
        for row, values in zip(table.rows, rows):
            if len(row.cells) != table.col_count or len(values) != table.col_count:
                return []
            if any(cell is None or value is None for cell, value in zip(row.cells, values)):
                return []
            row_edges = [row.cells[0][0]] + [cell[2] for cell in row.cells]
            if column_edges is None:
                column_edges = row_edges
            elif any(abs(left - right) > 1 for left, right in zip(column_edges, row_edges)):
                return []
            for cell, value in zip(row.cells, values):
                x0, y0, x1, y1 = cell
                edges.append(cell)
                pieces = []
                for line in lines:
                    chars = [char for char in line["chars"]
                             if x0 <= (char["bbox"][0] + char["bbox"][2]) / 2 < x1
                             and y0 <= (char["bbox"][1] + char["bbox"][3]) / 2 < y1]
                    if chars:
                        pieces.append("".join(char["c"] for char in chars))
                        for char in chars:
                            if char["c"].strip():
                                if char["offset"] in used:
                                    return []
                                used.add(char["offset"])
                if " ".join(" ".join(pieces).split()) != " ".join(value.split()):
                    return []
        if not table_chars or {char["offset"] for char in table_chars} != used:
            return []
        results.append({"bbox": tuple(table.bbox), "rows": rows,
                        "columns": column_edges, "char_offsets": sorted(used)})
    if not results:
        return []
    for drawing in drawings:
        rect = drawing["rect"]
        mid_x = (rect.x0 + rect.x1) / 2
        mid_y = (rect.y0 + rect.y1) / 2
        on_edge = any(
            (rect.height <= 1 and (abs(mid_y - cell[1]) <= 1 or abs(mid_y - cell[3]) <= 1)
             and rect.x0 >= cell[0] - 1 and rect.x1 <= cell[2] + 1)
            or (rect.width <= 1 and (abs(mid_x - cell[0]) <= 1 or abs(mid_x - cell[2]) <= 1)
                and rect.y0 >= cell[1] - 1 and rect.y1 <= cell[3] + 1)
            for cell in edges
        )
        if not on_edge:
            return []
    return results


def page_graphics(page):
    """Record graphics and reliable text-line positions from the actual PDF."""
    drawings = page.get_drawings()
    images = page.get_images()
    image_info = page.get_image_info()
    lines = []
    offset = 0
    for block in page.get_text("rawdict")["blocks"]:
        for line in block.get("lines", []):
            chars = [char for span in line["spans"] for char in span["chars"]]
            text = "".join(char["c"] for char in chars)
            position = offset
            for char in chars:
                char["offset"] = position
                position += len(char["c"])
            lines.append({"start": offset, "end": offset + len(text), "text": text,
                          "bbox": tuple(line["bbox"]), "chars": chars})
            offset += len(text) + 1
    reconstructed = "".join(line["text"] + "\n" for line in lines)
    visible = [line for line in lines if line["text"].strip()]
    def follows(previous, current):
        delta = current["bbox"][1] - previous["bbox"][1]
        if delta > 0.01:
            return True
        # Bullet and enumeration markers are commonly emitted as a separate line.
        return (abs(delta) <= 0.01
                and re.fullmatch(r"\s*(?:(?:[•o-]|[a-zA-Z]|\d+)[.)]?|"
                                 r"[ivxlcdm]{1,6}\.|[a-z]\.\d+\.?)\s*",
                                 previous["text"], re.IGNORECASE) is not None
                and previous["bbox"][2] <= current["bbox"][0])

    ordered = all(follows(visible[index - 1], visible[index])
                  for index in range(1, len(visible)))
    tables = structured_tables(page, lines, drawings, image_info)
    if tables:
        collapsed = []
        seen_tables = set()
        for line in visible:
            x = (line["bbox"][0] + line["bbox"][2]) / 2
            y = (line["bbox"][1] + line["bbox"][3]) / 2
            owners = [index for index, table in enumerate(tables)
                      if table["bbox"][0] <= x < table["bbox"][2]
                      and table["bbox"][1] <= y < table["bbox"][3]]
            if len(owners) > 1:
                tables = []
                break
            if owners:
                if owners[0] not in seen_tables:
                    collapsed.append({"bbox": tables[owners[0]]["bbox"], "text": "<table>"})
                    seen_tables.add(owners[0])
            else:
                if any(table["bbox"][1] <= y < table["bbox"][3] for table in tables):
                    tables = []
                    break
                collapsed.append(line)
        if tables and len(seen_tables) == len(tables):
            ordered = all(follows(collapsed[index - 1], collapsed[index])
                          for index in range(1, len(collapsed)))
        else:
            tables = []

    def text_underline(drawing):
        rectangle = drawing["rect"]
        if (drawing["type"] != "f" or len(drawing["items"]) != 1
                or drawing["items"][0][0] != "re"
                or not (4 <= rectangle.width and 0 < rectangle.height <= 1)):
            return False
        for line in visible:
            bbox = line["bbox"]
            if not (bbox[1] <= rectangle.y0 and 0 <= bbox[3] - rectangle.y1 <= 4):
                continue
            chars = [char for char in line["chars"]
                     if rectangle.x0 <= (char["bbox"][0] + char["bbox"][2]) / 2 <= rectangle.x1]
            while chars and chars[0]["c"].isspace():
                chars.pop(0)
            while chars and chars[-1]["c"].isspace():
                chars.pop()
            if (chars and abs(chars[0]["bbox"][0] - rectangle.x0) <= 1
                    and abs(chars[-1]["bbox"][2] - rectangle.x1) <= 1):
                return True
        return False

    return {
        "images": len(images), "drawings": len(drawings),
        "layout_verified": reconstructed == page.get_text("text") and ordered,
        "height": page.rect.height,
        "lines": [{key: value for key, value in line.items() if key != "chars"} for line in visible],
        "image_rects": [tuple(image["bbox"]) for image in image_info],
        "unknown_images": bool(images and not image_info),
        "tables": tables,
        "drawing_rects": [{"bbox": tuple(drawing["rect"]),
                           "text_underline": text_underline(drawing)}
                          for drawing in drawings],
    }


def snapshot_graphics(sections):
    """Inventory graphics from the hashed source PDFs, not extracted text."""
    graphics = {}
    documents = {part: document for part, _, _, document in sections}
    for part, document in documents.items():
        with pymupdf.open(audit.SNAPSHOTS / document["file"]) as pdf:
            for index, page in enumerate(pdf):
                graphics[(part, index + 1)] = page_graphics(page)
    return graphics


def section_graphics(graphic, first, last, page_text):
    """Return whether a slice has unreviewed graphics, or None if indeterminate."""
    if not graphic.get("layout_verified"):
        return None
    lines = graphic["lines"]
    for offset in (first, last):
        for line in lines:
            if line["start"] < offset < line["end"]:
                split = offset - line["start"]
                if line["text"][:split].strip() and line["text"][split:].strip():
                    return None
    previous = [line for line in lines if line["end"] <= first]
    following = [line for line in lines if line["start"] >= last]
    top = previous[-1]["bbox"][1] if previous else 0
    bottom = following[0]["bbox"][3] if following else graphic["height"]
    if top >= bottom or first < 0 or last > len(page_text) or first > last:
        return None
    if graphic["unknown_images"]:
        return None
    for rectangle in graphic["image_rects"]:
        if rectangle[3] > top and rectangle[1] < bottom:
            return True
    for drawing in graphic["drawing_rects"]:
        rectangle = drawing["bbox"]
        if rectangle[3] > top and rectangle[1] < bottom and not drawing["text_underline"]:
            return True
    return False


class SectionCatalog:
    def __init__(self, sections, graphics, reviews=()):
        self.sections = sections
        self.graphics = copy.deepcopy(graphics)
        self.by_key = defaultdict(list)
        self.by_id = defaultdict(list)
        self.baseline = {}
        self.reviews = {(item["part"], item["section_id"]): copy.deepcopy(item)
                        for item in reviews}
        for part, section, pages, document in sections:
            key = (part, section["id"])
            self.by_key[key].append((section, pages, document))
            self.by_id[section["id"]].append(key)
            self.baseline[key] = fingerprint(section, pages, document)

    def source(self, key):
        records = self.by_key.get(key, [])
        if len(records) != 1 or len(self.by_id.get(key[1], [])) != 1:
            raise EvidenceError("ambiguous_reference",
                                f"NCD {key[1]} is missing or not uniquely identified.")
        section, pages, document = records[0]
        if fingerprint(section, pages, document) != self.baseline[key]:
            raise EvidenceError("source_changed", f"NCD {key[1]} source metadata or text changed.")
        status = section["policy_status"]
        if (status["value"] != "unknown" or not status["snapshot_answering_allowed"]
                or status["current_policy_presentation_allowed"]):
            raise EvidenceError("retired_or_invalid_status",
                                f"NCD {key[1]} is retired/removed or has invalid status metadata.")
        fragments = list(audit.section_page_texts(section, pages))
        if not fragments:
            raise EvidenceError("incomplete_text", f"NCD {key[1]} has no extracted text.")
        expected_pages = list(range(section["start"]["pdf_page"],
                                    section["end_exclusive"]["pdf_page"] + 1))
        if section["end_exclusive"]["offset"] == 0:
            expected_pages.pop()
        if [page for page, _ in fragments] != expected_pages:
            raise EvidenceError("incomplete_text", f"NCD {key[1]} has missing page text.")
        digest = hashlib.sha256(json.dumps(fragments, ensure_ascii=False,
                                            separators=(",", ":")).encode()).hexdigest()
        review = self.reviews.get(key)
        graphic_reviewed = bool(review and document["sha256"] == review["pdf_sha256"]
                                and digest == review["page_fragments_sha256"]
                                and expected_pages == review["pdf_pages"])
        rendered = []
        for number, text in fragments:
            page = pages[number - 1]
            graphic = self.graphics.get((key[0], number))
            if (page["pdf_page"] != number or text not in page["text"] or graphic is None
                    or page["image_count"] != graphic["images"]):
                raise EvidenceError("incomplete_text", f"NCD {key[1]} page {number} is unverified.")
            flowchart = key == (4, "280.3") and number == 106
            if flowchart:
                if text.strip() or graphic["images"] != 1 or graphic["drawings"]:
                    raise EvidenceError("incomplete_text", "NCD 280.3 flowchart page changed.")
                rendered.append({"pdf_page": number, "text": text, "flowchart_only": True})
                continue
            first = section["start"]["offset"] if number == section["start"]["pdf_page"] else 0
            last = (section["end_exclusive"]["offset"]
                    if number == section["end_exclusive"]["pdf_page"] else len(page["text"]))
            has_graphics = bool(graphic["images"] or graphic["drawings"] or
                                graphic.get("image_rects"))
            graphic_issue = (section_graphics(graphic, first, last, page["text"])
                             if has_graphics or not text.strip() else False)
            tables = graphic.get("tables", [])
            table_ok = bool(tables and graphic.get("layout_verified")
                            and not graphic["images"] and not graphic.get("image_rects")
                            and not graphic.get("unknown_images")
                            and all(first <= position < last for table in tables
                                    for position in table["char_offsets"]))
            empty_boundary = (not text.strip() and number == section["end_exclusive"]["pdf_page"]
                              and first == 0 and last > 0 and graphic_issue is False
                              and any(line["start"] >= last
                                      for line in graphic.get("lines", [])))
            page_output = {"pdf_page": number, "text": text}
            page_omissions = []
            if not text.strip() and not empty_boundary:
                page_omissions.append("No written text was extracted from this section page.")
            if has_graphics and graphic_issue is not False and not (graphic_reviewed or table_ok):
                page_omissions.append(
                    "This page contains an image or unclassified graphic that is not represented "
                    "reliably in the written text; inspect the PDF.")
            if graphic.get("layout_verified") is False and not graphic_reviewed:
                page_omissions.append("Reading order or table relationships on this page are uncertain.")
            if page_omissions:
                page_output["omissions"] = page_omissions
            if table_ok:
                page_output["tables"] = []
                for table in tables:
                    continuation = None
                    if table["bbox"][1] < 60:
                        previous = rendered[-1] if rendered else {}
                        previous_graphic = self.graphics.get((key[0], number - 1), {})
                        matches = [prior for prior in previous_graphic.get("tables", [])
                                   if prior["bbox"][3] >= previous_graphic.get("height", 0) - 60
                                   and len(prior["columns"]) == len(table["columns"])
                                   and all(abs(a - b) <= 1 for a, b
                                           in zip(prior["columns"], table["columns"]))]
                        if previous.get("pdf_page") != number - 1 or len(matches) != 1:
                            page_output.setdefault("omissions", []).append(
                                "A table continuation could not be linked to its prior page.")
                            continue
                        continuation = number - 1
                    page_output["tables"].append({
                        "bbox": table["bbox"], "rows": table["rows"],
                        "continued_from_pdf_page": continuation,
                    })
            rendered.append(page_output)
        body = "\n".join(fragment["text"] for fragment in rendered)
        if not body.strip():
            raise EvidenceError("incomplete_text", f"NCD {key[1]} has no extracted written text.")
        refs, cited_authority, historical_ids, omissions = references(body, key[1])
        historical = []
        for identifier in historical_ids:
            targets = self.by_id.get(identifier, [])
            if len(targets) != 1 or len(self.by_key[targets[0]]) != 1:
                raise EvidenceError("missing_or_ambiguous_reference",
                                    f"NCD {key[1]} has an ambiguous historical NCD {identifier}.")
            old_key = targets[0]
            old, old_pages, old_document = self.by_key[old_key][0]
            if fingerprint(old, old_pages, old_document) != self.baseline[old_key]:
                raise EvidenceError("source_changed", f"Historical NCD {identifier} metadata changed.")
            historical.append({"part": old_key[0], "section_id": identifier,
                               "status": old["policy_status"]["value"],
                               "replacements": old["policy_status"]["replacements"],
                               "source_url": old_document["source_url"],
                               "pdf_page": old["start"]["pdf_page"]})
        return ({"part": key[0], "section_id": key[1], "title": section["title"],
                 "source_url": document["source_url"], "pages": rendered,
                 "cited_statutory_authority": cited_authority,
                 "historical_references": historical, "omissions": omissions}, refs)

    def resolve(self, keys):
        pending = list(keys)
        roots = set(keys)
        seen = set()
        result = []
        while pending:
            key = pending.pop(0)
            if key in seen:
                continue
            try:
                section, refs = self.source(key)
            except EvidenceError as error:
                if key not in roots:
                    raise EvidenceError("dependency_" + error.code,
                                        f"Referenced {error}") from error
                raise
            seen.add(key)
            result.append(section)
            for identifier in refs:
                targets = self.by_id.get(identifier, [])
                if len(targets) != 1:
                    section["omissions"].append(
                        f"Referenced NCD {identifier} is missing or ambiguous in this snapshot; "
                        "its contents are not included.")
                    continue
                target_key = targets[0]
                target_records = self.by_key.get(target_key, [])
                if len(target_records) == 1 and target_records[0][0]["policy_status"]["value"] == "retired":
                    old, old_pages, old_document = target_records[0]
                    if fingerprint(old, old_pages, old_document) != self.baseline[target_key]:
                        raise EvidenceError("source_changed",
                                            f"Referenced NCD {identifier} metadata changed.")
                    section["historical_references"].append({
                        "part": target_key[0], "section_id": identifier,
                        "status": "retired", "replacements": old["policy_status"]["replacements"],
                        "source_url": old_document["source_url"],
                        "pdf_page": old["start"]["pdf_page"],
                    })
                    section["omissions"].append(
                        f"Referenced NCD {identifier} is marked retired or removed and is not included.")
                    continue
                pending.append(targets[0])
        return result
