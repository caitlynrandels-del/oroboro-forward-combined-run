#!/usr/bin/env python3
"""S* layer: the inverse run's target-state conditions imposed FORWARD on the 3D ecosystem tank.
Speculative modeling only; no clinical claims. NEW, SCHEMATIC (ported from /workspace/inverse-backwards-run/code/inverse_loop.py,
oro_mesh.py, weave_solver.py; the eco engine itself is unchanged).

What is ported:
  * NaCl polarity mesh (oro_mesh.build_system_mesh) for the 7 ecosystem organs: per organ a dream-catcher wheel (organ node, hub,
    8 spokes, 8-node rim, 2 return edges, 1 approach edge) on a fixed 8-node circulation ring + Genesis. Edge weight J = 0.999.
    An edge is LOCKED iff its end charges are opposite, otherwise FRUSTRATED (no repaired edges in this port).
  * Seating: every cell that becomes dormant in an organ (arrest, or release from the sponge rim) is seated on one niche edge of
    that organ by the native landing rule (bowl_depth: spoke pool with probability 0.5, else rim pool; uniform pick). Uses new RNG
    streams 80/81 of the v4 counter-based generator, so no existing draw changes.
  * Native mesh rule (oro_native.py 412-414): a dormant cell on a FRUSTRATED edge cannot colonize. It enters the eco
    colonization test through the _crowd() hook (the only place eco.decide calls it): +inf threshold on frustrated edges, so the
    attempt is booked as a normal 'fail' (depth gain), exactly like a sub-threshold attempt.
  * Closed-loop Delta Reconciliation (real reconcile()): at the end of every month from loop_start (after all arrivals were applied,
    i.e. before any of them can attempt colonization), the Dictator streams one HOLD entry per occupied niche edge, Levy weighs it
    with W_hold (h_e = W_hold * occupants) and each organ niche is restabilized exactly: all 1024 charge configurations of its
    10 flippable nodes are scored with E = sum J_e F_e - sum h_e F_e; minimum, ties -> covers every occupied edge -> fewest flips
    -> lowest index (identical rule to inverse_loop.DeltaReconciler.restabilize). Delta check: whole occupancy == sum of the K=4
    parts every month; NaCl inversion symmetry checked every 12 months.
  * Initial weave: 'rim' = each niche starts in the rim-weave colouring (all 8 rim edges frustrated, least total frustration,
    closest to the native colouring; inverse_loop.apply_static_weave), or 'native' (BFS 2-colouring from Genesis).
  * Oasis gate: base valuation_threshold set to 0.65 in the tank and the shock multiplier on it pinned at 1 (gate enforced);
    the native rest bump stays (as in the inverse main S* arm).
Not ported (no counterpart in the eco engine): hop rule, niche repair/AdaptOrDie re-seating (the inverse showed S* holds with them on).
"""
import os, json, math
import numpy as np
import eco, ledger, wall, fixsyntax as FX
import weave_solver as WS
from oro_mesh import build_system_mesh
from eco import NO, DORM, ORG, Uv
HERE = os.path.dirname(os.path.abspath(__file__))
SSTAR_EVENTS = []

def load_sstar(path=os.path.join(HERE, "..", "params", "sstar.json5"), events=None):
    ev = SSTAR_EVENTS if events is None else events
    txt = open(path).read()
    try: d = json.loads(txt)
    except json.JSONDecodeError: ev.append(dict(kind="fixSyntax", rule="strict JSON parse failed -> text repair", path=os.path.basename(path))); d = json.loads(FX.repair_text(txt, ev, os.path.basename(path)))
    return validate(d, ev)

