#!/usr/bin/env python3
"""Analysis of the forward combined run (FWD.pkl). Every number in the docs is read from the files this script writes.
Speculative modeling only; no clinical claims."""
import os, sys, json, pickle, gzip, math, collections
import numpy as np, pandas as pd
import eco, mdb
HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.environ.get("FWD_RUNS", os.path.join(HERE, "..", "data", "runs")); OUT = os.environ.get("FWD_ANALYSIS", os.path.join(HERE, "..", "data", "analysis")); os.makedirs(OUT, exist_ok=True)
A = pickle.load(open(os.path.join(RUNS, "FWD.pkl"), "rb")); META = A["meta"]
df = pd.DataFrame(A["rows"]); KEY = ["cancer", "k", "sponge"]
ARMS = [a["name"] for a in META["arms"]]; RES = dict(meta=dict(seeds_per_type=META["seeds_per_type"], stop=META["stop"], runtime_s=META["runtime_s"], rows=len(df), arms=ARMS, stuck=META["stuck"], tanks=len(df)))
def wilson(x, n, z=1.96):
    if n == 0: return (np.nan, np.nan)
    p = x / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d; return (c - h, c + h)
def outcomes(d):
    o = pd.DataFrame(index=d.index)
    o["overt_any"] = (d.overt > 0).astype(float); o["eliminated"] = ((d.overt == 0) & (d.dorm_alive == 0) & (d.sponge_alive == 0)).astype(float)
    o["reservoir"] = ((d.dorm_alive + d.sponge_alive) > 0).astype(float); o["clear_frac"] = d.cleared / d.shed.clip(lower=1)
    o["n_overt"] = d.overt.astype(float); o["n_dormant"] = d.dorm_alive.astype(float); o["n_reservoir"] = (d.dorm_alive + d.sponge_alive).astype(float)
    o["ever_overt_col"] = (d.first_overt_month > 0).astype(float)
    return o
OUTS = ["overt_any", "eliminated", "reservoir", "clear_frac", "n_overt", "n_dormant", "n_reservoir"]
X = {a: df[df.arm == a].set_index(KEY).sort_index() for a in ARMS}; O = {a: outcomes(X[a]) for a in ARMS}
idx = O["BASE"].index
for a in ARMS: assert O[a].index.equals(idx), a
def mci(v):
    v = np.asarray(v, float); n = len(v); m = float(v.mean()); h = float(1.96 * v.std(ddof=1) / math.sqrt(n)) if n > 1 else np.nan; return m, m - h, m + h
# ---- 1 arm summary
rows = []
for a in ARMS:
    o = O[a]; n = len(o); r = dict(arm=a, n=n)
    for oc in ("overt_any", "eliminated", "reservoir"):
        x = int(o[oc].sum()); lo, hi = wilson(x, n); r[f"P_{oc}"] = x / n; r[f"P_{oc}_lo"] = lo; r[f"P_{oc}_hi"] = hi
    for oc in ("clear_frac", "n_overt", "n_dormant", "n_reservoir"):
        m, lo, hi = mci(o[oc]); r[f"mean_{oc}"] = m; r[f"mean_{oc}_lo"] = lo; r[f"mean_{oc}_hi"] = hi
    x = X[a]
    for cls in ("first", "second"):
        na = int(x[f"L_arr_{cls}"].sum()); ne = int(x[f"L_est_{cls}"].sum()); lo, hi = wilson(ne, na); r[f"est_{cls}_rate"] = ne / na if na else np.nan; r[f"est_{cls}_lo"] = lo; r[f"est_{cls}_hi"] = hi; r[f"arr_{cls}"] = na; r[f"est_{cls}"] = ne
    rows.append(r)
S = pd.DataFrame(rows); S.to_csv(os.path.join(OUT, "arm_summary.csv"), index=False); RES["arm_summary"] = S.to_dict("records")
for sp in (False, True):
    rr = []
    for a in ARMS:
        o = O[a].xs(sp, level="sponge"); n = len(o); x = int(o.overt_any.sum()); lo, hi = wilson(x, n); xe = int(o.eliminated.sum()); le, he = wilson(xe, n)
        rr.append(dict(arm=a, sponge=sp, n=n, P_overt=x / n, lo=lo, hi=hi, P_elim=xe / n, elo=le, ehi=he, mean_dorm=float(o.n_dormant.mean())))
    pd.DataFrame(rr).to_csv(os.path.join(OUT, f"arm_summary_sponge_{'on' if sp else 'off'}.csv"), index=False)
