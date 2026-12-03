#!/usr/bin/env python3
"""Claude-chat layer (separate final stage): engineered predator, carpet as signal damping, cubbies (containment) with kill switch,
alarm cascade, death-seeded spread, starvation, photothermal analog, tropism decoy. Implements params/predator.json5 (base) +
params/predator_arms.json5 (overrides), both written during the wall run and never read by code before this stage.
Background: launcher/knowledge/claude_share_predator_carpet.md. ALL VALUES ARE ASSUMED analog parameters, not measured biology.
Speculative modeling only; no clinical claims.

Resolution (documented simplification): the spec says 'voxel'; the predator lives at ORGAN resolution (7 organ compartments +
the blood compartment). 'Tumour voxels' = organs holding settled (dormant or overt) cells; 'core voxel' = organ whose overt mass
density m_o/(m_o+mass_K) >= core_thr; 'neighbouring voxels' (burst) = the 2 nearest organs by centre distance.
Monthly order (inside the existing simultaneous update; the eco engine is unchanged):
  snapshot: damping / decoy / alarm modify the SAME signal the cells read (ctx sig) and the clearance multipliers (ctx imm);
  decide + apply (eco, unchanged) ; then the predator acts on cells that did NOT already change state this month (one transition
  per cell per month is kept): cue_o = w_sig*sig_o*(1-decoy)*(1-damp_o) + w_metab*metab_o ; mobile fraction re-homes to the cue
  (contain: only to tumour organs, the rest returns to blood) ; per settled cell kill p = kill_max*D_o/(D_o+K_half)*sel*(1-resist)
  (dormant: x eat_dormant x (1-dorm_protect) unless ignore_dont_eat_me; core_only: only core organs) ; kills are booked as normal
  'clear' events (Levy, stock-flow) so every reconciliation still has to balance ; replication repl_gain per kill ; decay ;
  burst ; escape hazard -> selectivity loss + collateral cost ; kill switch when systemic cost > ks_cost ; death seeding
  (each kill releases one new circulating cell with p deathseed_p) ; kill_inflam to the niche ledger repair history.
  alarm: A <- min(cap, (1-alarm_decay)A + alarm_gain(A+1)) when this month's Levy release x (1-damp) > alarm_trigger, else decay;
  a = A/(1+A): clearance x (1+alarm_clear a), immune exhaustion x (1+alarm_exh a), signal seen by cells x (1+a); cost += alarm_cost A.
  (contain: alarm acts only in tumour organs.)  starve: mass growth x (1-starve), col_accept x (1-starve_col).
  photothermal: overt cells in organs with metab_o >= heat_marker_thr killed with p heat_kill_p.
"""
import os, json, math
import numpy as np
import eco, ledger, wall, sstar, fixsyntax as FX
from eco import NO, DORM, OVERT, CLEARED, CIRC, Uv, CEN
HERE = os.path.dirname(os.path.abspath(__file__)); PDIR = os.path.join(HERE, "..", "params")
PRED_EVENTS = []
BOOL = {"ignore_dont_eat_me", "core_only", "killswitch", "contain", "damp_selective"}
PROB = {"mobility", "kill_max", "decay", "dorm_protect", "eat_dormant", "burst", "escape_hazard", "sel_loss", "resist_gain", "resist_cap", "damp", "damp_clearance",
        "alarm_decay", "deathseed_p", "starve", "starve_col", "heat_marker_thr", "heat_kill_p", "decoy", "decoy_homing", "core_thr"}
def _load(path, ev):
    txt = open(path).read()
    try: return json.loads(txt)
    except json.JSONDecodeError:
        ev.append(dict(kind="fixSyntax", rule="strict JSON parse failed -> text repair", path=os.path.basename(path))); return json.loads(FX.repair_text(txt, ev, os.path.basename(path)))
