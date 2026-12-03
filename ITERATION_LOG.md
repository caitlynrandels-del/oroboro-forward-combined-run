# ITERATION LOG — forward combined run

Speculative computational modelling only. No clinical claims. Times are America/Chicago (CST, UTC−6), as recorded in launcher logs and the box clock converted to that zone.

Protected folders were not modified or deleted. Nothing was pushed to GitHub. The live `run_forward.py` job (parent PID 847627) was not stopped, restarted, or rerun.

## What was fed in (built before the main run)

Copied into `/workspace/forward-combined-run` (hashes in `provenance/copied_code_sha256.txt`):

- Wall-run engine and params: `code/*.py`, `params/*`, `sources/*`, launcher (oro, Makefile, README, PROCESS, ORIGINAL_SHA256, lib, knowledge), plus a new `launcher/jobs/forward`.
- Inverse-run mesh and weave: `oro_mesh.py`, `weave_solver.py`, plus `inverse_loop_reference_copy.py`.
- `code/hash_dirs.py` hashes the protected trees (wall, inverse, ecosystem, ecosystem-bio, v3, v4, oroboro-launcher, oroboro-research, prevention-sim, metastasis-sim), excluding `__pycache__`. Before-hashes: `provenance/protected_hash_before.json` (taken 17:02 UTC / 11:02 CST).

S\* port (see `code/sstar.py`, `params/sstar.json5`): NaCl polarity mesh on the seven organs; hold weight at \(W^*/J = 9\) (and a tightness arm at 8.9); rim-weave start; closed-loop restabilization \(E = F@J - F@h\) with the same tie rule as the inverse loop (covers → hamming → index); seating bowl depth 0.5; Oasis gate pinned at 0.65 and the shock multiplier on it pinned at 1; monthly delta check and 12-month inversion check. Hop, repair, and AdaptOrDie were not ported. Ledger coupling is off, so BASE is the wall baseline tank.

Arms (`params/forward_arms.json5`): BASE, SSTAR, SSTAR_W8.9, GATE_ONLY, RIM_STATIC, STUCK (the nine wall stuck candidates listed in README_PLAIN.md), SSTAR_STUCK, LATE_12, LATE_60, LATE_108. Adaptive stop: min 600 seeds/type, batches of 200, cap 1,500, 3 h budget, stop when every relevant 95% half-width ≤ 0.01.

Redstone torch is v4 `update_sequence.torch` (read-only, `log_path=False`). Loose-syntax json5 files go through `fixsyntax.py`. Bytecode writes into v4 are avoided with `PYTHONDONTWRITEBYTECODE=1` / `python3 -B`.

A small development sample (not the main result; later deleted from the zip as `data/_dev`) already showed S\* as containment and STUCK as purge. GATE_ONLY was added to separate the gate from the mesh; SSTAR_L / PRED_SSTAR exist only in the later predator stage.

## Stage history (from `launcher/logs/forward_manifest.json`)

| Stage | Script | Exit | Window (CST, 3 Dec 2026) | Notes |
|---|---|---|---|---|
| preflight | preflight_forward.py | 0 | 11:09:08–11:09:46 (38 s) | PASS 10/10. See below. |
| runs | run_forward.py | 0 | 11:09:51–12:59:53 (6,602 s) | Not restarted. Adaptive stop on precision. |
| analyze | analyze_forward.py | 0 | 13:10:17–13:10:21 (5 s) | 21 files in `data/analysis/`. |
| midi | midi_forward.py | 0 | 13:10:21–13:10:27 (6 s) | 9 exemplar encodings + `encoding_summary.json`. |
| charts (1st) | charts_forward.py | 1 | 13:10:27–13:10:31 (4 s) | Failed: negative yerr. See Failures. |
| charts (2nd) | charts_forward.py | 0 | 13:11:03–13:11:08 (5 s) | 15 charts in `charts/`. |
| docs | make_docs_forward.py | 0 | 13:11:08 (0 s) | `RESULTS_SUMMARY.md`, `COMPARISON.md`. |
| README / log | handwritten | — | 13:11–13:20 CST | `README_PLAIN.md`, this file. Numbers taken from `data/analysis/` and the generated docs. |
| guard + zip | hash_dirs.py + zip | — | after README; before predator | First package, without the predator stage. |
| pred_preflight, pred_runs, pred_analyze, pred_docs, zip_final | predator scripts | — | **not yet run** at first zip | Separate final stage, only after the main zip exists. |

### Preflight (11:09 CST)

`data/preflight_status.txt`: PASS 10/10.

