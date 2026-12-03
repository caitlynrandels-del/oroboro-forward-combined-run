#!/usr/bin/env python3
"""Charts for the forward combined run (from data/analysis + FWD.pkl). Speculative modeling only; no clinical claims."""
import os, json, pickle
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import eco
HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.environ.get("FWD_RUNS", os.path.join(HERE, "..", "data", "runs")); AN = os.environ.get("FWD_ANALYSIS", os.path.join(HERE, "..", "data", "analysis"))
CH = os.environ.get("FWD_CHARTS", os.path.join(HERE, "..", "charts")); os.makedirs(CH, exist_ok=True)
S = pd.read_csv(os.path.join(AN, "arm_summary.csv")); PR = pd.read_csv(os.path.join(AN, "paired_differences.csv")); R = json.load(open(os.path.join(AN, "forward_results.json")))
ARMS = list(S.arm); NOTE = "Speculative model output; not clinical"
COL = {a: c for a, c in zip(ARMS, plt.cm.tab10(np.linspace(0, 1, len(ARMS))))}
def save(fig, name): fig.text(0.99, 0.005, NOTE, ha="right", va="bottom", fontsize=7, color="grey"); fig.tight_layout(); fig.savefig(os.path.join(CH, name), dpi=130); plt.close(fig)
def err(m, l, h):
    m, l, h = map(np.asarray, (m, l, h)); return [np.maximum(0, m - l), np.maximum(0, h - m)]
def bars(col, lo, hi, title, ylabel, name, pct=True):
    f, ax = plt.subplots(figsize=(10, 4.5)); m = S[col] * (100 if pct else 1); l = S[lo] * (100 if pct else 1); h = S[hi] * (100 if pct else 1)
    ax.bar(range(len(S)), m, yerr=err(m, l, h), color=[COL[a] for a in ARMS], capsize=3); ax.set_xticks(range(len(S))); ax.set_xticklabels(ARMS, rotation=35, ha="right")
    for i, v in enumerate(m): ax.text(i, v, f"{v:.2f}" if pct else f"{v:.3f}", ha="center", va="bottom", fontsize=8)
    ax.set_title(title); ax.set_ylabel(ylabel); save(f, name)
bars("P_overt_any", "P_overt_any_lo", "P_overt_any_hi", "Share of tanks with a visible (overt) colony at month 120, 95% CI", "% of tanks", "01_overt_by_arm.png")
bars("P_eliminated", "P_eliminated_lo", "P_eliminated_hi", "Share of tanks fully cleared (no overt, dormant or sponge-held cells), 95% CI", "% of tanks", "02_eliminated_by_arm.png")
bars("mean_n_dormant", "mean_n_dormant_lo", "mean_n_dormant_hi", "Dormant cells left at month 120 (mean per tank), 95% CI", "cells", "03_dormant_by_arm.png", pct=False)
# 04 forest
f, axs = plt.subplots(1, 3, figsize=(13, 5), sharey=True)
for ax, oc, lab in zip(axs, ("overt_any", "eliminated", "n_dormant"), ("P(overt) difference (points)", "P(eliminated) difference (points)", "dormant cells difference")):
    g = PR[(PR.vs == "BASE") & (PR.outcome == oc)].set_index("arm").loc[ARMS[1:]]; sc = 100 if oc != "n_dormant" else 1
    y = np.arange(len(g)); ax.errorbar(g["diff"] * sc, y, xerr=[(g["diff"] - g["lo"]) * sc, (g["hi"] - g["diff"]) * sc], fmt="o", capsize=3); ax.axvline(0, color="k", lw=0.8)
    ax.set_yticks(y); ax.set_yticklabels(g.index); ax.set_xlabel(lab); ax.invert_yaxis()
axs[0].set_title("Paired difference vs BASE (same seeds), 95% CI", loc="left"); save(f, "04_paired_vs_base_forest.png")
# 05 containment vs clearance
HP = pd.read_csv(os.path.join(AN, "hide_vs_purge.csv")); HP = HP[HP.vs == "BASE"]
f, ax = plt.subplots(figsize=(8, 6))
for _, r in HP.iterrows():
    ax.errorbar(r.d_overt * 100, r.d_elim * 100, xerr=[[100 * (r.d_overt - r.d_overt_lo)], [100 * (r.d_overt_hi - r.d_overt)]], yerr=[[100 * (r.d_elim - r.d_elim_lo)], [100 * (r.d_elim_hi - r.d_elim)]], fmt="o", color=COL[r.arm], capsize=2)
    ax.annotate(r.arm, (r.d_overt * 100, r.d_elim * 100), fontsize=8, xytext=(4, 4), textcoords="offset points")
