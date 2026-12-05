"""Allowed turbo time (150 kW, 20 L/min) at 25 / 40 C ambient: which limit ends a turbo, and when (D74 draft, 2026-11-30;
user 11-30: "can we calculate maximum turbo mode allow time for now?").

Transient, two nodes on top of the quasi-steady loop model of calc/phase1/total_design_deprecated/phase2_loop.py (loop(), same heat loads, split valve,
radiator UA ~ branch flow, inverter Tj from the mod_jetc_q6.67_c24 CFD point and the Phase 1 slope dTj/dT_in):
  cells    C_pack dT_c/dt = Q_b - Q_bc                    C_pack = 200 x 2.48 kg x 1420 J/kgK = 704.3 kJ/K (SB 2.0)
  coolant  C_f    dT_b/dt = Q_bc + Q_inv + Q_mot - Q_rad - Q_ch,   T_b = battery inlet
  Q_bc = UA_c (T_c - T_f,mean), T_f,mean = T_b + Q_bc / (2 C_dot): cell-to-coolant conductance from the gap film
  (Nu 7.54, laminar, k at 35 C; calc/phase2_loop.battery) in series with slab conduction L/(3 k_perp) (L = 10 mm half
  thickness, k_perp 1.15 W/mK, battery notes), over 200 x 2 faces of 0.429 x 0.126 m.
  Chiller: holds T_b = 30 C while the required duty <= its rating; above that it runs at the rating (6.5 kW, D68) and the
  loop warms. Split x chosen each second for the least chiller duty with motor outlet <= 100 C, motor spray <= 13.8 kPa.
Start: steady 150 kW-ready drive state, T_b = 30 C, cells at T_b + continuous-heat offset (Q_b at 55 kW, 1.21 kW).
Battery heat at 150 kW: 9.01 kW (1.25 x BOL DCIR, D65).  C_f: 39.3 L AC-110 (metal of inverter/motor/radiator ignored:
  conservative, faster warming).
Limits (first crossing reported):
  inverter T_j  <= 150 C (our target, Phase 1) / 175 C (absolute)
  cell core     <= 65 C (USABC 2025 operating limit; the project's cell design limit, user 11-30, T6); 45 C kept as a
                 reference line only
  motor outlet  <= 100 C ([S12]); motor inlet <= 85 C and inverter inlet <= 65 C (DOE / ours)
  motor itself: HVH250 "Rated Peak Operating Time 60 sec" (refs/datasheets/BorgWarner_HVH250_ProductSheet.pdf); 150 kW is above
                its continuous 115-140 kW at 600-700 V (motor_notes.typ) -> 60 s, at the vendor's cooling (>= 8 L/min, our
                branch carries 4-6 L/min, [O20]); no motor thermal model yet (D60).
Writes results/phase1/total_design_deprecated/turbo_duration.json.  Run: .venv/bin/python calc/phase1/total_design_deprecated/turbo_duration.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import math
import os
import fluids
import phase2_loop as P

ROOT = projpaths.ROOT
V_T, Q_CH_CAP = 20.0, 6.5e3
C_PACK = 200 * 2.48 * 1420.0
pf = fluids.props("AC-110", 35.0)
C_F = 39.3e-3 * pf["rho"] * pf["cp"]
CDOT = V_T * P.LPM * pf["rho"] * pf["cp"]
A_CELL = 200 * 2 * 0.429 * 0.126
H_FILM = 7.54 * pf["k"] / (2 * 2e-3)
R_COND = 0.010 / (3 * 1.15)
UA_C = A_CELL / (1 / H_FILM + R_COND)
QB150, QB55 = P.Q_BATT_150, P.Q_BATT_55
Q3 = lambda qb: qb / 200 / (0.429 * 0.126 * 0.020)            # W/m3 in the cell
LIM = dict(tj_target=150.0, tj_abs=175.0, cell_ref45=45.0, cell_usabc=65.0, mot_out=100.0, inv_in=65.0)
MOTOR_PEAK_S = 60.0


def q_bc(Tc, Tb):
    return UA_C * (Tc - Tb) / (1 + UA_C / (2 * CDOT))


def step_state(Tb, qbc, Ta):
    """Best split at this instant: least required chiller duty within the motor constraints."""
    P.ALL["_tt"] = dict(P=150e3, Qb=max(qbc, 0.0), V=V_T, inv="mod_jetc_q6.67_c24")
    rows = [P.loop("_tt", x / 100, Ta, t_bin=Tb) for x in range(5, 96)]
    ok = [r for r in rows if r["ok"]["motor_out"] and r["ok"]["motor_dp"]]
    if ok:
        return min(ok, key=lambda r: r["Q_ch"])
    # no split meets both: keep the spray at <= 13.8 kPa (largest allowed x) and let the motor outlet pass 100 C
    return max([r for r in rows if r["ok"]["motor_dp"]], key=lambda r: r["x"])


def run(Ta, t_end=3600.0, dt=2.0, cap=Q_CH_CAP):
    Tb = 30.0
    Tc = Tb + QB55 / UA_C                                       # cells before the turbo (55 kW continuous)
    t, hist, first = 0.0, [], {}
    while t <= t_end:
        qbc = q_bc(Tc, Tb)
        r = step_state(Tb, qbc, Ta)
        need = r["Q_ch"]
        if need <= cap and Tb <= 30.0 + 1e-9:
            qch, dTb = need, 0.0
        else:
            qch = cap
            dTb = (need - cap) / C_F
        t_core = Tc + Q3(QB150) * 0.010 ** 2 / (6 * 1.15)
        rec = dict(t=t, T_b=Tb, T_cell=Tc, T_core=t_core, Q_bc=qbc, Q_rad=r["Q_rad"], Q_ch_need=need, Q_ch=qch, x=r["x"],
                   T_inv_in=r["T_inv_in"], T_mot_out=r["T_mot_out"], T_mot_in=r["T_inv_out"], Tj=r["Tj_inv"])
        hist.append(rec)
        for k, v, lim in (("tj_target", r["Tj_inv"], LIM["tj_target"]), ("tj_abs", r["Tj_inv"], LIM["tj_abs"]),
                          ("cell_ref45", t_core, LIM["cell_ref45"]), ("cell_usabc", t_core, LIM["cell_usabc"]),
                          ("mot_out", r["T_mot_out"], LIM["mot_out"]), ("inv_in", r["T_inv_in"], LIM["inv_in"])):
            if k not in first and v > lim:
                first[k] = t
        Tc += (QB150 - qbc) / C_PACK * dt
        Tb = max(30.0, Tb + dTb * dt)
        t += dt
    return hist, first


out = dict(UA_cell=UA_C, tau_cell_s=C_PACK / UA_C, C_f=C_F, cap=Q_CH_CAP, limits=LIM, motor_peak_s=MOTOR_PEAK_S, cases={})
for Ta in (25.0, 40.0):
    hist, first = run(Ta)
    h0, h60 = hist[0], next(h for h in hist if h["t"] >= 60)
    out["cases"][str(int(Ta))] = dict(first=first, t0=h0, t60=h60, hist=hist[::15])
    print(f"ambient {Ta:.0f} C: t=0 Tj {h0['Tj']:.1f} C, chiller need {h0['Q_ch_need']/1e3:.2f} kW | t=60 s: Tj {h60['Tj']:.1f}, "
          f"Q_bc {h60['Q_bc']/1e3:.2f} kW, T_b {h60['T_b']:.2f}, cell core {h60['T_core']:.1f} C")
    for k in LIM:
        print(f"   {k:12s} limit {LIM[k]:5.0f}: " + (f"crossed at {first[k]:6.0f} s ({first[k]/60:5.1f} min)" if k in first else "not reached in 60 min"))
print(f"cell-to-coolant UA {UA_C:.0f} W/K, time constant {C_PACK/UA_C:.0f} s; motor rated peak time {MOTOR_PEAK_S:.0f} s")
json.dump(out, open(os.path.join(ROOT, "results", "phase1", "total_design_deprecated", "turbo_duration.json"), "w"), indent=1)
