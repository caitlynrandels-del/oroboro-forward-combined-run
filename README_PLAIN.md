# Forward combined run — plain-language guide

> **Speculative computational modelling only. No clinical claims and no medical advice.** Traditional-medicine and mineral names below are model inputs, not recommendations. Every number is a model output read from `data/analysis/` (and, for earlier studies, from the files named in `COMPARISON.md`).

This folder holds one more **forward** run of the 3D ecosystem model. It takes two things learned earlier and puts them into the same tanks, on the same random seeds, so the comparison is fair:

1. **S\***, a closed-loop “hold” rule ported from the inverse (backwards) run: a polarity mesh on the seven organs, a hold weight at the computed minimum (and just below it), and a monthly restabilization of the weave.
2. The **nine “stuck” candidates** from the wall run (the combinations whose effects stayed consistent there): ginsenoside_Rg3, artemisinin_DHA, curcumin, astragalus_APS, Mn, EGCG, mistletoe_VA, Se, Mg.

The question the run was built to answer: **when you hold cells so they cannot form a visible colony, do those cells later disappear (real clearance), or do they just sit there (containment / a dormant reservoir)?**

A separate final stage (Claude-chat “predator / carpet-damping” arms) is **not** part of this first results package. It is run only after this folder has been saved and zipped; see `ITERATION_LOG.md`.

---

## What was fed in

- The ecosystem engine from the wall run (24³ tank, seven organs, shared bloodstream, monthly snapshot update, joint parameter sampling, shocks, cilia carpet, provisional cell shading). Nothing in the wall, inverse, ecosystem, v3, or v4 folders was edited.
- The S\* mesh and weave solver copied from the inverse run (79 nodes, 149 edges; per-organ wheels of 20 local edges, 17 occupiable; exact minimum hold weight \(W^*/J = 9\) on all seven niches). Hop, niche repair, and AdaptOrDie were **not** ported.
- Wall-run baseline tanks as the BASE arm (preflight: 30/30 tanks identical to the wall run’s `W.pkl`). With the S\* layer off, 10/10 tanks matched the wall tank exactly.
- Preflight 10/10 at 11:09 CST on 3 December 2026, including: under S\* at \(W/J = 9\) with the loop from month 1, zero colonization tests landed on an open edge.

## Arms and size

800 seeds per cancer type × 5 cancer types × sponge OFF and ON = **8,000 paired tanks per arm**, **10 arms**, **80,000 tanks**. Same seeds, same sampled parameters, and the same shock schedule in every arm. Adaptive stop: at least 600 seeds/type, batches of 200, cap 1,500, 3-hour budget; stop when every 95% half-width (Wilson P(overt) per arm, and paired differences vs BASE on overt, eliminated, and reservoir) is ≤ 0.01. The run stopped on **precision** at 800 seeds/type (worst half-width 0.0094) after 110 minutes (11:09:51–12:59:53 CST, 8 workers). Reconciliation failures: 0. Mesh delta and inversion-check failures: 0.

| Arm | What it is |
|---|---|
| BASE | Wall-run baseline tank. No S\*, no candidates. |
| SSTAR | S\* from month 1, hold weight at the minimum (\(W_\mathrm{hold}/J = 9.0\)), Oasis gate pinned at 0.65. |
| SSTAR_W8.9 | The same, but the hold weight just below the minimum (8.9). Tightness check. |
| GATE_ONLY | Only the Oasis gate (0.65, shocks cannot move it). No mesh. |
| RIM_STATIC | Mesh + rim weave + gate, but the closed loop never runs. |
| STUCK | The nine wall-run stuck candidates at full dose. |
| SSTAR_STUCK | S\* plus those nine candidates. |
| LATE_12, LATE_60, LATE_108 | S\*, but the closed loop starts at month 12, 60, or 108 (rim weave holds until then). |

---

## Results, with 95% confidence intervals

“Overt” = at least one visible colony left at month 120. “Fully cleared” (eliminated) = no overt, dormant, or sponge-held cell left. “Reservoir” = at least one dormant or sponge-held cell still alive.

