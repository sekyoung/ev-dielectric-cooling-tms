"""Figure for the Phase 1.5 report (R-1336mzz(Z) two-phase variant): figs/phase1/inverter_deprecated/fig8_phase15_r1336.(png|svg).
(a) saturation pressure vs temperature with the DOE inlet-pressure limit; (b) T_j,max (3-D FD, ceramic-free 3 mm) vs T_sat.
Run after calc/phase1/inverter_deprecated/phase15_r1336.py:  .venv/bin/python tools/phase1/inverter_deprecated/make_phase15_figs.py
Palette: same categorical slots as the Phase 1 figures (D = slot 5); fluids in fixed order.
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = projpaths.ROOT
P = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase15_r1336.json")))
F = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase1_fd.json")))
INK, INK2 = "#0b0b0b", "#52514e"
COL = {"R245fa": "#e87ba4", "R1336mzz(Z)": "#2a78d6", "R1336mzz(E)": "#1baf7a"}
plt.rcParams.update({"font.size": 9, "font.family": "DejaVu Sans", "axes.edgecolor": INK2, "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False})
P_DOE = (101325 + 25 * 6894.76) / 1e5

fig, (a, b) = plt.subplots(1, 2, figsize=(9.6, 3.9))
for fl, pts in P["psat_curves"].items():
    a.plot([t for t, _ in pts], [p for _, p in pts], color=COL[fl], lw=2)
    a.annotate(fl, (pts[-1][0], pts[-1][1]), xytext=(4, 0), textcoords="offset points", va="center", fontsize=8.5, color=INK)
a.axhline(P_DOE, color=INK2, lw=1, ls=(0, (4, 3)))
a.text(91, P_DOE - 0.75, f"DOE inlet limit 25 psig ({P_DOE:.2f} bar abs)", color=INK2, fontsize=8, ha="right")
a.axvline(65, color=INK2, lw=0.8, ls=":")
a.text(65.5, 11.0, "Phase 1 basis 65 °C", color=INK2, fontsize=8)
tz = P["T_sat_DOE"]["R1336mzz(Z)"]
a.plot(tz, P_DOE, marker="o", ms=7, mfc="white", mec=COL["R1336mzz(Z)"], mew=2, zorder=4)
a.annotate(f"R1336mzz(Z) boils at\n{tz:.1f} °C at the limit", (tz, P_DOE), xytext=(36, 6.2), textcoords="data",
            fontsize=8.5, color=INK, arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8))
a.set_xlim(30, 92)
a.set_ylim(0, 12)
a.set_xlabel("Saturation temperature [°C]")
a.set_ylabel("Saturation pressure [bar abs]")
a.set_title("(a) Pressure needed to boil at T_sat", fontsize=9.5, loc="left")

for geom, ls, mk in (("re-opt.", "-", "o"), ("A pins", (0, (5, 2)), "s")):
    pts = sorted([s for s in P["sweep"] if s["geom"] == geom], key=lambda s: s["Tsat"])
    b.plot([s["Tsat"] for s in pts], [s["Tj_fd"] for s in pts], color=COL["R1336mzz(Z)"], lw=2, ls=ls, marker=mk, ms=4.5,
           mec="white", mew=1.0)
    lab = "R1336mzz(Z), pins re-optimised" if geom == "re-opt." else "R1336mzz(Z), A pins as built"
    mid = [s for s in pts if s["Tsat"] == 50.0][0]
    b.annotate(lab, (mid["Tsat"], mid["Tj_fd"]), xytext=(4, -16) if geom == "re-opt." else (-98, 14),
               textcoords="offset points", fontsize=8.5, color=INK)
a_sp = [c for c in F["A_ceramic_free"] if c["t_s"] == 3.0][0]["Tj_fd"]
b.axhline(150, color=INK2, lw=1, ls=(0, (4, 3)))
b.text(40.3, 151.2, "target 150 °C", color=INK2, fontsize=8)
b.axhline(a_sp, color="#7a7a75", lw=1.2)
b.text(40.3, a_sp - 3.6, f"single-phase A, AC-110 at 65 °C ({a_sp:.1f} °C)", color=INK2, fontsize=8)
b.axvline(tz, color=INK2, lw=0.8, ls=":")
mz = {s["geom"]: s["chf_margin"] for s in P["sweep"] if abs(s["Tsat"] - round(tz, 2)) < 1e-6}
b.text(tz - 0.4, 124, f"CHF margin\n{mz['A pins']:.2f} (A pins)\n{mz['re-opt.']:.2f} (re-opt.)", color=INK2, fontsize=8, ha="right")
b.text(tz - 0.4, 134, "DOE pressure limit", color=INK2, fontsize=8, ha="right")
b.set_xlim(39, 66)
b.set_xlabel("Saturation temperature in the cold plate [°C]")
b.set_ylabel("T_j,max [°C]  (3-D FD, ceramic-free 3 mm Cu)")
b.set_title("(b) Junction temperature, R1336mzz(Z)", fontsize=9.5, loc="left")
fig.tight_layout()
for ext in ("png", "svg"):
    fig.savefig(os.path.join(ROOT, "figs", "phase1", "inverter_deprecated", f"fig8_phase15_r1336.{ext}"), dpi=200, bbox_inches="tight")
print("figs/phase1/inverter_deprecated/fig8_phase15_r1336 written")
