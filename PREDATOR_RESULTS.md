# SEPARATE FINAL STAGE: Claude-chat predator / carpet-damping arms

> **Speculative computational modelling only. No clinical claims and no medical advice.** Every number below is a model output read from `data/analysis_predator/` (and the preflight / run logs named in the text). This stage is **not** part of the main forward combined run. The main results in `RESULTS_SUMMARY.md`, `COMPARISON.md`, `README_PLAIN.md`, `data/analysis/`, and charts 01–15 were left unchanged.

Generated from `data/analysis_predator/pred_results.json`, `pred_arm_summary.csv`, `pred_paired.csv`, and `pred_hide_vs_purge.csv`, after `code/analyze_predator.py` ran through the launcher at 14:28 CST on 3 December 2026. Charts: `charts/16_predator_arms_forest.png`, `charts/17_predator_kills.png`.

## 1. What this stage is

A separate layer on the same 3D ecosystem engine: an assumed “engineered predator,” carpet **signal damping** (global or selective), cubby containment, a kill switch, an alarm cascade, death-seeded spread, a starvation bottleneck, a photothermal analog, and a tropism decoy. The parameter files (`params/predator.json5`, `params/predator_arms.json5`) were written during the wall run and were not read by any earlier stage. All values are **assumed analog parameters**, not measured biology.

Documented simplification (from `code/predator.py`, not a hidden change): the original spec is written at voxel resolution; the implementation lives at **organ** resolution (seven organ compartments plus blood). “Tumour voxels” here means organs that already hold settled (dormant or overt) cells. Kills are booked as ordinary clearance events so monthly reconciliation still has to balance. The eco engine itself was not modified. Niche-ledger coupling is **on** (unlike the main forward run), so the comparison baseline is `BASE_L`, not the main run’s `BASE`.

## 2. Arms and size

Fixed size, no adaptive stop: **300 seeds per cancer type × 5 types × sponge OFF and ON = 3,000 paired tanks per arm**, **27 arms**, **81,000 tanks**. Same seeds, same sampled parameters, and the same shock schedule in every arm. Runtime 4,158 s (13:13:40–14:22:59 CST, 8 workers). Reconciliation failures: 0 (9,720,000 monthly checks). Mesh delta / inversion-check failures (S\* arms): 0.

Preflight (13:13:20–13:13:40 CST): **PASS 4/4** — both spec files parsed through fixSyntax; torch / fixSyntax repaired a bad test input (`kill_max` 1.7 clamped to 1.0; string / flag / NaN / unknown-key repairs); predator-off tanks matched the ledger-on baseline 5/5; all 24 Claude-chat arms plus PRED_SSTAR ran with 0 reconciliation failures.

| Arm | What it is (from the arm-file note, or from `run_predator.py` for the two S\* link arms) |
|---|---|
| BASE_L | Ledger-on baseline. No predator, no S\*, no damping. |
| PRED | Homing predator; eats overt and dormant; replicates on contact. |
| PRED_OVERT_ONLY | Hide control: suppresses overt colonies, never touches the dormant archive. |
| PRED_MACRO | Macrophage-like: ignores the don’t-eat-me signal. |
| PRED_MICROBE | Tumour-core-colonising microbe-like: low-O2 / low-pH organs only. |
| PRED_ONCO | Oncolytic-virus-like: replicates in cells and bursts to neighbours. |
| PRED_ESCAPE | Loses selectivity mid-run. |
| PRED_RESIST | Target loss / heterogeneity. |
| PRED_ESC_KS | Escape + kill switch on systemic cost. |
| PRED_CUBBY | Cubbies: predator contained to tumour organs. |
| PRED_ESC_CUBBY | Escape + containment. |
| PRED_LATE | Predator released at month 61 (timing × archive). |
| CARPET_GLOBAL | Global signal damping; nothing killed. |
| CARPET_SELECT | Damping only near the tumour; nothing killed. |
| PRED_CARPET_GL | Predator under global damping (tradeoff test). |
| PRED_CARPET_SEL | Predator under selective damping. |
| ALARM | Alarm cascade / overreaction, with systemic cost. |
| ALARM_CARPET | Cascade + damping. |
| ALARM_CUBBY | Cascade + containment cap. |
| PRED_DEATHSEED | Kills release seeding material. |
| PRED_AGGR_SEED | Aggressive killing + death-seeded spread. |
| STARVE | Energy starvation (metabolic bottleneck). |
| PHOTOTHERMAL | Locally triggered heat kill where the marker is present. |
| DECOY | Tropism decoy: blocks / decoys the homing cues. |
| PRED_DECOY | Predator + decoy (does the decoy also blind the predator?). |
| SSTAR_L | S\* conditions, ledger on, no predator (link to the main run). |
| PRED_SSTAR | Base predator under S\* (does a predator turn S\* containment into clearance?). |

