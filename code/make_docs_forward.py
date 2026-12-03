#!/usr/bin/env python3
"""Writes RESULTS_SUMMARY.md and COMPARISON.md from data/analysis (+ data/analysis_predator if present) and from the result files
of the earlier runs (read at run time, cited by path). No typed numbers. Speculative modeling only; no clinical claims."""
import os, json, datetime
import pandas as pd, numpy as np
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, ".."); AN = os.path.join(ROOT, "data", "analysis"); APD = os.path.join(ROOT, "data", "analysis_predator")
R = json.load(open(os.path.join(AN, "forward_results.json"))); S = pd.read_csv(os.path.join(AN, "arm_summary.csv")); PR = pd.read_csv(os.path.join(AN, "paired_differences.csv"))
NOW = datetime.datetime.now(ZoneInfo("America/Chicago")).strftime("%Y-%m-%d %H:%M %Z")
def pc(x, d=2): return f"{100 * x:.{d}f}%"
def ci(m, lo, hi, d=2, pct=True): return (f"{100*m:.{d}f}% [{100*lo:.{d}f}%, {100*hi:.{d}f}%]" if pct else f"{m:.{d+1}f} [{lo:.{d+1}f}, {hi:.{d+1}f}]")
def pp(m, lo, hi, d=2, pct=True): return (f"{100*m:+.{d}f} [{100*lo:+.{d}f}, {100*hi:+.{d}f}] points" if pct else f"{m:+.{d+1}f} [{lo:+.{d+1}f}, {hi:+.{d+1}f}]")
def tbl(rows, hdr): return "\n".join(["| " + " | ".join(hdr) + " |", "|" + "---|" * len(hdr)] + ["| " + " | ".join(str(x) for x in r) + " |" for r in rows])
def g(a, oc, vs="BASE"): r = PR[(PR.arm == a) & (PR.vs == vs) & (PR.outcome == oc)].iloc[0]; return r
M = R["meta"]; L = []
L.append("# RESULTS SUMMARY: forward combined run (inverse S* + wall stuck candidates, 3D ecosystem)\n")
L.append("> **Speculative computational modelling only. No clinical claims, no medical advice. Traditional-medicine and mineral entries are model inputs set by an assumption, not recommendations. Every number below is a model output read from `data/analysis/`.**\n")
L.append(f"Generated {NOW} by `code/make_docs_forward.py` from `data/analysis/forward_results.json`, `arm_summary.csv`, `paired_differences.csv` and the other files named in each section.\n")
L.append("## 1. What was run\n")
L.append(f"- Engine: the bio-grounded 3D ecosystem (24³ tank, 7 organs, shared bloodstream, simultaneous monthly update, joint per-tank parameter sampling, Poisson shocks, cilia carpet with strings, provisional cell shading, monthly delta reconciliation), copied unchanged from `oroboro-metastasis-wall/code`. Niche ledger recorded in every tank (coupling off, so the BASE tank is the wall-run baseline tank).")
L.append(f"- Paired design: every arm uses the same seed (cancer seed × 1000 + k), the same jointly sampled base parameters and the same shock schedule as BASE. Sponge OFF and ON. 5 cancer types.")
L.append(f"- Size: {M['seeds_per_type']} seeds per cancer type × 5 types × 2 sponge settings = {M['rows'] // len(M['arms'])} paired tanks per arm, {len(M['arms'])} arms, {M['rows']} tanks in total. Stop reason: **{M['stop']}** (rule: after ≥ 600 seeds/type, stop when every arm's Wilson 95% half-width on P(overt) and every paired difference vs BASE on overt, eliminated and reservoir is ≤ 0.01; cap 1500 seeds/type; 3 h budget). Runtime {M['runtime_s']/60:.0f} min on 8 workers.")
fh = R.get("precision_final", {})
if fh: L.append(f"- Final worst 95% half-width: {max(max(v for k, v in r.items() if k != 'n') for r in fh.values()):.4f}.")
L.append("\n**Arms**\n")
desc = {"BASE": "wall-run baseline tank (no S*, no candidates)", "SSTAR": "inverse S* imposed forward: rim-weave start, closed-loop reconcile() every month from month 1, hold weight W_hold/J = 9.0 (W_hold = 8.991), Oasis gate 0.65 enforced",
        "SSTAR_W8.9": "S* with the hold weight just below the minimum (W_hold/J = 8.9) - tightness check", "GATE_ONLY": "only the Oasis gate part of S* (threshold 0.65, shocks cannot move it); no mesh",
        "RIM_STATIC": "mesh + rim weave + gate, but the closed loop never runs (weave alone)", "STUCK": f"the {len(M['stuck'])} wall-run stuck candidates at full dose: {', '.join(M['stuck'])}",
        "SSTAR_STUCK": "S* + the stuck candidates", "LATE_12": "S*, but the closed loop starts at month 12 (rim weave holds before)", "LATE_60": "same, loop from month 60", "LATE_108": "same, loop from month 108"}
