"""E6 = E5 (subcooled R-1336mzz(Z), 1 mm slot segments only over the dies, DOE flow cap, package E) with partition ribs
that form one 5 mm flow lane over each die row, so the slot flow cannot spread over the module width (the limit of E3/E5
was the channel-flow zone around the die, with the flow spreading over the lane: calc/phase1/inverter_deprecated/estimates_tbd.py).

Per (H, t_s): lane = 5 mm wide (die width), one 2 mm pin column per lane (gaps 1.5 mm to the ribs, D9 rule met), pins
at S_L 2.6 mm (M2), height H. Boiling h_b of the lane from model.evaluate_D (Cooper, fin efficiency) with transverse
pitch 5 mm. 3-D FD with an h_b MAP: h_b in the three lanes (y = die rows +/- 2.5 mm, all x), ~0 under the ribs and the
outer strips (uncooled from below: conservative, the ribs' own wetted walls are not credited). CHF exactly as
e3_e4_slots / e5_height (Sung & Mudawar 2006 superposition, e2_hybrid_chf functions): jet zone at the E3 slot velocity
vs the peak flux under the slots; channel zone at the lane velocity (Q/4)/(H x 15 mm) and the lane hydraulic diameter
vs the peak flux elsewhere; wetted-area basis (q h_tp/h_b). dp = slot + pin column (Gaddis-Gnielinski, S_T = 5 mm) over
7.5 mm + outlet; DOE heat-sink share 10 kPa. Writes results/phase1/inverter_deprecated/e6_lanes.json. Run: .venv/bin/python calc/phase1/inverter_deprecated/e6_lanes.py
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
W_LANE = 5e-3
Rc, A_fp = M.conduction(stack.DBC_STACK)
dT_bulk = E.Q_MOD / (Qv * E.rf * E.cp)
Y_C = [(y0 + y1) / 2 for y0, y1 in FD.DIES_Y]
out = dict(U_slot=U_slot, cases=[])
print("| H | t_s | h_b lane | T_j,max | q peak slot/lane [W/cm2] | dp [kPa] | P_hyd [W] | dT_sub | jet wet | channel wet | channel flat |")
for H in (4e-3, 3e-3):
    g = dict(E.g, ST=W_LANE, Hf=H)
    r = M.evaluate_D(g, M.BASIS, Rc, A_fp, 0.8e-3, fluid=E.Z, Tsat=E.Ts, transport=E.tr)
    wet = r["info"]["h_tp"] / r["hb"]
    pin = M.circ_pin(g["d"])
    D_lane = 2 * W_LANE * H / (W_LANE + H)
    for ts in (3.0, 4.0, 5.0):
        probe = FD.solve(r["hb"], 0.5, 4, layers=FD.ceramic_free_layers(ts), split_gap=(14.0, 16.0))
        xc, yc = probe["xc_mm"], probe["yc_mm"]
        lane_y = np.zeros(yc.size, bool)
        for y in Y_C:
            lane_y |= np.abs(yc - y) <= W_LANE * 1e3 / 2
        hbmap = np.where(np.outer(np.ones(xc.size, bool), lane_y), r["hb"], 1e-3)
        fd = FD.solve(hbmap, 0.5, 4, layers=FD.ceramic_free_layers(ts), split_gap=(14.0, 16.0))
        q = fd["q_base"]
        under = np.zeros(xc.size, bool)
        for xs in E.P15.SLOTS_X:
            under |= np.abs(xc - xs) <= 0.5
        in_die_y = np.zeros(yc.size, bool)
        for y0, y1 in FD.DIES_Y:
            in_die_y |= (yc > y0) & (yc < y1)
        fp = np.outer(under, in_die_y)
        q_in, q_out = q[fp].max(), q[~fp].max()
        Tj = E.Ts + M.BASIS["Q_die"] * fd["R_fd"] * 1e-6 / M.A_DIE
        U_lane = (Qv / 4) / (H * 3 * W_LANE)
        case = dict(H=H, t_s=ts, h_b=r["hb"], wet=wet, Tj=Tj, spread=(fd["R_fd"] - fd["R_fd_min"]) * 1e-6 * 113 / 25e-6,
                    q_in=float(q_in), q_out=float(q_out), energy_err=fd["energy_err"], U_lane=U_lane, rows=[])
        for dT in (20, 30, 40):
            T_in = E.Ts - dT
            rho = CP.PropsSI("D", "T", T_in + 273.15, "P", E.s["p"], E.Z)
            mu = E.P15.FLUIDS[E.Z]["tr"](T_in)["mu_l"]
            vmax = co.staggered_vmax(U_lane, pin["w"], W_LANE, g["SL"])
            dp = (M.K_NOZ * rho * U_slot ** 2 / 2
                  + co.gaddis_gnielinski_dp(vmax, pin["Dh"], W_LANE, g["SL"], 7.5e-3 / g["SL"], rho, mu, mu)
                  + M.K_OUT * rho * ((Qv / 2) / (1e-3 * 34e-3)) ** 2 / 2)
            dT_out = max(dT - dT_bulk, 0.0)
            qj, qc = E.chf_jet(U_slot, dT), E.chf_ch(U_lane, dT_out, 7e-3, D_lane)
            row = dict(dT_sub=dT, T_in=T_in, dp=dp, P_hyd=dp * 10 * M.LPM, jet_wet=qj / (q_in * wet),
                       ch_wet=qc / (q_out * wet), ch_flat=qc / q_out)
            row["lim"] = min(row["jet_wet"], row["ch_wet"])
            case["rows"].append(row)
            print(f"| {H * 1e3:.0f} | {ts:.0f} | {r['hb']:.0f} | {Tj:.1f} | {q_in / 1e4:.0f}/{q_out / 1e4:.0f} | {dp / 1e3:.2f} | "
                  f"{row['P_hyd']:.2f} | {dT} | {row['jet_wet']:.2f} | {row['ch_wet']:.2f} | {row['ch_flat']:.2f} |")
        out["cases"].append(case)
json.dump(out, open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "e6_lanes.json"), "w"), indent=1)