# ---- 2 paired differences vs BASE (and selected contrasts), with seed-half stability
def paired(a, b, oc, sel=None):
    d = (O[a][oc] - O[b][oc]); d = d if sel is None else d[sel]
    m, lo, hi = mci(d.values); return m, lo, hi, d
half = (idx.get_level_values("k") % 2 == 0)
CONTRASTS = [(a, "BASE") for a in ARMS if a != "BASE"] + [("SSTAR_STUCK", "SSTAR"), ("SSTAR_STUCK", "STUCK"), ("SSTAR", "GATE_ONLY"), ("SSTAR", "RIM_STATIC"), ("SSTAR_W8.9", "SSTAR"), ("LATE_12", "SSTAR"), ("LATE_60", "SSTAR"), ("LATE_108", "SSTAR")]
pr = []
for a, b in CONTRASTS:
    for oc in OUTS:
        m, lo, hi, d = paired(a, b, oc)
        m1, l1, h1 = mci(d[half].values); m2, l2, h2 = mci(d[~half].values)
        sig = (lo > 0) or (hi < 0); stuck = sig and ((l1 > 0 and l2 > 0) or (h1 < 0 and h2 < 0))
        pr.append(dict(arm=a, vs=b, outcome=oc, n=len(d), diff=m, lo=lo, hi=hi, sig=sig, half_even=m1, half_odd=m2, stuck=stuck, frac_pairs_changed=float((d != 0).mean())))
PR = pd.DataFrame(pr); PR.to_csv(os.path.join(OUT, "paired_differences.csv"), index=False); RES["paired"] = PR.to_dict("records")
# by cancer x sponge
pc = []
for a in ARMS:
    if a == "BASE": continue
    for (c, sp), g in O[a].groupby(level=["cancer", "sponge"]):
        gb = O["BASE"].loc[g.index]
        for oc in ("overt_any", "eliminated", "n_dormant"):
            m, lo, hi = mci((g[oc] - gb[oc]).values); pc.append(dict(arm=a, cancer=c, sponge=sp, outcome=oc, base=float(gb[oc].mean()), arm_mean=float(g[oc].mean()), diff=m, lo=lo, hi=hi))
pd.DataFrame(pc).to_csv(os.path.join(OUT, "paired_by_cancer_sponge.csv"), index=False)
# ---- 3 combination (interaction) test: (SSTAR_STUCK - SSTAR) - (STUCK - BASE)
inter = []
for oc in OUTS:
    d = (O["SSTAR_STUCK"][oc] - O["SSTAR"][oc]) - (O["STUCK"][oc] - O["BASE"][oc]); m, lo, hi = mci(d.values)
    m1, l1, h1 = mci(d[half].values); m2, l2, h2 = mci(d[~half].values)
    inter.append(dict(outcome=oc, interaction=m, lo=lo, hi=hi, sig=(lo > 0) or (hi < 0), stuck=((lo > 0) or (hi < 0)) and ((l1 > 0 and l2 > 0) or (h1 < 0 and h2 < 0)), half_even=m1, half_odd=m2))
INT = pd.DataFrame(inter); INT.to_csv(os.path.join(OUT, "combination_interaction.csv"), index=False); RES["interaction"] = INT.to_dict("records")
# ---- 4 hide vs purge / containment vs clearance classes
def cls_of(a, b="BASE"):
    g = {r["outcome"]: r for r in pr if r["arm"] == a and r["vs"] == b}
    ov, res, nd, el, cf = g["overt_any"], g["reservoir"], g["n_dormant"], g["eliminated"], g["clear_frac"]
    ov_down = ov["hi"] < 0; ov_up = ov["lo"] > 0
    arch_down = (res["hi"] < 0) or (nd["hi"] < 0); arch_up = (res["lo"] > 0) or (nd["lo"] > 0)
    clr_up = (el["lo"] > 0) or (cf["lo"] > 0)
    if ov_down and arch_down and clr_up: c = "purge: overt down, archive down, clearance up (real clearance)"
    elif ov_down and arch_down: c = "purge (partial): overt down, archive down, clearance not up"
    elif ov_down and arch_up: c = "hide/contain: overt down, dormant archive UP (cells held, not cleared)"
    elif ov_down: c = "hide: overt down, archive flat"
    elif ov_up or arch_up: c = "expose/feed: overt or archive up"
    elif arch_down or clr_up: c = "purge only: archive down or clearance up, overt n.s."
    else: c = "no detectable effect"
    return dict(arm=a, vs=b, cls=c, d_overt=ov["diff"], d_overt_lo=ov["lo"], d_overt_hi=ov["hi"], d_reservoir=res["diff"], d_reservoir_lo=res["lo"], d_reservoir_hi=res["hi"],
                d_dormant=nd["diff"], d_dormant_lo=nd["lo"], d_dormant_hi=nd["hi"], d_elim=el["diff"], d_elim_lo=el["lo"], d_elim_hi=el["hi"], d_clear=cf["diff"], d_clear_lo=cf["lo"], d_clear_hi=cf["hi"])
