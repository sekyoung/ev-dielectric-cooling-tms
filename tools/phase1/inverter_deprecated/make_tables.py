"""Write LaTeX tables for the Phase 1 report from results/*.json (so report numbers match the calculations).

Run: .venv/bin/python tools/phase1/inverter_deprecated/make_tables.py   ->  report/phase1/inverter_deprecated/tables/*.tex
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import glob
import json
import math
import os
import sys

ROOT = projpaths.ROOT
sys.path.insert(0, os.path.join(ROOT, "calc"))
import fluids  # noqa: E402
import stack   # noqa: E402

R = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase1.json")))
F = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase1_fd.json")))
OUT = os.path.join(ROOT, "report", "phase1", "inverter_deprecated", "tables")
os.makedirs(OUT, exist_ok=True)
CANDS = ["A", "B", "C1", "C2", "D"]


def w(name, s):
    open(os.path.join(OUT, name), "w").write(s.strip() + "\n")


# ---------------- conduction stack
rows, _ = stack.stack_resistance(stack.DBC_STACK, spreading=True)
rows1, _ = stack.stack_resistance(stack.DBC_STACK, spreading=False)
body = "\n".join(f"{n} & {t * 1e3:.2f} & {k:g} & {src} & {r1:.2f} & {r:.2f} \\\\"
                 for (n, t, k, src), (_, r), (_, r1) in zip(stack.DBC_STACK, rows, rows1))
w("tab_stack.tex", rf"""
\begin{{tabular}}{{lrrlrr}}
\toprule
Layer & $t$ [mm] & $k$ [W/mK] & Source & $R''_{{1D}}$ & $R''_{{45^\circ}}$ \\
\midrule
{body.replace('Si3N4', 'Si$_3$N$_4$')}
\midrule
Total & & & & {sum(r for _, r in rows1):.2f} & {sum(r for _, r in rows):.2f} \\
\bottomrule
\end{{tabular}}""")

# ---------------- fluid selection
import CoolProp.CoolProp as CP  # noqa: E402
T = 65.0
a, a2, wg = fluids.ac110(T), fluids.ac122(T), fluids.weg(T)
Tk = T + 273.15
r245 = dict(rho=CP.PropsSI("D", "T", Tk, "Q", 0, "R245fa"), k=CP.PropsSI("L", "T", Tk, "Q", 0, "R245fa"),
            cp=CP.PropsSI("C", "T", Tk, "Q", 0, "R245fa"), mu=CP.PropsSI("V", "T", Tk, "Q", 0, "R245fa"))
r245["Pr"] = r245["mu"] * r245["cp"] / r245["k"]
psat = CP.PropsSI("P", "T", Tk, "Q", 0, "R245fa") / 1e5
hfg = (CP.PropsSI("H", "T", Tk, "Q", 1, "R245fa") - CP.PropsSI("H", "T", Tk, "Q", 0, "R245fa")) / 1e3
# R-1336mzz(Z) (11-08 discussion, two-phase D): saturated liquid at its DOE-limited T_sat. rho, cp, h_fg: CoolProp 8.0 EOS;
# mu: Andrade fit to the Chemours bulletin (phase15_r1336.transport_Z); k: bulletin value at 25 C only (0.077 W/mK,
# no temperature data; CoolProp 8.0 has no transport model) -> Pr uses k(25 C) and is approximate.
from phase15_r1336 import transport_Z, tsat_at, P_DOE  # noqa: E402
TZ = tsat_at("R1336mzz(Z)", P_DOE)
TZk = TZ + 273.15
rz = dict(rho=CP.PropsSI("D", "T", TZk, "Q", 0, "R1336mzz(Z)"), cp=CP.PropsSI("C", "T", TZk, "Q", 0, "R1336mzz(Z)"),
          k=0.077, mu=transport_Z(TZ)["mu_l"])
rz["Pr"] = rz["mu"] * rz["cp"] / rz["k"]
hfgz = (CP.PropsSI("H", "T", TZk, "Q", 1, "R1336mzz(Z)") - CP.PropsSI("H", "T", TZk, "Q", 0, "R1336mzz(Z)")) / 1e3


def frow(name, p):
    return f"{name} & {p['rho']:.0f} & {p['cp']:.0f} & {p['k']:.3f} & {p['mu'] * 1e3:.2f} & {p['Pr']:.1f}"


w("tab_fluid.tex", rf"""
\begin{{tabular}}{{lrrrrrp{{5.6cm}}}}
\toprule
Fluid (65\,\textdegree C) & $\rho$ & $c_p$ & $k$ & $\mu$ & Pr & Dielectric / safety / remarks \\
 & kg/m$^3$ & J/kgK & W/mK & mPa\,s & & \\
