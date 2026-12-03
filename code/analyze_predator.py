#!/usr/bin/env python3
"""Analysis + charts for the predator stage (PRED.pkl). Speculative modeling only; no clinical claims."""
import os, json, pickle, math
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); RUNS = os.path.join(HERE, "..", "data", "runs"); OUT = os.path.join(HERE, "..", "data", "analysis_predator"); CH = os.path.join(HERE, "..", "charts")
os.makedirs(OUT, exist_ok=True)
A = pickle.load(open(os.path.join(RUNS, "PRED.pkl"), "rb")); df = pd.DataFrame(A["rows"]); KEY = ["cancer", "k", "sponge"]; ARMS = [a["name"] for a in A["meta"]["arms"]]
def wilson(x, n, z=1.96):
    p = x / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d; return c - h, c + h
def mci(v):
    v = np.asarray(v, float); m = float(v.mean()); h = float(1.96 * v.std(ddof=1) / math.sqrt(len(v))); return m, m - h, m + h
def outc(d):
    o = pd.DataFrame(index=d.index); o["overt_any"] = (d.overt > 0).astype(float); o["eliminated"] = ((d.overt == 0) & (d.dorm_alive == 0) & (d.sponge_alive == 0)).astype(float)
    o["reservoir"] = ((d.dorm_alive + d.sponge_alive) > 0).astype(float); o["clear_frac"] = d.cleared / d.shed.clip(lower=1); o["n_dormant"] = d.dorm_alive.astype(float); o["n_overt"] = d.overt.astype(float); return o
X = {a: df[df.arm == a].set_index(KEY).sort_index() for a in ARMS}; O = {a: outc(X[a]) for a in ARMS}; half = (O["BASE_L"].index.get_level_values("k") % 2 == 0)
rows = []
for a in ARMS:
    o = O[a]; x = X[a]; n = len(o); r = dict(arm=a, note=A["meta"]["notes"].get(a, ""), n=n)
    for oc in ("overt_any", "eliminated", "reservoir"):
        s = int(o[oc].sum()); lo, hi = wilson(s, n); r[f"P_{oc}"] = s / n; r[f"P_{oc}_lo"] = lo; r[f"P_{oc}_hi"] = hi
    r["mean_n_dormant"] = float(o.n_dormant.mean()); r["mean_clear_frac"] = float(o.clear_frac.mean())
    for c in ("pr_kills_overt", "pr_kills_dormant", "pr_kills_heat", "pr_deathseeds", "pr_cost", "pr_off_target", "pr_alarm_months", "pr_peak", "pr_pop_end"):
        r[c] = float(x[c].mean()) if c in x and x[c].notna().any() else np.nan
    r["frac_escaped"] = float(x.pr_escaped.fillna(False).astype(float).mean()) if "pr_escaped" in x else np.nan
    r["frac_killswitch"] = float((x.pr_killswitch_month.fillna(-1) > 0).mean()) if "pr_killswitch_month" in x else np.nan
    na2, ne2 = int(x.L_arr_second.sum()), int(x.L_est_second.sum()); r["est_second_rate"] = ne2 / na2 if na2 else np.nan
    na1, ne1 = int(x.L_arr_first.sum()), int(x.L_est_first.sum()); r["est_first_rate"] = ne1 / na1 if na1 else np.nan
    r["recon_fail"] = int(x.recon_fail.sum()); rows.append(r)
S = pd.DataFrame(rows); S.to_csv(os.path.join(OUT, "pred_arm_summary.csv"), index=False)
CON = [(a, "BASE_L") for a in ARMS if a != "BASE_L"] + [("PRED_SSTAR", "SSTAR_L"), ("PRED_OVERT_ONLY", "PRED"), ("PRED_CUBBY", "PRED"), ("PRED_ESC_KS", "PRED_ESCAPE"), ("PRED_ESC_CUBBY", "PRED_ESCAPE"),
                                         ("PRED_CARPET_GL", "PRED"), ("PRED_CARPET_SEL", "PRED"), ("CARPET_SELECT", "CARPET_GLOBAL"), ("ALARM_CARPET", "ALARM"), ("ALARM_CUBBY", "ALARM"), ("PRED_DECOY", "PRED"), ("PRED_LATE", "PRED"), ("PRED_DEATHSEED", "PRED")]
pr = []
for a, b in CON:
    for oc in ("overt_any", "eliminated", "reservoir", "n_dormant", "clear_frac", "n_overt"):
        d = O[a][oc] - O[b][oc]; m, lo, hi = mci(d.values); m1, l1, h1 = mci(d[half].values); m2, l2, h2 = mci(d[~half].values)
        sig = lo > 0 or hi < 0; pr.append(dict(arm=a, vs=b, outcome=oc, diff=m, lo=lo, hi=hi, sig=sig, stuck=sig and ((l1 > 0 and l2 > 0) or (h1 < 0 and h2 < 0)), frac_pairs_changed=float((d != 0).mean())))
    for c in ("pr_cost",):
        if c in X[a] and c in X[b] and X[a][c].notna().all() and X[b][c].notna().all():
            m, lo, hi = mci((X[a][c] - X[b][c]).values); pr.append(dict(arm=a, vs=b, outcome="systemic_cost", diff=m, lo=lo, hi=hi, sig=lo > 0 or hi < 0, stuck=None, frac_pairs_changed=np.nan))