HP = pd.DataFrame([cls_of(a) for a in ARMS if a != "BASE"] + [cls_of("SSTAR_STUCK", "SSTAR"), cls_of("SSTAR_STUCK", "STUCK")])
HP.to_csv(os.path.join(OUT, "hide_vs_purge.csv"), index=False); RES["hide_vs_purge"] = HP.to_dict("records")
# ---- 5 second-arrival establishment (pooled cells) per arm
RES["second_arrival"] = S[["arm", "arr_first", "est_first", "est_first_rate", "est_first_lo", "est_first_hi", "arr_second", "est_second", "est_second_rate", "est_second_lo", "est_second_hi"]].to_dict("records")
S[["arm", "arr_first", "est_first", "est_first_rate", "est_first_lo", "est_first_hi", "arr_second", "est_second", "est_second_rate", "est_second_lo", "est_second_hi"]].to_csv(os.path.join(OUT, "second_arrival.csv"), index=False)
# ---- 6 S* mesh bookkeeping (closed loop, tightness, late start)
mesh = []
for a in ARMS:
    x = X[a]
    if "ss_col_tests" not in x or x["ss_col_tests"].isna().all(): continue
    mesh.append(dict(arm=a, tanks=len(x), col_tests=int(x.ss_col_tests.sum()), col_tests_open_edge=int(x.ss_col_open.sum()), col_tests_blocked=int(x.ss_col_blocked.sum()),
                     overt_cells=int(x.overt.sum()), tanks_with_overt=int((x.overt > 0).sum()), restab_calls=int(x.ss_restab_calls.sum()), node_flips=int(x.ss_node_flips.sum()),
                     mean_flips_per_tank=float(x.ss_node_flips.mean()), breach_before_restab=int(x.ss_breach_before.sum()), occupied_locked_after_restab=int(x.ss_breach_after.sum()),
                     hold_levy_total=float(x.ss_hold_levy.sum()), hold_entries=int(x.ss_hold_entries.sum()), delta_bad=int(x.ss_delta_bad.sum()), inversion_bad=int(x.ss_inv_bad.sum()),
                     seated=int(x.ss_seated.sum()), occ_cells_end=int(x.ss_occ_cells_end.sum()), occ_cells_frust_end=int(x.ss_occ_cells_frust_end.sum()),
                     occ_edges_end=int(x.ss_occ_edges_end.sum()), occ_edges_frust_end=int(x.ss_occ_frust_end.sum()), occ_edges_odd_frust_end=int(x.ss_occ_odd_frust_end.sum()),
                     mean_frust_niche_edges_end=float(x.ss_frust_niche_edges_end.mean()), max_occ_locked_month=int(x.ss_occ_locked_monthmax.max()),
                     mean_vt_sampled=float(x.ss_vt_sampled.mean()) if "ss_vt_sampled" in x else np.nan))
ME = pd.DataFrame(mesh); ME.to_csv(os.path.join(OUT, "sstar_mesh_bookkeeping.csv"), index=False); RES["mesh"] = ME.to_dict("records")
gate = X["GATE_ONLY"]; RES["gate"] = dict(mean_vt_sampled=float(gate.ss_vt_sampled.mean()), sd_vt_sampled=float(gate.ss_vt_sampled.std()), frac_vt_above_065=float((gate.ss_vt_sampled > 0.65).mean()))
kinds = collections.Counter()
for s in X["SSTAR"].ss_occ_by_kind_end.dropna():
    for p in s.split("|"):
        a_, b_ = p.split(":"); kinds[a_] += int(b_)
