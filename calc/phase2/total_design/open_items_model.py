"""Open items of the new total design that can be computed without new supplier data (D84, user 12-01: "try each open item").

1. Chiller channel gap vs the DOE 1 mm rule: plate count for the same capacity as the 12 kW pack at the sizing point
   (40.5 C in, 10 L/min, T_evap 0 C) at gaps 0.6-1.2 mm (Valeo 132.8 x 62 mm plate kept), and the whole loop rerun with the
   1.0 mm pack (calc/phase2/total_design/loop_model.py, chiller swapped).
2. Main-pump displacement needed at 3500 rpm for normal and cold duty (Concentric 200 slip model scaled with
   displacement, K_s / D constant).  Concentric publishes the 200 Series range (21 L/min, 8 bar) but no displacements.
3. Fast-charge heat at 4.8 C (662 A per cell, 30 C) from the three heat-law forms fitted to the same Batemo energy balance
   (Butler-Volmer = model default, k I^n, u I + R I^2): robustness of the 33 kW estimate.  Batemo's charge data are only
   in its paid Insights tier, so the charge direction stays unverified.
4. Pipe routing estimate replacing the 6 m placeholder ([S14]): RWD sedan, drive unit (motor + inverter), tank and pumps at
   the rear, pack under the floor (outlet rear, inlet front), radiator and chiller at the front (ALL ASSUMED); 16 mm hose,
   K = 2.5 per segment, each segment at its own flow and temperature (100 kW / 40 C state).
Writes results/phase2/total_design/open_items_model.json.  Run: .venv/bin/python calc/phase2/total_design/open_items_model.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import math
import os

import numpy as np
from scipy.optimize import curve_fit

import component_models as CM
import fluids as F
import loop_model as L

ROOT = L.ROOT
out = {}
base = json.load(open(os.path.join(ROOT, "results", "phase2", "total_design", "loop_model.json")))["best"]
cmj = json.load(open(os.path.join(ROOT, "results", "phase2", "component_remodel", "component_models.json")))

# 1. chiller gap
T_ch_in = base["peak_40"]["T_inv_out"]
ref = CM.Chiller().run("AC-110", T_ch_in, 10.0, 0.0)["Q"]   # the calibrated 12 kW class (0.6 mm) at the sizing point
gaps = {}
for g in (0.6, 0.8, 1.0, 1.2):
    N = next(n for n in range(11, 301, 2) if CM.Chiller(n, g * 1e-3).run("AC-110", T_ch_in, 10.0, 0.0)["Q"] >= ref)
    ch = CM.Chiller(N, g * 1e-3)
    r, w = ch.run("AC-110", T_ch_in, 10.0, 0.0), ch.run("WEG", 35.0, 10.0, 5.0)
    gaps[f"{g:.1f}"] = dict(N=N, pack_mm=N * (g + 0.4), dp_10=r["dp"], dp_15_8=ch.run("AC-110", T_ch_in, 15.8, 0.0)["dp"],
                            UA=r["UA"], Re=r["Re"], WEG_Q=w["Q"], WEG_dp=w["dp"], meets_1mm=g >= 1.0)
    print(f"gap {g:.1f} mm: {N} plates, pack {N*(g+0.4):.0f} mm, AC-110 dp {r['dp']/1e3:.1f} kPa at 10 L/min, WEG rating {w['Q']/1e3:.1f} kW")
assert (L.CH.N, L.CH.B) == (gaps["1.0"]["N"], 1.0e-3), "loop_model.CH is no longer the equal-capacity 1.0 mm pack"
L.CH = CM.Chiller(gaps["0.6"]["N"], 0.6e-3)   # D98: the loop default is 1.0 mm; this reruns it with the compact 0.6 mm pack
loop1 = {}
for case in L.CASES:
    for Ta in (25.0, 40.0):
        b, o = L.best(case, Ta)[0], base[f"{case}_{int(Ta)}"]
        loop1[f"{case}_{int(Ta)}"] = dict(P1_dp=b["dp"]["total"], P1_rpm=b["pump"]["n"], W_aux=b["W_aux"],
                                          short=max(0.0, b["Q_ch"] - b["Q_ch_max"]) if b.get("relaxed") else 0.0,
                                          base_P1_dp=o["dp"]["total"], base_P1_rpm=o["pump"]["n"], base_W_aux=o["W_aux"])
out["chiller_gap"] = dict(reference_capacity=ref, variants=gaps, loop_with_0_6mm=loop1)
print("loop with the 0.6 mm pack: max P1 speed %.0f rpm (1.0 mm %.0f), P1 head %.0f-%.0f kPa (1.0 mm %.0f-%.0f), aux %+.1f..%+.1f %%" % (
    max(v["P1_rpm"] for v in loop1.values()), max(v["base_P1_rpm"] for v in loop1.values()),
    min(v["P1_dp"] for v in loop1.values()) / 1e3, max(v["P1_dp"] for v in loop1.values()) / 1e3,
    min(v["base_P1_dp"] for v in loop1.values()) / 1e3, max(v["base_P1_dp"] for v in loop1.values()) / 1e3,
    min(100 * (v["W_aux"] / v["base_W_aux"] - 1) for v in loop1.values()), max(100 * (v["W_aux"] / v["base_W_aux"] - 1) for v in loop1.values())))

# 2. pump displacement
p = CM.concentric200()
disp = {}
dp_max = max(b["dp"]["total"] for b in base.values())     # highest drive head of the loop (D99: no 20 L/min turbo)
with open(projpaths.res("coldstart_model.json")) as fh:
    cold = json.load(fh)["cold_point"]
for lab, Q, dp, T in ((f"normal 10 L/min, {dp_max/1e3:.0f} kPa, 30 C", 10, dp_max, 30.0), (f"cold {cold['V_lpm']:.1f} L/min, {cold['dp']['total']/1e3:.0f} kPa, -20 C", cold["V_lpm"], cold["dp"]["total"], -20.0)):
    D = Q / 60e3 / (3500 / 60 - p.slip(dp, F.props("AC-110", T)["mu"]) / p.D)       # slip scales with D (same K_s / D)
    disp[lab] = dict(D_cm3=D * 1e6, ratio=D / p.D)
    print(f"{lab:44s}: D >= {D*1e6:.2f} cm3/rev at 3500 rpm (x{D/p.D:.2f} the base 3.17)")
out["pump_displacement"] = disp

# 3. fast-charge heat, three forms
eb = cmj["battery"]["energy_balance"]
I, q = np.array(eb["I"]), np.array(eb["q"])
forms = {"Butler-Volmer (default)": (lambda I, R, b, I0: R * I * I + b * I * np.arcsinh(I / I0), [3e-4, 0.03, 50]),
         "k I^n": (lambda I, k, n: k * I ** n, [1e-3, 1.6]), "u I + R I^2": (lambda I, u, R: u * I + R * I * I, [0.1, 3e-4])}
arr = math.exp(20.4e3 / 8.314 * (1 / 303.15 - 1 / 298.15))
fc = {}
for lab, (f, p0) in forms.items():
    par, _ = curve_fit(f, I, q, p0=p0, sigma=np.maximum(0.05 * q, 1), maxfev=20000)
    qc = float(f(662.0, *par)) * arr
    fc[lab] = dict(q_cell=qc, Q_pack=200 * qc, params=[float(v) for v in par],      # q = f(I) at 25 C, order as in forms
                   max_rel_dev=float(np.max(np.abs(f(I, *par) / q - 1))))
    print(f"fast charge 662 A, 30 C, {lab:24s}: {qc:.0f} W/cell -> {200*qc/1e3:.1f} kW (old basis 71.3 kW)")
out["fastcharge_heat"] = dict(forms=fc, I_data_max=float(I.max()), old_kW=71.3)

# 3b. stage-2 voltage loss at 100.84 kW against the stage-1 (energy balance) heat
pk = L.PACK.heat(100.84e3, 0.5, 32.0)
v_ocv = L.PACK.NS * L.PACK.cell.ocv(0.5)
i_heat = (100.84e3 + pk["Q"]) / v_ocv
out["stage2_voltage_loss"] = dict(P_dc_W=100.84e3, I_A=pk["I"], V_ocv=v_ocv, V_term=pk["V_term"], Q_batt_W=pk["Q"],
                                  I_V_loss_W=pk["I"] * (v_ocv - pk["V_term"]), I_heat_consistent_A=i_heat,
                                  I_overestimate=pk["I"] / i_heat - 1)
print(out["stage2_voltage_loss"])

# 4. pipe routing
b = base["peak_40"]


def seg(Lm, V, T, D=0.016, K=2.5):
    pp = F.props("AC-110", T)
    u = V / 60e3 / (math.pi * D * D / 4)
    Re = u * D / pp["nu"]
    f = 64 / Re if Re < 2300 else 0.316 * Re ** -0.25
    return (f * Lm / D + K) * 0.5 * pp["rho"] * u * u, Re


SEG = [("battery outlet -> tank/F1/P1 (rear)", 0.5, b["V_battery"], b["T_inv_in"], "both"),
       ("P1 -> F2 -> inverter (rear)", 0.5, b["V_lpm"], b["T_inv_in"], "main"),
       ("inverter -> V1 (rear)", 0.2, b["V_lpm"], b["T_inv_out"], "main"),
       ("V1 -> chiller (front)", 3.3, b["V_chiller"], b["T_inv_out"], "main"),
       ("suction header -> P2 -> motor (rear)", 0.6, b["V_motor"], b["T_mot_in"], "boost"),
       ("motor -> V3 -> radiator (front)", 3.3, b["V_motor"], b["T_mot_out"], "boost"),
       ("radiator / chiller -> merge -> battery inlet (front)", 0.8, b["V_battery"], 30.0, "both")]
rows, main, boost = [], 0.0, 0.0
for n, Lm, V, T, grp in SEG:
    dp, Re = seg(Lm, V, T)
    rows.append(dict(segment=n, L=Lm, V=V, Re=Re, dp=dp, path=grp))
    main += dp if grp in ("both", "main") else 0.0
    boost += dp if grp in ("both", "boost") else 0.0
out["pipe_routing"] = dict(segments=rows, total_m=sum(r["L"] for r in rows), main_path=main, boost_path=boost,
                           placeholder=b["dp"]["piping"])
print(f"pipe routing: {sum(r['L'] for r in rows):.1f} m of hose; main path {main/1e3:.1f} kPa, boost path {boost/1e3:.1f} kPa "
      f"(placeholder {b['dp']['piping']/1e3:.1f} kPa)")
projpaths.dump(out, os.path.join(ROOT, "results", "phase2", "total_design", "open_items_model.json"))
print("-> results/phase2/total_design/open_items_model.json")
