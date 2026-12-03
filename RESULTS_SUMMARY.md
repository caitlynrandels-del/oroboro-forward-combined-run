# RESULTS SUMMARY: forward combined run (inverse S* + wall stuck candidates, 3D ecosystem)

> **Speculative computational modelling only. No clinical claims, no medical advice. Traditional-medicine and mineral entries are model inputs set by an assumption, not recommendations. Every number below is a model output read from `data/analysis/`.**

Generated 2026-12-03 13:11 CST by `code/make_docs_forward.py` from `data/analysis/forward_results.json`, `arm_summary.csv`, `paired_differences.csv` and the other files named in each section.

## 1. What was run

- Engine: the bio-grounded 3D ecosystem (24³ tank, 7 organs, shared bloodstream, simultaneous monthly update, joint per-tank parameter sampling, Poisson shocks, cilia carpet with strings, provisional cell shading, monthly delta reconciliation), copied unchanged from `oroboro-metastasis-wall/code`. Niche ledger recorded in every tank (coupling off, so the BASE tank is the wall-run baseline tank).
- Paired design: every arm uses the same seed (cancer seed × 1000 + k), the same jointly sampled base parameters and the same shock schedule as BASE. Sponge OFF and ON. 5 cancer types.
- Size: 800 seeds per cancer type × 5 types × 2 sponge settings = 8000 paired tanks per arm, 10 arms, 80000 tanks in total. Stop reason: **precision** (rule: after ≥ 600 seeds/type, stop when every arm's Wilson 95% half-width on P(overt) and every paired difference vs BASE on overt, eliminated and reservoir is ≤ 0.01; cap 1500 seeds/type; 3 h budget). Runtime 110 min on 8 workers.
- Final worst 95% half-width: 0.0094.

**Arms**

| arm | what it is |
|---|---|
| BASE | wall-run baseline tank (no S*, no candidates) |
| SSTAR | inverse S* imposed forward: rim-weave start, closed-loop reconcile() every month from month 1, hold weight W_hold/J = 9.0 (W_hold = 8.991), Oasis gate 0.65 enforced |
| SSTAR_W8.9 | S* with the hold weight just below the minimum (W_hold/J = 8.9) - tightness check |
| GATE_ONLY | only the Oasis gate part of S* (threshold 0.65, shocks cannot move it); no mesh |
| RIM_STATIC | mesh + rim weave + gate, but the closed loop never runs (weave alone) |
| STUCK | the 9 wall-run stuck candidates at full dose: ginsenoside_Rg3, artemisinin_DHA, curcumin, astragalus_APS, Mn, EGCG, mistletoe_VA, Se, Mg |
| SSTAR_STUCK | S* + the stuck candidates |
| LATE_12 | S*, but the closed loop starts at month 12 (rim weave holds before) |
| LATE_60 | same, loop from month 60 |
| LATE_108 | same, loop from month 108 |

## 2. Results per arm (95% CIs)

| arm | tanks | P(overt colony) | P(fully cleared) | P(dormant reservoir left) | dormant cells/tank | cleared share of shed cells |
|---|---|---|---|---|---|---|
| BASE | 8000 | 18.73% [17.89%, 19.59%] | 52.76% [51.67%, 53.85%] | 43.43% [42.34%, 44.51%] | 0.917 [0.859, 0.974] | 0.473 [0.465, 0.481] |
| SSTAR | 8000 | 0.00% [0.00%, 0.05%] | 53.77% [52.68%, 54.87%] | 46.23% [45.13%, 47.32%] | 1.058 [0.997, 1.120] | 0.490 [0.482, 0.498] |
| SSTAR_W8.9 | 8000 | 0.00% [0.00%, 0.05%] | 53.77% [52.68%, 54.87%] | 46.23% [45.13%, 47.32%] | 1.058 [0.997, 1.120] | 0.490 [0.482, 0.498] |
| GATE_ONLY | 8000 | 18.31% [17.48%, 19.18%] | 52.65% [51.55%, 53.74%] | 43.19% [42.11%, 44.28%] | 0.882 [0.829, 0.935] | 0.475 [0.466, 0.483] |
| RIM_STATIC | 8000 | 12.84% [12.12%, 13.59%] | 53.14% [52.04%, 54.23%] | 45.20% [44.11%, 46.29%] | 1.020 [0.960, 1.080] | 0.482 [0.473, 0.490] |
| STUCK | 8000 | 4.04% [3.63%, 4.49%] | 73.60% [72.62%, 74.55%] | 24.77% [23.84%, 25.73%] | 0.150 [0.137, 0.164] | 0.617 [0.607, 0.626] |
| SSTAR_STUCK | 8000 | 0.00% [0.00%, 0.05%] | 75.30% [74.34%, 76.23%] | 24.70% [23.77%, 25.66%] | 0.139 [0.127, 0.151] | 0.621 [0.612, 0.630] |
| LATE_12 | 8000 | 0.60% [0.45%, 0.79%] | 53.67% [52.58%, 54.77%] | 46.25% [45.16%, 47.34%] | 1.065 [1.003, 1.126] | 0.489 [0.481, 0.498] |
| LATE_60 | 8000 | 6.41% [5.90%, 6.97%] | 53.39% [52.29%, 54.48%] | 46.05% [44.96%, 47.14%] | 1.116 [1.051, 1.182] | 0.484 [0.476, 0.493] |
| LATE_108 | 8000 | 11.44% [10.76%, 12.15%] | 53.16% [52.07%, 54.25%] | 45.51% [44.42%, 46.61%] | 1.068 [1.005, 1.131] | 0.482 [0.473, 0.490] |

Definitions: overt = at least one visible colony at month 120; fully cleared (eliminated) = no overt, dormant or sponge-held cell left; reservoir = at least one dormant or sponge-held cell alive; cleared share = cleared cells / shed cells.

**Sponge OFF**

| arm | tanks | P(overt) | P(fully cleared) | dormant/tank |
|---|---|---|---|---|
| BASE | 4000 | 23.82% [22.53%, 25.17%] | 62.78% [61.27%, 64.26%] | 0.993 |
| SSTAR | 4000 | 0.00% [0.00%, 0.10%] | 64.78% [63.28%, 66.24%] | 1.259 |
| SSTAR_W8.9 | 4000 | 0.00% [0.00%, 0.10%] | 64.78% [63.28%, 66.24%] | 1.259 |
| GATE_ONLY | 4000 | 23.57% [22.29%, 24.92%] | 62.72% [61.21%, 64.21%] | 0.946 |
| RIM_STATIC | 4000 | 16.45% [15.33%, 17.63%] | 63.62% [62.12%, 65.10%] | 1.205 |
| STUCK | 4000 | 5.80% [5.12%, 6.57%] | 87.17% [86.10%, 88.18%] | 0.164 |
| SSTAR_STUCK | 4000 | 0.00% [0.00%, 0.10%] | 90.18% [89.21%, 91.06%] | 0.153 |
| LATE_12 | 4000 | 0.95% [0.69%, 1.30%] | 64.68% [63.18%, 66.14%] | 1.271 |
| LATE_60 | 4000 | 9.00% [8.15%, 9.93%] | 64.10% [62.60%, 65.57%] | 1.363 |
| LATE_108 | 4000 | 15.10% [14.02%, 16.24%] | 63.68% [62.17%, 65.15%] | 1.283 |

**Sponge ON**

| arm | tanks | P(overt) | P(fully cleared) | dormant/tank |
|---|---|---|---|---|
| BASE | 4000 | 13.63% [12.60%, 14.72%] | 42.75% [41.22%, 44.29%] | 0.840 |
| SSTAR | 4000 | 0.00% [0.00%, 0.10%] | 42.77% [41.25%, 44.31%] | 0.858 |
| SSTAR_W8.9 | 4000 | 0.00% [0.00%, 0.10%] | 42.77% [41.25%, 44.31%] | 0.858 |
| GATE_ONLY | 4000 | 13.05% [12.04%, 14.13%] | 42.58% [41.05%, 44.11%] | 0.818 |
| RIM_STATIC | 4000 | 9.22% [8.37%, 10.16%] | 42.65% [41.13%, 44.19%] | 0.835 |
| STUCK | 4000 | 2.27% [1.86%, 2.78%] | 60.02% [58.50%, 61.53%] | 0.137 |
| SSTAR_STUCK | 4000 | 0.00% [0.00%, 0.10%] | 60.42% [58.90%, 61.93%] | 0.125 |
| LATE_12 | 4000 | 0.25% [0.14%, 0.46%] | 42.68% [41.15%, 44.21%] | 0.859 |
| LATE_60 | 4000 | 3.82% [3.27%, 4.47%] | 42.68% [41.15%, 44.21%] | 0.870 |
| LATE_108 | 4000 | 7.78% [6.99%, 8.65%] | 42.65% [41.13%, 44.19%] | 0.854 |

## 3. Paired differences against BASE (same seeds; seed-half stability)

| arm | Δ P(overt) | Δ P(fully cleared) | Δ P(reservoir) | Δ dormant cells | Δ cleared share | overt effect stuck (both seed halves) | pairs whose overt status changed |
|---|---|---|---|---|---|---|---|
| SSTAR | -18.73 [-19.58, -17.87] points | +1.01 [+0.51, +1.51] points | +2.80 [+2.23, +3.37] points | +0.142 [+0.107, +0.176] | +0.017 [+0.014, +0.020] | yes | 18.7% |
| SSTAR_W8.9 | -18.73 [-19.58, -17.87] points | +1.01 [+0.51, +1.51] points | +2.80 [+2.23, +3.37] points | +0.142 [+0.107, +0.176] | +0.017 [+0.014, +0.020] | yes | 18.7% |
| GATE_ONLY | -0.41 [-0.89, +0.07] points | -0.11 [-0.58, +0.35] points | -0.24 [-0.73, +0.26] points | -0.035 [-0.062, -0.007] | +0.002 [-0.001, +0.004] | no | 4.8% |
| RIM_STATIC | -5.89 [-6.51, -5.27] points | +0.38 [-0.11, +0.86] points | +1.77 [+1.23, +2.32] points | +0.103 [+0.070, +0.137] | +0.009 [+0.006, +0.012] | yes | 8.3% |
| STUCK | -14.69 [-15.47, -13.90] points | +20.84 [+19.94, +21.74] points | -18.65 [-19.53, -17.77] points | -0.766 [-0.816, -0.716] | +0.144 [+0.137, +0.150] | yes | 14.9% |
| SSTAR_STUCK | -18.73 [-19.58, -17.87] points | +22.54 [+21.59, +23.48] points | -18.73 [-19.63, -17.82] points | -0.778 [-0.830, -0.726] | +0.148 [+0.142, +0.154] | yes | 18.7% |
| LATE_12 | -18.12 [-18.97, -17.28] points | +0.91 [+0.42, +1.41] points | +2.83 [+2.26, +3.39] points | +0.148 [+0.113, +0.183] | +0.016 [+0.013, +0.019] | yes | 18.1% |
| LATE_60 | -12.31 [-13.06, -11.56] points | +0.62 [+0.14, +1.11] points | +2.62 [+2.07, +3.18] points | +0.200 [+0.161, +0.238] | +0.012 [+0.009, +0.014] | yes | 13.2% |
| LATE_108 | -7.29 [-7.94, -6.64] points | +0.40 [-0.08, +0.88] points | +2.09 [+1.54, +2.64] points | +0.151 [+0.116, +0.187] | +0.009 [+0.006, +0.011] | yes | 9.3% |

**Other contrasts**

| contrast | Δ P(overt) | Δ P(fully cleared) | Δ dormant cells | any of these stuck |
|---|---|---|---|---|
| SSTAR_STUCK − SSTAR | +0.00 [+0.00, +0.00] points | +21.52 [+20.62, +22.43] points | -0.919 [-0.974, -0.865] | yes |
| SSTAR_STUCK − STUCK | -4.04 [-4.47, -3.61] points | +1.70 [+1.23, +2.17] points | -0.011 [-0.021, -0.002] | yes |
| SSTAR − GATE_ONLY | -18.31 [-19.16, -17.46] points | +1.12 [+0.89, +1.36] points | +0.176 [+0.153, +0.200] | yes |
| SSTAR − RIM_STATIC | -12.84 [-13.57, -12.10] points | +0.64 [+0.46, +0.81] points | +0.038 [+0.024, +0.052] | yes |
| SSTAR_W8.9 − SSTAR | +0.00 [+0.00, +0.00] points | +0.00 [+0.00, +0.00] points | +0.000 [+0.000, +0.000] | no |
| LATE_12 − SSTAR | +0.60 [+0.43, +0.77] points | -0.10 [-0.17, -0.03] points | +0.006 [+0.003, +0.010] | yes |
| LATE_60 − SSTAR | +6.41 [+5.88, +6.95] points | -0.39 [-0.52, -0.25] points | +0.058 [+0.044, +0.072] | yes |
| LATE_108 − SSTAR | +11.44 [+10.74, +12.13] points | -0.61 [-0.78, -0.44] points | +0.010 [-0.005, +0.024] | yes |

## 4. Did the combination stick? (interaction test)

Interaction = (SSTAR_STUCK − SSTAR) − (STUCK − BASE), paired per tank: does adding the candidates on top of S* do something different from adding them to the baseline? 'Stuck' = 95% CI excludes 0 and both seed halves agree in sign. File: `combination_interaction.csv`.

| outcome | interaction [95% CI] | stuck |
|---|---|---|
| overt_any | +14.69 [+13.90, +15.47] points | yes |
| eliminated | +0.69 [+0.06, +1.32] points | no |
| reservoir | -2.88 [-3.54, -2.21] points | yes |
| clear_frac | -0.013 [-0.016, -0.010] | yes |
| n_overt | +0.742 [+0.671, +0.812] | yes |
| n_dormant | -0.153 [-0.186, -0.120] | yes |
| n_reservoir | -0.177 [-0.214, -0.140] | yes |

## 5. Containment or real clearance? (hide versus purge)

Rules (file `hide_vs_purge.csv`): purge = overt down AND dormant archive down AND clearance up; hide/contain = overt down with the archive flat or up; expose/feed = overt or archive up.

| arm | against | class |
|---|---|---|
| SSTAR | BASE | hide/contain: overt down, dormant archive UP (cells held, not cleared) |
| SSTAR_W8.9 | BASE | hide/contain: overt down, dormant archive UP (cells held, not cleared) |
| GATE_ONLY | BASE | purge only: archive down or clearance up, overt n.s. |
| RIM_STATIC | BASE | hide/contain: overt down, dormant archive UP (cells held, not cleared) |
| STUCK | BASE | purge: overt down, archive down, clearance up (real clearance) |
| SSTAR_STUCK | BASE | purge: overt down, archive down, clearance up (real clearance) |
| LATE_12 | BASE | hide/contain: overt down, dormant archive UP (cells held, not cleared) |
| LATE_60 | BASE | hide/contain: overt down, dormant archive UP (cells held, not cleared) |
| LATE_108 | BASE | hide/contain: overt down, dormant archive UP (cells held, not cleared) |
| SSTAR_STUCK | SSTAR | purge only: archive down or clearance up, overt n.s. |
| SSTAR_STUCK | STUCK | purge: overt down, archive down, clearance up (real clearance) |

## 6. Second-arrival establishment (niche ledger, pooled cells)

| arm | first arrivals | later colonized | second arrivals (voxel already used) | later colonized |
|---|---|---|---|---|
| BASE | 15978 | 35.72% [34.98%, 36.47%] | 1930 | 43.37% [41.17%, 45.59%] |
| SSTAR | 12164 | 0.00% [0.00%, 0.03%] | 966 | 0.00% [0.00%, 0.40%] |
| SSTAR_W8.9 | 12164 | 0.00% [0.00%, 0.03%] | 966 | 0.00% [0.00%, 0.40%] |
| GATE_ONLY | 15605 | 36.44% [35.69%, 37.20%] | 1839 | 45.46% [43.20%, 47.74%] |
| RIM_STATIC | 13769 | 17.18% [16.56%, 17.82%] | 1320 | 17.12% [15.19%, 19.25%] |
| STUCK | 5638 | 10.45% [9.68%, 11.27%] | 180 | 13.33% [9.13%, 19.07%] |
| SSTAR_STUCK | 4880 | 0.00% [0.00%, 0.08%] | 131 | 0.00% [0.00%, 2.85%] |
| LATE_12 | 12245 | 0.44% [0.34%, 0.57%] | 993 | 0.00% [0.00%, 0.39%] |
| LATE_60 | 13238 | 5.95% [5.55%, 6.36%] | 1192 | 3.27% [2.40%, 4.44%] |
| LATE_108 | 13759 | 14.17% [13.60%, 14.77%] | 1325 | 13.74% [11.99%, 15.69%] |

## 7. S* mesh bookkeeping, tightness and late start

| arm | colonization tests | tests on an open (locked) edge | tests blocked | tanks with overt | node flips | newly seated cells on locked edges before reconcile | occupied edges left locked after reconcile (cell-months) | dormant cells on frustrated edges at m120 | occupied edges frustrated AND on an odd cycle at m120 | frustrated niche edges at m120 (of 119) | delta check failures | inversion check failures |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SSTAR | 49726 | 0 | 49726 | 0 | 41095 | 9475 | 0 | 8467/8467 | 7906/7906 | 53.6 | 0 | 0 |
| SSTAR_W8.9 | 49726 | 0 | 49726 | 0 | 41095 | 9475 | 0 | 8467/8467 | 7906/7906 | 53.6 | 0 | 0 |
| RIM_STATIC | 35743 | 5254 | 30489 | 1027 | 0 | 0 | 0 | 4975/8161 | 4556/7558 | 56.0 | 0 | 0 |
| SSTAR_STUCK | 3805 | 0 | 3805 | 0 | 16867 | 2983 | 0 | 1112/1112 | 1088/1088 | 54.5 | 0 | 0 |
| LATE_12 | 49657 | 81 | 49576 | 48 | 40879 | 9411 | 0 | 8517/8517 | 7946/7946 | 53.6 | 0 | 0 |
| LATE_60 | 44319 | 1451 | 42868 | 513 | 35155 | 8002 | 0 | 8931/8931 | 8275/8275 | 53.8 | 0 | 0 |
| LATE_108 | 36502 | 4227 | 32275 | 915 | 20105 | 4252 | 0 | 8546/8546 | 7910/7910 | 54.2 | 0 | 0 |

Occupied niche edges at month 120 in SSTAR, by kind: {'spoke': 4227, 'hoop': 4240, 'organ_hub': 0}. The Oasis gate sampled per tank (before S* pinned it to 0.65) averaged 0.649 (SD 0.030); 48.5% of tanks had sampled it above 0.65, so pinning lowered the gate in those tanks and raised it in the rest.

**Late-start ladder** (file `late_start_ladder.csv`)

| arm | loop start | tanks | P(overt) | dormant/tank | P(fully cleared) | tanks whose first colony came before the loop started | tanks whose first colony came after |
|---|---|---|---|---|---|---|---|
| SSTAR | 1 | 8000 | 0.00% [0.00%, 0.05%] | 1.058 | 53.77% | 0 | 0.0 |
| LATE_12 | 12 | 8000 | 0.60% [0.45%, 0.79%] | 1.065 | 53.67% | 37 | 11.0 |
| LATE_60 | 60 | 8000 | 6.41% [5.90%, 6.97%] | 1.116 | 53.39% | 501 | 12.0 |
| LATE_108 | 108 | 8000 | 11.44% [10.76%, 12.15%] | 1.068 | 53.16% | 909 | 6.0 |
| RIM_STATIC | None | 8000 | 12.84% [12.12%, 13.59%] | 1.020 | 53.14% | 1027 | nan |
| BASE | no mesh | 8000 | 18.73% [17.89%, 19.59%] | 0.917 | 52.76% | 1498 | nan |

## 8. Emergent clusters

**Arm effect-profile clusters** (average-linkage on standardized paired effects; `arm_effect_clusters.csv`): cluster 1: SSTAR_STUCK, STUCK; cluster 2: LATE_12, SSTAR, SSTAR_W8.9; cluster 3: GATE_ONLY, LATE_108, LATE_60, RIM_STATIC.

**Spatial clusters of settled cells** (26-connected voxel components, cell sample k < 100; `spatial_clusters_summary.csv`)

| arm | cells | tanks sampled | cells | clusters | clusters with ≥ 2 cells | largest cluster (cells) |
|---|---|---|---|---|---|---|
| BASE | dormant | 342 | 915 | 686 | 121 | 12 |
| BASE | overt | 342 | 850 | 470 | 129 | 32 |
| LATE_60 | dormant | 348 | 1127 | 808 | 174 | 14 |
| LATE_60 | overt | 348 | 92 | 82 | 8 | 3 |
| RIM_STATIC | dormant | 352 | 1020 | 767 | 143 | 11 |
| RIM_STATIC | overt | 352 | 317 | 248 | 37 | 11 |
| SSTAR | dormant | 343 | 1042 | 777 | 156 | 14 |
| SSTAR | overt | 343 | 0 | 0 | 0 | 0 |
| SSTAR_STUCK | dormant | 105 | 142 | 131 | 10 | 3 |
| SSTAR_STUCK | overt | 105 | 0 | 0 | 0 | 0 |
| STUCK | dormant | 121 | 143 | 128 | 13 | 3 |
| STUCK | overt | 121 | 49 | 46 | 3 | 2 |

**Where the dormant reservoir sits** (cell sample, k < 100; `dormant_by_organ_sample.csv`): BASE: liver 268, bone 184, lung 178, brain 109, peritoneum 72, skin 63, lymph 41; SSTAR: liver 315, lung 222, bone 200, brain 123, peritoneum 88, skin 51, lymph 43; RIM_STATIC: liver 299, lung 212, bone 194, brain 121, peritoneum 93, skin 60, lymph 41; LATE_60: liver 330, lung 247, bone 211, brain 139, peritoneum 102, skin 55, lymph 43; STUCK: brain 40, lung 31, bone 28, liver 26, peritoneum 11, skin 5, lymph 2; SSTAR_STUCK: brain 38, lung 36, liver 27, bone 26, peritoneum 12, lymph 2, skin 1.

## 9. Locked edges

Two kinds of 'locked edge' exist in this run: (a) mesh edges (NaCl rule; a dormant cell on a LOCKED edge could colonize, on a FRUSTRATED edge it cannot) - see section 7; (b) the cilia carpet's phase-locked organ-to-organ tethers (`locked_edges.csv`).

| arm | locked cilia tethers/tank | Δ vs BASE | pairs where the tether count differs | lung wave lock | frozen dormant organs/tank |
|---|---|---|---|---|---|
| BASE | 4.099 | +0.0000 | 0.00% | 1.6% | 0.056 |
| SSTAR | 4.099 | +0.0000 | 0.00% | 1.6% | 0.065 |
| SSTAR_W8.9 | 4.099 | +0.0000 | 0.00% | 1.6% | 0.065 |
| GATE_ONLY | 4.099 | +0.0000 | 0.00% | 1.6% | 0.053 |
| RIM_STATIC | 4.099 | +0.0000 | 0.00% | 1.6% | 0.060 |
| STUCK | 4.099 | +0.0000 | 0.00% | 1.6% | 0.008 |
| SSTAR_STUCK | 4.099 | +0.0000 | 0.00% | 1.6% | 0.008 |
| LATE_12 | 4.099 | +0.0000 | 0.00% | 1.6% | 0.065 |
| LATE_60 | 4.099 | +0.0000 | 0.00% | 1.6% | 0.060 |
| LATE_108 | 4.099 | +0.0000 | 0.00% | 1.6% | 0.060 |

## 10. Overlaps

Which tanks each arm rescued from a visible colony (BASE had one, the arm did not), newly cleared, or lost clearance; Jaccard overlap between arms (`overlaps.csv`).

| arm | tanks rescued from overt | tanks newly fully cleared | tanks that lost full clearance |
|---|---|---|---|
| SSTAR | 1498 | 248 | 167 |
| SSTAR_W8.9 | 1498 | 248 | 167 |
| GATE_ONLY | 210 | 175 | 184 |
| RIM_STATIC | 567 | 207 | 177 |
| STUCK | 1184 | 1679 | 12 |
| SSTAR_STUCK | 1498 | 1845 | 42 |
| LATE_12 | 1451 | 240 | 167 |
| LATE_60 | 1022 | 224 | 174 |
| LATE_108 | 662 | 209 | 177 |

| arm A | arm B | set | A | B | both | Jaccard |
|---|---|---|---|---|---|---|
| SSTAR | SSTAR_W8.9 | rescued_from_overt | 1498 | 1498 | 1498 | 1.000 |
| SSTAR | SSTAR_W8.9 | newly_eliminated | 248 | 248 | 248 | 1.000 |
| SSTAR | SSTAR_W8.9 | lost_elimination | 167 | 167 | 167 | 1.000 |
| SSTAR | GATE_ONLY | rescued_from_overt | 1498 | 210 | 210 | 0.140 |
| SSTAR | GATE_ONLY | newly_eliminated | 248 | 175 | 175 | 0.706 |
| SSTAR | GATE_ONLY | lost_elimination | 167 | 184 | 167 | 0.908 |
| SSTAR | RIM_STATIC | rescued_from_overt | 1498 | 567 | 567 | 0.379 |
| SSTAR | RIM_STATIC | newly_eliminated | 248 | 207 | 207 | 0.835 |
| SSTAR | RIM_STATIC | lost_elimination | 167 | 177 | 167 | 0.944 |
| SSTAR | STUCK | rescued_from_overt | 1498 | 1184 | 1184 | 0.790 |
| SSTAR | STUCK | newly_eliminated | 248 | 1679 | 209 | 0.122 |
| SSTAR | STUCK | lost_elimination | 167 | 12 | 6 | 0.035 |
| SSTAR | SSTAR_STUCK | rescued_from_overt | 1498 | 1498 | 1498 | 1.000 |
| SSTAR | SSTAR_STUCK | newly_eliminated | 248 | 1845 | 244 | 0.132 |
| SSTAR | SSTAR_STUCK | lost_elimination | 167 | 42 | 34 | 0.194 |
| STUCK | SSTAR_STUCK | rescued_from_overt | 1184 | 1498 | 1184 | 0.790 |
| STUCK | SSTAR_STUCK | newly_eliminated | 1679 | 1845 | 1592 | 0.824 |
| STUCK | SSTAR_STUCK | lost_elimination | 12 | 42 | 11 | 0.256 |

## 11. Residual patterns

- Additive model per arm and outcome (paired difference ~ cancer + sponge); the largest absolute group-mean residual is 0.2899 (`residuals_by_group.csv`).
- How much of each arm's outcome is already fixed by the paired baseline tank (`baseline_explains.csv`):

| arm | outcome | R² explained by baseline | same status as baseline |
|---|---|---|---|
| SSTAR | eliminated | 0.803 | 94.8% |
| SSTAR | n_dormant | 0.690 | - |
| SSTAR_W8.9 | eliminated | 0.803 | 94.8% |
| SSTAR_W8.9 | n_dormant | 0.690 | - |
| GATE_ONLY | eliminated | 0.828 | 95.5% |
| GATE_ONLY | n_dormant | 0.774 | - |
| RIM_STATIC | eliminated | 0.817 | 95.2% |
| RIM_STATIC | n_dormant | 0.704 | - |
| STUCK | eliminated | 0.392 | 78.9% |
| STUCK | n_dormant | 0.405 | - |
| SSTAR_STUCK | eliminated | 0.337 | 76.4% |
| SSTAR_STUCK | n_dormant | 0.294 | - |
| LATE_12 | eliminated | 0.806 | 94.9% |
| LATE_12 | n_dormant | 0.686 | - |
| LATE_60 | eliminated | 0.810 | 95.0% |
| LATE_60 | n_dormant | 0.662 | - |
| LATE_108 | eliminated | 0.816 | 95.2% |
| LATE_108 | n_dormant | 0.681 | - |

## 12. Strongest clearance signals

| arm | outcome | paired change vs BASE |
|---|---|---|
| SSTAR_STUCK | eliminated | +22.54 [+21.59, +23.48] points |
| STUCK | eliminated | +20.84 [+19.94, +21.74] points |
| SSTAR_STUCK | clear_frac | +0.148 [+0.142, +0.154] |
| STUCK | clear_frac | +0.144 [+0.137, +0.150] |
| SSTAR_W8.9 | clear_frac | +0.017 [+0.014, +0.020] |
| SSTAR | clear_frac | +0.017 [+0.014, +0.020] |
| LATE_12 | clear_frac | +0.016 [+0.013, +0.019] |
| LATE_60 | clear_frac | +0.012 [+0.009, +0.014] |
| SSTAR | eliminated | +1.01 [+0.51, +1.51] points |
| SSTAR_W8.9 | eliminated | +1.01 [+0.51, +1.51] points |

## 13. Cell shading (provisional four bands)

| arm | dark | quiet | active | overt |
|---|---|---|---|---|
| BASE | 63.32% | 27.44% | 1.12% | 8.11% |
| SSTAR | 66.96% | 28.86% | 4.18% | 0.00% |
| SSTAR_W8.9 | 66.96% | 28.86% | 4.18% | 0.00% |
| GATE_ONLY | 63.39% | 27.59% | 0.98% | 8.05% |
| RIM_STATIC | 65.16% | 28.32% | 2.78% | 3.73% |
| STUCK | 87.00% | 11.49% | 0.25% | 1.26% |
| SSTAR_STUCK | 88.08% | 11.37% | 0.55% | 0.00% |
| LATE_12 | 66.82% | 28.84% | 4.14% | 0.20% |
| LATE_60 | 65.65% | 28.61% | 3.55% | 2.20% |
| LATE_108 | 65.17% | 28.35% | 2.84% | 3.64% |

Share of all cell-months in each band (`shade_bands.csv`; paired band differences in `shade_paired.csv`). Shading reconciliation failures: 0.

## 14. Redstone torch, fixSyntax and reconciliation

- fixSyntax at setup (loose-syntax `params/sstar.json5` and `params/forward_arms.json5`): 8 repairs (strict JSON parse failed -> text repair = 2; strip // comments = 2; single quotes -> double quotes = 2; trailing commas removed = 2); torch corrections at setup: 0.
- Redstone torch (v4 `update_sequence.torch`, read-only): 9 validations of the S* settings at setup; 80000 per-tank validations of the ledger threshold edit (0 corrections); 0 runtime torch calls on out-of-range effective probabilities (0 corrections); 2060 torch corrections inside the engine (2060 from mid-run parameter-jump shocks, 0 at parameter build; inherited behaviour, same schedule in every arm). Conflicting candidate mappings: 0. Runtime fixSyntax clamps: 0.
- Runtime event log `data/runs/FWD_events.jsonl.gz`: no torch/fixSyntax/conflict events were raised during the runs.
- Delta reconciliation: 9600000 monthly whole-vs-parts / stock-flow / Levy / sponge checks, 0 failures. Mesh delta checks (occupancy whole = sum of K=4 parts): 4344000 months reconciled, 0 failures; inversion-check failures 0.

## 15. SEPARATE FINAL STAGE: Claude-chat arms

Not completed at the time this summary was written (see ITERATION_LOG.md).

## 16. Caveats

- S*, the mesh, the hold weight and the closed loop are **schematic mechanisms** ported from the inverse copy of the native model; no biological counterpart is claimed. Under W_hold/J ≥ 9 with the loop from month 1, zero colonization is guaranteed by construction (every occupied edge is frustrated before any newly seated cell can attempt colonization), so the informative outputs are what happens to the cells that are held (dormant reservoir, clearance, second arrivals) and how fast it leaks when the conditions are weakened.
- The hop rule, niche repair and AdaptOrDie re-seating of the native model have no counterpart in the eco engine and were not ported.
- Candidate effect sizes are the wall run's single assumed weak prior (β = 0.15 log-units per mapped channel at full dose); the run shows how those assumptions travel through the model, not real-world potency.
- The stuck candidates were selected from the wall run's results, so their effect here is not an independent estimate.