RES["sstar_occupied_by_edge_kind_end"] = dict(kinds)
cfgc = collections.Counter(X["SSTAR"].ss_cfg_end.dropna()); RES["sstar_top_end_colourings"] = cfgc.most_common(5)
# late-start ladder
lad = []
for a, s0 in (("SSTAR", 1), ("LATE_12", 12), ("LATE_60", 60), ("LATE_108", 108), ("RIM_STATIC", None), ("BASE", "no mesh")):
    o = O[a]; n = len(o); x = int(o.overt_any.sum()); lo, hi = wilson(x, n); fm = X[a].first_overt_month
    lad.append(dict(arm=a, loop_start=s0, n=n, P_overt=x / n, lo=lo, hi=hi, mean_dorm=float(o.n_dormant.mean()), P_elim=float(o.eliminated.mean()),
                    tanks_first_overt_before_start=int(((fm > 0) & (fm < (s0 if isinstance(s0, int) else 10 ** 6))).sum()), tanks_first_overt_after_start=int(((fm > 0) & (fm >= s0)).sum()) if isinstance(s0, int) else None))
LAD = pd.DataFrame(lad); LAD.to_csv(os.path.join(OUT, "late_start_ladder.csv"), index=False); RES["late_start"] = LAD.to_dict("records")
# ---- 7 locked edges: cilia tethers + mesh
le = []
for a in ARMS:
    x = X[a]; le.append(dict(arm=a, cil_locked_edges_mean=float(x.cil_locked_edges.mean()), cil_wavelock_lung_frac=float(x.cil_wavelock_lung.mean()), cil_R_mean_motile=float(x.cil_R_mean_motile.mean()),
                              frozen_dormant_organs_mean=float(x.frozen_dormant_organs.mean()), niche_closed_any12_frac=float(x.niche_closed_any12.mean()),
                              cil_swept_total_mean=float(x.cil_swept_total.mean()),
                              d_cil_locked_vs_base=float((x.cil_locked_edges - X["BASE"].cil_locked_edges).mean()), pairs_cil_locked_differs=float((x.cil_locked_edges != X["BASE"].cil_locked_edges).mean())))
LE = pd.DataFrame(le); LE.to_csv(os.path.join(OUT, "locked_edges.csv"), index=False); RES["locked_edges"] = LE.to_dict("records")
# ---- 8 overlaps: which tanks each arm rescues (BASE overt -> arm no overt) / clears (BASE not eliminated -> arm eliminated)
def rescued(a): return set(np.nonzero(((O["BASE"].overt_any == 1) & (O[a].overt_any == 0)).values)[0])
def cleared_new(a): return set(np.nonzero(((O["BASE"].eliminated == 0) & (O[a].eliminated == 1)).values)[0])
def lost_clear(a): return set(np.nonzero(((O["BASE"].eliminated == 1) & (O[a].eliminated == 0)).values)[0])
ov = []
for i, a in enumerate(ARMS[1:]):
    for b in ARMS[1:][i + 1:]:
        for nm, fn in (("rescued_from_overt", rescued), ("newly_eliminated", cleared_new), ("lost_elimination", lost_clear)):
            sa, sb = fn(a), fn(b); u = len(sa | sb); ov.append(dict(arm_a=a, arm_b=b, set=nm, n_a=len(sa), n_b=len(sb), both=len(sa & sb), jaccard=(len(sa & sb) / u) if u else np.nan))
