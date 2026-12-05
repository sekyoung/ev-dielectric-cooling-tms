"""Two checks asked for in the PR1 review (2026-11-08), using the existing Phase 1 models unchanged.
1. WEG vs AC-110 for the selected A geometry at the same flow (3.33 L/min/module), DBC package, FD-corrected T_j,max:
   does the dielectric oil with ceramic-free Cu beat water-glycol on thermal grounds alone?
2. Die-to-die spread of design A split into its two parts: conduction/crowding (3-D FD, uniform fluid temperature:
   middle die of a column vs end die) and coolant heating (lumped model: downstream column vs upstream column),
   for the DBC package and the selected ceramic-free 3 mm Cu package.
Same method as calc/phase1/inverter_deprecated/fd_correct.py: T_j,max(FD) = T_in + coolant-heating term (lumped) + Q_die * R''_FD / A_die.
Writes results/phase1/inverter_deprecated/pr1_checks.json. Run: .venv/bin/python calc/phase1/inverter_deprecated/pr1_checks.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import model as M
import fd_conduction as FD

ROOT = projpaths.ROOT
Q, A, T_IN = 113.0, 25e-6, 65.0
best = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase1.json")))["best"]["A"]
g = {k: (v * 1e-3 if k in ("d", "ST", "SL", "Hf") else v) for k, v in best["g_mm"].items()}

out = {"fluids": {}, "spread": {}}
for fl in ("AC-110", "WEG"):
    r = M.evaluate("A", g, M.BASIS["Qmod_cap"], basis=dict(M.BASIS, fluid=fl))
    fluid = r["Tjmax"] - T_IN - Q * (r["Rcond"] + r["Rconv"]) * 1e-6 / A
    s = FD.solve(r["hb"], 0.5, 4)
    out["fluids"][fl] = dict(hb=r["hb"], dp=r["dp"], Tj_lumped=r["Tjmax"], Tj_fd_dbc=T_IN + fluid + Q * s["R_fd"] * 1e-6 / A)
    print(f"A on DBC, {fl}: h_b {r['hb']:.0f} W/m2K, dp {r['dp'] / 1e3:.2f} kPa, Tj,max FD {out['fluids'][fl]['Tj_fd_dbc']:.1f} C")

for name, kw in (("DBC", {}), ("CF3", dict(layers=FD.ceramic_free_layers(3.0), split_gap=(14.0, 16.0)))):
    s = FD.solve(best["hb"], 0.5, 4, **kw)
    t = s["Tmax_dies"]                                   # order: x column 1 (upstream) y1..y3, then column 2
    cond = max(t) - min(t)
    out["spread"][name] = dict(rise_K=t, conduction_K=cond, coolant_K=best["dT_dies"], total_K=cond + best["dT_dies"])
    print(f"{name}: die rises {[round(v, 2) for v in t]} K -> crowding {cond:.2f} + coolant {best['dT_dies']:.2f} = "
          f"{cond + best['dT_dies']:.2f} K (hottest: middle die of the downstream column; coolest: end die upstream)")
json.dump(out, open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "pr1_checks.json"), "w"), indent=1)