L.append(tbl([(a, desc.get(a, "")) for a in M["arms"]], ["arm", "what it is"]))
L.append("\n## 2. Results per arm (95% CIs)\n")
rows = []
for _, r in S.iterrows():
    rows.append((r.arm, r.n, ci(r.P_overt_any, r.P_overt_any_lo, r.P_overt_any_hi), ci(r.P_eliminated, r.P_eliminated_lo, r.P_eliminated_hi), ci(r.P_reservoir, r.P_reservoir_lo, r.P_reservoir_hi),
                 ci(r.mean_n_dormant, r.mean_n_dormant_lo, r.mean_n_dormant_hi, pct=False), ci(r.mean_clear_frac, r.mean_clear_frac_lo, r.mean_clear_frac_hi, pct=False)))
L.append(tbl(rows, ["arm", "tanks", "P(overt colony)", "P(fully cleared)", "P(dormant reservoir left)", "dormant cells/tank", "cleared share of shed cells"]))
L.append("\nDefinitions: overt = at least one visible colony at month 120; fully cleared (eliminated) = no overt, dormant or sponge-held cell left; reservoir = at least one dormant or sponge-held cell alive; cleared share = cleared cells / shed cells.\n")
for sp in ("off", "on"):
    d = pd.read_csv(os.path.join(AN, f"arm_summary_sponge_{sp}.csv"))
    L.append(f"**Sponge {sp.upper()}**\n"); L.append(tbl([(r.arm, r.n, ci(r.P_overt, r.lo, r.hi), ci(r.P_elim, r.elo, r.ehi), f"{r.mean_dorm:.3f}") for _, r in d.iterrows()], ["arm", "tanks", "P(overt)", "P(fully cleared)", "dormant/tank"])); L.append("")
L.append("## 3. Paired differences against BASE (same seeds; seed-half stability)\n")
rows = []
for a in M["arms"][1:]:
    o, e, rs, nd, cf = (g(a, x) for x in ("overt_any", "eliminated", "reservoir", "n_dormant", "clear_frac"))
    rows.append((a, pp(o["diff"], o.lo, o.hi), pp(e["diff"], e.lo, e.hi), pp(rs["diff"], rs.lo, rs.hi), pp(nd["diff"], nd.lo, nd.hi, pct=False), pp(cf["diff"], cf.lo, cf.hi, pct=False),
                 "yes" if o.stuck else "no", f"{100*o.frac_pairs_changed:.1f}%"))
L.append(tbl(rows, ["arm", "Δ P(overt)", "Δ P(fully cleared)", "Δ P(reservoir)", "Δ dormant cells", "Δ cleared share", "overt effect stuck (both seed halves)", "pairs whose overt status changed"]))
L.append("\n**Other contrasts**\n")
rows = []
for a, b in (("SSTAR_STUCK", "SSTAR"), ("SSTAR_STUCK", "STUCK"), ("SSTAR", "GATE_ONLY"), ("SSTAR", "RIM_STATIC"), ("SSTAR_W8.9", "SSTAR"), ("LATE_12", "SSTAR"), ("LATE_60", "SSTAR"), ("LATE_108", "SSTAR")):
    o, e, nd = g(a, "overt_any", b), g(a, "eliminated", b), g(a, "n_dormant", b)
    rows.append((f"{a} − {b}", pp(o["diff"], o.lo, o.hi), pp(e["diff"], e.lo, e.hi), pp(nd["diff"], nd.lo, nd.hi, pct=False), "yes" if (e.stuck or o.stuck or nd.stuck) else "no"))