\midrule
{frow('\\textbf{AmpCool AC-110}', a)} & $>$60\,kV (2\,mm, ASTM D1816); flash 193\,\textdegree C; pour $-57$\,\textdegree C; GWP 0, no PFAS; synthetic hydrocarbon for EV batteries/motors/inverters; no boiling point [TDS] \\
{frow('AmpCool AC-122', a2)} & same family, lower viscosity; flash 163\,\textdegree C [TDS] (sensitivity case) \\
{frow('WEG 50/50 (ref.)', wg)} & electrically conductive: needs the DBC ceramic for insulation [Osman Tab.\,1] \\
{frow('R245fa (D, Phase 1)', r245)} & sat. liquid; $p_{{sat}}$ = {psat:.2f}\,bar, $h_{{fg}}$ = {hfg:.0f}\,kJ/kg [CoolProp]; GWP$_{{100}}\approx$1000; low-GWP successor R1233zd(E) \\
{frow('R-1336mzz(Z) (D, 11-08)', rz)}$^*$ & sat. liquid at {TZ:.1f}\,\textdegree C, $p_{{sat}}$ = 2.74\,bar (DOE inlet limit), $h_{{fg}}$ = {hfgz:.0f}\,kJ/kg [CoolProp]; GWP 2, non-flammable; $10^8\,\Omega$\,cm, 10\,kV (method not stated) [SF33]; $^*k$ at 25\,\textdegree C [SF33], $\mu$ Andrade fit \\
\bottomrule
\end{{tabular}}""")

# ---------------- design variables and selected geometry per candidate
def gstr(c):
    g = R["best"][c]["g_mm"]
    if c == "A":
        return f"$d$={g['d']}, $S_T$={g['ST']}, $S_L$={g['SL']:.2f}, $H_f$={g['Hf']}"
    if c == "B":
        return f"$d_j$={g['dj']}, $H$={g['H']} ($H/d_j$={g['H'] / g['dj']:.1f})"
    if c == "C1":
        return f"$d_j$={g['dj']}, $r_0$={g['r0']}; pins $d$={g['d']}, $S_T$={g['ST']}, $S_L$={g['SL']:.2f}, $H_f$={g['Hf']}"
    if c == "C2":
        return f"{g['n_in']} inlet slot/cell, $w_s$={g['ws']}; pins $d$={g['d']}, $S_T$={g['ST']}, $S_L$={g['SL']:.2f}, $H_f$={g['Hf']}"
    return f"$d$={g['d']}, $S_T$={g['ST']}, $S_L$={g['SL']:.2f}, $H_f$={g['Hf']}, $x_{{out}}$={g['x_out']}"


SPACE = {"A": r"$d$ 0.75--3; gap 1--2; $H_f$ 2--6; $S_L=\frac{\sqrt3}{2}S_T$",
         "B": r"$d_j$ 1--4; $H/d_j$ 1--4",
         "C1": r"$d_j$ 1.5--4; $r_0=d_j$; pins as A, $d\le2$",
         "C2": r"slots/cell 1--4; $w_s$ 1--2; pins as A, $d\le2$",
         "D": r"pins as A, $d\le2$; $x_{out}$ 0.3--0.7"}
w("tab_vars.tex", r"""
\begin{tabular}{lp{4.6cm}p{7.6cm}}
\toprule
 & Search space [mm] & Selected (best feasible) geometry [mm] \\
\midrule
""" + "\n".join(f"{c} & {SPACE[c]} & {gstr(c)} \\\\" for c in CANDS) + r"""
\midrule
\multicolumn{3}{l}{\emph{Added after Phase~1 (2026-11-08/09)}} \\
E (package) & Cu spreader $t_s$ 1--6 (3-D FD), no Si$_3$N$_4$ & $t_s$=3 (A + E; 6 for E7), 2 gap between high- and low-side spreaders \\
F-1 & gyroid as published \cite{kemerli}: cell $a$, porosity 0.5$\rightarrow$0.8 (base$\rightarrow$top), height & $a$=1.6, $H$=4; largest passage 0.65 (breaks the 1\,mm rule) \\
F-2 & F-1 scaled until a 1\,mm sphere passes & $a$=2.5, $H$=4, same grading; passage 1.02 \\
A2-Z & A plate unchanged, boiling R-1336mzz(Z) & A pins, $x_{out}$=0.3, 0.72\,L/min per module, DBC \\
M2-Z & manifold: inlet slot over each die column, outlets between & 1\,mm inlet slots at $x$=7, 23; outlets at 0, 15, 30; pins $d$=2, $S_T$=3, $H_f$=6; DBC \\
E2--E7 & slot layout (E2--E4), lanes (E6), $H_f$ 2--6, $t_s$ 1--6, subcooling 0--40\,K & \textbf{E7}: 1\,mm slots 5\,mm long over each die (E3), pins $d$=2, $S_T$=3, $H_f$=4, $t_s$=6, 40\,K subcooling \\
\bottomrule
\end{tabular}""")

# ---------------- comparison table
lines = []
for c in CANDS:
    b, f = R["best"][c], F[c]
    lines.append(f"{c} & {b['Qmod_lpm']:.2f} & {b['dp'] / 1e3:.2f} & {b['W']:.3f} & {b['Rcond']:.2f} & {b['Rconv']:.2f} & "
                 f"{b['R_brief']:.1f} & {b['Tjmax']:.0f} & {f['R_brief_fd']:.1f} & \\textbf{{{f['Tj_fd']:.0f}}} & "
                 f"{F['decision_fd']['spread'][c]:.1f} \\\\")
w("tab_compare.tex", r"""
\begin{tabular}{lrrrrrrrrrr}
\toprule
 & $\dot V$ & $\Delta p$ & $W_{pump}$ & $R''_{cond}$ & $R''_{conv}$ & $R''_{j\text{-}f}$ & $T_{j,max}$ & $R''_{j\text{-}f}$ & $T_{j,max}$ & $\Delta T_{dies}$ \\
 & L/min & kPa & W & \multicolumn{3}{c}{lumped [mm$^2$K/W]} & lumped & FD & FD [\textdegree C] & FD [K] \\
