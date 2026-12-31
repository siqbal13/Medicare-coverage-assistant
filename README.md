# Medicare Coverage Policy Assistant

I built a local prototype that finds relevant passages in Medicare's National
Coverage Determinations manual and shows the source text, PDF page links and
warnings, so answers can be checked. Gemini only chooses passages; it doesn't
write the answer.

**Not medical or coverage advice.** Don't use it to decide anyone's coverage or
eligibility. Professional/developer use only; the CMS snapshot (2026-12-23) may
be outdated.

![An answer with its source](docs/images/answer-with-source.png)

*An answer with its source*

![The start page](docs/images/start-page.png)

*The start page*

```mermaid
flowchart LR
    P[Saved CMS PDFs] --> R[Section-aware local retrieval]
    Q[Question] --> R
    R -- No match --> IDK["I don't know"]
    R -- Question and candidate sections --> G[Gemini selects passage IDs]
    G -- No selection --> IDK
    G -- Selected IDs --> V[Source and safety checks]
    V -- Accepted --> A[Passages, PDF links and warnings]
    V -- Low similarity --> W["Same result plus a 'may not answer' warning"]
    V -- Cannot verify --> E[No answer, error message]
```

## Results

On 30 questions I reviewed (20 answerable, 10 to refuse), **final displayed
results** were identical across chunking strategies. Scoring was AI-assisted and
reviewed by me, not independently validated. [Report](reports/chunking-comparison-review.md).

| Measure | Fixed overlap | Section aware |
|---|---:|---:|
| Required facts present | 20/20 | 20/20 |
| Citations support facts | 20/20 | 20/20 |
| Correct refusals | 10/10 | 10/10 |
| Provider response p50 / p95 | 1.046 / 4.318 s | 0.874 / 3.542 s |
| Input / output tokens, total | 207,438 / 510 | 194,658 / 510 |
| Cost | $0* | $0* |

Checked against the full selected sections, including text under Show more, not
only the first passage shown.

*Assumes a free-tier project with no billing account, as I confirmed; no bill
inspected. Times and tokens cover successful requests only, excluding retry
waits, retrieval and display; failed-attempt tokens are unknown. Two answers
included extra sections.

**Odd/even offline gate test (0.45):** 0/20 false refusals, 4/10 potential false
passes (not proven wrong answers). In the live run Gemini refused all 10 and the
gate blocked nothing. [Report](reports/relevance-gate-review.md).

## Tradeoff

The gate applied after Gemini's selection now warns instead of blocking. It had
blocked two test questions, about TENS (about 0.137) and FDG PET (about 0.291),
despite potentially useful sections. The cost: irrelevant text can be shown. The
earlier retrieval cutoff and the command-line tool still block.
[Why](reports/streamlit-relevance-gate.md).

## What broke

- PDF line breaks broke exact matching of model quotes; Gemini now returns IDs.
- Five HTTP 503s succeeded on approved retries; the page never auto-retries.
- The PrEP section sets a different HIV testing frequency for a different group
  than general screening, so I narrowed the test question.
- Rebuilding embeddings made startup slow: 26.96 s before, about 7.6 s with them
  saved (first build still about 26 s).
- Using the app, I found a second question could submit blank; fixed.

**Known issue:** one "could not complete" error has no confirmed cause.

## Limitations and next steps

Extraction and retirement checks are heuristic, flowcharts aren't read, and 30
self-reviewed questions is a small test, run before the gate change. Request
limits reset on restart. The command-line Ollama option is **untested**. Next:
independent expert review and new questions for the warning.

Some first-shown passages are cut off, sometimes mid-sentence. For the Cologuard
question (Q13), the answer appears only under **Show more**. For the CAR T-cell
question (Q9), one of the two asked-for uses is cut off in the first passage and
is complete only under **Show more**.

## Why there is no public demo

Google's [Gemini API terms](https://aistudio.google.com/docs/terms) bar clinical
use and medical advice, restrict minors, and require paid services for users in
the EEA, UK or Switzerland. A public page couldn't enforce that, and strangers
would share my free quota.

## Static demo

[`demo/index.html`](demo/index.html) looks like the app, but answers only the 30
reviewed test questions, matched exactly apart from spacing and capitals. It
shows their passages, PDF page links, warnings and test results. It isn't live
search: it makes no model calls, needs no key and works offline from a downloaded
copy (`open demo/index.html` on a Mac). It isn't deployed.

After changing the reviewed data, the app's wording or `demo/template.html`,
rebuild and check it with the environment from **Run locally**:

```sh
.venv/bin/python demo/build.py
.venv/bin/python -m unittest tests.test_demo
```

The tests pin the SHA-256 of the reviewed files; after reviewing a change to one,
update its digest in `tests/test_demo.py`.

The browser checks run only with Playwright installed
(`.venv/bin/python -m pip install playwright`) and Google Chrome; otherwise they
are skipped.

## Run locally

Python 3 (tested with 3.12.7); setup needs network access.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-ui.txt
.venv/bin/python -c 'import retrieval; retrieval.model_files()'
```

Put `GEMINI_API_KEY=your-key-here` in `.env` (Git-ignored; never share it), then:

```sh
.venv/bin/python -m streamlit run app.py --server.headless=false
```

**Before asking:** confirm a free tier with no billing account (the app can't
check, so $0 isn't guaranteed). Don't offer it to minors or EEA, UK or Swiss
users.

**Privacy:** Don't enter names, health details or other personal information.
Questions and candidate sections go to Google Gemini; Google may use free-tier
inputs and responses to improve its products, including human review. The app
doesn't intentionally save questions; browser, network and provider retention
are outside its control.

AI tools helped build and score this.
[Detailed build and safety notes](docs/build-notes.md).
