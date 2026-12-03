#!/usr/bin/env python3
"""Forward combined run: one more forward Monte-Carlo run on the bio-grounded 3D ecosystem (+ cilia carpet, strings, shading,
niche ledger recorded) fed with the inverse-run S* conditions and the wall-run stuck candidates. Paired arms on the same seeds
(cancer seed x 1000 + k), sponge OFF and ON, all arms sharing the jointly sampled base parameters and shock schedule of the
baseline. The BASE arm is the wall-run baseline tank (preflight: identical to data in oroboro-metastasis-wall/data/runs/W.pkl).
Adaptive precision: after >= min seeds/type, stop when every arm has Wilson 95% half-width <= 0.01 on P(overt) and every paired
difference vs BASE (overt_any, eliminated, reservoir) has a 95% half-width <= 0.01; caps: cap seeds/type or the wall-clock budget.
Speculative modeling only; no clinical claims."""
import os, sys, time, json, pickle, gzip, math
import numpy as np, pandas as pd
from multiprocessing import Pool
import eco, mdb, wall, sstar, fixsyntax as FX, run_wall as RW
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "data", "runs"); os.makedirs(OUT, exist_ok=True)
P = eco.load_base(); ARMS_SP = RW.ARMS
STOP = dict(batch=200, min_seeds=600, cap=int(os.environ.get("FWD_CAP", 1500)), hw=0.01, budget_s=float(os.environ.get("FWD_BUDGET_S", 3 * 3600)))
NCELLS = 100; NTRAJ = 200
SETUP_EVENTS = []
def load_arms():
    p = os.path.join(HERE, "..", "params", "forward_arms.json5"); txt = open(p).read()
    try: d = json.loads(txt)
    except json.JSONDecodeError: SETUP_EVENTS.append(dict(kind="fixSyntax", rule="strict JSON parse failed -> text repair", path="forward_arms.json5")); d = json.loads(FX.repair_text(txt, SETUP_EVENTS, "forward_arms.json5"))
    stuck = [c for c in d["stuck"] if c in wall.CID]
    if len(stuck) != len(d["stuck"]): SETUP_EVENTS.append(dict(kind="fixSyntax", rule="unknown candidate dropped", before=[c for c in d["stuck"] if c not in wall.CID]))
    arms = []
    for i, a in enumerate(d["arms"]):
        ss = None
        if a.get("sstar") is not None:
            ss = sstar.validate(dict(sstar.BASE_SSTAR, **a["sstar"]), SETUP_EVENTS, where=f"arms[{i}].sstar")
        des = a.get("design", "none")
        if des not in ("none", "stuck"): SETUP_EVENTS.append(dict(kind="fixSyntax", rule="unknown design -> labelled default 'none'", path=f"arms[{i}]", before=des)); des = "none"
        arms.append(dict(name=a["name"], sstar=ss, design=des))
    return stuck, arms
STUCK, ARMS = load_arms(); ANAMES = [a["name"] for a in ARMS]
def fixed_design(ids):
    def f(d):
        d = {k: dict(v) for k, v in d.items()}
        for c in wall.CID:
            on = c in ids; d[c]["inc"] = on; d[c]["x"] = 1.0 if on else 0.0
        return d
    return f
FD = fixed_design(STUCK)

def flat(r):
    d = {k[2:]: v for k, v in RW.flat(r, "x").items()}
    d.update({f"L_{k}": v for k, v in r["ledger"].items()}); d.update(r["sstar"])
    ww = r["wall"]; d.update(torch_calls=ww["torch_calls"], torch_corr_wall=ww["torch_corr_wall"], torch_corr_shock=ww["torch_corr_shock"], torch_corr_build=ww["torch_corr_build"],
                             n_conflict=ww["n_conflict"], n_fixsyntax=ww["n_fixsyntax"], n_popups=ww["n_popups"])
    return d

def task(args):
    cancer, k0, k1 = args; out = dict(rows=[], events=[], cells=[], traj=[], ss_ser=[], shadecm=[])
    for k in range(k0, k1):
        for sp in ("OFF", "ON"):
            A = ARMS_SP[sp]
            for arm in ARMS:
                r = sstar.run(P, [cancer], k, A, "none", sstar=arm["sstar"], design_override=FD if arm["design"] == "stuck" else None)
                row = dict(cancer=cancer, k=k, sponge=sp == "ON", arm=arm["name"]); row.update(flat(r)); out["rows"].append(row)
                for e in r["events"]:
                    if e["kind"] in ("torch", "fixSyntax", "conflict"): out["events"].append(dict(cancer=cancer, k=k, sponge=sp, arm=arm["name"], **e))
                out["shadecm"].append(dict(cancer=cancer, k=k, sponge=sp, arm=arm["name"], cm=np.asarray(r["run"]["shade_cm"])))
                if k < NCELLS and arm["name"] in ("BASE", "SSTAR", "STUCK", "SSTAR_STUCK", "RIM_STATIC", "LATE_60"):
                    c = r["cells"]
                    if len(c["org"]): out["cells"].append(dict(cancer=cancer, k=k, sponge=sp, arm=arm["name"], pos=c["pos"], org=c["org"], band=c["band"], st=c["st"]))
                if k < NTRAJ:
                    out["traj"].append(dict(cancer=cancer, k=k, sponge=sp, arm=arm["name"], traj=r["traj"], col=r["col"].astype(np.int16), act=r["act"].astype(np.int32)))
                    if "ss_ser" in r: out["ss_ser"].append(dict(cancer=cancer, k=k, sponge=sp, arm=arm["name"], ser=r["ss_ser"]))
    return out

