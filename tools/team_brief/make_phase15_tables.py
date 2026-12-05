"""Tables and macros for the Phase 1.5 report (report/team_brief/2026_11_8_discussion/tables/). Run after calc/phase1/inverter_deprecated/phase15_r1336.py.
Run: .venv/bin/python tools/team_brief/make_phase15_tables.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import CoolProp.CoolProp as CP

ROOT = projpaths.ROOT
P = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase15_r1336.json")))
F = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase1_fd.json")))
CH = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "cht_check.json")))
OUT = os.path.join(ROOT, "report", "team_brief", "2026_11_8_discussion", "tables")
os.makedirs(OUT, exist_ok=True)
Z = "R1336mzz(Z)"


def w(name, s):
    open(os.path.join(OUT, name), "w").write(s.strip() + "\n")


# ---------------- fluid table
TZ = P["T_sat_DOE"][Z]
tr = P["transport_Z_at_TDOE"]


def sat(fl, T):
    T += 273.15
    return dict(p=CP.PropsSI("P", "T", T, "Q", 0, fl) / 1e5, rl=CP.PropsSI("D", "T", T, "Q", 0, fl),
                rv=CP.PropsSI("D", "T", T, "Q", 1, fl),
                hfg=(CP.PropsSI("H", "T", T, "Q", 1, fl) - CP.PropsSI("H", "T", T, "Q", 0, fl)) / 1e3,
                pr=CP.PropsSI("P", "T", T, "Q", 0, fl) / CP.PropsSI("Pcrit", fl), M=CP.PropsSI("M", fl) * 1e3)


z, f = sat(Z, TZ), sat("R245fa", 65.0)
f_mu, f_sig = CP.PropsSI("V", "T", 338.15, "Q", 0, "R245fa"), CP.PropsSI("I", "T", 338.15, "Q", 0, "R245fa")
w("tab_fluid15.tex", rf"""
\begin{{tabular}}{{lll}}
\toprule
Property & R-1336mzz(Z) at {TZ:.1f}\,\textdegree C & R245fa at 65\,\textdegree C (Phase 1 D) \\
\midrule
Saturation pressure [bar abs] & {z['p']:.2f} (DOE limit {(101325 + 25 * 6894.76) / 1e5:.2f}) & {f['p']:.2f} \\
Reduced pressure $p/p_c$ & {z['pr']:.3f} & {f['pr']:.3f} \\
Molar mass [g/mol] & {z['M']:.1f} & {f['M']:.1f} \\
$\rho_l$ / $\rho_v$ [kg/m$^3$] & {z['rl']:.0f} / {z['rv']:.1f} & {f['rl']:.0f} / {f['rv']:.1f} \\
$h_{{fg}}$ [kJ/kg] & {z['hfg']:.1f} & {f['hfg']:.1f} \\
Surface tension [mN/m] & {1e3 * tr['sigma']:.1f}$^{{a}}$ & {1e3 * f_sig:.1f} \\
Liquid viscosity [mPa\,s] & {1e3 * tr['mu_l']:.3f}$^{{b}}$ & {1e3 * f_mu:.3f} \\
GWP (100 yr) / flammability & 2 / none (no flash point) \cite{{sf33}} & $\approx$1000 \\
Volume resistivity [$\Omega$\,cm] & $10^8$ \cite{{sf33}} & -- \\
Breakdown voltage & 10\,kV, method not stated \cite{{sf33}} & -- \\
Dielectric constant & 32 \cite{{sf33}} & -- \\
\bottomrule
\end{{tabular}}""")

# ---------------- results table
cf3 = [c for c in F["A_ceramic_free"] if c["t_s"] == 3.0][0]["Tj_fd"]
lines = []
for pkg in ("CF 3 mm", "DBC"):
    title = r"Ceramic-free 3\,mm Cu spreader (selected package)" if pkg == "CF 3 mm" else "DBC-embedded package"
    lines.append(rf"\multicolumn{{8}}{{l}}{{\textit{{{title}}}}} \\")
    sp = cf3 if pkg == "CF 3 mm" else F["A"]["Tj_fd"]
    lines.append(rf"Single-phase A, AC-110 (Phase 1) & 65.0 & -- & -- & -- & 3.33 & {2.59:.1f} & {sp:.1f} \\")
    for r in [r for r in P["rows"] if r["pkg"] == pkg]:
        g = r["g_mm"]
        geo = "A pins" if abs(g["d"] - 0.75) < 1e-6 and abs(g["Hf"] - 6) < 1e-6 and abs(g["ST"] - 1.75) < 1e-6 else \
            rf"$d$ {g['d']:g}, $S_T$ {g['ST']:g}, $H$ {g['Hf']:g}"
        fl = "R-1336mzz(Z)" if r["fluid"] == Z else "R245fa"
        lines.append(rf"{fl}, {geo}, $x_{{out}}$ {g['x_out']:g} & {r['Tsat']:.1f} & {r['Psat_bar']:.2f} & {r['h_tp']:.0f} & "
                     rf"{r['chf_margin']:.2f} & {r['Qmod_lpm']:.2f} & {r['dp'] / 1e3:.1f} & {r['Tj_fd']:.1f} \\")
    lines.append(r"\addlinespace")
w("tab_results15.tex", r"""
\begin{tabular}{lrrrrrrr}
\toprule
Design (fluid, pins in mm, exit quality) & $T_{sat}$ & $p_{sat}$ & $h_{tp}$ & CHF & Flow & $\Delta p$ & $T_{j,max}$ \\
 & \textdegree C & bar & W/m$^2$K & margin & L/min & kPa (TBD) & \textdegree C \\
