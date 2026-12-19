"""Phase 1.5b: where does the vapour sit in the A cold plate, and a two-phase cold plate that keeps it off the dies.
User question (2026-11-08): with R1336mzz the pressure problem is solved, but does the existing cold plate leave vapour
where it matters most? If so, design one; compare with the Phase 1 pick (A + Cu) and A without live copper (DBC), for
a couple of usable two-phase fluids; plot T_j,max, the heat sink, and a weighted decision matrix.

Options (two-phase options use the DBC package: no live copper in a boiling fluid, per the user):
  P1    A on ceramic-free 3 mm Cu, AC-110 single phase (Phase 1 pick)
  A1    A on DBC, AC-110 single phase (Phase 1 reference)
  A2-Z  A cold plate as built on DBC, boiling R-1336mzz(Z) at 63.8 C (DOE pressure limit)
  A2-N  same, boiling Novec 649 (FK-5-1-12) at 65 C (1.71 bar)
  M2-Z  NEW manifold two-phase cold plate on DBC: inlet slot over each die column centre (x = 7, 23 mm), outlet slots
        at x = 0, 15, 30 mm, 12 parallel paths of ~7.5 mm, d = 2 mm pins (S_T 3, H 6 mm); R-1336mzz(Z)
  M2-N  same with Novec 649
Gates as in Phase 1: T_j <= 175 C, DOE inlet pressure, CHF margin >= 1 on the mean wetted flux. The Zuber margin at the
peak-flux point is reported, not gated: it is < 1 for every two-phase option (pool CHF, conservative for forced flow).
Two-phase physics = Phase 1 D model (model.evaluate_D: Cooper, Zuber pool CHF, fin efficiency), exit quality 0.3 for every
path, saturated inlet. M2 dp: inlet slot (liquid) + homogeneous pin bank over 7.5 mm + acceleration + outlet slot
(mixture). Local analysis: heat flux into the coolant q(x, y) from the 3-D FD solve, local quality by an energy balance
along each flow path, homogeneous void fraction, and the Zuber margin at the peak-flux point (q_wet = q_base h/h_b).
Novec 649 properties: CoolProp 8.0 EOS (checked against the 3M datasheet: p_sat(25 C) 0.404 bar, h_fg 87.9 vs 88 kJ/kg);
transport from the 3M datasheet (refs/datasheets/3M_Novec649_TDS_de.pdf): sigma 10.8 mN/m at 25 C scaled as
(T_c - T)^1.26; nu 1.28/0.56/0.39 mm^2/s at -40/0/25 C -> Andrade fit of mu = nu rho; mu_v 12 uPa s assumed (dp only).
Writes results/phase1/inverter_deprecated/phase15_twophase.json. Run: .venv/bin/python calc/phase1/inverter_deprecated/phase15_twophase.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import math
import os
import random
import numpy as np
import CoolProp.CoolProp as CP
import model as M
import stack
import fd_conduction as FD
import correlations as co
from phase15_r1336 import transport_Z, tsat_at, P_DOE

ROOT = projpaths.ROOT
Z, N = "R1336mzz(Z)", "Novec649"
Q, A_DIE = M.BASIS["Q_die"], M.A_DIE
_NU = [(-40, 1.28), (0, 0.56), (25, 0.39)]
_pts = [(1 / (t + 273.15), math.log(nu * 1e-6 * CP.PropsSI("D", "T", t + 273.15, "Q", 0, N))) for t, nu in _NU]
_BN, _AN = np.polyfit([p[0] for p in _pts], [p[1] for p in _pts], 1)


def transport_N(T_C):
    T, Tc = T_C + 273.15, CP.PropsSI("Tcrit", N)
    return dict(mu_l=math.exp(_AN + _BN / T), mu_v=12e-6, sigma=10.8e-3 * ((Tc - T) / (Tc - 298.15)) ** 1.26)


FLUIDS = {Z: dict(label="R-1336mzz(Z)", T=min(65.0, tsat_at(Z, P_DOE)), tr=transport_Z),
          N: dict(label="Novec 649", T=min(65.0, tsat_at(N, P_DOE)), tr=transport_N)}
p1g = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase1.json")))["best"]["A"]["g_mm"]
G_A = dict(d=p1g["d"] * 1e-3, ST=p1g["ST"] * 1e-3, SL=p1g["SL"] * 1e-3, Hf=p1g["Hf"] * 1e-3, x_out=0.3)
G_M = dict(d=2e-3, ST=3e-3, SL=3e-3 * math.sqrt(3) / 2, Hf=6e-3, x_out=0.3)
SLOTS_X, OUTLETS_X = (7.0, 23.0), (0.0, 15.0, 30.0)          # die-column centres from fd_conduction.DIES_X
BANDS = [(0, 34 / 3), (34 / 3, 68 / 3), (68 / 3, 34)]          # three die rows / lanes across the module


def sat(fluid, Ts):
    T = Ts + 273.15
    return dict(p=CP.PropsSI("P", "T", T, "Q", 0, fluid), rl=CP.PropsSI("D", "T", T, "Q", 0, fluid),
                rv=CP.PropsSI("D", "T", T, "Q", 1, fluid),
                hfg=CP.PropsSI("H", "T", T, "Q", 1, fluid) - CP.PropsSI("H", "T", T, "Q", 0, fluid))


def manifold_dp(g, s, tr, Qvol):
    ws, CW, Lp, n_paths = 1e-3, M.CELL_W, 7.5e-3, 12
    x = g["x_out"]
    m_path = Qvol * s["rl"] / n_paths
    xm = x / 2
    rho_m = 1 / (xm / s["rv"] + (1 - xm) / s["rl"])
    mu_m = 1 / (xm / tr["mu_v"] + (1 - xm) / tr["mu_l"])
    pin = M.circ_pin(g["d"])
    V = (m_path / rho_m) / (g["Hf"] * CW)
    vmax = co.staggered_vmax(V, pin["w"], g["ST"], g["SL"])
    dp_pins = co.gaddis_gnielinski_dp(vmax, pin["Dh"], g["ST"], g["SL"], max(Lp / g["SL"], 1), rho_m, mu_m, mu_m)
    Gm = m_path / (g["Hf"] * CW * (g["ST"] - pin["w"]) / g["ST"])
    dp_acc = Gm ** 2 * ((x / s["rv"] + (1 - x) / s["rl"]) - 1 / s["rl"])
    rho_out = 1 / (x / s["rv"] + (1 - x) / s["rl"])
    v_in, v_out = (2 * m_path / s["rl"]) / (ws * CW), (2 * m_path / rho_out) / (ws * CW)
    return M.K_NOZ * s["rl"] * v_in ** 2 / 2 + dp_pins + dp_acc + M.K_OUT * rho_out * v_out ** 2 / 2


def local_quality(cp, fd, mdot, hfg):
    """Local vapour quality map from an energy balance along each flow path (A: lanes along +x; M: from each slot)."""
    q, xc, yc = fd["q_base"], fd["xc_mm"], fd["yc_mm"]
    dx, dy = (xc[1] - xc[0]) * 1e-3, (yc[1] - yc[0]) * 1e-3
    X = np.zeros_like(q)
    for y0, y1 in BANDS:
        jy = (yc > y0) & (yc < y1)
        heat = q[:, jy].sum(axis=1) * dy * dx                     # W per x-cell column of the band
        if cp == "A2":
            cum = np.cumsum(heat) - heat / 2
            X[:, jy] = (cum / (mdot / 3 / 1.0 * hfg))[:, None]
            continue
        m_path = mdot / 12
        for xs in SLOTS_X:
            left = max(o for o in OUTLETS_X if o < xs)
            right = min(o for o in OUTLETS_X if o > xs)
            iL = np.where((xc > left) & (xc < xs))[0][::-1]        # from slot towards left outlet
            iR = np.where((xc >= xs) & (xc < right))[0]
            for idx in (iL, iR):
                cum = np.cumsum(heat[idx]) - heat[idx] / 2
                X[np.ix_(idx, np.where(jy)[0])] = (cum / (m_path * hfg))[:, None]
    return X


def evaluate(cp, fluid):
    g = G_A if cp == "A2" else G_M
    Ts, tr = FLUIDS[fluid]["T"], FLUIDS[fluid]["tr"](FLUIDS[fluid]["T"])
    Rc, A_fp = M.conduction(stack.DBC_STACK)
    r = M.evaluate_D(g, M.BASIS, Rc, A_fp, 0.8e-3, fluid=fluid, Tsat=Ts, transport=tr)
    s = sat(fluid, Ts)
    Qvol = r["Qmod_lpm"] * M.LPM
    dp = manifold_dp(g, s, tr, Qvol) if cp == "M2" else r["dp"]
    fd = FD.solve(r["hb"], 0.5, 4)
    X = local_quality(cp, fd, Qvol * s["rl"], s["hfg"])
    q = fd["q_base"]
    i = np.unravel_index(np.argmax(q), q.shape)
    q_wet_peak = q[i] * r["info"]["h_tp"] / r["hb"]
    xp = float(X[i])
    void = (xp / s["rv"]) / (xp / s["rv"] + (1 - xp) / s["rl"])
    die = np.zeros_like(q, bool)
    for x0, x1 in FD.DIES_X:
        for y0, y1 in FD.DIES_Y:
            die |= np.outer((fd["xc_mm"] > x0) & (fd["xc_mm"] < x1), (fd["yc_mm"] > y0) & (fd["yc_mm"] < y1))
    per_die = []                                                   # peak-flux point of each die: flux and local quality
    for x0, x1 in FD.DIES_X:
        for y0, y1 in FD.DIES_Y:
            m = np.outer((fd["xc_mm"] > x0) & (fd["xc_mm"] < x1), (fd["yc_mm"] > y0) & (fd["yc_mm"] < y1))
            j = np.unravel_index(np.argmax(np.where(m, q, -1)), q.shape)
            per_die.append((float(X[j]), r["info"]["q_chf"] / (q[j] * r["info"]["h_tp"] / r["hb"])))
    xw = max(p[0] for p in per_die)
    void_w = (xw / s["rv"]) / (xw / s["rv"] + (1 - xw) / s["rl"])
    mid = (fd["yc_mm"] > BANDS[1][0]) & (fd["yc_mm"] < BANDS[1][1])
    out = dict(cp=cp, fluid=fluid, label=FLUIDS[fluid]["label"], Tsat=Ts, Psat_bar=s["p"] / 1e5,
               meets_DOE=s["p"] <= P_DOE + 1, g_mm={k: (v * 1e3 if k != "x_out" else v) for k, v in g.items()},
               h_tp=r["info"]["h_tp"], hb=r["hb"], q_chf=r["info"]["q_chf"], chf_margin_mean=r["info"]["chf_margin"],
               Qmod_lpm=r["Qmod_lpm"], dp=dp, Tj=Ts + Q * fd["R_fd"] * 1e-6 / A_DIE,
               spread=(fd["R_fd"] - fd["R_fd_min"]) * 1e-6 * Q / A_DIE, q_peak_base=float(q[i]), q_wet_peak=q_wet_peak,
               chf_margin_local=r["info"]["q_chf"] / q_wet_peak, x_at_peak=xp, void_at_peak=void,
               x_max_on_dies=float(X[die].max()), x_mean_on_dies=float(X[die].mean()),
               x_peak_worst_die=xw, void_peak_worst_die=void_w, chf_margin_local_min=min(p[1] for p in per_die),
               profile=dict(x_mm=fd["xc_mm"].tolist(), q_mean=(q[:, mid].mean(axis=1)).tolist(), x=X[:, mid].mean(axis=1).tolist()),
               xmap=X[::2, ::2].tolist(), energy_err=fd["energy_err"])
    print(f"{cp}-{FLUIDS[fluid]['label']:13s} Tsat {Ts:5.1f} p {out['Psat_bar']:.2f} bar  h_tp {out['h_tp']:6.0f}  Tj {out['Tj']:6.1f}"
          f"  spread {out['spread']:4.1f} K  dp {dp / 1e3:5.2f} kPa  {out['Qmod_lpm']:.2f} L/min  CHF mean {out['chf_margin_mean']:.2f}"
          f" local(min) {out['chf_margin_local_min']:.2f}  x@peak worst die {xw:.3f} (void {void_w:.2f})  x max on dies {out['x_max_on_dies']:.2f}", flush=True)
    return out


# ------------------------------------------------------------------ weighted decision (Phase 1 scales + boiling safety)
P1W = dict(Tjmax=0.25, uniformity=0.10, dp=0.10, clogging=0.15, manufacturing=0.15, insulation=0.10, cost=0.15)
W = {k: 0.85 * v for k, v in P1W.items()} | {"boiling": 0.15}
QUAL = {   # judgement, 1-5, same scales as Phase 1 (see report); two-phase loops lose on manufacturing and cost
    "P1": dict(clogging=2, manufacturing=4, insulation=3, cost=4),     # live Cu spreaders in AC-110
    "A1": dict(clogging=2, manufacturing=4, insulation=4, cost=4),
    "A2-Z": dict(clogging=2, manufacturing=2, insulation=3, cost=2),   # sealed low-pressure loop, polar fluid on DBC
    "A2-N": dict(clogging=2, manufacturing=2, insulation=4, cost=1.5), # fluid price, single supplier after 3M exit
    "M2-Z": dict(clogging=2, manufacturing=1, insulation=3, cost=1.5), # + manifold plate
    "M2-N": dict(clogging=2, manufacturing=1, insulation=4, cost=1)}


def lin(v, best, worst):
    return float(min(5, max(1, 1 + 4 * (worst - v) / (worst - best))))


def scores(o):
    s = dict(Tjmax=lin(o["Tj"], 125, 175), uniformity=lin(o["spread"], 0, 10), dp=lin(o["dp"], 0, 10e3))
    if o.get("x_at_peak") is None:
        s["boiling"] = 5.0
    else:
        # judgement scale: half from the Phase 1 CHF margin (mean wetted flux; 1.0 -> 0, >= 1.5 -> full), half from fresh
        # liquid at the hottest point (vapour quality at the peak-flux spot of the worst die; 0 -> full, >= 0.2 -> 0)
        s["boiling"] = (1 + 2 * min(1, max(0, (o["chf_margin_mean"] - 1) / 0.5))
                        + 2 * min(1, max(0, 1 - o["x_peak_worst_die"] / 0.2)))
    s.update(QUAL[o["key"]])
    gate = o["Tj"] <= 175 and o.get("meets_DOE", True) and o.get("chf_margin_mean", 9) >= 1   # Phase 1 gates
    return s, gate


def totals(opts, w):
    t = {}
    for o in opts:
        s, gate = scores(o)
        t[o["key"]] = sum(w[k] * s[k] for k in w) if gate else 0.0
    return t


if __name__ == "__main__":
    fdj = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase1_fd.json")))
    p1 = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase1.json")))["best"]["A"]
    cht = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "cht_check.json")))
    fd_cf = FD.solve(p1["hb"], 0.5, 4, layers=FD.ceramic_free_layers(3.0), split_gap=(14.0, 16.0))
    opts = [dict(key="P1", name="P1: A + Cu 3 mm, AC-110 (Phase 1 pick)", Tj=65 + fdj["A"]["fluid_K"] + Q * fd_cf["R_fd"] * 1e-6 / A_DIE,
                 Tj_cht=cht["Tj_cf3_corrected"], spread=(fd_cf["R_fd"] - fd_cf["R_fd_min"]) * 1e-6 * Q / A_DIE + p1["dT_dies"],
                 dp=p1["dp"], Qmod_lpm=p1["Qmod_lpm"], mode="1-phase"),
            dict(key="A1", name="A1: A on DBC, AC-110", Tj=fdj["A"]["Tj_fd"], spread=fdj["A"]["dT_dies_fd"], dp=p1["dp"],
                 Qmod_lpm=p1["Qmod_lpm"], mode="1-phase")]
    print(f"P1 Tj {opts[0]['Tj']:.1f} (CHT {opts[0]['Tj_cht']:.1f}) spread {opts[0]['spread']:.1f};  A1 Tj {opts[1]['Tj']:.1f}")
    for cp in ("A2", "M2"):
        for fl, tag in ((Z, "Z"), (N, "N")):
            o = evaluate(cp, fl)
            o.update(key=f"{cp}-{tag}", name=f"{cp}-{tag}: {'A cold plate' if cp == 'A2' else 'new manifold plate'}, {o['label']}",
                     mode="2-phase")
            opts.append(o)
    S = {o["key"]: scores(o)[0] for o in opts}
    gates = {o["key"]: scores(o)[1] for o in opts}
    base = totals(opts, W)
    scen = {"baseline (Phase 1 weights x0.85 + boiling 0.15)": W, "Phase 1 weights only": dict(P1W) | {"boiling": 0.0},
            "thermal-first": {k: (0.5 if k == "Tjmax" else 0.5 * v / (1 - W["Tjmax"])) for k, v in W.items()},
            "boiling-safety-first": {k: (0.3 if k == "boiling" else 0.7 * v / (1 - W["boiling"])) for k, v in W.items()}}
    scen_t = {n: totals(opts, w) for n, w in scen.items()}
    random.seed(1)
    wins = {o["key"]: 0 for o in opts}
    for _ in range(5000):
        r = [random.gammavariate(1, 1) for _ in W]
        w = {k: v / sum(r) for k, v in zip(W, r)}
        t = totals(opts, w)
        wins[max(t, key=t.get)] += 1
    print("baseline totals:", {k: round(v, 2) for k, v in base.items()})
    for n, t in scen_t.items():
        print(f"  {n}: winner {max(t, key=t.get)}", {k: round(v, 2) for k, v in t.items()})
    print("random-weight win share:", {k: f"{100 * v / 5000:.0f}%" for k, v in wins.items()})
    json.dump(dict(options=opts, scores=S, gates=gates, weights=W, totals=base, scenarios=scen_t,
                   win_share={k: v / 5000 for k, v in wins.items()}, fluids={k: dict(T=v["T"], label=v["label"],
                   transport=v["tr"](v["T"])) for k, v in FLUIDS.items()}, G_A=G_A, G_M=G_M),
              open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase15_twophase.json"), "w"), default=float)