DEFAULTS = dict(hold_ratio=9.0, J=0.999, loop_start=1, initial_weave="rim", valuation_threshold=0.65, bowl_depth=0.5)
def validate(d, ev, where="sstar"):
    out = {}
    for k, dflt in DEFAULTS.items():
        v = d.get(k, dflt)
        if k == "initial_weave":
            if v not in ("rim", "native"): ev.append(dict(kind="fixSyntax", rule="unknown weave -> labelled default 'rim'", path=f"{where}.{k}", before=str(v), after="rim")); v = "rim"
            out[k] = v; continue
        if isinstance(v, str):
            try: v = float(v); ev.append(dict(kind="fixSyntax", rule="numeric string -> number", path=f"{where}.{k}"))
            except ValueError: ev.append(dict(kind="fixSyntax", rule="invalid -> labelled default", path=f"{where}.{k}", before=v, after=dflt)); v = dflt
        if not (isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) and v >= 0):
            ev.append(dict(kind="fixSyntax", rule="invalid/negative/non-finite -> labelled default", path=f"{where}.{k}", before=str(v), after=dflt)); v = dflt
        out[k] = float(v)
    out["loop_start"] = int(round(out["loop_start"]))
    mv = d.get("mesh", True)
    if not isinstance(mv, bool): ev.append(dict(kind="fixSyntax", rule="mesh flag not boolean -> labelled default true", path=f"{where}.mesh", before=str(mv), after=True)); mv = True
    out["mesh"] = mv
    # redstone torch on the probability-scale edits (gate threshold, landing probability)
    fixed, corr, errs = FX.US4.torch(dict(valuation_threshold=out["valuation_threshold"], bowl_depth=out["bowl_depth"], restore_bonus=out["bowl_depth"]), context=f"{where} validation", log_path=False)
    if corr: ev.append(dict(kind="torch", rule="sstar probability clamped", path=where, n_corr=len(corr), corr=[(c["path"], c["before"], c["after"]) for c in corr]))
    out["valuation_threshold"] = float(fixed["valuation_threshold"]); out["bowl_depth"] = float(min(1.0, max(0.0, fixed["restore_bonus"])))
    if out["bowl_depth"] != float(d.get("bowl_depth", out["bowl_depth"])) and not corr: pass
    return out
BASE_SSTAR = load_sstar()

# ---------------- mesh (built once; per-tank state is one configuration integer per organ niche)
MESH, META = build_system_mesh(ORG); MESH.apply_levy()
NE = len(MESH.edges)
NICHE = []
EDGE_ORG = np.full(NE, -1, np.int64); EDGE_LOC = np.full(NE, -1, np.int64)
for _o in range(NO):
    flip, loc, occ_ok, land = WS.organ_niche(MESH, META, _o)
    F, ch, native = WS.config_table(MESH, flip, loc)
    tot = F.sum(1)
    hoopj = [loc.index(i) for i in META["hoop_idx"][_o]]
    ok = np.nonzero(F[:, hoopj].all(1))[0]
    ham = np.array([bin(int(c) ^ int(native)).count("1") for c in ok])
    rim = int(ok[np.lexsort((ok, ham, tot[ok]))[0]])
    J = np.array([MESH.edges[i].weight for i in loc], float)
    fi = {v: q for q, v in enumerate(flip)}
    ends = [((fi.get(MESH.edges[i].node_a, -1), MESH.charge[MESH.edges[i].node_a]), (fi.get(MESH.edges[i].node_b, -1), MESH.charge[MESH.edges[i].node_b])) for i in loc]
    NICHE.append(dict(flip=flip, loc=np.array(loc), F=F.astype(float), Fb=F.astype(bool), J=J, native=int(native), rim=rim, ch=ch, ends=ends,
                      spoke=list(META["spoke_idx"][_o]), hoop=list(META["hoop_idx"][_o]), occ_ok=list(occ_ok)))
    for j, i in enumerate(loc):
        if i in occ_ok: EDGE_ORG[i] = _o; EDGE_LOC[i] = j
POP = np.array([bin(i).count("1") for i in range(1024)], np.int64)

def _odd_edges():
    import networkx as nx
    odd = np.zeros(NE, bool)
    for i, e in enumerate(MESH.edges):
        if e.organ is None: continue
        H = nx.Graph()
        for j, f in enumerate(MESH.edges):
            if j == i: continue
            H.add_edge((f.node_a, 0), (f.node_b, 1)); H.add_edge((f.node_a, 1), (f.node_b, 0))
        odd[i] = H.has_node((e.node_a, 0)) and H.has_node((e.node_b, 0)) and nx.has_path(H, (e.node_a, 0), (e.node_b, 0))
    return odd
ODD = _odd_edges()