| Arm | P(overt colony) | P(fully cleared) | P(reservoir left) | Dormant cells / tank |
|---|---|---|---|---|
| BASE | 18.73% [17.89, 19.59] | 52.76% [51.67, 53.85] | 43.43% [42.34, 44.51] | 0.917 [0.859, 0.974] |
| SSTAR | 0.00% [0.00, 0.05] | 53.77% [52.68, 54.87] | 46.23% [45.13, 47.32] | 1.058 [0.997, 1.120] |
| SSTAR_W8.9 | 0.00% [0.00, 0.05] | 53.77% [52.68, 54.87] | 46.23% [45.13, 47.32] | 1.058 [0.997, 1.120] |
| GATE_ONLY | 18.31% [17.48, 19.18] | 52.65% [51.55, 53.74] | 43.19% [42.11, 44.28] | 0.882 [0.829, 0.935] |
| RIM_STATIC | 12.84% [12.12, 13.59] | 53.14% [52.04, 54.23] | 45.20% [44.11, 46.29] | 1.020 [0.960, 1.080] |
| STUCK | 4.04% [3.63, 4.49] | 73.60% [72.62, 74.55] | 24.77% [23.84, 25.73] | 0.150 [0.137, 0.164] |
| SSTAR_STUCK | 0.00% [0.00, 0.05] | 75.30% [74.34, 76.23] | 24.70% [23.77, 25.66] | 0.139 [0.127, 0.151] |
| LATE_12 | 0.60% [0.45, 0.79] | 53.67% [52.58, 54.77] | 46.25% [45.16, 47.34] | 1.065 [1.003, 1.126] |
| LATE_60 | 6.41% [5.90, 6.97] | 53.39% [52.29, 54.48] | 46.05% [44.96, 47.14] | 1.116 [1.051, 1.182] |
| LATE_108 | 11.44% [10.76, 12.15] | 53.16% [52.07, 54.25] | 45.51% [44.42, 46.61] | 1.068 [1.005, 1.131] |

SSTAR and SSTAR_W8.9 were **identical** in this sample (including every colonization test and every paired difference). Dropping the hold weight just below the computed minimum did not open a breach in these 8,000 tanks.

## Containment versus real clearance

This is the main result, and it did **not** change relative to the small development sample: **S\* alone contains; it does not clear.**

- **SSTAR vs BASE** (stuck, both seed halves agree): overt falls by 18.73 points to zero, but fully-cleared tanks rise only **+1.01 [+0.51, +1.51] points**, the dormant count **goes up** by 0.142 [0.107, 0.176] cells/tank, and the reservoir share rises +2.80 points. Cells that would have formed a visible colony are held, not removed. Class: **hide / contain**.
- **STUCK vs BASE** (stuck): overt −14.69 [−15.47, −13.90] points, fully cleared **+20.84 [+19.94, +21.74] points**, dormant −0.766, reservoir −18.65 points. Class: **purge / real clearance**.
- **SSTAR_STUCK vs BASE** (stuck): overt to zero (−18.73 points) **and** fully cleared **+22.54 [+21.59, +23.48] points** (the strongest clearance signal in the run), dormant −0.778. Class: **purge**. Adding the nine candidates on top of S\* is what turns containment into clearance of the held reservoir: SSTAR_STUCK − SSTAR gives fully cleared +21.52 [+20.62, +22.43] points and dormant −0.919, with overt already at zero.
- **GATE_ONLY** is almost BASE. The overt change vs BASE is −0.41 [−0.89, +0.07] points (not stuck). The gate alone is not the mechanism.
- **RIM_STATIC** (stuck on overt): overt only −5.89 points, fully cleared not stuck, dormant up. The static rim weave is only a partial hold, because cells that land on spokes can still sit on an open edge (5,254 colonization tests on an open edge; 1,027 tanks with an overt colony).
- **Late start leaks**, mostly from colonies that already formed before the loop turned on: P(overt) 0.60% / 6.41% / 11.44% when the loop starts at month 12 / 60 / 108. Of LATE_108’s overt tanks, 909 had their first colony before month 108 and only 6 after.

Sponge OFF shows the same pattern more sharply (SSTAR_STUCK fully cleared 90.18% vs BASE 62.78%; SSTAR fully cleared only 64.78%, with a larger dormant pile). Sponge ON keeps a bigger residual reservoir under every arm.

Second-arrival establishment (pooled cells that landed in a niche voxel already used): BASE 43.37% of second arrivals later colonized; SSTAR and SSTAR_STUCK **0%** (none of 966 and 131 second arrivals colonized). STUCK lowers it to 13.33% but does not zero it.

## Which combinations stuck

“Stuck” here means the 95% CI excludes 0 and both seed halves (even/odd *k*) agree on the sign.

Stuck vs BASE on overt: SSTAR, SSTAR_W8.9, RIM_STATIC, STUCK, SSTAR_STUCK, LATE_12, LATE_60, LATE_108. **Not** stuck: GATE_ONLY.

On fully-cleared vs BASE, stuck: SSTAR, SSTAR_W8.9, STUCK, SSTAR_STUCK, LATE_12, LATE_60. Not stuck: GATE_ONLY, RIM_STATIC, LATE_108.

The formal interaction test (does adding the candidates on top of S\* differ from adding them to BASE?) is stuck for overt, reservoir, clearance share, and dormant count, and **not** stuck for the eliminated-fraction interaction (+0.69 [+0.06, +1.32] points; seed halves did not agree).

## Clusters, locked edges, overlaps, residuals