- fixSyntax and torch self-checks on bad inputs (NaN hold_ratio, bowl_depth 1.5 clamped, numeric-string / unknown-weave repairs).
- Loose-syntax S\* and arm files parsed through fixSyntax.
- Exact minimum hold weight \(W^*/J = 9\) on all 7 ported niches.
- BASE reproduces wall-run `W.pkl` baseline tanks 30/30 on the recorded end-state columns.
- S\* layer off: end-state signature identical to `wall.run_wall_tank` 10/10.
- S\* (\(W/J = 9\), loop from month 1), 40 tanks: zero colonization tests on an open edge, zero overt, delta/inversion checks clean.
- Stuck design is the nine wall-run stuck candidates at full dose; no conflicting channel mappings.

### Main run (11:09:51–12:59:53 CST)

Launcher command: `ORO_STAGES=runs bash launcher/oro python launcher/jobs/forward`. Parent PID 847627, workers 847655–847662. The job was left running across helper interruptions; it was not killed or rerun.

Log (`launcher/logs/forward_runs.log`):

- `[FWD] seeds/type=600 rows=60000 worst 95% half-width=0.0109 t=4809s` — just above the 0.01 stop, so a further batch of 200 ran.
- `[FWD] seeds/type=800 rows=80000 worst 95% half-width=0.0094 t=6596s`
- `[FWD] DONE stop=precision seeds/type=800 rows=80000 events=0 recon_fail=0 ss_delta_bad=0 ss_inv_bad=0 runtime=6600s`

Output: `data/runs/FWD.pkl` (171 MB) and `data/runs/FWD_events.jsonl.gz` (empty of runtime events). 8,000 tanks per arm, 80,000 tanks total.

### Analysis, MIDI, charts, docs (13:10–13:11 CST)

Invoked as `ORO_STAGES=analyze,midi,charts,docs`. Analyze and MIDI succeeded on the first pass. Charts failed, were fixed (plotting only), and charts+docs were rerun through the launcher. Analyze and MIDI were not rerun. The main run was not rerun.

## Failures and fixes in this finishing pass

1. **Charts yerr (13:10 CST).** `charts_forward.py` chart 09 died with `ValueError: 'yerr' must not contain negative values`. Cause: Wilson lower bounds of ~2.7×10⁻²⁰ on a true-zero first-arrival rate for SSTAR and SSTAR_W8.9, so `estimate − lo` was a tiny negative. Fix: clip error-bar magnitudes at 0 (`err()` helper). No analysis numbers were changed. Second charts pass wrote all 15 PNGs.
2. **Predator / carpet-damping stage** is intentionally not in the first zip. It starts only after guard + zip of the main package.
3. Earlier development notes (not regressions of the main run): a `/tmp` import path issue was avoided by running from `code/`; `analyze_forward.py` must import `eco` before `mdb` so the v4 path is set; an inversion check that was a tautology was replaced with a recomputation from charges (with and without global negation) before preflight; `PYTHONDONTWRITEBYTECODE=1` keeps bytecode out of the v4 tree (hashes already exclude `__pycache__`).

## Torch / fixSyntax / reconciliation (main run)

From `data/analysis/forward_results.json` → `torch_fixsyntax`:

- Setup fixSyntax: 8 repairs (2 files × 4 rules: strict-JSON text repair, comment strip, single quotes, trailing commas).
- Setup torch corrections: 0. S\* torch validations: 9.
- Ledger-threshold torch calls: 80,000; corrections: 0.
- Wall/runtime probability torch calls: 0; runtime fixSyntax: 0; conflicts: 0.
- Engine shock-jump torch corrections: 2,060 (0 at parameter build); inherited wall-engine behaviour, same schedule in every arm.
- Runtime event log: no events.
- Reconciliation: 9,600,000 monthly checks, 0 failures. Mesh delta checks: 4,344,000, 0 failures. Inversion-check failures: 0.

## Main-run headline (for the first zip)

S\* imposed forward on this ecosystem **contains but does not clear**: P(overt) goes from 18.73% to 0.00%, while P(fully cleared) only rises +1.01 [+0.51, +1.51] points and the dormant reservoir **increases**. The nine stuck candidates **purge** (P(fully cleared) +20.84 points). S\* plus those candidates keeps overt at 0 and raises P(fully cleared) +22.54 [+21.59, +23.48] points — the strongest clearance signal. SSTAR and SSTAR_W8.9 were identical in this sample (no tightness breach at 8.9). The gate alone does not do it. A static rim weave only partially holds (spokes can be open). Late starts leak, mostly from colonies that already formed before the loop turned on. Full numbers, CIs, clusters, overlaps, residuals, and shading: `RESULTS_SUMMARY.md` and `README_PLAIN.md`.