def validate(p, base, ev, where):
    out = {}
    for k, dflt in base.items():
        v = p.get(k, dflt)
        if k in BOOL:
            if not isinstance(v, bool): ev.append(dict(kind="fixSyntax", rule="non-boolean flag -> labelled default", path=f"{where}.{k}", before=str(v), after=dflt)); v = dflt
            out[k] = v; continue
        if isinstance(v, str):
            try: v = float(v); ev.append(dict(kind="fixSyntax", rule="numeric string -> number", path=f"{where}.{k}"))
            except ValueError: ev.append(dict(kind="fixSyntax", rule="invalid -> labelled default", path=f"{where}.{k}", before=v, after=dflt)); v = dflt
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v < 0:
            ev.append(dict(kind="fixSyntax", rule="invalid/negative/non-finite -> labelled default", path=f"{where}.{k}", before=str(v), after=dflt)); v = dflt
        out[k] = float(v)
    unknown = [k for k in p if k not in base and k not in ("name", "note", "sstar")]
    if unknown: ev.append(dict(kind="fixSyntax", rule="unknown key dropped", path=where, before=unknown))
    # redstone torch on every probability-scale value (uses the v4 'restore_bonus'-style probability key per entry)
    probs = {k: out[k] for k in PROB}
    fixed, corr, errs = FX.US4.torch({f"{k}": dict(restore_bonus=v) for k, v in probs.items()}, context=f"predator {where}", log_path=False)
    for c in corr:
        k = c["path"].split(".")[0]; out[k] = float(c["after"]); ev.append(dict(kind="torch", rule="predator probability clamped to [0,1]", path=f"{where}.{k}", before=c["before"], after=c["after"]))
    out["start"] = int(round(out["start"])); out["stop"] = int(round(out["stop"]))
    if out["stop"] < out["start"]: ev.append(dict(kind="fixSyntax", rule="stop < start -> stop = 121", path=where)); out["stop"] = 121
    return out
def load_all(ev=PRED_EVENTS):
    B = _load(os.path.join(PDIR, "predator.json5"), ev)["base"]; base = validate(B, B, ev, "base")
    arms = []
    for i, a in enumerate(_load(os.path.join(PDIR, "predator_arms.json5"), ev)["arms"]):
        arms.append(dict(name=a["name"], note=a.get("note", ""), p=validate(a, base, ev, f"arms[{i}]:{a['name']}"), sstar=bool(a.get("sstar", False))))
    return base, arms
BASE_P, PRED_ARMS = load_all()
D2 = ((CEN[:, None, :] - CEN[None, :, :]) ** 2).sum(-1); NEAR = [list(np.argsort(D2[o])[1:3]) for o in range(NO)]

