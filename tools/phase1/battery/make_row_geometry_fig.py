"""3-D sketch of one battery row with the manifold symbols in place (a, A, b, s, t, g, pitch, cell size).

Geometry as in calc/phase1/battery/batt_manifold.py: prismatic cells 173 (length, W) x 125 (height, flow length L) x 45 mm (thickness),
gaps g = 2 mm between them (pitch 47 mm), coolant rising through each gap. Row supply header (square, side a) under the
cells, row return header (side a) above them, both running along the row; a plate of thickness t between the supply
header and the cells, with one inlet slot b x s per gap (b across the gap, s along the cell length). Main supply header
(side A) across the rows at the row inlet end, joined by a tee; main return header (side A) at the far end (Z rows).
Chosen values from results/phase1/battery/batt_manifold.json. Schematic: gap, plate and slot are enlarged in the 3-D view; the two
2-D zooms are drawn to scale.
Output: report/phase1/battery/figs/row_geometry.png.  Run: .venv/bin/python tools/phase1/battery/make_row_geometry_fig.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, Polygon, Rectangle

ROOT = projpaths.ROOT
OUT = os.path.join(ROOT, "report", "phase1", "battery", "figs", "row_geometry.png")
ch = json.load(open(os.path.join(ROOT, "results", "phase1", "battery", "batt_manifold.json")))["chosen"]
A_MM, a_MM, (B_MM, S_MM) = ch["A_mm"], ch["a_mm"], ch["slot_mm"]
CELL, BLUE, RED, PLATE, SLOT = "#F3D9C6", "#2B6CB0", "#C0392B", "#B8C2CC", "#111111"

# schematic dimensions for the 3-D view [mm]: cell to scale, gap / plate / headers enlarged for visibility
TX, LY, HZ = 45.0, 173.0, 125.0          # cell thickness (x, along the row), length (y), height (z)
G, T, AH, AM = 9.0, 5.0, 22.0, 34.0      # gap, plate, row header side, main header side (drawn)
YH = 60.0                                 # y position of the row-header centre line
NC = 3


# isometric-type parallel projection: x along the row (right, slightly down), y along the cell length (right-up,
# foreshortened), z up. Viewer direction D (scene -> viewer) is in the null space of the projection.
EX, EY, EZ = np.array([1.0, -0.28]), np.array([0.45, 0.40]), np.array([0.0, 1.0])
D = np.array([0.45, -1.0, 0.526])


def P(x, y, z):
    return x * EX + y * EY + z * EZ


BOXES = []


def box(x0, y0, z0, dx, dy, dz, fc, alpha=1.0, lw=0.6):
    BOXES.append((x0, y0, z0, dx, dy, dz, fc, alpha, lw))


def render(ax):
    """Painter's algorithm: far boxes first; per box only the three faces turned to the viewer (x max, y min, z max)."""
    for x0, y0, z0, dx, dy, dz, fc, alpha, lw in sorted(BOXES, key=lambda b: np.dot([b[0] + b[3] / 2, b[1] + b[4] / 2,
                                                                                     b[2] + b[5] / 2], D)):
        x1, y1, z1 = x0 + dx, y0 + dy, z0 + dz
        faces = [[(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)],      # front (y min)
                 [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)],      # right (x max)
                 [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]]      # top (z max)
        shade = (1.0, 0.85, 1.12)
        for f, sh in zip(faces, shade):
            c = np.clip(np.array(matplotlib.colors.to_rgb(fc)) * sh, 0, 1)
            ax.add_patch(Polygon([P(*v) for v in f], closed=True, fc=c, ec="k", lw=lw, alpha=alpha))


def dim(ax, p, q, text, off, col="k", fs=9):
    """Dimension line between projected 3-D points p, q; label offset off (screen units) from the midpoint."""
    a, b = P(*p), P(*q)
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="<->", mutation_scale=9, lw=0.9, color=col, zorder=20))
    m = (a + b) / 2
    ax.text(m[0] + off[0], m[1] + off[1], text, color=col, fontsize=fs, ha="center", va="center", zorder=21,
            bbox=dict(fc="white", ec="none", alpha=0.9, pad=0.6))


def label(ax, p, text, off, col="k", fs=8.5, ha="center"):
    a = P(*p)
    ax.annotate(text, a, a + np.array(off), color=col, fontsize=fs, ha=ha, va="center", zorder=22,
                arrowprops=dict(arrowstyle="-", color=col, lw=0.7), bbox=dict(fc="white", ec="none", alpha=0.9, pad=0.6))


def flow(ax, p, q, col):
    ax.add_patch(FancyArrowPatch(P(*p), P(*q), arrowstyle="-|>", mutation_scale=14, lw=2.2, color=col, zorder=19))


