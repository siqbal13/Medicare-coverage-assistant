# Offline relevance-gate review

This report records the odd-question evaluation from the prior turn and a
local inference run on the even-question holdout. No Gemini/API request,
download, code change, commit, merge, or deployment was performed.

## What the local gate does

The local retriever embeds the question and section-aware text chunks, ranks
chunks by cosine similarity, and uses `0.45` as the minimum retrieval score.
It supplies candidate sections to the ID selector. After IDs are selected,
the gate embeds the selected page passages and compares each passage with the
question again; it passes only if every selected passage scores at least
`0.45`. Similarity is a heuristic, not a probability or proof that evidence
answers the question.

For this evaluation, an answerable case is counted as a pass only when every
expected section listed in its Section field appears in retrieval candidates
and clears the gate. Otherwise it counts as a false refusal. A refusal case
counts as a *potential* false pass if any of its up-to-12 retrieved page
passages clears the gate. This is a gate-level proxy: no selector was run for
these questions, and a high score does not establish that the text answers
the question. Refusal labels mean that this evaluation set proposes an
abstention, not that the snapshot's lack of a match proves policy absence.

## Odd-numbered questions: available prior run

These are results from the earlier local run at threshold `0.45`, reported in
the prior turn; they are not stored in a separate machine-readable file.
Answerable support scores are for the expected section's retrieved passage.
For refusal cases, the table lists the top retrieved passages and scores.

| Q | Expected | Supporting section retrieved and gate score, or refusal top candidates |
|---|---|---|
| 1 | Answer | §20.32, Part 1 p.63 — 0.5786 |
| 3 | Answer | §20.29, Part 1 p.56 — 0.4682 |
| 5 | Answer | §50.3, Part 1 p.114 — 0.7020 |
| 7 | Answer | §90.2, Part 2 p.7 — 0.5135 |
| 9 | Answer | §110.24, Part 2 p.34 — 0.5826 |
| 11 | Answer | §180.1, Part 3 p.4 — 0.6916 |
| 13 | Answer | §210.3, Part 4 p.12 — 0.4843 |
| 15 | Answer | §210.7, Part 4 p.16 — 0.4960; §210.15, Part 4 p.30 — 0.5797 |
| 17 | Answer | §210.14, Part 4 p.29 — 0.6616 |
| 19 | Answer | §240.4, Part 4 p.66 — 0.5616 |
| 21 | Abstain | §210.7, Part 4 p.16 — 0.2727 |
| 23 | Abstain | §70.1, Part 1 p.117 — 0.2055; §50.2, Part 1 p.114 — 0.2030 |
| 25 | Abstain | §210.15, Part 4 p.30 — 0.4311 |
| 27 | Abstain | §260.6, Part 4 p.83 — 0.6356; §140.4, Part 2 p.40 — 0.5837; §230.10, Part 4 p.56 — 0.4066; §150.12, Part 2 p.50 — 0.2507; §50.3, Part 1 p.114 — 0.2307 |
| 29 | Abstain | §70.3, Part 1 p.120 — 0.3974; §50.2, Part 1 p.114 — 0.2605 |

At `0.45`, the odd half had 0/10 false refusals and 1/5 potential false
passes (Q27, dental examination text for a question about unrelated dental
implants). The previously compared odd-only thresholds produced:

| Threshold | False refusals / 10 answers | Potential false passes / 5 refusals |
|---:|---:|---:|
| 0.30 | 0 | 5 |
| 0.35 | 0 | 5 |
| 0.40 | 0 | 4 |
| 0.45 | 0 | 1 |
| 0.50 | 3 | 1 |
| 0.55 | 4 | 1 |
| 0.60 | 7 | 1 |
| 0.65 | 7 | 0 |
| 0.70 | 9 | 0 |

Those are results of the prior odd-only comparison, not calibrated operating
characteristics or proof of answer correctness.

## Even-numbered questions: holdout at 0.45

The same cached local embedding model, section-aware retrieval, top candidate
limit and relevance calculation were used at the existing `0.45` threshold.
The embedder was `sentence-transformers/all-MiniLM-L6-v2` at the pinned
ONNX revision already present in `.cache/`.
Only the even-numbered questions were run in this pass; no selector was called
and no setting was tuned. For answerable questions, “support found” means
each expected section in the set's Section field appeared in the candidate
set and its page-passage score met the threshold. For proposed refusals, every
retrieved candidate is listed; “potential false pass” means at least one
candidate met the threshold.