ax.axhline(0, color="k", lw=0.7); ax.axvline(0, color="k", lw=0.7)
ax.set_xlabel("change in P(overt), points (left = fewer visible colonies)"); ax.set_ylabel("change in P(fully cleared), points (up = real clearance)")
ax.set_title("Containment (left, flat) versus clearance (left and up)"); save(f, "05_containment_vs_clearance.png")
# 06 late start
L = pd.read_csv(os.path.join(AN, "late_start_ladder.csv"))
f, ax = plt.subplots(figsize=(8, 4.5)); lbl = [f"{a}\n(loop from {s})" if a not in ("BASE", "RIM_STATIC") else (f"{a}\n(no loop)" if a == "RIM_STATIC" else "BASE\n(no mesh)") for a, s in zip(L.arm, L.loop_start)]
ax.bar(range(len(L)), L.P_overt * 100, yerr=err(L.P_overt * 100, L.lo * 100, L.hi * 100), capsize=3, color="tab:purple"); ax.set_xticks(range(len(L))); ax.set_xticklabels(lbl, fontsize=8)
for i, v in enumerate(L.P_overt * 100): ax.text(i, v, f"{v:.2f}%", ha="center", va="bottom", fontsize=8)
ax.set_ylabel("% tanks with overt colony"); ax.set_title("When the closed loop starts matters: late-start check"); save(f, "06_late_start_ladder.png")
# 07 trajectories
A = pickle.load(open(os.path.join(RUNS, "FWD.pkl"), "rb"))
T = {}
for t in A["traj"]:
    T.setdefault(t["arm"], []).append(np.asarray(t["traj"], float))
f, axs = plt.subplots(1, 2, figsize=(12, 4.5))
for a in ("BASE", "SSTAR", "STUCK", "SSTAR_STUCK", "LATE_60"):
    if a not in T: continue
    M = np.mean(T[a], 0); mo = np.arange(6, 121, 6)[:len(M)]
    axs[0].plot(mo, M[:, eco.DORM], label=a, color=COL[a]); axs[1].plot(mo, M[:, eco.OVERT], label=a, color=COL[a])
axs[0].set_title("Dormant cells over time (mean per tank)"); axs[1].set_title("Overt cells over time (mean per tank)")
for ax in axs: ax.set_xlabel("month"); ax.legend(fontsize=8)
save(f, "07_trajectories.png")
# 08 mesh series
SS = {}
for s in A["ss_ser"]: SS.setdefault(s["arm"], []).append(np.asarray(s["ser"], float))
f, axs = plt.subplots(1, 2, figsize=(12, 4.5))
for a in ("SSTAR", "SSTAR_W8.9", "RIM_STATIC", "LATE_60", "SSTAR_STUCK"):
    if a not in SS: continue
    M = np.mean(SS[a], 0); axs[0].plot(range(1, len(M) + 1), M[:, 0], label=f"{a} occupied", color=COL[a]); axs[1].plot(range(1, len(M) + 1), M[:, 2], label=a, color=COL[a])
axs[0].set_title("Occupied niche edges (mean per tank)"); axs[1].set_title("Occupied edges left LOCKED (open) after reconcile")
for ax in axs: ax.set_xlabel("month"); ax.legend(fontsize=8)
save(f, "08_mesh_occupancy.png")
# 09 second arrival
f, ax = plt.subplots(figsize=(10, 4.5)); x = np.arange(len(S)); w = 0.38
for j, cls in enumerate(("first", "second")):
    m = S[f"est_{cls}_rate"] * 100; ax.bar(x + (j - 0.5) * w, m, w, yerr=err(m, S[f"est_{cls}_lo"] * 100, S[f"est_{cls}_hi"] * 100), capsize=2, label=f"{cls} arrival in a niche voxel")
ax.set_xticks(x); ax.set_xticklabels(ARMS, rotation=35, ha="right"); ax.set_ylabel("% of arrested cells that later colonized"); ax.legend(); ax.set_title("Establishment after first vs second arrival (pooled cells), 95% CI"); save(f, "09_second_arrival.png")
# 10 shading
SH = pd.read_csv(os.path.join(AN, "shade_bands.csv")).set_index("arm").loc[ARMS]
f, ax = plt.subplots(figsize=(10, 4.5)); bot = np.zeros(len(SH))
for b, c in zip(eco.BAND, ("#333333", "#6fa8dc", "#f6b26b", "#cc0000")):
    v = SH[f"share_{b}"].values * 100; ax.bar(range(len(SH)), v, bottom=bot, color=c, label=b); bot += v