fig = plt.figure(figsize=(16, 9))
ax = fig.add_axes([0.0, 0.0, 0.60, 0.95])
pitch = TX + G
x_end = NC * TX + (NC - 1) * G
zs = -T - AH                               # bottom of the row supply header
zr = HZ                                    # bottom of the row return header
STUB = 22.0                                # header length between the main header and the first cell (tee side)
box(-STUB - AM, YH - 70, zs - (AM - AH) / 2, AM, 140, AM, BLUE, alpha=0.75)       # main supply header (across rows)
box(-STUB, YH - AH / 2, zs, x_end + STUB, AH, AH, BLUE, alpha=0.75)               # row supply header
box(0, 0, -T, x_end, LY, T, PLATE, alpha=0.75)                                    # plate
for i in range(NC - 1):                                                           # slots in the plate, one per gap
    box(i * pitch + TX + 0.15 * G, YH - 4, -T + 0.01, 0.7 * G, 8, T, SLOT)
for i in range(NC):
    box(i * pitch, 0, 0, TX, LY, HZ, CELL, alpha=0.45)                            # cells
box(0, YH - AH / 2, zr, x_end + STUB, AH, AH, RED, alpha=0.75)                    # row return header
box(x_end + STUB, YH - 70, zr - (AM - AH) / 2, AM, 140, AM, RED, alpha=0.75)      # main return header (far end)
render(ax)

# flow
flow(ax, (TX + G / 2, YH, 4), (TX + G / 2, YH, HZ - 6), "#444")
flow(ax, (-STUB - AM / 2, YH - 110, zs + AH / 2), (-STUB - AM / 2, YH - 72, zs + AH / 2), BLUE)
flow(ax, (-STUB + 2, YH - AH / 2, zs + AH / 2), (-2, YH - AH / 2, zs + AH / 2), BLUE)
flow(ax, (x_end - 5, YH - AH / 2, zr + AH / 2), (x_end + STUB - 2, YH - AH / 2, zr + AH / 2), RED)
flow(ax, (x_end + STUB + AM / 2, YH - 72, zr + AH / 2), (x_end + STUB + AM / 2, YH - 110, zr + AH / 2), RED)

# dimensions and symbols
dim(ax, (-STUB, YH - AH / 2, zs), (-STUB, YH - AH / 2, zs + AH), f"a = {a_MM} mm", (-14, 0), BLUE)
dim(ax, (-STUB - AM, YH - 70, zs - (AM - AH) / 2), (-STUB, YH - 70, zs - (AM - AH) / 2), f"A = {A_MM} mm",
    (-4, -9), BLUE)
dim(ax, (0, 0, HZ + 6), (TX, 0, HZ + 6), "45 mm", (0, 7))
dim(ax, (TX, 0, HZ + 6), (TX + G, 0, HZ + 6), "g", (0, 7))
dim(ax, (0, 0, HZ + 24), (pitch, 0, HZ + 24), "pitch 47 mm = 45 + g", (0, 7))
dim(ax, (x_end + 4, 0, -T), (x_end + 4, LY, -T), "W = 173 mm", (16, -4))
dim(ax, (x_end + 4, 0, 0), (x_end + 4, 0, HZ), "L = 125 mm\n(flow length)", (22, 0))
label(ax, (x_end, 0, -T / 2), "plate, thickness t", (48, 4), "#333")
label(ax, (TX + G / 2, YH, -T), "slot b × s under each gap\n(only inlet to the gap; zoom in (b), (c))", (-40, -40))
label(ax, (x_end / 2, YH - AH / 2, zs), "row supply header, square side a,\nunder the cells along the whole row",
      (-5, -36), BLUE)
label(ax, (x_end / 2, YH + AH / 2, zr + AH), "row return header, square side a, above the cells", (-10, 22), RED)
label(ax, (-STUB - AM / 2, YH - 40, zs + AM - (AM - AH) / 2), "main supply header, side A,\nruns across all 4 rows\n(tee into each row)",
      (-40, 40), BLUE)
label(ax, (x_end + STUB + AM / 2, YH + 70, zr + AM), "main return header, side A,\nat the far end (Z-type row)",
      (10, 22), RED)
label(ax, (TX + G / 2, YH, HZ * 0.55), "coolant rises\nthrough the gap", (40, -22), "#333")
ax.set_aspect("equal"); ax.autoscale_view(); ax.axis("off")
ax.set_title(f"(a) One row (3 of its {ch['n'] + 1} cells shown; schematic, gap, plate and slot enlarged). "
             f"Pack = {ch['Nr']} such rows", fontsize=10, loc="left")