\midrule
""" + "\n".join(lines[:-1]) + r"""
\bottomrule
\end{tabular}""")

# ---------------- macros
rz = {(r["pkg"], "A" if abs(r["g_mm"]["d"] - 0.75) < 1e-6 and abs(r["g_mm"]["ST"] - 1.75) < 1e-6 else "opt"): r
      for r in P["rows"] if r["fluid"] == Z}
rf_ = {(r["pkg"], "A" if abs(r["g_mm"]["d"] - 0.75) < 1e-6 and abs(r["g_mm"]["ST"] - 1.75) < 1e-6 else "opt"): r
       for r in P["rows"] if r["fluid"] == "R245fa"}
c = P["checks"]
m = [rf"\newcommand{{\TZ}}{{{TZ:.1f}}}", rf"\newcommand{{\pZsixtyfive}}{{{CP.PropsSI('P', 'T', 338.15, 'Q', 0, Z) / 1e5:.2f}}}",
     rf"\newcommand{{\pRff}}{{{f['p']:.2f}}}", rf"\newcommand{{\TRffDOE}}{{{P['T_sat_DOE']['R245fa']:.1f}}}",
     rf"\newcommand{{\TjZA}}{{{rz[('CF 3 mm', 'A')]['Tj_fd']:.1f}}}", rf"\newcommand{{\TjZopt}}{{{rz[('CF 3 mm', 'opt')]['Tj_fd']:.1f}}}",
     rf"\newcommand{{\TjZAdbc}}{{{rz[('DBC', 'A')]['Tj_fd']:.1f}}}", rf"\newcommand{{\TjZoptdbc}}{{{rz[('DBC', 'opt')]['Tj_fd']:.1f}}}",
     rf"\newcommand{{\TjFA}}{{{rf_[('CF 3 mm', 'A')]['Tj_fd']:.1f}}}",
     rf"\newcommand{{\chfZA}}{{{rz[('CF 3 mm', 'A')]['chf_margin']:.2f}}}", rf"\newcommand{{\chfZopt}}{{{rz[('CF 3 mm', 'opt')]['chf_margin']:.2f}}}",
     rf"\newcommand{{\chfFA}}{{{rf_[('CF 3 mm', 'A')]['chf_margin']:.2f}}}",
     rf"\newcommand{{\hZA}}{{{rz[('CF 3 mm', 'A')]['h_tp']:.0f}}}", rf"\newcommand{{\hFA}}{{{rf_[('CF 3 mm', 'A')]['h_tp']:.0f}}}",
     rf"\newcommand{{\flowZA}}{{{rz[('CF 3 mm', 'A')]['Qmod_lpm']:.2f}}}", rf"\newcommand{{\dpZA}}{{{rz[('CF 3 mm', 'A')]['dp'] / 1e3:.1f}}}",
     rf"\newcommand{{\TjSP}}{{{cf3:.1f}}}", rf"\newcommand{{\TjSPcht}}{{{CH['Tj_cf3_corrected']:.1f}}}",
     rf"\newcommand{{\gainZA}}{{{cf3 - rz[('CF 3 mm', 'A')]['Tj_fd']:.0f}}}",
     rf"\newcommand{{\chkp}}{{{c['psat_25C_MPa']:.4f}}}", rf"\newcommand{{\chkrho}}{{{c['rho_l_25C']:.0f}}}",
     rf"\newcommand{{\chkhfg}}{{{c['hfg_nbp_kJ']:.1f}}}", rf"\newcommand{{\chkmu}}{{{c['mu_l_fit_25C_cP']:.3f}}}",
     rf"\newcommand{{\sigZ}}{{{1e3 * tr['sigma']:.1f}}}", rf"\newcommand{{\muZ}}{{{1e3 * tr['mu_l']:.3f}}}"]
sa = sorted([x for x in P["sweep"] if x["geom"] == "A pins"], key=lambda x: x["Tsat"])
slope = (sa[-2]["Tj_fd"] - sa[0]["Tj_fd"]) / (sa[-2]["Tsat"] - sa[0]["Tsat"])
m += [rf"\newcommand{{\dTjZF}}{{{rz[('CF 3 mm', 'A')]['Tj_fd'] - rf_[('CF 3 mm', 'A')]['Tj_fd']:.1f}}}",
      rf"\newcommand{{\chfZAdbc}}{{{rz[('DBC', 'A')]['chf_margin']:.2f}}}", rf"\newcommand{{\slopeTj}}{{{slope:.1f}}}"]
w("macros15.tex", "\n".join(m))
print("phase 1.5 tables written to", OUT)

# ---------------- Phase 1.5b: options, local vapour analysis, decision (calc/phase1/inverter_deprecated/phase15_twophase.py)
tp_path = os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase15_twophase.json")
if os.path.exists(tp_path):
    T = json.load(open(tp_path))
    O = {o["key"]: o for o in T["options"]}
    order = ["P1", "A1", "A2-Z", "M2-Z", "A2-N", "M2-N"]
    nm = {"P1": "P1 A + Cu 3\\,mm, AC-110 (Phase 1 pick)", "A1": "A1 A on DBC, AC-110", "A2-Z": "A2-Z A plate on DBC, R-1336mzz(Z)",
          "M2-Z": "M2-Z new manifold plate, R-1336mzz(Z)", "A2-N": "A2-N A plate on DBC, Novec 649",
          "M2-N": "M2-N new manifold plate, Novec 649"}
    rows = []
    for k in order:
        o = O[k]
        if o["mode"] == "1-phase":
            rows.append(rf"{nm[k]} & 65.0 & -- & {o['Qmod_lpm']:.2f} & {o['dp'] / 1e3:.2f} & -- & -- & -- & {o['Tj']:.1f} & {T['totals'][k]:.2f} \\")
        else:
            tot = f"{T['totals'][k]:.2f}" if T["gates"][k] else "gated"
            rows.append(rf"{nm[k]} & {o['Tsat']:.1f} & {o['Psat_bar']:.2f} & {o['Qmod_lpm']:.2f} & {o['dp'] / 1e3:.2f} & "
                        rf"{o['chf_margin_mean']:.2f} & {o['chf_margin_local_min']:.2f} & {o['x_peak_worst_die']:.2f} & {o['Tj']:.1f} & {tot} \\")
    w("tab_options15b.tex", r"""
