# COMPARISON: forward combined run vs the forward baseline, the wall run and the inverse run

> Speculative computational modelling only; no clinical claims. Numbers from earlier runs are read at generation time from the files named in each row; nothing in those folders was changed (hash check in `provenance/originals_unchanged_check.json`).

Generated 2026-12-03 13:11 CST by `code/make_docs_forward.py`.

## 1. Against the forward baseline (same tanks)

The BASE arm is the wall run's baseline tank re-run on the same seeds (preflight: 30/30 tanks identical to `oroboro-metastasis-wall/data/runs/W.pkl`). In this run BASE gives P(overt) 18.73% [17.89%, 19.59%], P(fully cleared) 52.76% [51.67%, 53.85%], P(reservoir) 43.43% [42.34%, 44.51%].

Wall-run baseline over its 15,000 pairs (`/workspace/oroboro-metastasis-wall/data/analysis/overall_paired.csv`): P(overt) 18.96%, P(eliminated) 52.67%, P(reservoir) 43.47%. The two baselines are the same model on overlapping seed ranges (this run: k < 800; wall: k < 1500).

## 2. Against the wall run

| arm | source | Δ P(overt) | Δ P(eliminated) | Δ dormant cells |
|---|---|---|---|---|
| wall joint random mix (all 24 candidates, Bernoulli 0.5), 15,000 pairs | /workspace/oroboro-metastasis-wall/data/analysis/overall_paired.csv | -5.44 [-5.83, -5.05] points | +4.95 [+4.58, +5.31] points | -0.264 [-0.283, -0.245] |
| wall MAX (all 24 at full strength), sponge OFF, 2,000 pairs | /workspace/oroboro-metastasis-wall/data/analysis/max_arm_paired.csv | -20.90 [-22.69, -19.11] points | +29.95 [+27.94, +31.96] points | -0.903 [-1.017, -0.789] |
| wall MAX (all 24 at full strength), sponge ON, 2,000 pairs | /workspace/oroboro-metastasis-wall/data/analysis/max_arm_paired.csv | -12.65 [-14.11, -11.19] points | +25.60 [+23.66, +27.54] points | -0.782 [-0.890, -0.675] |
| wall timing arm: 8 blockers at full dose, months 1-120, ledger on, 4,000 pairs | /workspace/oroboro-metastasis-wall/data/analysis/ledger_F_timing.csv | -14.17 [-15.27, -13.08] points | +18.65 [+17.43, +19.87] points | -0.715 [-0.783, -0.647] |
| this run: STUCK vs BASE | data/analysis/paired_differences.csv | -14.69 [-15.47, -13.90] points | +20.84 [+19.94, +21.74] points | -0.766 [-0.816, -0.716] |
| this run: SSTAR vs BASE | data/analysis/paired_differences.csv | -18.73 [-19.58, -17.87] points | +1.01 [+0.51, +1.51] points | +0.142 [+0.107, +0.176] |
| this run: SSTAR_STUCK vs BASE | data/analysis/paired_differences.csv | -18.73 [-19.58, -17.87] points | +22.54 [+21.59, +23.48] points | -0.778 [-0.830, -0.726] |

Note: STUCK here = 9 candidates (the wall's 8 timing blockers + mistletoe), ledger coupling off; the wall timing arm used 8 blockers with the ledger coupling on.

Second arrival: the wall run's baseline (`/workspace/oroboro-metastasis-wall/data/analysis/ledger_D_second_arrival.csv`, ledger recorded only) had 35.3% of first arrivals and 43.5% of second arrivals later colonizing. This run, BASE: 35.7% and 43.4%; SSTAR: 0.0% and 0.0%.

## 3. Against the inverse run

The inverse run worked on a different model (the native polarity-mesh model, `oroboro-research/metastasis_native` copy) with its own baseline. Its numbers (`/workspace/inverse-backwards-run/data/verify_summary_all.csv`):

| inverse arm | id | runs | P(any colony) | dormant/run | P(eliminated) |
|---|---|---|---|---|---|
| native baseline (open loop) | A0_native_baseline | 10000 | 9.42% [8.85%, 10.01%] | 6.46 | 0.07% [0.03%, 0.14%] |
| S*: closed loop, W_hold = 8.991 | A1_Sstar_closed_loop | 10000 | 0.00% [0.00%, 0.04%] | 6.54 | 0.08% [0.03%, 0.16%] |
| static rim weave (bowl 0, escapes closed) | S1_static_rim_weave | 10000 | 0.00% [0.00%, 0.04%] | 6.54 | 0.08% [0.03%, 0.16%] |
| closed loop from month 12 | T_closed_start_12 | 5000 | 0.10% [0.03%, 0.23%] | 6.55 | 0.04% [0.00%, 0.14%] |
| closed loop from month 60 | T_closed_start_60 | 5000 | 2.42% [2.01%, 2.88%] | 6.53 | 0.04% [0.00%, 0.14%] |
| closed loop from month 108 | T_closed_start_108 | 5000 | 7.54% [6.82%, 8.31%] | 6.49 | 0.04% [0.00%, 0.14%] |

The same conditions imposed forward on the 3D ecosystem (this run):

| forward arm | tanks | P(overt) | dormant/tank | P(fully cleared) |
|---|---|---|---|---|
| BASE | 8000 | 18.73% [17.89%, 19.59%] | 0.917 | 52.76% [51.67%, 53.85%] |
| SSTAR | 8000 | 0.00% [0.00%, 0.05%] | 1.058 | 53.77% [52.68%, 54.87%] |
| SSTAR_W8.9 | 8000 | 0.00% [0.00%, 0.05%] | 1.058 | 53.77% [52.68%, 54.87%] |
| RIM_STATIC | 8000 | 12.84% [12.12%, 13.59%] | 1.020 | 53.14% [52.04%, 54.23%] |
| LATE_12 | 8000 | 0.60% [0.45%, 0.79%] | 1.065 | 53.67% [52.58%, 54.77%] |
| LATE_60 | 8000 | 6.41% [5.90%, 6.97%] | 1.116 | 53.39% [52.29%, 54.48%] |
| LATE_108 | 8000 | 11.44% [10.76%, 12.15%] | 1.068 | 53.16% [52.07%, 54.25%] |

Differences in set-up to keep in mind: the eco tanks have far fewer dormant cells per tank than the native runs; the eco static rim-weave arm uses the native landing rule (bowl depth 0.5, half the cells land on spokes) instead of the inverse's bowl-0 / escapes-closed variant; the inverse's late-start arms started the loop at months 12/60/108 on a native-coloured mesh, here the rim weave holds before the loop starts.

## 4. Against the original forward 1.21M study

From `/workspace/inverse-backwards-run/COMPARISON_TO_FORWARD.md` (which read the copied files of the 1.21M study): 484 conditions × 2,500 runs, baseline P(any colony) 21.72% (95% CI 20.15%–23.38%), dormant 10.38/run, P(eliminated) 0.00%; residual-free reached 100% only with shed_mult = 0. That study used the linear v3 cascade model, not the 3D ecosystem, so only the direction of the comparison is meaningful.

