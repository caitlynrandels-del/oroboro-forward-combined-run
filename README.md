# oroboro-forward-combined-run

Combined forward run of the bio-grounded 3D metastasis-ecosystem tank with the S\* mesh condition found by the backward constraint-satisfaction study, plus the earlier wall-run candidate inputs, on paired tanks.

> **Speculative computational modelling only. No clinical claims.** Traditional-medicine entries, elements and other candidate inputs are model inputs with an assumed prior; they are not recommendations and not evidence of benefit.

## What is in this upload

The **main results are final** and are what this repository contains: 10 arms, 80,000 tanks (8,000 paired tanks per arm), analysis tables, charts, MIDI state text, docs, code, parameters, and launcher logs for the completed stages.

A **separate predator/carpet-damping stage** was pending at the time of the first upload and has now been added. See the clearly marked section at the end of this file, and `PREDATOR_RESULTS.md`. The main results in this repository are unchanged.

## Start here

- `README_PLAIN.md`: plain-language summary of the completed main run.
- `RESULTS_SUMMARY.md`: every number, with 95% intervals.
- `COMPARISON.md`: how this run relates to the wall run and the inverse study.
- `ITERATION_LOG.md`: stage history.
- `charts/`: 15 charts (SVG wrappers with the PNG embedded).
- `data/analysis/`: analysis CSV/JSON used by the summary.
- `code/`, `params/`, `launcher/`: model, analysis, parameter files, and the launcher job and logs.
- `provenance/`: hashes showing that the copied source trees were not edited.

## Related public repositories

- [oroboro-inverse-backwards-run](https://github.com/caitlynrandels-del/oroboro-inverse-backwards-run) — the backward study that produced S\*
- [oroboro-metastasis-wall](https://github.com/caitlynrandels-del/oroboro-metastasis-wall) — the wide-variable forward run whose baseline tanks were reused
- [oroboro-metastasis-ecosystem](https://github.com/caitlynrandels-del/oroboro-metastasis-ecosystem)
- [oroboro-multidb-sim-v4](https://github.com/caitlynrandels-del/oroboro-multidb-sim-v4)
- [oroboro-multidb-sim-v3](https://github.com/caitlynrandels-del/oroboro-multidb-sim-v3)
- [oroboro-launcher](https://github.com/caitlynrandels-del/oroboro-launcher)
- [metastatic-cascade-analysis](https://github.com/caitlynrandels-del/metastatic-cascade-analysis)

## What was left out

Raw run dumps (`data/runs/FWD.pkl` and the event log), `.mid` files, and the live predator-stage log were not uploaded. See `SKIPPED_FILES.md`.

---

## SEPARATE FINAL STAGE (added): predator / carpet-damping

> Speculative modeling only; no clinical claims.

This stage completed after the main results were saved. It is documented separately so the main-run files stay unchanged, except for this pointer.

- Full write-up, with 95% intervals and hide-versus-purge classes: `PREDATOR_RESULTS.md`
- Short index: `PREDATOR_STAGE_README.md`
- Analysis tables (csv/json only): `data/analysis_predator/`
- Charts 16–17 (SVG wrappers with the PNG embedded): `charts/16_predator_arms_forest.svg`, `charts/17_predator_kills.svg`
- Stage history (appended section): `ITERATION_LOG.md`
- Second hash check: `provenance/originals_unchanged_check_after_predator.json`, `provenance/protected_hash_after_predator.json`
- Launcher logs for this stage: `launcher/logs/forward_pred_runs.log`, `launcher/logs/forward_pred_analyze.log`, plus `launcher/logs/forward_manifest_after_predator.json`

Predator code and parameter files (`code/predator.py`, `code/run_predator.py`, `code/analyze_predator.py`, `code/preflight_predator.py`, `params/predator.json5`, `params/predator_arms.json5`) were already in the first upload and were not overwritten.

Raw predator dumps (`data/runs/PRED.pkl`, about 150 MB) and `.pkl`/`.gz` files were not uploaded.

## Copyright / License
Copyright (c) 2026 Caitlyn Connor Randels. All rights reserved.

Viewing and interacting with the site at https://ccrandels.com/ is permitted. Copying, modifying, redistributing, or reusing the code, design, data, or concepts (including Oroboro, Orb logic, Unified System, and RMF) without written permission is prohibited.