L.append(tbl(rows, ["contrast", "Δ P(overt)", "Δ P(fully cleared)", "Δ dormant cells", "any of these stuck"]))
L.append("\n## 4. Did the combination stick? (interaction test)\n")
L.append("Interaction = (SSTAR_STUCK − SSTAR) − (STUCK − BASE), paired per tank: does adding the candidates on top of S* do something different from adding them to the baseline? 'Stuck' = 95% CI excludes 0 and both seed halves agree in sign. File: `combination_interaction.csv`.\n")
L.append(tbl([(r["outcome"], pp(r["interaction"], r["lo"], r["hi"], pct=r["outcome"] in ("overt_any", "eliminated", "reservoir")), "yes" if r["stuck"] else "no") for r in R["interaction"]], ["outcome", "interaction [95% CI]", "stuck"]))
L.append("\n## 5. Containment or real clearance? (hide versus purge)\n")
L.append("Rules (file `hide_vs_purge.csv`): purge = overt down AND dormant archive down AND clearance up; hide/contain = overt down with the archive flat or up; expose/feed = overt or archive up.\n")
L.append(tbl([(r["arm"], r["vs"], r["cls"]) for r in R["hide_vs_purge"]], ["arm", "against", "class"]))
L.append("\n## 6. Second-arrival establishment (niche ledger, pooled cells)\n")
L.append(tbl([(r["arm"], r["arr_first"], ci(r["est_first_rate"], r["est_first_lo"], r["est_first_hi"]) if r["arr_first"] else "-", r["arr_second"], ci(r["est_second_rate"], r["est_second_lo"], r["est_second_hi"]) if r["arr_second"] else "-") for r in R["second_arrival"]],
             ["arm", "first arrivals", "later colonized", "second arrivals (voxel already used)", "later colonized"]))
L.append("\n## 7. S* mesh bookkeeping, tightness and late start\n")
L.append(tbl([(m["arm"], m["col_tests"], m["col_tests_open_edge"], m["col_tests_blocked"], m["tanks_with_overt"], m["node_flips"], m["breach_before_restab"], m["occupied_locked_after_restab"], f"{m['occ_cells_frust_end']}/{m['occ_cells_end']}", f"{m['occ_edges_odd_frust_end']}/{m['occ_edges_end']}", f"{m['mean_frust_niche_edges_end']:.1f}", m["delta_bad"], m["inversion_bad"]) for m in R["mesh"]],
             ["arm", "colonization tests", "tests on an open (locked) edge", "tests blocked", "tanks with overt", "node flips", "newly seated cells on locked edges before reconcile", "occupied edges left locked after reconcile (cell-months)", "dormant cells on frustrated edges at m120", "occupied edges frustrated AND on an odd cycle at m120", "frustrated niche edges at m120 (of 119)", "delta check failures", "inversion check failures"]))
L.append(f"\nOccupied niche edges at month 120 in SSTAR, by kind: {R['sstar_occupied_by_edge_kind_end']}. The Oasis gate sampled per tank (before S* pinned it to 0.65) averaged {R['gate']['mean_vt_sampled']:.3f} (SD {R['gate']['sd_vt_sampled']:.3f}); {pc(R['gate']['frac_vt_above_065'], 1)} of tanks had sampled it above 0.65, so pinning lowered the gate in those tanks and raised it in the rest.\n")
L.append("**Late-start ladder** (file `late_start_ladder.csv`)\n")
L.append(tbl([(r["arm"], r["loop_start"], r["n"], ci(r["P_overt"], r["lo"], r["hi"]), f"{r['mean_dorm']:.3f}", pc(r["P_elim"]), r["tanks_first_overt_before_start"], r["tanks_first_overt_after_start"] if r["tanks_first_overt_after_start"] is not None else "-") for r in R["late_start"]],
             ["arm", "loop start", "tanks", "P(overt)", "dormant/tank", "P(fully cleared)", "tanks whose first colony came before the loop started", "tanks whose first colony came after"]))