OV = pd.DataFrame(ov); OV.to_csv(os.path.join(OUT, "overlaps.csv"), index=False); RES["overlaps_key"] = OV[(OV.arm_a.isin(["SSTAR", "STUCK"])) & (OV.arm_b.isin(["STUCK", "SSTAR_STUCK", "GATE_ONLY", "RIM_STATIC", "SSTAR_W8.9"]))].to_dict("records")
RES["set_sizes"] = {a: dict(rescued=len(rescued(a)), newly_eliminated=len(cleared_new(a)), lost_elimination=len(lost_clear(a))) for a in ARMS[1:]}
# ---- 9 clusters: (a) arm effect-profile clusters; (b) spatial clusters of settled cells (26-connected voxel components)
prof = PR[PR.vs == "BASE"].pivot(index="arm", columns="outcome", values="diff")[["overt_any", "eliminated", "reservoir", "clear_frac", "n_dormant"]]
z = (prof - prof.mean()) / prof.std(ddof=0).replace(0, 1)
from scipy.cluster.hierarchy import linkage, fcluster
Z = linkage(z.values, "average"); lab = fcluster(Z, t=1.5, criterion="distance")
CL = prof.copy(); CL["cluster"] = lab; CL.to_csv(os.path.join(OUT, "arm_effect_clusters.csv")); RES["arm_clusters"] = {str(k): list(CL.index[CL.cluster == k]) for k in sorted(set(lab))}
from scipy import ndimage
G = eco.G; sc = []
for c in A["cells"]:
    pos = np.asarray(c["pos"]); st = np.asarray(c["st"]); org = np.asarray(c["org"])
    for lab_st, code in (("dormant", eco.DORM), ("overt", eco.OVERT)):
        mk = st == code
        if not mk.any(): sc.append(dict(arm=c["arm"], cancer=c["cancer"], k=c["k"], sponge=c["sponge"], kind=lab_st, cells=0, clusters=0, largest=0, multi_cell_clusters=0, organs="")); continue
        v = np.clip((pos[mk] * G).astype(int), 0, G - 1); grid = np.zeros((G, G, G), bool); grid[v[:, 0], v[:, 1], v[:, 2]] = True
        L_, n_ = ndimage.label(grid, structure=np.ones((3, 3, 3)))
        sizes = np.bincount(L_[v[:, 0], v[:, 1], v[:, 2]], minlength=n_ + 1)[1:]
        sc.append(dict(arm=c["arm"], cancer=c["cancer"], k=c["k"], sponge=c["sponge"], kind=lab_st, cells=int(mk.sum()), clusters=int(n_), largest=int(sizes.max()) if n_ else 0,
                       multi_cell_clusters=int((sizes >= 2).sum()), organs="|".join(sorted(set(eco.ORG[int(o)] for o in org[mk])))))
SC = pd.DataFrame(sc); SC.to_csv(os.path.join(OUT, "spatial_clusters_per_tank.csv"), index=False)
SCs = SC.groupby(["arm", "kind"]).agg(tanks=("k", "size"), cells=("cells", "sum"), clusters=("clusters", "sum"), multi=("multi_cell_clusters", "sum"), largest_max=("largest", "max"), mean_largest=("largest", "mean")).reset_index()
SCs.to_csv(os.path.join(OUT, "spatial_clusters_summary.csv"), index=False); RES["spatial_clusters"] = SCs.to_dict("records")
# dormant reservoir by organ (cells sample)
orgc = collections.defaultdict(collections.Counter)
for c in A["cells"]:
    st = np.asarray(c["st"]); org = np.asarray(c["org"])
    for o in org[st == eco.DORM]: orgc[c["arm"]][eco.ORG[int(o)]] += 1
RES["dormant_by_organ_sample"] = {a: dict(v) for a, v in orgc.items()}
pd.DataFrame(RES["dormant_by_organ_sample"]).fillna(0).astype(int).to_csv(os.path.join(OUT, "dormant_by_organ_sample.csv"))
# ---- 10 residual patterns: additive model per outcome on paired differences (arm + cancer + sponge), residual group means
rp = []
for oc in ("overt_any", "eliminated", "n_dormant"):
    for a in ARMS[1:]:
        d = (O[a][oc] - O["BASE"][oc]).reset_index(); d.columns = ["cancer", "k", "sponge", "d"]
        Xm = pd.get_dummies(d[["cancer"]], drop_first=True).astype(float); Xm["sponge"] = d.sponge.astype(float); Xm.insert(0, "c", 1.0)
        beta, *_ = np.linalg.lstsq(Xm.values, d.d.values, rcond=None); d["res"] = d.d.values - Xm.values @ beta
        for (c, sp), g in d.groupby(["cancer", "sponge"]):
            rp.append(dict(outcome=oc, arm=a, cancer=c, sponge=sp, n=len(g), mean_residual=float(g.res.mean()), resid_sd=float(g.res.std()), frac_pairs_changed=float((g.d != 0).mean())))
RP = pd.DataFrame(rp); RP.to_csv(os.path.join(OUT, "residuals_by_group.csv"), index=False)
RES["residual_max_abs_group_mean"] = float(RP.mean_residual.abs().max())
# residual tanks: base outcome explains most? share of arm outcome variance explained by the paired baseline
expl = []
for a in ARMS[1:]:
    for oc in ("overt_any", "eliminated", "n_dormant"):
        y = O[a][oc].values; xb = O["BASE"][oc].values
        r2 = float(np.corrcoef(y, xb)[0, 1] ** 2) if y.std() > 0 and xb.std() > 0 else np.nan
        expl.append(dict(arm=a, outcome=oc, r2_explained_by_baseline=r2, concordance=float((y == xb).mean()) if oc != "n_dormant" else np.nan))