\begin{tabular}{lrrrrrrrrr}
\toprule
Option & $T_{sat}$/$T_{in}$ & $p_{sat}$ & Flow & $\Delta p$ & \multicolumn{2}{c}{CHF margin} & $x$ at worst & $T_{j,max}$ & Weighted \\
 & \textdegree C & bar & L/min & kPa & mean & peak & hot spot & \textdegree C & total \\
\midrule
""" + "\n".join(rows) + r"""
\bottomrule
\end{tabular}""")
    sc = T["scenarios"]
    win = T["win_share"]
    m2 = [rf"\newcommand{{\AZx}}{{{O['A2-Z']['x_peak_worst_die']:.2f}}}", rf"\newcommand{{\AZvoid}}{{{100 * O['A2-Z']['void_peak_worst_die']:.0f}}}",
          rf"\newcommand{{\MZx}}{{{O['M2-Z']['x_peak_worst_die']:.2f}}}", rf"\newcommand{{\MZvoid}}{{{100 * O['M2-Z']['void_peak_worst_die']:.0f}}}",
          rf"\newcommand{{\AZdp}}{{{O['A2-Z']['dp'] / 1e3:.2f}}}", rf"\newcommand{{\MZdp}}{{{O['M2-Z']['dp'] / 1e3:.2f}}}",
          rf"\newcommand{{\AZtj}}{{{O['A2-Z']['Tj']:.1f}}}", rf"\newcommand{{\MZtj}}{{{O['M2-Z']['Tj']:.1f}}}",
          rf"\newcommand{{\ANtj}}{{{O['A2-N']['Tj']:.1f}}}", rf"\newcommand{{\MNtj}}{{{O['M2-N']['Tj']:.1f}}}",
          rf"\newcommand{{\AZchf}}{{{O['A2-Z']['chf_margin_mean']:.2f}}}", rf"\newcommand{{\MZchf}}{{{O['M2-Z']['chf_margin_mean']:.2f}}}",
          rf"\newcommand{{\ANchf}}{{{O['A2-N']['chf_margin_mean']:.2f}}}", rf"\newcommand{{\MNchf}}{{{O['M2-N']['chf_margin_mean']:.2f}}}",
          rf"\newcommand{{\MZloc}}{{{O['M2-Z']['chf_margin_local_min']:.2f}}}", rf"\newcommand{{\AZloc}}{{{O['A2-Z']['chf_margin_local_min']:.2f}}}",
          rf"\newcommand{{\AZxmax}}{{{O['A2-Z']['x_max_on_dies']:.2f}}}", rf"\newcommand{{\MZxmax}}{{{O['M2-Z']['x_max_on_dies']:.2f}}}",
          rf"\newcommand{{\NTsat}}{{{O['A2-N']['Tsat']:.1f}}}", rf"\newcommand{{\NPsat}}{{{O['A2-N']['Psat_bar']:.2f}}}",
          rf"\newcommand{{\NhAZ}}{{{O['A2-N']['h_tp']:.0f}}}", rf"\newcommand{{\ZhAZ}}{{{O['A2-Z']['h_tp']:.0f}}}",
          rf"\newcommand{{\totPone}}{{{T['totals']['P1']:.2f}}}", rf"\newcommand{{\totAone}}{{{T['totals']['A1']:.2f}}}",
          rf"\newcommand{{\totMZ}}{{{T['totals']['M2-Z']:.2f}}}", rf"\newcommand{{\totAZ}}{{{T['totals']['A2-Z']:.2f}}}",
          rf"\newcommand{{\winPone}}{{{100 * win['P1']:.0f}}}", rf"\newcommand{{\winAone}}{{{100 * win['A1']:.0f}}}",
          rf"\newcommand{{\winMZ}}{{{100 * win['M2-Z']:.0f}}}", rf"\newcommand{{\winAZ}}{{{100 * win['A2-Z']:.0f}}}",
          rf"\newcommand{{\thermMZ}}{{{sc['thermal-first']['M2-Z']:.2f}}}", rf"\newcommand{{\thermPone}}{{{sc['thermal-first']['P1']:.2f}}}",
          rf"\newcommand{{\poneonlyPone}}{{{sc['Phase 1 weights only']['P1']:.2f}}}", rf"\newcommand{{\poneonlyAZ}}{{{sc['Phase 1 weights only']['A2-Z']:.2f}}}",
          rf"\newcommand{{\poneonlyMZ}}{{{sc['Phase 1 weights only']['M2-Z']:.2f}}}"]
    w("macros15b.tex", "\n".join(m2))
    print("phase 1.5b tables written")

# ---------------- pressure-drop breakdown and condenser sink (calc/phase1/inverter_deprecated/phase15_dp.py)
DPF = os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase15_dp.json")
if os.path.exists(DPF):
    D = json.load(open(DPF))
    R = {r["key"]: r for r in D["rows"]}
    name = {"A2-Z": "A2-Z: A plate, R-1336mzz(Z)", "M2-Z": "M2-Z: manifold plate, R-1336mzz(Z)",
            "A2-N": "A2-N: A plate, Novec 649", "M2-N": "M2-N: manifold plate, Novec 649"}
    sp = D["P1"]
    rows = [rf"P1: A on Cu, AC-110 (1-phase) & 65.0 & {sp['Qmod_lpm']:.2f} & -- & {sp['dp']:.0f} & -- & -- & {sp['dp'] / 1e3:.2f}"
            rf" & {sp['W_hyd'] * 1e3:.0f} & -- & -- & {sp['sink_max']:.0f} \\"]
    for k in ("A2-Z", "M2-Z", "A2-N", "M2-N"):
        r, t = R[k], R[k]["terms_Pa"]
        sl = lambda v: f"{v:.0f}" if v > 0 else "--"
        pin = rf"\textbf{{{r['p_in_psig']:.1f}}}" if not r["meets_DOE_inlet"] else f"{r['p_in_psig']:.1f}"
        rows.append(rf"{name[k]} & {r['Tsat']:.1f} & {r['Qmod_lpm']:.2f} & {sl(t['inlet'])} & {t['pins']:.0f} & {t['acc']:.0f}"
                    rf" & {sl(t['outlet'])} & {r['dp'] / 1e3:.2f} & {r['W_hyd'] * 1e3:.0f} & {pin} & {r['dTsat_in_out']:.2f} & {r['sink_max']:.1f} \\")
    w("tab_dp15.tex", r"""
