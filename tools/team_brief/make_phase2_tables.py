"""Macros and tables for the PR2 deck (report/team_brief/2026_11_16_PR2/PR2_talk.tex; the phase2 TeX report was converted to report/phase2/total_design, report/phase1/battery, report/phase1/motor on 2026-11-20) from results/phase1/total_design_deprecated/phase2_loop.json and results/phase1/battery/cfd_batt.json.
Writes report/team_brief/2026_11_16_PR2/tables/p2_macros.tex and tab_*.tex. Values missing from the JSON print as TBD.
Run: .venv/bin/python tools/team_brief/make_phase2_tables.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os

ROOT = projpaths.ROOT
OUT = os.path.join(ROOT, "report", "team_brief", "2026_11_16_PR2", "tables")
os.makedirs(OUT, exist_ok=True)
L = json.load(open(os.path.join(ROOT, "results", "phase1", "total_design_deprecated", "phase2_loop.json")))
CB = json.load(open(os.path.join(ROOT, "results", "phase1", "battery", "cfd_batt.json"))) if os.path.exists(os.path.join(ROOT, "results", "phase1", "battery", "cfd_batt.json")) else {}
M = []


def mac(name, val, fmt="{:.1f}"):
    s = "TBD" if val is None else (fmt.format(val) if not isinstance(val, str) else val)
    M.append(f"\\newcommand{{\\{name}}}{{{s}}}")


CASE = {"peak_25": "PkA", "peak_40": "PkB", "cont_25": "CoA", "cont_40": "CoB", "p150_25": "HfA", "p150_40": "HfB"}
for key, tag in CASE.items():
    b = L["best"][key]
    mac(f"x{tag}", b["x"], "{:.2f}")
    for q in ("Q_inv", "Q_mot", "Q_batt", "Q_tot", "Q_rad", "Q_ch"):
        mac(q.replace("_", "") + tag, b[q] / 1e3, "{:.2f}")
    for t in ("T_bat_in", "T_inv_in", "T_inv_out", "T_mot_out", "T_rad_out", "T_ch_out", "Tj_inv"):
        mac(t.replace("_", "") + tag, b[t])
    mac(f"Wcomp{tag}", b["W_comp"], "{:,.0f}")
    mac(f"Wpump{tag}", b["W_pump"], "{:.1f}")
    for part in ("battery", "inverter", "inverter_core", "piping", "motor_spray", "radiator", "branch_motor_rad", "branch_chiller", "valve", "total"):
        mac("dp" + part.replace("_", "") + tag, b["dp"][part] / 1e3)
    mac(f"balErr{tag}", 100 * b["balance_err"], "{:+.2f}")
bt = L["best"]["cont_25"]["battery"]
bp = L["best"]["peak_25"]["battery"]
mac("battH", bt["h"], "{:.0f}")
mac("battRe", bt["Re_gap"], "{:.1f}")
mac("battU", bt["u_gap"] * 1e3, "{:.1f}")
mac("battRiseCo", bt["dT_fluid"])
mac("battRisePk", bp["dT_fluid"])
mac("battConvCo", bt["dT_conv"], "{:.2f}")
mac("battConvPk", bp["dT_conv"], "{:.2f}")
mac("battSurfCo", bt["T_surf_max"])
mac("battSurfPk", bp["T_surf_max"])
mac("battQfCo", bt["q_face"], "{:.0f}")
mac("battQfPk", bp["q_face"], "{:.0f}")
mac("battDp", bt["dp"] / 1e3, "{:.2f}")
mac("battDpGap", bt["dp_gap"], "{:.2f}")
mac("battDTthirty", bp["dT_cell_30s_adiabatic"], "{:.2f}")
mac("noRadCh", L["sens"]["peak_no_radiator_Qch"] / 1e3, "{:.2f}")
mac("chSave", 100 * (1 - L["best"]["peak_40"]["Q_ch"] / L["sens"]["peak_no_radiator_Qch"]), "{:.0f}")
for k, tag in (("peak_40_UA250", "UAlo"), ("peak_40_UA360", "UAmid"), ("peak_40_UA500", "UAold"), ("peak_40_UA1000", "UAhi"),
               ("peak_40_eta092_Tbin35", "EtaTb"), ("peak_40_Tbin35", "Tb"), ("peak_40_eta092_UA600", "EtaTwo")):
    s = L["sens"].get(k)
    nf = "--"                                     # no feasible split ratio
    mac(f"sx{tag}", nf if s is None else s["x"], "{:.2f}")
    mac(f"sQrad{tag}", nf if s is None else s["Q_rad"] / 1e3)
    mac(f"sQch{tag}", nf if s is None else s["Q_ch"] / 1e3)
    mac(f"sTmo{tag}", nf if s is None else s["T_mot_out"])
mac("sEtaNone", "no feasible split" if L["sens"]["peak_40_eta092"] is None else "feasible")
# buoyancy estimate in the gaps (not modelled): Gr on D_h = 2g with the bulk rise, Ri = Gr / Re^2 (55 kW continuous)
import sys
sys.path.insert(0, os.path.join(ROOT, "calc"))
import fluids  # noqa: E402
pf = fluids.props("AC-110", 32.0)
for gap, tag in ((2e-3, "Two"), (4e-3, "Four")):
    Dh = 2 * gap
    u = (10 / 60000) / 178 / (0.173 * gap)
    Re = u * Dh / pf["nu"]
    Gr = 9.81 * 6.7e-4 * bt["dT_fluid"] * Dh ** 3 / pf["nu"] ** 2
    mac(f"Gr{tag}", Gr, "{:.0f}")
    mac(f"Ri{tag}", Gr / Re ** 2, "{:.0f}")
mac("nuThirtyTwo", pf["nu"] * 1e6, "{:.1f}")
mac("PrThirtyTwo", pf["Pr"], "{:.0f}")
for gk, tag in (("1mm", "One"), ("2mm", "Two")):
    r = L["sens"]["gap"][gk]
    mac(f"gapU{tag}", r["u"] * 1e3)
    mac(f"gapH{tag}", r["h_H1"], "{:.0f}")
    mac(f"gapConv{tag}", r["dT_conv_H1"], "{:.2f}")
    mac(f"gapDp{tag}", r["dp_gap"], "{:.0f}")
    mac(f"gapFlowPlus{tag}", 100 * (r["flow_plus"] - 1), "{:+.0f}")
    mac(f"gapFlowMinus{tag}", 100 * (r["flow_minus"] - 1), "{:+.0f}")
mac("gapRise", L["sens"]["gap"]["2mm"]["dT_fluid"])
for kk, tag in (("100kW", "Hund"), ("150kW", "OneFifty")):
    r = L["sens"]["doe2024"][kk]
    mac(f"doeQdie{tag}", r["Q_die"], "{:.0f}")
    mac(f"doeTjSixFive{tag}", r["Tj_in65"])
    mac(f"doeTjLoop{tag}", r["Tj_in_cont"])
f_ = L["sens"]["usabc_fastcharge"]
mac("fcP", f_["P"] / 1e3, "{:.0f}")
pp = L["sens"]["p150_batt_pulse"]
mac("pulseI", pp["I"], "{:.0f}")
mac("pulseQ", pp["Q_batt"] / 1e3)
mac("pulseDT", pp["dT_30s_full"], "{:.2f}")
# separate-loop baseline (calc/phase1/total_design_deprecated/separate_baseline.py, D54) and the motor-jacket check (calc/phase1/motor/motor_jacket_check.py, D53)
SB = json.load(open(os.path.join(ROOT, "results", "phase1", "total_design_deprecated", "separate_baseline.json")))
for key, tag in CASE.items():
    i_, s_ = SB["points"][key]["integrated"], SB["points"][key]["separate"]
    mac(f"sepQch{tag}", s_["Q_ch"] / 1e3, "{:.2f}")
    mac(f"sepQrad{tag}", s_["Q_rad"] / 1e3, "{:.2f}")
    mac(f"sepWcomp{tag}", s_["W_comp"], "{:,.0f}")
    mac(f"sepWpump{tag}", s_["W_pump"], "{:.0f}")
    mac(f"sepAux{tag}", s_["aux"], "{:,.0f}")
    mac(f"intAux{tag}", i_["aux"], "{:,.0f}")
    mac(f"sepTj{tag}", s_["Tj"])
    mac(f"sepTii{tag}", s_["T_inv_in"])
    mac(f"sepTmo{tag}", s_["T_mot_out"])
    mac(f"auxDiff{tag}", i_["aux"] - s_["aux"], "{:+,.0f}")
    mac(f"tjDiff{tag}", i_["Tj"] - s_["Tj"], "{:+.1f}")
    mac(f"tjGain{tag}", s_["Tj"] - i_["Tj"], "{:.0f}")
    mac(f"auxAbs{tag}", abs(i_["aux"] - s_["aux"]) / 1e3, "{:.1f}")
for k, tag in (("integrated", "Int"), ("separate", "Sep")):
    mac(f"parts{tag}", SB["parts"][k]["total"], "{:.0f}")
    mac(f"mParts{tag}", SB["mass"][k]["parts"])
    mac(f"fluidL{tag}", SB["mass"][k]["fluid_L"])
    mac(f"fluidKg{tag}", SB["mass"][k]["fluid_kg"])
mac("massDiff", SB["mass"]["separate"]["total_diff_basis"] - SB["mass"]["integrated"]["total_diff_basis"])
MJ = json.load(open(os.path.join(ROOT, "results", "phase1", "motor", "motor_jacket_check.json")))["cases"]
for k, tag in (("WEG_10.0", "Weg"), ("AC-110_10.0", "Oil"), ("AC-110_3.8", "OilB")):
    mac(f"mjRe{tag}", MJ[k]["Re"], "{:,.0f}")
    mac(f"mjH{tag}", MJ[k]["h"], "{:,.0f}")
    mac(f"mjHup{tag}", MJ[k]["h_upper"], "{:,.0f}")
    mac(f"mjDT{tag}", MJ[k]["dT_wall"], "{:,.0f}")
    mac(f"mjDTup{tag}", MJ[k]["dT_wall_upper"], "{:,.0f}")
mac("fcI", f_["I"], "{:.0f}")
mac("fcC", f_["C_rate"], "{:.1f}")
mac("fcQ", f_["Q_batt"] / 1e3, "{:.0f}")
import math as _m
for key, tag in CASE.items():
    bb = L["best"][key]
    mac(f"flowRad{tag}", 10 * bb["x"])
    mac(f"flowCh{tag}", 10 * (1 - bb["x"]))
bb = L["best"]["peak_25"]                       # worked radiator example (epsilon-NTU) at 100 kW, 25 C
Cb = bb["Q_rad"] / (bb["T_mot_out"] - bb["T_rad_out"])
mac("exC", Cb, "{:.0f}")
mac("exNTU", L["assumptions"]["UA_rad"] / Cb, "{:.2f}")
mac("exEps", 1 - _m.exp(-L["assumptions"]["UA_rad"] / Cb), "{:.3f}")
a = L["assumptions"]
mac("TjFtwoSixFive", a["Tj_F2_65"])
mac("dTjdTin", a["dTj_dTin"], "{:.2f}")
mac("UArad", a["UA_rad"], "{:.0f}")

# battery-gap CFD
for k, tag in (("P2", "Ptwo"), ("P4", "Pfour"), ("R4", "Rfour"), ("W4", "Wfour"), ("W4_coarse", "Wcoarse"), ("P2g", "Ptwog"),
               ("W4g", "Wfourg"), ("P2v", "Ptwov"), ("S2", "Stwo"), ("F2", "Ftwo")):
    r = CB.get(k)
    g = (lambda f, fmt="{:.2f}": mac(f"cb{f}{tag}", None if r is None else r[{"Rise": "bulk_rise", "Max": "face_max",
         "Mean": "face_mean", "Min": "face_min", "Spread": "face_spread", "Wall": "wall_minus_outlet", "H": "h_eff",
         "Dp": "dp", "Err": "energy_err", "Cells": "cells", "It": "iterations", "Conv": "Tmax_change_last200"}[f]], fmt))
    for f in ("Rise", "Max", "Mean", "Min", "Spread", "Wall"):
        g(f)
    g("H", "{:.0f}")
    g("Dp", "{:.1f}")
    mac(f"cbErr{tag}", None if r is None else 100 * r["energy_err"], "{:+.2f}")
    mac(f"cbCells{tag}", None if r is None else r["cells"] / 1e6, "{:.2f}")
    mac(f"cbIt{tag}", None if r is None else r["iterations"], "{:.0f}")
    mac(f"cbConv{tag}", None if r is None else r["Tmax_change_last200"], "{:.0e}")
    mac(f"cbMaxPk{tag}", None if r is None else r["face_max"] * r["scale_peak"], "{:.1f}")
    mac(f"cbMaxSc{tag}", None if r is None else r["face_max_scaled"], "{:.2f}")
p2 = CB.get("P2v")
mac("cbHfd", None if p2 is None else p2["h_fd"], "{:.0f}")
mac("cbHanalytic", None if p2 is None else p2["h_analytic_H1"], "{:.0f}")
mac("cbHerr", None if p2 is None else 100 * p2["h_vs_analytic"], "{:+.1f}")
for f in ("R4", "W4"):
    c = CB.get(f"{f}_vs_P4")
    tag = {"R4": "Rfour", "W4": "Wfour"}[f]
    mac(f"cbdT{tag}", None if c is None else c["dTmax"], "{:+.2f}")
    mac(f"cbdTrel{tag}", None if c is None else 100 * c["dTmax_rel"], "{:+.1f}")
    mac(f"cbdS{tag}", None if c is None else 100 * c["dspread_rel"], "{:+.1f}")
    mac(f"cbdP{tag}", None if c is None else c["dp_ratio"], "{:.2f}")
for g, tag in (("P2g_vs_P2", "Ptwo"), ("W4g_vs_W4", "Wfour")):
    c = CB.get(g)
    mac(f"cbBuoy{tag}", None if c is None else c["dTmax"], "{:+.3f}")
for a_, b_, tag in (("W4", "P2", "WvsP"), ("R4", "P2", "RvsP"), ("S2", "P2", "SvsP"), ("S2", "F2", "SvsF"), ("F2", "P2", "FvsP"),
                    ("S2", "W4", "SvsW")):
    A_, B_ = CB.get(a_), CB.get(b_)
    mac(f"cbd{tag}", None if (A_ is None or B_ is None) else A_["face_max"] - B_["face_max"], "{:+.2f}")
    mac(f"cbdS{tag}", None if (A_ is None or B_ is None) else A_["face_spread"] - B_["face_spread"], "{:+.2f}")
    mac(f"cbdAbs{tag}", None if (A_ is None or B_ is None) else abs(A_["face_max"] - B_["face_max"]), "{:.2f}")
    mac(f"cbdSAbs{tag}", None if (A_ is None or B_ is None) else abs(A_["face_spread"] - B_["face_spread"]), "{:.2f}")
    mac(f"cbdSc{tag}", None if (A_ is None or B_ is None) else A_["face_max_scaled"] - B_["face_max_scaled"], "{:+.2f}")
    mac(f"cbdSSc{tag}", None if (A_ is None or B_ is None) else A_["face_spread_scaled"] - B_["face_spread_scaled"], "{:+.2f}")
mw = CB.get("mesh_W4")
mac("cbMeshdT", None if mw is None else mw["dTmax"], "{:+.3f}")
mac("cbMeshdP", None if mw is None else 100 * mw["dp_rel"], "{:+.1f}")
open(os.path.join(OUT, "p2_macros.tex"), "w").write("% generated by tools/team_brief/make_phase2_tables.py -- do not edit\n" + "\n".join(M) + "\n")

# heat-balance table (four operating points)
rows = [("Heat inverter / motor / battery [kW]", lambda b: f"{b['Q_inv']/1e3:.2f} / {b['Q_mot']/1e3:.2f} / {b['Q_batt']/1e3:.2f}"),
        ("Total heat [kW]", lambda b: f"{b['Q_tot']/1e3:.2f}"),
        ("Split ratio $x$ (motor $\\rightarrow$ radiator)", lambda b: f"{b['x']:.2f}"),
        ("Battery in $\\rightarrow$ inverter in [\\textdegree C]", lambda b: f"{b['T_bat_in']:.1f} $\\rightarrow$ {b['T_inv_in']:.1f}"),
        ("Inverter out / motor out [\\textdegree C]", lambda b: f"{b['T_inv_out']:.1f} / {b['T_mot_out']:.1f}"),
        ("Radiator out / chiller out [\\textdegree C]", lambda b: f"{b['T_rad_out']:.1f} / " + ("off" if b['Q_ch'] == 0 else f"{b['T_ch_out']:.1f}")),
        ("Radiator / chiller duty [kW]", lambda b: f"{b['Q_rad']/1e3:.2f} / {b['Q_ch']/1e3:.2f}"),
        ("Compressor power [W]", lambda b: f"{b['W_comp']:,.0f}"),
        ("Inverter $T_{j,max}$ (F-2 + E) [\\textdegree C]", lambda b: f"{b['Tj_inv']:.1f}"),
        ("Pump head [kPa] / electric power [W]", lambda b: f"{b['dp']['total']/1e3:.1f} / {b['W_pump']:.1f}"),
        ("Energy balance error [\\%]", lambda b: f"{100 * b['balance_err']:+.2f}" if b['Q_ch'] > 0 else "(chiller off)")]
order = ["peak_25", "peak_40", "cont_25", "cont_40", "p150_25", "p150_40"]
t = ["\\begin{tabular}{lcccccc}\\toprule",
     " & \\multicolumn{2}{c}{100\\,kW (peak as steady)} & \\multicolumn{2}{c}{55\\,kW continuous} & \\multicolumn{2}{c}{150\\,kW (DOE 2024)$^{a}$}\\\\",
     "\\cmidrule(lr){2-3}\\cmidrule(lr){4-5}\\cmidrule(lr){6-7}",
     "Ambient" + " & 25\\,\\textdegree C & 40\\,\\textdegree C" * 3 + "\\\\\\midrule"]
for name, fn in rows:
    t.append(name + " & " + " & ".join(fn(L["best"][k]) for k in order) + "\\\\")
t.append("\\bottomrule\\multicolumn{7}{l}{\\footnotesize $^{a}$ drive at 150\\,kW as steady; battery at its continuous heat (the 150\\,kW pulse lasts seconds, D53).}\\\\")
t.append("\\end{tabular}")
open(os.path.join(OUT, "tab_balance.tex"), "w").write("\n".join(t) + "\n")

# pressure-drop table
parts = [("Battery (gaps + ports)", "battery"), ("Inverter F-2 + manifold", "inverter"), ("Piping 6\\,m, 16\\,mm ID, fittings", "piping"),
         ("Branch 1: motor spray (orifice) + radiator 5\\,kPa $\\times x$", "branch_motor_rad"),
         ("\\quad of which motor spray (25 holes 1.2\\,mm)", "motor_spray"),
         ("Branch 2: chiller (30\\,kPa $\\times(1-x)$, assumed)", "branch_chiller"), ("Balancing valve", "valve"), ("Pump head", "total")]
t = ["\\begin{tabular}{lcccccc}\\toprule", "Term [kPa] & 100\\,kW, 25\\,\\textdegree C & 100\\,kW, 40\\,\\textdegree C & 55\\,kW, 25\\,\\textdegree C & 55\\,kW, 40\\,\\textdegree C & 150\\,kW, 25\\,\\textdegree C & 150\\,kW, 40\\,\\textdegree C\\\\\\midrule"]
for name, kk in parts:
    if kk == "total":
        t.append("\\midrule")
    t.append(name + " & " + " & ".join(f"{L['best'][k]['dp'][kk]/1e3:.1f}" for k in order) + "\\\\")
t.append("\\bottomrule\\end{tabular}")
open(os.path.join(OUT, "tab_dp.tex"), "w").write("\n".join(t) + "\n")

# separate vs integrated table
lab = {"peak_25": "100\\,kW, 25", "peak_40": "100\\,kW, 40", "cont_25": "55\\,kW, 25", "cont_40": "55\\,kW, 40",
       "p150_25": "150\\,kW, 25", "p150_40": "150\\,kW, 40"}
t = ["\\begin{tabular}{lcccccc}\\toprule",
     "Point [kW, \\textdegree C] & \\multicolumn{3}{c}{Integrated (one loop)} & \\multicolumn{3}{c}{Separate (drive + battery loops)}\\\\",
     "\\cmidrule(lr){2-4}\\cmidrule(lr){5-7}",
     " & chiller [kW] & aux.\\ [W] & $T_{j,max}$ & chiller [kW] & aux.\\ [W] & $T_{j,max}$\\\\\\midrule"]
for k in order:
    i_, s_ = SB["points"][k]["integrated"], SB["points"][k]["separate"]
    tj = f"{s_['Tj']:.1f}" + ("" if s_["Tj"] <= 150 else "$^{!}$")
    t.append(f"{lab[k]} & {i_['Q_ch']/1e3:.2f} & {i_['aux']:,.0f} & {i_['Tj']:.1f} & {s_['Q_ch']/1e3:.2f} & {s_['aux']:,.0f} & {tj}\\\\")
t.append("\\bottomrule\\multicolumn{7}{l}{\\footnotesize aux.\\ = compressor + pump(s) + radiator fan 0.3\\,kW; $^{!}$ above the 150\\,\\textdegree C design target.}\\\\")
t.append("\\end{tabular}")
open(os.path.join(OUT, "tab_separate.tex"), "w").write("\n".join(t) + "\n")

# battery CFD table
names = {"P2": "P2: plain 2\\,mm gap (design)", "P4": "P4: plain 4\\,mm gap", "R4": "R4: straight fins, 4\\,mm",
         "W4": "W4: asymmetric wavy fins, 4\\,mm", "W4_coarse": "W4, coarse mesh", "P2g": "P2 with gravity (upward flow)",
         "W4g": "W4 with gravity (upward flow)", "P2v": "P2v: validation (thin, poorly conducting can)",
         "S2": "S2: Suresh-type rippled walls, 2\\,mm (2-D)", "F2": "F2: flat 2\\,mm, 2-D reference"}
t = ["\\begin{tabular}{lccccccc}\\toprule",
     "Case & cells [M] & bulk rise & face $T_{max}$ & face $T_{max}$, full heat & face spread & energy & $\\Delta p$ [Pa]\\\\",
     " & & [K] & [K] & [K] & [K] & balance & \\\\\\midrule"]
for k in ("P2", "P4", "R4", "W4", "W4_coarse", "P2g", "W4g", "P2v", "S2", "F2"):
    r = CB.get(k)
    if r is None:
        t.append(names[k] + " & \\multicolumn{7}{c}{TBD}\\\\")
    else:
        t.append(f"{names[k]} & {r['cells']/1e6:.2f} & {r['bulk_rise']:.2f} & {r['face_max']:.2f} & {r['face_max_scaled']:.2f} & "
                 f"{r['face_spread']:.2f} & {100 * r['energy_err']:+.1f}\\,\\% & {r['dp']:.1f}\\\\")
t.append("\\bottomrule\\end{tabular}")
open(os.path.join(OUT, "tab_cfd_batt.tex"), "w").write("\n".join(t) + "\n")
print(f"wrote {len(M)} macros and 4 tables to {OUT}; CFD cases: {sorted(k for k in CB if '_' not in k or k == 'W4_coarse')}")