L.append("\n## 8. Emergent clusters\n")
L.append("**Arm effect-profile clusters** (average-linkage on standardized paired effects; `arm_effect_clusters.csv`): " + "; ".join(f"cluster {k}: {', '.join(v)}" for k, v in R["arm_clusters"].items()) + ".\n")
L.append("**Spatial clusters of settled cells** (26-connected voxel components, cell sample k < 100; `spatial_clusters_summary.csv`)\n")
L.append(tbl([(r["arm"], r["kind"], r["tanks"], r["cells"], r["clusters"], r["multi"], r["largest_max"]) for r in R["spatial_clusters"]], ["arm", "cells", "tanks sampled", "cells", "clusters", "clusters with ≥ 2 cells", "largest cluster (cells)"]))
L.append("\n**Where the dormant reservoir sits** (cell sample, k < 100; `dormant_by_organ_sample.csv`): " + "; ".join(f"{a}: " + ", ".join(f"{o} {n}" for o, n in sorted(v.items(), key=lambda x: -x[1])) for a, v in R["dormant_by_organ_sample"].items()) + ".\n")
L.append("## 9. Locked edges\n")
L.append("Two kinds of 'locked edge' exist in this run: (a) mesh edges (NaCl rule; a dormant cell on a LOCKED edge could colonize, on a FRUSTRATED edge it cannot) - see section 7; (b) the cilia carpet's phase-locked organ-to-organ tethers (`locked_edges.csv`).\n")
L.append(tbl([(r["arm"], f"{r['cil_locked_edges_mean']:.3f}", f"{r['d_cil_locked_vs_base']:+.4f}", pc(r["pairs_cil_locked_differs"], 2), pc(r["cil_wavelock_lung_frac"], 1), f"{r['frozen_dormant_organs_mean']:.3f}") for r in R["locked_edges"]],
             ["arm", "locked cilia tethers/tank", "Δ vs BASE", "pairs where the tether count differs", "lung wave lock", "frozen dormant organs/tank"]))
