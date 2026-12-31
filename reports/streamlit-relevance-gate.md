# Streamlit post-selection relevance warning

The Streamlit page changes the **post-selection** 0.45 page-similarity check
from an automatic refusal to a visible “may not be relevant” warning. This
follows the user's reviewed choice: a heuristic similarity score can reject
useful selected evidence, and a low score alone does not establish that the
evidence fails to answer the question. Showing it can also expose irrelevant
material; the warning is not a confidence score or proof of correctness.

The existing 0.45 **retrieval** cutoff remains in force before Gemini is
called. A query whose top chunk falls below it still receives no candidate,
even if useful text exists. ID validation, retirement exclusion, source and
page provenance, complete-section and context limits, detected references,
required missing material, and individual-decision safeguards are not relaxed.
The CLI retains the original blocking post-selection check.

In the reviewed 30-question comparison, both chunking strategies produced
identical gated results; all 20 selected answer cases passed the old
post-selection gate, and for all 10 proposed refusals Gemini selected no IDs,
so the gate did not run. The user's AI-assisted review found all required
facts and citations present in those 20 cases and all 10 refusals correct.
Those results are limited to that set and do not establish that warning mode
is generally accurate, that extraction is complete, or that the snapshot is
current. The full review is in `reports/chunking-comparison-review.md`.
