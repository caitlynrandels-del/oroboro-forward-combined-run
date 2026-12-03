#!/usr/bin/env python3
"""SEPARATE FINAL STAGE: Claude-chat arms (params/predator.json5 + predator_arms.json5) on the same 3D ecosystem tanks.
Paired against BASE_L (same seeds, niche-ledger coupling ON, no predator) as the arm file specifies. Two extra arms link the
stage to the S* result: SSTAR_L (S* conditions, ledger on, no predator) and PRED_SSTAR (the base predator under S*).
Fixed size PRED_SEEDS seeds per cancer type (default 300), sponge OFF and ON. Speculative modeling only; no clinical claims."""
import os, sys, time, json, pickle, gzip
import numpy as np, pandas as pd
from multiprocessing import Pool
import eco, mdb, predator as PD, sstar, run_wall as RW
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "data", "runs")
P = eco.load_base(); N = int(os.environ.get("PRED_SEEDS", 300))
ARMS = [dict(name="BASE_L", p=None, sstar=None)] + [dict(name=a["name"], p=a["p"], sstar=None) for a in PD.PRED_ARMS] + \
       [dict(name="SSTAR_L", p=None, sstar=dict(sstar.BASE_SSTAR)), dict(name="PRED_SSTAR", p=dict(PD.BASE_P), sstar=dict(sstar.BASE_SSTAR))]
def flat(r):
    import run_forward as F
    d = F.flat(r); d.update(r["pred"]); return d
def task(args):
    cancer, k0, k1 = args; rows = []; ser = []
    for k in range(k0, k1):
        for sp in ("OFF", "ON"):
            for arm in ARMS:
                r = PD.run(P, [cancer], k, RW.ARMS[sp], pred=arm["p"], sstar_cfg=arm["sstar"])
                row = dict(cancer=cancer, k=k, sponge=sp == "ON", arm=arm["name"]); row.update(flat(r)); rows.append(row)
                if k < 100 and "pr_ser" in r: ser.append(dict(cancer=cancer, k=k, sponge=sp, arm=arm["name"], ser=r["pr_ser"]))
    return dict(rows=rows, ser=ser)
if __name__ == "__main__":
    f = os.path.join(OUT, "PRED.pkl")
    if os.path.exists(f): print("[PRED] checkpoint exists, skip"); sys.exit(0)
    t0 = time.time(); acc = dict(rows=[], ser=[])
    tasks = [(c, s, min(s + 5, N)) for s in range(0, N, 5) for c in mdb.CAN]
    with Pool(int(os.environ.get("FWD_WORKERS", 8))) as pool:
        for i, res in enumerate(pool.imap_unordered(task, tasks)):
            for kk in acc: acc[kk] += res[kk]
            if (i + 1) % 50 == 0: print(f"[PRED] tasks {i+1}/{len(tasks)} rows={len(acc['rows'])} t={time.time()-t0:.0f}s", flush=True)
    acc["meta"] = dict(seeds_per_type=N, runtime_s=time.time() - t0, arms=[dict(name=a["name"], p=a["p"], sstar=a["sstar"]) for a in ARMS], setup_events=PD.PRED_EVENTS,
                       notes={a["name"]: a["note"] for a in PD.PRED_ARMS})
    pickle.dump(acc, open(f + ".tmp", "wb")); os.replace(f + ".tmp", f)
    df = pd.DataFrame(acc["rows"])
    print(f"[PRED] DONE seeds/type={N} rows={len(df)} recon_fail={int(df.recon_fail.sum())} runtime={time.time()-t0:.0f}s", flush=True)
