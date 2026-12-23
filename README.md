# Medicare coverage assistant: milestone 1

This repository contains only the CMS Pub. 100-03 Chapter 1 source snapshot,
page text extraction, and table-of-contents audit. No coverage conclusions are
produced. Review [the audit report](reports/milestone-1.md) and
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
`unknown`, not verified current. Evidence retains the source and PDF page.
Neither status permits presenting the section as current policy without
independent verification. Detection is conservative and may miss unrecognized
wording; no future policy-presenting component may rely on missing markers as
evidence of currency.

For NCD 280.3, the saved written text is the source for any later answer; link
to [Part 4 PDF page 106](https://www.cms.gov/regulations-and-guidance/guidance/manuals/downloads/ncd103c1_part4.pdf#page=106)
for the image-only flowchart. Do not use the flowchart to determine an
individual's eligibility. No answer generation is implemented here.
