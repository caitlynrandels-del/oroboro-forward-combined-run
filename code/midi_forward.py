#!/usr/bin/env python3
"""Binary state strings + MIDI for exemplar tanks (BASE vs SSTAR vs SSTAR_STUCK, same seed) - an ENCODING of model output, not a finding.
The organ/shade encoder is the eco-bio encoder, copied unchanged from midi_encode.py (encode()); added for S* arms: one 'mesh' track
(pitch 84 + number of occupied niche edges, capped at 24; velocity = share of occupied edges frustrated) and a 'mesh' column in the
state text (occupied edges, occupied-frustrated, occupied-locked). Speculative modeling only."""
import os, json, pickle, numpy as np, pandas as pd, mido
import eco, mdb, sstar, run_wall as RW, run_forward as F
HERE = os.path.dirname(os.path.abspath(__file__)); RUNS = os.environ.get("FWD_RUNS", os.path.join(HERE, "..", "data", "runs")); MD = os.environ.get("FWD_MIDI", os.path.join(HERE, "..", "midi")); os.makedirs(MD, exist_ok=True)
src = open(os.path.join(HERE, "midi_encode.py")).read(); a = src.index("PITCH = {"); b = src.index("out = []")
ns = dict(os=os, json=json, np=np, mido=mido, eco=eco, mdb=mdb, MD=MD); exec(src[a:b], ns); encode = ns["encode"]
P = eco.load_base()
df = pd.DataFrame(pickle.load(open(os.path.join(RUNS, "FWD.pkl"), "rb"))["rows"]); key = ["cancer", "k", "sponge"]
W = {a_: df[df.arm == a_].set_index(key) for a_ in ("BASE", "SSTAR", "SSTAR_STUCK")}
picks = []
def find(cond):
    for (c, k, sp), r in W["BASE"].sort_index().iterrows():
        if cond((c, k, sp)): return (c, int(k), bool(sp))
picks.append(("contained", find(lambda q: W["BASE"].loc[q].overt > 0 and W["SSTAR"].loc[q].overt == 0 and W["SSTAR"].loc[q].dorm_alive > 0)))
q0 = picks[0][1]
picks.append(("cleared", find(lambda q: q != q0 and W["BASE"].loc[q].overt > 0 and W["SSTAR_STUCK"].loc[q].overt == 0 and W["SSTAR_STUCK"].loc[q].dorm_alive == 0 and W["SSTAR_STUCK"].loc[q].sponge_alive == 0)))
picks.append(("big_reservoir", find(lambda q: W["SSTAR"].loc[q].dorm_alive >= 8)))
ARM = {a_["name"]: a_ for a_ in F.ARMS}; out = []
for tag, q in picks:
    if q is None: continue
    c, k, sp = q
    for an in ("BASE", "SSTAR", "SSTAR_STUCK"):
        arm = ARM[an]; r = sstar.run(P, [c], k, RW.ARMS["ON" if sp else "OFF"], "none", sstar=arm["sstar"], design_override=F.FD if arm["design"] == "stuck" else None, record=True)
        name = f"{tag}_{c.replace(' ', '').replace('+', 'p')}_k{k}_sp{'on' if sp else 'off'}_{an}"
        info = encode(r, name); info.update(arm=an, cancer=c, k=k, sponge=sp, overt=r["rows"][0]["overt"], dormant=r["rows"][0]["dorm_alive"])
        if "ss_ser" in r:
            s = r["ss_ser"]; mf = mido.MidiFile(os.path.join(MD, name + ".mid")); tr = mido.MidiTrack(); tr.append(mido.MetaMessage("track_name", name="mesh (S*)", time=0)); last = 0
            for t in range(len(s)):
                if s[t, 0] > 0:
                    p = 84 + int(min(24, s[t, 0])); v = int(np.clip(round(20 + 107 * s[t, 1] / max(1, s[t, 0])), 1, 127)); on = t * 480
                    tr.append(mido.Message("note_on", channel=2, note=p, velocity=v, time=on - last)); tr.append(mido.Message("note_off", channel=2, note=p, velocity=0, time=400)); last = on + 400
            mf.tracks.append(tr); mf.save(os.path.join(MD, name + ".mid"))
            with open(os.path.join(MD, name + "_states.txt"), "a") as fh:
                fh.write("# mesh (S*) per month: occupied niche edges, occupied-and-frustrated, occupied-and-locked (open)\n" + "\n".join(f"{t+1:03d} mesh {s[t,0]} {s[t,1]} {s[t,2]}" for t in range(len(s))) + "\n")
            info["mesh_months_occupied"] = int((s[:, 0] > 0).sum()); info["mesh_locked_months"] = int((s[:, 2] > 0).sum())
        out.append(info)
json.dump(out, open(os.path.join(MD, "encoding_summary.json"), "w"), indent=1, default=str); print(f"midi written: {len(out)} files"); print(json.dumps(out, indent=1, default=str)[:1500])
