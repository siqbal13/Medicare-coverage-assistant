# Detailed build and safety notes

These are the detailed project notes; commands are run from the repository root.
For the concise overview, see the [README](../README.md).

This local prototype helps people find relevant passages in a saved CMS
Pub. 100-03 Chapter 1 snapshot retrieved on 2026-12-23. It displays the
selected source text with section and physical PDF-page links, related
sections, and warnings; it does not generate an individual coverage decision.
**It is not medical or coverage advice.** The snapshot has not been
independently verified as current. This is a professional/developer prototype,
not a consumer or clinical tool.

## Architecture

```mermaid
flowchart LR
    CMS[Saved CMS PDFs and extracted sections] --> Retrieval[Section-aware local retrieval]
    Question[Visitor question] --> Retrieval
    Retrieval -->|Question and candidate sections| Gemini[Gemini selects section IDs]
    Gemini --> Checks[Validate selection and source provenance]
    CMS --> Checks
    Checks --> Gate[Relevance check and safety warnings]
    Gate --> Page[Streamlit passages, PDF links and warnings]
```

The page displays source text rather than a Gemini-written answer. It checks
the selection and source, excludes sections marked retired, and warns about
identified missing or historical material. These checks do not prove that the
evidence is complete, relevant, or current.

## Run locally