“Stuck” means the 95% CI on the paired difference excludes 0 **and** both seed halves (even/odd *k*) agree on the sign. The hide-vs-purge class in `pred_hide_vs_purge.csv` is a looser rule (it uses the CI sign, not the seed-half test, and can call “purge” when only dormant count or clearance share moved). Both are reported.

## 3. Results per arm (95% Wilson CIs)

Definitions match the main run: overt = at least one visible colony at month 120; fully cleared (eliminated) = no overt, dormant, or sponge-held cell left; reservoir = at least one dormant or sponge-held cell still alive. Dormant cells/tank and cleared share are means (paired CIs vs BASE_L are in section 4).

| Arm | P(overt) | P(fully cleared) | P(reservoir) | Dormant/tank | Cleared share |
|---|---|---|---|---|---|
| BASE_L | 19.83% [18.45, 21.30] | 52.07% [50.28, 53.85] | 43.37% [41.60, 45.15] | 0.975 | 0.482 |
| PRED | 17.10% [15.80, 18.49] | 53.43% [51.65, 55.21] | 42.43% [40.68, 44.21] | 0.831 | 0.498 |
| PRED_OVERT_ONLY | 17.67% [16.34, 19.07] | 53.13% [51.34, 54.91] | 42.80% [41.04, 44.58] | 0.903 | 0.493 |
| PRED_MACRO | 16.40% [15.12, 17.77] | 54.17% [52.38, 55.94] | 41.67% [39.91, 43.44] | 0.744 | 0.505 |
| PRED_MICROBE | 19.83% [18.45, 21.30] | 52.07% [50.28, 53.85] | 43.37% [41.60, 45.15] | 0.956 | 0.483 |
| PRED_ONCO | 19.27% [17.90, 20.72] | 52.33% [50.54, 54.12] | 43.20% [41.44, 44.98] | 0.949 | 0.485 |
| PRED_ESCAPE | 17.70% [16.38, 19.11] | 53.10% [51.31, 54.88] | 42.70% [40.94, 44.48] | 0.872 | 0.494 |
| PRED_RESIST | 17.13% [15.83, 18.52] | 53.43% [51.65, 55.21] | 42.43% [40.68, 44.21] | 0.841 | 0.498 |
| PRED_ESC_KS | 17.93% [16.60, 19.35] | 52.97% [51.18, 54.75] | 42.73% [40.97, 44.51] | 0.878 | 0.493 |
| PRED_CUBBY | 15.57% [14.31, 16.91] | 54.57% [52.78, 56.34] | 41.40% [39.65, 43.17] | 0.752 | 0.507 |
| PRED_ESC_CUBBY | 16.53% [15.25, 17.91] | 54.13% [52.35, 55.91] | 41.87% [40.11, 43.64] | 0.822 | 0.502 |
| PRED_LATE | 7.07% [6.20, 8.04] | 61.03% [59.28, 62.76] | 37.17% [35.45, 38.91] | 0.468 | 0.551 |
| CARPET_GLOBAL | 21.03% [19.61, 22.53] | 49.73% [47.95, 51.52] | 46.17% [44.39, 47.95] | 1.142 | 0.451 |
| CARPET_SELECT | 20.53% [19.13, 22.02] | 51.07% [49.28, 52.85] | 44.37% [42.60, 46.15] | 1.060 | 0.473 |
| PRED_CARPET_GL | 17.93% [16.60, 19.35] | 51.33% [49.54, 53.12] | 44.73% [42.96, 46.52] | 0.963 | 0.472 |
| PRED_CARPET_SEL | 17.93% [16.60, 19.35] | 52.30% [50.51, 54.08] | 43.77% [42.00, 45.55] | 0.932 | 0.488 |
| ALARM | 19.80% [18.41, 21.26] | 52.20% [50.41, 53.98] | 43.13% [41.37, 44.91] | 0.932 | 0.485 |
| ALARM_CARPET | 21.00% [19.58, 22.49] | 49.73% [47.95, 51.52] | 46.07% [44.29, 47.85] | 1.118 | 0.452 |
| ALARM_CUBBY | 19.83% [18.45, 21.30] | 52.13% [50.34, 53.92] | 43.27% [41.50, 45.05] | 0.963 | 0.482 |
| PRED_DEATHSEED | 17.17% [15.86, 18.56] | 53.43% [51.65, 55.21] | 42.43% [40.68, 44.21] | 0.831 | 0.499 |
| PRED_AGGR_SEED | 15.90% [14.64, 17.25] | 54.20% [52.41, 55.98] | 41.80% [40.05, 43.57] | 0.765 | 0.506 |
| STARVE | 18.07% [16.73, 19.48] | 52.17% [50.38, 53.95] | 43.20% [41.44, 44.98] | 0.925 | 0.487 |
| PHOTOTHERMAL | 19.53% [18.15, 20.99] | 52.13% [50.34, 53.92] | 43.07% [41.30, 44.85] | 0.893 | 0.495 |
| DECOY | 19.87% [18.48, 21.33] | 52.07% [50.28, 53.85] | 43.50% [41.74, 45.28] | 0.993 | 0.482 |
| PRED_DECOY | 16.70% [15.41, 18.08] | 53.53% [51.75, 55.31] | 42.40% [40.64, 44.18] | 0.819 | 0.501 |
| SSTAR_L | 0.00% [0.00, 0.13] | 53.07% [51.28, 54.85] | 46.93% [45.15, 48.72] | 1.081 | 0.498 |
| PRED_SSTAR | 0.00% [0.00, 0.13] | 53.53% [51.75, 55.31] | 46.47% [44.69, 48.25] | 1.009 | 0.502 |

