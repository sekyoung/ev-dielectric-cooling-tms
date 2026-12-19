"""PR2 slide 8 figure: Zhao-type asymmetric wavy fins in a battery gap, and the flow our CFD computes around them.
(iso) isometric view of one cell wall with its wavy fins (true proportions, 3 wavelengths).
(a) cross-section of one 4 mm gap: two Al cell cans, interleaved Al fins (1 mm thick, 5 mm pitch, 3 mm long; geometry after
    Zhao et al. 2026, Fig. 1(d), as set up in tools/phase1/battery/cfd_case_batt.py), flow into the page.
(b) plan view at the fin plane (z = 2.25 mm): wavy fin edge (lambda 10 mm, +0.2 mm crest, -2 mm trough) and the CFD velocity
    field of case W4 (cfd/batt_W4/postProcessing/planes/2000/U_zfin.raw, sampled with cfd/batt_W4/system/sampleDict).
Writes figs/phase1/battery/fig17_wavy_fin.png.  Run: .venv/bin/python tools/phase1/battery/make_wavy_fin_fig.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import math
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.tri as mtri
import numpy as np
from matplotlib.patches import Rectangle, Polygon
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

ROOT = projpaths.ROOT
import sys as _sys; _sys.path.insert(0, os.path.join(projpaths.ROOT, "calc")); from cfdpaths import cfd_case  # noqa: E402,E702  (cfd/<topic>/<case>, 11-25)
INK, SUB, AL, CAN = "#1a1a1a", "#5a5a5a", "#b9bec6", "#8f959e"
LF, LAM, G = 3.0, 10.0, 4.0          # mm


def edge(x):
    s = math.sin(2 * math.pi * (x % LAM) / LAM)
    return LF + (0.2 * s if s >= 0 else 2.0 * s)


plt.rcParams.update({"font.size": 9, "axes.edgecolor": SUB, "xtick.color": SUB, "ytick.color": SUB, "font.family": "DejaVu Sans"})
fig = plt.figure(figsize=(10.0, 2.9))
gs = fig.add_gridspec(1, 3, width_ratios=[1.35, 0.85, 2.3], wspace=0.12)

# ---------------- (a) isometric view of one cell wall with its fins
ax = fig.add_subplot(gs[0], projection="3d")
XI = 30.0
xs = np.linspace(0, XI, 121)                            # plotted coordinate; seen from the fin side +x runs leftwards,
ee = np.array([edge(XI - v) for v in xs])               # so the geometry is mirrored to show the flow left -> right
polys, cols = [], []
for i in range(0, len(xs) - 1, 4):                      # wall in tiles (depth sorting)
    j = min(i + 4, len(xs) - 1)
    for zz in np.arange(0, 12, 1.0):
        polys.append([(xs[i], 0, zz), (xs[j], 0, zz), (xs[j], 0, zz + 1), (xs[i], 0, zz + 1)]); cols.append(CAN)
for z0 in (2.0, 7.0):
    z1 = z0 + 1
    for i in range(len(xs) - 1):
        polys.append([(xs[i], 0, z1), (xs[i + 1], 0, z1), (xs[i + 1], ee[i + 1], z1), (xs[i], ee[i], z1)]); cols.append("#d3d7dc")
        polys.append([(xs[i], ee[i], z0), (xs[i + 1], ee[i + 1], z0), (xs[i + 1], ee[i + 1], z1), (xs[i], ee[i], z1)]); cols.append("#a7adb6")
ax.add_collection3d(Poly3DCollection(polys, facecolors=cols, edgecolors=cols, linewidths=0.3))
ax.annotate("", xy=(0.80, 0.70), xytext=(0.30, 0.86), xycoords="axes fraction",
            arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.2))
ax.text2D(0.50, 0.84, "flow", transform=ax.transAxes, fontsize=7.5, color=INK, rotation=-17)
ax.text2D(0.02, 0.83, "cell A wall", transform=ax.transAxes, fontsize=7.5, color=SUB)
ax.text2D(0.02, 0.10, "wavy Al fins: 1 mm thick, 3 mm long,\npitch 5 mm, λ 10 mm (2 fins, 3 λ shown)", transform=ax.transAxes, fontsize=7, color=INK)
ax.set_xlim(0, XI); ax.set_ylim(0, G); ax.set_zlim(0, 12)
ax.set_box_aspect((XI, G, 12))
ax.view_init(elev=28, azim=120)
ax.set_axis_off()
ax.set_title("(a) isometric view, one cell wall", fontsize=9, color=INK, loc="left")

# ---------------- (b) cross-section y-z
ax = fig.add_subplot(gs[1])
ax.add_patch(Rectangle((-0.5, -1), 0.5, 12, color=CAN))
ax.add_patch(Rectangle((G, -1), 0.5, 12, color=CAN))
for k in range(-1, 3):
    zA = 2.0 + 5 * k                      # fins of cell A (left), 1 mm thick
    zB = -0.5 + 5 * k                     # fins of cell B (right), half a pitch lower
    if -1 <= zA and zA + 1 <= 11:
        ax.add_patch(Rectangle((0, zA), LF, 1.0, color=AL, ec=CAN, lw=0.6))
    if -1 <= zB and zB + 1 <= 11:
        ax.add_patch(Rectangle((G - LF, zB), LF, 1.0, color=AL, ec=CAN, lw=0.6))
for z in (3.75, 8.75):
    ax.plot(2.0, z, "o", ms=9, mfc="white", mec=INK, mew=1)
    ax.plot(2.0, z, "x", ms=6, color=INK, mew=1)
ax.annotate("", xy=(0, 10.6), xytext=(G, 10.6), arrowprops=dict(arrowstyle="<->", color=INK, lw=0.8))
ax.text(G / 2, 10.85, "gap 4 mm", ha="center", va="bottom", fontsize=8, color=INK)
ax.annotate("", xy=(0, 6.25), xytext=(LF, 6.25), arrowprops=dict(arrowstyle="<->", color=INK, lw=0.8))
ax.text(LF / 2, 6.4, "fin 3 mm", ha="center", va="bottom", fontsize=7.5, color=INK)
ax.annotate("", xy=(-0.8, 2.0), xytext=(-0.8, 7.0), arrowprops=dict(arrowstyle="<->", color=INK, lw=0.8))
ax.text(-1.0, 4.5, "pitch\n5 mm", ha="right", va="center", fontsize=7.5, color=INK)
ax.text(-0.25, -1.3, "cell A", ha="right", va="top", fontsize=7.5, color=SUB)
ax.text(G + 0.25, -1.3, "cell B", ha="left", va="top", fontsize=7.5, color=SUB)
ax.text(2.0, -2.4, "⊗ flow into the page", ha="center", va="top", fontsize=7.5, color=SUB)
ax.set_xlim(-2.6, G + 1.0)
ax.set_ylim(-3.6, 11.6)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title("(b) cross-section of one gap", fontsize=9, color=INK, loc="left")

# ---------------- (c) plan view at the fin plane, CFD velocity
ax = fig.add_subplot(gs[2])
d = np.loadtxt(os.path.join(cfd_case("batt_W4"), "postProcessing", "planes", "2000", "U_zfin.raw"))
X0, X1 = 55.0, 75.0
x, y = d[:, 0] * 1e3, d[:, 1] * 1e3
sel = (x > X0 - 1) & (x < X1 + 1)
x, y, ux, uy = x[sel], y[sel], d[sel, 3] * 1e3, d[sel, 4] * 1e3
sp = np.hypot(ux, uy)
tri = mtri.Triangulation(x, y)
xc, yc = x[tri.triangles].mean(axis=1), y[tri.triangles].mean(axis=1)
tri.set_mask(np.array([yc_ < edge(xc_) for xc_, yc_ in zip(xc, yc)]))   # no triangles inside the fin
cf = ax.tricontourf(tri, sp, levels=np.linspace(0, sp.max(), 15), cmap="Blues")
xs = np.linspace(X0, X1, 600)
ax.add_patch(Polygon(np.column_stack([np.r_[xs, xs[::-1]], np.r_[[edge(v) for v in xs], np.zeros_like(xs)]]), color=AL, ec=CAN, lw=0.8))
ax.add_patch(Rectangle((X0, -0.5), X1 - X0, 0.5, color=CAN))
ax.add_patch(Rectangle((X0, G), X1 - X0, 0.5, color=CAN))
# arrows on a regular grid (sampled from the nearest CFD point)
gx, gy = np.meshgrid(np.arange(X0 + 0.625, X1, 1.25), np.arange(1.2, G, 0.5))
qx, qy, qu, qv = [], [], [], []
for px, py in zip(gx.ravel(), gy.ravel()):
    if py < edge(px) + 0.15:
        continue
    i = np.argmin((x - px) ** 2 + (y - py) ** 2)
    qx.append(px); qy.append(py); qu.append(ux[i]); qv.append(uy[i])
ax.quiver(qx, qy, qu, qv, color=INK, scale=30, width=0.0028, headwidth=4)
ax.annotate("", xy=(60.0, -0.8), xytext=(70.0, -0.8), arrowprops=dict(arrowstyle="<->", color=INK, lw=0.8))
ax.text(65.0, -0.95, "λ = 10 mm", ha="center", va="top", fontsize=8, color=INK)
ax.text(X1 - 0.2, G + 0.25, "cell B can", fontsize=7, color="white", ha="right", va="center")
ax.annotate("trough −2 mm", xy=(57.5, edge(57.5)), xytext=(55.3, -1.35), fontsize=7.5, color=INK,
            arrowprops=dict(arrowstyle="-", color=SUB, lw=0.6))
ax.annotate("crest +0.2 mm\n(clearance 0.8 mm)", xy=(62.5, edge(62.5)), xytext=(60.6, 1.55), fontsize=7.5, color=INK,
            arrowprops=dict(arrowstyle="-", color=SUB, lw=0.6))
ax.text(66.0, 0.2, "fin of cell A (Al)", fontsize=7.5, color=INK, va="bottom", ha="center")
ax.annotate("", xy=(X1 - 0.6, 0.6), xytext=(X1 - 4.0, 0.6), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.2))
ax.text(X1 - 2.3, 0.75, "main flow", ha="center", va="bottom", fontsize=7.5, color=INK)
ax.set_xlim(X0, X1)
ax.set_xticks(np.arange(X0, X1 + 0.1, 5))
ax.set_ylim(-1.7, G + 0.55)
ax.set_aspect("equal")
ax.set_xlabel("x along the flow [mm]  (window 55–75 mm of 125)", color=INK)
ax.set_ylabel("y across the gap [mm]", color=INK)
ax.set_title("(c) fin plane, plan view: CFD velocity (W4, Re ≈ 1)", fontsize=9, color=INK, loc="left")
cb = fig.colorbar(cf, ax=ax, fraction=0.03, pad=0.03, shrink=0.7)
cb.set_label("|u| [mm/s]", color=INK)
cb.set_ticks(np.round(np.linspace(0, sp.max(), 4), 1))
fig.text(0.01, 0.01, "Geometry after Zhao et al. (2026), Fig. 1(d), fitted to a 4 mm gap; velocity from our conjugate CFD "
         "(tools/phase1/battery/cfd_case_batt.py), 55 kW continuous.", fontsize=7, color=SUB)
out = os.path.join(ROOT, "figs", "phase1", "battery", "fig17_wavy_fin.png")
fig.savefig(out, dpi=220, bbox_inches="tight")
print(out, f"max |u| in window {sp.max():.2f} mm/s")