# (b) section through one gap at the slot (x-z plane), to scale
bx = fig.add_axes([0.63, 0.50, 0.36, 0.42])
g, t, b, a = 2.0, 1.0, B_MM, float(a_MM)
bx.add_patch(Rectangle((-8, 0), 8, 10, fc=CELL, ec="k", lw=0.6))
bx.add_patch(Rectangle((g, 0), 8, 10, fc=CELL, ec="k", lw=0.6))
bx.add_patch(Rectangle((-8, -t), 18, t, fc=PLATE, ec="k", lw=0.6))
xs0 = (g - b) / 2
bx.add_patch(Rectangle((xs0, -t), b, t, fc="#cfe3f5", ec="k", lw=0.6))            # slot opening (fluid)
bx.add_patch(Rectangle((0, 0), g, 10, fc="#cfe3f5", ec="none"))                    # gap fluid
bx.add_patch(Rectangle((-8, -t - 6), 18, 6, fc="#cfe3f5", ec=BLUE, lw=1.2))        # top part of the supply header
bx.annotate("", (g / 2, 8), (g / 2, -t - 3), arrowprops=dict(arrowstyle="-|>", color="#555", lw=1.4))
for (p, q, y, txt) in (((0, 10.6), (g, 10.6), 11.4, "g = 2 mm"), ((xs0, -t - 0.9), (xs0 + b, -t - 0.9), -t - 1.6,
                                                                    f"b = {b} mm")):
    bx.add_patch(FancyArrowPatch(p, q, arrowstyle="<->", mutation_scale=8, lw=0.8))
    bx.text((p[0] + q[0]) / 2, y, txt, ha="center", va="center", fontsize=9, bbox=dict(fc="white", ec="none", pad=0.3))
bx.add_patch(FancyArrowPatch((8.6, -t), (8.6, 0), arrowstyle="<->", mutation_scale=8, lw=0.8))
bx.text(8.9, -t / 2, f"t = {t:.0f} mm", va="center", fontsize=9)
bx.text(-4, 5, "cell", ha="center", fontsize=9); bx.text(6, 5, "cell", ha="center", fontsize=9)
bx.text(1, -t - 4.5, f"row supply header (side a = {a_MM} mm, continues below)", ha="center", fontsize=8, color=BLUE)
bx.set_xlim(-8, 12); bx.set_ylim(-t - 6, 12.5); bx.set_aspect("equal"); bx.axis("off")
bx.set_title("(b) Section across one gap at its slot (to scale)", fontsize=10, loc="left")

# (c) plan view of the gap floor around the slot, to scale (8 of 173 mm shown)
cx = fig.add_axes([0.63, 0.04, 0.36, 0.40])
Wd = 8.0
cx.add_patch(Rectangle((-4, 0), 4, Wd, fc=CELL, ec="k", lw=0.6))
cx.add_patch(Rectangle((g, 0), 4, Wd, fc=CELL, ec="k", lw=0.6))
cx.add_patch(Rectangle((0, 0), g, Wd, fc=PLATE, ec="k", lw=0.6))                  # gap floor = plate
y0 = Wd / 2 - S_MM / 2
cx.add_patch(Rectangle((xs0, y0), b, S_MM, fc=SLOT, ec="k", lw=0.6))
cx.add_patch(FancyArrowPatch((xs0, y0 - 0.35), (xs0 + b, y0 - 0.35), arrowstyle="<->", mutation_scale=8, lw=0.8))
cx.annotate(f"b = {b} mm (across the gap)", (g / 2, y0 - 0.35), (g / 2 + 4.2, y0 - 1.6), fontsize=9, va="center",
            arrowprops=dict(arrowstyle="-", lw=0.6), bbox=dict(fc="white", ec="none", pad=0.3))
cx.add_patch(FancyArrowPatch((xs0 + b + 0.3, y0), (xs0 + b + 0.3, y0 + S_MM), arrowstyle="<->", mutation_scale=8, lw=0.8))
cx.annotate(f"s = {S_MM} mm (along the cell length W)", (xs0 + b + 0.3, y0 + S_MM / 2), (g / 2 + 4.2, y0 + S_MM + 1.4),
            fontsize=9, va="center", arrowprops=dict(arrowstyle="-", lw=0.6), bbox=dict(fc="white", ec="none", pad=0.3))
cx.add_patch(FancyArrowPatch((0, Wd + 0.4), (g, Wd + 0.4), arrowstyle="<->", mutation_scale=8, lw=0.8))
cx.text(g / 2, Wd + 0.9, "g = 2 mm", ha="center", fontsize=9)
cx.text(-2, 1, "cell", ha="center", fontsize=9); cx.text(g + 2, 1, "cell", ha="center", fontsize=9)
cx.text(g / 2, 0.8, "gap floor\n= plate", ha="center", fontsize=7)
cx.set_xlim(-4, 13); cx.set_ylim(-0.5, Wd + 1.6); cx.set_aspect("equal"); cx.axis("off")
cx.set_title(f"(c) Plan view of one gap floor at its slot (to scale, 8 of 173 mm shown).\n"
             f"Slot loss {ch['slot_dp']:.0f} Pa at the mean flow ≫ gap 8 Pa: it evens out the split", fontsize=10, loc="left")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
fig.savefig(OUT, dpi=160, bbox_inches="tight")
print("wrote", OUT)