## 4. Paired differences vs BASE_L (same seeds) and hide-vs-purge class

| Arm | Δ P(overt) | Δ P(fully cleared) | Δ dormant cells | Class vs BASE_L | Overt effect stuck? |
|---|---|---|---|---|---|
| PRED | −2.73 [−3.33, −2.14] | +1.37 [+0.95, +1.78] | −0.144 [−0.181, −0.106] | purge (real clearance) | yes |
| PRED_OVERT_ONLY | −2.17 [−2.69, −1.65] | +1.07 [+0.70, +1.43] | −0.072 [−0.093, −0.051] | purge (real clearance) | yes |
| PRED_MACRO | −3.43 [−4.10, −2.76] | +2.10 [+1.59, +2.61] | −0.231 [−0.284, −0.178] | purge (real clearance) | yes |
| PRED_MICROBE | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | −0.019 [−0.032, −0.006] | purge only (overt n.s.) | no |
| PRED_ONCO | −0.57 [−0.84, −0.30] | +0.27 [+0.08, +0.45] | −0.026 [−0.039, −0.012] | purge (real clearance) | yes |
| PRED_ESCAPE | −2.13 [−2.66, −1.61] | +1.03 [+0.67, +1.40] | −0.103 [−0.128, −0.077] | purge (real clearance) | yes |
| PRED_RESIST | −2.70 [−3.29, −2.11] | +1.37 [+0.95, +1.78] | −0.134 [−0.166, −0.101] | purge (real clearance) | yes |
| PRED_ESC_KS | −1.90 [−2.40, −1.40] | +0.90 [+0.56, +1.24] | −0.097 [−0.122, −0.072] | purge (real clearance) | yes |
| PRED_CUBBY | −4.27 [−5.01, −3.53] | +2.50 [+1.94, +3.06] | −0.223 [−0.268, −0.177] | purge (real clearance) | yes |
| PRED_ESC_CUBBY | −3.30 [−3.95, −2.65] | +2.07 [+1.56, +2.58] | −0.153 [−0.186, −0.121] | purge (real clearance) | yes |
| PRED_LATE | −12.77 [−13.96, −11.57] | +8.97 [+7.94, +9.99] | −0.507 [−0.573, −0.441] | purge (real clearance) | yes |
| CARPET_GLOBAL | +1.20 [+0.75, +1.65] | −2.33 [−2.88, −1.79] | +0.167 [+0.142, +0.192] | expose/feed | yes (overt up) |
| CARPET_SELECT | +0.70 [+0.39, +1.01] | −1.00 [−1.36, −0.64] | +0.085 [+0.066, +0.103] | expose/feed | yes (overt up) |
| PRED_CARPET_GL | −1.90 [−2.64, −1.16] | −0.73 [−1.41, −0.05] | −0.012 [−0.052, +0.028] | hide/contain (archive up) | yes |
| PRED_CARPET_SEL | −1.90 [−2.53, −1.27] | +0.23 [−0.27, +0.74] | −0.043 [−0.076, −0.009] | purge (real clearance) | yes |
| ALARM | −0.03 [−0.15, +0.08] | +0.13 [+0.00, +0.26] | −0.043 [−0.058, −0.029] | purge only (overt n.s.) | no |
| ALARM_CARPET | +1.17 [+0.71, +1.62] | −2.33 [−2.88, −1.79] | +0.143 [+0.120, +0.166] | expose/feed | yes (overt up) |
| ALARM_CUBBY | +0.00 [+0.00, +0.00] | +0.07 [−0.03, +0.16] | −0.012 [−0.020, −0.004] | purge only (overt n.s.) | no |
| PRED_DEATHSEED | −2.67 [−3.26, −2.08] | +1.37 [+0.95, +1.78] | −0.144 [−0.181, −0.107] | purge (real clearance) | yes |
| PRED_AGGR_SEED | −3.93 [−4.65, −3.22] | +2.13 [+1.62, +2.65] | −0.210 [−0.256, −0.164] | purge (real clearance) | yes |
| STARVE | −1.77 [−2.24, −1.30] | +0.10 [−0.01, +0.21] | −0.050 [−0.071, −0.029] | purge (real clearance) | yes |
| PHOTOTHERMAL | −0.30 [−0.50, −0.10] | +0.07 [−0.03, +0.16] | −0.082 [−0.106, −0.059] | purge (real clearance) | yes |
| DECOY | +0.03 [−0.03, +0.10] | +0.00 [+0.00, +0.00] | +0.018 [+0.007, +0.029] | expose/feed | no |
| PRED_DECOY | −3.13 [−3.78, −2.49] | +1.47 [+1.04, +1.90] | −0.156 [−0.196, −0.115] | purge (real clearance) | yes |
| SSTAR_L | −19.83 [−21.26, −18.41] | +1.00 [+0.15, +1.85] | +0.106 [+0.052, +0.160] | hide/contain (archive up) | yes |
| PRED_SSTAR | −19.83 [−21.26, −18.41] | +1.47 [+0.60, +2.34] | +0.034 [−0.022, +0.091] | hide/contain (archive up) | yes |

