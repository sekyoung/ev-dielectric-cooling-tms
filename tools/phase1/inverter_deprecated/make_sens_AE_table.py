"""Table + macros for the A + E operating-point sensitivity (3-D FD), from results/phase1/inverter_deprecated/sens_AE_fd.json (calc/phase1/inverter_deprecated/sens_AE_fd.py).
Writes report/phase1/inverter_deprecated/tables/tab_sens_AE.tex (Korean, PR1), tab_sens_AE_en.tex (report) and sens_AE_macros.tex.  Run: .venv/bin/python tools/phase1/inverter_deprecated/make_sens_AE_table.py
Allowable T_in and Q_die for the 150 C target use the computed slopes (linear in T_in, power law in Q_die).
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os

ROOT = projpaths.ROOT
OUT = os.path.join(ROOT, "report", "phase1", "inverter_deprecated", "tables")
d = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "sens_AE_fd.json")))
C, k = d["cases"], d["coef"]
b = C["base"]
TARGET = 150.0
Tin_max = b["T_in"] + (TARGET - b["Tj"]) / k["dTj_dTin"]
Q_max = b["Q_die"] * ((TARGET - b["T_in"]) / b["theta"]) ** (1 / k["S_Q"])

rows = [("기준 (65\\,\\textdegree C, 113\\,W, 3.33\\,L/min, AC-110)", "base", "--"),
        ("$T_{in}$ 40\\,\\textdegree C", "Tin40", None), ("$T_{in}$ 85\\,\\textdegree C (DOE 상한)", "Tin85", None),
        ("발열 90\\,W/다이", "Q90", None), ("발열 172\\,W/다이", "Q172", None),
        ("유량 $-$20\\,\\% (2.67\\,L/min)", "flow80", None), ("유체 AC-122", "AC122", None),
        ("$h_b\\times0.8$ (상관식 불확실성)", "hb08", None), ("$h_b\\times1.2$", "hb12", None)]
lines = []
for label, key, _ in rows:
    c = C[key]
    dT = "--" if key == "base" else f"{c['Tj'] - b['Tj']:+.1f}".replace("-", "$-$")
    lines.append(f"{label} & {c['hb']:.0f} & {c['dp'] / 1e3:.2f} & {c['Tj']:.1f} & {dT} \\\\")
tab = r"""\begin{tabular}{lrrrr}
\toprule
경우 (한 번에 하나만 바꿈) & $h_b$ [W/m$^2$K] & $\Delta p$ [kPa] & $T_{j,max}$ [\textdegree C] & $\Delta T_j$ [K] \\
\midrule
""" + "\n".join(lines) + r"""
\midrule
\multicolumn{5}{l}{$\mathrm{d}T_j/\mathrm{d}T_{in}=%.2f$\,K/K,\ \ $S_Q=%.2f$,\ \ $S_{\dot V}=%.2f$,\ \ $S_W=%.2f$,\ \ $S_h=%.2f$} \\
\bottomrule
\end{tabular}""" % (k["dTj_dTin"], k["S_Q"], k["S_V"], k["S_W"], k["S_h"])
open(os.path.join(OUT, "tab_sens_AE.tex"), "w").write(tab + "\n")


def m(name, v):
    return rf"\newcommand{{\{name}}}{{{v}}}"


mac = [m("sAEdTin", f"{k['dTj_dTin']:.2f}"), m("sAESQ", f"{k['S_Q']:.2f}"),
       m("sAESV", f"{k['S_V']:.2f}"), m("sAESW", f"{k['S_W']:.2f}"), m("sAESh", f"{k['S_h']:.2f}"),
       m("sAETinMax", f"{Tin_max:.0f}"), m("sAEQMax", f"{Q_max:.0f}"),
       m("sAETjEightyFive", f"{C['Tin85']['Tj']:.0f}"), m("sAETjQhi", f"{C['Q172']['Tj']:.0f}")]
open(os.path.join(OUT, "sens_AE_macros.tex"), "w").write("\n".join(mac) + "\n")
print(tab)
print("\n".join(mac))

# English table for report/phase1/inverter_deprecated (same numbers)
rows_en = [("Baseline (65\\,\\textdegree C, 113\\,W/die, 3.33\\,L/min, AC-110)", "base"), ("$T_{in}$ 40\\,\\textdegree C", "Tin40"),
           ("$T_{in}$ 85\\,\\textdegree C (DOE cap)", "Tin85"), ("Heat load 90\\,W/die", "Q90"), ("Heat load 172\\,W/die", "Q172"),
           ("Flow $-$20\\,\\% (2.67\\,L/min)", "flow80"), ("Fluid AC-122", "AC122"),
           ("$h_b\\times0.8$ (correlation uncertainty)", "hb08"), ("$h_b\\times1.2$", "hb12")]
lines_en = []
for label, key in rows_en:
    c = C[key]
    dT = "--" if key == "base" else f"{c['Tj'] - b['Tj']:+.1f}".replace("-", "$-$")
    lines_en.append(f"{label} & {c['hb']:.0f} & {c['dp'] / 1e3:.2f} & {c['Tj']:.1f} & {dT} \\\\")
tab_en = r"""\begin{tabular}{lrrrr}
\toprule
Case (one input changed) & $h_b$ [W/m$^2$K] & $\Delta p$ [kPa] & $T_{j,max}$ [\textdegree C] & $\Delta T_j$ [K] \\
\midrule
""" + "\n".join(lines_en) + r"""
\midrule
\multicolumn{5}{l}{$\mathrm{d}T_j/\mathrm{d}T_{in}=%.2f$\,K/K,\ \ $S_Q=%.2f$,\ \ $S_{\dot V}=%.2f$,\ \ $S_W=%.2f$,\ \ $S_h=%.2f$} \\
\bottomrule
\end{tabular}""" % (k["dTj_dTin"], k["S_Q"], k["S_V"], k["S_W"], k["S_h"])
open(os.path.join(OUT, "tab_sens_AE_en.tex"), "w").write(tab_en + "\n")
