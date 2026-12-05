"""PR2 figure: how the battery-gap CFD is set up (tools/phase1/battery/cfd_case_batt.py, tools/phase1/battery/cfd_case_batt_ripple.py).
(a) isometric sketch of part of the pack: Samsung SDI 94 Ah cells 173 x 125 x 45 mm standing upright, 2 mm gaps, coolant rising
    through the gaps; the computational slice is marked.
(b) the computational domain of one gap (not to scale across the gap): Al can | coolant | Al can, 125 mm along the flow, 2.5 mm
    (half a fin pitch) across the face, with the boundary conditions.
(c) the actual mesh in the cross-section (y-z) for the plain 2 mm gap (P2) and the finned 4 mm gap (W4), 0.1 mm cells.
Writes figs/phase1/battery/fig19_cfd_setup.png (panels side by side) or, with --vertical, figs/phase1/battery/fig19_cfd_setup_v.png (stacked, for a slide with
the text beside the figure).  Run: .venv/bin/python tools/phase1/battery/make_cfd_setup_fig.py [--vertical]
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import os
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

ROOT = projpaths.ROOT
INK, SUB, CELL, CAN, AL, FL = "#1a1a1a", "#5a5a5a", "#c9cdd3", "#8f959e", "#b9bec6", "#cde2fb"
plt.rcParams.update({"font.size": 8, "axes.edgecolor": SUB, "xtick.color": SUB, "ytick.color": SUB, "font.family": "DejaVu Sans"})
VERT = "--vertical" in sys.argv
if VERT:                                         # 2 x 2: (a) (b) on top, (c) across the bottom; fits half a 16:9 slide
    fig = plt.figure(figsize=(6.4, 5.6))
    gs0 = fig.add_gridspec(2, 2, height_ratios=[1.6, 0.75], width_ratios=[1.1, 1.0], hspace=0.05, wspace=0.02)
    gs = [gs0[0, 0], gs0[0, 1], gs0[1, :]]
else:
    fig = plt.figure(figsize=(10.0, 3.3))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.2, 1.3, 1.05], wspace=0.12)


def box(x0, y0, z0, dx, dy, dz):
    p = [(x0, y0, z0), (x0 + dx, y0, z0), (x0 + dx, y0 + dy, z0), (x0, y0 + dy, z0),
         (x0, y0, z0 + dz), (x0 + dx, y0, z0 + dz), (x0 + dx, y0 + dy, z0 + dz), (x0, y0 + dy, z0 + dz)]
    f = [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (0, 3, 7, 4)]
    return [[p[i] for i in q] for q in f]


# ---------------- (a) part of the pack (5 cells), cells 45 mm thick along y, 173 mm wide along x, 125 mm tall along z
ax = fig.add_subplot(gs[0], projection="3d")
T, Wd, H, Gp = 45.0, 173.0, 125.0, 2.0 * 4      # gap drawn 4x wider so it is visible
polys, cols = [], []
for i in range(5):
    y0 = i * (T + Gp)
    polys += box(0, y0, 0, Wd, T, H); cols += [CELL] * 6
ax.add_collection3d(Poly3DCollection(polys, facecolors=cols, edgecolors=SUB, linewidths=0.3, alpha=0.28))
ys = 2 * (T + Gp) + T                           # marked gap between cell 3 and 4
sl = box(80, ys, 0, 12, Gp, H)
ax.add_collection3d(Poly3DCollection(sl, facecolors="#eb6834", edgecolors="#eb6834", linewidths=0.6, alpha=0.9))
for yy in [k * (T + Gp) + T + Gp / 2 for k in range(4)]:
    ax.quiver(60, yy, -25, 0, 0, 25, color="#2a78d6", arrow_length_ratio=0.35, linewidth=1.2)
    ax.quiver(60, yy, H + 2, 0, 0, 20, color="#2a78d6", arrow_length_ratio=0.35, linewidth=1.2)
ax.set_xlim(0, Wd); ax.set_ylim(0, 5 * (T + Gp)); ax.set_zlim(-30, H + 25)
ax.set_box_aspect((Wd, 5 * (T + Gp), H + 55))
ax.view_init(elev=22, azim=-58)
ax.set_axis_off()
ax.text2D(0.0, 0.93, "cell 173 × 125 × 45 mm (Samsung SDI 94 Ah)\n177 cells, 178 gaps of 2 mm (drawn wider)", transform=ax.transAxes,
          fontsize=7, color=INK)
ax.text2D(0.0, 0.06, "AC-110 rises through the gaps (blue);\norange = one computational slice", transform=ax.transAxes, fontsize=7, color=INK)
ax.set_title("(a) pack, isometric (5 cells shown)", fontsize=8.5, color=INK, loc="left")

# ---------------- (b) computational domain of one gap with boundary conditions (not to scale across the gap)
ax = fig.add_subplot(gs[1], projection="3d")
L, gy, tz, tc = 30.0, 4.0, 2.5, 1.0           # drawn: length shortened (125 mm -> 30), gap 2 mm -> 4, can 0.5 -> 1
polys, cols = [], []
polys += box(0, 0, 0, tz, tc, L); cols += [CAN] * 6
polys += box(0, tc, 0, tz, gy, L); cols += [FL] * 6
polys += box(0, tc + gy, 0, tz, tc, L); cols += [CAN] * 6
ax.add_collection3d(Poly3DCollection(polys, facecolors=cols, edgecolors=SUB, linewidths=0.4, alpha=0.9))
ax.quiver(1.2, tc + gy / 2, -7, 0, 0, 6, color="#2a78d6", arrow_length_ratio=0.3, linewidth=1.3)
ax.quiver(1.2, tc + gy / 2, L + 0.5, 0, 0, 6, color="#2a78d6", arrow_length_ratio=0.3, linewidth=1.3)
ax.set_xlim(-1, 4); ax.set_ylim(-1, gy + 2 * tc + 1); ax.set_zlim(-8, L + 8)
ax.set_box_aspect((5, gy + 2 * tc + 2, L + 16))
ax.view_init(elev=18, azim=-50)
ax.set_axis_off()
lab = [(0.60, 0.88, "outlet: fixed p"), (0.60, 0.06, "inlet: 1/178 of 10 L/min,\nuniform u, 30 °C"),
       (0.62, 0.62, "Al can 0.5 mm,\nq″ 170 W/m² (55 kW)"), (0.62, 0.38, "gap 2 mm, laminar,\nAC-110 at 32 °C"),
       (0.02, 0.50, "symmetry\nplanes,\n2.5 mm apart\n(half fin\npitch)")]
for x_, y_, t_ in lab:
    ax.text2D(x_, y_, t_, transform=ax.transAxes, fontsize=6.6, color=INK, ha="left" if x_ < 0.5 else "left")
ax.text2D(0.40, 0.98, "125 mm along the flow (shortened)", transform=ax.transAxes, fontsize=6.6, color=SUB, ha="center")
ax.set_title("(b) one gap: domain and boundary conditions", fontsize=8.5, color=INK, loc="left")

# ---------------- (c) the mesh in the cross-section, P2 and W4 (fins at their deepest trough edge = 1 mm and crest = 3.2 mm)
ax = fig.add_subplot(gs[2])
d = 0.1


def section(x0, gap, fins, title):
    ax.add_patch(Rectangle((x0 - 0.5, 0), 0.5, 2.5, color=CAN))
    ax.add_patch(Rectangle((x0 + gap, 0), 0.5, 2.5, color=CAN))
    ax.add_patch(Rectangle((x0, 0), gap, 2.5, color=FL))
    if fins:
        ax.add_patch(Rectangle((x0, 2.0), 3.0, 0.5, color=AL))          # fin of cell A (upper half fin)
        ax.add_patch(Rectangle((x0 + gap - 3.0, 0), 3.0, 0.5, color=AL))  # fin of cell B (lower half fin)
    for yy in np.arange(x0 - 0.5, x0 + gap + 0.5 + 1e-9, d):
        ax.plot([yy, yy], [0, 2.5], color=SUB, lw=0.15)
    for zz in np.arange(0, 2.5 + 1e-9, d):
        ax.plot([x0 - 0.5, x0 + gap + 0.5], [zz, zz], color=SUB, lw=0.15)
    ax.text(x0 + gap / 2, 2.75, title, ha="center", va="bottom", fontsize=7, color=INK)


section(0.5, 2.0, False, "P2: plain 2 mm\n30 × 25 cells")
section(5.0, 4.0, True, "W4: wavy fins, 4 mm\n50 × 25 cells")
ax.text(7.0, -0.3, "fins cut cell by cell;\nedge follows the wave", ha="center", va="top", fontsize=6.6, color=SUB)
ax.text(1.5, -0.3, "0.1 mm cells;\n0.25 mm × 500 along x", ha="center", va="top", fontsize=6.6, color=SUB)
ax.set_xlim(-0.3, 9.8); ax.set_ylim(-1.3, 3.6)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title("(c) mesh, cross-section", fontsize=8.5, color=INK, loc="left")
out = os.path.join(ROOT, "figs", "phase1", "battery", "fig19_cfd_setup_v.png" if VERT else "fig19_cfd_setup.png")
fig.savefig(out, dpi=220, bbox_inches="tight")
print(out)