class PredTank(sstar.SStarTank):
    def __init__(self, R, lineages, k, sstar_cfg=None, pred=None, coupling_on=True):
        super().__init__(R, lineages, k, sstar=sstar_cfg)
        if coupling_on:   # niche ledger coupling ON (predator arms are read against the ledger-on baseline, per the arm file)
            self.kL = ledger.LP["k_L"]
            fixed, corr, errs = wall.US4.torch(dict(col_threshold_pref=R["col_threshold_pref"] - self.kL, col_threshold_other=R["col_threshold_other"] - self.kL), context="ledger threshold edit", log_path=False)
            self.ledger_torch_corr = len(corr)
        self.pp = pred; self.Pd = np.zeros(NO); self.Pb = 0.0; self.A = 0.0; self.cost = 0.0; self.escaped = False; self.ks_fired = -1; self.resist = 0.0
        self.kills = dict(overt=0, dormant=0, heat=0); self.deathseeds = 0; self.off_target = 0.0; self.alarm_months = 0; self.pred_peak = 0.0; self.escape_m = -1
        self.pr_ser = np.zeros((self.months, 4), np.float32); self._lo = 0.0; self.ds_count = 0
        self.rs_pred = None
    def _tumour_orgs(self):
        st = self.a["st"]; m_ = (st == DORM) | (st == OVERT); occ = np.zeros(NO, bool)
        if m_.any(): occ[np.unique(self.a["org"][m_].astype(int))] = True
        return occ
    def _metab(self):
        st = self.a["st"]; om = st == OVERT
        mass = np.bincount(self.a["org"][om].astype(int), weights=self.a["mass"][om], minlength=NO) if om.any() else np.zeros(NO)
        return mass / (mass + self.eco["mass_K"])
    def wall_update(self, m):
        super().wall_update(m)
        p = self.pp
        if p is None: return
        if p["starve"] > 0: self.eco["mass_growth"] = self.eco0["mass_growth"] * (1 - p["starve"])
        if p["starve_col"] > 0: self.par_mult["col_accept"] *= (1 - p["starve_col"])
        if p["decoy_homing"] > 0: self.eco["homing"] = self.eco["homing"] * (1 - p["decoy_homing"])
        if p["alarm_gain"] > 0:
            a = self.A / (1 + self.A)
            self.eco["imm_exh"] = self.eco0["imm_exh"] * (1 + p["alarm_exh"] * a)
    def snapshot(self, m):
        ctx = super().snapshot(m); p = self.pp
        if p is None: return ctx
        tum = self._tumour_orgs(); sig = ctx["sig"].copy(); io = np.array(ctx["imm_org"], float).copy() * np.ones(NO); isy = float(ctx["imm_sys"])
        if p["damp"] > 0:
            if p["damp_selective"]:
                sig = np.where(tum, sig * (1 - p["damp"]), sig); io = np.where(tum, io * (1 - p["damp_clearance"] * p["damp"]), io)
            else:
                sig = sig * (1 - p["damp"]); io = io * (1 - p["damp_clearance"] * p["damp"]); isy = isy * (1 - p["damp_clearance"] * p["damp"])
        if p["decoy"] > 0: sig = sig * (1 - p["decoy"])
        if p["alarm_gain"] > 0 and self.A > 0:
            a = self.A / (1 + self.A); where = tum if p["contain"] else np.ones(NO, bool)
            sig = np.where(where, np.minimum(1.0, sig * (1 + a)), sig); io = np.where(where, io * (1 + p["alarm_clear"] * a), io)
            if not p["contain"]: isy = isy * (1 + p["alarm_clear"] * a)
        ctx["sig"] = sig; ctx["imm_org"] = io; ctx["imm_sys"] = isy; self._sig_pred = sig
        return ctx
    def _kill(self, idx, m, kind):
        a = self.a; old = a["st"][idx].astype(int)
        a["st"][idx] = CLEARED
        np.add.at(self.flow, (old, np.full(len(idx), CLEARED)), 1)
        for q, i in enumerate(idx):
            self._levy("clear", 1, a["part"][i:i + 1], int(max(0, a["band"][i])) if a["band"][i] >= 0 else 1)
            if self.pp["kill_inflam"] > 0: self.rep[self._vox(a["pos"][i])] += self.pp["kill_inflam"]
        self.edge[idx] = -1
        if kind == "heat": self.kills["heat"] += len(idx)
        else:
            self.kills["overt"] += int((old == OVERT).sum()); self.kills["dormant"] += int((old == DORM).sum())
        # death-seeded spread: each kill releases one new circulating cell of the same lineage with p deathseed_p
        if self.pp["deathseed_p"] > 0 and len(idx):
            u = Uv(a["seed"][idx], a["id"][idx], m, 93); sel = idx[u < self.pp["deathseed_p"]]
            for i in sel:
                nid = np.array([(1 << 60) | (m * 4096 + 3000 + self.ds_count)], dtype=np.uint64); self.ds_count += 1
                self.add_cells(int(a["lin"][i]), nid, m, pos=a["pos"][i:i + 1].copy()); self.deathseeds += 1
    def apply(self, Ds, m):
        old = self.a["st"].copy()
        lo, *rest = r = super().apply(Ds, m)
        p = self.pp
        if p is None: return r
        a = self.a; t = m - 1; self._lo = float(np.sum(lo))
        # alarm cascade
        if p["alarm_gain"] > 0:
            inp = self._lo * (1 - p["damp"])
            if inp > p["alarm_trigger"]: self.A = min(p["alarm_cap"], (1 - p["alarm_decay"]) * self.A + p["alarm_gain"] * (self.A + 1)); self.alarm_months += 1
            else: self.A = (1 - p["alarm_decay"]) * self.A
            self.cost += p["alarm_cost"] * self.A
        tum = self._tumour_orgs(); metab = self._metab()
        n = len(old); st = a["st"][:n]; unchanged = np.zeros(len(a["st"]), bool); unchanged[:n] = st == old
        # photothermal analog: local heat kill of overt cells where the marker is present
        if p["heat_kill_p"] > 0:
            cand = np.nonzero(unchanged & (a["st"] == OVERT))[0]
            if len(cand):
                hot = metab[a["org"][cand].astype(int)] >= p["heat_marker_thr"]; c2 = cand[hot]
                if len(c2):
                    u = Uv(a["seed"][c2], a["id"][c2], m, 92); self._kill(c2[u < p["heat_kill_p"]], m, "heat")
        # predator population
        active = (p["start"] <= m < p["stop"]) and self.ks_fired < 0 and p["dose"] > 0
        if p["dose"] > 0 and m == p["start"]: self.Pb += p["dose"]
        if active:
            sig = getattr(self, "_sig_pred", np.zeros(NO))
            cue = p["w_sig"] * sig + p["w_metab"] * metab
            if p["contain"]: cue = np.where(tum, cue, 0.0)
            tot = self.Pb + self.Pd.sum(); mob = p["mobility"] * tot
            stay = (1 - p["mobility"]) * self.Pd; self.Pb = (1 - p["mobility"]) * self.Pb
            if cue.sum() > 0: self.Pd = stay + mob * cue / cue.sum()
            else: self.Pd = stay; self.Pb += mob
            if p["contain"]:
                back = np.where(tum, 0.0, self.Pd).sum(); self.Pd = np.where(tum, self.Pd, 0.0); self.Pb += back
            if p["burst"] > 0:
                out = self.Pd * p["burst"]; self.Pd = self.Pd - out
                for o in range(NO):
                    for nb in NEAR[o]:
                        if not p["contain"] or tum[nb]: self.Pd[nb] += out[o] / 2
                        else: self.Pd[o] += out[o] / 2
            # escape / selectivity
            if not self.escaped and p["escape_hazard"] > 0 and self.rs_pred.random() < p["escape_hazard"]: self.escaped = True; self.escape_m = m
            sel = (1 - p["sel_loss"]) if self.escaped else 1.0
            if self.escaped:
                off = self.Pb + np.where(tum, 0.0, self.Pd).sum(); self.off_target += off; self.cost += p["collateral_coef"] * off
            # kills
            cand = np.nonzero(unchanged & ((a["st"] == OVERT) | (a["st"] == DORM)))[0]
            nk = 0
            if len(cand):
                o = a["org"][cand].astype(int); D = self.Pd[o]
                pk = p["kill_max"] * D / (D + p["K_half"]) * sel * (1 - self.resist)
                dm = a["st"][cand] == DORM
                if not p["ignore_dont_eat_me"]: pk = np.where(dm, pk * p["eat_dormant"] * (1 - p["dorm_protect"]), pk)
                else: pk = np.where(dm, pk * p["eat_dormant"], pk)
                if p["core_only"]: pk = np.where(metab[o] >= p["core_thr"], pk, 0.0)
                u = Uv(a["seed"][cand], a["id"][cand], m, 91); kill = cand[u < pk]; nk = len(kill)
                if nk:
                    ko = np.bincount(a["org"][kill].astype(int), minlength=NO); self._kill(kill, m, "pred")
                    self.Pd = self.Pd + p["repl_gain"] * ko
                    if p["resist_gain"] > 0: self.resist = min(p["resist_cap"], self.resist + p["resist_gain"] * nk)
            self.Pd *= (1 - p["decay"]); self.Pb *= (1 - p["decay"])
            if p["killswitch"] and self.cost > p["ks_cost"] and self.ks_fired < 0: self.ks_fired = m; self.Pd[:] = 0; self.Pb = 0.0
            self.pred_peak = max(self.pred_peak, self.Pb + self.Pd.sum())
        self.pr_ser[t] = (self.Pb + self.Pd.sum(), self.A, self.cost, float(tum.sum()))
        # S* seating / mesh restabilization for any S* arm happens in SStarTank.apply (already ran inside super().apply)
        if self.ss is not None and self.ss["mesh"]: self.reconcile_mesh_after_kills(m)
        return r
    def reconcile_mesh_after_kills(self, m):
        self.edge[self.a["st"] != DORM] = -1
    def pred_summary(self):
        if self.pp is None: return {}
        return dict(pr_kills_overt=self.kills["overt"], pr_kills_dormant=self.kills["dormant"], pr_kills_heat=self.kills["heat"], pr_deathseeds=self.deathseeds,
                    pr_cost=self.cost, pr_escaped=self.escaped, pr_escape_month=self.escape_m, pr_killswitch_month=self.ks_fired, pr_off_target=self.off_target,
                    pr_alarm_months=self.alarm_months, pr_alarm_peak=float(self.pr_ser[:, 1].max()), pr_peak=self.pred_peak, pr_resist_end=self.resist,
                    pr_pop_end=float(self.pr_ser[-1, 0]))

def run(P, lineages, k, arm, pred=None, sstar_cfg=None, coupling_on=True, record=False):
    H = {}
    class _T(PredTank):
        def __init__(self, R, lin, kk):
            super().__init__(R, lin, kk, sstar_cfg=sstar_cfg, pred=pred, coupling_on=coupling_on); H["T"] = self
            self.rs_pred = eco.rng_run(mdb_seed(lin, kk), 7777)
    r = wall.run_wall_tank(P, lineages, k, arm, "none", tank_cls=_T, record=record)
    T = H["T"]; r["ledger"] = T.ledger_stats(); r["sstar"] = T.sstar_summary(); r["pred"] = T.pred_summary()
    if pred is not None: r["pr_ser"] = T.pr_ser.copy()
    return r
import mdb
def mdb_seed(lin, k): return mdb.SEEDS[lin[0]] * 1000 + k
