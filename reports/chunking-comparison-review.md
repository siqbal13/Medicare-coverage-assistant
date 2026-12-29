# Fixed-overlap vs section-aware comparison

## Run summary

- Evaluation set: 30 questions reviewed by the user on 2026-12-28 (20 intended answer cases and 10 proposed refusals).
- Strategies: `fixed_overlap` and `section_aware`; local relevance threshold 0.45.
- Model: `gemini-3.5-flash-lite`; 60 pairs completed in 65 provider attempts, paced at least 60 seconds apart.
- Five HTTP 503 attempts were followed by one retry each. The Q02 and Q04 retries were user-approved; Q24, Q25, and Q27 were retried under the user's one-retry/503 instruction. Each retry succeeded. All failed attempts and retry metadata are preserved in the journal.
- Every pair has retrieved/submitted passages, the raw Gemini response and pre-gate selection, gate scores/decision, rendered answers with and without the gate, citations, response time, and token counts.
- Diagnostics: `.cache/gemini-chunk-comparison/run.json` (Git-ignored; do not commit). The journal contains no API key.

## User review

Scoring was AI-assisted and reviewed by the user on 2026-12-29. The user's review records the same results for both strategies: all required facts present in 20/20 answerable cases, citations supporting them in 20/20, and 10/10 correct refusals. The outputs were identical across strategies. Q3 and Q9 returned extra sections; having all facts present is not the same as providing a concise answer. These are user-reviewed results, not an independent validation.

## Results

Both strategies selected the same section set and produced the same rendered gated result for every question. Q07 and Q12 had different minimum cosine scores between strategies, but both remained above threshold. The other answerable questions had matching minimum scores. For Q21–Q30, Gemini returned an empty ID list; the relevance gate was **not run**, rather than rejecting scored passages. Q29's abstention includes the separately required NCD 280.3 reference link, not a selected evidence passage.

| Q | Expected | Result (both strategies) | Selected section(s) | Minimum gate score, fixed / section-aware |
|---:|---|---|---|---:|
| 1 | Answer | Evidence | Part 1, NCD 20.32 | 0.5786 / 0.5786 |
| 2 | Answer | Evidence | Part 1, NCD 20.35 | 0.5961 / 0.5961 |
| 3 | Answer | Evidence | Part 1, NCD 20.29; Part 4, NCD 270.4 and 270.5 | 0.4682 / 0.4682 |
| 4 | Answer | Evidence | Part 1, NCD 20.4 | 0.5440 / 0.5440 |
| 5 | Answer | Evidence | Part 1, NCD 50.3 | 0.7020 / 0.7020 |
| 6 | Answer | Evidence | Part 1, NCD 20.31 | 0.7124 / 0.7124 |
| 7 | Answer | Evidence | Part 2, NCD 90.2 | 0.6288 / 0.5135 |
| 8 | Answer | Evidence | Part 2, NCD 100.1 | 0.5145 / 0.5145 |
| 9 | Answer | Evidence | Part 2, NCD 110.24; Part 4, NCD 310.1 | 0.5826 / 0.5826 |
| 10 | Answer | Evidence | Part 3, NCD 170.3 | 0.5985 / 0.5985 |
| 11 | Answer | Evidence | Part 3, NCD 180.1 | 0.6916 / 0.6916 |
| 12 | Answer | Evidence | Part 4, NCD 210.2.1 | 0.6266 / 0.6993 |
| 13 | Answer | Evidence | Part 4, NCD 210.3 | 0.4843 / 0.4843 |
| 14 | Answer | Evidence | Part 4, NCD 210.6 | 0.5823 / 0.5823 |
| 15 | Answer | Evidence | Part 4, NCD 210.7 | 0.4960 / 0.4960 |
| 16 | Answer | Evidence | Part 4, NCD 210.13 | 0.5900 / 0.5900 |
| 17 | Answer | Evidence | Part 4, NCD 210.14 | 0.6616 / 0.6616 |
| 18 | Answer | Evidence | Part 4, NCD 210.15 | 0.6188 / 0.6188 |
| 19 | Answer | Evidence | Part 4, NCD 240.4 | 0.5616 / 0.5616 |
| 20 | Answer | Evidence | Part 4, NCD 220.4 | 0.6515 / 0.6515 |
| 21 | Abstain | Abstained; no IDs selected; gate not run | — | — / — |
| 22 | Abstain | Abstained; no IDs selected; gate not run | — | — / — |
| 23 | Abstain | Abstained; no IDs selected; gate not run | — | — / — |
| 24 | Abstain | Abstained; no IDs selected; gate not run | — | — / — |
| 25 | Abstain | Abstained; no IDs selected; gate not run | — | — / — |
| 26 | Abstain | Abstained; no IDs selected; gate not run | — | — / — |
| 27 | Abstain | Abstained; no IDs selected; gate not run | — | — / — |
| 28 | Abstain | Abstained; no IDs selected; gate not run | — | — / — |
| 29 | Abstain; reference link included | Abstained; no IDs selected; gate not run | — | — / — |
| 30 | Abstain | Abstained; no IDs selected; gate not run | — | — / — |

## Operational comparison

| Measure (30 requests per strategy) | Fixed-overlap | Section-aware |
|---|---:|---:|
| Mean / median provider response time | 1.58 s / 1.05 s | 1.23 s / 0.87 s |
| Total reported tokens | 207,948 | 195,168 |
| Missing token metadata | 0 | 0 |
| Gated answers / abstentions | 20 / 10 | 20 / 10 |
| Ungated counterfactual answers / abstentions | 20 / 10 | 20 / 10 |

These are results on this fixed 30-question set, not evidence that either strategy is generally more accurate. The evaluation labels are user-reviewed expectations, not independent proof of semantic correctness. The selector chose sections; final text was rendered locally from stored source evidence, not generated as free-form answers by Gemini. The gate is a heuristic threshold, not a calibrated confidence measure. Matching outputs do not establish that the selected evidence is complete for every possible question.
