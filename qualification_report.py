#!/usr/bin/env python3
"""Reproduce the offline, heuristic section-qualification inventory."""

import json
from collections import Counter, defaultdict

import answers
import audit
import section_catalog


QUESTION = "What does the CMS manual say about this section?"
REPORT = audit.ROOT / "reports" / "milestone-3-section-qualification.md"
REASONS = {
    "eligible": "Selectable with no detected omission",
    "eligible_with_omissions": "Selectable with detected omitted or uncertain material",
    "retired_or_invalid_status": "Root section retired/removed or has invalid status metadata",
    "incomplete_text": "Root or referenced section has no extractable written text",
    "unparsed_reference": "A numbered section range cannot be resolved",
    "ambiguous_reference": "Root section identity is missing or ambiguous",
    "source_changed": "Root source metadata or text changed after verification",
    "context_limit": "Section and its detected dependencies exceed the example prompt limit",
}


def build_report(sections, catalog):
    results = defaultdict(list)
    for part, section, _, _ in sections:
        key = (part, section["id"])
        try:
            candidate = answers.candidate_for_section(catalog, key, "p1")
            size = len(answers.selector_prompt(QUESTION, [candidate]).encode("utf-8"))
            if size > section_catalog.MAX_CONTEXT_BYTES:
                reason, detail = "context_limit", f"Example prompt is {size:,} bytes."
            else:
                warned = any(
                    item["omissions"] or item["cited_statutory_authority"]
                    or any(page.get("omissions") or page.get("flowchart_only")
                           for page in item["pages"])
                    for item in candidate["sections"])
                reason = "eligible_with_omissions" if warned else "eligible"
                detail = f"Example prompt is {size:,} bytes."
        except section_catalog.EvidenceError as error:
            reason, detail = error.code, str(error)
        results[reason].append((part, section["id"], detail))

    counts = Counter({reason: len(items) for reason, items in results.items()})
    selectable = counts["eligible"] + counts["eligible_with_omissions"]
    lines = [
        "# Milestone 3: offline section qualification", "",
        "Reproduce without a model, API request, or download: "
        "`.venv/bin/python qualification_report.py` (run from the repository root).", "",
        f"**{len(sections)} numbered snapshot sections; {selectable} can be sent as written-text "
        f"candidates for the example question; {len(sections) - selectable} cannot.** "
        f"Of the candidates, {counts['eligible']} have no detected omission and "
        f"{counts['eligible_with_omissions']} carry an omission or uncertainty warning.",
        "These are mechanical screening results, not proof that a section answers any question, "
        "that extraction and detected references are complete, or that its policy is current. "
        "All non-retired text is from the CMS snapshot retrieved 2026-12-23, not marked retired "
        "and not independently verified as current.", "",
        f"The example question is “{QUESTION}” with one root section and its detected recursive "
        f"dependencies. The full serialized selector prompt must fit "
        f"{section_catalog.MAX_CONTEXT_BYTES:,} UTF-8 bytes; a different question or multiple "
        "candidates can change whether it fits. Actual retrieval and the model's selection "
        "can further reduce the results.", "",
        "Outcomes are counted once per root section. Detected referenced Chapter 1 sections "
        "are included recursively where available; missing, ambiguous or retired references "
        "are flagged, and retired sections are not included as current text. Graphics outside "
        "a section and exact text underlines are ignored only when PDF geometry supports that "
        "distinction. Bounded text tables may be reconstructed with their row and column "
        "positions; uncertain graphics and reading order are flagged and linked to the PDF. "
        "Part 4 page 106 is linked as an image-only flowchart and is not used for individual "
        "eligibility. External statutes, regulations, manuals and guidelines are not included; "
        "a warning accompanies detected references.", "",
        "**Limitations:** Section boundaries, retirement detection, reference recognition, "
        "graphic classification, reading order, tables, relevance and the missing-material "
        "guard are heuristic. The selector is instructed to abstain when omitted content is "
        "needed, but this cannot be guaranteed or verified without a live model evaluation. "
        "A candidate is not an answer and may still require abstention. The reference scanner "
        "can miss unrecognized forms; no result proves semantic or extraction completeness. "
        "Compare the cited PDF and any external sources before relying on text. "
        "The program does not produce a medical or individual-coverage decision.", "",
        "| First outcome | Sections |",
        "|---|---:|",
    ]
    order = lambda value: (value not in ("eligible", "eligible_with_omissions"), value)
    for reason in sorted(results, key=order):
        if reason.startswith("dependency_"):
            label = "Referenced section: " + REASONS.get(
                reason.removeprefix("dependency_"),
                reason.removeprefix("dependency_")).removeprefix("Root section ")
        else:
            label = REASONS.get(reason, reason)
        lines.append(f"| {label} | {counts[reason]} |")
    for reason in sorted(results, key=order):
        lines.extend(["", f"## {reason} ({counts[reason]})", ""])
        for part, identifier, detail in results[reason]:
            if reason in ("eligible", "eligible_with_omissions"):
                lines.append(f"- Part {part}, NCD {identifier}")
            else:
                lines.append(f"- Part {part}, NCD {identifier}: {detail}")
    return "\n".join(lines) + "\n"


def main():
    sections, _ = answers.verified_sections()
    reviews = json.loads((audit.ROOT / "data" / "reviewed_sections.json").read_text(
        encoding="utf-8"))["sections"]
    catalog = section_catalog.SectionCatalog(
        sections, section_catalog.snapshot_graphics(sections), reviews)
    REPORT.write_text(build_report(sections, catalog), encoding="utf-8")
    print(f"Wrote {REPORT}")


if __name__ == "__main__":
    main()
