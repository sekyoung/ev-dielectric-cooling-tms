"""Allowed time at 150 kW (p150 peak point, 10 L/min + boost).

Two-node transient on top of loop_model.loop() (boost pump, model heat loads, 12 kW chiller):
  cells    C_pack dT_c/dt = Q_b(T_c) - Q_bc         C_pack = 200 x 2.48 kg (tab:bat-cell) x 1420 J/kgK
  coolant  C_f dT_b/dt = (duty needed to hold T_b - chiller capacity) / C_f  when the chiller saturates
  Q_bc = UA_c (T_c - T_b) / (1 + UA_c / (2 C_dot(V_bat))) using each step's actual battery flow V_bat = V_T + V_b.
  Battery heat Q_b = Pack().heat(P_dc at 150 kW, T_c): Butler-Volmer law, Arrhenius in the cell temperature.
  Chiller: holds T_b = 30 C while the needed duty <= its plate-model capacity at T_evap 0 C; above that it runs at capacity
  and the loop warms.  Each step: split x (0-0.95 by 0.05) and boost V_b (0-10 by 1 L/min) for the least needed duty with
  motor outlet <= 100 C, motor spray <= 13.8 kPa and 8-10 L/min motor flow (DOE caps).
Start: steady state at 55 kW (cells at T_b + Q_b55 (1/UA_c + 1/(2 C_dot)), C_dot at that ambient's 55 kW battery flow from
loop_model.json, so Q_bc(0) = Q_b55).  Limits (first crossing): inverter T_j 150 / 175 C; cell core
65 C (USABC 2025, T6) and 45 C reference; motor outlet 100 C; inverter inlet 65 C.  Motor: HVH250 rated peak time 60 s.
Writes results/phase2/total_design/p150_duration_model.json.  Run: .venv/bin/python calc/phase2/total_design/p150_duration_model.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702
import json
import os
import subprocess
import sys

import numpy as np

import fluids
import loop_model as L
import phase2_loop as P2

ROOT = P2.ROOT
V_T = 10.0
C_PACK = 200 * 2.48 * 1420.0                  # tab:bat-cell (2.48 kg per cell, the design cell table); Cell.M = 2.50 kg is the Batemo effect, kept out on purpose (221 vs 223 s, App. F); coldstart_model imports this
pf = fluids.props("AC-110", 35.0)
C_F = 39.5e-3 * pf["rho"] * pf["cp"]
A_CELL = 200 * 2 * 0.429 * 0.126
UA_C = A_CELL / (1 / (7.54 * pf["k"] / (2 * 2e-3)) + 0.010 / (3 * 1.15))
LIM = dict(tj_target=L.TJ_MAX, tj_abs=175.0, cell_ref45=45.0, cell_usabc=65.0, mot_out=100.0, inv_in=L.T_INV_IN_MAX)
cdot = lambda Tb, vbat: P2.C(Tb + 5.0, vbat)[0]               # battery capacity rate at actual V_bat = V_T + V_b (matches P2.battery)
q_bc = lambda Tc, Tb, vbat: UA_C * (Tc - Tb) / (1 + UA_C / (2 * cdot(Tb, vbat)))
core_ofs = lambda qb: qb / 200 / (0.429 * 0.126 * 0.020) * 0.010 ** 2 / (6 * 1.15)
# Weakest-gap flow fraction p5 vs battery flow [L/min], from batt_manifold_sb2 Monte Carlo (200 trials, +-0.03 mm slot tol,
# 32 C mean oil; 120 L/min from batt_manifold_sb2.json).
# Checked 12-19 (D118): compute_f_wc_table() (seed 2026, 200 trials) reproduces these points to <= 5e-5.
F_WC_PTS = ((10.0, 0.9017), (12.0, 0.9094), (14.0, 0.9151), (16.0, 0.9193), (18.0, 0.9230), (20.0, 0.9262), (120.0, 0.9400))


def compute_f_wc_table(flows=(10.0, 12.0, 14.0, 16.0, 18.0, 20.0), T_oil=32.0, trials=200, seed=2026):
    """Recompute the p5 weakest-gap flow fraction table from batt_manifold_sb2 (on demand; several minutes at 200 trials)."""
    import batt_manifold as M
    import batt_manifold_sb2 as SB2
    ch = json.load(open(projpaths.res("batt_manifold_sb2.json")))["chosen"]
    Nr, n, sl = ch["Nr"], ch["n"], tuple(ch["slot_mm"])
    p = fluids.ac110(T_oil)
    saved = (SB2.RHO, SB2.MU, SB2.CP_F, SB2.K_F, SB2.PR, M.RHO, M.MU)   # the two modules read their fluid from module globals
    try:
        SB2.RHO, SB2.MU, SB2.CP_F, SB2.K_F, SB2.PR = (p[k] for k in ("rho", "mu", "cp", "k", "Pr"))
        M.RHO, M.MU = p["rho"], p["mu"]
        pts = []
        for V in flows:
            rng, mc = np.random.default_rng(seed), []
            for _ in range(trials):
                co = dict(k_d=rng.uniform(0.5, 1.0), k_c=rng.uniform(1.0, 2.6), cd=rng.uniform(0.5, 0.7), k_tee=rng.uniform(0.5, 1.5))
                g = SB2.G0 + rng.uniform(-0.2e-3, 0.2e-3, (Nr, n))
                b = sl[0] * 1e-3 + rng.uniform(-0.03e-3, 0.03e-3, (Nr, n))
                mc.append(SB2.eval_at_flow(V, Nr, n, ch["a_mm"], ch["A_mm"], ch["row"], ch["pack"], sl, co=co, g=g, b=b)["f_min"])
            pts.append((float(V), float(np.percentile(mc, 5))))
    finally:
        SB2.RHO, SB2.MU, SB2.CP_F, SB2.K_F, SB2.PR, M.RHO, M.MU = saved
    pts.append((120.0, float(json.load(open(projpaths.res("batt_manifold_sb2.json")))["monte_carlo"]["tol_0p03mm"]["fmin120_p5_p50_p95"][0])))
    return tuple(pts)


def p150_start():
    """Heat loads at 150 kW (drive + inverter at the loop battery flow, 18 L/min), battery heat QB(T_cell) at that power,
    and the battery heat QB55 of the 55 kW steady state the transient starts from."""
    H0 = L.heat_loads("p150", P2.T_BIN, V_T, vbat=18.0)
    P_dc = L.case_of("p150")["P"] + H0["Q_inv"]        # case_of: > 150 kW under the pessimistic motor (default shaft power)
    QB55 = L.PACK.heat(L.case_of("cont")["P"] + L.heat_loads("cont", P2.T_BIN, 10.0)["Q_inv"], T=P2.T_BIN + 2)["Q"]
    return H0, (lambda Tc: L.PACK.heat(P_dc, T=Tc)["Q"]), QB55


def f_wc(vbat):
    """Weakest-gap flow fraction (p5 of manifold Monte Carlo) at battery flow vbat [L/min]."""
    vs, fs = zip(*F_WC_PTS)
    return float(np.interp(vbat, vs, fs))


def cell_core(r, t_bin):
    """Steady cell temperatures of a loop_model row: pack-mean cell (mean oil), the
    outlet-end cell (full oil rise) and that cell in the weakest gap (rise / f_wc(V_bat)); core = mean + core_ofs."""
    qb, rise = r["Q_batt"], r["T_inv_in"] - t_bin    # t_bin = held inlet (V3 trims a radiator that would over-cool)
    vbat = r["V_battery"]
    fw = f_wc(vbat)
    d = qb / UA_C + core_ofs(qb)
    return dict(T_core=t_bin + rise / 2 + d, T_core_hot=r["T_inv_in"] + d, T_core_wg=t_bin + rise / fw + d,
                bat_rise=rise, Q_batt=qb, V_battery=vbat, F_wc=fw)


def best_state(Tb, Tc, Ta, H0, fine=False):
    """fine=True: boost flow in 0.5 L/min and split in 1 % steps (the pessimistic check; the stored default run uses 1 L/min, 5 %)."""
    rows = []
    for vb in (np.arange(0, 10.01, 0.5) if fine else range(0, 11)):
        vbat = V_T + vb
        qbc = q_bc(Tc, Tb, vbat)
        H = dict(H0, Q_batt=max(qbc, 0.0))
        for x in (range(0, 96) if fine else range(0, 96, 5)):
            if x * V_T / 100 + vb >= 8.0:
                rows.append((qbc, L.loop("p150", x / 100, Ta, vb=float(vb), t_bin=Tb, H=H)))
    ok = [(q, r) for q, r in rows if r["ok"]["motor_out"] and r["ok"]["motor_dp"] and r["ok"]["motor_in"] and r["V_motor"] <= V_T]
    if ok:
        return min(ok, key=lambda qr: (qr[1]["Q_ch"] - qr[1]["Q_ch_max"], qr[1]["Q_ch"]))
    return min([(q, r) for q, r in rows if r["ok"]["motor_dp"]], key=lambda qr: qr[1]["T_mot_out"])


def start_cell_temp(Tb, Ta, QB55):
    """Pack-mean cell temperature of the 55 kW steady state (q_bc = QB55) at that ambient's cont-case battery flow."""
    vbat = L.best("cont", Ta)[0]["V_battery"]       # in-process, so a pessimistic caller gets the pessimistic flow
    Tc = Tb + QB55 * (1 / UA_C + 1 / (2 * cdot(Tb, vbat)))
    assert abs(q_bc(Tc, Tb, vbat) - QB55) < 1.0, "150 kW transient does not start from the 55 kW steady state"
    return Tc


