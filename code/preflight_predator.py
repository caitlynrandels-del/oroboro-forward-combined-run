#!/usr/bin/env python3
"""Preflight for the predator stage: spec files parsed through fixSyntax, bad values repaired/clamped, predator OFF == forward
BASE tank with ledger coupling on (end-state signature), reconciliation clean with kills/death seeding, every arm runs.
Speculative modeling only; no clinical claims."""
import os, json, time
import numpy as np
import eco, ledger, predator as PD, sstar, run_wall as RW
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data"); P = eco.load_base(); res = []
def chk(name, ok, detail=""): res.append(dict(check=name, ok=bool(ok), detail=str(detail)[:400])); print(("PASS " if ok else "FAIL ") + name + " " + str(detail)[:300], flush=True)
chk("predator.json5 + predator_arms.json5 parsed (fixSyntax events logged)", len(PD.PRED_ARMS) == 24, dict(arms=len(PD.PRED_ARMS), events=len(PD.PRED_EVENTS)))
ev = []; v = PD.validate({"kill_max": 1.7, "decay": "0.12", "contain": "yes", "dose": float("nan"), "bogus": 1}, PD.BASE_P, ev, "preflight_bad")
chk("torch clamps kill_max 1.7 -> 1.0; fixSyntax repairs string/flag/NaN/unknown key", v["kill_max"] == 1.0 and v["decay"] == 0.12 and v["contain"] is False and v["dose"] == 60.0, [e["rule"] for e in ev])
same = 0; n = 0
for c in eco.CAN:
    a = PD.run(P, [c], 1, RW.ARMS["OFF"], pred=None); b = ledger.run(P, [c], 1, RW.ARMS["OFF"], "none", coupling_on=True); n += 1; same += a["run"]["sig"] == b["run"]["sig"]
chk("predator OFF == ledger-on baseline tank (signature)", same == n, f"{same}/{n}")
rf = 0; t0 = time.time(); kills = 0; seeds = 0
for arm in PD.PRED_ARMS:
    for c in ("Colorectal", "Lung"):
        r = PD.run(P, [c], 8, RW.ARMS["ON"], pred=arm["p"]); rf += r["run"]["recon_fail"]; kills += r["pred"]["pr_kills_overt"] + r["pred"]["pr_kills_dormant"] + r["pred"]["pr_kills_heat"]; seeds += r["pred"]["pr_deathseeds"]
r = PD.run(P, ["Colorectal"], 8, RW.ARMS["OFF"], pred=dict(PD.BASE_P), sstar_cfg=dict(sstar.BASE_SSTAR)); rf += r["run"]["recon_fail"] + r["sstar"]["ss_delta_bad"]
chk("all 24 arms + PRED_SSTAR run; every monthly reconciliation balances with kills and death seeding", rf == 0, dict(recon_fail=rf, kills=kills, deathseeds=seeds, s=round(time.time() - t0)))
ok = all(x["ok"] for x in res)
json.dump(dict(passed=ok, checks=res), open(os.path.join(D, "preflight_predator.json"), "w"), indent=1)
open(os.path.join(D, "preflight_predator_status.txt"), "w").write(("PASS" if ok else "FAIL") + f" {sum(x['ok'] for x in res)}/{len(res)}\n")
print("PREFLIGHT", "PASS" if ok else "FAIL")