\begin{tabular}{lrrrrrrrrrrr}
\toprule
Option & $T_{sat}$ & Flow & \multicolumn{4}{c}{$\Delta p$ terms, Pa} & $\Delta p$ & $\dot W_{hyd}$ & $p_{in}$ & $\Delta T_{sat}$ & Sink \\
\cmidrule(lr){4-7}
 & \textdegree C & L/min & inlet slot & pin bank & accel. & outlet slot & kPa & mW & psig & in--out, K & max, \textdegree C \\
\midrule
""" + "\n".join(rows) + r"""
\bottomrule
\end{tabular}""")
    TRd = P["T_sat_DOE"]["R245fa"]
    m3 = [rf"\newcommand{{\dpAZpsig}}{{{R['A2-Z']['p_in_psig']:.1f}}}", rf"\newcommand{{\dpMZpsig}}{{{R['M2-Z']['p_in_psig']:.1f}}}",
          rf"\newcommand{{\dTsAZ}}{{{R['A2-Z']['dTsat_in_out']:.2f}}}", rf"\newcommand{{\dTsMZ}}{{{R['M2-Z']['dTsat_in_out']:.2f}}}",
          rf"\newcommand{{\sinkZ}}{{{R['A2-Z']['sink_max']:.1f}}}", rf"\newcommand{{\sinkN}}{{{R['A2-N']['sink_max']:.1f}}}",
          rf"\newcommand{{\sinkSP}}{{{sp['sink_max']:.0f}}}", rf"\newcommand{{\sinkRff}}{{{TRd - D['DT_SUB'] - D['DT_APP']:.1f}}}",
          rf"\newcommand{{\dtsub}}{{{D['DT_SUB']:.0f}}}", rf"\newcommand{{\dtapp}}{{{D['DT_APP']:.0f}}}",
          rf"\newcommand{{\WAZ}}{{{R['A2-Z']['W_hyd'] * 1e3:.0f}}}", rf"\newcommand{{\WSP}}{{{sp['W_hyd'] * 1e3:.0f}}}"]
    w("macros15c.tex", "\n".join(m3))
    print("phase 1.5 dp table written")

# ---------------- qualitative-score perturbation of the Phase 1.5b matrix (calc/phase1/inverter_deprecated/pr1_qa_checks.py)
QAF = os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "pr1_qa_checks.json")
if os.path.exists(QAF):
    q = json.load(open(QAF))["qual_perturbation"]["phase15b"]

    def ws(d):
        return ", ".join(f"{k} {100 * v:.0f}\\,\\%" for k, v in sorted(d.items(), key=lambda kv: -kv[1]) if round(100 * v) > 0)

    def bias(b):
        t = b["total"]
        other = max(v for k, v in t.items() if k != b["winner"])
        return f"{b['winner']} wins ({t[b['winner']]:.2f} vs {other:.2f})"

    fam = lambda d: f" (A family {100 * d['A_family']:.0f}\\,\\%)"
    w("tab_qual15.tex", r"""