class SStarTank(ledger.LedgerTank):
    """LedgerTank (ledger recorded, coupling OFF => wall-tank behaviour) + optional S* layer."""
    def __init__(self, R, lineages, k, sstar=None):
        super().__init__(R, lineages, k, coupling_on=False)
        self.ss = sstar; self.edge = np.full(len(self.a["st"]), -1, np.int64)
        if sstar is None: return
        self.W_hold = sstar["hold_ratio"] * sstar["J"]; self.loop_start = sstar["loop_start"]; self.bowl = sstar["bowl_depth"]
        self.cfg = np.array([N["rim"] if sstar["initial_weave"] == "rim" else N["native"] for N in NICHE], np.int64)
        self.R["salience"] = dict(self.R["salience"]); self.vt_before = self.R["salience"]["valuation_threshold"]
        self.R["salience"]["valuation_threshold"] = sstar["valuation_threshold"]
        self.st_calls = 0; self.st_flips = 0; self.breach_before = 0; self.breach_after = 0; self.hold_levy = 0.0; self.hold_entries = 0
        self.col_tests = 0; self.col_open = 0; self.col_blocked = 0; self.delta_bad = 0; self.inv_bad = 0; self.seated = 0; self.chron = 0
        T = self.months; self.ss_ser = np.zeros((T, 4), np.int32)   # occupied edges, occupied frustrated, occupied locked, frustrated niche edges
    def add_cells(self, j, ids, m, epi=None, fit=None, pos=None):
        n0 = len(self.a["st"]); super().add_cells(j, ids, m, epi=epi, fit=fit, pos=pos)
        n1 = len(self.a["st"])
        if n1 > n0: self.edge = np.concatenate([self.edge, np.full(n1 - n0, -1, np.int64)])
    # ---- frustrated flag of a global edge index under the current colouring
    def _frust(self, e):
        out = np.zeros(len(e), bool); v = e >= 0
        if v.any():
            o = EDGE_ORG[e[v]]; j = EDGE_LOC[e[v]]
            out[v] = np.array([NICHE[oo]["Fb"][self.cfg[oo], jj] for oo, jj in zip(o, j)], bool)
        return out
    def wall_update(self, m):
        super().wall_update(m)
        if self.ss is not None: self.par_mult["valuation_threshold"] = 1.0   # Oasis gate enforced: shocks cannot move it
    def _crowd(self, idx, ctx):
        base = super()._crowd(idx, ctx)
        if self.ss is None or not self.ss["mesh"] or len(idx) == 0: return base
        fr = self._frust(self.edge[idx])
        self.col_tests += len(idx); self.col_blocked += int(fr.sum()); self.col_open += int((~fr).sum())
        return np.where(fr, np.inf, base)
    def apply(self, Ds, m):
        r = super().apply(Ds, m)
        if self.ss is None or not self.ss["mesh"]: return r
        a = self.a; st = a["st"]
        self.edge[st != DORM] = -1                                          # left the niche (cleared, colonized, sponge, lost)
        new = np.nonzero((st == DORM) & (self.edge < 0))[0]
        if len(new):
            ub = Uv(a["seed"][new], a["id"][new], m, 80); up = Uv(a["seed"][new], a["id"][new], m, 81)
            for q, i in enumerate(new):
                N = NICHE[int(a["org"][i])]; pool = N["spoke"] if ub[q] < self.bowl else N["hoop"]
                self.edge[i] = pool[int(up[q] * len(pool)) % len(pool)]
            self.seated += len(new)
        self.reconcile_mesh(m)
        return r
    def occupancy(self):
        dm = (self.a["st"] == DORM) & (self.edge >= 0)
        whole = np.bincount(self.edge[dm], minlength=NE)
        parts = [np.bincount(self.edge[dm & (self.a["part"] == p)], minlength=NE) for p in range(4)]
        return whole, parts
    def reconcile_mesh(self, m):
        """Real reconcile(): delta check + (from loop_start) Levy-weighted exact restabilization of every occupied niche."""
        occ, parts = self.occupancy()
        if int(occ.sum()) != int(sum(p.sum() for p in parts)) or not np.array_equal(occ, sum(parts)): self.delta_bad += 1
        if m >= self.loop_start:
            self.st_calls += 1
            for o in range(NO):
                N = NICHE[o]; occ_l = occ[N["loc"]]
                if occ_l.sum() == 0: continue
                cur = int(self.cfg[o]); om = occ_l > 0
                self.breach_before += int((om & ~N["Fb"][cur]).sum())
                self.chron += 1; h = self.W_hold * occ_l; self.hold_levy += float(h.sum()); self.hold_entries += int(om.sum())   # Dictator -> Levy
                E = N["F"] @ N["J"] - N["F"] @ h
                tol = 1e-9 * max(1.0, float(np.abs(E).max())); cand = np.nonzero(E <= E.min() + tol)[0]
                covers = N["Fb"][cand][:, om].all(1)
                ham = POP[cand ^ cur]
                c = int(cand[np.lexsort((cand, ham, ~covers))[0]])
                if c != cur: self.st_flips += int(POP[c ^ cur]); self.cfg[o] = c
        # monthly series and post-restabilization breach count
        t = m - 1; tot_occ = tot_fr = tot_lk = nfr = 0
        for o in range(NO):
            N = NICHE[o]; occ_l = occ[N["loc"]]; om = occ_l > 0; Fb = N["Fb"][int(self.cfg[o])]
            tot_occ += int(om.sum()); tot_fr += int((om & Fb).sum()); tot_lk += int((om & ~Fb).sum()); nfr += int(Fb.sum())
        if m >= self.loop_start: self.breach_after += tot_lk
        self.ss_ser[t] = (tot_occ, tot_fr, tot_lk, nfr)
        if m % 12 == 0:
            # NaCl inversion check, computed from the charges: recompute every local edge status from the end charges of the current
            # colouring, then flip EVERY charge (niche nodes and the fixed ring/Genesis) and recompute; both must equal the table.
            for o in range(NO):
                N = NICHE[o]; c = int(self.cfg[o]); q = N["ch"][c]
                for sgn in (1, -1):
                    st_ = np.array([(sgn * (q[a_] if a_ >= 0 else ca)) * (sgn * (q[b_] if b_ >= 0 else cb)) > 0 for (a_, ca), (b_, cb) in N["ends"]])
                    if not np.array_equal(st_, N["Fb"][c]): self.inv_bad += 1
    def sstar_summary(self):
        if self.ss is None: return {}
        if not self.ss["mesh"]: return dict(ss_vt=float(self.R["salience"]["valuation_threshold"]), ss_vt_sampled=float(self.vt_before))
        dm = (self.a["st"] == DORM) & (self.edge >= 0); occ = np.bincount(self.edge[dm], minlength=NE); om = occ > 0
        fr = np.zeros(NE, bool)
        for o in range(NO):
            N = NICHE[o]; fr[N["loc"]] = N["Fb"][int(self.cfg[o])]
        s = self.ss_ser
        return dict(ss_restab_calls=self.st_calls, ss_node_flips=self.st_flips, ss_breach_before=self.breach_before, ss_breach_after=self.breach_after,
                    ss_hold_levy=self.hold_levy, ss_hold_entries=self.hold_entries, ss_col_tests=self.col_tests, ss_col_open=self.col_open,
                    ss_col_blocked=self.col_blocked, ss_delta_bad=self.delta_bad, ss_inv_bad=self.inv_bad, ss_seated=self.seated,
                    ss_occ_edges_end=int(om.sum()), ss_occ_frust_end=int((om & fr).sum()), ss_occ_odd_frust_end=int((om & fr & ODD).sum()),
                    ss_occ_cells_end=int(occ.sum()), ss_occ_cells_frust_end=int(occ[fr].sum()), ss_frust_niche_edges_end=int(fr[EDGE_ORG >= 0].sum()),
                    ss_occ_locked_monthmax=int(s[:, 2].max()), ss_vt=float(self.R["salience"]["valuation_threshold"]), ss_vt_sampled=float(self.vt_before),
                    ss_cfg_end="|".join(str(int(c)) for c in self.cfg), ss_occ_by_kind_end=self._by_kind(occ))
    def _by_kind(self, occ):
        k = {"spoke": 0, "hoop": 0, "organ_hub": 0}
        for i in np.nonzero(occ)[0]: k[MESH.edges[i].kind] = k.get(MESH.edges[i].kind, 0) + int(occ[i])
        return "|".join(f"{a}:{b}" for a, b in k.items())

def run(P, lineages, k, arm, design_mode="none", sstar=None, design_override=None, record=False):
    H = {}
    class _T(SStarTank):
        def __init__(self, R, lin, kk): super().__init__(R, lin, kk, sstar=sstar); H["T"] = self
    r = wall.run_wall_tank(P, lineages, k, arm, design_mode, tank_cls=_T, design_override=design_override, record=record)
    T = H["T"]; r["ledger"] = T.ledger_stats(); r["sstar"] = T.sstar_summary()
    if sstar is not None and sstar["mesh"]: r["ss_ser"] = T.ss_ser.copy()
    return r