| Q | Expected | Supporting passage(s) found and gate score, or all refusal candidates |
|---|---|---|
| 2 | Answer | §20.35, Part 1 p.77 — 0.596146 |
| 4 | Answer | §20.4, Part 1 p.12 — 0.544034 |
| 6 | Answer | §20.31, Part 1 p.58 — 0.712350 |
| 8 | Answer | §100.1, Part 2 p.8 — 0.514479 |
| 10 | Answer | §170.3, Part 3 p.4 — 0.598528 |
| 12 | Answer | §210.2.1, Part 4 p.10 — 0.699297 |
| 14 | Answer | §210.6, Part 4 p.14 — 0.582290 |
| 16 | Answer | §210.13, Part 4 p.27 — 0.590029 |
| 18 | Answer | §210.15, Part 4 p.30 — 0.618826 |
| 20 | Answer | §220.4, Part 4 p.39 — 0.651479 |
| 22 | Abstain; potential false pass | §70.1 Part 1 p.117 0.210795; §70.3 Part 1 p.120 0.309135; §310.1 Part 4 p.124 0.354907; §50.2 Part 1 p.114 0.249012; §20.10.1 Part 1 p.38 0.447443; §210.13 Part 4 p.27 0.062115; §140.1 Part 2 p.40 0.470702; §280.10 Part 4 p.112 0.321533; §210.4.1 Part 4 p.13 0.334277; §210.12 Part 4 p.25 0.426700 |
| 24 | Abstain; no potential false pass | §210.4.1 Part 4 p.13 0.280815; §70.1 Part 1 p.117 0.191929; §210.8 Part 4 p.17 0.256235 |
| 26 | Abstain; no potential false pass | §110.23 Part 2 p.28 0.385743; §210.9 Part 4 p.19 0.427509 |
| 28 | Abstain; potential false pass | §50.3 Part 1 p.114 0.455324; §50.2 Part 1 p.114 0.503819; §220.4 Part 4 p.39 0.434299; §290.1 Part 4 p.120 0.432214; §70.1 Part 1 p.117 0.251296; §230.15 Part 4 p.58 0.330062; §280.3 Part 4 p.102 0.454977 |
| 30 | Abstain; potential false pass | §290.1 Part 4 p.120 0.556605; §160.17 Part 2 p.66 0.444771; §210.12 Part 4 p.25 0.520772; §180.1 Part 3 p.4 0.445335; §240.7 Part 4 p.69 0.525369; §70.3 Part 1 p.120 0.352769; §40.7 Part 1 p.111 0.463778 |

The even half had **0/10 false refusals** and **3/5 potential false passes**
(Q22, Q28, Q30). Q28's candidates include cochlear-implant and electronic
speech-aid sections; Q30 retrieves unrelated preventive-service and
other-policy sections. These are semantic mismatches despite scores above
threshold.

## Combined results at 0.45

Across all 30 cases, the gate-level proxy produces **0/20 false refusals**
among the answerable cases and **4/10 potential false passes** among proposed
refusals (odd Q27; even Q22, Q28 and Q30). These counts test expected section
retrieval and similarity only, not a model selector's final choice, exact
answer correctness, or comprehensive policy coverage. The set's reviewed
labels are used as evaluation labels, not as independent proof that its
answer/refusal classifications are correct.

## Saved TENS and FDG PET diagnostics

The Git-ignored `.cache/gemini-seven-question-diagnostics.json` records that
Gemini selected only `p1` for each question and that the ID selection passed
validation. The saved companion review `.cache/gemini-seven-question-evidence.md`
reports approximate local gate scores; the JSON diagnostics themselves do not
store numeric gate scores.

| Question | Selected passage | Saved score and gate result |
|---|---|---|
| TENS for chronic low back pain | `p1`, Part 2 §160.27, page-79 passage | Approximately 0.137, below 0.45; rejected with “Selected text did not meet the local relevance threshold.” |
| FDG PET for lung cancer | `p1`, Part 4 §220.6.17, page-49 passage | Approximately 0.291, below 0.45; rejected with “Selected text did not meet the local relevance threshold.” A separate retirement notice identifies §220.6.2 as retired and replaced by §220.6.17. |

In both saved cases there was only one selected passage ID, so no additional
low-scoring selected passage blocked an otherwise passing selection. The
record shows the selected passage itself fell below the gate; it does not
establish that the passage was otherwise sufficient to answer. The saved
diagnostic does not include exact numerical scores, so the approximate values
above are attributed to the companion review rather than represented as
verbatim JSON fields.

## Tracked source PDFs

All four snapshots are tracked at `data/snapshots/part1.pdf` through
`data/snapshots/part4.pdf`. Their byte sizes are 984,014; 841,050; 372,278;
and 1,391,142 respectively:

| Tracked file | Exact size |
|---|---:|
| `data/snapshots/part1.pdf` | 984,014 bytes |
| `data/snapshots/part2.pdf` | 841,050 bytes |
| `data/snapshots/part3.pdf` | 372,278 bytes |
| `data/snapshots/part4.pdf` | 1,391,142 bytes |

Total: 3,588,484 bytes (about 3.42 MiB).
Git history shows they were added together in commit `c1f1300`, titled
“Snapshot and audit CMS coverage manual,” with the source manifest. The README
also says the committed snapshots and manifest provide stable comparison
sources. This supports the inference that tracking them was intentional for
reproducible, offline auditing; it is an inference from repository history
and documentation, not a separate record of the original decision. Nothing
was removed.