def run(Ta, t_end=1800.0, dt=5.0, fine=False):
    H0, QB, QB55 = p150_start()
    Tb = 30.0
    Tc = start_cell_temp(Tb, Ta, QB55)
    t, hist, first, sat_t = 0.0, [], {}, None
    while t <= t_end:
        qbc, r = best_state(Tb, Tc, Ta, H0, fine)
        need, cap = r["Q_ch"], r["Q_ch_max"]
        if sat_t is None and need > cap:
            sat_t = t
        dTb = 0.0 if (need <= cap and Tb <= 30.0 + 1e-9) else (need - cap) / C_F
        qb = QB(Tc)
        core = Tc + core_ofs(qb)
        hist.append(dict(t=t, T_b=Tb, T_cell=Tc, T_core=core, Q_b=qb, Q_bc=qbc, Q_inv=r["Q_inv"], need=need, cap=cap,
                         x=r["x"], V_b=r["V_boost"], V_bat=r["V_battery"], Tj=r["Tj_inv"], T_mot_out=r["T_mot_out"],
                         T_inv_in=r["T_inv_in"]))
        for k, v in (("tj_target", r["Tj_inv"]), ("tj_abs", r["Tj_inv"]), ("cell_ref45", core), ("cell_usabc", core),
                     ("mot_out", r["T_mot_out"]), ("inv_in", r["T_inv_in"])):
            if k not in first and v > LIM[k]:
                first[k] = t
        Tc += (qb - qbc) / C_PACK * dt
        Tb = max(30.0, Tb + dTb * dt)
        t += dt
    return hist, first, sat_t


