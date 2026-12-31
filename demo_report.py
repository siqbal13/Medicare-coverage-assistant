#!/usr/bin/env python3
"""Reproduce the manually reviewed seven-question report from saved evidence."""

import json

import answers
import audit

STATUS = ("**Status:** CMS manual snapshot dated 2026-12-23; not marked retired "
          "and not independently verified as current.")


def build_report(results, sections):
    if [item["question"] for item in results["questions"]] != answers.SAMPLE_QUESTIONS:
        raise ValueError("Saved demonstration questions do not match")
    section_map = {(part, section["id"]): (section, pages, doc)
                   for part, section, pages, doc in sections}
    expected = [(4, "280.3"), (1, "70.2.1"), (1, "30.3.3"),
                (2, "160.27"), (4, "220.6.17")]
    for item, key in zip(results["questions"][:5], expected):
        selected = {(p["part"], p["section_id"]) for p in item["result"]["passages"]}
        if item["result"]["status"] != "evidence" or key not in selected:
            raise ValueError(f"Saved demonstration does not select NCD {key[1]}")
        for passage in item["result"]["passages"]:
            section, pages, doc = section_map[(passage["part"], passage["section_id"])]
            if (section["policy_status"]["value"] != "unknown"
                    or passage["source_url"] != doc["source_url"]
                    or not any(number == passage["pdf_page"] and passage["text"] in text
                               for number, text in audit.section_page_texts(section, pages))):
                raise ValueError("Saved selection is not a verified, non-retired section passage")
    if any(item["result"]["status"] != "abstained" for item in results["questions"][5:]):
        raise ValueError("Saved unsupported examples did not abstain")

    def quote(part, identifier, page, first, last=None, before=None, historical=False):
        section, pages, doc = section_map[(part, identifier)]
        expected_status = "retired" if historical else "unknown"
        if section["policy_status"]["value"] != expected_status:
            raise ValueError(f"Unexpected status for NCD {identifier}")
        source = next((text for number, text in audit.section_page_texts(section, pages)
                       if number == page), None)
        if source is None or source.count(first) != 1:
            raise ValueError(f"Quote start is missing or ambiguous in NCD {identifier}, page {page}")
        start = source.index(first)
        if before is not None:
            end = source.index(before, start + len(first))
        else:
            if last is None:
                raise ValueError("Quote must have an end marker")
            end = source.index(last, start) + len(last)
        text = source[start:end].rstrip()
        if text not in pages[page - 1]["text"]:
            raise ValueError("Quote does not match the cited PDF page")
        return (f"NCD {identifier}, [Part {part}, PDF page {page}]"
                f"({doc['source_url']}#page={page}):\n\n```text\n{text}\n```\n")

    historical = section_map[(4, "220.6.2")][0]["policy_status"]
    if historical["value"] != "retired" or not any(
            item["section_id"] == "220.6.17" for item in historical["replacements"]):
        raise ValueError("Historical NCD replacement is not supported by the snapshot")

    lines = [
        "# Seven sample answers: CMS manual snapshot", "",
        "**Not medical advice or an individual eligibility decision.** Each answer describes "
        "the CMS manual snapshot retrieved 2026-12-23, not independently verified as current. "
        "PDF page numbers are physical PDF positions; live CMS PDFs may change. Review the "
        "complete linked sections, including their conditions and limitations.", "",
        "**How produced:** Gemini selected evidence, not the wording below. The concise "
        "answers and supporting passages were manually curated from the selected sections and "
        "checked against the saved PDF text. The initial four selections used section-aware "
        "chunks; the lung-cancer example was rechecked with expanded page context after an "
        "initial abstention. Six Gemini requests were used for this demonstration; a later "
        "separate live-backend check was not used to write it. The two unrelated examples "
        "were assessed locally; the passport question was rechecked locally after correcting "
        "an overbroad first-person guard. No new Gemini request was made for this report. "
        "Quote matching verifies source location, not completeness or current applicability.", "",
        f"## 1. {answers.SAMPLE_QUESTIONS[0]}", "",
        STATUS, "",
        "**Answer:** The snapshot describes mobility assistive equipment as reasonable and "
        "necessary for beneficiaries whose mobility deficit impairs everyday activities in "
        "customary home locations. Its written criteria also consider whether the home "
        "environment supports wheelchair use, including layout, surfaces and obstacles. "
        "The full section contains additional device-specific and safety criteria.", "",
        quote(4, "280.3", 102, "Effective May 5, 2005, CMS finds",
              "customary locations within the home."),
        quote(4, "280.3", 104, "6.  Does the beneficiary’s typical environment",
              "render MAE unusable in the beneficiary’s home."),
        "[Part 4 PDF page 106: NCD 280.3 flowchart]"
        "(https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/"
        "ncd103c1_part4.pdf#page=106) is linked for reference only; it is not used to "
        "make an individual eligibility decision.", "",
        f"## 2. {answers.SAMPLE_QUESTIONS[1]}", "",
        STATUS, "",
        "**Answer:** The snapshot describes a physician-service foot evaluation no more than "
        "once every six months for a documented diagnosis of diabetic sensory neuropathy "
        "with loss of protective sensation, provided the beneficiary has not seen a foot "
        "care specialist for another reason in the interim. The section specifies sensory "
        "testing and further diagnostic and examination requirements.", "",
        quote(1, "70.2.1", 119, "Effective for services furnished on or after July 1, 2002",
              "Institute of Diabetes and Digestive and Kidney Diseases guidelines."),
        f"## 3. {answers.SAMPLE_QUESTIONS[2]}", "",
        STATUS, "",
        "**Answer:** The snapshot describes up to 12 visits in 90 days for chronic low back "
        "pain meeting its definition: at least 12 weeks, nonspecific without an identifiable "
        "systemic cause, and not associated with surgery or pregnancy. It describes eight "
        "additional sessions when the patient improves, at most 20 annually, and discontinuation "
        "if the patient is not improving or is regressing. Provider qualification and "
        "supervision requirements also apply as specified in the section.", "",
        quote(1, "30.3.3", 105, "Effective for services performed on or after January, 21, 2020",
              "associated with metastatic, inflammatory, infectious, etc. disease);"),
        quote(1, "30.3.3", 106, "o not associated with surgery; and,",
              "Treatment must be discontinued if the patient is not improving or is regressing."),
        quote(1, "30.3.3", 106, "Auxiliary personnel furnishing acupuncture",
              "§§ 410.26 and 410.27."),
        f"## 4. {answers.SAMPLE_QUESTIONS[3]}", "",
        STATUS, "",
        "**Answer:** The snapshot states that TENS for chronic low back pain is not "
        "reasonable and necessary under the cited general coverage provision. It also "
        "describes a separate research-study coverage provision requiring an approved "
        "study and other conditions, and says that provision expires three years after "
        "the decision's website publication. The snapshot alone does not establish "
        "whether any such study coverage is currently available.", "",
        quote(2, "160.27", 80, "TENS is not reasonable and necessary",
              "1862(a)(1)(A) of the Act."),
        quote(2, "160.27", 78, "In order to support additional research",
              "requirements below."),
        f"## 5. {answers.SAMPLE_QUESTIONS[4]}", "",
        STATUS, "",
        "**Answer:** In the snapshot's oncology table, both small-cell and non-small-cell "
        "lung cancer are marked “Cover” for initial and subsequent treatment strategies. "
        "The same section describes conditions for one initial study, including biopsy-proven "
        "or strongly suspected cancer and the treating physician's determination for specified "
        "purposes. It describes three subsequent scans after initial therapy, with the "
        "Medicare Administrative Contractor determining coverage beyond three. The table "
        "headings are on [Part 4 PDF page 48]"
        "(https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/"
        "ncd103c1_part4.pdf#page=48); the lung-cancer rows continue on page 49. "
        "Consult the PDF table and full section for all conditions.", "",
        quote(4, "220.6.17", 49, "Non-small cell lung", before="Ovary"),
        quote(4, "220.6.17", 49, "Small cell lung", before="Soft tissue sarcoma"),
        quote(4, "220.6.17", 47, "Therefore, CMS continues to nationally cover one FDG PET study",
              "for the following therapeutic purposes related to the initial anti-tumor treatment strategy:"),
        quote(4, "220.6.17", 48, "Three FDG PET scans are nationally covered",
              "cancer therapy shall be determined by the MACs."),
        "**Historical notice:** NCD 220.6.2 is retired/removed, not current policy. "
        "Its source explicitly names NCD 220.6.17 as its replacement.", "",
        quote(4, "220.6.2", 43, "Please note section 220.6.2",
              "220.6.17 effective April 3, 2009.", historical=True),
        f"## 6. {answers.SAMPLE_QUESTIONS[5]}", "",
        "**I don't know.** Passport renewal is outside the CMS manual snapshot; "
        "no sufficiently relevant passage was found locally.", "",
        f"## 7. {answers.SAMPLE_QUESTIONS[6]}", "",
        "**I don't know.** This question is outside the CMS manual snapshot; "
        "no sufficiently relevant passage was found locally.", "",
    ]
    return "\n".join(lines)


def main():
    results = json.loads((audit.ROOT / "reports" / "milestone-3-results.json").read_text(
        encoding="utf-8"))
    sections, _ = answers.verified_sections()
    report = build_report(results, sections)
    path = audit.ROOT / "reports" / "milestone-3.md"
    path.write_text(report, encoding="utf-8")
    print(f"Wrote {path} without model requests.")


if __name__ == "__main__":
    main()
