"""Operating-point sensitivity of the selected design A + E (3 mm ceramic-free Cu) with the 3-D FD conduction solve.

The Phase 1 coefficients (tools/phase1/inverter_deprecated/make_tables.py, tab_sens_coef) re-optimise every candidate on the DBC package with the
lumped model. Here the selected design is built: the geometry of A is fixed (run_phase1.optimise('A'), the same geometry
as results/phase1/inverter_deprecated/phase1.json), one input is changed at a time, and every case goes through the same chain as
calc/phase1/inverter_deprecated/fd_correct.py for A + E:
    h_b, coolant term  <- model.evaluate('A', g, flow, basis)            (correlations, properties at the new T)
    R''_FD             <- fd_conduction.solve(h_b, layers = ceramic_free_layers(3 mm), split gap 14-16 mm, Q_die)
    T_j,max = T_in + coolant term + Q_die R''_FD / A_die
Cases: T_in 40 / 85 C, Q_die 90 / 172 W, flow -20 % (2.67 L/min/module; A is at the 3.33 L/min cap, so flow can only
drop), fluid AC-122, and h_b x0.8 / x1.2 (correlation uncertainty, not an operating input).
Coefficients: theta = T_j,max - T_in, S_x = dln(theta)/dln(x) (central difference where two sides exist),
dT_j/dT_in as a plain slope. Check: the base case must reproduce 144.8 C (results/phase1/inverter_deprecated/final_matrix.json, A+E).
Writes results/phase1/inverter_deprecated/sens_AE_fd.json.  Run: .venv/bin/python calc/phase1/inverter_deprecated/sens_AE_fd.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import math
import os

import fd_conduction as FD
import model as M
import run_phase1 as RP

ROOT = projpaths.ROOT
A_DIE, TS = 25e-6, 3.0
g = RP.optimise("A")["g"]
Q0 = M.BASIS["Qmod_cap"]


def case(T_in=65.0, Q_die=113.0, flow=1.0, fluid="AC-110", hb_f=1.0):
    b = dict(M.BASIS, T_in=T_in, Q_die=Q_die, fluid=fluid)
    r = M.evaluate("A", g, Q0 * flow, basis=b)
    fluid_K = r["Tjmax"] - T_in - Q_die * (r["Rcond"] + r["Rconv"]) * 1e-6 / A_DIE
    s = FD.solve(r["hb"] * hb_f, 0.5, 4, Q_die=Q_die, layers=FD.ceramic_free_layers(TS), split_gap=(14.0, 16.0))
    Tj = T_in + fluid_K + Q_die * s["R_fd"] * 1e-6 / A_DIE
    out = dict(T_in=T_in, Q_die=Q_die, flow_lpm=Q0 * flow / M.LPM, fluid=fluid, hb_factor=hb_f, hb=r["hb"] * hb_f,
               dp=r["dp"], W=r["W"], fluid_K=fluid_K, R_fd=s["R_fd"], Tj=Tj, theta=Tj - T_in)
    print(f"  {fluid:7s} T_in {T_in:5.1f}  Q {Q_die:5.1f} W  flow {out['flow_lpm']:.2f} L/min  h_b x{hb_f:.1f}"
          f"  -> h_b {out['hb']:7.0f}  dp {r['dp']:6.0f} Pa  fluid {fluid_K:5.2f} K  R''_FD {s['R_fd']:6.2f}  Tj {Tj:6.1f} C")
    return out


print("A + E (3 mm Cu, ceramic-free), fixed geometry, one input at a time:")
C = dict(base=case(), Tin40=case(T_in=40.0), Tin85=case(T_in=85.0), Q90=case(Q_die=90.0), Q172=case(Q_die=172.0),
         flow80=case(flow=0.8), AC122=case(fluid="AC-122"), hb08=case(hb_f=0.8), hb12=case(hb_f=1.2))
b = C["base"]
ref = [o for o in json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "final_matrix.json")))["options"] if o["key"] == "A+E"][0]
assert abs(b["Tj"] - ref["Tj"]) < 0.05, (b["Tj"], ref["Tj"])
print(f"check: base {b['Tj']:.2f} C = final_matrix A+E {ref['Tj']:.2f} C")


def S(lo, hi, x_lo, x_hi):
    return (math.log(hi["theta"]) - math.log(lo["theta"])) / (math.log(x_hi) - math.log(x_lo))


coef = dict(
    dTj_dTin=(C["Tin85"]["Tj"] - C["Tin40"]["Tj"]) / 45.0,
    S_Q=S(C["Q90"], C["Q172"], 90.0, 172.0),
    S_V=S(C["flow80"], b, 0.8, 1.0),
    S_W=S(C["flow80"], b, C["flow80"]["W"], b["W"]),
    S_h=S(C["hb08"], C["hb12"], 0.8, 1.2),
    dTj_AC122=C["AC122"]["Tj"] - b["Tj"],
)
print("coefficients:", {k: round(v, 3) for k, v in coef.items()})
for k in ("Tin40", "Tin85", "Q172", "flow80", "AC122", "hb08"):
    print(f"  {k:7s} Tj {C[k]['Tj']:6.1f} C  (vs base {C[k]['Tj'] - b['Tj']:+5.1f} K, target 150: "
          f"{'OK' if C[k]['Tj'] <= 150 else 'over'})")
json.dump(dict(cases=C, coef=coef, t_s_mm=TS), open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "sens_AE_fd.json"), "w"), indent=1)
