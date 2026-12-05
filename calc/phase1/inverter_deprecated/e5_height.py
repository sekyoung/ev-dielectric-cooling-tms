"""E5 = E3 (subcooled R-1336mzz(Z), 1 mm slot segments only over the dies, DOE flow cap) with a lower pin/confinement
height H and/or a different Cu spreader t_s (1-6 mm), to lift the limiting channel-flow zone around the die (D25).
E7 = H 4 mm with t_s 6 mm: the thicker spreader lowers the peak base flux (E6, partition lanes, did the opposite).

Per (H, t_s): the Phase 1.5 D model (model.evaluate_D: Cooper nucleate boiling, fin efficiency) gives h_b for the M2 pin
geometry (d 2 mm, S_T 3 mm) at height H; the 3-D FD solve (ceramic-free split Cu spreader, t_s) gives T_j,max and the base
heat-flux map. CHF exactly as calc/phase1/inverter_deprecated/e3_e4_slots.py (Sung & Mudawar 2006 superposition; e2_hybrid_chf functions):
  jet zone    = Mudawar & Wadsworth at the E3 slot velocity (1.85 m/s, independent of H) vs the peak flux under the slots
  channel zone= Mudawar & Maddox at the frontal velocity (Q/4)/(H x 34 mm) (flow over the whole lane, conservative) or
                (Q/4)/(H x 15 mm) (flow kept over the three die bands), L = 7 mm, D = lane hydraulic diameter at H,
                vs the peak flux outside the slots; wetted-area basis (q_base h_tp/h_b) and flat basis.
dp = K_NOZ rho U_slot^2/2 + Gaddis-Gnielinski pin bank over 7.5 mm (die-band velocity, upper bound) + K_OUT rho v_out^2/2,
liquid at T_in. DOE: dp <= 10 kPa heat-sink share, hydraulic power for 10 L/min <= 2.3 W, gaps >= 1 mm (pins S_T - d = 1 mm).
Mudawar & Wadsworth range H 0.508-5.08 mm. Writes results/phase1/inverter_deprecated/e5_height.json. Run: .venv/bin/python calc/phase1/inverter_deprecated/e5_height.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import numpy as np
import CoolProp.CoolProp as CP
import model as M
import stack
import correlations as co
import fd_conduction as FD
import e2_hybrid_chf as E

ROOT = projpaths.ROOT
Qv = 10 / 3 * M.LPM
U_slot = Qv / (6 * 1e-3 * 5e-3)
L_ch = 7e-3
Rc, A_fp = M.conduction(stack.DBC_STACK)
dT_bulk = E.Q_MOD / (Qv * E.rf * E.cp)
out = dict(U_slot=U_slot, cases=[])
print(f"E3 slots at the DOE cap: U_slot {U_slot:.2f} m/s; bulk heating {dT_bulk:.1f} K")
print("| H [mm] | t_s [mm] | h_b [W/m2K] | T_j,max [C] | q peak in/out of slots [W/cm2] | dp [kPa] | P_hyd [W] | "
      "dT_sub | jet zone wet | channel zone wet (34 mm / band) | channel flat (34/band) | limiting wet |")
for H in (6e-3, 5e-3, 4e-3, 3e-3, 2e-3):
    g = dict(E.g, Hf=H)
    r = M.evaluate_D(g, M.BASIS, Rc, A_fp, 0.8e-3, fluid=E.Z, Tsat=E.Ts, transport=E.tr)
    wet = r["info"]["h_tp"] / r["hb"]
    pin = M.circ_pin(g["d"])
    D_ch = 2 * H * 34e-3 / (H + 34e-3)
    for ts in (3.0, 2.0, 1.0, 4.0, 5.0, 6.0):          # 4-6 mm added 11-09 (E7: thicker spreader lowers the peak flux)
        fd = FD.solve(r["hb"], 0.5, 4, layers=FD.ceramic_free_layers(ts), split_gap=(14.0, 16.0))
        q, xc, yc = fd["q_base"], fd["xc_mm"], fd["yc_mm"]
        in_y = np.zeros(yc.size, bool)
        for y0, y1 in FD.DIES_Y:
            in_y |= (yc > y0) & (yc < y1)
        under = np.zeros(xc.size, bool)
        for xs in E.P15.SLOTS_X:
            under |= np.abs(xc - xs) <= 0.5
        fp = np.outer(under, in_y)
        q_in, q_out = q[fp].max(), q[~fp].max()
        Tj = E.Ts + M.BASIS["Q_die"] * fd["R_fd"] * 1e-6 / M.A_DIE
        case = dict(H=H, t_s=ts, h_b=r["hb"], wet=wet, Tj=Tj, q_in=float(q_in), q_out=float(q_out), rows=[])
        for dT in (20, 30, 40):
            T_in = E.Ts - dT
            rho = CP.PropsSI("D", "T", T_in + 273.15, "P", E.s["p"], E.Z)
            mu = E.P15.FLUIDS[E.Z]["tr"](T_in)["mu_l"]
            vmax = co.staggered_vmax((Qv / 4) / (H * 15e-3), pin["w"], g["ST"], g["SL"])
            dp = (M.K_NOZ * rho * U_slot ** 2 / 2
                  + co.gaddis_gnielinski_dp(vmax, pin["Dh"], g["ST"], g["SL"], 7.5e-3 / g["SL"], rho, mu, mu)
                  + M.K_OUT * rho * ((Qv / 2) / (1e-3 * 34e-3)) ** 2 / 2)
            dT_out = max(dT - dT_bulk, 0.0)
            qj = E.chf_jet(U_slot, dT)
            qc34 = E.chf_ch((Qv / 4) / (H * 34e-3), dT_out, L_ch, D_ch)
            qcb = E.chf_ch((Qv / 4) / (H * 15e-3), dT_out, L_ch, D_ch)
            row = dict(dT_sub=dT, T_in=T_in, dp=dp, P_hyd=dp * 10 * M.LPM, jet_wet=qj / (q_in * wet), jet_flat=qj / q_in,
                       ch34_wet=qc34 / (q_out * wet), chb_wet=qcb / (q_out * wet), ch34_flat=qc34 / q_out,
                       chb_flat=qcb / q_out)
            row["lim_cons"] = min(row["jet_wet"], row["ch34_wet"])
            row["lim_band"] = min(row["jet_wet"], row["chb_wet"])
            case["rows"].append(row)
            print(f"| {H * 1e3:.0f} | {ts:.0f} | {r['hb']:.0f} | {Tj:.1f} | {q_in / 1e4:.0f} / {q_out / 1e4:.0f} | {dp / 1e3:.2f} | "
                  f"{row['P_hyd']:.2f} | {dT} | {row['jet_wet']:.2f} | {row['ch34_wet']:.2f} / {row['chb_wet']:.2f} | "
                  f"{row['ch34_flat']:.2f} / {row['chb_flat']:.2f} | {row['lim_cons']:.2f}-{row['lim_band']:.2f} |")
        out["cases"].append(case)
json.dump(out, open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "e5_height.json"), "w"), indent=1)