def pessimistic_60s():
    """60 s of the 150 kW pulse under the pessimistic set (caller applies model_conservatism.apply_pessimistic() first, in its own process)."""
    res = {}
    for Ta in (25.0, 40.0):
        hist = run(Ta, t_end=60.0, fine=True)[0]
        at = lambda t: next(h for h in hist if h["t"] >= t)
        hj = max(hist, key=lambda h: h["Tj"])
        res[str(int(Ta))] = dict(max_Tj=hj["Tj"], T_inv_in_at_max_Tj=hj["T_inv_in"], max_T_core=max(h["T_core"] for h in hist),
                                 T_mot_out_t0=at(0)["T_mot_out"], T_mot_out_t30=at(30)["T_mot_out"], T_mot_out_t60=at(60)["T_mot_out"],
                                 T_bat_in_t60=at(60)["T_b"], V_battery_t0=hist[0]["V_bat"])
    return res


if __name__ == "__main__":
    if "--pessimistic" in sys.argv:           # child process: pessimistic set, fine grid; prints the result as the last line
        import model_conservatism as MC       # imports this module first (default constants), then patches the loop models
        import p150_duration_model as PD
        MC.apply_pessimistic()
        print(json.dumps(PD.pessimistic_60s()))
        sys.exit(0)
    QB = p150_start()[1]
    out = dict(UA_cell=UA_C, C_pack=C_PACK, tau_cell_s=C_PACK / UA_C, Q_batt150_30C=QB(30.0), limits=LIM,
               f_wc_table=dict(F_WC_PTS), motor_peak_s=60.0, cases={})
    print(f"cell UA {UA_C:.0f} W/K, C_pack {C_PACK/1e3:.1f} kJ/K, tau {C_PACK/UA_C:.0f} s; battery heat at 150 kW {QB(30.0)/1e3:.2f} kW (30 C) "
          f"... {QB(45.0)/1e3:.2f} kW (45 C)")
    for Ta in (25.0, 40.0):
        hist, first, sat_t = run(Ta)
        h60 = next(h for h in hist if h["t"] >= 60)
        hend = hist[-1]
        out["cases"][str(int(Ta))] = dict(T_cell0=hist[0]["T_cell"], Q_bc0=hist[0]["Q_bc"], first=first, chiller_sat_s=sat_t, t60=h60, t_end=hend, hist=hist[::6],
                                           mot_out_first_99p9_s=next((h["t"] for h in hist if h["T_mot_out"] >= 99.9), None))
        print(f"ambient {Ta:.0f} C: t=60 s Tj {h60['Tj']:.1f}, T_b {h60['T_b']:.2f}, core {h60['T_core']:.1f}, "
              f"need/cap {h60['need']/1e3:.2f}/{h60['cap']/1e3:.2f} kW, motor out {h60['T_mot_out']:.1f} | "
              f"chiller sat {f'{sat_t:.0f} s ({sat_t/60:.1f} min)' if sat_t is not None else 'never'} | "
              f"t=30 min T_b {hend['T_b']:.2f}, core {hend['T_core']:.2f}, Tj {hend['Tj']:.1f}, mot_out {hend['T_mot_out']:.2f}, "
              f"Q_b {hend['Q_b']/1e3:.2f}, Q_bc {hend['Q_bc']/1e3:.2f} kW")
        for k in LIM:
            print(f"   {k:11s} {LIM[k]:5.0f}: " + (f"crossed at {first[k]:5.0f} s ({first[k]/60:4.1f} min)" if k in first
                                                   else "not reached in 30 min"))
    pr = subprocess.run([sys.executable, os.path.abspath(__file__), "--pessimistic"], capture_output=True, text=True, check=True)
    out["pessimistic_60s"] = json.loads(pr.stdout.strip().splitlines()[-1])
    for Ta, v in out["pessimistic_60s"].items():
        print(f"pessimistic set, 60 s, {Ta} C ambient: " + ", ".join(f"{k} {x:.2f}" for k, x in v.items()))
    projpaths.dump(out, os.path.join(ROOT, "results", "phase2", "total_design", "p150_duration_model.json"))
    print("-> results/phase2/total_design/p150_duration_model.json")