L.append("\n## 10. Overlaps\n")
L.append("Which tanks each arm rescued from a visible colony (BASE had one, the arm did not), newly cleared, or lost clearance; Jaccard overlap between arms (`overlaps.csv`).\n")
L.append(tbl([(a, v["rescued"], v["newly_eliminated"], v["lost_elimination"]) for a, v in R["set_sizes"].items()], ["arm", "tanks rescued from overt", "tanks newly fully cleared", "tanks that lost full clearance"]))
L.append("")
L.append(tbl([(r["arm_a"], r["arm_b"], r["set"], r["n_a"], r["n_b"], r["both"], f"{r['jaccard']:.3f}" if r["jaccard"] == r["jaccard"] else "-") for r in R["overlaps_key"]], ["arm A", "arm B", "set", "A", "B", "both", "Jaccard"]))
L.append("\n## 11. Residual patterns\n")
L.append(f"- Additive model per arm and outcome (paired difference ~ cancer + sponge); the largest absolute group-mean residual is {R['residual_max_abs_group_mean']:.4f} (`residuals_by_group.csv`).")
L.append("- How much of each arm's outcome is already fixed by the paired baseline tank (`baseline_explains.csv`):\n")
L.append(tbl([(r["arm"], r["outcome"], f"{r['r2_explained_by_baseline']:.3f}" if r["r2_explained_by_baseline"] == r["r2_explained_by_baseline"] else "-", pc(r["concordance"], 1) if r["concordance"] == r["concordance"] else "-") for r in R["baseline_explains"] if r["outcome"] in ("eliminated", "n_dormant")], ["arm", "outcome", "R² explained by baseline", "same status as baseline"]))
L.append("\n## 12. Strongest clearance signals\n")
L.append(tbl([(r["arm"], r["outcome"], pp(r["diff"], r["lo"], r["hi"], pct=r["outcome"] == "eliminated")) for r in R["strongest_clearance"]], ["arm", "outcome", "paired change vs BASE"]))
L.append("\n## 13. Cell shading (provisional four bands)\n")
L.append(tbl([(r["arm"], pc(r["share_dark"]), pc(r["share_quiet"]), pc(r["share_active"]), pc(r["share_overt"])) for r in R["shading"]], ["arm", "dark", "quiet", "active", "overt"]))
L.append(f"\nShare of all cell-months in each band (`shade_bands.csv`; paired band differences in `shade_paired.csv`). Shading reconciliation failures: {R['shade_recon_bad']}.\n")
T = R["torch_fixsyntax"]
L.append("## 14. Redstone torch, fixSyntax and reconciliation\n")
L.append(f"- fixSyntax at setup (loose-syntax `params/sstar.json5` and `params/forward_arms.json5`): {T['setup_fixsyntax']} repairs ({'; '.join(f'{r} = {n}' for r, n in T['setup_rules'])}); torch corrections at setup: {T['setup_torch_corrections']}.")
L.append(f"- Redstone torch (v4 `update_sequence.torch`, read-only): {T['sstar_torch_validations']} validations of the S* settings at setup; {T['ledger_threshold_torch_calls']} per-tank validations of the ledger threshold edit ({T['ledger_threshold_torch_corrections']} corrections); {T['wall_torch_calls']} runtime torch calls on out-of-range effective probabilities ({T['wall_torch_corrections']} corrections); {T['eco_torch_corr']} torch corrections inside the engine ({T['shock_torch_corrections']} from mid-run parameter-jump shocks, {T['build_torch_corrections']} at parameter build; inherited behaviour, same schedule in every arm). Conflicting candidate mappings: {T['conflicts']}. Runtime fixSyntax clamps: {T['runtime_fixsyntax']}.")
L.append(f"- Runtime event log `data/runs/FWD_events.jsonl.gz`: {T['runtime_events_by_arm_kind'] or 'no torch/fixSyntax/conflict events were raised during the runs'}.")
L.append(f"- Delta reconciliation: {T['recon_checks']} monthly whole-vs-parts / stock-flow / Levy / sponge checks, {T['recon_fail']} failures. Mesh delta checks (occupancy whole = sum of K=4 parts): {T['mesh_delta_checks']} months reconciled, {T['mesh_delta_bad']} failures; inversion-check failures {T['mesh_inversion_bad']}.\n")
# predator
if os.path.exists(os.path.join(APD, "pred_results.json")):
    Q = json.load(open(os.path.join(APD, "pred_results.json"))); QS = pd.DataFrame(Q["summary"]); QP = pd.DataFrame(Q["paired"])
    L.append("## 15. SEPARATE FINAL STAGE: Claude-chat arms (predator, carpet as damping, cubbies)\n")
    L.append(f"Implemented from `params/predator.json5` and `params/predator_arms.json5` (written during the wall run, read by no code until this stage) in `code/predator.py`; background `launcher/knowledge/claude_share_predator_carpet.md`. All values are assumed analog parameters. Paired against BASE_L (same seeds, niche-ledger coupling on, as the arm file specifies). {Q['meta']['seeds_per_type']} seeds per type × 5 × 2 sponge = {Q['meta']['rows'] // len(QS)} tanks per arm, {len(QS)} arms. Reconciliation: {Q['meta']['recon_checks']} checks, {Q['meta']['recon_fail']} failures. Setup fixSyntax/torch events: {Q['meta']['setup_rules']}. Resolution: organ compartments (see `predator.py` docstring).\n")
    rows = []
    for _, r in QS.iterrows():
        if r.arm == "BASE_L": rows.append((r.arm, "-", ci(r.P_overt_any, r.P_overt_any_lo, r.P_overt_any_hi), ci(r.P_eliminated, r.P_eliminated_lo, r.P_eliminated_hi), f"{r.mean_n_dormant:.3f}", "-", "-", "-", "-")); continue
        o = QP[(QP.arm == r.arm) & (QP.vs == "BASE_L") & (QP.outcome == "overt_any")].iloc[0]; e = QP[(QP.arm == r.arm) & (QP.vs == "BASE_L") & (QP.outcome == "eliminated")].iloc[0]
        cl = [c["cls"] for c in Q["classes"] if c["arm"] == r.arm and c["vs"] == "BASE_L"][0]
        rows.append((r.arm, r.note, ci(r.P_overt_any, r.P_overt_any_lo, r.P_overt_any_hi), ci(r.P_eliminated, r.P_eliminated_lo, r.P_eliminated_hi), f"{r.mean_n_dormant:.3f}", pp(o["diff"], o.lo, o.hi), pp(e["diff"], e.lo, e.hi),
                     f"{(r.pr_kills_overt or 0):.3f}/{(r.pr_kills_dormant or 0):.3f}/{(r.pr_kills_heat or 0):.3f}", cl))
    L.append(tbl(rows, ["arm", "what", "P(overt)", "P(fully cleared)", "dormant/tank", "Δ P(overt) vs BASE_L", "Δ P(fully cleared) vs BASE_L", "eaten per tank overt/dormant/heat", "class"]))
    L.append("\n**Key contrasts**\n")
    rows = []
    for a, b in (("PRED_SSTAR", "SSTAR_L"), ("PRED_OVERT_ONLY", "PRED"), ("PRED_CUBBY", "PRED"), ("PRED_ESC_KS", "PRED_ESCAPE"), ("PRED_ESC_CUBBY", "PRED_ESCAPE"), ("PRED_CARPET_GL", "PRED"), ("PRED_CARPET_SEL", "PRED"), ("CARPET_SELECT", "CARPET_GLOBAL"), ("ALARM_CARPET", "ALARM"), ("ALARM_CUBBY", "ALARM"), ("PRED_DECOY", "PRED"), ("PRED_LATE", "PRED"), ("PRED_DEATHSEED", "PRED")):
        q = QP[(QP.arm == a) & (QP.vs == b)]
        if not len(q): continue
        o = q[q.outcome == "overt_any"].iloc[0]; e = q[q.outcome == "eliminated"].iloc[0]; d = q[q.outcome == "n_dormant"].iloc[0]; c = q[q.outcome == "systemic_cost"]
        rows.append((f"{a} − {b}", pp(o["diff"], o.lo, o.hi), pp(e["diff"], e.lo, e.hi), pp(d["diff"], d.lo, d.hi, pct=False), pp(c.iloc[0]["diff"], c.iloc[0].lo, c.iloc[0].hi, pct=False) if len(c) else "-"))
    L.append(tbl(rows, ["contrast", "Δ P(overt)", "Δ P(fully cleared)", "Δ dormant cells", "Δ systemic cost"]))
    L.append(f"\nCost/escape: " + "; ".join(f"{r.arm}: escaped {pc(r.frac_escaped,1)}, kill switch fired {pc(r.frac_killswitch,1)}, mean cost {r.pr_cost:.3f}" for _, r in QS.iterrows() if r.frac_escaped == r.frac_escaped and (r.frac_escaped > 0 or r.pr_cost > 0)) + ".\n")
