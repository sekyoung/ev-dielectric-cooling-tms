"""Cost and manufacturing comparison of the two battery manifold candidates, and the final decision matrix (2026-11-21).

D1 = 4 x 45, Z rows / U pack, main header A 30 mm (chosen by endurance);  D2 = 4 x 45, Z rows / Z pack, A 25 mm (minimum
header volume). Row headers (15 mm), slots (1.5 x 1.0 mm), tees and rows are identical; they differ only in the main
headers and in where the pack outlet is.
Cost proxies (no supplier prices; ASSUMED where marked):
  * coolant inventory = header volume (calc/phase1/battery/batt_manifold.py) + extra external pipe. ASSUMED: the loop connects at the
    pack's inlet end; a U pack has inlet and outlet there, a Z pack's outlet is at the far corner, so it needs an extra
    return line across the rows, N_r x 0.20 m = 0.8 m of the loop's 16 mm ID pipe (calc/phase1/total_design_deprecated/phase2_loop.py), plus one hose
    and two connections.
  * aluminium in the main headers: square tube, wall 1.5 mm (ASSUMED, 6063 extrusion), length 2 x N_r x 0.20 m.
Manufacturing:
  * yield = share of builds whose worst gap meets the uniformity constraint (f_min >= 0.898) under build tolerances only:
    gap +-0.2 mm and slot width AND length +-tol each (uniform, independent per gap; nominal model coefficients),
    scanned over tol = 0.01-0.05 mm. Criterion: the slot tolerance at which the yield is still 95 % (interpolated);
    a looser allowable tolerance = cheaper slot manufacture. (At +-0.05 mm on both sides the yield is only a few %:
    the slot area then varies by up to +-8 %, and the slot sets the gap flow.)
  * assembly: ports on one end (U) vs opposite corners (Z, extra line); part count otherwise equal. Scored 1.0 / 0.7
    (ASSUMED).
Endurance: random slot deposit at which the median worst gap reaches 0.898, from results/phase1/battery/batt_manifold_ageing.json
(linear between new and the 0.05 mm level).
Decision matrix: ratio scores (best = 1, other = worst/best or value/best), weights ASSUMED, each weight x0.5 and x1.5.
Output: results/phase1/battery/batt_manifold_costmfg.json.  Run: .venv/bin/python calc/phase1/battery/batt_manifold_costmfg.py [N=100]
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import math
import os
import sys

import numpy as np

import batt_manifold as M

ROOT = projpaths.ROOT
N = int(sys.argv[1]) if len(sys.argv) > 1 else 100
F_REQ = M.RISE / (M.RISE + 0.5)
B0, S0, RHO_AL, T_WALL, D_PIPE = 1.5e-3, 1.0e-3, 2700.0, 1.5e-3, 16e-3
DES = {"D1": dict(Nr=4, n=45, a=15e-3, A=30e-3, rk="Z", pk="U"), "D2": dict(Nr=4, n=45, a=15e-3, A=25e-3, rk="Z", pk="Z")}


def solve(d, g, b, s):
    Q0 = M.Q_TOT / d["Nr"]
    curves = [M.row_curve(d["n"], d["a"], d["rk"], (b[j], s[j]), Q0, g=g[j], b=b[j])[0] for j in range(d["Nr"])]
    Qr, dp, _ = M.pack(d["Nr"], d["n"], d["a"], d["A"], d["rk"], d["pk"], (B0, S0), curves=curves)
    qm = M.Q_TOT / (d["Nr"] * d["n"])
    f = np.array([M.row(Qr[j], d["n"], d["a"], d["rk"], (b[j], s[j]), g=g[j], b=b[j])[0] / qm for j in range(d["Nr"])])
    return f, dp


age = json.load(open(os.path.join(ROOT, "results", "phase1", "battery", "batt_manifold_ageing.json")))
man = {(x["row"], x["pack"], x["A_mm"]): x for x in json.load(open(os.path.join(ROOT, "results", "phase1", "battery", "batt_manifold.json")))["designs"]
       if x["Nr"] == 4 and x["a_mm"] == 15 and x["slot_mm"] == [1.5, 1.0]}
out = {}
for k, d in DES.items():
    nom = man[(d["rk"], d["pk"], round(d["A"] * 1e3))]
    L_main = 2 * d["Nr"] * M.PITCH_R
    extra_L = d["Nr"] * M.PITCH_R if d["pk"] == "Z" else 0.0
    V_pipe = extra_L * math.pi / 4 * D_PIPE ** 2 * 1e3
    V_tot = nom["header_L"] + V_pipe
    m_al = RHO_AL * L_main * ((d["A"] + 2 * T_WALL) ** 2 - d["A"] ** 2)
    TOLS = (0.01, 0.02, 0.03, 0.04, 0.05)
    yl, p5 = [], []
    for tol in TOLS:
        rng = np.random.default_rng(21)
        fm = []
        for _ in range(N):
            sh = (d["Nr"], d["n"])
            f, _ = solve(d, M.G0 + rng.uniform(-0.2e-3, 0.2e-3, sh), B0 + rng.uniform(-tol, tol, sh) * 1e-3,
                         S0 + rng.uniform(-tol, tol, sh) * 1e-3)
            fm.append(f.min())
        fm = np.array(fm)
        yl.append(float(np.mean(fm >= F_REQ))); p5.append(float(np.percentile(fm, 5)))
    tol95 = TOLS[0] if yl[0] < 0.95 else next((TOLS[i - 1] + (TOLS[i] - TOLS[i - 1]) * (yl[i - 1] - 0.95) / (yl[i - 1] - yl[i])
                                                for i in range(1, len(TOLS)) if yl[i] < 0.95), TOLS[-1])
    name = {"D1": "D1 Z/U A30", "D2": "D2 Z/Z A25"}[k]
    f_new, f_05 = age["V"][name]["1.0"]["f_min"], age["F"][name]["0.05"]["f_min_p50"]
    d_allow = 0.05 * (f_new - F_REQ) / (f_new - f_05)
    out[k] = dict(f_min=nom["f_min"], f_wc=nom["f_worst_tol"], dp=nom["dp"], V_headers_L=nom["header_L"],
                  extra_pipe_m=extra_L, V_pipe_L=V_pipe, V_total_L=V_tot, coolant_kg=V_tot * M.RHO / 1e3,
                  al_main_kg=m_al, tol_scan_mm=list(TOLS), yield_scan=yl, f_min_p5_scan=p5, tol95_mm=tol95,
                  deposit_allow_mm=d_allow,
                  assembly=1.0 if d["pk"] == "U" else 0.7)

# decision matrix: (criterion, weight, key, higher_is_better)
CRIT = [("uniformity, new (f_min)", 0.15, "f_min", True),
        ("endurance (allowed slot deposit)", 0.25, "deposit_allow_mm", True),
        ("battery dp / pump power", 0.10, "dp", False),
        ("cost: coolant inventory", 0.10, "V_total_L", False),
        ("cost: main-header aluminium (extra Z hose counted under assembly)", 0.10, "al_main_kg", False),
        ("manufacturing: slot tolerance at 95 % yield", 0.15, "tol95_mm", True),
        ("assembly (ports, parts)", 0.15, "assembly", True)]


def scores(w):
    tot = {k: 0.0 for k in out}
    sw = sum(w)
    for (c, _, key, hib), wi in zip(CRIT, w):
        vals = {k: out[k][key] for k in out}
        best = max(vals.values()) if hib else min(vals.values())
        for k in out:
            sc = vals[k] / best if hib else best / vals[k]
            tot[k] += wi / sw * sc
    return tot


W0 = [c[1] for c in CRIT]
S = scores(W0)
sens = []
for i in range(len(W0)):
    for fac in (0.5, 1.5):
        w = list(W0); w[i] *= fac
        sc = scores(w)
        sens.append(dict(criterion=CRIT[i][0], factor=fac, winner=max(sc, key=sc.get), margin=abs(sc["D1"] - sc["D2"])))
res = dict(designs=out, criteria=[dict(name=c[0], weight=c[1], key=c[2], higher_is_better=c[3]) for c in CRIT],
           score=S, winner=max(S, key=S.get), sensitivity=sens,
           winner_kept=sum(x["winner"] == max(S, key=S.get) for x in sens) / len(sens))
json.dump(res, open(os.path.join(ROOT, "results", "phase1", "battery", "batt_manifold_costmfg.json"), "w"), indent=1)
for k, v in out.items():
    print(k, {kk: (round(vv, 4) if isinstance(vv, float) else vv) for kk, vv in v.items()})
print("score", {k: round(v, 3) for k, v in S.items()}, "winner", res["winner"], "kept", res["winner_kept"])
for x in sens:
    print(x)