\midrule
""" + "\n".join(lines) + r"""
\bottomrule
\end{tabular}""")

# ---------------- sensitivity (baseline column + one change per column; every case re-optimised)
sens = R["sensitivity"]
labels = list(sens.keys())
HDR = {"W=0.05": (r"$W$=0.05\,W", r"$W_{ref}/5$, low"),
       "W=0.77 (DOE dp x flow cap)": (r"$W$=0.77\,W", r"DOE 2\,psi$\times$cap"),
       "T_in=40C": (r"$T_{in}$=40\,\textdegree C", ""), "T_in=85C": (r"$T_{in}$=85\,\textdegree C", ""),
       "Q_die=172W": (r"$Q_{die}$=172\,W", ""), "AC-122": ("AC-122", "low viscosity"),
       "filter: gap>=0.5mm": (r"gap$\geq$0.5\,mm", "with filter")}
assert set(HDR) == set(labels), labels
body = []
for c in ["A", "B", "C1", "C2"]:
    base = R["best"][c]["Tjmax"]
    cells = []
    for l in labels:
        v = sens[l][c]["Tjmax"] if sens[l][c] else float("nan")
        cap = l.startswith("W=") and sens[l][c] and sens[l][c]["Q"] >= 3.33 - 1e-3   # at the 3.33 L/min flow cap
        cells.append(f"{v:.0f}" + (r"$^{\dagger}$" if cap else ""))
    body.append(f"{c} & \\textbf{{{base:.0f}}} & " + " & ".join(cells) + r" \\")


def _margin(vals):
    """Winner and its T_j,max margin over the runner-up (K), from unrounded values."""
    o = sorted(vals, key=vals.get)
    return f"{o[0]} +{vals[o[1]] - vals[o[0]]:.1f}"


SC = ["A", "B", "C1", "C2"]
margins = [_margin({c: R["best"][c]["Tjmax"] for c in SC})] + \
          [_margin({c: sens[l][c]["Tjmax"] for c in SC if sens[l][c]}) for l in labels]
body.append(r"\midrule" + "\n" + r"Winner, lead over 2nd [K] & \textbf{" + margins[0] + "} & " + " & ".join(margins[1:]) + r" \\")
w("tab_sens.tex", r"""
\begin{tabular}{l|r|""" + "r" * len(labels) + r"""}
\toprule
$T_{j,max}$ [\textdegree C] (lumped) & \textbf{Baseline} & """ + " & ".join(HDR[l][0] for l in labels) + r""" \\
 & & """ + " & ".join(HDR[l][1] for l in labels) + r""" \\
\midrule
""" + "\n".join(body) + r"""
\bottomrule
\multicolumn{""" + str(len(labels) + 2) + r"""}{l}{$^{\dagger}$ at the 3.33\,L/min flow cap: the design cannot use more power, so $T_{j,max}$ equals the baseline.} \\
\end{tabular}""")

# ---------------- sensitivity coefficients (one-at-a-time, from the same re-optimised cases)
# theta = T_j,max - T_in (temperature rise); S = d ln(theta) / d ln(x) by finite difference from the baseline.
# Case values must match run_phase1.py: W 0.25 -> 0.05 W, Q_die 113 -> 172 W, T_in 40 and 85 C (baseline 65 C).
T0, W0, Q0 = 65.0, 0.25, 113.0


def sgn(x, nd):
    """Signed number with a typeset minus; values that round to zero print as 0."""
    if round(x, nd) == 0:
        return f"{0:.{nd}f}"
    return (r"$-$" if x < 0 else "+") + f"{abs(x):.{nd}f}"


crow = []
for c in SC:
    th0 = R["best"][c]["Tjmax"] - T0
    v = {l: sens[l][c]["Tjmax"] for l in labels}
    S_W = math.log((v["W=0.05"] - T0) / th0) / math.log(0.05 / W0)
    S_Q = math.log((v["Q_die=172W"] - T0) / th0) / math.log(172.0 / Q0)
    dTin = (v["T_in=85C"] - v["T_in=40C"]) / (85.0 - 40.0)
    crow.append(f"{c} & {sgn(S_W, 2)} & {S_Q:.2f} & {dTin:.2f} & {sgn(v['AC-122'] - R['best'][c]['Tjmax'], 1)} & "
                f"{sgn(v['filter: gap>=0.5mm'] - R['best'][c]['Tjmax'], 1)} \\\\")
w("tab_sens_coef.tex", r"""
\begin{tabular}{lrrrrr}
\toprule
 & $S_W$ & $S_Q$ & $\mathrm{d}T_{j}/\mathrm{d}T_{in}$ & $\Delta T_j$ AC-122 & $\Delta T_j$ filter \\
 & 0.25$\to$0.05\,W & 113$\to$172\,W & 40$\to$85\,\textdegree C [K/K] & [K] & gap$\geq$0.5\,mm [K] \\
