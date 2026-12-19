"""Result figures for the Phase 1 report (static, light, print): figs/fig3..fig5.

Run after calc/phase1/inverter_deprecated/run_phase1.py and calc/phase1/inverter_deprecated/fd_correct.py:  .venv/bin/python tools/phase1/inverter_deprecated/make_results_figs.py
Palette: dataviz reference categorical slots 1-5 in fixed order (A..D); direct labels on every series.
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = projpaths.ROOT
R = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase1.json")))
F = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase1_fd.json")))
OUT = os.path.join(ROOT, "figs", "phase1", "inverter_deprecated")
COL = {"A": "#2a78d6", "B": "#eb6834", "C1": "#1baf7a", "C2": "#eda100", "D": "#e87ba4"}
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e4e3df"
NAME = {"A": "A pin-fin channel", "B": "B jets, flat", "C1": "C1 jets + pins", "C2": "C2 slot manifold + pins",
        "D": "D two-phase (R245fa)"}
plt.rcParams.update({"font.size": 9, "font.family": "DejaVu Sans", "axes.edgecolor": INK2, "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False})


def save(fig, name):
    for ext in ("png", "svg"):
        fig.savefig(os.path.join(OUT, f"{name}.{ext}"), dpi=200, bbox_inches="tight")
    plt.close(fig)


# ---------------- Fig 3: R''_j-f vs pumping power (lumped model, flow varied up to the DOE cap)
fig, ax = plt.subplots(figsize=(7.2, 4.3))
for c in ("A", "B", "C1", "C2"):
    pts = [p for p in R["curves"][c]]
    xs = [p["W"] for p in pts]
    ys = [p["R"] for p in pts]
    ax.plot(xs, ys, color=COL[c], lw=2, marker="o", ms=4.5, mec="white", mew=1.0, zorder=3)
    ax.plot(xs[-1], ys[-1], marker="o", ms=9, mfc="white", mec=COL[c], mew=2, zorder=4)
    ax.annotate(NAME[c], (xs[-1], ys[-1]), xytext=(8, 0), textcoords="offset points", va="center", fontsize=8.5, color=INK)
d = R["best"]["D"]
ax.plot(d["W"], d["R_brief"], marker="D", ms=8, color=COL["D"], mec="white", mew=1.2, zorder=4)
ax.annotate(NAME["D"] + "\n(T_sat = 65 °C, x_out = 0.3)", (d["W"], d["R_brief"]), xytext=(8, -2), textcoords="offset points",
            va="center", fontsize=8.5, color=INK)
ax.axvline(R["W_ref"], color=INK2, lw=1, ls=(0, (4, 3)))
ax.text(R["W_ref"] * 1.05, 44.0, "W_ref = 0.25 W/module\n(not reached: flow cap binds)", color=INK2, fontsize=8, va="top")
ax.set_xscale("log")
ax.set_xlabel("Heat-sink pumping power per module [W]  (log scale)")
ax.set_ylabel("R''_th,j-f  [mm²K/W]  (lumped model)")
ax.grid(True, color=GRID, lw=0.6, zorder=0)
ax.set_xlim(0.003, 1.5)
ax.set_ylim(5, 45)
ax.set_title("Thermal resistance vs. pumping power: open circle = DOE flow cap (3.33 L/min/module) reached",
             loc="left", fontsize=9.5, color=INK)
save(fig, "fig3_R_vs_W")

# ---------------- Fig 4: final T_j,max (FD-corrected) and dp, small multiples
cands = ["A", "B", "C1", "C2", "D"]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(9.6, 3.6), gridspec_kw=dict(width_ratios=[1.35, 1], wspace=0.55))
y = list(range(len(cands)))[::-1]
for yi, c in zip(y, cands):
    t = F[c]["Tj_fd"]
    a1.barh(yi, t - 65, left=65, height=0.56, color=COL[c], edgecolor="white", linewidth=2, zorder=3)
    a1.text(t + 2, yi, f"{t:.0f} °C", va="center", fontsize=8.5, color=INK, bbox=dict(fc="white", ec="none", pad=0.6))
    a1.plot([F[c]["Tj_lumped"]] * 2, [yi - 0.3, yi + 0.3], color=INK, lw=1.4, zorder=4)
cf = min(F["A_ceramic_free"], key=lambda r: r["Tj_fd"])
a1.barh(-1.0, cf["Tj_fd"] - 65, left=65, height=0.56, color="white", edgecolor=COL["A"], linewidth=2, hatch="////", zorder=3)
a1.text(cf["Tj_fd"] + 2, -1.0, f"{cf['Tj_fd']:.0f} °C", va="center", fontsize=8.5, color=INK, bbox=dict(fc="white", ec="none", pad=0.6))
a1.set_ylim(-1.85, 4.5)
for x, lab in ((150, "target 150 °C"), (175, "limit 175 °C")):
    a1.axvline(x, color=INK2, lw=1, ls=(0, (4, 3)), zorder=2)
    a1.text(x - 1.5 if x == 150 else x + 1.5, -1.62, lab, ha="right" if x == 150 else "left", fontsize=7.5, color=INK2,
            va="center")
a1.set_yticks(y + [-1.0], [NAME[c] for c in cands] + ["A + ceramic-free\n(3 mm Cu spreader)"])
a1.set_xlim(65, 260)
a1.set_xlabel("T_j,max [°C]  (3-D FD conduction, T_in = 65 °C)")
a1.grid(True, axis="x", color=GRID, lw=0.6, zorder=0)
a1.set_title("Max junction temperature  (| = lumped model)", loc="left", fontsize=9.5, color=INK)
for yi, c in zip(y, cands):
    dp = R["best"][c]["dp"] / 1e3
    a2.barh(yi, dp, height=0.56, color=COL[c], edgecolor="white", linewidth=2, zorder=3)
    a2.text(dp + 0.15, yi, f"{dp:.1f}", va="center", fontsize=8.5, color=INK)
a2.axvline(10, color=INK2, lw=1, ls=(0, (4, 3)))
a2.text(9.85, -0.62, "cap 10 kPa", ha="right", fontsize=7.5, color=INK2, va="center")
a2.set_yticks(y, [c for c in cands])
a2.set_xlim(0, 11.5)
a2.set_ylim(-0.85, 4.5)
a2.set_xlabel("Heat-sink Δp [kPa]")
a2.grid(True, axis="x", color=GRID, lw=0.6, zorder=0)
a2.set_title("Pressure drop at the operating point", loc="left", fontsize=9.5, color=INK)
save(fig, "fig4_Tj_dp")

# ---------------- Fig 5: ceramic-free spreader thickness (FD) vs DBC baseline, single series
fig, ax = plt.subplots(figsize=(5.4, 3.3))
ts = [r["t_s"] for r in F["A_ceramic_free"]]
Rs = [r["R_fd"] for r in F["A_ceramic_free"]]
ax.plot(ts, Rs, color=COL["A"], lw=2, marker="o", ms=6, mec="white", mew=1.2, zorder=3)
for t, r_ in zip(ts, Rs):
    ax.annotate(f"{r_:.1f}", (t, r_), xytext=(0, 7), textcoords="offset points", ha="center", fontsize=8, color=INK)
ax.axhline(F["A"]["R_fd"], color=INK2, lw=1, ls=(0, (4, 3)))
ax.text(4.0, F["A"]["R_fd"] + 0.12, f"DBC-embedded baseline {F['A']['R_fd']:.1f}", ha="right", fontsize=8, color=INK2)
ax.set_xlabel("Cu spreader thickness t_s [mm] (ceramic-free)")
ax.set_ylabel("R''_j-f, cond.+conv. [mm²K/W]")
ax.set_title("Design A: ceramic-free spreader (3-D FD)", loc="left", fontsize=9.5, color=INK)
ax.grid(True, color=GRID, lw=0.6, zorder=0)
ax.set_ylim(15, 20)
save(fig, "fig5_ceramic_free")
print("wrote figs/phase1/inverter_deprecated/fig3_R_vs_W, fig4_Tj_dp, fig5_ceramic_free")
