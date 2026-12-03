# Predator / carpet-damping stage — index

> Speculative modeling only; no clinical claims.

This is a **separate final stage**, added after the main forward combined-run results were already saved. The main-run documents (`README_PLAIN.md`, `RESULTS_SUMMARY.md`, `COMPARISON.md`, `data/analysis/`, charts 01–15) were not rewritten.

- `PREDATOR_RESULTS.md` — results with 95% confidence intervals, hide-versus-purge classes, the damping tradeoff, containment arms, escape/resistance, torch/fixSyntax counts, and caveats.
- `data/analysis_predator/` — `pred_arm_summary.csv`, `pred_paired.csv`, `pred_hide_vs_purge.csv`, `pred_results.json`.
- `charts/16_predator_arms_forest.svg`, `charts/17_predator_kills.svg` — SVG wrappers with the PNG embedded (same form as charts 01–15).
- `ITERATION_LOG.md` — appended stage history (earlier sections left verbatim).
- `params/predator.json5`, `params/predator_arms.json5` and `code/predator.py`, `code/run_predator.py`, `code/analyze_predator.py`, `code/preflight_predator.py` — already present from the first upload; not overwritten.
- `data/runs/PRED.pkl` was not uploaded.

The comparison baseline for this stage is `BASE_L` (niche-ledger coupling on), not the main run’s `BASE`.
