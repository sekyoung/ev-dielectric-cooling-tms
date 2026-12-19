"""Slide-5 gap-inlet section for the PR6 deck (moved out of make_sb2_row_geometry_fig.py at the 12-16 merge, so the report's
   Fig. 5 script on main stays as written). Inlet side only (D113); the D114 return collector is not drawn here."""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle

ROOT = projpaths.ROOT
OUT = os.path.join(ROOT, "report", "phase1", "battery", "figs", "sb2_row_geometry.png")
ch = json.load(open(os.path.join(ROOT, "results", "phase1", "battery", "batt_manifold_sb2.json")))["chosen"]
A_MM, a_MM = ch["A_mm"], ch["a_mm"]
# D113 selected inlet: chamber layout, restrictor r = 1.50 mm, N = 5 round exits d = 2.0 mm
sel = [e for e in json.load(open(os.path.join(ROOT, "results", "phase1", "battery", "batt_inlet_search.json")))["evaluated"]
       if e["layout"] == "chamber" and e["N"] == 5 and e["d"] == 2.0 and e["shape"] == "round" and abs(e.get("r", 0) - 1.5) < 1e-9]
assert len(sel) == 1, sel
R_MM, N_EX, D_EX = sel[0]["r"], sel[0]["N"], sel[0]["d"]

K, BLUE, RED = "k", "#1F5FA8", "#B03A2E"
LW, LWH = 1.2, 2.6  # outline, header line width
FS = 8.6


def rect(ax, x, y, w, h, ec=K, lw=LW, ls="-", fc="none"):
    ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec, lw=lw, ls=ls))


def arrow(ax, p, q, col=K, lw=1.6, ms=12):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=ms, lw=lw, color=col, zorder=5))


def dim(ax, p, q, text, toff=(0, 0), ha="center", va="center", col=K, fontsize=FS):
    ax.annotate("", p, q, arrowprops=dict(arrowstyle="<->", lw=0.9, color=col, shrinkA=0, shrinkB=0))
    ax.text((p[0] + q[0]) / 2 + toff[0], (p[1] + q[1]) / 2 + toff[1], text, ha=ha, va=va, fontsize=fontsize, color=col)


def note(ax, p, text, xy_text, ha="left", col=K, fontsize=FS):
    ax.annotate(text, p, xy_text, fontsize=fontsize, ha=ha, va="center", color=col,
                arrowprops=dict(arrowstyle="-", lw=0.8, color=col, shrinkA=0, shrinkB=2))


def draw_inlet_section(ax, fs=1.0, compact=False):
    """Draw (c) section along W through one gap inlet (D113):
    1.50x1.50 mm restrictor at 0.4 W -> 10x10 mm chamber -> 5 exits dia 2.0 mm -> 2 mm gap."""
    W_MM, ZP = 429.0, 6.0
    z_h, z_q1 = 0.0, 22.0
    z_cc = z_q1 + ZP
    z_q2 = z_cc + 26.0
    z_g = z_q2 + ZP
    xr = 0.4 * W_MM
    xe = [(k + 0.5) * W_MM / N_EX for k in range(N_EX)]
    f = FS * fs

    def plate(z, holes, hw):
        """Plate as two lines broken at the holes."""
        edges = [0.0] + [v for h in holes for v in (h - hw, h + hw)] + [W_MM]
        for x0, x1 in zip(edges[0::2], edges[1::2]):
            rect(ax, x0, z, x1 - x0, ZP, fc="#DDDDDD")

    rect(ax, 0, z_h, W_MM, z_q1, ec=BLUE, lw=1.8)
    ax.text(W_MM / 2, z_h + (10 if compact else 9), "row supply" if compact else "row supply header",
            ha="center", va="center", fontsize=f * (0.96 if compact else 1.0), color=BLUE)
    plate(z_q1, [xr], 6)
    rect(ax, 0, z_cc, W_MM, z_q2 - z_cc, ec=BLUE, lw=1.0, ls="--")
    plate(z_q2, xe, 7)
    ax.plot([0, 0], [z_g, z_g + 44], color=K, lw=LW)
    ax.plot([W_MM, W_MM], [z_g, z_g + 44], color=K, lw=LW)
    ax.text(W_MM / 2, z_g + 40, "2 mm gap" if compact else "2 mm gap between two cells",
            ha="center", va="center", fontsize=f)
    arrow(ax, (xr, z_h + 15), (xr, z_cc + 14), BLUE, lw=2.0, ms=14)
    ax.annotate("", (xe[0] + 10, z_cc + 17), (xr - 8, z_cc + 17), arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=1.2))
    ax.annotate("", (xe[-1] - 10, z_cc + 17), (xr + 8, z_cc + 17), arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=1.2))
    for x in xe:
        arrow(ax, (x, z_q2 - 2), (x, z_g + 28), "#333", lw=1.4, ms=11)
    if compact:
        note(ax, (xr + 6, z_q1 + ZP / 2), f"restrictor\n{R_MM:.2f}×{R_MM:.2f} mm", (W_MM + 18, z_q1 - 10), fontsize=f)
        note(ax, (W_MM - 4, z_cc + 13), "chamber\n10×10 mm", (W_MM + 18, z_cc + 20), fontsize=f)
        note(ax, (xe[-1] + 7, z_q2 + ZP / 2), f"{N_EX} exits\nØ{D_EX:.1f} mm", (W_MM + 18, z_q2 + 32), fontsize=f)
        ax.set_xlim(-14, W_MM + 480)
        ax.set_ylim(-8, z_g + 50)
    else:
        note(ax, (xr + 6, z_q1 + ZP / 2), f"restrictor {R_MM:.2f}×{R_MM:.2f} mm at 0.4 W\n(plate 1, t = 1 mm)", (W_MM + 12, z_q1 - 6), fontsize=f)
        note(ax, (W_MM - 4, z_cc + 6), "chamber 10×10 mm\nalong W", (W_MM + 12, z_cc + 13), fontsize=f)
        note(ax, (xe[-1] + 7, z_q2 + ZP / 2), f"{N_EX} exits Ø{D_EX:.1f} mm\n(plate 2, t = 1 mm)", (W_MM + 12, z_q2 + 18), fontsize=f)
        dim(ax, (0, -7), (W_MM, -7), f"W = {W_MM:.0f} mm", (0, -7), va="top", fontsize=f)
        ax.set_xlim(-6, W_MM + 205)
        ax.set_ylim(-24, z_g + 50)
    ax.axis("off")


def main():
    fig, (aa, ab, ac) = plt.subplots(1, 3, figsize=(10.8, 4.1), gridspec_kw={"width_ratios": [0.95, 1.25, 1.15], "wspace": 0.12})