def outcomes(df):
    o = pd.DataFrame(index=df.index)
    o["overt_any"] = (df.overt > 0).astype(float)
    o["eliminated"] = ((df.overt == 0) & (df.dorm_alive == 0) & (df.sponge_alive == 0)).astype(float)
    o["reservoir"] = ((df.dorm_alive + df.sponge_alive) > 0).astype(float)
    o["clear_frac"] = df.cleared / df.shed.clip(lower=1)
    o["n_overt"] = df.overt.astype(float); o["n_dormant"] = df.dorm_alive.astype(float)
    return o

def precision(df):
    key = ["cancer", "k", "sponge"]; out = {}
    B = df[df.arm == "BASE"].set_index(key).sort_index(); OB = outcomes(B)
    for a in ANAMES:
        X = df[df.arm == a].set_index(key).sort_index(); OX = outcomes(X); n = len(X)
        lo, hi = mdb.wilson(int(OX.overt_any.sum()), n); rec = dict(n=n, wilson_hw=(hi - lo) / 2)
        if a != "BASE":
            for oc in ("overt_any", "eliminated", "reservoir"):
                d = (OX[oc] - OB.loc[OX.index, oc]).values; rec[f"hw_{oc}"] = float(1.96 * d.std(ddof=1) / math.sqrt(len(d))) if len(d) > 1 else 1.0
        out[a] = rec
    worst = max(max(v for kk, v in r.items() if kk != "n") for r in out.values())
    return out, worst

def main():
    f = os.path.join(OUT, "FWD.pkl")
    if os.path.exists(f): print("[FWD] checkpoint exists, skip", flush=True); return
    acc = dict(rows=[], events=[], cells=[], traj=[], ss_ser=[], shadecm=[]); k = 0; t0 = time.time(); hist = []; stop = None
    print(f"[FWD] arms={ANAMES} stuck={STUCK} stop_rule={STOP}", flush=True)
    with Pool(int(os.environ.get("FWD_WORKERS", 8))) as pool:
        while True:
            b = STOP["min_seeds"] if k == 0 else STOP["batch"]
            tasks = [(c, s, min(s + 5, k + b)) for s in range(k, k + b, 5) for c in mdb.CAN]
            for res in pool.imap_unordered(task, tasks):
                for kk in acc: acc[kk] += res[kk]
            k += b; df = pd.DataFrame(acc["rows"]); prec, worst = precision(df)
            hist.append(dict(seeds_per_type=k, rows=len(df), worst_hw=worst, t=time.time() - t0, per_arm=prec))
            print(f"[FWD] seeds/type={k} rows={len(df)} worst 95% half-width={worst:.4f} t={time.time()-t0:.0f}s", flush=True)
            if worst <= STOP["hw"]: stop = "precision"; break
            if k >= STOP["cap"]: stop = "cap"; break
            el = time.time() - t0
            if el + el / k * STOP["batch"] > STOP["budget_s"]: stop = "budget"; break
    acc["meta"] = dict(seeds_per_type=k, stop=stop, runtime_s=time.time() - t0, history=hist, stop_rule=STOP, arms=ARMS, stuck=STUCK, setup_events=SETUP_EVENTS + sstar.SSTAR_EVENTS)
    ev = acc.pop("events")
    with gzip.open(os.path.join(OUT, "FWD_events.jsonl.gz"), "wt") as g:
        for e in ev: g.write(json.dumps(e, default=float) + "\n")
    acc["n_events"] = len(ev)
    pickle.dump(acc, open(f + ".tmp", "wb")); os.replace(f + ".tmp", f)
    df = pd.DataFrame(acc["rows"])
    print(f"[FWD] DONE stop={stop} seeds/type={k} rows={len(df)} events={len(ev)} recon_fail={int(df.recon_fail.sum())} ss_delta_bad={int(df.ss_delta_bad.fillna(0).sum())} ss_inv_bad={int(df.ss_inv_bad.fillna(0).sum())} runtime={time.time()-t0:.0f}s", flush=True)

if __name__ == "__main__":
    main()
