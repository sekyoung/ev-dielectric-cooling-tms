"""3-D isometric schematic of the chosen BYD Short Blade 2.0 (4 x 51 Z/U) manifold row.

Shows 4 of the 50 cells per row (20 x 429 x 126 mm, pitch 22 mm), 2 mm coolant gaps,
distributing plate (t = 1 mm) with 1.5 x 1.5 mm inlet slots, row supply/return headers
(a = 20 mm), and main supply/return headers (A = 35 mm, Z-type row).
Reads:  results/phase1/battery/batt_manifold_sb2.json
Writes: report/phase1/battery/figs/sb2_row_geometry.png
Run:    .venv/bin/python tools/phase1/battery/make_sb2_row_geometry_fig.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, Polygon

ROOT = projpaths.ROOT
OUT = os.path.join(ROOT, "report", "phase1", "battery", "figs", "sb2_row_geometry.png")
ch = json.load(open(os.path.join(ROOT, "results", "phase1", "battery", "batt_manifold_sb2.json")))["chosen"]
A_MM, a_MM, (B_MM, S_MM) = ch["A_mm"], ch["a_mm"], ch["slot_mm"]
CELL, BLUE, RED, PLATE, SLOT = "#F3D9C6", "#2B6CB0", "#C0392B", "#B8C2CC", "#111111"

# Visual dimensions [mm] (4 cells shown; cell height/length foreshortened cleanly, gap/plate/headers enlarged for visibility)
TX, LY, HZ = 26.0, 260.0, 126.0
G, T, AH, AM = 9.0, 5.0, 22.0, 34.0
YH = 100.0
NC = 4

EX, EY, EZ = np.array([1.0, -0.26]), np.array([0.46, 0.36]), np.array([0.0, 1.0])
D = np.array([0.45, -1.0, 0.526])


def P(x, y, z):
    return x * EX + y * EY + z * EZ


BOXES = []


def box(x0, y0, z0, dx, dy, dz, fc, alpha=1.0, lw=0.7):
    BOXES.append((x0, y0, z0, dx, dy, dz, fc, alpha, lw))


def render(ax):
    for x0, y0, z0, dx, dy, dz, fc, alpha, lw in sorted(
        BOXES, key=lambda b: np.dot([b[0] + b[3] / 2, b[1] + b[4] / 2, b[2] + b[5] / 2], D)
    ):
        x1, y1, z1 = x0 + dx, y0 + dy, z0 + dz
        faces = [
            [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)],
            [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)],
            [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)],
        ]
        for f, sh in zip(faces, (1.0, 0.85, 1.12)):
            c = np.clip(np.array(matplotlib.colors.to_rgb(fc)) * sh, 0, 1)
            ax.add_patch(Polygon([P(*v) for v in f], closed=True, fc=c, ec="k", lw=lw, alpha=alpha))


def dim(ax, p, q, text, off, col="k", fs=11):
    a, b = P(*p), P(*q)
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="<->", mutation_scale=10, lw=1.0, color=col, zorder=20))
    m = (a + b) / 2
    ax.text(
        m[0] + off[0], m[1] + off[1], text, color=col, fontsize=fs, fontweight="bold",
        ha="center", va="center", zorder=21, bbox=dict(fc="white", ec="none", alpha=0.88, pad=0.8),
    )


def label(ax, p, text, off, col="k", fs=10.5, ha="center"):
    a = P(*p)
    ax.annotate(
        text, a, a + np.array(off), color=col, fontsize=fs, ha=ha, va="center", zorder=22,
        arrowprops=dict(arrowstyle="-", color=col, lw=0.85),
        bbox=dict(fc="white", ec="none", alpha=0.88, pad=0.8),
    )


def flow(ax, p, q, col):
    ax.add_patch(FancyArrowPatch(P(*p), P(*q), arrowstyle="-|>", mutation_scale=16, lw=2.4, color=col, zorder=19))


fig, ax = plt.subplots(figsize=(8.6, 5.4))
pitch = TX + G
x_end = NC * TX + (NC - 1) * G
zs = -T - AH
zr = HZ
STUB = 22.0

box(-STUB - AM, YH - 95, zs - (AM - AH) / 2, AM, 190, AM, BLUE, alpha=0.78)
box(-STUB, YH - AH / 2, zs, x_end + STUB, AH, AH, BLUE, alpha=0.78)
box(0, 0, -T, x_end, LY, T, PLATE, alpha=0.78)
for i in range(NC - 1):
    box(i * pitch + TX + 0.15 * G, YH - 5, -T + 0.01, 0.7 * G, 10, T, SLOT)
for i in range(NC):
    box(i * pitch, 0, 0, TX, LY, HZ, CELL, alpha=0.45)
box(0, YH - AH / 2, zr, x_end + STUB, AH, AH, RED, alpha=0.78)
box(x_end + STUB, YH - 95, zr - (AM - AH) / 2, AM, 190, AM, RED, alpha=0.78)
render(ax)

# Flow arrows
flow(ax, (TX + G / 2, YH, 6), (TX + G / 2, YH, HZ - 8), "#333")
flow(ax, (2 * pitch + TX + G / 2, YH, 6), (2 * pitch + TX + G / 2, YH, HZ - 8), "#333")
flow(ax, (-STUB - AM / 2, YH - 135, zs + AH / 2), (-STUB - AM / 2, YH - 97, zs + AH / 2), BLUE)
flow(ax, (-STUB + 2, YH - AH / 2, zs + AH / 2), (-2, YH - AH / 2, zs + AH / 2), BLUE)
flow(ax, (x_end - 8, YH - AH / 2, zr + AH / 2), (x_end + STUB - 2, YH - AH / 2, zr + AH / 2), RED)
flow(ax, (x_end + STUB + AM / 2, YH - 97, zr + AH / 2), (x_end + STUB + AM / 2, YH - 135, zr + AH / 2), RED)

# Dimensions and clean callouts
dim(ax, (-STUB, YH - AH / 2, zs), (-STUB, YH - AH / 2, zs + AH), f"a = {a_MM} mm", (-28, 8), BLUE)
dim(ax, (-STUB - AM, YH - 95, zs - (AM - AH) / 2), (-STUB, YH - 95, zs - (AM - AH) / 2), f"A = {A_MM} mm", (-6, -12), BLUE)
dim(ax, (0, 0, HZ + 7), (TX, 0, HZ + 7), "20 mm", (-18, 9))
dim(ax, (TX, 0, HZ + 7), (TX + G, 0, HZ + 7), "g = 2 mm", (20, 7))
dim(ax, (0, 0, HZ + 27), (pitch, 0, HZ + 27), "pitch 22 mm (50 cells/row)", (14, 9))
dim(ax, (x_end + 5, 0, -T), (x_end + 5, LY, -T), "W = 429 mm", (24, -6))
dim(ax, (x_end + 5, 0, 0), (x_end + 5, 0, HZ), "L = 126 mm", (32, 0))

label(ax, (TX + G / 2, YH, -T), f"slot {B_MM}×{S_MM} mm (t=1 mm)", (-22, -46))
label(ax, (x_end * 0.55, YH - AH / 2, zs), "row supply header (a=20 mm)", (15, -34), BLUE)
label(ax, (x_end * 0.45, YH + AH / 2, zr + AH), "row return header (Z-type)", (-10, 26), RED)
label(ax, (-STUB - AM / 2, YH - 55, zs + AM), "main supply\n(4 rows)", (-46, 30), BLUE)
label(ax, (x_end + STUB + AM / 2, YH + 80, zr + AM), "main return\n(U-pack)", (18, 22), RED)

ax.set_aspect("equal")
ax.autoscale_view()
ax.axis("off")
ax.set_title("4×51 Z/U Immersion Manifold — Isometric View (schematic)", fontsize=12, fontweight="bold", pad=4)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
fig.savefig(OUT, dpi=180, bbox_inches="tight", pad_inches=0.06)
print("wrote", OUT)