PR = pd.DataFrame(pr); PR.to_csv(os.path.join(OUT, "pred_paired.csv"), index=False)
def cls(a, b="BASE_L"):
    g = {r["outcome"]: r for r in pr if r["arm"] == a and r["vs"] == b}
    ovd = g["overt_any"]["hi"] < 0; ovu = g["overt_any"]["lo"] > 0; ad = g["reservoir"]["hi"] < 0 or g["n_dormant"]["hi"] < 0; au = g["reservoir"]["lo"] > 0 or g["n_dormant"]["lo"] > 0
    cu = g["eliminated"]["lo"] > 0 or g["clear_frac"]["lo"] > 0
    if ovd and ad and cu: return "purge: overt down, archive down, clearance up (real clearance)"
    if ovd and ad: return "purge (partial)"
    if ovd and au: return "hide/contain: overt down, archive up"
    if ovd: return "hide: overt down, archive flat"
    if ovu or au: return "expose/feed: overt or archive up"
    if ad or cu: return "purge only: archive down or clearance up, overt n.s."
    return "no detectable effect"
HP = pd.DataFrame([dict(arm=a, vs=b, cls=cls(a, b)) for a, b in CON]); HP.to_csv(os.path.join(OUT, "pred_hide_vs_purge.csv"), index=False)
json.dump(dict(meta=dict(seeds_per_type=A["meta"]["seeds_per_type"], runtime_s=A["meta"]["runtime_s"], rows=len(df), setup_events=len(A["meta"]["setup_events"]),
                         setup_rules=pd.Series([e["rule"] for e in A["meta"]["setup_events"]]).value_counts().to_dict(), recon_fail=int(df.recon_fail.sum()), recon_checks=int(df.recon_checks.sum()),
                         ledger_torch_calls=len(df), torch_corr=int(df.torch_corr.sum()), mesh_delta_bad=int(df.ss_delta_bad.fillna(0).sum())),
               summary=S.to_dict("records"), paired=PR.to_dict("records"), classes=HP.to_dict("records")), open(os.path.join(OUT, "pred_results.json"), "w"), indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x))
# charts
f, axs = plt.subplots(1, 2, figsize=(14, 7), sharey=True); y = np.arange(len(ARMS) - 1)
for ax, oc, lab in zip(axs, ("overt_any", "eliminated"), ("change in P(overt), points", "change in P(fully cleared), points")):
    g = PR[(PR.vs == "BASE_L") & (PR.outcome == oc)].set_index("arm").loc[ARMS[1:]]
    ax.errorbar(g["diff"] * 100, y, xerr=[(g["diff"] - g["lo"]) * 100, (g["hi"] - g["diff"]) * 100], fmt="o", capsize=3); ax.axvline(0, color="k", lw=0.8); ax.set_yticks(y); ax.set_yticklabels(g.index, fontsize=8); ax.set_xlabel(lab); ax.invert_yaxis()
axs[0].set_title("Claude-chat arms vs BASE_L (same seeds), 95% CI", loc="left"); f.text(0.99, 0.005, "Speculative model output; not clinical", ha="right", fontsize=7, color="grey"); f.tight_layout(); f.savefig(os.path.join(CH, "16_predator_arms_forest.png"), dpi=130); plt.close(f)
f, ax = plt.subplots(figsize=(10, 5)); g = S.set_index("arm").loc[ARMS[1:]]
ax.bar(range(len(g)), g.pr_kills_dormant.fillna(0), label="dormant cells eaten"); ax.bar(range(len(g)), g.pr_kills_overt.fillna(0), bottom=g.pr_kills_dormant.fillna(0), label="overt cells eaten")
ax.bar(range(len(g)), g.pr_kills_heat.fillna(0), bottom=g.pr_kills_dormant.fillna(0) + g.pr_kills_overt.fillna(0), label="heat kills")
ax.set_xticks(range(len(g))); ax.set_xticklabels(g.index, rotation=60, ha="right", fontsize=8); ax.set_ylabel("mean per tank"); ax.legend(); ax.set_title("What each Claude-chat arm removed (mean per tank)")
f.text(0.99, 0.005, "Speculative model output; not clinical", ha="right", fontsize=7, color="grey"); f.tight_layout(); f.savefig(os.path.join(CH, "17_predator_kills.png"), dpi=130); plt.close(f)
print(f"predator analysis written: {OUT}"); print(S[["arm", "n", "P_overt_any", "P_eliminated", "mean_n_dormant", "pr_kills_dormant", "pr_cost", "recon_fail"]].to_string())
