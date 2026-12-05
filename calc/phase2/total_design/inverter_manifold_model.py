"""1-D flow network of the jetc inverter manifold: slot-flow spread over 3 modules x 6 die slots at 10 L/min AC-110 and the
T_j penalty of the worst slot (examiner M6, D106, 12-03).

Geometry: the manifold is NOT designed.  Dimensions are ASSUMED from the concept drawing (tools/phase1/inverter/
make_jetc_views_fig.py, figs/phase1/inverter/fig23_jetc_views): one inlet and one outlet riser (bore 7 mm, 24 mm module pitch, both ports on
top = U arrangement), per level a header from the riser into inlet fingers (4 x 4.5 mm) under the two slot columns, three
slots in series along each finger (die centres y = 9.46 / 17.00 / 24.54 mm, header at y = -1), outlet fingers (3 x 4.5 mm)
under the end strips and the middle strip, flowing on to the outlet header at y = 35 mm.  Slots 1 x 5 mm.  The two slot
columns of a module are mirror images, so 9 slot flows are solved (each stands for 2 slots).
Slot law: static core drop of the module CFD jetc c24 at 1.67 / 3.33 / 6.67 L/min per module (results/phase1/inverter/
cfd_module.json), fitted dp = a q + b q^2 per slot (a ~ mu, b ~ rho away from 65 C), plus the slot-inlet acceleration and
contraction (1 + K_IN) rho u^2 / 2 that the static CFD drop does not contain (appendix_cfd_notes, static vs total).
Headers: friction (Churchill, hydraulic diameter) and static-pressure change at every junction in the Bajura & Jones (1976)
dynamic-head form matching the battery manifold (calc/phase1/battery/batt_manifold.py), k (rho/2) (V1^2 - V2^2):
k_s = 1.0 (ideal Bernoulli recovery bound, physical range 0.5-1.0) where flow leaves, k_c = 2.0 (ideal 90 deg lateral
combining momentum balance, range 1.0-2.6) where it joins (varied below; pre-12-04 code omitted the 1/2 factor with k_s=0.5,
k_c=1.0, which matched the baseline numerically but made its k_s=0.7 sensitivity impose an unphysical 140 % Bernoulli recovery).
Riser -> finger (1 + K_TURN) rho u^2 / 2 below riser static; outlet finger -> riser K_OUT rho u^2 / 2.
T_j: loop T_j (loop_model.json) with the slot-flow exponent of the same CFD sweep, theta = T_j - T_in ~ q^S,
S = ln(theta_3.33 / theta_1.67) / ln 2 (the low-flow side, the steeper one).
shortcut: no CFD of the manifold, uniform junction coefficients, no gravity or tolerance; replace by a 3-D manifold CFD once
the cover is designed.
Writes results/phase2/total_design/inverter_manifold_model.json.  Run: .venv/bin/python calc/phase2/total_design/inverter_manifold_model.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import math
import os

import numpy as np
from scipy.optimize import fsolve

import fluids

ROOT = projpaths.ROOT
R = lambda *p: json.load(open(os.path.join(ROOT, "results", *p)))
CFD = R("phase1", "inverter", "cfd_module.json")["runs"]
RUNS = [CFD[f"mod_jetc_q{q}_c24"] for q in ("1.67", "3.33", "6.67")]
LPM = 1e-3 / 60
Q_TOT = 10.0 * LPM
A_SLOT = 1e-3 * 5e-3
q_cfd = np.array([r["Q_lpm"] for r in RUNS]) * LPM / 6
(A65, B65), *_ = np.linalg.lstsq(np.stack([q_cfd, q_cfd ** 2], 1) / np.array([r["dp_kPa"] * 1e3 for r in RUNS])[:, None],
                                 np.ones(3), rcond=None)            # relative least squares
F65 = fluids.ac110(65.0)
theta = [r["T_max_C"] + 3.63 - 65.0 for r in RUNS]
S_Q_SLOT = math.log(theta[1] / theta[0]) / math.log(RUNS[1]["Q_lpm"] / RUNS[0]["Q_lpm"])

# ASSUMED baseline dimensions [m] and Bajura & Jones (1976) coefficients on the (rho/2)(V1^2 - V2^2) basis (matching batt_manifold.py)
BASE = dict(d_riser=7e-3, pitch=24e-3, l_port=24e-3, w_in=4e-3, w_out=3e-3, h_f=4.5e-3, l_first=10.46e-3, l_slot=7.54e-3,
            k_s=1.0, k_c=2.0, K_IN=0.5, K_TURN=0.5, K_OUT=0.5, arrangement="U")


def dp_core(q, f):
    return A65 * f["mu"] / F65["mu"] * q + B65 * f["rho"] / F65["rho"] * q * q


def fric(V, Dh, L, f):
    """Friction drop [Pa], Churchill (1977), laminar to turbulent."""
    if V < 1e-9:
        return 0.0
    Re = f["rho"] * V * Dh / f["mu"]
    A = (2.457 * math.log(1 / (7 / Re) ** 0.9)) ** 16
    B = (37530 / Re) ** 16
    fd = 8 * ((8 / Re) ** 12 + (A + B) ** -1.5) ** (1 / 12)
    return fd * L / Dh * 0.5 * f["rho"] * V * V


def network(q, p_in, g, f):
    """Slot flows q[level, slot] (one column), inlet port static p_in, outlet port static 0 -> slot-law residuals, flows."""
    rho = f["rho"]
    A_r = math.pi * g["d_riser"] ** 2 / 4
    Q_mod = 2 * q.sum(axis=1)                                    # two mirrored columns
    # supply riser, level 0 next to the port
    p_sup, p, Q_above = np.zeros(3), p_in - fric(Q_mod.sum() / A_r, g["d_riser"], g["l_port"], f), Q_mod.sum()
    for k in range(3):
        V1, Q_above = Q_above / A_r, Q_above - Q_mod[k]
        V2 = Q_above / A_r
        dp_j = g["k_s"] * 0.5 * rho * (V1 ** 2 - V2 ** 2)
        p_sup[k] = p + 0.5 * dp_j
        p += dp_j - (fric(V2, g["d_riser"], g["pitch"], f) if k < 2 else 0.0)
    # return riser: U = port next to level 0 (flow 2 -> 0), Z = port beyond level 2 (flow 0 -> 2)
    order = (2, 1, 0) if g["arrangement"] == "U" else (0, 1, 2)
    p_ret, p, Q_cum = np.zeros(3), 0.0, 0.0
    for k in order:                                              # march downstream from an arbitrary zero, shift afterwards
        V1, Q_cum = Q_cum / A_r, Q_cum + Q_mod[k]
        V2 = Q_cum / A_r
        dp_j = g["k_c"] * 0.5 * rho * (V2 ** 2 - V1 ** 2)
        p_ret[k] = p - 0.5 * dp_j
        p -= dp_j + fric(V2, g["d_riser"], g["pitch"] if k != order[-1] else g["l_port"], f)
    p_ret -= p                                                   # outlet port = 0
    res = np.zeros((3, 3))
    for k in range(3):
        A_i = g["w_in"] * g["h_f"]
        Dh_i = 2 * g["w_in"] * g["h_f"] / (g["w_in"] + g["h_f"])
        Q_col = q[k].sum()
        u0 = Q_col / A_i
        p, Q_left = p_sup[k] - (1 + g["K_TURN"]) * 0.5 * rho * u0 ** 2 - fric(u0, Dh_i, g["l_first"], f), Q_col
        p_s = np.zeros(3)
        for j in range(3):
            V1, Q_left = Q_left / A_i, Q_left - q[k, j]
            V2 = Q_left / A_i
            dp_j = g["k_s"] * 0.5 * rho * (V1 ** 2 - V2 ** 2)
            p_s[j] = p + 0.5 * dp_j
            p += dp_j - (fric(V2, Dh_i, g["l_slot"], f) if j < 2 else 0.0)
        A_o = g["w_out"] * g["h_f"]
        Dh_o = 2 * g["w_out"] * g["h_f"] / (g["w_out"] + g["h_f"])
        p_r = np.zeros(3)
        for share in (0.5, 1.0):                                  # end finger gets q/2 per slot, middle finger q (both columns)
            seg, p, Q_cum = np.zeros(3), 0.0, 0.0
            for j in range(3):                                   # outlet header lies beyond slot 2
                V1, Q_cum = Q_cum / A_o, Q_cum + share * q[k, j]
                V2 = Q_cum / A_o
                dp_j = g["k_c"] * 0.5 * rho * (V2 ** 2 - V1 ** 2)
                seg[j] = p - 0.5 * dp_j
                p -= dp_j + fric(V2, Dh_o, g["l_slot"] if j < 2 else g["l_first"], f)
            p_r += 0.5 * (seg - p + p_ret[k] + g["K_OUT"] * 0.5 * rho * (Q_cum / A_o) ** 2)
        for j in range(3):
            u = q[k, j] / A_SLOT
            res[k, j] = p_s[j] - p_r[j] - dp_core(q[k, j], f) - (1 + g["K_IN"]) * 0.5 * rho * u * u
    return res, Q_mod


def solve(T_in, **kw):
    g, f = dict(BASE, **kw), fluids.ac110(T_in)
    q0 = Q_TOT / 18

    def eq(z):
        q = z[:9].reshape(3, 3) * q0
        res, Q_mod = network(q, z[9] * 1e3, g, f)
        return np.append(res.ravel() / 1e3, Q_mod.sum() / Q_TOT - 1)
    z = fsolve(eq, np.append(np.ones(9), 10.0), xtol=1e-12)
    q = z[:9].reshape(3, 3) * q0
    res, Q_mod = network(q, z[9] * 1e3, g, f)
    # self-check: network equations solved and mass conserved (ports, modules, 18 slots)
    assert np.abs(res).max() < 0.1 and (q > 0).all(), "network not solved"
    assert abs(2 * q.sum() / Q_TOT - 1) < 1e-8 and abs(Q_mod.sum() / Q_TOT - 1) < 1e-8, "mass not conserved"
    r = q / q0
    return dict(slot_flow_rel=r.tolist(), module_flow_rel=(Q_mod / (Q_TOT / 3)).tolist(), q_min_rel=float(r.min()),
                q_max_rel=float(r.max()), max_over_min=float(r.max() / r.min()), cov=float(r.std() / r.mean()),
                module_max_over_min=float(Q_mod.max() / Q_mod.min()),
                worst_slot=dict(level=int(np.unravel_index(r.argmin(), r.shape)[0]), slot=int(np.unravel_index(r.argmin(), r.shape)[1])),
                dp_total=float(z[9] * 1e3), dp_core_nom=float(dp_core(q0, f)),
                dp_manifold=float(z[9] * 1e3 - dp_core(q0, f)),
                u_riser=float(Q_TOT / (math.pi * g["d_riser"] ** 2 / 4)))


def tj_penalty(sol, Tj, T_in):
    th = Tj - T_in
    return dict(dTj_worst=th * (sol["q_min_rel"] ** S_Q_SLOT - 1), dTj_best=th * (sol["q_max_rel"] ** S_Q_SLOT - 1),
                Tj_worst=T_in + th * sol["q_min_rel"] ** S_Q_SLOT)


SENS = {"riser bore 10 mm": dict(d_riser=10e-3), "riser bore 12 mm": dict(d_riser=12e-3), "riser bore 16 mm": dict(d_riser=16e-3),
        "finger height 3.5 mm": dict(h_f=3.5e-3), "finger height 6 mm": dict(h_f=6e-3), "finger height 8 mm": dict(h_f=8e-3),
        "junctions k_s 0.5, k_c 1.0 (low loss)": dict(k_s=0.5, k_c=1.0),
        "junctions k_s 0.8, k_c 2.0 (partial rec)": dict(k_s=0.8, k_c=2.0),
        "junctions k_s 1.0, k_c 2.6 (high loss)": dict(k_s=1.0, k_c=2.6),
        "slot entry K 0.2": dict(K_IN=0.2), "slot entry K 1.0": dict(K_IN=1.0), "Z arrangement": dict(arrangement="Z"),
        "enlarged (riser 12, fingers 6 mm high)": dict(d_riser=12e-3, h_f=6e-3),
        "enlarged (riser 16, fingers 8 mm high)": dict(d_riser=16e-3, h_f=8e-3)}


def packaging_check(pitch_mm=24.0, t_floor_mm=1.5, t_wall_mm=2.0, seal_land_mm=2.5,
                    module_stack_mm=8.6, x_width_mm=36.0, concept_flange_y_mm=9.0):
    """Check whether enlarged riser bores and finger heights fit the 24 mm vertical module pitch and 36 mm x-width
    of the concept stack (make_jetc_views_fig.py: 1.0 mm cover + 4.0 mm gyroid + 3.0 mm Cu + 0.6 mm die = 8.6 mm above
    the finger cavity; risers run vertically along z through the front/back manifold flanges, x-width 36 mm, concept
    y-flange 9 mm).  Assumptions: 1.5 mm manifold floor wall, 2.0 mm riser wall, 2.5 mm/side O-ring gland if sealed
    between stacked blocks (0 mm if brazed/printed monolithic)."""
    rows = {}
    for lab, d_r, h_f in (("baseline 7 / 4.5 mm", 7.0, 4.5), ("enlarged 12 / 6 mm", 12.0, 6.0),
                          ("enlarged 16 / 8 mm", 16.0, 8.0)):
        stack_z = t_floor_mm + h_f + module_stack_mm
        clear_z = pitch_mm - stack_z
        boss_brazed = d_r + 2 * t_wall_mm
        boss_oring = d_r + 2 * (t_wall_mm + seal_land_mm)
        rows[lab] = dict(
            d_riser_mm=d_r, h_f_mm=h_f, stack_z_mm=stack_z, die_clearance_z_mm=clear_z,
            boss_od_brazed_mm=boss_brazed, boss_od_oring_mm=boss_oring,
            fits_x_width_oring=boss_oring <= x_width_mm,
            flange_y_overhang_brazed_mm=max(0.0, boss_brazed - concept_flange_y_mm),
            flange_y_overhang_oring_mm=max(0.0, boss_oring - concept_flange_y_mm),
            fits_if_side_by_side_on_24mm_pitch=boss_brazed <= pitch_mm,
            fits_if_side_by_side_oring_on_24mm_pitch=boss_oring <= pitch_mm,
        )
    return dict(assumptions=dict(pitch_mm=pitch_mm, t_floor_mm=t_floor_mm, t_wall_mm=t_wall_mm,
                                 seal_land_mm=seal_land_mm, module_stack_mm=module_stack_mm,
                                 x_width_mm=x_width_mm, concept_flange_y_mm=concept_flange_y_mm),
                configs=rows)


def main():
    loop = R("phase2", "total_design", "loop_model.json")["best"]
    out = dict(assumed=BASE, slot_law=dict(a=float(A65), b=float(B65), T_ref=65.0,
                                           fit_err=[float(dp_core(x, F65) / (r["dp_kPa"] * 1e3) - 1) for x, r in zip(q_cfd, RUNS)]),
               S_q_slot=S_Q_SLOT, packaging=packaging_check(), points={})
    print(f"slot law fit error {', '.join(f'{e*100:+.1f} %' for e in out['slot_law']['fit_err'])}; T_j slot-flow exponent {S_Q_SLOT:.3f}")
    for lab, key in (("sizing 100 kW / 40 C", "peak_40"), ("150 kW / 40 C", "p150_40")):
        T_in, Tj = loop[key]["T_inv_in"], loop[key]["Tj_inv"]
        rows = {}
        for name, kw in dict({"baseline (concept dimensions)": {}}, **SENS).items():
            s = solve(T_in, **kw)
            rows[name] = dict(s, **tj_penalty(s, Tj, T_in))
        out["points"][key] = dict(T_in=T_in, Tj=Tj, cases=rows)
        print(f"{lab}: T_in {T_in:.1f} C, T_j (equal slot flow) {Tj:.1f} C")
        for name, s in rows.items():
            print(f"  {name:40s} slot q {s['q_min_rel']:.3f}-{s['q_max_rel']:.3f} max/min {s['max_over_min']:.3f} CoV {s['cov']*100:5.2f} % "
                  f"modules {s['module_max_over_min']:.3f} | manifold dp {s['dp_manifold']/1e3:5.2f} kPa (total {s['dp_total']/1e3:5.2f}) "
                  f"| T_j worst {s['Tj_worst']:.1f} ({s['dTj_worst']:+.1f} K)")
        b = rows["baseline (concept dimensions)"]
        print("  baseline slot flows (level 0 = at the ports; slot 0 = next to the inlet header):",
              np.round(b["slot_flow_rel"], 3).tolist())
    projpaths.dump(out, os.path.join(ROOT, "results", "phase2", "total_design", "inverter_manifold_model.json"))
    print("-> results/phase2/total_design/inverter_manifold_model.json")


if __name__ == "__main__":
    main()
