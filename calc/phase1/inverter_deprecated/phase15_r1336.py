"""Phase 1.5: two-phase variant of the selected design (pin-fin channel on a Cu spreader) with R-1336mzz(Z).
Question (user, 2026-11-08): what happens to D if R-1336mzz(Z) replaces R245fa, built on the copper + A design?
The pressure drop is left TBD by the user; it is computed (homogeneous model) but not used to reject designs here.

Model: model.evaluate_D unchanged (Cooper nucleate boiling, Zuber pool CHF, homogeneous dp, saturated-liquid inlet,
fin efficiency of Cu pins), then the 3-D FD conduction solve of the real 6-die layout, as in Phase 1:
T_j,max = T_sat + Q_die R''_FD / A_die (isothermal boiling coolant).
Packages: ceramic-free 3 mm split Cu spreaders (selected) and the DBC-embedded package.
Geometries: (a) the A pin bank as built (d 0.75, S_T 1.75, S_L 1.52, H 6 mm, x_out 0.3);
            (b) the pin bank re-optimised for boiling on the Phase 1 D grid (min lumped T_j; CHF and >= 1 mm gaps).

R-1336mzz(Z) properties. CoolProp 8.0 EOS (McLinden & Akasaka) for p_sat, rho_l, rho_v, h_fg, M, p_c; checked against the
Chemours Opteon SF33 bulletin (refs/datasheets/Chemours_2018_Opteon-SF33_TDS.pdf) at 25 C. CoolProp 8.0 has no transport:
  mu_l(T): Andrade fit ln(mu) = A + B/T to the bulletin table, -30..30 C (the 35 C row breaks the trend and is not used),
           extrapolated to T_sat.
  sigma(T): 13.5 mN/m at 25 C (NIST REFPROP value quoted in US 10,421,846; bulletin: 0.013 N/m), scaled as
            ((T_c - T)/(T_c - 298.15))^1.26 (Guggenheim-Katayama exponent typical of refrigerants). Zuber CHF ~ sigma^0.25.
  mu_v: 12 uPa s assumed (no data at hand); it only enters the homogeneous dp.
Run: .venv/bin/python calc/phase1/inverter_deprecated/phase15_r1336.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import math
import os
import numpy as np
import CoolProp.CoolProp as CP
import model as M
import stack
import fd_conduction as FD
import run_phase1 as RP

ROOT = projpaths.ROOT
Z = "R1336mzz(Z)"
P_DOE = 101325 + 25 * 6894.76                       # DOE inlet limit 25 psig, absolute
TC_Z = CP.PropsSI("Tcrit", Z)

# Andrade fit to the bulletin liquid viscosity table (T in C, mu in cP)
_TAB = [(-30, 0.90765), (-25, 0.82347), (-20, 0.75125), (-15, 0.68869), (-10, 0.63404), (-5, 0.58594), (0, 0.54330),
        (5, 0.50529), (10, 0.47119), (15, 0.44045), (20, 0.41260), (25, 0.38726), (30, 0.36409)]
_B, _A = np.polyfit([1 / (t + 273.15) for t, _ in _TAB], [math.log(m * 1e-3) for _, m in _TAB], 1)


def transport_Z(T_C):
    T = T_C + 273.15
    return dict(mu_l=math.exp(_A + _B / T), mu_v=12e-6, sigma=13.5e-3 * ((TC_Z - T) / (TC_Z - 298.15)) ** 1.26)


def tsat_at(fluid, p):
    return CP.PropsSI("T", "P", p, "Q", 0, fluid) - 273.15


def packages():
    return {"CF 3 mm": (stack.ceramic_free_stack(3e-3), 3e-3,
                        dict(layers=FD.ceramic_free_layers(3.0), split_gap=(14.0, 16.0))),
            "DBC": (stack.DBC_STACK, 0.8e-3, {})}


def evaluate(fluid, Tsat, g, pkg):
    layers, t_base, fd_kw = packages()[pkg]
    Rc, A_fp = M.conduction(layers)
    tr = transport_Z(Tsat) if fluid == Z else None
    return M.evaluate_D(g, M.BASIS, Rc, A_fp, t_base, fluid=fluid, Tsat=Tsat, transport=tr), fd_kw


def fd_tj(r, Tsat, fd_kw):
    s = FD.solve(r["hb"], 0.5, 4, **fd_kw)
    return Tsat + M.BASIS["Q_die"] * s["R_fd"] * 1e-6 / M.A_DIE


def reoptimise(fluid, Tsat, pkg):
    best = None
    for g in RP.grids(1.0)["D"]:
        r, _ = evaluate(fluid, Tsat, g, pkg)
        if not (r["ok"]["chf"] and r["ok"]["gap"]):
            continue
        if best is None or r["Tjmax"] < best["Tjmax"]:
            best = r
    return best["g"]


def row(fluid, Tsat, g, pkg, label):
    r, fd_kw = evaluate(fluid, Tsat, g, pkg)
    i = r["info"]
    out = dict(label=label, fluid=fluid, pkg=pkg, Tsat=Tsat, Psat_bar=i["Psat_bar"], meets_DOE_pressure=r["ok"]["pressure"],
               g_mm={k: (round(v * 1e3, 4) if k != "x_out" else v) for k, v in g.items() if k != "pin"},
               h_tp=i["h_tp"], q_wet=i["q_wet"], q_chf=i["q_chf"], chf_margin=i["chf_margin"], hb=r["hb"],
               Qmod_lpm=r["Qmod_lpm"], dp=r["dp"], W=r["W"], Tj_lumped=r["Tjmax"], Tj_fd=fd_tj(r, Tsat, fd_kw))
    print(f"{label:34s} {pkg:7s} Tsat {Tsat:5.1f} C  p {out['Psat_bar']:.2f} bar  h_tp {out['h_tp']:6.0f}  h_b {out['hb']:6.0f}"
          f"  CHF margin {out['chf_margin']:.2f}  {out['Qmod_lpm']:.2f} L/min  dp {out['dp'] / 1e3:5.1f} kPa  Tj(FD) {out['Tj_fd']:.1f} C",
          flush=True)
    return out


if __name__ == "__main__":
    # property checks against the bulletin at 25 C
    chk = dict(psat_25C_MPa=CP.PropsSI("P", "T", 298.15, "Q", 0, Z) / 1e6, bulletin_psat_MPa=0.073686,
               rho_l_25C=CP.PropsSI("D", "T", 298.15, "Q", 0, Z), bulletin_rho_l=1370.0,
               hfg_nbp_kJ=(CP.PropsSI("H", "P", 101325, "Q", 1, Z) - CP.PropsSI("H", "P", 101325, "Q", 0, Z)) / 1e3,
               bulletin_hfg_kJ=166.0, mu_l_fit_25C_cP=transport_Z(25)["mu_l"] * 1e3, bulletin_mu_l_cP=0.38726)
    print("checks vs bulletin:", {k: round(v, 4) for k, v in chk.items()})

    T_Z = tsat_at(Z, P_DOE)                                   # 63.8 C: R-1336mzz(Z) at the DOE inlet-pressure limit
    T_245 = tsat_at("R245fa", P_DOE)
    p1 = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase1.json")))["best"]["A"]["g_mm"]
    gA = dict(d=p1["d"] * 1e-3, ST=p1["ST"] * 1e-3, SL=p1["SL"] * 1e-3, Hf=p1["Hf"] * 1e-3, x_out=0.3)

    rows = []
    g245 = reoptimise("R245fa", 65.0, "CF 3 mm")
    gZ = reoptimise(Z, T_Z, "CF 3 mm")
    for pkg in ("CF 3 mm", "DBC"):
        rows.append(row("R245fa", 65.0, gA, pkg, "R245fa 65 C, A pins"))
        rows.append(row("R245fa", 65.0, g245, pkg, "R245fa 65 C, re-optimised pins"))
        rows.append(row(Z, T_Z, gA, pkg, "R1336mzz(Z) at DOE limit, A pins"))
        rows.append(row(Z, T_Z, gZ, pkg, "R1336mzz(Z) at DOE limit, re-opt."))

    # T_sat sweep (CF 3 mm): pressure and junction temperature
    sweep = []
    for Ts in (40.0, 45.0, 50.0, 55.0, 60.0, round(T_Z, 2), 65.0):
        for lab, g in (("A pins", gA), ("re-opt.", gZ)):
            r, fd_kw = evaluate(Z, Ts, g, "CF 3 mm")
            sweep.append(dict(Tsat=Ts, geom=lab, Psat_bar=r["info"]["Psat_bar"], chf_margin=r["info"]["chf_margin"],
                              Tj_fd=fd_tj(r, Ts, fd_kw)))
    psat_curves = {fl: [(t, CP.PropsSI("P", "T", t + 273.15, "Q", 0, fl) / 1e5) for t in range(30, 81, 2)]
                   for fl in ("R245fa", Z, "R1336mzz(E)")}
    json.dump(dict(checks=chk, T_sat_DOE={Z: T_Z, "R245fa": T_245}, transport_Z_at_TDOE=transport_Z(T_Z), rows=rows,
                   sweep=sweep, psat_curves=psat_curves, g_A=gA, g_reopt_Z=gZ, g_reopt_245=g245),
              open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase15_r1336.json"), "w"), indent=1, default=float)
