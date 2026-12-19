"""Line schematic of the chosen BYD Short Blade 2.0 (4 x 51 Z/U) immersion manifold, three flat views.

(a) pack top view: 4 rows of 51 gaps, main supply/return headers (A = 35 mm), Z-type rows, U-type pack;
(b) row side view: cells 20 mm at 22 mm pitch, 2 mm gaps, row supply header under the D113 gap inlet, D114 return
    collector over each gap top, row return headers on top;
(c) section along W through one gap (D113, 12-15): 1.50 x 1.50 mm restrictor in a 1 mm plate at 0.4 W,
    10 x 10 mm chamber along W, second 1 mm plate with five dia 2.0 mm exits (+11 mm height); D114 (12-16): the whole
    2 x 429 mm gap top opens into a 10 x 10 mm collector along W, drained through a third 1 mm plate at W/4 and 3W/4
    into two 20 mm row return headers (+11 mm height).
Line drawing (redrawn 12-15 at the user's request; the shaded isometric was hard to read). Not to scale.
Reads:  results/phase1/battery/batt_manifold_sb2.json, batt_inlet_search.json (selected chamber design)
Writes: report/phase1/battery/figs/sb2_row_geometry.png
Run:    .venv/bin/python tools/phase1/battery/make_sb2_row_geometry_fig.py
"""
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


def dim(ax, p, q, text, toff=(0, 0), ha="center", va="center", col=K):
    ax.annotate("", p, q, arrowprops=dict(arrowstyle="<->", lw=0.9, color=col, shrinkA=0, shrinkB=0))
    ax.text((p[0] + q[0]) / 2 + toff[0], (p[1] + q[1]) / 2 + toff[1], text, ha=ha, va=va, fontsize=FS, color=col)


def note(ax, p, text, xy_text, ha="left", col=K):
    ax.annotate(text, p, xy_text, fontsize=FS, ha=ha, va="center", color=col,
                arrowprops=dict(arrowstyle="-", lw=0.8, color=col, shrinkA=0, shrinkB=2))


fig, (aa, ab, ac) = plt.subplots(1, 3, figsize=(10.8, 4.1), gridspec_kw={"width_ratios": [0.95, 1.25, 1.15], "wspace": 0.16})

# ---------------- (a) pack top view ----------------
RW, RH, RG, X0 = 60.0, 9.0, 5.0, 12.0
for r in range(4):
    y = r * (RH + RG)
    rect(aa, X0, y, RW, RH)
    for k in range(1, 12):  # cell lines (51 gaps per row, 11 drawn)
        aa.plot([X0 + k * RW / 12] * 2, [y, y + RH], color="0.55", lw=0.7)
    ys, yr = y + 0.4 * RH, (y + 0.25 * RH, y + 0.75 * RH)                 # header positions across W (top view)
    aa.plot([X0, X0 + RW], [ys, ys], color=BLUE, lw=0.9, ls="--")
    arrow(aa, (X0 - 6, ys), (X0 + 1, ys), BLUE)                            # row supply in (left end)
    for yy in yr:                                                          # two row return headers (D114)
        aa.plot([X0, X0 + RW], [yy, yy], color=RED, lw=0.9, ls="--")
        aa.plot([X0 + RW, X0 + RW + 2.5], [yy, y + RH / 2], color=RED, lw=1.2)   # symmetric Y merge at the row end
    arrow(aa, (X0 + RW + 2.5, y + RH / 2), (X0 + RW + 6, y + RH / 2), RED, ms=9)   # one tap per row on the main return
    aa.text(X0 + RW / 2, y + RH / 2, f"row {r + 1}: 51 gaps", ha="center", va="center", fontsize=FS - 1,
            bbox=dict(fc="white", ec="none", pad=0.6))
ytop = 3 * (RH + RG) + RH
aa.plot([X0 - 6, X0 - 6], [-8, ytop - RH / 2], color=BLUE, lw=LWH)
aa.plot([X0 + RW + 6, X0 + RW + 6], [-8, ytop - RH / 2], color=RED, lw=LWH)
arrow(aa, (X0 - 6, -14), (X0 - 6, -7), BLUE, lw=LWH)
arrow(aa, (X0 + RW + 6, -7), (X0 + RW + 6, -14), RED, lw=LWH)
aa.text(X0 - 6, -17, f"main supply\nA = {A_MM} mm", ha="center", va="top", fontsize=FS, color=BLUE)
aa.text(X0 + RW + 6, -17, "main return\n(same end: U-pack)", ha="center", va="top", fontsize=FS, color=RED)
aa.text(X0 + RW / 2, ytop + 4, "Z-type rows: in at one end, out at the other\ndashed: row supply (0.4 W), 2 row returns (W/4, 3W/4)\nmerged in a Y into one 20×35 mm stem per row", ha="center", fontsize=FS - 0.6)
aa.set_xlim(-2, X0 + RW + 20)
aa.set_ylim(-32, ytop + 14)
aa.axis("off")
aa.set_title("(a) pack, top view", fontsize=10, fontweight="bold", loc="left")