Notes on the class labels (where the looser rule can mislead):

- **PRED_OVERT_ONLY** is designed never to eat dormant cells (mean dormant kills = 0). It is still labelled “purge” because the dormant count fell anyway (−0.072, stuck) and the cleared share rose — an indirect effect of removing overt cells. Against PRED it is labelled **expose/feed**: more archive is left (dormant +0.072 vs PRED, stuck).
- **PRED_CARPET_SEL** is labelled “purge,” but the fully-cleared change vs BASE_L is **not significant** (+0.23 [−0.27, +0.74]) and the reservoir change is not significant. Only overt and a small dormant drop are clearly down.
- **STARVE** and **PHOTOTHERMAL** are labelled “purge,” but fully-cleared is not significant (STARVE +0.10 [−0.01, +0.21]; PHOTOTHERMAL +0.07 [−0.03, +0.16]).
- **PRED_ONCO** is labelled “purge,” but the fully-cleared lift is small and **not stuck** (+0.27).
- **PRED_MICROBE** did not move overt, fully-cleared, or reservoir at all in this sample (paired differences exactly 0). Only a small dormant-count / clearance-share movement.

The strongest clearance signal in this stage is **PRED_LATE** (predator from month 61): fully cleared +8.97 points, overt −12.77 points, dormant −0.507, all stuck. Next among immediate-start predators: **PRED_CUBBY** (+2.50 fully cleared), **PRED_AGGR_SEED** (+2.13), **PRED_MACRO** (+2.10). The base predator (PRED) is real but modest: +1.37 fully cleared, −2.73 overt.

