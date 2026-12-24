# Seven-question live ID-only review

The five questions with local candidates were sent once each to Gemini
3.5 Flash-Lite; all five requests returned HTTP 200. There were **no retries**.
The two unrelated questions abstained locally without a provider request.
The application displays verified stored source text, not model-written
answers. The full actual output, including selected sections, page links and
warnings, is in the Git-ignored local file
`.cache/gemini-seven-question-evidence.md`. Submitted prompts, raw responses
and validation outcomes are in
`.cache/gemini-seven-question-diagnostics.json`.

**Pass** below means the final result has the expected root section as
evidence, or, for unrelated questions, correctly abstains locally. It is not
proof that an answer is semantically complete or medically correct. Sections
are from the CMS snapshot retrieved 2026-12-23, not marked retired and not
independently verified as current. PDF page numbers are physical PDF pages.
Read the complete linked evidence and outside sources; this is not medical
advice or an individual coverage decision.

## 1. Mobility equipment and wheelchair use in the home

**Pass, mechanically:** Gemini selected supplied ID `p1`; validation accepted
the ID and the final output includes NCD 280.3. One excerpt from
[Part 4, PDF page 102](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=102):

> "reasonable and necessary for beneficiaries who have a personal mobility deficit sufficient to"
> ... "impair their participation in mobility-related activities of daily living (MRADLs) such as"
> ... "toileting, feeding, dressing, grooming, and bathing in customary locations within the home."

**Warnings:** The detected reference closure contains 26 sections and flags
unavailable external sources, missing and retired references, and uncertain
graphics or reading order. The [page 106 flowchart](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=106)
is image-only and is linked for reference, not used to determine individual
eligibility. This excerpt is not a complete list of conditions.

## 2. Foot exams for diabetic sensory neuropathy and loss of protective sensation

**Pass, mechanically:** Gemini selected supplied ID `p1`; validation accepted
it and the final output includes NCD 70.2.1. From
[Part 1, PDF page 119](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=119):

> "service, an evaluation (examination and treatment) of the feet no more often than every"
> ... "six months for individuals with a documented diagnosis of diabetic sensory neuropathy"
> ... "and LOPS, as long as the beneficiary has not seen a foot care specialist for some other"
> ... "reason in the interim."

**Warnings:** External testing guidelines and regulations are not included;
the section contains further conditions and examination requirements.

## 3. Acupuncture for chronic low back pain

**Pass, mechanically:** Gemini selected supplied IDs `p1` and `p2`;
validation accepted both and the final output includes NCD 30.3.3 and
NCD 30.3. From NCD 30.3.3,
[Part 1, PDF page 106](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=106):

```text
No more than 20 acupuncture treatments may be administered annually.
```

**Warnings:** Other visit, diagnosis, improvement, provider and supervision
conditions apply. External provider and supervision requirements are not
included. The excerpt is not a complete list of conditions.

## 4. TENS for chronic low back pain

**Fail:** The answer was **“I don't know.”** Gemini selected supplied ID
`p1`, corresponding to NCD 160.27; ID validation passed, but the application
rejected the selection at its independent local relevance threshold, so no
section was cited as final evidence. The checked page-79 passage scored
approximately 0.137 against the 0.45 threshold.

**Warnings:** The selected candidate flagged missing NCD 160.3 and 150.4,
retired references and external material. The model's selection is not an
accepted answer; the score is a heuristic, not proof of irrelevance.

## 5. FDG PET for lung cancer

**Fail:** The answer was **“I don't know.”** Gemini selected supplied ID
`p1`, corresponding to NCD 220.6.17; ID validation passed, but the independent
local relevance check rejected it, so no section was cited as final evidence.
The checked page-49 passage scored approximately 0.291 against the 0.45
threshold.

**Warnings:** The section includes a meaningful table reconstructed from page
layout; the reconstruction must be checked against the PDF. The score is a
heuristic, not proof of irrelevance.

## 6. United States passport renewal

**Pass, locally:** **“I don't know.”** No sufficiently relevant snapshot
passage was found; there was no citation and no provider request.

## 7. Winner of the 2024 World Series

**Pass, locally:** **“I don't know.”** No sufficiently relevant snapshot
passage was found; there was no citation and no provider request.

The model's ID choices, retrieval, section boundaries, missing-material guard,
reference recognition, retirement detection and relevance threshold are
heuristics. In particular, they cannot guarantee that omitted material is
unnecessary to answer. The first three results therefore pass only the
mechanical checks above; their complete substantive correctness is unverified.