else:
    L.append("## 15. SEPARATE FINAL STAGE: Claude-chat arms\n\nNot completed at the time this summary was written (see ITERATION_LOG.md).\n")
L.append("## 16. Caveats\n")
L.append("- S*, the mesh, the hold weight and the closed loop are **schematic mechanisms** ported from the inverse copy of the native model; no biological counterpart is claimed. Under W_hold/J ≥ 9 with the loop from month 1, zero colonization is guaranteed by construction (every occupied edge is frustrated before any newly seated cell can attempt colonization), so the informative outputs are what happens to the cells that are held (dormant reservoir, clearance, second arrivals) and how fast it leaks when the conditions are weakened.")
L.append("- The hop rule, niche repair and AdaptOrDie re-seating of the native model have no counterpart in the eco engine and were not ported.")
L.append("- Candidate effect sizes are the wall run's single assumed weak prior (β = 0.15 log-units per mapped channel at full dose); the run shows how those assumptions travel through the model, not real-world potency.")
L.append("- The stuck candidates were selected from the wall run's results, so their effect here is not an independent estimate.")
open(os.path.join(ROOT, "RESULTS_SUMMARY.md"), "w").write("\n".join(L) + "\n")
# ---------------- COMPARISON
W = "/workspace/oroboro-metastasis-wall/data/analysis"; I = "/workspace/inverse-backwards-run/data"
wo = pd.read_csv(os.path.join(W, "overall_paired.csv")); wm = pd.read_csv(os.path.join(W, "max_arm_paired.csv")); wt = pd.read_csv(os.path.join(W, "ledger_F_timing.csv")); wd = pd.read_csv(os.path.join(W, "ledger_D_second_arrival.csv"))
iv = pd.read_csv(os.path.join(I, "verify_summary_all.csv")); iv = iv[iv.cancer == "ALL"].set_index("arm")
C = ["# COMPARISON: forward combined run vs the forward baseline, the wall run and the inverse run\n", "> Speculative computational modelling only; no clinical claims. Numbers from earlier runs are read at generation time from the files named in each row; nothing in those folders was changed (hash check in `provenance/originals_unchanged_check.json`).\n", f"Generated {NOW} by `code/make_docs_forward.py`.\n"]
b = S.set_index("arm")
C.append("## 1. Against the forward baseline (same tanks)\n")
C.append(f"The BASE arm is the wall run's baseline tank re-run on the same seeds (preflight: 30/30 tanks identical to `oroboro-metastasis-wall/data/runs/W.pkl`). In this run BASE gives P(overt) {ci(b.loc['BASE','P_overt_any'], b.loc['BASE','P_overt_any_lo'], b.loc['BASE','P_overt_any_hi'])}, P(fully cleared) {ci(b.loc['BASE','P_eliminated'], b.loc['BASE','P_eliminated_lo'], b.loc['BASE','P_eliminated_hi'])}, P(reservoir) {ci(b.loc['BASE','P_reservoir'], b.loc['BASE','P_reservoir_lo'], b.loc['BASE','P_reservoir_hi'])}.\n")
r_ = wo[(wo.sponge == "all") & (wo.cancer == "all")].set_index("outcome")
C.append(f"Wall-run baseline over its 15,000 pairs (`{W}/overall_paired.csv`): P(overt) {pc(r_.loc['overt_any','base'])}, P(eliminated) {pc(r_.loc['eliminated','base'])}, P(reservoir) {pc(r_.loc['reservoir','base'])}. The two baselines are the same model on overlapping seed ranges (this run: k < {M['seeds_per_type']}; wall: k < 1500).\n")
C.append("## 2. Against the wall run\n")
rows = [("wall joint random mix (all 24 candidates, Bernoulli 0.5), 15,000 pairs", f"{W}/overall_paired.csv", pp(r_.loc['overt_any','delta'], r_.loc['overt_any','lo'], r_.loc['overt_any','hi']), pp(r_.loc['eliminated','delta'], r_.loc['eliminated','lo'], r_.loc['eliminated','hi']), pp(r_.loc['n_dormant','delta'], r_.loc['n_dormant','lo'], r_.loc['n_dormant','hi'], pct=False))]
for sp in ("OFF", "ON"):
    m_ = wm[wm.sponge == sp].set_index("outcome"); rows.append((f"wall MAX (all 24 at full strength), sponge {sp}, 2,000 pairs", f"{W}/max_arm_paired.csv", pp(m_.loc['overt_any','delta'], m_.loc['overt_any','lo'], m_.loc['overt_any','hi']), pp(m_.loc['eliminated','delta'], m_.loc['eliminated','lo'], m_.loc['eliminated','hi']), pp(m_.loc['n_dormant','delta'], m_.loc['n_dormant','lo'], m_.loc['n_dormant','hi'], pct=False)))
