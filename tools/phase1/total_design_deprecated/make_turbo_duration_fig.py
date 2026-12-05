"""Turbo duration figure (results/phase1/total_design_deprecated/turbo_duration.json, calc/phase1/total_design_deprecated/turbo_duration.py): temperatures during a 150 kW / 20 L/min turbo
at 25 and 40 C ambient against their limits, with the motor's rated peak time.
Writes report/phase1/total_design_deprecated/td_turbo_duration.png.  Run: .venv/bin/python tools/phase1/total_design_deprecated/make_turbo_duration_fig.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = projpaths.ROOT
R = json.load(open(os.path.join(ROOT, "results", "phase1", "total_design_deprecated", "turbo_duration.json")))
INK, SUB, GRID = "#1a1a1a", "#5a5a5a", "#d9d9d9"
BLUE, ORANGE, AQUA, MAGENTA = "#257de0", "#f47230", "#00b894", "#ee7fac"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": SUB, "axes.labelcolor": INK, "xtick.color": SUB,
                     "ytick.color": SUB, "font.family": "DejaVu Sans"})
fig, axs = plt.subplots(1, 2, figsize=(7.6, 3.2), sharey=False)
for ax, Ta in zip(axs, ("25", "40")):
    c = R["cases"][Ta]
    h = c["hist"]
    t = [r["t"] / 60 for r in h]
    ax.plot(t, [r["Tj"] for r in h], color=ORANGE, lw=2.0)
    ax.plot(t, [r["T_core"] for r in h], color=BLUE, lw=2.0)
    ax.plot(t, [r["T_inv_in"] for r in h], color=AQUA, lw=2.0)
    ax.plot(t, [r["T_b"] for r in h], color=MAGENTA, lw=2.0)
    for y, lab in ((150, "T_j target 150 °C"), (65, "cell 65 °C (USABC, design limit)")):
        ax.axhline(y, color=SUB, lw=0.8, ls="--")
        ax.text(59.5, y + 1.5, lab, ha="right", fontsize=6.5, color=SUB)
    ax.axvline(1.0, color=INK, lw=1.2)
    ax.text(1.4, 95, "motor rated\npeak 60 s", fontsize=6.8, color=INK, va="center")
    for k, col, y in (("tj_target", ORANGE, 150), ("cell_usabc", BLUE, 65)):
        if k in c["first"]:
            tm = c["first"][k] / 60
            ax.plot([tm], [y], "o", ms=6, color=col, mec="white", mew=1.5, zorder=5)
            ax.annotate(f"{tm:.1f} min", (tm, y), xytext=(4, -12), textcoords="offset points", fontsize=7, color=INK)
    ends = [("inverter T_j", h[-1]["Tj"]), ("cell core", h[-1]["T_core"]), ("inverter inlet", h[-1]["T_inv_in"]),
            ("battery inlet", h[-1]["T_b"])]
    ax.set_title(f"ambient {Ta} °C (chiller ≤ 6.5 kW)", fontsize=8.5, loc="left", color=INK)
    ax.set_xlim(0, 60)
    ax.set_ylim(20, 175)
    ax.set_xlabel("time in turbo [min]")
    ax.grid(True, color=GRID, lw=0.5)
    ax.spines[["top", "right"]].set_visible(False)
axs[0].set_ylabel("temperature [°C]")
axs[1].legend([plt.Line2D([], [], color=c, lw=2) for c in (ORANGE, BLUE, AQUA, MAGENTA)],
              ["inverter T_j", "cell core", "inverter inlet (= battery outlet)", "battery inlet"], frameon=False,
              fontsize=6.8, loc="center right")
fig.text(0.01, 0.01, "150 kW, 20 L/min; battery heat 9.0 kW enters the coolant with the cell time constant (221 s); "
         "radiator UA ~ branch flow; calc/phase1/total_design_deprecated/turbo_duration.py", fontsize=6.3, color=SUB)
fig.tight_layout(rect=(0, 0.05, 1, 1))
out = os.path.join(ROOT, "report", "phase1", "total_design_deprecated", "td_turbo_duration.png")
fig.savefig(out, dpi=220)
print(out)