ax.set_xticks(range(len(SH))); ax.set_xticklabels(ARMS, rotation=35, ha="right"); ax.set_ylabel("% of cell-months"); ax.legend(ncol=4, fontsize=8); ax.set_title("Provisional cell shading bands (all cell-months)"); save(f, "10_shading.png")
# 11 overlaps
OV = pd.read_csv(os.path.join(AN, "overlaps.csv")); OV = OV[OV.set == "rescued_from_overt"]; arms = ARMS[1:]
M = np.full((len(arms), len(arms)), np.nan)
for _, r in OV.iterrows():
    i, j = arms.index(r.arm_a), arms.index(r.arm_b); M[i, j] = M[j, i] = r.jaccard
np.fill_diagonal(M, 1.0)
f, ax = plt.subplots(figsize=(7.5, 6.5)); im = ax.imshow(M, vmin=0, vmax=1, cmap="viridis"); ax.set_xticks(range(len(arms))); ax.set_yticks(range(len(arms))); ax.set_xticklabels(arms, rotation=45, ha="right", fontsize=8); ax.set_yticklabels(arms, fontsize=8)
for i in range(len(arms)):
    for j in range(len(arms)): ax.text(j, i, f"{M[i, j]:.2f}", ha="center", va="center", fontsize=7, color="w")
plt.colorbar(im, ax=ax); ax.set_title("Overlap (Jaccard) of tanks rescued from a visible colony"); save(f, "11_overlap_rescued.png")
# 12 locked edges
LE = pd.read_csv(os.path.join(AN, "locked_edges.csv")).set_index("arm").loc[ARMS]
f, ax = plt.subplots(figsize=(10, 4)); ax.bar(range(len(LE)), LE.cil_locked_edges_mean, color=[COL[a] for a in ARMS]); ax.set_xticks(range(len(LE))); ax.set_xticklabels(ARMS, rotation=35, ha="right")
ax.set_ylabel("mean locked cilia tethers per tank"); ax.set_title("Cilia carpet: phase-locked organ-to-organ tethers"); save(f, "12_cilia_locked_edges.png")
# 13 by cancer
PC = pd.read_csv(os.path.join(AN, "paired_by_cancer_sponge.csv")); PC = PC[PC.outcome == "overt_any"]
f, ax = plt.subplots(figsize=(11, 4.5)); cans = sorted(PC.cancer.unique()); sel = ["SSTAR", "STUCK", "SSTAR_STUCK", "GATE_ONLY", "RIM_STATIC"]; w = 0.15
for j, a in enumerate(sel):
    g = PC[PC.arm == a].groupby("cancer")["diff"].mean().reindex(cans) * 100; ax.bar(np.arange(len(cans)) + (j - 2) * w, g.values, w, label=a, color=COL[a])
ax.axhline(0, color="k", lw=0.7); ax.set_xticks(range(len(cans))); ax.set_xticklabels(cans); ax.set_ylabel("change in P(overt), points"); ax.legend(fontsize=8); ax.set_title("Paired change in P(overt) by cancer type (mean over sponge off/on)"); save(f, "13_by_cancer.png")
# 14 precision
H = pd.DataFrame(R["precision_history"])
if len(H):
    f, ax = plt.subplots(figsize=(6, 4)); ax.plot(H.seeds_per_type, H.worst_hw, "o-"); ax.axhline(0.01, color="r", ls="--"); ax.set_xlabel("seeds per cancer type"); ax.set_ylabel("worst 95% half-width"); ax.set_title("Adaptive precision stop"); save(f, "14_precision.png")
# 15 hide vs purge
f, ax = plt.subplots(figsize=(8, 6))
for _, r in HP.iterrows():
    ax.errorbar(r.d_overt * 100, r.d_dormant, xerr=[[100 * (r.d_overt - r.d_overt_lo)], [100 * (r.d_overt_hi - r.d_overt)]], yerr=[[r.d_dormant - r.d_dormant_lo], [r.d_dormant_hi - r.d_dormant]], fmt="s", color=COL[r.arm], capsize=2)
    ax.annotate(r.arm, (r.d_overt * 100, r.d_dormant), fontsize=8, xytext=(4, 4), textcoords="offset points")
ax.axhline(0, color="k", lw=0.7); ax.axvline(0, color="k", lw=0.7); ax.set_xlabel("change in P(overt), points"); ax.set_ylabel("change in dormant cells per tank")
ax.set_title("Hide (left, up/flat) versus purge (left, down)"); save(f, "15_hide_vs_purge.png")
print(f"charts written: {len([x for x in os.listdir(CH) if x.endswith('.png')])}")
