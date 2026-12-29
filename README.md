# Review Split

[Open the public review desk](https://harsh23kashyap.github.io/review-split/) · [Read the findings](FINDINGS.md) · [Inspect the protocol](PROTOCOL.json)

An interactive two-stage review-selection study after Tommaso Bondi’s *Alone, Together: Product Discovery Through Consumer Ratings*, NET Working Paper 19-09 (September 30, 2019).

The application makes the population → buyers → voluntary reviewers path visible, compares observed and calibrated panel scores, exposes missing-support failures and identification-bound abstention, and exports exact saved evidence with a separate personal note.

## Finding

In 1,215 prespecified primary rows, calibration reduced mean absolute score error from 0.08428 to 0.04142 stars. It also increased false tie-breaks from 108 to 162: 0 ranking fixes, 54 losses. All errors in this primary ranking comparison were strict claims on true ties. Lower numeric error was not a better decision rule.

The 1,215 rows contain 405 distinct panel worlds repeated at 3 prices, not independent observations. This is an exact finite authored expectation census, not a field trial, sampled audit or current journal reproduction. Standard missing-response bounds made no ranking under incomplete response in this grid. The true-propensity oracle uses hidden information and is an equality control.

## Run the application

Python 3.14.7 and Node 22 are used in CI; scientific computation uses Python’s standard library.

```sh
python verify_release.py
python check_site_data.py
python -m http.server 8000 --directory site
```

Open http://localhost:8000. To regenerate the saved-case projections and page, use `python build_site_data.py` and `python build_page.py`. Runtime fraction numerators/denominators are strings, avoiding browser integer-precision loss. Ranking decisions are saved exact outcomes, not comparisons of rounded display labels.

## Reproduce all 5,670 cases

```sh
python run_study.py fresh-run
python check_study.py fresh-run
python compare_fresh.py fresh-run
```

Use a new output directory each time. The runner refuses to overwrite an existing one. The checker independently reconstructs every type weight, selection contribution, observation, score, interval, rank and summary without importing the runner. Eleven scientific files are sealed. A full local repeat passed with four scientific outputs byte-identical. See `FINDINGS.md`, `PROTOCOL.md`, `REPRODUCTION.json` and `SCIENTIFIC_SEAL.json`.

The protocol preceded scoring. The first preflight’s support-hole fixture wrongly expected both products to lack response support; the assertion was corrected before the census, without changing the protocol or model. A source-version arithmetic caution is retained in the preflight and reading notes; this is not a correction claim about the unread journal article.

## Source and limits

The [2019 NET working paper](https://www.netinst.org/Bondi_19-09.pdf) was read in full, including 22 figures and 9 tables. The 2023 working and 2025 journal full texts returned access errors and were not substituted. Original Goodreads/BookMarks data and code were not acquired. No source PDF is redistributed. The affinity stratum, consumer types and response mechanisms are authored; real-world availability and transportability remain untested.

## Interface verification

Native browser checks covered response/settings controls, search/empty recovery/pagination, saved notes/reload/clear/undo, actual exact-case JSON and static HTML downloads, editor Apply/Cancel/reopen/Save, keyboard skip/representative button activation, explicit static motion fallback and workspace animation stop. Deliberate 404/checksum fixtures hid evidence/export and recovered on retry. Phone/tablet fit and 390 px, 200% application text scaling across all 3 workspaces were checked after repairing an initial overflow. Named light/dark token contrast pairs were measured. Manual spoken-reader, OS reduced-motion emulation, exhaustive rendered/editor contrast, every animation interruption, full keyboard traversal and external usability remain coverage gaps.

The presentation editor changes introductory copy locally; computed results remain outside its editable region. Static HTML snapshots contain no application scripts and disable controls. Fonts are self-hosted with source receipts and OFL notices in `site/fonts/`. Notes remain on the device; nothing is submitted.
