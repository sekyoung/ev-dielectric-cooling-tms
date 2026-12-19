"""Thermal-path UA of the inverter and the battery, and the fitted parameters with fit scores of every component model
(component-model notes: inverter / battery "thermal path" and the section "Fitted parameters and fit quality").

UA (equivalent conductance, Q / dT):
  inverter  junction -> coolant inlet of the module, from the jetc CFD scaling of component_models.Inverter:
            T_j = 65 + theta65 (q / q_ref)^S_Q + dTj_dTin (T_in - 65)  ->  R_j-f = (T_j - T_in) / q per die, UA = 18 / R_j-f;
            at the CFD reference point and at every loop case (results/phase2/total_design/loop_model.json).
  battery   cell surface -> oil (film Nu 7.54 in the 2 mm gap + slab conduction to the mean cell temperature) as
            calc/phase2/total_design/p150_duration_model.py (UA_C), and core -> oil (+ centre-to-mean rise L^2 / (6 k) of a slab
            with uniform heat), per cell and per pack (200 cells).
Fit scores, residual r = model - data on the quantity each fit was made in: RMSE (same unit as the data), NRMSE = RMSE /
  mean |data|, R^2 = 1 - SS_res / SS_tot (only when N > p + 1), max |r|, N points, p parameters.  Calibrations with N <= p
  (exactly determined) have no score: their check is the independent family comparison of the notes.
Writes results/phase2/component_remodel/model_summary.json.  Run: .venv/bin/python calc/phase2/component_remodel/model_summary.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702
import json
import math
import os

import numpy as np

import component_models as CM
import p150_duration_model as PD

ROOT = projpaths.ROOT


def score(model, data, p):
    m, d = np.asarray(model, float), np.asarray(data, float)
    r = m - d
    out = dict(N=int(len(d)), p=int(p), RMSE=float(np.sqrt(np.mean(r ** 2))), NRMSE=float(np.sqrt(np.mean(r ** 2)) / np.mean(np.abs(d))),
               max_abs=float(np.abs(r).max()))
    if len(d) > p + 1:
        out["R2"] = float(1 - np.sum(r ** 2) / np.sum((d - d.mean()) ** 2))
    return out


def inverter_ua():
    inv = CM.Inverter()
    loop = json.load(open(os.path.join(ROOT, "results", "phase2", "total_design", "loop_model.json")))["best"]
    ref = dict(q_die=inv.q_ref, dT=inv.theta65, R_die=inv.theta65 / inv.q_ref, UA_die=inv.q_ref / inv.theta65,
               UA_inv=inv.N_DIE * inv.q_ref / inv.theta65, S_Q=inv.S_Q, dTj_dTin=inv.dTj_dTin)
    cases = {k: dict(Q_inv=b["Q_inv"], T_in=b["T_inv_in"], Tj=b["Tj_inv"], UA_inv=b["Q_inv"] / (b["Tj_inv"] - b["T_inv_in"]),
                     R_die=(b["Tj_inv"] - b["T_inv_in"]) / (b["Q_inv"] / inv.N_DIE)) for k, b in loop.items()}
    return dict(reference_65C=ref, loop_cases=cases)


def battery_ua():
    k_c, half, V_cell, n = 1.15, 0.010, 0.429 * 0.126 * 0.020, 200       # as p150_duration_model (cell k_perp, half thickness)
    h = 7.54 * PD.pf["k"] / (2 * 2e-3)
    UA_s = PD.UA_C
    R_cm = half ** 2 / (6 * k_c) / (n * V_cell)                          # K/W per pack: centre-to-mean rise per W
    UA_core = 1 / (1 / UA_s + R_cm)
    return dict(h_film=h, A_pack=PD.A_CELL, UA_film=h * PD.A_CELL, UA_surface_mean=UA_s, UA_core=UA_core,
                UA_surface_mean_per_cell=UA_s / n, UA_core_per_cell=UA_core / n, tau_cell_s=PD.C_PACK / UA_s)


def fits():
    out = {}
    # motor: NNLS on the loss; scores on loss and on eta
    names = ["c0 [W]", "k_c [W/(N m)^2]", "k_w [W s]", "k_w2 [W s^2]", "k_w3 [W s^3]", "k_Tw2 [W s^2/(N m)]"]
    for src in ("remy", "bw"):
        n, T, eta = CM.digitise_motor_map(src)
        m = CM.Motor(src)
        P = T * n * CM.RPM
        out[f"motor_{src}"] = dict(params=dict(zip(names, m.c.tolist())), on="efficiency eta [-] and loss [W] (fit: loss [W], NNLS, D103)",
                                   eta=score(m.eta(T, n), eta, 6), loss=score(m.loss(T, n), P * (1 / eta - 1), 6))
    # inverter switching energy and on-resistance (datasheet chart / table)
    inv = CM.Inverter()
    I, E = np.array(inv.E_TOT_150, float).T
    out["inverter_Esw"] = dict(params={"a [J/A]": inv.ea, "b [J/A^2]": inv.eb}, on="E_on + E_off at 150 C, 600 V [mJ]",
                               score=score((inv.ea * I + inv.eb * I * I) * 1e3, E, 2))
    Tr, R = np.array(inv.RDS_T, float).T
    out["inverter_Rds"] = dict(params={f"r{2-i} [Ohm/C^{2-i}]": v for i, v in enumerate(inv.rc.tolist())}, on="R_DS(on) at 400 A [mOhm]",
                               score=score(np.polyval(inv.rc, Tr) * 1e3, R, 3))
    # battery heat law and stage-2 cell fit
    bj = json.load(open(os.path.join(ROOT, "results", "phase2", "component_remodel", "component_models.json")))["battery"]
    c = CM.Cell()
    Ib, qb = np.array(bj["energy_balance"]["I"]), np.array(bj["energy_balance"]["q"])
    out["battery_heat"] = dict(params={"R_h [Ohm]": c.R_h, "b [V]": c.b_h, "I0 [A]": c.I0}, on="heat per cell from the energy balance [W]",
                               score=score([c.heat(i) for i in Ib], qb, 3))
    dv = bj["data_vs_model"]
    keep = [d for d in dv if d["P"] > 10]
    out["battery_cell"] = dict(params={"R0 [Ohm]": c.R0, "R1 [Ohm]": c.R1, "tau [s]": c.tau, "dV [V]": c.dV, "hA [W/K]": c.hA, "R_c [K/W]": c.R_c},
                               on="constant-power runs: energy [Wh], runtime [s], surface temperature [C] (6 parameters on 3 x N)",
                               energy=score([d["E_m"] for d in keep], [d["E"] for d in keep], 6 / 3),
                               runtime=score([d["t_m"] for d in keep], [d["t"] for d in keep], 6 / 3),
                               T_surface=score([d["T_m"] for d in keep], [d["T"] for d in keep], 6 / 3))
    # radiator: family fit on the catalogue chart (relative residual), loop-basis power law
    cur, _ = CM.hydac_curves()
    fam = {}
    for phi in (0.6, 0.8, 1.0):
        f = CM.fit_radiator(cur, phi)
        mod, dat = [], []
        for s in f["sizes"]:
            for V, kw in sorted(cur[s].items()):
                Cair = phi * CM.AIR[s] / 3600 * CM.RHOA * CM.CPA
                mod.append(CM.P01(f["ua"](s, V), V, Cair) * 40 / 1e3)
                dat.append(kw)
        fam[str(phi)] = dict(m=f["m"], n_params=len(f["p"]), score=score(mod, dat, len(f["p"])))
    rf = CM.RAD_FIT
    out["radiator_family"] = dict(on="catalogue capacity at dT 40 K [kW], all sizes, per air fraction", fits=fam)
    out["radiator_loop"] = dict(params={"UA10 [W/K]": rf["UA10"], "n [-]": rf["n"]}, on="loop-basis UA lower bound [W/K]",
                                score=score([rf["UA10"] * (V / 10) ** rf["n"] for V in rf["flows"]], rf["UA"], 2))
    # eP80 shape: quadratic through the CWA400 curve points
    Q, dp = np.array(CM.CWA400_PTS, float).T
    a = CM.fit_centrifugal(Q, dp)
    out["pump_cwa400"] = dict(params={"a0 [Pa]": a[0], "a1 [Pa min/L]": a[1], "a2 [Pa (min/L)^2]": a[2]}, on="max-speed head [kPa]",
                              score=score((a[0] + a[1] * Q + a[2] * Q * Q) / 1e3, dp / 1e3, 3))
    # Concentric 200: D, K_s least squares on the digitised datasheet chart
    cp = CM.concentric200()
    with open(projpaths.res("concentric200_chart.json")) as fh:
        ch = json.load(fh)
    pq = [(float(k), p * 1e5, v) for k, vs in ch["flow_lpm"].items() for p, v in zip(ch["dp_bar"], vs)]
    out["pump_concentric200"] = dict(params={"D [cm3/rev]": cp.D * 1e6, "K_s [m3]": cp.K_s, "a [-]": cp.a,
                                             "chart oil nu [cSt]": CM.ATF_NU95},
                                     on="datasheet chart flow [L/min], 6 speeds x 23 pressures (Spirax S6, 95 C)",
                                     score=score([(cp.D * n / 60 - cp.K_s * d / cp.mu_ref) / CM.LPM for n, d, _ in pq], [q for *_, q in pq], 2))
    # exactly determined calibrations (no score)
    out["calibrations"] = {
        "Chiller": dict(params={"N (0.6 mm class)": CM.CHILLER_FIT["N"], "gap [mm]": CM.CHILLER_FIT["B"] * 1e3, "eta_II": CM.CHILLER_FIT["eta_II"]},
                        from_="12 kW / 10 kPa WEG class rating (2 targets, 2 unknowns); eta_II mean of 2 COP points"),
        "AC-110 viscosity": dict(params={}, from_="Walther lines exactly through the 0 / 40 / 100 C datasheet points"),
        "Motor conservative factor": dict(params={"K": CM.MOTOR_FIT["conservative_K"]}, from_="sqrt of the median Remy/BW loss ratio"),
    }
    return out


if __name__ == "__main__":
    projpaths.need_refs("results/phase2/component_remodel/model_summary.json", "refs/datasheets", "report/phase1/motor/photos/hvh250_map.png")
    res = dict(ua=dict(inverter=inverter_ua(), battery=battery_ua()), fits=fits())
    ui, ub = res["ua"]["inverter"]["reference_65C"], res["ua"]["battery"]
    assert abs(ui["UA_die"] * ui["R_die"] - 1) < 1e-9 and ub["UA_core"] < ub["UA_surface_mean"] < ub["UA_film"]
    print(f"inverter ref: R_j-f {ui['R_die']:.3f} K/W per die, UA {ui['UA_inv']:.1f} W/K (18 dies), S_Q {ui['S_Q']:.3f}")
    for k, v in res["ua"]["inverter"]["loop_cases"].items():
        print(f"   {k:8s} Q {v['Q_inv']:6.0f} W  T_in {v['T_in']:5.1f}  Tj {v['Tj']:6.1f}  UA {v['UA_inv']:5.1f} W/K  R_die {v['R_die']:.3f} K/W")
    print(f"battery: h {ub['h_film']:.0f} W/m2K, A {ub['A_pack']:.1f} m2, UA film {ub['UA_film']:.0f}, surface-mean {ub['UA_surface_mean']:.0f}, "
          f"core {ub['UA_core']:.0f} W/K per pack; tau {ub['tau_cell_s']:.0f} s")
    for k, v in res["fits"].items():
        if k != "calibrations":
            print(k, json.dumps({a: b for a, b in v.items() if a not in ("params", "on")})[:400])
    projpaths.dump(res, os.path.join(ROOT, "results", "phase2", "component_remodel", "model_summary.json"))
    print("-> results/phase2/component_remodel/model_summary.json")