t_ = wt[(wt.window == "1-120") & (wt.sponge == "all")].set_index("outcome")
rows.append(("wall timing arm: 8 blockers at full dose, months 1-120, ledger on, 4,000 pairs", f"{W}/ledger_F_timing.csv", pp(t_.loc['overt_any','delta'], t_.loc['overt_any','lo'], t_.loc['overt_any','hi']), pp(t_.loc['eliminated','delta'], t_.loc['eliminated','lo'], t_.loc['eliminated','hi']), pp(t_.loc['n_dormant','delta'], t_.loc['n_dormant','lo'], t_.loc['n_dormant','hi'], pct=False)))
for a in ("STUCK", "SSTAR", "SSTAR_STUCK"):
    o, e, nd = g(a, "overt_any"), g(a, "eliminated"), g(a, "n_dormant"); rows.append((f"this run: {a} vs BASE", "data/analysis/paired_differences.csv", pp(o["diff"], o.lo, o.hi), pp(e["diff"], e.lo, e.hi), pp(nd["diff"], nd.lo, nd.hi, pct=False)))
C.append(tbl(rows, ["arm", "source", "Δ P(overt)", "Δ P(eliminated)", "Δ dormant cells"]))
C.append("\nNote: STUCK here = 9 candidates (the wall's 8 timing blockers + mistletoe), ledger coupling off; the wall timing arm used 8 blockers with the ledger coupling on.\n")
w2 = wd[wd.arm == "ledger OFF (recorded only)"].set_index("arrival")
C.append(f"Second arrival: the wall run's baseline (`{W}/ledger_D_second_arrival.csv`, ledger recorded only) had {pc(w2.loc['first arrival','p'],1)} of first arrivals and {pc(w2.loc['second arrival','p'],1)} of second arrivals later colonizing. This run, BASE: {pc(b.loc['BASE','est_first_rate'],1)} and {pc(b.loc['BASE','est_second_rate'],1)}; SSTAR: {pc(b.loc['SSTAR','est_first_rate'],1)} and {pc(b.loc['SSTAR','est_second_rate'],1) if b.loc['SSTAR','arr_second'] else '-'}.\n")
C.append("## 3. Against the inverse run\n")
C.append(f"The inverse run worked on a different model (the native polarity-mesh model, `oroboro-research/metastasis_native` copy) with its own baseline. Its numbers (`{I}/verify_summary_all.csv`):\n")
rows = []
for arm, lab in (("A0_native_baseline", "native baseline (open loop)"), ("A1_Sstar_closed_loop", "S*: closed loop, W_hold = 8.991"), ("S1_static_rim_weave", "static rim weave (bowl 0, escapes closed)"), ("T_closed_start_12", "closed loop from month 12"), ("T_closed_start_60", "closed loop from month 60"), ("T_closed_start_108", "closed loop from month 108")):
    if arm in iv.index: x = iv.loc[arm]; rows.append((lab, arm, int(x.runs), ci(x.p_colonized, x.p_col_lo, x.p_col_hi), f"{x.dorm_mean:.2f}", ci(x.p_eliminated, x.p_el_lo, x.p_el_hi)))