# ---------------- (b) row side view (across the cells) ----------------
CW, GW, NCELL = 20.0, 6.0, 5          # cell width, gap drawn 6 (real 2 mm)
CH_, PT, CHM, HA = 90.0, 3.0, 9.0, 16.0  # cell height drawn, plate, chamber, header
x_end = NCELL * CW + (NCELL - 1) * GW
z_hdr, z_p1 = 0.0, HA
z_ch = z_p1 + PT
z_p2 = z_ch + CHM
z_c = z_p2 + PT
rect(ab, 0, z_hdr, x_end, HA, ec=BLUE, lw=1.8)                       # row supply header
ab.text(x_end / 2, z_hdr + HA / 2, f"row supply header, a = {a_MM} mm", ha="center", va="center", fontsize=FS, color=BLUE)
rect(ab, 0, z_p1, x_end, PT)                                         # plate 1
rect(ab, 0, z_p2, x_end, PT)                                         # plate 2
for i in range(NCELL):
    xc = i * (CW + GW)
    rect(ab, xc, z_c, CW, CH_, fc="#F6F6F6")                         # cell
for i in range(NCELL - 1):
    xg = i * (CW + GW) + CW + GW / 2
    rect(ab, xg - 7, z_ch, 14, CHM, ec=BLUE, lw=1.0, ls="--")       # chamber under the gap
    for z0 in (z_p1, z_p2):                                          # holes: white gap in the plate line
        ab.add_patch(Rectangle((xg - 1.3, z0 - 0.2), 2.6, PT + 0.4, fc="white", ec="none", zorder=3))
    arrow(ab, (xg, z_hdr + HA - 4), (xg, z_c + CH_ * 0.42), "#333", lw=1.4, ms=10)  # oil rises in the gap
z_co = z_c + CH_                                                     # D114 return collector over each gap top
z_p3 = z_co + CHM
z_rh = z_p3 + PT
rect(ab, 0, z_p3, x_end, PT)                                         # plate 3
for i in range(NCELL - 1):
    xg = i * (CW + GW) + CW + GW / 2
    rect(ab, xg - 7, z_co, 14, CHM, ec=RED, lw=1.0, ls="--")        # collector over the gap
    ab.add_patch(Rectangle((xg - 7, z_p3 - 0.2), 14, PT + 0.4, fc="white", ec="none", zorder=3))   # 10 x 20 mm cut-out
    arrow(ab, (xg, z_c + CH_ * 0.97), (xg, z_rh + 6), RED, lw=1.2, ms=9)
rect(ab, 0, z_rh, x_end, HA, ec=RED, lw=1.8)                         # row return headers
ab.text(x_end / 2, z_rh + HA / 2, "2 row return headers (W/4, 3W/4)", ha="center", va="center", fontsize=FS, color=RED)
dim(ab, (CW + GW, z_c + CH_ * 0.62), (2 * CW + GW, z_c + CH_ * 0.62), "cell 20", (0, 5))
dim(ab, (2 * CW + GW, z_c + CH_ * 0.62), (2 * CW + 2 * GW, z_c + CH_ * 0.62), "", (0, 0))
ab.text(2 * CW + 1.5 * GW + 1, z_c + CH_ * 0.70, "gap 2", ha="left", va="bottom", fontsize=FS)
dim(ab, (CW + GW, z_c + CH_ * 0.86), (2 * CW + 2 * GW, z_c + CH_ * 0.86), "pitch 22", (-6, 5))
dim(ab, (x_end + 5, z_c), (x_end + 5, z_c + CH_), "L = 126", (3, 0), ha="left")
dim(ab, (x_end + 5, z_ch), (x_end + 5, z_c), "+11", (3, 0), ha="left")  # chamber 10 + plate 2 (1) added; plate 1 existed before
dim(ab, (x_end + 5, z_co), (x_end + 5, z_rh), "+11", (3, 0), ha="left")  # D114 collector 10 + plate 3 (1)
note(ab, (x_end - CW - GW / 2 - 7, z_co + CHM / 2), "return:\nsee (c)", (x_end + 14, z_rh + HA + 1), col=RED)
note(ab, (x_end - CW - GW / 2 - 7, z_ch + CHM / 2), "inlet:\nsee (c)", (x_end + 14, z_hdr + 2))
ab.text(x_end / 2, -8, "5 of 50 cells per row shown; dimensions in mm; not to scale", ha="center", va="top", fontsize=FS - 1, color="0.35")
ab.set_xlim(-4, x_end + 34)
ab.set_ylim(-16, z_rh + HA + 8)
ab.axis("off")
ab.set_title("(b) one row, side view", fontsize=10, fontweight="bold", loc="left")