## 5. Damping tradeoff (global vs selective)

Damping **alone**, with nothing killed, makes the tanks worse (expose/feed), and **global damping is worse than selective**:

- CARPET_GLOBAL vs BASE_L (stuck): overt **+1.20** points, fully cleared **−2.33** points, dormant **+0.167**.
- CARPET_SELECT vs BASE_L (stuck): overt **+0.70**, fully cleared **−1.00**, dormant **+0.085**.
- CARPET_SELECT vs CARPET_GLOBAL: selective is less harmful (fully cleared +1.33 points, dormant −0.082, both stuck; overt −0.50 points, significant but not stuck). The file labels this contrast “purge,” which only means “better than global damping,” not that selective damping clears tanks.

Putting a predator under damping **blunts the predator**, more so under global damping:

- PRED_CARPET_GL vs PRED (stuck on clearance/archive): fully cleared **−2.10** points, reservoir **+2.30**, dormant **+0.131**. Overt is a bit worse than PRED (+0.83, significant, not stuck). Vs BASE_L this arm is **hide/contain** (overt down, reservoir up) and fully-cleared actually falls (−0.73, significant, not stuck).
- PRED_CARPET_SEL vs PRED (stuck): fully cleared **−1.13** points, reservoir **+1.33**, dormant **+0.101**, overt +0.83 (stuck). Selective damping also weakens the predator, but less than global (fully cleared 52.30% vs 51.33% under global vs 53.43% for PRED alone).

Alarm + damping follows the same pattern: ALARM_CARPET vs ALARM is expose/feed (fully cleared −2.47, reservoir +2.93, both stuck). Damping slightly cuts alarm cost (−0.072) but the outcome cost is a worse archive.

## 6. Containment arms (S\* on the ledger-on baseline)

**S\* still contains; it does not clear**, including when a predator is added.

- SSTAR_L vs BASE_L: overt 19.83% → **0.00%** (stuck), fully cleared only **+1.00 [+0.15, +1.85]** (significant, **not stuck**), reservoir **+3.57** points and dormant **+0.106** (both stuck). Class: **hide/contain**. First- and second-arrival establishment both 0.
- PRED_SSTAR vs BASE_L: overt still **0.00%**, fully cleared **+1.47 [+0.60, +2.34]** (stuck), but reservoir still **up +3.10** points (stuck). Class vs BASE_L: **hide/contain**. The predator under S\* ate 0.116 dormant cells/tank and **0** overt cells (there were no overt cells to eat).
- PRED_SSTAR vs SSTAR_L (stuck): fully cleared **+0.47 [+0.22, +0.71]** points, dormant **−0.071**, reservoir **−0.47** points, overt unchanged at 0. Class: **purge only** (overt already flat). That is a small trim of the held archive, **not** the kind of clearance the main run’s STUCK / SSTAR_STUCK arms produced (+20.84 / +22.54 points on a different, ledger-off baseline). Adding this predator does not turn S\* containment into real clearance.

PRED_CARPET_GL is the other hide/contain arm vs BASE_L (section 5): overt falls, but the archive and the fully-cleared share move the wrong way relative to a predator without damping.

## 7. Escape and resistance