From the repository root, create a Python environment, install dependencies,
and prepare the pinned local embedding model:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-ui.txt
.venv/bin/python -c 'import retrieval; retrieval.model_files()'
```

Installing dependencies and preparing the model require network access. The
model is stored in the ignored `.cache/` directory; the app uses it locally.
On the first start, the page shows a loading message while it checks the
snapshot and prepares document embeddings. It keeps the model and embeddings
in memory while the app runs and saves document embeddings under the ignored
`.cache/document-embeddings/` directory for later starts. Changes to source
files, chunking, model files, or relevant runtime versions trigger a rebuild;
source checks still run. This cache contains document embeddings, not visitor
questions or their embeddings.

Create an ignored `.env` file in the repository root containing
`GEMINI_API_KEY=your-key-here`, replacing the placeholder with your own key.
Do not commit the file or share the key. Then run:

```sh
.venv/bin/python -m streamlit run app.py --server.headless=false
```

Asking a question sends it and candidate sections to Gemini. Do not enter
names, health details, or other personal information. Google may use free-tier
inputs and responses to improve its services, including human review. Review
the [Gemini API terms](https://aistudio.google.com/docs/terms) and the
[local prototype conditions](#local-streamlit-prototype) before use. The
app's in-memory request limits reset on restart and do not guarantee zero
cost; the operator must confirm a free-tier project with no billing account.
The app does not intentionally save questions and does not automatically
retry failed provider requests.

## Evaluation and limitations

In my saved [30-question comparison](../reports/chunking-comparison-review.md),
the final displayed results were identical for fixed-overlap and section-aware
retrieval. For each strategy, I found all required facts present in 20/20
answerable cases, citations supporting them in 20/20, and 10/10 correct
refusals. Scoring was AI-assisted, and I reviewed it on 2026-12-29. Questions 3
and 9 returned extra sections; facts present does not mean the answer was
concise.

These are results on a small set that I selected and reviewed, not an
independent validation or a measure of general accuracy. I scoped the questions
narrowly, and I can't guarantee the source extraction or the snapshot's current
applicability. My comparison used the original blocking gate, so it does not
show how the newer warning-only behavior performs. AI tools helped me build the
app and score the results; I reviewed that scoring.

## Tradeoff and lessons

- **Relevance gate:** Earlier, the post-selection 0.45 similarity check
  blocked an answer if any selected passage scored below the threshold. In
  [two earlier examples](../reports/milestone-3-live-review.md), this rejected
  selected sections despite useful-looking evidence. The page now shows a
  warning instead; irrelevant text may therefore be shown. The separate
  retrieval cutoff remains blocking. Similarity is not proof of relevance.
  See the [gate rationale](../reports/streamlit-relevance-gate.md).
- **PDF line breaks and quote matching:** A Gemini-written quote flattened
  line breaks from the PDF and failed an exact quote check. The design now
  asks Gemini for selection IDs and checks and displays text from the saved
  source instead of accepting a model-written quote. This addresses that
  formatting mismatch, not incorrect selection or missing conditions; compare
  the linked PDF. The [sample report](../reports/milestone-3.md) explains the
  source checks.
- **Provider errors:** The comparison recorded five HTTP 503 failures, each
  followed by a retry I authorized that succeeded. The current page
  instead reports an error and does not retry automatically.
- **HIV screening question:** The general screening section and the PrEP
  section describe different screening frequencies for different
  circumstances. The evaluation question was narrowed to people not being
  assessed for or using PrEP, and both sections were cited for context. See
  [question 15](../reports/evaluation-set-draft.md#15-hiv-screening-outside-prep);
  this does not establish how the rules apply to an individual.

Review the [extraction audit](../reports/milestone-1.md) and
[sample extracted pages](../reports/sample-pages.md) for source limitations.

## Measurement records

The p50 (median) and p95 (nearest-rank) provider response times in the README
come from the Git-ignored comparison journal
`.cache/gemini-chunk-comparison/run.json`, which is not part of the repository:
1.046 / 4.318 s for fixed overlap and 0.874 / 3.542 s for section aware, over 30
successful requests each. Input / output token totals were 207,438 / 510 and
194,658 / 510.

Startup was measured offline on one Mac, without Gemini calls. Initialization
took 26.96 s before embeddings were saved (19.28 s of it embedding inference),
26.15 s on the first start that built the saved embeddings, and 7.55–7.68 s on
later starts. The raw timing files are not part of the repository. Saved vectors
were identical to the rebuilt ones, and search results matched for all 30
questions.

## Errors and limit messages

Unexpected errors print the exception type names and code file, line and
function to Terminal. Messages, local variables and source lines are not read,
so questions, passages and the API key are not printed. Expected provider,
limit and source-check failures are not reported this way. One "could not
complete" error seen while using the page has no confirmed cause.

The page shows separate messages for the one-per-minute limit, the daily limit
and a question already being processed, and keeps the question in the box.

## Second-question bug

Found by using the app: after one question, choosing an example and pressing Ask
could blank the box and submit nothing. Streamlit's `AppTest` did not reproduce
it; a real browser did. The page now reads the question before clearing the box,
and keeps it there when a request limit blocks it. Unexpected errors print their
type and location as described above; expected Google errors do not.

## Wait-message bug

A second question within a minute showed "The local app could not complete the
request" instead of the wait message, and Terminal printed `LimitReached`. A
code file had been edited while the app was running. Streamlit then reloaded the
local modules but kept the cached request limiter, so the limiter raised the old
`LimitReached` class, which the page's newly imported class did not match.

The page now catches the exception class carried by the cached limiter, and
`fileWatcherType = "none"` in `.streamlit/config.toml` turns off live reload, so
restart the app after changing code. The limits are unchanged. An offline test
submits twice with a fake model and simulates the reload; it failed before the
fix. The earlier unexplained "could not complete" error left no traceback, so it
cannot be shown to be this bug.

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

### Local Streamlit prototype

The local page is a **professional/developer prototype**, not consumer use,
clinical practice, medical advice, or an individual coverage determination.
Google's [Gemini API terms](https://aistudio.google.com/docs/terms) limit the
service to professional or business use, prohibit clinical use and medical
advice, restrict access by minors, and require paid services when making API
clients available to users in the EEA, UK, or Switzerland. Do not deploy or
make this unpaid prototype available to those users. Review the current terms
and your specific use before operating it.

Install the page's dependencies into the existing virtual environment, then
start the localhost-only server:

```sh
.venv/bin/python -m pip install -r requirements-ui.txt
.venv/bin/python -m streamlit run app.py --server.headless=false
```

The local `.env` must contain `GEMINI_API_KEY`; the web page reads that file,
not the environment variable, and never embeds the key. Before asking a
question, the operator must confirm that the Google project is on the free
tier with **no billing account** and that its use complies with Google's
terms. The app cannot verify that confirmation, prevent a later billing change,
or guarantee zero cost. It makes at most one provider attempt per question and
never automatically retries or falls back to another model.

The process-wide limit is one provider request per minute, 30 per rolling
24 hours, and one in flight; each browser session is also limited to one per
minute and 10 per rolling 24 hours. Failed attempts count. These in-memory
limits reset on process restart; sessions can be reset and separate processes or
other applications are not coordinated. Token limits and Google's own quota
may stop requests sooner. Use only a single local process; these limits are not
a production security or billing control.

Don't enter names, health details or other personal information. The question
and candidate snapshot sections are sent to Gemini before it selects IDs. Google's
[unpaid-service terms](https://aistudio.google.com/docs/terms#data-use-unpaid)
say Google uses submitted content and generated responses to improve and
develop its products and that human reviewers may read, annotate, and process
them. The page does not intentionally log or persist questions, prompts,
query embeddings or responses. It clears the question field after handling a
question; a question blocked by a request limit stays in the box. The last
submitted question is also shown as plain "You asked" text above the result. It
is held only in that browser session's server memory, until the next question
replaces it or Streamlit discards the session; a page refresh starts a new
session without it. Anyone who can see the screen can read it.
Transient browser, Streamlit and network memory is necessary for operation.
Browser, server, proxy and provider logging or retention are outside the app's
control, so do not expose this prototype through a proxy or service that logs
request content. Streamlit telemetry is disabled in `.streamlit/config.toml`.

The page shows the most relevant source-verified chunk among the IDs Gemini
selected, with physical PDF-page links. Chunks are token windows, so one can
end right after a sentence that introduces a list. In that case the page extends
the excerpt, using the same verified source text, to the end of the list within
the section, even onto later pages. List boundaries are found by rules (item
markers and manual headings); if an excerpt still stops partway through a list
and the rules detect it, a warning says so. The rules can miss cases. “Show more” contains the full selected
sections and detected cross references. Warnings remain visible outside that
panel. The 0.45 retrieval cutoff still blocks low-scoring candidates before
selection; the web page uses the post-selection 0.45 check only as a warning.
Neither score proves relevance or completeness. The CLI keeps its original
blocking post-selection gate. See the
[gate rationale](../reports/streamlit-relevance-gate.md).

The prototype embeds locally with the section-aware strategy, excludes sections
marked retired/removed from answer evidence, and asks the selected backend for
passage IDs only. Unknown or duplicate IDs and extra model-generated text are
rejected. For each candidate ID, the selector receives all extracted page
text within the section's detected boundaries and recursively detected
numbered-section references. The application rechecks the ID, stored text
and PDF-page provenance, then displays the source text with PDF layout line
breaks reflowed; it does not use the model to rewrite it.

There is no hand-reviewed section allowlist. The
[offline qualification report](../reports/milestone-3-section-qualification.md)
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
[live review](../reports/milestone-3-live-review.md) records five ID-only model
requests and two local abstentions: three supported questions passed the
mechanical checks and two were rejected by the local relevance check.
Those mechanical results do not prove semantic sufficiency. The
[offline review](../reports/milestone-3-offline-review.md) shows retrieved
candidates and three source-page examples; those candidates are not model
answers. Manual comparison does not establish current policy or perfect PDF
extraction.
The local similarity threshold is uncalibrated and cannot prove that selected
sections answer the question. An unsupported selection yields “I don't know”;
invalid selections, backend, authentication, rate-limit and network errors
are reported as errors instead.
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

The [reviewed seven-question answers](../reports/milestone-3.md) are manually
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
