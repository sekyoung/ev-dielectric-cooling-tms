"""Diagram of U- and Z-type manifolds and of the chosen battery layout (4 rows x 45 gaps, Z rows, U pack).

Definitions as in calc/phase1/battery/batt_manifold.py: U type = outlet at the inlet end (flow reverses in the return header),
Z type = outlet at the far end (flow keeps its direction in both headers). Chosen design: results/phase1/battery/batt_manifold.json.
Output: report/phase1/battery/figs/manifold_UZ.png.  Run: .venv/bin/python tools/phase1/battery/make_manifold_diagram.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle

ROOT = projpaths.ROOT
OUT = os.path.join(ROOT, "report", "phase1", "battery", "figs", "manifold_UZ.png")
ch = json.load(open(os.path.join(ROOT, "results", "phase1", "battery", "batt_manifold.json")))["chosen"]
BLUE, RED, GREY = "#2B6CB0", "#C0392B", "#9AA5B1"


def arrow(ax, p, q, col, lw=2.0, ms=14):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=ms, color=col, lw=lw))


def row_diagram(ax, kind, title, note):
    n, x0, dx, yb, yt = 6, 1.0, 1.0, 0.0, 2.0
    xs = [x0 + i * dx for i in range(n)]
    ax.add_patch(Rectangle((0.3, yb - 0.18), xs[-1] - 0.3 + 0.5, 0.36, color=BLUE, alpha=0.25, lw=0))
    ax.add_patch(Rectangle((0.3 if kind == "U" else x0 - 0.5, yt - 0.18),
                           (xs[-1] + 0.5 - 0.3) if kind == "U" else (xs[-1] + 1.2 - (x0 - 0.5)), 0.36,
                           color=RED, alpha=0.25, lw=0))
    for x in xs:                                               # branches (gaps between cells)
        ax.add_patch(Rectangle((x - 0.08, yb + 0.18), 0.16, yt - yb - 0.36, color=GREY, alpha=0.5, lw=0))
        arrow(ax, (x, yb + 0.35), (x, yt - 0.35), GREY, lw=1.5, ms=10)
    for a, b in zip([0.3] + xs[:-1], xs):                      # supply header: left -> right
        arrow(ax, (a + 0.15, yb), (b - 0.15, yb), BLUE)
    arrow(ax, (-0.6, yb), (0.25, yb), BLUE, lw=2.5)
    ax.text(-0.65, yb, "in", ha="right", va="center", color=BLUE, fontsize=10, weight="bold")
    if kind == "U":                                            # return header: right -> left, out at the inlet end
        for a, b in zip(xs[::-1], xs[-2::-1] + [0.3]):
            arrow(ax, (a - 0.15, yt), (b + 0.15, yt), RED)
        arrow(ax, (0.25, yt), (-0.6, yt), RED, lw=2.5)
        ax.text(-0.65, yt, "out", ha="right", va="center", color=RED, fontsize=10, weight="bold")
    else:                                                      # return header: left -> right, out at the far end
        for a, b in zip(xs, xs[1:] + [xs[-1] + 1.0]):
            arrow(ax, (a + 0.15, yt), (b - 0.15, yt), RED)
        arrow(ax, (xs[-1] + 0.85, yt), (xs[-1] + 1.7, yt), RED, lw=2.5)
        ax.text(xs[-1] + 1.75, yt, "out", ha="left", va="center", color=RED, fontsize=10, weight="bold")
    ax.text(xs[-1] + 0.6, yb - 0.45, "supply header", color=BLUE, fontsize=8, ha="right")
    ax.text(0.4, yt + 0.32, "return header", color=RED, fontsize=8)
    ax.text(xs[2] + 0.5, (yb + yt) / 2, "branches\n(gaps)", fontsize=8, ha="center", va="center", color="#555",
            bbox=dict(fc="white", ec="none", alpha=0.85))
    ax.set_title(title, fontsize=10, loc="left")
    ax.text(-0.9, yb - 1.0, note, fontsize=8, va="top", ha="left")
    ax.set_xlim(-1.4, 9.2); ax.set_ylim(-2.6, 2.8); ax.set_aspect("equal"); ax.axis("off")


def pack_diagram(ax):
    Nr, n = ch["Nr"], ch["n"]
    L, H, gapw = 8.0, 0.9, 1.0                                 # row strip length, height, spacing (schematic)
    xl, xr = 0.0, L
    ys = [-(j * (H + gapw)) for j in range(Nr)]
    for j, y in enumerate(ys):
        ax.add_patch(Rectangle((xl, y - H / 2), L, H, fc="#F3D9C6", ec="#888", lw=0.8))
        for k in range(1, 23):                                  # gap ticks (schematic, not all 45)
            xk = xl + k * L / 23
            ax.plot([xk, xk], [y - H / 2, y + H / 2], color="#B08060", lw=0.5)
        ax.plot([xl, xr], [y - H / 2 - 0.08] * 2, color=BLUE, lw=2.2)           # row supply (under the cells)
        ax.plot([xl, xr + 0.02], [y + H / 2 + 0.08] * 2, color=RED, lw=2.2)     # row return (above the cells)
        arrow(ax, (xl + 0.3, y - H / 2 - 0.08), (xl + 2.0, y - H / 2 - 0.08), BLUE, lw=1.8, ms=10)
        arrow(ax, (xr - 2.0, y + H / 2 + 0.08), (xr - 0.3, y + H / 2 + 0.08), RED, lw=1.8, ms=10)
        ax.text(L / 2, y, f"row {j + 1}: {n} gaps (Z type: in at left, out at right)", ha="center", va="center",
                fontsize=8, bbox=dict(fc="white", ec="none", alpha=0.8))
    top, bot = ys[0] + H / 2 + 0.9, ys[-1]
    # main supply header on the left, main return header on the right; both ends at the top -> U type
    ax.plot([xl - 0.6, xl - 0.6], [top, bot - H / 2 - 0.08], color=BLUE, lw=4)
    ax.plot([xr + 0.6, xr + 0.6], [top, bot + H / 2 + 0.08], color=RED, lw=4)
    for y in ys:
        ax.plot([xl - 0.6, xl], [y - H / 2 - 0.08] * 2, color=BLUE, lw=2.2)
        ax.plot([xr, xr + 0.6], [y + H / 2 + 0.08] * 2, color=RED, lw=2.2)
    arrow(ax, (xl - 0.6, top + 0.8), (xl - 0.6, top - 0.1), BLUE, lw=3)
    arrow(ax, (xl - 0.6, ys[1]), (xl - 0.6, ys[2]), BLUE, lw=2.5)
    arrow(ax, (xr + 0.6, ys[2]), (xr + 0.6, ys[1]), RED, lw=2.5)
    arrow(ax, (xr + 0.6, top - 0.1), (xr + 0.6, top + 0.8), RED, lw=3)
    ax.text(xl - 0.6, top + 0.95, "pack in", ha="center", color=BLUE, fontsize=10, weight="bold")
    ax.text(xr + 0.6, top + 0.95, "pack out", ha="center", color=RED, fontsize=10, weight="bold")
    ax.text(xl - 0.85, (top + bot) / 2, f"main supply header {ch['A_mm']} mm (flows down)", rotation=90,
            ha="right", va="center", fontsize=8, color=BLUE)
    ax.text(xr + 0.85, (top + bot) / 2, f"main return header {ch['A_mm']} mm (flows up)", rotation=90,
            ha="left", va="center", fontsize=8, color=RED)
    ax.set_title(f"(c) Chosen battery layout, plan view: {Nr} Z-type rows inside a U-type pack", fontsize=10,
                 loc="left")
    b, s = ch["slot_mm"]
    ax.text(xl - 1.2, bot - 1.2,
            f"Rows: Z type along each row (row headers {ch['a_mm']} mm; blue = supply under the cells, red = return above them,\n"
            f"flow rises through each gap as in (a)/(b); one {b} × {s} mm inlet slot per gap). Pack: U type across the rows\n"
            f"(pack in and out both at the top end). Result: worst gap {ch['f_min']:.3f} × mean flow, rows "
            f"{ch['row_f_min']:.3f}–{ch['row_f_max']:.3f}, battery Δp {ch['dp']:.0f} Pa.",
            fontsize=8, va="top")
    ax.set_xlim(-2.4, L + 2.4); ax.set_ylim(bot - 2.5, top + 1.5); ax.set_aspect("equal"); ax.axis("off")


fig = plt.figure(figsize=(13, 10.5))
gs = fig.add_gridspec(2, 2, height_ratios=[1, 1.45], hspace=0.05, wspace=0.05)
row_diagram(fig.add_subplot(gs[0, 0]), "U",
            "(a) U type (reverse flow): outlet at the inlet end",
            "Return flow turns back. Path in → branch → out is short for the\n"
            "first branch, long for the last. With friction-dominated headers\n"
            "(laminar AC-110), the header pressure drops add up, so the near\n"
            "branches get more flow.")
row_diagram(fig.add_subplot(gs[0, 1]), "Z",
            "(b) Z type (parallel flow): outlet at the far end",
            "Both headers flow the same way. Every path in → branch → out\n"
            "has about the same length, and the friction drops in the two\n"
            "headers partly cancel, so the split is more even.")
pack_diagram(fig.add_subplot(gs[1, :]))
os.makedirs(os.path.dirname(OUT), exist_ok=True)
fig.savefig(OUT, dpi=160, bbox_inches="tight")
print("wrote", OUT)
