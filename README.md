# Medicare coverage assistant

This repository contains a CMS Pub. 100-03 Chapter 1 snapshot, extraction
audit, local retrieval comparison, and an experimental evidence-selection
prototype. It does not determine coverage or provide medical advice. Review
[the audit report](reports/milestone-1.md) and
[sample extracted pages](reports/sample-pages.md).

## Reproduce the audit

Python 3.10+ and network access to the public CMS site are needed. From the
repository root:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python audit.py
.venv/bin/python -m unittest discover -s tests
```

The committed snapshots and `data/snapshots/manifest.json` record source and
resolved URLs, UTC retrieval time, HTTP metadata, SHA-256, page count, PDF
header and embedded document metadata. `audit.py` checks the hashes before
processing. To intentionally replace the snapshots with the current CMS files,
run `.venv/bin/python acquire.py --force`, then rerun the audit. Without
`--force`, acquisition refuses to overwrite an existing snapshot. A fresh
download can change the evidence and must be reviewed again.

The output contains one JSON record per physical PDF page, plus section
boundaries and comparison details in `data/extracted/`. Page and character
coordinates are explained in the report. The scripts use the known TOC page
ranges for the included snapshots; verify those ranges and update `TOC_PAGES`
if refreshing the PDFs changes their layout. The transmittal appendix is
identified by its heading. Numbered body headings are identified heuristically
using their TOC title or revision line; missing, additional, duplicate,
ambiguous and dissimilar entries require manual investigation. This is not a
proof that all text, reading order, tables or boundaries were captured. In
particular, the image-only flowchart on Part 4 PDF page 106 is not extracted:
no OCR or image interpretation is performed.

Use the included PDF snapshot and hash for stable comparison. Links to the CMS
site refer to the current live files, which can later differ from the snapshots.

The body section list includes section 70.2.1, even though it is absent from the
Part 1 table of contents. Every section records `policy_status`: explicit
section-specific retirement/removal markings yield `retired`; otherwise it is
`unknown`, not verified current. Evidence, explicitly named replacements, and
source referrals retain the source PDF page. Retired or removed sections must
never be presented as current policy. Other sections may be quoted as text
from the CMS manual snapshot dated 2026-12-23, not marked retired and not
independently verified as current. Detection is conservative and may miss
unrecognized wording; no component may treat a missing marker as verification
of currency.

For NCD 280.3, the saved written text is the source for any later answer; link
to [Part 4 PDF page 106](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=106)
for the image-only flowchart. Do not use the flowchart to determine an
individual's eligibility.

## Milestone 2: retrieval comparison

Install the extra local embedding runtime and run the comparison:

```sh
.venv/bin/python -m pip install -r requirements-retrieval.txt
.venv/bin/python retrieval.py
.venv/bin/python -m unittest discover -s tests
```

The first run downloads the public ONNX embedding model at a pinned revision
into the ignored `.cache/` directory; inference is local. The output is
`reports/milestone-2.md` and `reports/milestone-2-results.json`, including
model-file hashes, chunk provenance, scores, and source status. The report
describes the chunk sizes and ranking settings. Retrieval results are for
comparison only; unknown and retired statuses are not eligible for presentation
as current policy. No individual eligibility decision is made.
Both strategies attach the section heading to every embedded chunk. Source
passage text remains separately available with page provenance.

## Milestone 3: experimental cited section selection

The prototype embeds locally with the section-aware strategy, excludes sections
marked retired/removed from answer evidence, and asks the selected backend for
passage IDs only. Unknown or duplicate IDs and extra model-generated text are
rejected. For each candidate ID, the selector receives all extracted page
text within the section's detected boundaries and recursively detected
numbered-section references. The application rechecks the ID, stored text
and PDF-page provenance, then displays that text verbatim; it does not use
the model to rewrite it.

There is no hand-reviewed section allowlist. The
[offline qualification report](reports/milestone-3-section-qualification.md)
records the checks, counts, and first blocker for each section; regenerate it
with `.venv/bin/python qualification_report.py`. Sections marked retired or
removed are excluded, with named replacements linked when found. Detected
references to unavailable, ambiguous, or retired sections, outside sources,
and substantive or uncertain graphics are flagged instead of automatically
blocking written text. A known missing section page, inconsistent source
metadata, unresolved section range, or source group exceeding the serialized
prompt limit prevents use instead of truncating it. The limit is 196,608 bytes
for Gemini and 16,384 bytes for Ollama; neither establishes the backend's
actual context or quota. Previously saved visual review in
`data/reviewed_sections.json` applies only to the exact hashed pages, not as an
allowlist. PDF geometry distinguishes some unrelated graphics and text
underlines; a bounded text grid can be reconstructed as a labeled table, not a
verbatim quotation. Ambiguous graphics are not assumed decorative.
NCD 280.3 remains written-text-only, with the
[Part 4 page 106 flowchart](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=106)
linked for reference, never for individual eligibility decisions.

The inventory is an automated screen, not proof of completeness: reference
scanning, graphics classification, extraction, page boundaries and status
detection are heuristic and can miss conditions or retirement language.
Selectors are instructed to abstain when omitted content is needed; a local
guard also catches certain explicit questions, but neither proves when missing
material is required. Do not treat displayed text as a complete list without
checking the PDF and external sources. The
[live review](reports/milestone-3-live-review.md) records five ID-only model
requests and two local abstentions: three supported questions passed the
mechanical checks and two were rejected by the local relevance check.
Those mechanical results do not prove semantic sufficiency. The
[offline review](reports/milestone-3-offline-review.md) shows retrieved
candidates and three source-page examples; those candidates are not model
answers. Manual comparison does not establish current policy or perfect PDF
extraction.
The local similarity threshold is uncalibrated and cannot prove that selected
sections answer the question. An unsupported or invalid selection yields
“I don't know”; backend,
authentication, rate-limit and network errors are reported as errors instead.
Review the full source and do not use this for clinical practice, medical advice,
or individual coverage/eligibility decisions. Explicitly retired/removed top
matches are labeled historical and any explicitly named replacement is linked,
not asserted current. Status detection is heuristic and may miss markings.

### Gemini free tier

Before any request, verify in Google AI Studio that the project tied to the
key is on the **Free tier and has no billing account**. The program cannot
verify that state. It does not attach billing, automatically retry, or fall back
to another model. The user must check this again if the project changes.

Put the key in the ignored `.env` file at this repository's root, as
`GEMINI_API_KEY=<your key>`, or set `GEMINI_API_KEY` in your environment.
Never paste it into chat or commit it. The environment variable takes
precedence over the file. The `.env` parser accepts a plain value or a single-
or double-quoted value; it does not execute shell commands.

```sh
# After independently confirming the project has no billing account:
.venv/bin/python answers.py --demo --confirm-unbilled-project
# Or a general public question:
.venv/bin/python answers.py --question "What does the manual say about acupuncture?" \
  --confirm-unbilled-project --confirm-public-input