## Hash / zip (first package)

`data/_dev` (development scratch, including a 40-tank FWD.pkl and draft docs) is deleted before the first zip, so it is not part of the deliverable. Guard writes `provenance/protected_hash_after.json` and `provenance/originals_unchanged_check.json`. Zips:

- `/workspace/forward-combined-run-results.zip` (full)
- `/workspace/forward-combined-run-summary.zip` (slim, no `.pkl`/`.gz`, cap 20 MB)

The predator stage, if it runs, is logged below this line after the first zip, and the zips are rebuilt by `zip_final`.

---

## Separate final stage: Claude-chat predator / carpet-damping arms

Not started at the time of the first zip. To be invoked only after the main results zip exists: `ORO_STAGES=pred_preflight,pred_runs`, then `pred_analyze,pred_docs`, then this log and README are updated, then guard + `zip_final`. If that stage cannot be completed, that fact stays here and the main results stand.

## Separate final stage: Claude-chat predator / carpet-damping arms (completed)

The main forward package (RESULTS_SUMMARY.md, COMPARISON.md, README_PLAIN.md, data/analysis/, charts 01–15, and the already-delivered `/workspace/forward-combined-run-summary.zip`) was left unchanged. `pred_docs` / `make_docs_forward.py` was not invoked, so those main docs were not overwritten. Model code was not changed. The live `run_predator.py` job (PIDs 885804, workers 885822–885829) was not stopped, restarted, or rerun.

| Stage | Script | Exit | Window (CST, 3 Dec 2026) | Notes |
|---|---|---|---|---|
| pred_preflight | preflight_predator.py | 0 | 13:13:20–13:13:40 (20 s) | PASS 4/4. |
| pred_runs | run_predator.py | 0 | 13:13:40–14:22:59 (4,160 s) | 300 seeds/type, 81,000 tanks, recon_fail=0, runtime 4,158 s. Progress: 50/300 t=609s, 100 t=1486s, 150 t=2071s, 200 t=2757s, 250 t=3484s, 300 t=4155s. Output `data/runs/PRED.pkl` (150 MB). |
| pred_analyze | analyze_predator.py | 0 | 14:28:27–14:28:31 (4 s) | `data/analysis_predator/` (4 files) and charts 16–17 only. |
| PREDATOR_RESULTS.md | handwritten from those files | — | 14:28–14:35 CST | Separate document; main docs not rewritten. |
| guard (2nd) | hash_dirs.py | — | after this log | originals-unchanged check repeated. |
| zips | custom; not `zip_final` | — | after guard | Full results zip refreshed. New `/workspace/forward-combined-run-predator-summary.zip` (slim, no .pkl/.gz, cap 20 MB). Existing `/workspace/forward-combined-run-summary.zip` left untouched. |

Headline of this stage (full CIs in PREDATOR_RESULTS.md): the base predator is a modest stuck purge vs BASE_L (overt −2.73 points, fully cleared +1.37). The strongest clearance signal is PRED_LATE (overt −12.77, fully cleared +8.97). Global carpet damping alone is expose/feed (overt up, fully cleared down); selective damping is less harmful than global but still expose/feed vs BASE_L, and both dampers blunt a predator. SSTAR_L and PRED_SSTAR remain hide/contain vs BASE_L; adding the predator trims the held archive by only +0.47 fully-cleared points vs SSTAR_L and does not turn containment into the main run’s STUCK-scale clearance. Escape happened in 90.13% of the escape-arm tanks (median month 31). Resistance barely materialised (mean end resistance 0.0044). Documented simplification: organ-level predator, not voxel-level.

### Second originals-unchanged check (14:31:30 CST)

`provenance/originals_unchanged_check.json`: **unchanged=false**. Nine of ten protected trees still match the before-hash taken at 11:02 CST (wall, inverse, ecosystem, ecosystem-bio, v3, v4, oroboro-research, prevention-sim, metastasis-sim). The exception is `/workspace/oroboro-launcher`: file count 21 → 22, because a new file `knowledge/universal_decomposition.md` appeared at 14:20 CST (mtime 20:20:28 UTC) while `run_predator.py` was still running. That file was not written by this job (this job only writes under `/workspace/forward-combined-run` and the zip paths under `/workspace`). The first guard, at 13:13:04 CST, had all ten trees unchanged. The new file was left in place; the protected tree was not edited to “fix” the hash.
