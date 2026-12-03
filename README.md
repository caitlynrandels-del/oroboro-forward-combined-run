# oroboro-forward-combined-run

Combined forward run of the bio-grounded 3D metastasis-ecosystem tank with the S\* mesh condition found by the backward constraint-satisfaction study, plus the earlier wall-run candidate inputs, on paired tanks.

> **Speculative computational modelling only. No clinical claims.** Traditional-medicine entries, elements and other candidate inputs are model inputs with an assumed prior; they are not recommendations and not evidence of benefit.

## What is in this upload

The **main results are final** and are what this repository contains: 10 arms, 80,000 tanks (8,000 paired tanks per arm), analysis tables, charts, MIDI state text, docs, code, parameters, and launcher logs for the completed stages.

A **separate predator/carpet-damping stage is still running** and is **pending, to be added later**. It is not part of these results. See `SKIPPED_FILES.md`.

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