\midrule
""" + "\n".join(crow) + r"""
\bottomrule
\end{tabular}""")

# ---------------- decision matrix (FD)
D = F["decision_fd"]
import run_phase1 as RP  # noqa: E402
NAMES = dict(Tjmax=r"$T_{j,max}$ (FD)", uniformity=r"Die-to-die $\Delta T$", dp=r"$\Delta p$ margin",
             clogging="Clogging / cleanability", manufacturing="Manufacturing / joining",
             insulation="Insulation / fluid compat.", cost="Cost / part count")
rows = []
for k, wt in RP.WEIGHTS.items():
    if k in D["scores"]:
        rows.append(f"{NAMES[k]} & {wt:.2f} & " + " & ".join(f"{D['scores'][k][c]:.1f}" for c in CANDS) + r" \\")
w("tab_decision.tex", r"""
\begin{tabular}{lrrrrrr}
\toprule
Criterion & Weight & A & B & C1 & C2 & D \\
\midrule
""" + "\n".join(rows) + r"""
\midrule
Weighted total & 1.00 & """ + " & ".join(
    (f"\\textbf{{{D['total'][c]:.2f}}}" if D['total'][c] > 0 else r"0 ($T_j>$175)") for c in CANDS) + r""" \\
Win share, random weights & & """ + " & ".join(f"{100 * D['random_wins'][c]:.0f}\\%" for c in CANDS) + r""" \\
\bottomrule
\end{tabular}""")
scen = D["scenarios"]
w("tab_scen.tex", r"""
\begin{tabular}{lrrrr}
\toprule
Scenario & A & C2 & D & Winner \\
\midrule
""" + "\n".join(f"{n} & {t['A']:.2f} & {t['C2']:.2f} & {t['D']:.2f} & {max(t, key=t.get)} \\\\" for n, t in scen.items()) + r"""
\bottomrule
\end{tabular}""")

# ---------------- validation
V = R["validation"]
cfd_rows = ""
for fpath in sorted(glob.glob(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "cfd_A_pinbank_m[0-9].json"))):
    c = json.load(open(fpath))
    tag = os.path.basename(fpath)[4:-5].replace("_", r"\_")
    cfd_rows += (f"CFD {tag}: pin-bank $h$ (A, 10 rows, Re$_{{max}}$={c['Re_max']:.0f}, Pr={c['Pr']:.0f}) & "
                 f"{c['h_cfd']:.0f} W/m$^2$K & {c['h_model']:.0f} W/m$^2$K & {100 * (c['h_ratio_model_over_cfd'] - 1):+.0f}\\% \\\\\n"
                 f"CFD {tag}: pin-bank $\\Delta p$ (10 rows, incl. end walls) & {c['dp_cfd']:.0f} Pa & {c['dp_model']:.0f} Pa & "
                 f"{100 * (c['dp_ratio_model_over_cfd'] - 1):+.0f}\\% \\\\\n")
w("tab_valid.tex", rf"""
\begin{{tabular}}{{p{{7.4cm}}rrr}}
\toprule
Check & Reference & Model & Error \\
\midrule
Osman 2024: SS jets on DBC-embedded pins, WEG, $R''_{{j\text{{-}}f}}$ & {V['osman']['published']} & {V['osman']['model']:.1f} & {100 * (V['osman']['model'] / V['osman']['published'] - 1):+.0f}\% \\
Moreno: slot jets on Cu fins, AC-110, 4 L/min, $h_{{eff}}$ [W/m$^2$K] & {V['moreno_h']['published']} & {V['moreno_h']['model']} & {100 * (V['moreno_h']['model'] / V['moreno_h']['published'] - 1):+.0f}\% \\
Moreno: same, 6 L/min, $R''_{{j\text{{-}}f}}$ [mm$^2$K/W] & {V['moreno_R']['published']} & {V['moreno_R']['model']:.1f} & {100 * (V['moreno_R']['model'] / V['moreno_R']['published'] - 1):+.0f}\% \\
Moreno 2022 (TPEL model, AC-100, 4.1 L/min), $R''_{{j\text{{-}}f}}$ [mm$^2$K/W] & {V['moreno22_R']['published']} & {V['moreno22_R']['model']:.1f} & {100 * (V['moreno22_R']['model'] / V['moreno22_R']['published'] - 1):+.0f}\% \\
3-D FD conduction (6 dies) vs lumped stack, design A, $R''$ [mm$^2$K/W] & {F['A']['R_fd']:.2f} (FD) & {F['A']['R_lumped']:.2f} & {100 * (F['A']['R_lumped'] / F['A']['R_fd'] - 1):+.0f}\% \\
{cfd_rows}\bottomrule
\end{{tabular}}""")

# ---------------- ceramic-free
w("tab_ceramic.tex", r"""
\begin{tabular}{lrr}
\toprule
Package (design A, same coolant side) & $R''$ cond.+conv. (FD) & $T_{j,max}$ [\textdegree C] \\
\midrule
DBC-embedded (Cu 0.8 / Si$_3$N$_4$ 0.32 / Cu 0.8) & """ + f"{F['A']['R_fd']:.2f} & {F['A']['Tj_fd']:.1f}" + r""" \\
""" + "\n".join(f"Ceramic-free, Cu spreader {x['t_s']:.0f} mm & {x['R_fd']:.2f} & {x['Tj_fd']:.1f} \\\\" for x in F["A_ceramic_free"]) + r"""
\bottomrule
\end{tabular}""")
print("tables written to", OUT)

# ---------------- CFD macros for the report text (selected design A, finest available mesh)
cfd = {}
for fpath in sorted(glob.glob(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "cfd_A_pinbank_*.json"))):
    cfd[os.path.basename(fpath)[4:-5]] = json.load(open(fpath))
m = []
if cfd:
    key = "A_pinbank_m1" if "A_pinbank_m1" in cfd else sorted(cfd)[-1]
    c = cfd[key]
    m += [rf"\newcommand{{\hcfd}}{{{c['h_cfd']:.0f}}}", rf"\newcommand{{\hmodel}}{{{c['h_model']:.0f}}}",
          rf"\newcommand{{\herr}}{{{100 * (c['h_ratio_model_over_cfd'] - 1):+.0f}}}",
          rf"\newcommand{{\dpcfd}}{{{c['dp_cfd']:.0f}}}", rf"\newcommand{{\dpmodel}}{{{c['dp_model']:.0f}}}",
          rf"\newcommand{{\dperr}}{{{100 * (c['dp_ratio_model_over_cfd'] - 1):+.0f}}}",
          rf"\newcommand{{\cfdit}}{{{c['iterations']}}}", rf"\newcommand{{\cfdrem}}{{{100 * c['flux_change_last_200_it']:.2f}}}",
          rf"\newcommand{{\cfdawet}}{{{c['A_wet_cfd'] * 1e6:.1f}}}", rf"\newcommand{{\cfdawetan}}{{{c['A_wet_analytic'] * 1e6:.1f}}}",
          rf"\newcommand{{\cfdre}}{{{c['Re_max']:.0f}}}", rf"\newcommand{{\cfdTout}}{{{c['T_out']:.3f}}}"]
    if "A_pinbank_m0" in cfd and key != "A_pinbank_m0":
        c0 = cfd["A_pinbank_m0"]
        m += [rf"\newcommand{{\hcfdcoarse}}{{{c0['h_cfd']:.0f}}}", rf"\newcommand{{\dpcfdcoarse}}{{{c0['dp_cfd']:.0f}}}",
              rf"\newcommand{{\gridchange}}{{{100 * (c['h_cfd'] / c0['h_cfd'] - 1):+.1f}}}"]
w("cfd_macros.tex", "\n".join(m) if m else r"\newcommand{\cfdpending}{1}")

def tex_sci(x):
    m, e = f"{x:.0e}".split("e")
    return rf"${m}\times10^{{{int(e)}}}$"


# ---------------- flow regime and property variation (calc/phase1/inverter_deprecated/regime_check.py, calc/phase1/inverter_deprecated/cfd_regime.py)
rc_path, rf_path = (projpaths.res(f) for f in ("regime_check.json", "regime_cfd.json"))
mr = []
if os.path.exists(rc_path):
    rc = json.load(open(rc_path))
    t2 = rc["part2b"]
    names = {"as_modelled": r"Zukauskas $(Pr/Pr_s)^{0.25}$, $Pr_s$ at mean wetted-surface $T$ (as in the model)",
             "base": r"Zukauskas $(Pr/Pr_s)^{0.25}$, $Pr_s$ at fin-base $T$ (earlier model version)",
             "sieder_tate": r"Sieder--Tate $(\mu/\mu_s)^{0.14}$ at mean wetted-surface $T$",
             "none": r"constant properties (variation ignored, as in the CFD)"}
    w("tab_regime.tex", r"""