```

The [reviewed seven-question answers](reports/milestone-3.md) are manually
curated from the Gemini-selected evidence in `reports/milestone-3-results.json`;
the model did not write the answers. Recreate that report locally without
model requests using `.venv/bin/python demo_report.py`. A new `--demo` run
writes `reports/milestone-3-latest-evidence.md` and
`reports/milestone-3-latest-results.json`, leaving the reviewed report and its
original selections intact. On a backend error it stops immediately and saves
a clearly labeled partial report; remaining questions are not run. A new run
uses no more than one request per question and may abstain locally without
sending one. It requires fresh authorization if it would exceed the requests
the user has already approved.

The prior quote-producing implementation abstained on a foot-exam question; its
model selection was not retained. A separately approved acupuncture diagnostic
retrieved NCD 30.3.3 but the model returned a whitespace-normalized quotation
from NCD 30.3 that failed the exact-quote check. The saved response uses the old
schema and is **not** an ID-only response. Offline tests reject that old schema
and separately simulate selecting its stored passage ID. The later ID-only
live run and its limitations are documented in the live review. Do not make
further requests without the user's authorization and checking free-tier quota
and billing status.

Google's [Gemini 3.5 Flash-Lite model and pricing page](https://aistudio.google.com/docs/models/gemini-3.5-flash-lite)
lists `gemini-3.5-flash-lite` as stable, with free standard input/output,
1,048,576 input tokens and 65,536 output tokens per request. These are model
context limits, **not** per-project request quotas. Google's
[rate-limit documentation](https://aistudio.google.com/docs/rate-limits)
states that requests/minute, input tokens/minute, and requests/day vary by
model and project; see the project's
[AI Studio rate-limit dashboard](https://aistudio.google.com/rate-limit).
Daily request quotas reset at midnight Pacific. Availability and limits may
change; no account-specific quota is assumed.

**Privacy:** Google's [Gemini terms](https://aistudio.google.com/docs/terms)
say unpaid prompts and responses can be used to improve products and reviewed
by humans. Do not send sensitive, confidential, personal, or health data.
Google prohibits use of the service in clinical practice or to provide medical
advice. Its terms also restrict making API clients available in the
EEA, UK, or Switzerland to paid services; this prototype has no paid mode.
The custom-question flag is an operator confirmation, not a privacy filter.
The individual-decision guard is heuristic, not a guarantee of detecting every
personal question; first-person wording alone does not trigger it.

### Local Ollama alternative

Ollama is explicitly selected, never an automatic fallback. Install and start
[Ollama](https://docs.ollama.com/) locally and pull the public local model
`llama3.2:3b` before running:

```sh
ollama pull llama3.2:3b
.venv/bin/python answers.py --backend ollama --demo
```

The client sends requests only to `127.0.0.1:11434`, bypassing configured
HTTP proxies, and requests the named local model. Ollama/model installation
and any other software running on the machine have their own privacy and
security properties. Ollama was not installed or live-tested in this
environment. These commands produce the same report path as Gemini; use only
public, non-sensitive questions here as well.
