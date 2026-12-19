"""Selected inverter design (jetc = jet-fed F-2 gyroid on ceramic-free Cu package E, D59) drawn in the style of
Osman et al. 2024 JEP Fig. 2 (user, 11-25): (a) isometric view of the three-module manifold, (b) top view of one module
layer, (c) section A-A through the middle dies -> figs/phase1/inverter/fig23_jetc_views.(png|svg).

Module geometry is the CFD geometry (tools/phase1/inverter/cfd_case_module.py, feed jetc): Cu spreader 30 x 34 x 3 mm, six 5 x 5 mm dies
at x 4.5-9.5 / 20.5-25.5, y 6.96-11.96 / 14.5-19.5 / 22.04-27.04 mm; network gyroid a = 2.5 mm, porosity 0.5 (root) ->
0.8 (cover), 4 mm tall; 1 mm slot per die at x 6.5-7.5 / 22.5-23.5 over the die length; lattice cleared under each slot
down to 1 mm above the Cu; outlet strips in the cover at x 0-0.5, 14.5-15.5, 29.5-30 over the full width. Section (c)
uses the same level set as the CFD generator (solid where f > c(phi)).
The manifold (headers, fingers, risers, module pitch) is a CONCEPT after Osman Fig. 2 (parallel feed, equal inlet T);
it is not designed yet (Phase 1 reserve 3.8 kPa; turbo requirement <= 10.7 kPa at 20 L/min, total_design_deprecated_notes §5.8).
Usage: .venv/bin/python tools/phase1/inverter/make_jetc_views_fig.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import FancyArrowPatch, Rectangle, Circle  # noqa: E402
from mpl_toolkits.mplot3d.art3d import Poly3DCollection  # noqa: E402

ROOT = projpaths.ROOT
OUT = os.path.join(ROOT, "figs", "phase1", "inverter")

CU, CU_D, DIE, LAT = "#c87533", "#8a4b1c", "#2b2b2b", "#d9a066"
IN_C, OUT_C, HOUS = "#2a6fb5", "#c8312b", "#9aa3ad"
DIES_X = [(4.5, 9.5), (20.5, 25.5)]
DIES_Y = [(6.96, 11.96), (14.5, 19.5), (22.04, 27.04)]
SLOTS_X = [(6.5, 7.5), (22.5, 23.5)]
STRIPS_X = [(0.0, 0.5), (14.5, 15.5), (29.5, 30.0)]
IN_FING = [(5.0, 9.0), (21.0, 25.0)]                 # concept: inlet fingers under the slots
OUT_FING = [(-2.0, 1.0), (13.5, 16.5), (29.0, 32.0)]  # concept: outlet fingers under the strips
# vertical build-up of one level (concept manifold below, module geometry as CFD): z up, dies on top
Z_MAN, Z_COV, Z_LAT, Z_CU, Z_DIE = (0, 6), (6, 7), (7, 11), (11, 14), (14, 14.6)
PITCH = 24.0

fig = plt.figure(figsize=(14.5, 8.4))
gs = fig.add_gridspec(2, 2, width_ratios=[1.0, 1.12], height_ratios=[1.0, 0.92], wspace=0.08, hspace=0.18)


# ------------------------------------------------------------------ (a) isometric
def box(ax, x0, x1, y0, y1, z0, z1, fc, alpha=1.0, ec="k", lw=0.3):
    v = np.array([[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0],
                  [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]])
    f = [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [2, 3, 7, 6], [1, 2, 6, 5], [0, 3, 7, 4]]
    ax.add_collection3d(Poly3DCollection([v[i] for i in f], facecolor=fc, edgecolor=ec, linewidths=lw, alpha=alpha))


def cyl(ax, xc, yc, r, z0, z1, color, alpha=0.6):
    t = np.linspace(0, 2 * np.pi, 40)
    zz = np.array([z0, z1])
    T, Zc = np.meshgrid(t, zz)
    ax.plot_surface(xc + r * np.cos(T), yc + r * np.sin(T), Zc, color=color, alpha=alpha, linewidth=0, shade=True)


axa = fig.add_subplot(gs[:, 0], projection="3d", computed_zorder=False)
axa.set_proj_type("ortho")
top = 2 * PITCH + Z_DIE[1] + 8
cyl(axa, 15, 39.5, 3.5, 0, top, OUT_C, alpha=0.45)                                         # outlet riser (back)
box(axa, 9, 21, 33.5, 45.5, top, top + 7, "#555555", alpha=0.85, lw=0.4)
cyl(axa, 15, 39.5, 3.5, top + 7, top + 16, OUT_C, alpha=0.7)
names = ["W", "V", "U"]
for k in range(3):
    z0 = k * PITCH
    box(axa, -3, 33, -10, 44, z0 + Z_MAN[0], z0 + Z_COV[1], HOUS, alpha=0.18, lw=0.4)      # manifold body (concept)
    box(axa, -3, 33, -10, -1, z0 + 1, z0 + 5, IN_C, alpha=0.35, lw=0.2)                    # inlet header
    box(axa, -3, 33, 35, 44, z0 + 1, z0 + 5, OUT_C, alpha=0.35, lw=0.2)                    # outlet header
    for (a0, a1) in IN_FING:
        box(axa, a0, a1, -1, 33, z0 + 1, z0 + 5.5, IN_C, alpha=0.45, lw=0.2)
    for (a0, a1) in OUT_FING:
        box(axa, a0, a1, 1, 35, z0 + 1, z0 + 5.5, OUT_C, alpha=0.45, lw=0.2)
    box(axa, -1, 31, -1, 35, z0 + Z_LAT[0], z0 + Z_LAT[1], HOUS, alpha=0.25, lw=0.3)        # bath wall
    box(axa, 0, 30, 0, 34, z0 + Z_LAT[0], z0 + Z_LAT[1], LAT, alpha=0.55, lw=0.3)          # gyroid lattice
    box(axa, 0, 30, 0, 34, z0 + Z_CU[0], z0 + Z_CU[1], CU, alpha=0.95, lw=0.4)             # Cu spreader (E)
    for (x0, x1) in DIES_X:
        for (y0, y1) in DIES_Y:
            box(axa, x0, x1, y0, y1, z0 + Z_DIE[0], z0 + Z_DIE[1] + 0.6, DIE, lw=0.2)
    axa.text(-3, -10, z0 + 9, f"module {names[k]} ", fontsize=9, fontweight="bold", zdir=None, ha="right")
cyl(axa, 15, -5.5, 3.5, 0, top, IN_C, alpha=0.45)                                          # inlet riser (front)
box(axa, 9, 21, -11.5, 0.5, top, top + 7, "#555555", alpha=0.85, lw=0.4)
cyl(axa, 15, -5.5, 3.5, top + 7, top + 16, IN_C, alpha=0.7)
axa.quiver(15, -5.5, top + 30, 0, 0, -12, color=IN_C, lw=2.2, arrow_length_ratio=0.4)
axa.quiver(15, 39.5, top + 18, 0, 0, 12, color=OUT_C, lw=2.2, arrow_length_ratio=0.4)
axa.text(15, -5.5, top + 32, "inlet", color=IN_C, fontsize=10, fontweight="bold", ha="center")
axa.text(15, 39.5, top + 32, "outlet", color=OUT_C, fontsize=10, fontweight="bold", ha="center")
axa.set_xlim(-10, 40); axa.set_ylim(-14, 48); axa.set_zlim(-6, top + 34)
axa.set_box_aspect((50, 62, top + 40), zoom=1.15)
axa.view_init(elev=20, azim=-58)
axa.set_axis_off()
axa.set_title("(a) Isometric view: three modules fed in parallel", fontsize=11, fontweight="bold", loc="left", y=1.02)
axa.text2D(0.03, -0.05,
           "Each level, bottom to top: manifold (inlet fingers blue, outlet\n"
           "fingers red), cover with slots, gyroid lattice (4 mm), Cu spreader\n"
           "(3 mm, package E), 6 SiC dies. Module 30 × 34 mm (CFD geometry).\n"
           f"Manifold body, headers, risers, {PITCH:.0f} mm pitch: concept, not designed.",
           transform=axa.transAxes, fontsize=7.8, va="top",
           bbox=dict(boxstyle="round", fc="white", ec="0.6"))

# ------------------------------------------------------------------ (b) top view of one level
axb = fig.add_subplot(gs[0, 1])
axb.add_patch(Rectangle((-3, -10), 36, 54, fc=HOUS, alpha=0.15, ec="0.4", lw=0.8))
axb.add_patch(Rectangle((-3, -10), 36, 9, fc=IN_C, alpha=0.22, ec=IN_C, lw=0.8))
axb.add_patch(Rectangle((-3, 35), 36, 9, fc=OUT_C, alpha=0.22, ec=OUT_C, lw=0.8))
for (a0, a1) in IN_FING:
    axb.add_patch(Rectangle((a0, -1), a1 - a0, 34, fc=IN_C, alpha=0.22, ec=IN_C, lw=0.8))
for (a0, a1) in OUT_FING:
    axb.add_patch(Rectangle((a0, 1), a1 - a0, 34, fc=OUT_C, alpha=0.22, ec=OUT_C, lw=0.8))
axb.add_patch(Rectangle((0, 0), 30, 34, fc="none", ec=CU_D, lw=1.6))
for (x0, x1) in DIES_X:
    for (y0, y1) in DIES_Y:
        axb.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="none", ec="0.15", lw=0.9, ls="--"))
for (s0, s1) in SLOTS_X:
    for (y0, y1) in DIES_Y:
        axb.add_patch(Rectangle((s0, y0), s1 - s0, y1 - y0, fc=IN_C, ec=IN_C))
for (s0, s1) in STRIPS_X:
    axb.add_patch(Rectangle((s0, 0), s1 - s0, 34, fc=OUT_C, ec=OUT_C))
axb.add_patch(Circle((15, -5.5), 3.5, fc=IN_C, alpha=0.6, ec="k", lw=0.6))
axb.add_patch(Circle((15, 39.5), 3.5, fc=OUT_C, alpha=0.6, ec="k", lw=0.6))
axb.text(15, -5.5, "↓", ha="center", va="center", fontsize=11, color="white", fontweight="bold")
axb.text(15, 39.5, "↑", ha="center", va="center", fontsize=11, color="white", fontweight="bold")
axb.text(34.5, -5.5, "inlet header\n(riser down)", fontsize=8, va="center", color=IN_C)
axb.text(34.5, 39.5, "outlet header\n(riser up)", fontsize=8, va="center", color=OUT_C)
for xc in (7, 23):                                    # header -> finger -> slot
    axb.annotate("", (xc, 4), (xc, -3), arrowprops=dict(arrowstyle="-|>", color=IN_C, lw=1.4))
for xc in (-0.5, 15, 30.5):
    axb.annotate("", (xc, 37.5), (xc, 30), arrowprops=dict(arrowstyle="-|>", color=OUT_C, lw=1.4))
for xc, lab in ((0.25, "¼"), (15, "½"), (29.75, "¼")):
    axb.text(xc, 45, lab, ha="center", va="bottom", fontsize=9, color=OUT_C, fontweight="bold")
axb.text(15, 48.2, "outlet share by symmetry", ha="center", fontsize=7.5, color=OUT_C)
axb.plot([-6, 36], [17, 17], color="k", lw=0.8, ls="-.")
axb.text(-6.5, 17, "A", fontsize=10, fontweight="bold", ha="right", va="center")
axb.text(36.5, 17, "A", fontsize=10, fontweight="bold", ha="left", va="center")
axb.annotate("", (0, -12.5), (30, -12.5), arrowprops=dict(arrowstyle="<->", lw=0.8))
axb.text(15, -14, "30 mm", ha="center", va="top", fontsize=8.5)
axb.annotate("", (-5, 0), (-5, 34), arrowprops=dict(arrowstyle="<->", lw=0.8))
axb.text(-5.6, 27, "34 mm", ha="right", va="center", fontsize=8.5, rotation=90)
axb.annotate("slot 1 × 5 mm\nover each die", (23.5, 9.5), (34.5, 6.5), fontsize=7.5, va="center",
             arrowprops=dict(arrowstyle="-", lw=0.6), color=IN_C)
axb.annotate("outlet strip\n(cover, full width)", (30, 29), (34.5, 29), fontsize=7.5, va="center",
             arrowprops=dict(arrowstyle="-", lw=0.6), color=OUT_C)
axb.annotate("die 5 × 5 mm\n(other side of the Cu)", (25.5, 24.5), (34.5, 22), fontsize=7.5, va="center",
             color="0.2", arrowprops=dict(arrowstyle="-", lw=0.6))
axb.set_xlim(-9, 52); axb.set_ylim(-17, 50); axb.set_aspect("equal"); axb.axis("off")
axb.set_title("(b) Top view of one module layer (cover and manifold fingers)", fontsize=11, fontweight="bold",
              loc="left")

# ------------------------------------------------------------------ (c) section A-A (y = 17 mm, middle dies), to scale
axc = fig.add_subplot(gs[1, 1])
A_G, H_L, PHI = 2.5, 4.0, (0.5, 0.8)
s_ = np.linspace(0, 2 * np.pi, 96, endpoint=False)
X_, Y_, Z_ = np.meshgrid(s_, s_, s_, indexing="ij")
FP = np.sort((np.sin(X_) * np.cos(Y_) + np.sin(Y_) * np.cos(Z_) + np.sin(Z_) * np.cos(X_)).ravel())
c_of_phi = lambda p: np.interp(p, np.linspace(0, 1, FP.size), FP)  # noqa: E731
xg, zg = np.linspace(0, 30, 1201), np.linspace(0, H_L, 161)            # CFD frame: z = 0 root (Cu), z = 4 cover
XG, ZG = np.meshgrid(xg, zg)
XM = np.where(XG <= 15, XG, 30 - XG)                                   # module mirrored about x = 15 (CFD: Q/4 domain)
k2 = 2 * np.pi / A_G
f = np.sin(k2 * XM) + np.sin(k2 * ZG) * np.cos(k2 * XM)              # gyroid at y' = 0 (middle die centre)
solid = f > c_of_phi(PHI[0] + (PHI[1] - PHI[0]) * ZG / H_L)
for (s0, s1) in SLOTS_X:
    solid &= ~((XG > s0) & (XG < s1) & (ZG > 1.0))
img = np.zeros(solid.shape + (4,))
img[solid] = matplotlib.colors.to_rgba(CU)
img[~solid] = matplotlib.colors.to_rgba("#dbe9f6")
# drawing frame: v = -z, dies on top (v 3..3.6), Cu v 0..3, lattice v -4..0, cover v -5..-4, manifold v -11..-5
axc.imshow(img, extent=(0, 30, 0, -H_L), origin="lower", interpolation="nearest", zorder=1)
axc.add_patch(Rectangle((-3, -11), 36, 7, fc=HOUS, alpha=0.45, ec="0.3", lw=0.8, zorder=0))
axc.add_patch(Rectangle((-3, -4), 3, 4, fc=HOUS, alpha=0.45, ec="0.3", lw=0.8))
axc.add_patch(Rectangle((30, -4), 3, 4, fc=HOUS, alpha=0.45, ec="0.3", lw=0.8))
for (a0, a1) in IN_FING:
    axc.add_patch(Rectangle((a0, -10), a1 - a0, 4.5, fc="#cfe0f3", ec=IN_C, lw=0.8, zorder=2))
for (a0, a1) in OUT_FING:
    axc.add_patch(Rectangle((a0, -10), a1 - a0, 4.5, fc="#f6d3d1", ec=OUT_C, lw=0.8, zorder=2))
cov = [(-3, 0), (0.5, 6.5), (7.5, 14.5), (15.5, 22.5), (23.5, 29.5), (30, 33)]   # cover with slots and strips
for (c0, c1) in cov:
    if c1 > c0:
        axc.add_patch(Rectangle((c0, -5), c1 - c0, 1, fc="0.35", ec="k", lw=0.5, zorder=3))
axc.add_patch(Rectangle((0, 0), 30, 3, fc=CU, ec=CU_D, lw=0.8, zorder=3))
for (x0, x1) in DIES_X:
    axc.add_patch(Rectangle((x0, 3), x1 - x0, 0.6, fc=DIE, ec="k", lw=0.5, zorder=3))
    axc.annotate("", ((x0 + x1) / 2, 3.7), ((x0 + x1) / 2, 6.3),
                 arrowprops=dict(arrowstyle="-|>", color="#d7301f", lw=1.3))
axc.text(15, 6.5, "113 W per die (SiC 5 × 5 mm)", ha="center", va="bottom", fontsize=8, color="#d7301f")
for (s0, s1) in SLOTS_X:                                                         # jet up into the cleared column
    xc = (s0 + s1) / 2
    axc.annotate("", (xc, -1.2), (xc, -9.5), arrowprops=dict(arrowstyle="-|>", color=IN_C, lw=1.8), zorder=5)
    for d in (-1, 1):
        axc.annotate("", (xc + d * 5.0, -2.6), (xc + d * 0.9, -1.4),
                     arrowprops=dict(arrowstyle="-|>", color="#1d4f86", lw=1.1,
                                     connectionstyle=f"arc3,rad={0.25 * d}"), zorder=5)
for xc in (-0.5, 15.0, 30.5):                                                    # out through the strips
    axc.annotate("", (xc, -9.5), (xc, -3.6), arrowprops=dict(arrowstyle="-|>", color=OUT_C, lw=1.6), zorder=5)
lab = dict(fontsize=7.8, va="center")
axc.text(34, 1.5, "Cu spreader 3 mm (package E, no ceramic)", **lab)
axc.text(34, -2.0, "F-2 gyroid, a = 2.5 mm,\nφ 0.5 (root) → 0.8 (cover), 4 mm", **lab)
axc.text(34, -4.5, "cover: 1 mm slots (in),\noutlet strips (out)", **lab)
axc.text(34, -8.0, "manifold fingers (concept)", **lab)
axc.annotate("lattice cleared under each slot\nto 1 mm above the Cu (jet column)", (23.3, -1.6), (34, 5.6),
             fontsize=7.8, va="center", arrowprops=dict(arrowstyle="-", lw=0.6))
axc.annotate("", (-1.8, 0), (-1.8, -4), arrowprops=dict(arrowstyle="<->", lw=0.7))
axc.text(-2.2, -2, "4", ha="right", va="center", fontsize=8)
axc.annotate("", (-1.8, 0), (-1.8, 3), arrowprops=dict(arrowstyle="<->", lw=0.7))
axc.text(-2.2, 1.5, "3", ha="right", va="center", fontsize=8)
axc.text(15, -12.3, "AC-110 at 65 °C reference, 3.33 L/min per module (10 L/min total inverter flow)",
         ha="center", va="top", fontsize=8.2)
axc.set_xlim(-4, 52); axc.set_ylim(-14, 8.5); axc.set_aspect("equal"); axc.axis("off")
axc.set_title("(c) Section A–A through the middle dies (module to scale, mm)", fontsize=11, fontweight="bold",
              loc="left")

fig.suptitle("Selected inverter cooler: jet-fed gyroid (jetc, F-2 + package E)",
             fontsize=13, fontweight="bold", y=0.985)
fig.text(0.01, 0.006, "Section (c) shows the CFD gyroid level set at y = 17 mm. "
         "Manifold concept (parallel feed of stacked modules, jets over dies, middle + side outlets) follows "
         "Osman et al., J. Electron. Packag. 146 (2024) 021007, Fig. 2.",
         fontsize=7.6, color="0.3")
for ext in ("png", "svg"):
    fig.savefig(os.path.join(OUT, f"fig23_jetc_views.{ext}"), dpi=200, bbox_inches="tight")
print("wrote figs/phase1/inverter/fig23_jetc_views.(png|svg)")
