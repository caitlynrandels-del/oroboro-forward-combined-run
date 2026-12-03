#!/usr/bin/env python3
"""Preflight for the forward combined run. Speculative modeling only; no clinical claims.
Checks (all must PASS): fixSyntax/torch on the S* and arm files (incl. deliberately bad values), exact W*/J on the ported niches,
BASE arm identical to the existing wall-run baseline (W.pkl), S* off == wall tank (bit-identical end-state signature), S* layer
checks on 40 tanks (no colonization through a frustrated edge, delta and inversion checks), stuck design = 9 candidates at full dose."""
import os, sys, json, pickle, time
import numpy as np, pandas as pd
import eco, wall, sstar, weave_solver as WS, run_wall as RW, run_forward as F
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data")
res = []; P = eco.load_base()
def chk(name, ok, detail=""): res.append(dict(check=name, ok=bool(ok), detail=str(detail)[:400])); print(("PASS " if ok else "FAIL ") + name + " " + str(detail)[:300], flush=True)
# 1 fixSyntax / torch
ev = []; v = sstar.validate({"hold_ratio": float("nan"), "bowl_depth": 1.5, "valuation_threshold": "0.65", "initial_weave": "spiral", "mesh": "yes"}, ev, "preflight_bad")
chk("fixSyntax: NaN hold_ratio -> labelled default 9.0", v["hold_ratio"] == 9.0, v)
chk("torch: bowl_depth 1.5 clamped to 1.0", v["bowl_depth"] == 1.0, [e for e in ev if e["kind"] == "torch"])
chk("fixSyntax: numeric string, unknown weave, non-boolean mesh repaired", v["valuation_threshold"] == 0.65 and v["initial_weave"] == "rim" and v["mesh"] is True, len(ev))
chk("loose-syntax S* and arm files parsed through fixSyntax", len(sstar.SSTAR_EVENTS) > 0 and len(F.SETUP_EVENTS) > 0 and len(F.ARMS) == 10, [e["rule"] for e in F.SETUP_EVENTS][:6])
# 2 exact W*/J on ported niches
Ws = []
for o in range(eco.NO):
    flip, loc, occ_ok, land = WS.organ_niche(sstar.MESH, sstar.META, o); Fm, ch, nat = WS.config_table(sstar.MESH, flip, loc)
    W, wit, q = WS.min_hold_weight(Fm, loc, occ_ok); Ws.append(round(W, 9))
chk("exact minimum hold weight W*/J = 9 on all 7 ported niches (inverse: 9)", all(abs(w - 9.0) < 1e-9 for w in Ws), Ws)
# 3 BASE == wall baseline (W.pkl)
Wp = pickle.load(open("/workspace/oroboro-metastasis-wall/data/runs/W.pkl", "rb")); Wdf = pd.DataFrame(Wp["rows"]); del Wp
cols = ["overt", "dorm_alive", "sponge_alive", "cleared", "lost", "shed", "shed_secondary", "first_overt_month", "ever_dorm_cells", "cil_locked_edges", "recon_checks"]
bad = 0; n = 0
for c in eco.CAN:
    for k in (0, 1, 2):
        for sp in ("OFF", "ON"):
            r = sstar.run(P, [c], k, RW.ARMS[sp], "none", None); x = F.flat(r)
            w = Wdf[(Wdf.cancer == c) & (Wdf.k == k) & (Wdf.sponge == (sp == "ON"))].iloc[0]
            n += 1; bad += any(float(x[cc]) != float(w["b_" + cc]) for cc in cols)
chk("BASE arm reproduces the wall-run baseline tanks in W.pkl exactly", bad == 0, f"{n - bad}/{n} identical on {cols}")
# 4 S* off == plain wall tank
same = 0; n = 0
for c in eco.CAN:
    for k in (3, 4):
        a = sstar.run(P, [c], k, RW.ARMS["OFF"], "none", None); b = wall.run_wall_tank(P, [c], k, RW.ARMS["OFF"], "none"); n += 1
        same += a["run"]["sig"] == b["run"]["sig"] and a["run"]["shade_sig"] == b["run"]["shade_sig"]
chk("S* layer off: end-state signature identical to wall.run_wall_tank", same == n, f"{same}/{n}")
# 5 S* layer behaviour
tot = dict(tests=0, open=0, ov=0, dbad=0, ibad=0, ba=0, occ=0, occf=0); t0 = time.time()
for c in eco.CAN:
    for k in range(8):
        r = sstar.run(P, [c], k, RW.ARMS["OFF" if k % 2 else "ON"], "none", dict(sstar.BASE_SSTAR)); s = r["sstar"]
        tot["tests"] += s["ss_col_tests"]; tot["open"] += s["ss_col_open"]; tot["ov"] += r["rows"][0]["overt"]; tot["dbad"] += s["ss_delta_bad"]; tot["ibad"] += s["ss_inv_bad"]
        tot["ba"] += s["ss_breach_after"]; tot["occ"] += s["ss_occ_cells_end"]; tot["occf"] += s["ss_occ_cells_frust_end"]
chk("S* (W/J = 9, loop from month 1): zero colonization tests on an open edge, zero overt, delta/inversion checks clean", tot["open"] == 0 and tot["ov"] == 0 and tot["dbad"] == 0 and tot["ibad"] == 0 and tot["ba"] == 0, f"{tot} {time.time()-t0:.0f}s")
# 6 stuck design
d = F.FD(wall.sample_design(1000, 0, "none")); on = [c for c in wall.CID if d[c]["inc"]]
chk("stuck design = the 9 wall-run stuck candidates at full dose", sorted(on) == sorted(F.STUCK) and all(d[c]["x"] == 1.0 for c in on), on)
r = sstar.run(P, ["Lung"], 0, RW.ARMS["OFF"], "none", None, design_override=F.FD); nconf = r["wall"]["n_conflict"]
chk("stuck design runs; conflicting channel mappings routed to the torch", r["wall"]["torch_calls"] >= nconf, dict(conflicts=nconf, torch_calls=r["wall"]["torch_calls"]))
ok = all(x["ok"] for x in res)
json.dump(dict(passed=ok, checks=res), open(os.path.join(D, "preflight.json"), "w"), indent=1)
open(os.path.join(D, "preflight_status.txt"), "w").write(("PASS" if ok else "FAIL") + f" {sum(x['ok'] for x in res)}/{len(res)}\n")
print("PREFLIGHT", "PASS" if ok else "FAIL", f"{sum(x['ok'] for x in res)}/{len(res)}")
