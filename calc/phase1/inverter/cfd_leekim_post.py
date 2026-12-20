"""Post-processing of the Lee & Kim 2024 microscale cases (tools/phase1/inverter/cfd_case_leekim.py -> cfd/leekim_{pins,gyroid}_q*)
-> results/phase1/inverter/cfd_leekim.json (appendix_cfd_notes.typ, trial T22).

R''_th,eff = (T_heater - T_in)/q'' - t_s/k_s (paper's definition: total minus substrate conduction), in K cm2/W.
Measured pin-fins at q'' 400 W/cm2 (paper Fig. 9a): 0.120 / 0.080 / 0.0625 / 0.052 / 0.047 / 0.044 K cm2/W at
50 / 100 / 150 / 200 / 250 / 300 ml/min. Values are means over the second half of each run (calc/cfd_repro_post.last).
Pressure drop: inlet - outlet patch average of the unit cell (inlet conduit top to outlet conduit top).
Usage: .venv/bin/python calc/phase1/inverter/cfd_leekim_post.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import glob
import io
import contextlib
import importlib.util
import json
import os

ROOT = projpaths.ROOT
import sys as _sys; _sys.path.insert(0, os.path.join(projpaths.ROOT, "calc")); from cfdpaths import cfd_case  # noqa: E402,E702  (cfd/<topic>/<case>, 11-25)
import cfdpaths; cfdpaths.need_solver_output("results/phase1/inverter/cfd_leekim.json", "inverter")   # public release: no solver output, keep the stored result  # noqa: E402,E702
spec = importlib.util.spec_from_file_location("repro", os.path.join(ROOT, "calc", "phase1", "inverter", "cfd_repro_post.py"))
repro = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(repro)          # reuses last() / reduce() (second-half means)
MEAS = {50: 0.120, 100: 0.080, 150: 0.0625, 200: 0.052, 250: 0.047, 300: 0.044}

res = {"measured_pins_400Wcm2": MEAS, "runs": {}}
for d in sorted(glob.glob(os.path.join(cfd_case("leekim_*_q*")))):
    case = os.path.basename(d)
    r = repro.reduce(case)
    if r is None:
        continue
    m = json.load(open(os.path.join(d, "case_meta.json")))
    q = m["q"]
    R_tot = r["R_mm2KW"] * 1e-2                       # mm2K/W -> K cm2/W
    R_eff = R_tot - m["t_s"] / m["k_si"] * 1e4
    qml = round(m["Q_ml_min"])
    row = dict(case=case, kind=m["kind"], Q_ml_min=qml, iterations=r["iterations"], energy_balance=r["energy_balance"],
               R_tot_Kcm2W=R_tot, R_eff_Kcm2W=R_eff, dp_kPa=r["dp_kPa"],
               P_pump_chip_mW=r["dp_kPa"] * 1e3 * qml / 60e6 * 1e3)
    if qml in MEAS:
        row.update(R_eff_meas=MEAS[qml], R_eff_vs_meas=R_eff / MEAS[qml] - 1)
    res["runs"][case] = row
for case, r in res["runs"].items():               # gyroid vs pins at the same flow
    if r["kind"] == "gyroid":
        p = res["runs"].get(case.replace("gyroid", "pins"))
        if p:
            r.update(R_eff_vs_pins=r["R_eff_Kcm2W"] / p["R_eff_Kcm2W"] - 1, dp_vs_pins=r["dp_kPa"] / p["dp_kPa"] - 1,
                     R_eff_corrected=r["R_eff_Kcm2W"] * p.get("R_eff_meas", float("nan")) / p["R_eff_Kcm2W"])

# Equal pumping power comparison (log-log piecewise interpolation/extrapolation of gyroid R_eff(P) at each pin-fin P)
import math
qs = [50, 150, 300]
if all(f"leekim_pins_q{q}" in res["runs"] and f"leekim_gyroid_q{q}" in res["runs"] for q in qs):
    P_g = [res["runs"][f"leekim_gyroid_q{q}"]["P_pump_chip_mW"] for q in qs]
    R_g = [res["runs"][f"leekim_gyroid_q{q}"]["R_eff_Kcm2W"] for q in qs]
    eqp = {}
    for q in qs:
        p = res["runs"][f"leekim_pins_q{q}"]
        pp, rp = p["P_pump_chip_mW"], p["R_eff_Kcm2W"]
        idx = 0 if pp <= P_g[1] else 1
        slope = (math.log(R_g[idx + 1]) - math.log(R_g[idx])) / (math.log(P_g[idx + 1]) - math.log(P_g[idx]))
        rg_at_pp = math.exp(math.log(R_g[idx]) + slope * (math.log(pp) - math.log(P_g[idx])))
        eqp[str(q)] = dict(P_pump_chip_mW=pp, R_eff_pins=rp, R_eff_gyroid_interp=rg_at_pp,
                           gyroid_vs_pins=rg_at_pp / rp - 1.0)
    res["equal_pumping_power"] = eqp

json.dump(res, open(os.path.join(ROOT, "results", "phase1", "inverter", "cfd_leekim.json"), "w"), indent=1)
for case, r in res["runs"].items():
    print(f"{case}: R_eff {r['R_eff_Kcm2W']:.4f} K cm2/W" + (f" (meas {r['R_eff_meas']}, {100 * r['R_eff_vs_meas']:+.1f} %)" if "R_eff_meas" in r and r["kind"] == "pins" else "")
          + (f" vs pins {100 * r['R_eff_vs_pins']:+.1f} %, corrected {r['R_eff_corrected']:.4f}" if "R_eff_vs_pins" in r else "")
          + f", dp {r['dp_kPa']:.2f} kPa" + (f" ({100 * r['dp_vs_pins']:+.0f} % vs pins)" if "dp_vs_pins" in r else "")
          + f", energy {100 * r['energy_balance']:+.2f} %, it {r['iterations']:.0f}")
