# Milestone 3: offline source review

No model request or download was made for this review. These are local
retrieval candidates, **not answers or model selections**. The previously
manually curated answers and exact supporting passages are in the
[seven-question report](milestone-3.md); they are not output from the new
ID-only selector. The snapshot was retrieved 2026-12-23. Sections not marked
retired are not independently verified as current. PDF links use physical
1-based page numbers; live CMS PDFs can differ from the saved snapshot.

## What triggered graphics checks?

1. [Part 1, PDF page 118](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=118):
   thin underlines appear in NCD 70.2 above the NCD 70.2.1 heading. They are
   outside the latter section, not missing 70.2.1 content.
2. [Part 1, PDF page 119](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=119):
   the line under the printed CFR citation in NCD 70.2.1 is a text underline,
   not a standalone diagram. The cited regulation and NIDDK guidelines remain
   outside the snapshot and are flagged as such.
3. [Part 4, PDF page 48](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=48)
   and [page 49](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=49):
   NCD 220.6.17 contains a meaningful oncology table. Borders alone are not
   coverage rules, but column relationships are substantive. The application
   labels its geometry-based table reconstruction and links both pages; it
   does not represent that reconstruction as a verbatim quotation.

The separate [NCD 280.3 flowchart on Part 4 PDF page 106](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=106)
is an image and is not included as written text. It is linked only for
reference, not for individual eligibility decisions. Uncertain graphics are
flagged rather than silently classified as decorative.

## Qualification count

For the example question and Gemini's local 196,608-byte prompt budget, **351
of 394** numbered snapshot sections can be supplied as candidates: 156 without
a detected omission and 195 with an omission or uncertainty warning. The
remaining 43 are marked retired or removed in the snapshot.
These are mutually exclusive first outcomes for this run, not a count of
answerable questions or current policies. The per-section listing and
reproducible method are in the [qualification report](milestone-3-section-qualification.md).
Other questions, multiple candidates, the smaller Ollama budget, or different
source integrity failures can change the outcome.

## Five original questions: local retrieval only

| Question | Retrieved root sections | Important limitations |
|---|---|---|
| Mobility equipment and wheelchair use in the home | 280.3, 280.15 | 280.3 includes 26 detected sections; the image-only flowchart, uncertain table reading order, external sources and missing or retired references are flagged. See [PDF page 102](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=102). |
| Foot exams for diabetic sensory neuropathy and loss of protective sensation | 70.2.1, 160.23, 70.2, 290.1 | 70.2.1's external testing guidelines and regulations are not included. Other retrieved sections are candidates, not verified answers. See [PDF page 119](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=119). |
| Acupuncture for chronic low back pain | 30.3.3, 30.3, 30.3.2, 30.3.1 | 30.3.3 cites outside provider and supervision requirements; they are not included. See [PDF pages 105–106](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part1.pdf#page=105). |
| TENS for chronic low back pain | 160.27 | Five detected sections are included; external sources and missing NCD 160.3 and 150.4 are flagged. The written research-coverage provision has an expiration condition; the snapshot does not establish current availability. See [PDF page 78](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part2.pdf#page=78). |
| FDG PET for lung cancer | 220.6.17 | Its meaningful table is mechanically reconstructed, not quoted as a verified table. Compare [PDF pages 48–49](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=48) and all conditions in the section. |

Detected references are followed recursively, and unavailable or retired
references are identified rather than silently presented as current. The
selector is instructed to abstain when omitted content is needed; explicit
questions about certain missing material are also screened locally. **Neither
mechanism can reliably establish semantic sufficiency in every case.** The
reference scanner, source boundaries, graphic and table classification,
retirement detection, relevance threshold, and extraction are heuristic:
false positives and missed material are possible. Even a candidate without a
detected warning is not proof of completeness or relevance. Compare the full
PDF and relevant outside sources; this prototype is not a medical or
individual-coverage decision.