- **PRED_ESCAPE**, **PRED_ESC_KS**, and **PRED_ESC_CUBBY**: the predator lost selectivity in **90.13%** of tanks; median escape month **31**. Escape tanks carry a systemic cost (mean 1.436, 0.711, and 1.406 respectively) and off-target burden (71.8, 35.5, and 70.3).
- Escape **shrinks** the base predator’s effect (PRED_ESCAPE vs BASE_L: overt −2.13 and fully cleared +1.03, both still stuck, versus PRED’s −2.73 and +1.37).
- **Kill switch** (PRED_ESC_KS): fired in **22.6%** of tanks. It cut systemic cost versus PRED_ESCAPE by **−0.725 [−0.787, −0.662]**, and off-target roughly in half, but the outcome contrast vs PRED_ESCAPE is slightly worse (overt +0.23 points, significant, not stuck; cleared share −0.0014, stuck). Class vs PRED_ESCAPE: **expose/feed**.
- **Cubbies + escape** (PRED_ESC_CUBBY vs PRED_ESCAPE): still a stuck **purge** (overt −1.17, fully cleared +1.03, dormant −0.051) and a small cost cut (−0.029). Containment still helps after selectivity is lost.
- **PRED_RESIST**: mean end-of-run resistance **0.0044**. Outcomes are almost the same as PRED (overt −2.70 vs −2.73; fully cleared identical at +1.37). Resistance barely materialised in this sample.
- **PRED_DEATHSEED** vs PRED: essentially no outcome difference (overt, eliminated, reservoir all compatible with zero). Death-seeding at this assumed rate did not undo — and did not add to — the predator’s effect. **PRED_AGGR_SEED** (more aggressive killing plus death-seeding) is stronger than PRED vs BASE_L (fully cleared +2.13, stuck).
- **PRED_DECOY** vs PRED: the decoy did **not** clearly blind the predator (overt −0.40 vs PRED, significant, not stuck; class “hide: overt down, archive flat”). DECOY alone is expose/feed with a small dormant increase.

## 8. Torch, fixSyntax, and reconciliation

From `pred_results.json` and the per-tank columns in `PRED.pkl`:

- Setup fixSyntax: **4** events (2 files × 2 rules: “strict JSON parse failed → text repair” and “strip // comments” on `predator.json5` and `predator_arms.json5`).
- Setup torch on the arm files: none in the production load (the clamp of `kill_max` 1.7 → 1.0 was a preflight self-test only).
- Ledger-threshold torch calls: **81,000**; corrections: **0**.
- Runtime probability torch calls (`torch_calls`): **0**. Runtime fixSyntax clamps: **0**. Wall / build torch corrections: **0**.
- Engine shock-jump torch corrections: **2,202** (inherited wall-engine behaviour; the same shock schedule in every arm). `torch_corr` in the analysis file is this 2,202.
- Reconciliation: 9,720,000 monthly checks, **0** failures. Shading reconciliation failures: 0. Mesh delta / inversion failures: 0.

## 9. Caveats and anything only partly implemented

- This is a schematic, assumed-parameter layer. No biological counterpart is claimed for the predator, the carpet, the cubbies, the alarm, or the analogs (starve, photothermal, decoy).
- **Resolution is simplified:** the spec is voxel-level; the code is organ-level (seven organs + blood), as documented in `code/predator.py`. Burst “neighbours” are the two nearest organs by centre distance. “Core” is an organ whose overt mass density is at least `core_thr`.
- Ledger coupling is on, seed count is 300/type (not 800), and BASE_L is not the main run’s BASE. Do not subtract percentages across the two stages as if they were the same tanks.
- The hide-vs-purge classifier can label an arm “real clearance” when fully-cleared is weak or not stuck (see section 4). The paired CIs and the stuck flag are the stricter record.
- The base predator’s clearance effect is modest next to the main run’s nine-candidate STUCK arm, and **PRED_SSTAR does not convert S\* containment into that kind of clearance**.
- The predator dose can decay before many targets appear (visible in the small end-of-run predator population, e.g. PRED `pr_pop_end` ≈ 0.006); PRED_LATE’s much larger effect is consistent with releasing the predator after an archive has formed.
- Candidate / analog effect sizes are assumed. Nothing in this stage is a potency estimate.
- Second originals-unchanged hash check (14:31:30 CST): nine of ten protected trees still match the before-hash. `/workspace/oroboro-launcher` does not, because a new file `knowledge/universal_decomposition.md` appeared at 14:20 CST during the predator run. That file was not written by this job; the first check at 13:13:04 CST had all ten trees unchanged. See `ITERATION_LOG.md`.
- Main-run documents and charts 01–15 were not regenerated. Section 15 of `RESULTS_SUMMARY.md` still says this stage had not been completed at the time that file was written; this document is the record of the stage.

Nothing in this stage failed after preflight. The predator run was not stopped, restarted, or rerun. Model code was not changed. Analysis and the two predator charts were produced through the launcher (`ORO_STAGES=pred_analyze`). `pred_docs` was **not** run, so that `make_docs_forward.py` would not overwrite the already-delivered main `RESULTS_SUMMARY.md` and `COMPARISON.md`.
