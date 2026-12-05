"""Tables and macros for the report section "Additions of 2026-11-09" (report/phase1/inverter_deprecated, \\cref{sec:1109}).

Reads results/{wavy_check, tpms_check, e2_hybrid_chf, e3_e4_slots, e5_height, cfd_F, cfd_E3}.json and writes
report/phase1/inverter_deprecated/tables/s1109_macros.tex and tab_wavy.tex, tab_F.tex, tab_E.tex, tab_E5.tex. Values that depend on CFD runs
not yet finished are printed as TBD. Run after the calc scripts: .venv/bin/python tools/phase1/inverter_deprecated/make_tables_1109.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os

ROOT = projpaths.ROOT
T = os.path.join(ROOT, "report", "phase1", "inverter_deprecated", "tables")
J = lambda n: json.load(open(projpaths.res(n + ".json")))
TBD = "\\textcolor{red}{\\text{TBD}}"


def f(v, nd=1, pct=False, est=None):
    """CFD value if available; else the analytical estimate (calc/phase1/inverter_deprecated/estimates_tbd.py) as "value (TBD)"; else TBD."""
    if v is None or isinstance(v, str):
        if est is None:
            return TBD
        e = f"{est[0]:.{nd}f}--{est[1]:.{nd}f}" if isinstance(est, (list, tuple)) else f"{est:.{nd}f}"
        return e + "\\,\\textcolor{red}{\\text{(TBD)}}"
    return f"{100 * v:+.{nd}f}\\,\\%" if pct else f"{v:.{nd}f}"


wv, tp, e2, e34, e5 = J("wavy_check"), J("tpms_check"), J("e2_hybrid_chf"), J("e3_e4_slots"), J("e5_height")
cf = J("cfd_F") if os.path.exists(os.path.join(ROOT, "results", "phase1", "inverter", "cfd_F.json")) else {}
ce = J("cfd_E3") if os.path.exists(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "cfd_E3.json")) else {}
es = J("estimates_tbd") if os.path.exists(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "estimates_tbd.json")) else {}
eg, ee = es.get("gyroid", {}), es.get("e3", {})
get = lambda d, *k: (d.get(k[0]) if len(k) == 1 else get(d.get(k[0]), *k[1:])) if isinstance(d, dict) else None

inv = wv["inverter_lane"]
km = tp["kemerli"]
wi = tp["whatif_A_CF3"]
e2cap = [r for r in e2["rows"] if abs(r["Q_lpm"] - 10 / 3) < 1e-6]
e2r = {r["dT_sub"]: r for r in e2cap}
mac = {
    "wvRe": f(inv["Re"], 0), "wvLLth": f(inv["L_over_Lth"], 3), "wvhbs": f(inv["hb_straight"], 0),
    "wvhbA": f(inv["hb_A"], 0), "wvneed": f(inv["enhancement_needed"], 2),
    "wvgain": f(wv["paper"]["smooth_wavy_vs_straight_at_Vmax"]["h_ratio"], 2),
    "wvdp": f(wv["paper"]["smooth_wavy_vs_straight_at_Vmax"]["dp_ratio"], 2),
    "wvlam": f(wv["scaled_to_gap_rule"]["lambda_mm"], 0),
    "tpPassFive": f(tp["passage"]["phi=0.5,a=1.6mm"]["d_pass_mm"], 2), "tpPassFiveB": f(tp["passage"]["phi=0.5,a=1.8mm"]["d_pass_mm"], 2),
    "tpPassEight": f(tp["passage"]["phi=0.8,a=1.6mm"]["d_pass_mm"], 2), "tpPassEightB": f(tp["passage"]["phi=0.8,a=1.8mm"]["d_pass_mm"], 2),
    "tphb": f(km["hb_equiv"], 0), "tpratio": f(km["hb_ratio_to_A"], 2), "tpTj": f(wi["gyroid, Kemerli-level"]["Tj_fd"], 1),
    "tpTjm": f(wi["gyroid -25 %"]["Tj_fd"], 1), "tpTjA": f(wi["A pins (baseline)"]["Tj_fd"], 1),
    "eTsat": f(e2["Tsat"], 1), "ePsat": f(e2["p_bar"], 2), "eTjCF": f(e2["heat_flux"]["CF3"]["Tj"], 1),
    "eTjDBC": f(e2["heat_flux"]["DBC"]["Tj"], 1), "eqpk": f(e2["heat_flux"]["CF3"]["q_peak"] / 1e4, 0),
    "eqmean": f(e2["heat_flux"]["CF3"]["q_mean"] / 1e4, 1), "ezuber": f(e2["zuber_pool"] / 1e4, 1),
    "eUneedForty": f(e2["U_for_margin_1p5"]["dT40"]["wet"], 1), "eUneedTwenty": f(e2["U_for_margin_1p5"]["dT20"]["wet"], 1),
}
for name in ("F1_val", "F1", "F2"):
    r = cf.get(name) if isinstance(cf.get(name), dict) else {}
    key = {"F1_val": "Val", "F1": "One", "F2": "Two"}[name]
    if name == "F1_val":
        g = eg.get(name, {})
        mac.update({f"cf{key}h": f(r.get("h_K"), 0, est=g.get("h_K")), f"cf{key}err": f(r.get("h_K_vs_paper"), 1, pct=True),
                    f"cf{key}dp": f(r.get("dp"), 0, est=g.get("dp")), f"cf{key}dperr": f(r.get("dp_vs_paper"), 0, pct=True)})
    else:
        g = eg.get(name, {})
        mac.update({f"cf{key}hb": f(r.get("h_b"), 0, est=g.get("h_b")), f"cf{key}TjD": f(r.get("Tj_direct"), 1),
                    f"cf{key}TjR": f(r.get("Tj_ratio"), 1, est=g.get("Tj")),
                    f"cf{key}dp": f(None if not r else r.get("dp_lane") / 1e3, 2, est=g.get("dp_lane", 0) / 1e3 if g else None),
                    f"cf{key}ratio": f(r.get("hb_ratio_to_A_cfd"), 2, est=g.get("ratio_to_A_model")),
                    f"cf{key}hbM": f(r.get("h_b_model_basis"), 0), f"cf{key}TjM": f(r.get("Tj_ratio_model"), 1)})
        if g:
            mac[f"es{key}hbr"] = f(None, 0, est=g["h_b_range"]).replace("\\,\\textcolor{red}{\\text{(TBD)}}", "")
            if "Tj_range" in g:
                mac[f"es{key}Tjr"] = f(None, 1, est=g["Tj_range"]).replace("\\,\\textcolor{red}{\\text{(TBD)}}", "")
mac["cfgrid"] = f(cf.get("grid_F2_hb_change"), 1, pct=True)
for H in ("H6", "H4"):
    r = ce.get(H) if isinstance(ce.get(H), dict) else {}
    rows = {x["dT_sub"]: x for x in r.get("rows", [])}
    k = "Six" if H == "H6" else "Four"
    e = ee.get(H, {})
    rng = lambda key: (e["open_strip"][key], e["pins_to_slot"][key]) if e else None
    mac.update({f"ce{k}pos": f(r.get("position_between_bounds"), 2, est=rng("position")),
                f"ce{k}share": f(r.get("share_R_in_bands"), 2),
                f"ce{k}m": f(get(rows, 40, "margin_ch_cfd"), 2, est=rng("margin40"))})
with open(os.path.join(T, "s1109_macros.tex"), "w") as fh:
    fh.write("".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in mac.items()))

# wavy table
with open(os.path.join(T, "tab_wavy.tex"), "w") as fh:
    p0, p1 = wv["paper"]["V=0.0335"], wv["paper"]["V=0.3349"]
    fh.write("\\begin{tabular}{lrr}\n\\toprule\n & Chamanroy 2019 (water) & inverter lane (AC-110) \\\\\n\\midrule\n"
             f"Re & {p0['Re']:.0f}--{p1['Re']:.0f} & {inv['Re']:.0f} \\\\\nPr & {p1['Pr']:.1f} & {inv['Pr']:.1f} \\\\\n"
             f"Flow length / wavelengths & 100\\,mm / 10 & 30\\,mm / {inv['L_over_lambda_paper']:.0f} \\\\\n"
             f"$L/L_{{th}}$ & {p1['L_over_Lth']:.2f}--{p0['L_over_Lth']:.1f} & {inv['L_over_Lth']:.3f} \\\\\n"
             f"$h$ gain, smooth wavy vs straight & $\\times${mac['wvgain']} ($\\Delta p$ $\\times${mac['wvdp']}) & needed: $\\times${mac['wvneed']} \\\\\n"
             "\\bottomrule\n\\end{tabular}\n")

# F table, CFD rows in the same "model / CHT CFD" form as the A row: h_b = A's model h_b x CFD ratio / raw CHT h_b;
# T_j = model basis / A-ratio on A's CHT-corrected basis (direct in brackets). Until CFD: analytical estimate "(TBD)".
src = lambda n: "model\\textsuperscript{b} / CHT CFD" if isinstance(cf.get(n), dict) else "estimate (CFD not converged)"
hbcell = lambda k: f"{mac[f'cf{k}hbM']} / {mac[f'cf{k}hb']}" if "TBD" not in mac[f"cf{k}TjR"] else mac[f"cf{k}hb"]
tjcell = lambda k: (f"{mac[f'cf{k}TjM']} / {mac[f'cf{k}TjR']} ({mac[f'cf{k}TjD']})" if "TBD" not in mac[f"cf{k}TjR"]
                    else mac[f"cf{k}TjR"])
with open(os.path.join(T, "tab_F.tex"), "w") as fh:
    fh.write("\\begin{tabular}{llrrrr}\n\\toprule\nCase & Source & $h_b$ & $h_b/h_{b,A}$\\textsuperscript{a} & $T_{j,max}$ CF\\,3\\,mm & $\\Delta p$ lane \\\\\n"
             " & & W/m$^2$K & & \\textdegree C & kPa \\\\\n\\midrule\n"
             f"A pins (selected) & model / CHT CFD & 18428 / 14864 & 1 & {mac['tpTjA']} / 147.2 & 2.6 \\\\\n"
             f"F-1 as published (passage {mac['tpPassFive']}\\,mm) & Kemerli $h$, converted & {mac['tphb']} & {mac['tpratio']} & {mac['tpTj']} & -- \\\\\n"
             f"F-1 (a = 1.6\\,mm) & {src('F1')} & {hbcell('One')} & {mac['cfOneratio']} & {tjcell('One')} & {mac['cfOnedp']} \\\\\n"
             f"F-2 (a = 2.5\\,mm, passage 1.02\\,mm) & {src('F2')} & {hbcell('Two')} & {mac['cfTworatio']} & {tjcell('Two')} & {mac['cfTwodp']} \\\\\n"
             "\\bottomrule\n\\end{tabular}\n")

# E table (E2-E4 at 40 K, E5 best)
var = e34["variants"]
c5 = [c for c in e5["cases"] if abs(c["H"] - 4e-3) < 1e-9 and c["t_s"] == 3.0][0]
r5 = [x for x in c5["rows"] if x["dT_sub"] == 40][0]
with open(os.path.join(T, "tab_E.tex"), "w") as fh:
    fh.write("\\begin{tabular}{lrrrrrr}\n\\toprule\n"
             "Variant (40\\,K subcooling, DOE flow cap) & $U_{slot}$ & $\\Delta p$ & $P_{hyd}$ & jet zone & channel zone & $T_{j,max}$ \\\\\n"
             " & m/s & kPa & W & margin & margin (lane / band) & \\textdegree C \\\\\n\\midrule\n")
    labels = dict(E2="E2 slot over each die column, 34\\,mm", E3="E3 slots only over the dies",
                  E4a="E4a die-sized 5\\,mm nozzle", E4b="E4b three 1\\,mm slots per die")
    for k, lab in labels.items():
        r = [x for x in var[k]["rows"] if x["dT_sub"] == 40][0]
        fh.write(f"{lab} & {var[k]['U']:.2f} & {r['dp'] / 1e3:.1f} & {r['P_hyd']:.2f} & {r['jet_wet']:.2f} & "
                 f"{r['ch34_wet']:.2f} / {r['chband_wet']:.2f} & {e34['Tj_CF3']:.1f} \\\\\n")
    fh.write(f"E5 = E3 with 4\\,mm pins & {e5['U_slot']:.2f} & {r5['dp'] / 1e3:.1f} & {r5['P_hyd']:.2f} & {r5['jet_wet']:.2f} & "
             f"{r5['ch34_wet']:.2f} / {r5['chb_wet']:.2f} & {c5['Tj']:.1f} \\\\\n\\bottomrule\n\\end{{tabular}}\n")

# E5 sweep table (t_s = 3 mm, 40 K) + spreader effect at 4 mm
with open(os.path.join(T, "tab_E5.tex"), "w") as fh:
    fh.write("\\begin{tabular}{rrrrrrl}\n\\toprule\n$H$ & $t_s$ & $h_b$ & $T_{j,max}$ & $\\Delta p$ & channel margin & DOE $\\Delta p$ \\\\\n"
             "mm & mm & W/m$^2$K & \\textdegree C & kPa & lane / band & \\\\\n\\midrule\n")
    for c in e5["cases"]:
        if c["t_s"] != 3.0 and abs(c["H"] - 4e-3) > 1e-9:
            continue
        r = [x for x in c["rows"] if x["dT_sub"] == 40][0]
        ok = "ok" if r["dp"] <= 10e3 else ("over 10\\,kPa share" if r["dp"] <= 13.8e3 else "over 13.8\\,kPa")
        fh.write(f"{c['H'] * 1e3:.0f} & {c['t_s']:.0f} & {c['h_b']:.0f} & {c['Tj']:.1f} & {r['dp'] / 1e3:.1f} & "
                 f"{r['ch34_wet']:.2f} / {r['chb_wet']:.2f} & {ok} \\\\\n")
    fh.write("\\bottomrule\n\\end{tabular}\n")
print("written:", ", ".join(sorted(mac)[:6]), "...", len(mac), "macros")

# ------------------------------------------------------------------ two-phase comparison, final matrix, head-to-head
fm, p15, e6 = J("final_matrix"), J("phase15_twophase"), J("e6_lanes")
P1J, FDJ = J("phase1"), J("phase1_fd")
o15 = {o["key"]: o for o in p15["options"]}
c5 = {(round(c["H"] * 1e3), c["t_s"]): c for c in e5["cases"]}
r40 = lambda c: [x for x in c["rows"] if x["dT_sub"] == 40][0]
e7c, e5c, e6c = c5[(4, 6.0)], c5[(4, 3.0)], [c for c in e6["cases"] if abs(c["H"] - 4e-3) < 1e-9 and c["t_s"] == 3.0][0]
eH6, eH4 = ee.get("H6", {}), ee.get("H4", {})
dr = lambda e, k: f"{e['open_strip'][k]:.2f}--{e['pins_to_slot'][k]:.2f}" if e else TBD
cfdm = lambda key, fallback: (f"{ce[key]:.2f}" if isinstance(ce.get(key), float) else fallback)
cfdH = lambda H, fallback: (f"{[x for x in ce[H]['rows'] if x['dT_sub'] == 40][0]['margin_ch_cfd']:.2f} (S\\&M, CFD flow)"
                            if isinstance(ce.get(H), dict) else fallback)
with open(os.path.join(T, "tab_twophase.tex"), "w") as fh:
    fh.write("\\begin{tabular}{llrrrrlll}\n\\toprule\nOption & Package & Flow & $\\Delta p$ & $T_{j,max}$ & CHF margin, mean & "
             "CHF margin at hot spot (method) & $x$ hot spot & Loop sink \\\\\n & & L/min & kPa & \\textdegree C & (Zuber) & & & \\\\\n\\midrule\n")
    D = P1J["best"]["D"]
    fh.write(f"D, R245fa 65\\,\\textdegree C (Phase 1) & DBC & {D['Qmod_lpm']:.2f} & {D['dp'] / 1e3:.1f} & {FDJ['D']['Tj_fd']:.1f} & "
             f"{D['info'].get('chf_margin', float('nan')):.2f} & -- & 0.3 (exit) & 5.3\\,bar: fails DOE \\\\\n")
    for k, lab in (("A2-Z", "A2-Z, A plate"), ("M2-Z", "M2-Z, manifold plate"), ("M2-N", "M2-N, manifold, Novec 649")):
        o = o15[k]
        fh.write(f"{lab} & DBC & {o['Qmod_lpm']:.2f} & {o['dp'] / 1e3:.2f} & {o['Tj']:.1f} & {o['chf_margin_mean']:.2f} & "
                 f"{o['chf_margin_local_min']:.2f} (Zuber) & {o['x_peak_worst_die']:.2f} & condenser $\\le$ 48.8\\,\\textdegree C \\\\\n")
    r3 = [x for x in var["E3"]["rows"] if x["dT_sub"] == 40][0]
    fh.write(f"E3, slots over dies, 40\\,K sub. & E 3\\,mm & 3.33 & {r3['dp'] / 1e3:.1f} & {e34['Tj_CF3']:.1f} & -- & "
             f"{cfdH('H6', dr(eH6, 'margin40') + ' (S\\&M, Darcy)')} & 0 & chiller, 24\\,\\textdegree C in \\\\\n")
    fh.write(f"E5, + 4\\,mm pins & E 3\\,mm & 3.33 & {r40(e5c)['dp'] / 1e3:.1f} & {e5c['Tj']:.1f} & -- & "
             f"{cfdH('H4', dr(eH4, 'margin40') + ' (S\\&M, Darcy)')} & 0 & chiller \\\\\n")
    fh.write(f"E6, + partition lanes (rejected) & E 3\\,mm & 3.33 & {r40(e6c)['dp'] / 1e3:.1f} & {e6c['Tj']:.1f} & -- & "
             f"{r40(e6c)['ch_wet']:.2f} (S\\&M, lane flow) & 0 & chiller \\\\\n")
    fh.write(f"\\textbf{{E7}}, E5 + 6\\,mm Cu & E 6\\,mm & 3.33 & {r40(e7c)['dp'] / 1e3:.1f} & {e7c['Tj']:.1f} & -- & "
             f"{cfdm('H4_E7', dr(eH4, 'margin40_E7')) + (' (S\\&M, CFD flow)' if isinstance(ce.get('H4_E7'), float) else ' (S\\&M, Darcy)')} & 0 & chiller \\\\\n")
    fh.write("\\bottomrule\n\\end{tabular}\n")

names = {"A+E": "A + E (selected, AC-110)", "B+E": "B + E", "C1+E": "C1 + E", "C2+E": "C2 + E", "F-1+E": "F-1 + E (gyroid 1.6\\,mm)",
         "F-2+E": "F-2 + E (gyroid 2.5\\,mm)", "D": "D (R245fa, DBC)", "A2-Z": "A2-Z (DBC)", "M2-Z": "M2-Z (DBC)", "E7": "E7 (hybrid, E 6\\,mm)"}
# Evidence level (D35, 2026-11-15; judgement, defined in the report caption): 1 = correlation in its range and checked by our
# CFD; 2 = correlations, part of the mechanism not captured or not checked; 3 = published data/CFD scaled to our case;
# 4 = extrapolated correlations, the deciding quantity must be measured. (C2 + E row = model value -> 2; C1 + E = our conjugate CFD in AC-110 -> 3, D43.)
EVID = {"A+E": "1", "B+E": "2", "C1+E": "3", "C2+E": "2", "F-1+E": "3", "F-2+E": "3", "D": "2", "A2-Z": "2", "M2-Z": "2", "E7": "4"}
with open(os.path.join(T, "tab_final.tex"), "w") as fh:
    fh.write("\\begin{tabular}{lrrrrrrrrrrlc}\n\\toprule\nOption & $T_{j}$ & spread & $\\Delta p$ & \\multicolumn{7}{c}{scores (1--5)} & total & evid. \\\\\n"
             " & \\textdegree C & K & kPa & $T_j$ & unif. & $\\Delta p$ & boil. & clog. & manuf. & ins./cost & (wins: weights / qual.) & level \\\\\n\\midrule\n")
    for o in sorted(fm["options"], key=lambda o: -fm["totals"][o["key"]]):
        k, S = o["key"], fm["scores"][o["key"]]
        tag = "" if "TBD" not in o["src"] else "\\,\\textcolor{red}{\\text{(TBD)}}"
        tot = (f"{fm['totals'][k]:.2f} ({100 * fm['win_share_random_weights'][k]:.0f}\\,\\% / {100 * fm['win_share_random_qual'][k]:.0f}\\,\\%)"
               if fm["gates"][k] else ("gated: " + ("$T_j>175$" if o["Tj"] > 175 else ("1\\,mm rule" if k == "F-1+E" else "DOE pressure"))))
        fh.write(f"{names[k]}{tag} & {o['Tj']:.1f} & {o['spread']:.1f} & {o['dp'] / 1e3:.2f} & {S['Tjmax']:.2f} & {S['uniformity']:.2f} & "
                 f"{S['dp']:.2f} & {S['boiling']:.2f} & {S['clogging']:g} & {S['manufacturing']:g} & {S['insulation']:g}/{S['cost']:g} & {tot} & {EVID[k]} \\\\\n")
    fh.write("\\bottomrule\n\\end{tabular}\n")
with open(os.path.join(T, "tab_final_scen.tex"), "w") as fh:
    fh.write("\\begin{tabular}{ll}\n\\toprule\nScenario & Top four (total) \\\\\n\\midrule\n")
    for n, t in fm["scenarios"].items():
        fh.write(f"{n} & " + ", ".join(f"{names[k].split(' (')[0]} {v:.2f}" for k, v in sorted(t.items(), key=lambda x: -x[1])[:4]) + " \\\\\n")
    fh.write("\\bottomrule\n\\end{tabular}\n")

# head-to-head: best single-phase (A+E), single-phase challenger (F-2+E), best two-phase (E7), two-phase without chiller (M2-Z)
op = {o["key"]: o for o in fm["options"]}
Tin = {"A+E": 65.0, "F-2+E": 65.0, "E7": 63.8 - 40.0, "M2-Z": 63.8}
Tev, Tco = Tin["E7"] - 5 + 273.15, 50.0 + 273.15
cop = 0.4 * Tev / (Tco - Tev)
chiller_kW = 2.04 / cop
mac.update({"chCOP": f(cop, 1), "chkW": f(chiller_kW, 2), "bestOne": names[fm["best_single"]], "bestTwo": names[fm["best_two"]]})
cols = ("A+E", "F-2+E", "E7", "M2-Z")
rth = {k: (op[k]["Tj"] - Tin[k]) * 25e-6 / 113 * 1e6 for k in cols}
rows = [
    ("Cooling principle", ["pin channel, AC-110", "gyroid lattice, AC-110", "subcooled boiling, slot jets", "saturated boiling, manifold"]),
    ("$T_{j,max}$ [\\textdegree C] (margin to 150 / 175)", [f"{op[k]['Tj']:.1f} ({150 - op[k]['Tj']:+.0f} / {175 - op[k]['Tj']:+.0f})" for k in cols]),
    ("Coolant inlet [\\textdegree C]", [f"{Tin[k]:.1f}" for k in cols]),
    ("$R''_{th,j\\text{-}f}$ by the brief [mm$^2$K/W]", [f"{rth[k]:.1f}" for k in cols]),
    ("Flow per module [L/min]", [f"{op[k]['flow']:.2f}" for k in cols]),
    ("$\\Delta p$ heat sink [kPa] / hydraulic power, inverter [W]",
     [f"{op[k]['dp'] / 1e3:.2f} / {op[k]['dp'] * 3 * op[k]['flow'] / 60000:.2f}" for k in cols]),
    ("CHF margin at the hot spot", ["--", "--", f"{min(op['E7']['m_local_range']):.2f}--{max(op['E7']['m_local_range']):.2f} (S\\&M){' (TBD)' if 'TBD' in op['E7']['src'] else ''}",
                                    f"{op['M2-Z']['m_local']:.2f} (Zuber)"]),
    ("Loop sink / auxiliary power", ["shared 65\\,\\textdegree C loop, radiator", "same as A + E",
                                     f"chiller $\\approx${chiller_kW:.2f}\\,kW$_e$ (COP {cop:.1f})", "air condenser $\\le$48.8\\,\\textdegree C"]),
    ("Fluid", ["AC-110: GWP 0, no PFAS, $>10^{14}\\,\\Omega$cm", "AC-110", "R-1336mzz(Z): $10^8\\,\\Omega$cm, PFAS (OECD)", "R-1336mzz(Z)"]),
    ("Package / insulation", ["live Cu in oil", "live Cu in oil", "live Cu in refrigerant (assumed ok)", "DBC (Si$_3$N$_4$)\\textsuperscript{a}"]),
    ("Smallest passage", ["1.0\\,mm pin gap", "1.02\\,mm (tortuous)", "1\\,mm slot and gap", "1\\,mm slot and gap"]),
    ("Weighted total (baseline)", [f"{fm['totals'][k]:.2f}" for k in cols]),
    ("Evidence", ["NREL tests of a similar package; our CFD", "CFD only: Kemerli (validated $\\pm$9\\,\\%) and our conjugate CFD", "HFE-7100 tests (S\\&M); correlations extrapolated", "pool CHF only"]),
]
mac.update({"tpAZx": f(o15["A2-Z"]["x_peak_worst_die"], 2), "tpAZvoid": f(100 * o15["A2-Z"]["void_peak_worst_die"], 0),
            "tpMZx": f(o15["M2-Z"]["x_peak_worst_die"], 2), "tpMZvoid": f(100 * o15["M2-Z"]["void_peak_worst_die"], 0),
            "tpMZdp": f(o15["M2-Z"]["dp"] / 1e3, 2), "tpMZtj": f(o15["M2-Z"]["Tj"], 1), "tpAZtj": f(o15["A2-Z"]["Tj"], 1),
            "tpAZdp": f(o15["A2-Z"]["dp"] / 1e3, 2), "tpMZloc": f(o15["M2-Z"]["chf_margin_local_min"], 2),
            "tpAZloc": f(o15["A2-Z"]["chf_margin_local_min"], 2), "tpMNtj": f(o15["M2-N"]["Tj"], 1),
            "tpMNchf": f(o15["M2-N"]["chf_margin_mean"], 2), "tpDtj": f(FDJ["D"]["Tj_fd"], 1),
            "eSevTj": f(e7c["Tj"], 1), "eSevdp": f(r40(e7c)["dp"] / 1e3, 1), "eSixTj": f(e6c["Tj"], 1),
            "eSixm": f(r40(e6c)["ch_wet"], 2), "eSixq": f(e6c["q_out"] / 1e4, 0), "eFiveTj": f(e5c["Tj"], 1),
            "eSevq": f(e7c["q_out"] / 1e4, 0), "eFiveq": f(e5c["q_out"] / 1e4, 0),
            "eSevm": cfdm("H4_E7", dr(eH4, "margin40_E7")), "eSevmLo": cfdm("H4_E7_U-10%", dr(eH4, "margin40_E7")),
            "fmA": f(fm["totals"]["A+E"], 2), "fmFtwo": f(fm["totals"]["F-2+E"], 2), "fmFtwoDp": f(fm["F2_total_at_estimated_dp"], 2), "cfTwodpKem": f(fm["F2_dp_alt"] / 1e3, 1),
            "cfValdpx": f(cf["F1_val"]["dp"] / cf["F1_val"]["dp_paper"], 1) if isinstance(cf.get("F1_val"), dict) else TBD,
            "fmBiasTie": f(fm["bias_tie_shift_best_two"], 2), "fmBiasE": f(fm["best_two_total_qual_plus1"], 2),
            "fmCwq": f(100 * fm["win_share_random_qual"]["C1+E"], 0), "fmEwq": f(100 * fm["win_share_random_qual"]["E7"], 0), "fmE": f(fm["totals"]["E7"], 2),
            "fmM": f(fm["totals"]["M2-Z"], 2), "fmAw": f(100 * fm["win_share_random_weights"]["A+E"], 0),
            "fmAq": f(100 * fm["win_share_random_qual"]["A+E"], 0), "fmEw": f(100 * fm["win_share_random_weights"]["E7"], 0),
            "fmMw": f(100 * fm["win_share_random_weights"]["M2-Z"], 0), "fmCw": f(100 * fm["win_share_random_weights"]["C1+E"], 0),
            "fmThE": f(fm["scenarios"]["thermal-first"]["E7"], 2), "fmThM": f(fm["scenarios"]["thermal-first"]["M2-Z"], 2),
            "fmThF": f(fm["scenarios"]["thermal-first"]["F-2+E"], 2), "fmThA": f(fm["scenarios"]["thermal-first"]["A+E"], 2)})
with open(os.path.join(T, "tab_versus.tex"), "w") as fh:
    fh.write("\\begin{tabular}{p{4.0cm}p{2.9cm}p{2.9cm}p{3.1cm}p{2.9cm}}\n\\toprule\n & A + E (best single-phase) & F-2 + E & E7 (best two-phase) & M2-Z (no chiller) \\\\\n\\midrule\n")
    for lab, v in rows:
        fh.write(lab + " & " + " & ".join(v) + " \\\\\n")
    fh.write("\\bottomrule\n\\end{tabular}\n")
with open(os.path.join(T, "s1109_macros.tex"), "w") as fh:
    fh.write("".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in mac.items()))
print("written: tab_twophase, tab_final, tab_final_scen, tab_versus")