EX = pd.DataFrame(expl); EX.to_csv(os.path.join(OUT, "baseline_explains.csv"), index=False); RES["baseline_explains"] = EX.to_dict("records")
# ---- 11 shading
sh = collections.defaultdict(lambda: np.zeros(4))
for s in A["shadecm"]: sh[s["arm"]] += np.asarray(s["cm"]).sum(0)
SH = pd.DataFrame([dict(arm=a, **{b: float(v[i]) for i, b in enumerate(eco.BAND)}, **{f"share_{b}": float(v[i] / v.sum()) for i, b in enumerate(eco.BAND)}) for a, v in sh.items()])
SH.to_csv(os.path.join(OUT, "shade_bands.csv"), index=False); RES["shading"] = SH.to_dict("records")
shp = []
for a in ARMS[1:]:
    for b in eco.BAND:
        d = X[a][f"shade_{b}"] - X["BASE"][f"shade_{b}"]; m, lo, hi = mci(d.values); shp.append(dict(arm=a, band=b, diff_cell_months=m, lo=lo, hi=hi))
pd.DataFrame(shp).to_csv(os.path.join(OUT, "shade_paired.csv"), index=False); RES["shade_paired"] = shp
RES["shade_recon_bad"] = int(df.shade_recon_bad.sum())
# ---- 12 torch / fixSyntax / reconciliation
ev = collections.Counter(); evr = collections.Counter()
fp = os.path.join(RUNS, "FWD_events.jsonl.gz")
if os.path.exists(fp):
    with gzip.open(fp, "rt") as g:
        for line in g:
            e = json.loads(line); ev[(e["arm"], e["kind"])] += 1; evr[(e["kind"], e.get("rule", ""))] += 1
setup = META.get("setup_events", [])
n_sstar_cfg = sum(1 for a in META["arms"] if a["sstar"] is not None) + 1
RES["torch_fixsyntax"] = dict(
    runtime_events_by_arm_kind={f"{a}|{k}": v for (a, k), v in sorted(ev.items())}, runtime_events_by_rule={f"{k}|{r}": v for (k, r), v in sorted(evr.items())},
    setup_fixsyntax=sum(1 for e in setup if e["kind"] == "fixSyntax"), setup_torch_corrections=sum(1 for e in setup if e["kind"] == "torch"),
    setup_rules=collections.Counter(e["rule"] for e in setup).most_common(), sstar_torch_validations=n_sstar_cfg,
    ledger_threshold_torch_calls=len(df), ledger_threshold_torch_corrections=int(df.L_ledger_torch_corr.sum()),
    wall_torch_calls=int(df.torch_calls.sum()), wall_torch_corrections=int(df.torch_corr_wall.sum()), shock_torch_corrections=int(df.torch_corr_shock.sum()), build_torch_corrections=int(df.torch_corr_build.sum()),
    eco_torch_corr=int(df.torch_corr.sum()), conflicts=int(df.n_conflict.sum()), runtime_fixsyntax=int(df.n_fixsyntax.sum()),
    recon_checks=int(df.recon_checks.sum()), recon_fail=int(df.recon_fail.sum()), mesh_delta_checks=int(df.ss_restab_calls.fillna(0).sum()), mesh_delta_bad=int(df.ss_delta_bad.fillna(0).sum()), mesh_inversion_bad=int(df.ss_inv_bad.fillna(0).sum()))
# ---- 13 precision history
RES["precision_history"] = [dict(seeds_per_type=h["seeds_per_type"], rows=h["rows"], worst_hw=h["worst_hw"], t=h["t"]) for h in META["history"]]
if META["history"]: RES["precision_final"] = META["history"][-1]["per_arm"]
# ---- 14 strongest clearance signals
cl = PR[(PR.vs == "BASE") & (PR.outcome.isin(["eliminated", "clear_frac"]))].sort_values("diff", ascending=False)
RES["strongest_clearance"] = cl.head(10).to_dict("records")
json.dump(RES, open(os.path.join(OUT, "forward_results.json"), "w"), indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x))
print(f"analysis written to {OUT}: {len(os.listdir(OUT))} files")
print(S[["arm", "n", "P_overt_any", "P_eliminated", "mean_n_dormant", "mean_clear_frac"]].to_string())
