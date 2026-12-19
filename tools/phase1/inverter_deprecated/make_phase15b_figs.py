"""Figures for Phase 1.5b (two-phase cold plate and fluids), from results/phase1/inverter_deprecated/phase15_twophase.json:
  fig9_tj_options     T_j,max of the six options (gates marked)
  fig10_heatsink      vapour-quality maps of the A cold plate vs the new manifold plate + profiles along the flow
  fig11_decision      weighted decision matrix (scores 1-5, totals, random-weight win share)
Run after calc/phase1/inverter_deprecated/phase15_twophase.py:  .venv/bin/python tools/phase1/inverter_deprecated/make_phase15b_figs.py
Palette: categorical slots in fixed order (single-phase grey, R-1336mzz(Z) slot 1, Novec 649 slot 3); sequential blue
for quality maps and scores. Direct labels; no dual axes.
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Rectangle, FancyArrowPatch

ROOT = projpaths.ROOT
D = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase15_twophase.json")))
O = {o["key"]: o for o in D["options"]}
ORDER = ["P1", "A1", "A2-Z", "M2-Z", "A2-N", "M2-N"]
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e4e3df"
COL = {"1-phase": "#8a8984", "Z": "#2a78d6", "N": "#1baf7a"}
SEQ = LinearSegmentedColormap.from_list("seq", ["#f2f6fc", "#9dc0ee", "#2a78d6", "#0d3b80"])
DIES_X = ((4.5, 9.5), (20.5, 25.5))
DIES_Y = ((6.96, 11.96), (14.5, 19.5), (22.04, 27.04))
plt.rcParams.update({"font.size": 9, "font.family": "DejaVu Sans", "axes.edgecolor": INK2, "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False})
SHORT = {"P1": "P1  A + Cu 3 mm, AC-110\n(Phase 1 pick, 1-phase)", "A1": "A1  A on DBC, AC-110\n(1-phase)",
         "A2-Z": "A2-Z  A plate on DBC,\nboiling R-1336mzz(Z)", "M2-Z": "M2-Z  new manifold plate,\nboiling R-1336mzz(Z)",
         "A2-N": "A2-N  A plate on DBC,\nboiling Novec 649", "M2-N": "M2-N  new manifold plate,\nboiling Novec 649"}


def colour(k):
    return COL["1-phase"] if O[k]["mode"] == "1-phase" else COL[k[-1]]


def save(fig, name):
    for ext in ("png", "svg"):
        fig.savefig(os.path.join(ROOT, "figs", "phase1", "inverter_deprecated", f"{name}.{ext}"), dpi=200, bbox_inches="tight")
    plt.close(fig)


# ---------------- fig 9: T_j,max
fig, ax = plt.subplots(figsize=(7.6, 4.2))
ys = np.arange(len(ORDER))[::-1]
for y, k in zip(ys, ORDER):
    o = O[k]
    gated = not D["gates"][k]
    ax.barh(y, o["Tj"], height=0.62, color=colour(k), alpha=0.35 if gated else 1.0,
            hatch="////" if gated else None, edgecolor="white", linewidth=1.5)
    txt = f"{o['Tj']:.1f} °C"
    if k == "P1":
        txt += f"  ({o['Tj_cht']:.1f} with CFD fin correction)"
    if O[k]["mode"] == "2-phase":
        txt += f"   CHF margin {o['chf_margin_mean']:.2f}" + ("  → fails CHF gate" if gated else "")
    ax.text(o["Tj"] + 1.5, y, txt, va="center", fontsize=8.2, color=INK)
ax.set_yticks(ys)
ax.set_yticklabels([SHORT[k] for k in ORDER], fontsize=8.2)
for v, lab in ((150, "target 150 °C"), (175, "SiC limit 175 °C")):
    ax.axvline(v, color=INK2, lw=1, ls=(0, (4, 3)))
    ax.text(v + 1, -0.62, lab, ha="left", fontsize=8, color=INK2)
ax.set_xlim(60, 240)
ax.set_ylim(-0.8, len(ORDER) - 0.5)
ax.set_xlabel("T_j,max [°C]  (3-D FD conduction, 113 W per die)")
ax.set_title("Junction temperature: Phase 1 pick vs two-phase options (DBC package for boiling fluids)", fontsize=9.5, loc="left")
ax.grid(axis="x", color=GRID, lw=0.6)
ax.set_axisbelow(True)
save(fig, "fig9_tj_options")

# ---------------- fig 10: heat sink -- where the vapour is
fig = plt.figure(figsize=(9.8, 7.4))
gs = fig.add_gridspec(2, 2, height_ratios=[1.15, 1], hspace=0.38, wspace=0.18)
vmax = 0.35
for col, (k, title) in enumerate((("A2-Z", "(a) Existing A cold plate: 3 lanes, dies in series"),
                                  ("M2-Z", "(b) New manifold plate: liquid fed onto each die centre"))):
    ax = fig.add_subplot(gs[0, col])
    X = np.array(O[k]["xmap"]).T
    im = ax.imshow(X, origin="lower", extent=(0, 30, 0, 34), cmap=SEQ, vmin=0, vmax=vmax, aspect="equal")
    for x0, x1 in DIES_X:
        for y0, y1 in DIES_Y:
            ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec=INK, lw=1.2))
    if k == "A2-Z":
        for yb in (34 / 6, 17, 34 * 5 / 6):
            ax.add_patch(FancyArrowPatch((0.6, yb), (29.4, yb), arrowstyle="-|>", mutation_scale=10, color="#eb6834", lw=1.2))
        ax.text(15, 31.4, "liquid in at x = 0  →  vapour-rich out at x = 30", ha="center", fontsize=7.2, color=INK,
                bbox=dict(fc="white", ec="none", alpha=0.8, pad=1))
    else:
        for xs in (7, 23):
            ax.add_patch(Rectangle((xs - 0.5, 0), 1, 34, color="#2a78d6", alpha=0.25, lw=0))
            for yb in (34 / 6, 17, 34 * 5 / 6):
                for sgn in (-1, 1):
                    ax.add_patch(FancyArrowPatch((xs + sgn * 0.8, yb), (xs + sgn * 6.4, yb), arrowstyle="-|>",
                                                 mutation_scale=9, color="#eb6834", lw=1.1))
        for xo in (0, 15, 30):
            ax.add_patch(Rectangle((xo - 0.5, 0), 1, 34, color="#eb6834", alpha=0.25, lw=0))
        ax.text(15, 31.4, "inlets (blue) on die centres, outlets (orange)", ha="center", fontsize=7.2, color=INK,
                bbox=dict(fc="white", ec="none", alpha=0.8, pad=1))
    o = O[k]
    ax.set_title(title, fontsize=9, loc="left")
    ax.text(0.5, 0.6, f"worst die hot spot: x = {o['x_peak_worst_die']:.2f}\n({100 * o['void_peak_worst_die']:.0f} % vapour by volume)\n"
            f"Δp {o['dp'] / 1e3:.2f} kPa (TBD), T_j {o['Tj']:.1f} °C", fontsize=7.2, color=INK,
            bbox=dict(fc="white", ec="none", alpha=0.85, pad=1.5))
    ax.set_xlabel("x along the flow [mm]")
    if col == 0:
        ax.set_ylabel("y [mm]")
cb = fig.colorbar(im, ax=fig.axes[:2], fraction=0.022, pad=0.05)
cb.set_label("local vapour quality x [-]")

ax1 = fig.add_subplot(gs[1, 0])
ax2 = fig.add_subplot(gs[1, 1])
for k, ls, lab in (("A2-Z", "-", "A cold plate"), ("M2-Z", (0, (5, 2)), "new manifold plate")):
    p = O[k]["profile"]
    ax1.plot(p["x_mm"], np.array(p["q_mean"]) / 1e6, color="#2a78d6", lw=1.8, ls=ls)
    ax2.plot(p["x_mm"], p["x"], color="#2a78d6", lw=1.8, ls=ls)
    xi = 13.0 if k == "A2-Z" else 11.5
    yi = float(np.interp(xi, p["x_mm"], p["x"]))
    ax2.annotate(lab + (" (solid)" if k == "A2-Z" else " (dashed)"), (xi, yi), xytext=(8, -16) if k == "A2-Z" else (10, 4),
                 textcoords="offset points", fontsize=8, color=INK)
for a in (ax1, ax2):
    for x0, x1 in DIES_X:
        a.axvspan(x0, x1, color=GRID, alpha=0.7, lw=0)
    a.set_xlabel("x along the flow [mm]  (middle die row; grey = die)")
    a.set_xlim(0, 30)
ax1.set_ylabel("heat flux into the coolant [MW/m²]")
ax1.set_title("(c) Where the heat enters (both plates)", fontsize=9, loc="left")
ax1.text(15, 1.12, "solid: A plate   dashed: manifold\n(almost identical)", ha="center", fontsize=7.6, color=INK2)
ax2.set_ylabel("vapour quality x [-]")
ax2.set_title("(d) Vapour quality along the flow", fontsize=9, loc="left")
fig.suptitle("Heat sink with boiling R-1336mzz(Z) on DBC: where does the vapour sit?", fontsize=10.5, x=0.06, ha="left")
save(fig, "fig10_heatsink")

# ---------------- fig 11: weighted decision matrix
crit = list(D["weights"])
names = {"Tjmax": "T_j,max", "uniformity": "die-to-die spread", "dp": "pressure drop", "clogging": "clogging",
         "manufacturing": "manufacturing", "insulation": "insulation", "cost": "cost / supply", "boiling": "boiling safety"}
M = np.array([[D["scores"][k][c] for k in ORDER] for c in crit])
fig, ax = plt.subplots(figsize=(9.2, 5.0))
ax.imshow(M, cmap=SEQ, vmin=1, vmax=5, aspect="auto")
for i, c in enumerate(crit):
    for j, k in enumerate(ORDER):
        v = M[i, j]
        ax.text(j, i, f"{v:.1f}", ha="center", va="center", fontsize=8.5, color="white" if v > 3.6 else INK)
ax.set_yticks(range(len(crit)))
ax.set_yticklabels([f"{names[c]}  ({D['weights'][c]:.3f})" for c in crit], fontsize=8.5)
ax.set_xticks(range(len(ORDER)))
COLLAB = {"P1": "P1\nA + Cu 3 mm\nAC-110 (pick)", "A1": "A1\nA on DBC\nAC-110", "A2-Z": "A2-Z\nA plate, DBC\nR-1336mzz(Z)",
          "M2-Z": "M2-Z\nnew manifold\nR-1336mzz(Z)", "A2-N": "A2-N\nA plate, DBC\nNovec 649", "M2-N": "M2-N\nnew manifold\nNovec 649"}
ax.set_xticklabels([COLLAB[k] for k in ORDER], fontsize=8)
ax.xaxis.tick_top()
for j, k in enumerate(ORDER):
    t = D["totals"][k]
    lab = f"{t:.2f}" if D["gates"][k] else "gated\n(CHF)"
    ax.text(j, len(crit) + 0.15, lab, ha="center", va="top", fontsize=9.5, color=INK, weight="bold")
    ax.text(j, len(crit) + 0.95, f"wins {100 * D['win_share'][k]:.0f} %", ha="center", va="top", fontsize=8, color=INK2)
ax.text(-0.62, len(crit) + 0.15, "weighted total", ha="right", va="top", fontsize=8.5, weight="bold")
ax.text(-0.62, len(crit) + 0.95, "random weights", ha="right", va="top", fontsize=8, color=INK2)
ax.set_ylim(len(crit) + 1.6, -0.5)
for s in ax.spines.values():
    s.set_visible(False)
ax.tick_params(length=0)
ax.set_title("Weighted decision matrix (scores 1–5; weights in brackets; Phase 1 gates: T_j ≤ 175 °C, DOE pressure, CHF margin ≥ 1)",
             fontsize=9, loc="left", pad=50)
save(fig, "fig11_decision")
print("figs 9-11 written")