\begin{tabular}{p{6.4cm}rrrrr}
\toprule
Wall-property treatment & $\frac{Pr}{Pr_s}$ & \shortstack{$h$\\W/m$^2$K} & \shortstack{$\Delta p$\\kPa} & \shortstack{$T_{j,max}$\\DBC} & \shortstack{$T_{j,max}$\\CF 3\,mm} \\
\midrule
""" + "\n".join(f"{names[k]} & {v['Pr_b'] / v['Pr_s']:.2f} & {v['h']:.0f} & {v['dp'] / 1e3:.2f} & {v['Tj_dbc']:.1f} & {v['Tj_cf3']:.1f} \\\\"
                for k, v in t2.items()) + r"""
\bottomrule
\end{tabular}""")
    p1, p2 = rc["part1"], rc["part2a"]
    a, n0 = t2["as_modelled"], t2["none"]
    mr += [rf"\newcommand{{\repin}}{{{p1['Re_pin_max']:.0f}}}", rf"\newcommand{{\rech}}{{{p1['Re_channel_Dh']:.0f}}}",
           rf"\newcommand{{\nuratio}}{{{p1['nu_ratio_AC110_over_WEG']:.1f}}}", rf"\newcommand{{\Prin}}{{{p2['Pr_in']:.1f}}}",
           rf"\newcommand{{\Prout}}{{{p2['Pr_out']:.1f}}}", rf"\newcommand{{\Tcout}}{{{p2['T_out']:.1f}}}",
           rf"\newcommand{{\hbulk}}{{{100 * p2['h_change_in_to_out']:+.1f}}}", rf"\newcommand{{\Tbase}}{{{a['T_base']:.0f}}}",
           rf"\newcommand{{\PrPrs}}{{{a['Pr_b'] / a['Pr_s']:.2f}}}", rf"\newcommand{{\hgain}}{{{100 * (a['h'] / n0['h'] - 1):.0f}}}",
           rf"\newcommand{{\TjCF}}{{{a['Tj_cf3']:.1f}}}", rf"\newcommand{{\TjNoCorr}}{{{n0['Tj_cf3']:.1f}}}",
           rf"\newcommand{{\dTjNoCorr}}{{{round(n0['Tj_cf3'], 1) - round(a['Tj_cf3'], 1):.1f}}}",
           rf"\newcommand{{\dTjBase}}{{{round(a['Tj_cf3'], 1) - round(t2['base']['Tj_cf3'], 1):.1f}}}",
           rf"\newcommand{{\Tsurf}}{{{a['T_surf']:.0f}}}",
           rf"\newcommand{{\dpNoCorr}}{{{100 * (n0['dp'] / a['dp'] - 1):.0f}}}",
           rf"\newcommand{{\rankdA}}{{{rc['ranking']['A']['change']:.1f}}}",
           rf"\newcommand{{\rankdCtwo}}{{{rc['ranking']['C2']['change']:.1f}}}",
           rf"\newcommand{{\rankdCone}}{{{rc['ranking']['C1']['change']:.1f}}}"]
if os.path.exists(rf_path):
    rg = json.load(open(rf_path))
    if "sst" in rg:
        s = rg["sst"]
        mr += [rf"\newcommand{{\sstdh}}{{{100 * s['h_change_vs_laminar']:+.2f}}}",
               rf"\newcommand{{\sstdp}}{{{100 * s['dp_change_vs_laminar']:+.2f}}}",
               rf"\newcommand{{\sstnutmax}}{{{s['nut_over_nu_max']:.2g}}}", rf"\newcommand{{\sstnutmean}}{{{s['nut_over_nu_volmean']:.2g}}}",
               rf"\newcommand{{\sstyplus}}{{{s['yplus_max']:.2f}}}", rf"\newcommand{{\sstit}}{{{s['iterations']}}}"]
    if "transient" in rg:
        t = rg["transient"]
        mr += [rf"\newcommand{{\trnft}}{{{t['n_flow_through']:.1f}}}", rf"\newcommand{{\trtend}}{{{1e3 * t['t_end']:.0f}}}",
               rf"\newcommand{{\trdh}}{{{100 * t['h_change_vs_steady']:+.1f}}}", rf"\newcommand{{\trdp}}{{{abs(100 * t['dp_change_vs_steady']):.1f}}}",
               rf"\newcommand{{\trhptp}}{{{100 * t['h_ptp_rel']:.2g}}}",
               rf"\newcommand{{\truyearly}}{{{100 * max(t['uy_ptp_early_10_30ms'][:4]):.2g}}}",
               rf"\newcommand{{\truyin}}{{{tex_sci(100 * t['uy_ptp_final_interior_max'])}}}",
               rf"\newcommand{{\truylast}}{{{100 * t['uy_ptp_final_lastrow_max']:.2g}}}"]
w("regime_macros.tex", "\n".join(mr) if mr else r"\newcommand{\regimepending}{1}")

# ---------------- elliptic pins (calc/phase1/inverter_deprecated/elliptic_check.py): screening + CFD
el_path = os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "elliptic_check.json")
me = []
if os.path.exists(el_path):
    el = json.load(open(el_path))
    cf = el.get("cfd", {})
    if "circle" in cf:
        w("tab_ellip.tex", r"""
