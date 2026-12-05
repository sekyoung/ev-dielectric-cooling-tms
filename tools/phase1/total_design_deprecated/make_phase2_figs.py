"""PR2 figure: chiller duty vs motor/radiator split ratio x (results/phase1/total_design_deprecated/phase2_loop.json, calc/phase1/total_design_deprecated/phase2_loop.py).
Two panels (25 / 40 C ambient), one line per load case; solid = feasible, dotted = violates a constraint; dot = chosen x.
Writes figs/phase1/total_design_deprecated/fig16_loop_split.png.  Run: .venv/bin/python tools/phase1/total_design_deprecated/make_phase2_figs.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = projpaths.ROOT
R = json.load(open(os.path.join(ROOT, "results", "phase1", "total_design_deprecated", "phase2_loop.json")))
INK, SUB, GRID = "#1a1a1a", "#5a5a5a", "#d9d9d9"
COL = {"peak": "#2a78d6", "cont": "#eb6834"}           # dataviz reference palette, categorical slots 1-2
LAB = {"peak": "100 kW (as steady)", "cont": "55 kW continuous"}

plt.rcParams.update({"font.size": 9, "axes.edgecolor": SUB, "axes.labelcolor": INK, "xtick.color": SUB,
                     "ytick.color": SUB, "font.family": "DejaVu Sans"})
fig, axs = plt.subplots(1, 2, figsize=(7.4, 2.9), sharey=True)
for ax, Ta in zip(axs, (25, 40)):
    for case in ("peak", "cont"):
        rows = R["sweep"][f"{case}_{Ta}"]
        xs = [r["x"] for r in rows]
        q = [r["Q_ch"] / 1e3 for r in rows]
        f = [r["feasible"] for r in rows]
        ax.plot(xs, q, color=COL[case], lw=1.2, ls=":", alpha=0.7)
        ax.plot([x if ok else float("nan") for x, ok in zip(xs, f)], [v if ok else float("nan") for v, ok in zip(q, f)],
                color=COL[case], lw=2.0, label=LAB[case])
        b = R["best"][f"{case}_{Ta}"]
        ax.plot(b["x"], b["Q_ch"] / 1e3, "o", ms=7, color=COL[case], mec="white", mew=2, zorder=5)
        ax.annotate(f"x = {b['x']:.2f}\n{b['Q_ch']/1e3:.1f} kW", (b["x"], b["Q_ch"] / 1e3), xytext=(6, 6),
                    textcoords="offset points", fontsize=8, color=INK)
    ax.set_title(f"ambient {Ta} °C", fontsize=9, color=INK, loc="left")
    ax.set_xlabel("flow fraction through motor + radiator, x")
    ax.set_xlim(0, 1)
    ax.grid(True, color=GRID, lw=0.5)
    ax.spines[["top", "right"]].set_visible(False)
axs[0].set_ylabel("chiller duty  $Q_{ch}$  [kW]")
axs[0].set_ylim(bottom=0)
axs[0].legend(frameon=False, fontsize=8, loc="upper right")
fig.text(0.01, 0.01, "solid: all constraints met (chiller out ≥ 15 °C, motor out ≤ 100 °C, battery in 30 °C); dotted: violated. Radiator UA 300 W/K (HYDAC OK-ELD 4.5 catalogue).",
         fontsize=7, color=SUB)
fig.tight_layout(rect=(0, 0.05, 1, 1))
out = os.path.join(ROOT, "figs", "phase1", "total_design_deprecated", "fig16_loop_split.png")
fig.savefig(out, dpi=220)
print(out)
