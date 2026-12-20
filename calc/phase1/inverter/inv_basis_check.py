"""Inverter finalists under different comparison bases, and T_j at 150 kW vs inverter flow (user questions 2026-11-25, O15/O16).

Inputs: results/phase1/inverter/cfd_module.json (module CFD, AC-110 at 65 C, 6 x 113.4 W = 100 kW), results/phase1/total_design_deprecated/phase2_loop.json.
  theta_j = T_Cu,max - 65 + 3.63 K (die + Ag sinter, as calc/phase1/total_design_deprecated/phase2_loop.py), at 100 kW.
Bases (log-log interpolation along each flow sweep 1.67/3.33/6.67 L/min per module; '*' = extrapolated):
  equal flow 3.33 L/min/module (= DOE 10 L/min inverter cap; all designs stay under the 13.8 kPa DOE dp limit there),
  equal core dp 3 kPa (matrix basis of D59) and 10 kPa (= DOE 13.8 kPa minus the 3.8 kPa manifold reserve),
  equal hydraulic power 0.3 W per module; plus the inverter flow each basis implies (3 modules);
  common core dp and equal hydraulic power at jetc's own values at the DOE cap (same mesh; review 1220 B1, the levels
  at which every design stays within 10 L/min).
150 kW in the integrated loop (case p150 of calc/phase1/total_design_deprecated/phase2_loop.py): T_j = 65 + theta_j(Q) (150/100)^S_Q + dTj/dTin (T_in - 65),
  S_Q and dTj/dTin from the A + E FD sensitivity (as in phase2_loop, [O6]); T_in = 30 C + Q_batt,cont / C(flow) + storage rise.
  ASSUMED for a 5-min 'turbo' at 150 kW: battery heat 7.21 kW, of which (7.21 - 0.97) kW is stored in the 704.3 kJ/K pack
  (+2.7 K in 300 s, outlet follows the cells); C at 10 L/min from the loop result (Q_batt / battery rise).
Inverter module thermal time constant: Cu 30 x 34 x 3 mm + 4 mm lattice at an ASSUMED solid fraction 0.35, R from theta_j.
Output: results/phase1/inverter/inv_basis_check.json
(sizing_point: T_j and margin to 150 C at the Phase 2 sizing point, loop_model.json best/peak_40, by R_th = theta/113.4 W, report Table 12.)
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import math
import os

ROOT = projpaths.ROOT
R = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter", "cfd_module.json")))["runs"]
L = json.load(open(os.path.join(ROOT, "results", "phase1", "total_design_deprecated", "phase2_loop.json")))
S_Q, SLOPE, DJ = 0.97, L["assumptions"]["dTj_dTin"], 3.63
DESIGNS = [("par", ""), ("jetc", ""), ("pins", ""), ("jetc", "_c24"), ("pins", "_c24")]


def sweep(f, suf):
    out = []
    for q in (1.67, 3.33, 6.67):
        k = f"mod_{f}_q{q}{suf}"
        if k in R:
            out.append(dict(q=q, th=R[k]["T_max_C"] - 65 + DJ, dp=R[k]["dp_kPa"], ph=R[k]["P_hyd_W"]))
    return out


def at(pts, x, xk, yk):
    pts = sorted(pts, key=lambda p: p[xk])
    i = 0
    while i < len(pts) - 2 and x > pts[i + 1][xk]:
        i += 1
    a, b = pts[i], pts[i + 1]
    s = math.log(b[yk] / a[yk]) / math.log(b[xk] / a[xk])
    return a[yk] * (x / a[xk]) ** s, not (pts[0][xk] <= x <= pts[-1][xk])


C10 = L["best"]["peak_40"]["Q_batt"] / (L["best"]["peak_40"]["T_inv_in"] - 30.0)       # W/K at 10 L/min
Q_CONT, Q_150 = L["best"]["p150_40"]["Q_batt"], L["sens"]["p150_batt_pulse"]["Q_batt"]
STORE = (Q_150 - Q_CONT) * 300 / 704.3e3                                              # K in 5 min (SB 2.0 pack)
res = dict(bases={}, p150={}, notes={})
for f, s in DESIGNS:
    p, name = sweep(f, s), f + s
    b = {}
    b["eqQ_3.33"] = dict(theta=at(p, 3.33, "q", "th")[0], dp=at(p, 3.33, "q", "dp")[0], inv_lpm=10.0, extrap=False)
    for dp in (1.0, 3.0, 10.0):
        th, ex = at(p, dp, "dp", "th")
        b[f"eqdp_{dp:g}"] = dict(theta=th, inv_lpm=3 * at(p, dp, "dp", "q")[0], extrap=ex)
    th, ex = at(p, 0.3, "ph", "th")
    b["eqPhyd_0.3W"] = dict(theta=th, inv_lpm=3 * at(p, 0.3, "ph", "q")[0], extrap=ex)
    j = {k: at(sweep("jetc", s), 3.33, "q", k)[0] for k in ("dp", "ph")}                  # jetc at the DOE cap, same mesh
    th, ex = at(p, j["dp"], "dp", "th")
    b["eqdp_jetc_cap"] = dict(theta=th, level=j["dp"], inv_lpm=3 * at(p, j["dp"], "dp", "q")[0], extrap=ex)
    th, ex = at(p, j["ph"], "ph", "th")
    b["eqPhyd_jetc_cap"] = dict(theta=th, level=j["ph"], inv_lpm=3 * at(p, j["ph"], "ph", "q")[0], extrap=ex)
    res["bases"][name] = b
    rows = {}
    for V in (10, 15, 20, 30):
        th, ex = at(p, V / 3, "q", "th")
        T_in = 30 + Q_CONT / (C10 * V / 10)
        for mode, add in (("p150", 0.0), ("turbo5min", STORE)):
            rows[f"{mode}_{V}"] = dict(Tj=65 + th * 1.5 ** S_Q + SLOPE * (T_in + add - 65), dp_core=at(p, V / 3, "q", "dp")[0],
                                       T_in=T_in + add, extrap=ex)
    res["p150"][name] = rows
m = 8960 * 30e-3 * 34e-3 * (3e-3 + 0.35 * 4e-3)
Rth = (L["assumptions"]["Tj_F2_65"] - 65) / (6 * 113.4)
res["notes"] = dict(C10_W_per_K=C10, storage_rise_K=STORE, module_Cth_J_per_K=m * 385, module_R_K_per_W=Rth, tau_s=m * 385 * Rth,
                    DOE_peak="peak power for 30 s (DOE EDTT 2024)")
LM = json.load(open(projpaths.res("loop_model.json")))["best"]["peak_40"]                   # Phase 2 sizing point, 100 kW / 40 C
Q_DIE = LM["Q_inv"] / 18                                                                # W per die (6 modules x 3 dies)
res["sizing_point"] = {n: dict(T_in=LM["T_inv_in"], Q_die=Q_DIE, Tj=LM["T_inv_in"] + b["eqQ_3.33"]["theta"] / 113.4 * Q_DIE,
                               margin_150=150 - LM["T_inv_in"] - b["eqQ_3.33"]["theta"] / 113.4 * Q_DIE)
                       for n, b in res["bases"].items()}                                # R_th = theta / 113.4 W per die at 3.33 L/min
json.dump(res, open(os.path.join(ROOT, "results", "phase1", "inverter", "inv_basis_check.json"), "w"), indent=1)

print("theta_j at 100 kW [K] (inverter flow L/min); * extrapolated")
for name, b in res["bases"].items():
    print(f"{name:9s} " + "  ".join(f"{k}: {v['theta']:5.1f}{'*' if v['extrap'] else ' '}({v['inv_lpm']:4.1f})" for k, v in b.items()))
print("\nT_j at 150 kW [C] (core dp kPa): p150 = battery continuous; turbo5min = + stored battery heat")
for name, rows in res["p150"].items():
    print(f"{name:9s} " + "  ".join(f"{k}: {v['Tj']:5.1f}{'*' if v['extrap'] else ' '}({v['dp_core']:4.1f})" for k, v in rows.items()))
print(f"\nmodule tau ~ {res['notes']['tau_s']:.1f} s; turbo storage +{STORE:.2f} K")