\begin{tabular}{lrrrrrr}
\toprule
Pin shape (minor axis 0.75\,mm, $\ge$1\,mm gaps) & Rows & $h$ CFD & $\eta_f$ & $h_b$ & $\Delta p$ CFD & $T_{j,max}$ CF 3\,mm \\
 & in 15\,mm & W/m$^2$K & & W/m$^2$K & Pa & \textdegree C \\
\midrule
""" + "\n".join(f"{n} & {e['rows']} & {e['h']:.0f} & {e['eta']:.2f} & {e['hb']:.0f} ({100 * (e['hb_ratio'] - 1):+.0f}\\,\\%) & "
                f"{e['dp']:.0f} & {e['Tj_cf3']:.1f} \\\\" for n, e in cf.items()) + r"""
\bottomrule
\end{tabular}""")
        e3, c0 = cf.get("ellipse a/b=3"), cf["circle"]
        scr = {round(r["r"], 1): r for r in el["screening"] if abs(r["w"] - 0.75e-3) < 1e-9}
        me += [rf"\newcommand{{\elscreen}}{{{100 * (scr[3.0]['hb_ratio'] - 1):+.0f}}}"]
        if e3:
            me += [rf"\newcommand{{\elhthree}}{{{abs(100 * (e3['h'] / c0['h'] - 1)):.0f}}}",
                   rf"\newcommand{{\elhbthree}}{{{100 * (e3['hb_ratio'] - 1):+.0f}}}",
                   rf"\newcommand{{\eldpthree}}{{{abs(100 * (e3['dp'] / c0['dp'] - 1)):.0f}}}",
                   rf"\newcommand{{\elTjthree}}{{{e3['Tj_cf3']:.1f}}}", rf"\newcommand{{\elTjcircle}}{{{c0['Tj_cf3']:.1f}}}"]
w("ellip_macros.tex", "\n".join(me) if me else r"\newcommand{\ellippending}{1}")

# ---------------- conjugate fin-efficiency check (calc/phase1/inverter_deprecated/cht_check.py)
ch_path = os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "cht_check.json")
mc = []
if os.path.exists(ch_path):
    ch = json.load(open(ch_path))
    if "iso" in ch:
        mc += [rf"\newcommand{{\chtetacfd}}{{{ch['eta_o_cfd']:.3f}}}", rf"\newcommand{{\chtetamodel}}{{{ch['eta_o_model']:.3f}}}",
               rf"\newcommand{{\chtetaf}}{{{ch['eta_f_model']:.3f}}}",
               rf"\newcommand{{\chtcorr}}{{{100 * (ch['hb_correction'] - 1):+.1f}}}",
               rf"\newcommand{{\chtTj}}{{{ch['Tj_cf3_corrected']:.1f}}}", rf"\newcommand{{\chtTjref}}{{{ch['Tj_cf3_report']:.1f}}}",
               rf"\newcommand{{\chtdTj}}{{{round(ch['Tj_cf3_corrected'], 1) - round(ch['Tj_cf3_report'], 1):+.1f}}}",
               rf"\newcommand{{\chthwet}}{{{ch['h_wet_iso']:.0f}}}", rf"\newcommand{{\chthlayer}}{{{ch['h_wet_layered_m0']:.0f}}}",
               rf"\newcommand{{\chtbal}}{{{100 * max(abs(ch['real']['enthalpy_vs_wall']), abs(ch['iso']['enthalpy_vs_wall'])):.1f}}}",
               rf"\newcommand{{\chtQreal}}{{{ch['real']['Q']:.2f}}}", rf"\newcommand{{\chtQiso}}{{{ch['iso']['Q']:.2f}}}"]
        if os.path.exists(rc_path):                              # most conservative stack: no wall correction + CFD fin
            nc = json.load(open(rc_path))["part2b"]["none"]["Tj_cf3"]
            mc += [rf"\newcommand{{\chtworst}}{{{round(nc, 1) + round(ch['Tj_cf3_corrected'], 1) - round(ch['Tj_cf3_report'], 1):.1f}}}"]
w("cht_macros.tex", "\n".join(mc) if mc else r"\newcommand{\chtpending}{1}")

# ---------------- PR1 Q&A checks (calc/phase1/inverter_deprecated/pr1_qa_checks.py): ceramic-free for all candidates, qualitative-score perturbation
qa_path = os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "pr1_qa_checks.json")
if os.path.exists(qa_path):
    QA = json.load(open(qa_path))
    CFA, QP = QA["ceramic_free_fd"], QA["qual_perturbation"]

    def yn(T):
        return ("yes" if T <= 150 else "no") + " / " + ("yes" if T <= 175 else "no")

    rows = [f"{c} & {v['DBC_Tj']:.1f} & " + " & ".join(f"{r['Tj_fd']:.1f}" for r in v["rows"]) +
            f" & {v['gain']:.1f} & {yn(v['best']['Tj_fd'])} \\\\" for c, v in CFA.items()]
    w("tab_ceramic_all.tex", r"""