\begin{tabular}{>{\raggedright\arraybackslash}p{6.2cm}>{\raggedright\arraybackslash}p{7.4cm}}
\toprule
Check (qualitative scores $\pm1$, clipped to 1--5) & Result (P1, A1, A2-Z, M2-Z pass the gates) \\
\midrule
Baseline totals & """ + ", ".join(f"{k} {v:.2f}" for k, v in sorted(q["base"].items(), key=lambda kv: -kv[1]) if v > 0) + r""" \\
Single $\pm1$ edits that change the winner & """ + f"{len(q['single_edit_flips']) or 'none'} of {q['n_single_edits']}" + r""" \\
Random weights only (existing check) & """ + ws(q["weights_only_reference"]) + r""" \\
Random $\pm1$ on every score, baseline weights & """ + ws(q["mc_scores"]) + fam(q["mc_scores_family"]) + r""" \\
Random $\pm1$ scores and random weights & """ + ws(q["mc_scores_and_weights"]) + fam(q["mc_scores_and_weights_family"]) + r""" \\
Every two-phase score $+1$ & """ + bias(q["bias"]["two-phase all +1"]) + r""" \\
Every P1 and A1 score $-1$ & """ + bias(q["bias"]["P1/A1 all -1"]) + r""" \\
Tie: uniform shift of M2-Z's scores & """ + f"$+${q['breakeven_shift']['points']:.2f}" + r""" \\
\bottomrule
\end{tabular}""")
    b2 = q["bias"]["two-phase all +1"]["total"]
    w("macros15d.tex", "\n".join([
        rf"\newcommand{{\qsfN}}{{{q['n_single_edits']}}}",
        rf"\newcommand{{\qsfAfam}}{{{100 * q['mc_scores_family']['A_family']:.0f}}}",
        rf"\newcommand{{\qsftwo}}{{{100 * q['mc_scores_family']['two_phase']:.0f}}}",
        rf"\newcommand{{\qsfWAfam}}{{{100 * q['mc_scores_and_weights_family']['A_family']:.0f}}}",
        rf"\newcommand{{\qsfWtwo}}{{{100 * q['mc_scores_and_weights_family']['two_phase']:.0f}}}",
        rf"\newcommand{{\qsfBE}}{{{q['breakeven_shift']['points']:.2f}}}",
        rf"\newcommand{{\qsfBiasMZ}}{{{b2['M2-Z']:.2f}}}", rf"\newcommand{{\qsfBiasP}}{{{b2['P1']:.2f}}}"]))
    print("phase 1.5b score-perturbation table written")