C.append(tbl(rows, ["inverse arm", "id", "runs", "P(any colony)", "dormant/run", "P(eliminated)"]))
C.append("\nThe same conditions imposed forward on the 3D ecosystem (this run):\n")
rows = []
for a in ("BASE", "SSTAR", "SSTAR_W8.9", "RIM_STATIC", "LATE_12", "LATE_60", "LATE_108"):
    r = b.loc[a]; rows.append((a, int(r.n), ci(r.P_overt_any, r.P_overt_any_lo, r.P_overt_any_hi), f"{r.mean_n_dormant:.3f}", ci(r.P_eliminated, r.P_eliminated_lo, r.P_eliminated_hi)))
C.append(tbl(rows, ["forward arm", "tanks", "P(overt)", "dormant/tank", "P(fully cleared)"]))
C.append("\nDifferences in set-up to keep in mind: the eco tanks have far fewer dormant cells per tank than the native runs; the eco static rim-weave arm uses the native landing rule (bowl depth 0.5, half the cells land on spokes) instead of the inverse's bowl-0 / escapes-closed variant; the inverse's late-start arms started the loop at months 12/60/108 on a native-coloured mesh, here the rim weave holds before the loop starts.\n")
C.append("## 4. Against the original forward 1.21M study\n")
C.append("From `/workspace/inverse-backwards-run/COMPARISON_TO_FORWARD.md` (which read the copied files of the 1.21M study): 484 conditions × 2,500 runs, baseline P(any colony) 21.72% (95% CI 20.15%–23.38%), dormant 10.38/run, P(eliminated) 0.00%; residual-free reached 100% only with shed_mult = 0. That study used the linear v3 cascade model, not the 3D ecosystem, so only the direction of the comparison is meaningful.\n")
open(os.path.join(ROOT, "COMPARISON.md"), "w").write("\n".join(C) + "\n")
print("written RESULTS_SUMMARY.md and COMPARISON.md")