\begin{tabular}{lrrrrrrc}
\toprule
$T_{j,max}$ [\textdegree C], 3-D FD & DBC & \multicolumn{4}{c}{Cu spreader $t_s$ [mm]} & Gain & $\le$150 / $\le$175\,\textdegree C \\
\cmidrule(lr){3-6}
 & & 1 & 2 & 3 & 4 & [K] & (best $t_s$) \\
\midrule
""" + "\n".join(rows) + r"""
\bottomrule
\end{tabular}""")

    def ws(d):
        """Win shares, largest first, without 0 %."""
        return ", ".join(f"{k} {100 * v:.0f}\\,\\%" for k, v in sorted(d.items(), key=lambda kv: -kv[1]) if round(100 * v) > 0)

    def tots(d):
        return ", ".join(f"{k} {v:.2f}" for k, v in sorted(d.items(), key=lambda kv: -kv[1]) if v > 0)

    def bias(b):
        t = b["total"]
        other = max(v for k, v in t.items() if k != b["winner"])
        return f"{b['winner']} wins ({t[b['winner']]:.2f} vs {other:.2f})"

    q1, q2 = QP["phase1_DBC"], QP["phase1_allCF"]
    w("tab_qual_sens.tex", r"""
\begin{tabular}{>{\raggedright\arraybackslash}p{5.4cm}>{\raggedright\arraybackslash}p{3.6cm}>{\raggedright\arraybackslash}p{4.8cm}}
\toprule
Check (qualitative scores $\pm1$, clipped to 1--5) & DBC package (baseline) & All single-phase ceramic-free \\
\midrule
Baseline totals & """ + tots(q1["base"]) + " & " + tots(q2["base"]) + r""" \\
Single $\pm1$ edits that change the winner & """ + f"{len(q1['single_edit_flips']) or 'none'} of {q1['n_single_edits']} & "
      f"{len(q2['single_edit_flips']) or 'none'} of {q2['n_single_edits']}" + r""" \\
