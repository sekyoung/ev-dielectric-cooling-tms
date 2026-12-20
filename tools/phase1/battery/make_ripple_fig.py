"""PR2 figure: Suresh-type wavy (rippled) cell wall in our 2 mm battery gap, its CFD flow, and Zhao vs Suresh vs flat.
(a) isometric view of a rippled cell wall (A = 0.4 mm, period 2 mm; Suresh et al. 2024 Eq. 5, read as period 2 lambda), true scale.
(b) plan view of the gap with the CFD velocity of case S2 (cfd/batt_S2/postProcessing/planes/<t>/U_zmid.raw).
(c) hottest cell-face rise above the inlet for the flat 2 mm gap (P2/F2), Zhao's wavy fins (W4, 4 mm gap) and Suresh-type ripples
    (S2, 2 mm gap), from results/phase1/battery/cfd_batt.json.
Writes figs/phase1/battery/fig18_ripple.png, or with --vertical figs/phase1/battery/fig18_ripple_v.png (stacked).  Run: .venv/bin/python tools/phase1/battery/make_ripple_fig.py [--vertical]
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import glob
import json
import math
import os
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.tri as mtri
import numpy as np
from matplotlib.patches import Polygon
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

ROOT = projpaths.ROOT
import sys as _sys; _sys.path.insert(0, os.path.join(projpaths.ROOT, "calc")); from cfdpaths import cfd_case  # noqa: E402,E702  (cfd/<topic>/<case>, 11-25)
import cfdpaths; cfdpaths.need_solver_output("figs/phase1/battery/fig18_ripple.png", "battery")   # public release: panel (b) needs the S2 CFD planes  # noqa: E402,E702
INK, SUB, AL, CAN = "#1a1a1a", "#5a5a5a", "#b9bec6", "#8f959e"
A, P, G, TC = 0.4, 2.0, 2.0, 0.5
CB = json.load(open(os.path.join(ROOT, "results", "phase1", "battery", "cfd_batt.json")))
wall = lambda x: A * np.sin(2 * np.pi * x / P)

plt.rcParams.update({"font.size": 9, "axes.edgecolor": SUB, "xtick.color": SUB, "ytick.color": SUB, "font.family": "DejaVu Sans"})
VERT = "--vertical" in sys.argv
if VERT:                                         # 2 x 2: (a) (c) on top, (b) across the bottom
    fig = plt.figure(figsize=(6.6, 5.6))
    gs0 = fig.add_gridspec(2, 2, height_ratios=[1.0, 1.05], width_ratios=[1.0, 1.0], hspace=0.45, wspace=0.55)
    gs = [gs0[0, 0], gs0[1, :], gs0[0, 1]]
else:
    fig = plt.figure(figsize=(10.0, 2.9))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.05, 1.9, 1.0], wspace=0.75)

# ---------------- (a) isometric view of a rippled wall (x mirrored so the flow runs left -> right)
ax = fig.add_subplot(gs[0], projection="3d")
XI, ZI = 8.0, 6.0
xs = np.linspace(0, XI, 161)
ys = wall(XI - xs)
polys, cols = [], []
for i in range(len(xs) - 1):
    shade = 0.55 + 0.45 * (np.cos(2 * np.pi * (XI - xs[i]) / P) * 0.5 + 0.5)
    c = tuple(np.array([0.62, 0.65, 0.70]) * (0.75 + 0.25 * shade))
    polys.append([(xs[i], ys[i], 0), (xs[i + 1], ys[i + 1], 0), (xs[i + 1], ys[i + 1], ZI), (xs[i], ys[i], ZI)]); cols.append(c)
ax.add_collection3d(Poly3DCollection(polys, facecolors=cols, edgecolors=cols, linewidths=0.3))
ax.set_xlim(0, XI); ax.set_ylim(-1, 3); ax.set_zlim(0, ZI)
ax.set_box_aspect((XI, 4, ZI))
ax.view_init(elev=24, azim=115)
ax.set_axis_off()
ax.annotate("", xy=(0.85, 0.80), xytext=(0.30, 0.94), xycoords="axes fraction", arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.2))
ax.text2D(0.52, 0.93, "flow", transform=ax.transAxes, fontsize=7.5, color=INK, rotation=-12)
ax.text2D(0.0, 0.06, "rippled cell wall: A 0.4 mm, period 2 mm\n(Suresh-type wavy surface, 4 periods shown)", transform=ax.transAxes,
          fontsize=7, color=INK)
ax.set_title("(a) isometric view, rippled wall", fontsize=9, color=INK, loc="left")

# ---------------- (b) plan view with the S2 CFD velocity
ax = fig.add_subplot(gs[1])
files = sorted(glob.glob(os.path.join(cfd_case("batt_S2"), "postProcessing", "planes", "*", "U_zmid.raw")),
               key=lambda f: float(f.split(os.sep)[-2]))
X0, X1 = 60.0, 68.0
if files:
    d = np.loadtxt(files[-1])
    x, y = d[:, 0] * 1e3, d[:, 1] * 1e3
    sel = (x > X0 - 0.5) & (x < X1 + 0.5)
    x, y, ux, uy = x[sel], y[sel], d[sel, 3] * 1e3, d[sel, 4] * 1e3
    sp = np.hypot(ux, uy)
    tri = mtri.Triangulation(x, y)
    xc, yc = x[tri.triangles].mean(axis=1), y[tri.triangles].mean(axis=1)
    tri.set_mask((yc < wall(xc)) | (yc > G + wall(xc)))
    cf = ax.tricontourf(tri, sp, levels=np.linspace(0, sp.max(), 15), cmap="Blues")
    gx, gy = np.meshgrid(np.arange(X0 + 0.25, X1, 0.5), np.linspace(0.25, 1.75, 4))
    qx, qy, qu, qv = [], [], [], []
    for px, py0 in zip(gx.ravel(), gy.ravel()):
        py = py0 + wall(px)
        i = np.argmin((x - px) ** 2 + (y - py) ** 2)
        qx.append(px); qy.append(py); qu.append(ux[i]); qv.append(uy[i])
    ax.quiver(qx, qy, qu, qv, color=INK, scale=40, width=0.003, headwidth=4)
    cb = fig.colorbar(cf, ax=ax, fraction=0.04, pad=0.02, shrink=0.7)
    cb.set_label("|u| [mm/s]", color=INK)
    cb.set_ticks(np.round(np.linspace(0, sp.max(), 4), 1))
else:
    ax.text(0.5, 0.5, "S2 velocity: TBD (CFD running)", transform=ax.transAxes, ha="center", color=SUB)
xs2 = np.linspace(X0, X1, 400)
ax.add_patch(Polygon(np.column_stack([np.r_[xs2, xs2[::-1]], np.r_[wall(xs2), wall(xs2[::-1]) - TC]]), color=CAN))
ax.add_patch(Polygon(np.column_stack([np.r_[xs2, xs2[::-1]], np.r_[G + wall(xs2), G + wall(xs2[::-1]) + TC]]), color=CAN))
ax.annotate("", xy=(61.0, -0.85), xytext=(63.0, -0.85), arrowprops=dict(arrowstyle="<->", color=INK, lw=0.8))
ax.text(62.0, -1.0, "period 2 mm", ha="center", va="top", fontsize=7.5, color=INK)
ax.text(65.8, -1.0, "gap 2 mm", ha="center", va="top", fontsize=7.5, color=INK)
ax.set_xlim(X0, X1); ax.set_ylim(-1.6, G + 1.0)
ax.set_aspect("equal")
ax.set_xlabel("x along the flow [mm]  (window 60–68 of 125)", color=INK)
ax.set_ylabel("y [mm]", color=INK)
ax.set_title("(b) CFD velocity (S2, Re ≈ 1)", fontsize=9, color=INK, loc="left")

# ---------------- (c) comparison: hottest cell-face rise above the inlet (55 kW)
ax = fig.add_subplot(gs[2])
rows = [("flat\n2 mm", "P2"), ("Zhao\n4 mm gap", "W4"), ("Suresh\n2 mm gap", "S2")]
vals = [CB[k]["face_max_scaled"] if k in CB else float("nan") for _, k in rows]   # scaled to the full imposed heat
colors = ["#9aa0a8", "#2a78d6", "#eb6834"]
ax.barh(range(len(rows)), vals, color=colors, height=0.55)
for i, v in enumerate(vals):
    dv = v - vals[0]
    lab = "TBD" if v != v else (f"{v:.2f} K" if i == 0 else f"{v:.2f} ({'≈0' if abs(dv) < 0.005 else f'{dv:+.2f}'})")
    ax.text((v if v == v else 0) + 0.08, i, lab, va="center", fontsize=7.5, color=INK)
ax.set_yticks(range(len(rows)))
ax.set_yticklabels([r for r, _ in rows], fontsize=7.5)
ax.set_ylim(len(rows) - 0.5, -0.5)
ax.set_xlim(0, 7.0)
ax.set_xticks([0, 2, 4])
ax.set_xlabel("max cell face − inlet [K]", color=INK)
ax.spines[["top", "right"]].set_visible(False)
ax.set_title("(c) cell temp., full heat", fontsize=9, color=INK, loc="left")
CAP = ("Wavy surface after Suresh et al. (2024), Fig. 1 / Eq. 5 (A 0.4 mm, λ 1 mm), applied to our cell walls; Zhao fins as on the "
       "previous page. Our conjugate CFD, AC-110, 55 kW; (c) rises scaled to the full heat (S2 lost 5 % of its heat numerically; "
       "raw S2 4.39 K).")
import textwrap
fig.text(0.01, -0.06 if VERT else -0.12, textwrap.fill(CAP, 95) if VERT else CAP.replace("55 kW; (c)", "55 kW;\n(c)"),
         fontsize=7, color=SUB)
out = os.path.join(ROOT, "figs", "phase1", "battery", "fig18_ripple_v.png" if VERT else "fig18_ripple.png")
fig.savefig(out, dpi=220, bbox_inches="tight")
print(out, "S2 velocity file:", files[-1] if files else None)