- **Effect-profile clusters:** (1) STUCK and SSTAR_STUCK — the clearance pair; (2) SSTAR, SSTAR_W8.9, LATE_12 — early-loop containment; (3) GATE_ONLY, RIM_STATIC, LATE_60, LATE_108 — weaker or leaky holds.
- **Spatial clusters** (sample of tanks with *k* < 100): under SSTAR there are no overt clusters and the dormant cells stay mostly small groups (largest 14). Under STUCK / SSTAR_STUCK the dormant sample is much smaller (largest cluster size 3). The dormant reservoir, when it remains, still sits mainly in liver, lung, and bone (under STUCK / SSTAR_STUCK the leftover counts are small and more evenly spread, with brain no longer at the bottom of the list).
- **Mesh locked vs frustrated edges:** under SSTAR, 49,726 colonization tests, **0** on an open (locked) edge, all 49,726 blocked; 8,467/8,467 dormant cells at month 120 sit on frustrated edges. After reconcile, occupied edges left locked: 0. RIM_STATIC and the late-start arms are the ones that still see open-edge tests.
- **Cilia-carpet locked tethers** are the same in every arm (4.099 per tank, Δ vs BASE = 0). The S\* mesh and the candidates do not move those tethers. Frozen dormant organs per tank fall with STUCK / SSTAR_STUCK (0.056 → 0.008).
- **Overlaps:** SSTAR and SSTAR_W8.9 rescued the exact same 1,498 tanks from a visible colony (Jaccard 1.0). SSTAR_STUCK rescued those same 1,498 and newly fully-cleared 1,845 tanks (1,592 of them overlapping STUCK’s 1,679 newly cleared; Jaccard 0.824). S\* and STUCK share most rescued-from-overt tanks (Jaccard 0.790) but almost none of the newly cleared set (Jaccard 0.122) — another way of seeing containment vs purge.
- **Residuals:** the largest absolute group-mean residual after an additive cancer+sponge model is 0.2899. For SSTAR, 94.8% of tanks have the same cleared/not-cleared status as their BASE pair (baseline already explains R² = 0.803 of elimination). For SSTAR_STUCK that drops to 76.4% same status and R² = 0.337 — the candidates actually change who is cleared.

## Shading, MIDI, torch / fixSyntax

Provisional four-band shading (share of all cell-months): BASE is 8.11% overt-band; SSTAR is 0% overt-band but a higher “active” band (4.18% vs 1.12%) as held cells sit; STUCK / SSTAR_STUCK shift heavily into the dark band (87.00% / 88.08%). Shading reconciliation failures: 0.

MIDI files in `midi/` are an **encoding** of three exemplar tanks (contained / cleared / big-reservoir, each under BASE, SSTAR, and SSTAR_STUCK), not a finding. A mesh track was added for S\* arms.

Torch / fixSyntax counts (from `data/analysis/forward_results.json`):

- Setup fixSyntax repairs: **8** (the two loose-syntax files `params/sstar.json5` and `params/forward_arms.json5`; each needed a text repair, comment strip, single-quote fix, and trailing-comma fix).
- Setup torch corrections: 0. S\* torch validations at setup: **9**.
- Per-tank ledger-threshold torch validations: **80,000**, with **0** corrections.
- Runtime torch calls on out-of-range effective probabilities: 0. Runtime fixSyntax clamps: 0. Conflicting candidate mappings: 0.
- Engine shock-jump torch corrections: **2,060** (inherited wall-engine behaviour; the same shock schedule in every arm; 0 at parameter build).
- Runtime event log `data/runs/FWD_events.jsonl.gz`: no torch / fixSyntax / conflict events.
- Reconciliation: 9,600,000 monthly whole-vs-parts / stock-flow / Levy / sponge checks, 0 failures; 4,344,000 mesh occupancy-part checks, 0 failures; inversion-check failures 0.

## Caveats and failures

- S\*, the mesh, the hold weight, and the closed loop are schematic mechanisms ported from the inverse copy of a different (native polarity-mesh) model. No biological counterpart is claimed. Under \(W_\mathrm{hold}/J \ge 9\) with the loop from month 1, zero colonization is guaranteed by construction in this port, so the informative outputs are what happens to the held cells, and how fast the hold leaks when the conditions are weakened. In this sample the hold also did not leak at 8.9; that is an observation, not a new guarantee.
- Hop, niche repair, and AdaptOrDie were not ported.
- Candidate effect sizes are the wall run’s single assumed weak prior (β = 0.15 log-units per mapped channel at full dose). The stuck list was selected from the wall run, so the effect here is not an independent estimate.
- The first charts pass failed (matplotlib rejected a slightly negative error bar from a Wilson lower bound of ~10⁻²⁰ on a zero rate). That was a plotting bug, not a data bug; it was clipped and the charts were regenerated. Analysis and MIDI had already succeeded and were not rerun.
- The Claude-chat predator / carpet-damping stage is a **separate final stage** and was not run before this package was saved.

More detail: `RESULTS_SUMMARY.md`. Comparisons to the wall run, the inverse run, and the earlier 1.21M forward study: `COMPARISON.md`. Stage-by-stage history: `ITERATION_LOG.md`.