Random weights only (existing check) & """ + ws(q1["weights_only_reference"]) + r""" & -- \\
Random $\pm1$ on every score, baseline weights & """ + ws(q1["mc_scores"]) + " & " + ws(q2["mc_scores"]) + r""" \\
Random $\pm1$ scores and random weights & """ + ws(q1["mc_scores_and_weights"]) + " & " + ws(q2["mc_scores_and_weights"]) + r""" \\
Every D score $+1$ & """ + bias(q1["bias"]["D all +1"]) + " & " + bias(q2["bias"]["D all +1"]) + r""" \\
Every A score $-1$ & """ + bias(q1["bias"]["A all -1"]) + " & " + bias(q2["bias"]["A all -1"]) + r""" \\
Tie: uniform shift of the runner-up's scores & """ + f"{q1['breakeven_shift']['runner_up']} $+${q1['breakeven_shift']['points']:.2f} & "
      f"{q2['breakeven_shift']['runner_up']} $+${q2['breakeven_shift']['points']:.2f}" + r""" \\
\bottomrule
\end{tabular}""")

    best = {c: v["best"]["Tj_fd"] for c, v in CFA.items()}
    gains = [v["gain"] for v in CFA.values()]
    tc = QA["matrix_cf"]["total"]
    mq = [rf"\newcommand{{\cfB}}{{{best['B']:.1f}}}", rf"\newcommand{{\cfCone}}{{{best['C1']:.1f}}}",
          rf"\newcommand{{\cfCtwo}}{{{best['C2']:.1f}}}", rf"\newcommand{{\cfAbest}}{{{best['A']:.1f}}}",
          rf"\newcommand{{\cfGlo}}{{{min(gains):.0f}}}", rf"\newcommand{{\cfGhi}}{{{max(gains):.0f}}}",
          rf"\newcommand{{\cfLead}}{{{best['C2'] - best['A']:.0f}}}",
          rf"\newcommand{{\cfTotA}}{{{tc['A']:.2f}}}", rf"\newcommand{{\cfTotD}}{{{tc['D']:.2f}}}",
          rf"\newcommand{{\cfTotCone}}{{{tc['C1']:.2f}}}", rf"\newcommand{{\cfTotCtwo}}{{{tc['C2']:.2f}}}",
          rf"\newcommand{{\qsN}}{{{q1['n_single_edits']}}}",
          rf"\newcommand{{\qsA}}{{{100 * q1['mc_scores']['A']:.0f}}}", rf"\newcommand{{\qsD}}{{{100 * q1['mc_scores']['D']:.0f}}}",
          rf"\newcommand{{\qsWA}}{{{100 * q1['mc_scores_and_weights']['A']:.0f}}}",
          rf"\newcommand{{\qsWD}}{{{100 * q1['mc_scores_and_weights']['D']:.0f}}}",
          rf"\newcommand{{\qsBE}}{{{q1['breakeven_shift']['points']:.2f}}}",
          rf"\newcommand{{\qsBiasD}}{{{q1['bias']['D all +1']['total']['D']:.2f}}}",
          rf"\newcommand{{\qsBiasA}}{{{q1['bias']['D all +1']['total']['A']:.2f}}}"]
    w("qa_macros.tex", "\n".join(mq))
    print("PR1 Q&A tables written")