# ---------------- (c) section along W through one gap inlet ----------------
W_MM, ZP = 429.0, 6.0
z_h, z_q1 = 0.0, 22.0
z_cc = z_q1 + ZP
z_q2 = z_cc + 26.0
z_g = z_q2 + ZP
xr = 0.4 * W_MM
xe = [(k + 0.5) * W_MM / N_EX for k in range(N_EX)]


def plate(ax, z, holes, hw):
    """Plate as two lines broken at the holes."""
    edges = [0.0] + [v for h in holes for v in (h - hw, h + hw)] + [W_MM]
    for x0, x1 in zip(edges[0::2], edges[1::2]):
        rect(ax, x0, z, x1 - x0, ZP, fc="#DDDDDD")


HW_ = 34.0                                                           # 20 mm header drawn 34 wide (not to scale)
rect(ac, xr - HW_ / 2, z_h, HW_, z_q1, ec=BLUE, lw=1.8)
ac.text(xr - HW_ / 2 - 4, z_h + 9, "row supply\nheader", ha="right", va="center", fontsize=FS, color=BLUE)
plate(ac, z_q1, [xr], 6)
rect(ac, 0, z_cc, W_MM, z_q2 - z_cc, ec=BLUE, lw=1.0, ls="--")
plate(ac, z_q2, xe, 7)
GH = 44.0
ac.plot([0, 0], [z_g, z_g + GH], color=K, lw=LW)
ac.plot([W_MM, W_MM], [z_g, z_g + GH], color=K, lw=LW)
ac.text(W_MM / 2, z_g + GH * 0.55, "2 mm gap\n(126 mm tall)", ha="center", va="center", fontsize=FS,
        bbox=dict(fc="white", ec="none", pad=0.8), zorder=6)
z_k = z_g + GH                                                       # D114: whole gap top -> collector -> plate 3
z_q3 = z_k + 26.0
z_r = z_q3 + ZP
xo = (0.25 * W_MM, 0.75 * W_MM)
rect(ac, 0, z_k, W_MM, z_q3 - z_k, ec=RED, lw=1.0, ls="--")
plate(ac, z_q3, xo, 17)                                              # full 10 x 20 mm cut-outs
for x in xo:
    rect(ac, x - HW_ / 2, z_r, HW_, z_q1, ec=RED, lw=1.8)
    arrow(ac, (x, z_q3 - 4), (x, z_r + 16), RED, lw=2.0, ms=13)
for x0, x1 in ((W_MM * 0.06, xo[0] - 10), (W_MM * 0.5 - 6, xo[0] + 10), (W_MM * 0.5 + 6, xo[1] - 10), (W_MM * 0.94, xo[1] + 10)):
    ac.annotate("", (x1, z_k + 13), (x0, z_k + 13), arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.1))
for x in xe:
    arrow(ac, (x, z_k - 10), (x, z_k + 4), "#333", lw=1.0, ms=8)
arrow(ac, (xr, z_h + 15), (xr, z_cc + 14), BLUE, lw=2.0, ms=14)
ac.annotate("", (xe[0] + 10, z_cc + 17), (xr - 8, z_cc + 17), arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=1.2))
ac.annotate("", (xe[-1] - 10, z_cc + 17), (xr + 8, z_cc + 17), arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=1.2))
for x in xe:
    arrow(ac, (x, z_q2 - 2), (x, z_g + 28), "#333", lw=1.4, ms=11)
note(ac, (xr + 6, z_q1 + ZP / 2), f"restrictor {R_MM:.2f}×{R_MM:.2f} mm at 0.4 W\n(plate 1, t = 1 mm)", (W_MM + 12, z_q1 - 6))
note(ac, (W_MM - 4, z_cc + 6), "chamber 10×10 mm\nalong W", (W_MM + 12, z_cc + 13))
note(ac, (xe[-1] + 7, z_q2 + ZP / 2), f"{N_EX} exits Ø{D_EX:.1f} mm\n(plate 2, t = 1 mm)", (W_MM + 12, z_q2 + 12))
note(ac, (W_MM - 4, z_k + 6), "return collector\n10×10 mm along W", (W_MM + 12, z_k + 1), col=RED)
note(ac, (xo[1] + 10, z_q3 + ZP / 2), "plate 3, 10×20 mm\ncut-outs at W/4, 3W/4", (W_MM + 12, z_q3 + 1), col=RED)
note(ac, (xo[1] + HW_ / 2, z_r + 11), "2 row return headers\n(run along the row)", (W_MM + 12, z_r + 20), col=RED)
dim(ac, (0, -7), (W_MM, -7), f"W = {W_MM:.0f} mm", (0, -7), va="top")
ac.set_xlim(-6, W_MM + 205)
ac.set_ylim(-24, z_r + z_q1 + 16)
ac.axis("off")
ac.set_title("(c) one gap, section along W", fontsize=10, fontweight="bold", loc="left")

os.makedirs(os.path.dirname(OUT), exist_ok=True)
fig.savefig(OUT, dpi=180, bbox_inches="tight", pad_inches=0.06)
print("wrote", OUT)
