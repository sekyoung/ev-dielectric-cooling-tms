"""Small cross-section sketches G1-G12 for the correlation table (report/phase1/inverter_deprecated, Table 5): one per geometry, so a reader can
see what each correlation applies to. Writes figs/phase1/inverter_deprecated/corr_g<n>.png. Run: .venv/bin/python tools/phase1/inverter_deprecated/make_corr_sketches.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyArrowPatch

OUT = os.path.join(projpaths.ROOT, "figs", "phase1", "inverter_deprecated")
CU, FL, PL, HEAT, SUP, RET, VAP = "#c87533", "#dbe9f6", "#bdbdbd", "#c62828", "#1f6fb4", "#e07b00", "#ffffff"


def arr(ax, p0, p1, c=SUP, lw=1.4, ms=8):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", color=c, lw=lw, mutation_scale=ms))


def new(n, title):
    fig, ax = plt.subplots(figsize=(2.0, 1.25))
    ax.set_xlim(0, 10); ax.set_ylim(0, 6.2); ax.axis("off")
    ax.text(0.1, 6.1, f"G{n}", fontsize=8, weight="bold", va="top")
    ax.text(9.9, 6.1, title, fontsize=6.3, va="top", ha="right", color="#333333")
    return fig, ax


def save(fig, n):
    fig.savefig(os.path.join(OUT, f"corr_g{n}.png"), dpi=220, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


def heated(ax, y=0.6, x0=0.5, x1=9.5, h=0.5):
    ax.add_patch(Rectangle((x0, y), x1 - x0, h, fc=CU, ec="#333333", lw=0.5))
    for x in np.linspace(x0 + 1, x1 - 1, 4):
        arr(ax, (x, 0.0), (x, y), HEAT, 1.0, 6)


# G1 round submerged jet on a flat surface (Martin; Womac zones)
fig, ax = new(1, "round jet on a plate")
heated(ax)
ax.add_patch(Rectangle((0.5, 1.1), 9, 3.0, fc=FL, ec="none"))
ax.add_patch(Rectangle((0.5, 4.1), 4.2, 0.6, fc=PL, ec="#333333", lw=0.5)); ax.add_patch(Rectangle((5.8, 4.1), 3.7, 0.6, fc=PL, ec="#333333", lw=0.5))
arr(ax, (5.25, 5.3), (5.25, 1.2)); arr(ax, (4.9, 1.4), (1.2, 1.4), RET); arr(ax, (5.6, 1.4), (9.3, 1.4), RET)
ax.add_patch(Rectangle((3.4, 1.1), 3.7, 0.08, fc="#8e24aa", ec="none"))
ax.text(5.25, 2.3, "r < 1.9d", fontsize=5.5, ha="center", color="#8e24aa"); ax.text(6.0, 4.9, "d", fontsize=6); ax.text(9.0, 2.6, "H", fontsize=6)
save(fig, 1)

# G2 staggered pin bank, top view (Zukauskas, Gaddis-Gnielinski)
fig, ax = new(2, "staggered pin bank (top view)")
ax.add_patch(Rectangle((0.3, 0.5), 9.4, 4.8, fc=FL, ec="none"))
for i, x in enumerate(np.arange(1.6, 9.5, 1.3)):
    for y in (np.arange(1.2, 5.2, 1.6) + (0.8 if i % 2 else 0)):
        if y < 5.2:
            ax.add_patch(Circle((x, y), 0.4, fc=CU, ec="#333333", lw=0.5))
arr(ax, (0.1, 0.3), (2.5, 0.3)); ax.text(2.7, 0.15, "S_T, S_L, d", fontsize=5.5)
save(fig, 2)

# G3 pin fin on a heated base (fin efficiency)
fig, ax = new(3, "pin fin, adiabatic tip")
heated(ax)
ax.add_patch(Rectangle((0.5, 1.1), 9, 4.2, fc=FL, ec="none"))
ax.add_patch(Rectangle((4.4, 1.1), 1.2, 3.8, fc=CU, ec="#333333", lw=0.5))
for y in (2.0, 3.0, 4.0):
    arr(ax, (5.7, y), (7.0, y), HEAT, 0.8, 5); arr(ax, (4.3, y), (3.0, y), HEAT, 0.8, 5)
ax.text(6.2, 4.6, "H_f, d, k_Cu", fontsize=5.5)
save(fig, 3)

# G4 parallel-plate fins (Stephan)
fig, ax = new(4, "plate fins, developing flow")
heated(ax)
for x in (1.0, 3.0, 5.0, 7.0, 9.0):
    ax.add_patch(Rectangle((x - 0.25, 1.1), 0.5, 4.0, fc=CU, ec="#333333", lw=0.5))
for x in (2.0, 4.0, 6.0, 8.0):
    ax.add_patch(Rectangle((x - 0.75, 1.1), 1.5, 4.0, fc=FL, ec="none"))
    ax.plot([x], [3.0], marker="o", ms=4, mfc="white", mec=SUP); ax.plot([x], [3.0], marker=".", ms=3, color=SUP)
ax.text(9.6, 0.15, "flow ⊙", fontsize=5.5, ha="right")
save(fig, 4)

# G5 nucleate boiling on a surface (Cooper)
fig, ax = new(5, "nucleate boiling")
heated(ax)
ax.add_patch(Rectangle((0.5, 1.1), 9, 4.2, fc=FL, ec="none"))
rng = np.random.default_rng(2)
for _ in range(16):
    ax.add_patch(Circle((rng.uniform(1, 9), rng.uniform(1.4, 4.8)), rng.uniform(0.15, 0.35), fc=VAP, ec="#5a8fc4", lw=0.6))
save(fig, 5)

# G6 pool-boiling CHF (Zuber): vapour columns
fig, ax = new(6, "pool CHF: vapour columns")
heated(ax)
ax.add_patch(Rectangle((0.5, 1.1), 9, 4.2, fc=FL, ec="none"))
for x in (2.0, 5.0, 8.0):
    ax.add_patch(Rectangle((x - 0.6, 1.1), 1.2, 4.2, fc=VAP, ec="#5a8fc4", lw=0.6))
    arr(ax, (x, 1.5), (x, 5.0), "#5a8fc4", 0.8, 6)
ax.text(3.5, 3.0, "liquid", fontsize=5.5, color=SUP, ha="center")
save(fig, 6)

# G7 two-phase flow in a pin bank (homogeneous dp)
fig, ax = new(7, "boiling pin bank")
heated(ax)
ax.add_patch(Rectangle((0.5, 1.1), 9, 4.0, fc=FL, ec="none"))
for x in np.arange(1.2, 9.3, 1.2):
    ax.add_patch(Rectangle((x - 0.2, 1.1), 0.4, 4.0, fc=CU, ec="#333333", lw=0.4))
for _ in range(22):
    x = rng.uniform(1, 9.3)
    ax.add_patch(Circle((x, rng.uniform(1.4, 4.8)), 0.12 + 0.03 * x, fc=VAP, ec="#5a8fc4", lw=0.5))
arr(ax, (0.0, 5.6), (3.0, 5.6)); ax.text(3.2, 5.45, "x rises", fontsize=5.5)
save(fig, 7)

# G8 confined rectangular slot jet (Mudawar & Wadsworth)
fig, ax = new(8, "confined slot jet")
heated(ax, x0=2.5, x1=7.5); ax.add_patch(Rectangle((0.5, 0.6), 2.0, 0.5, fc=PL, ec="#333333", lw=0.4)); ax.add_patch(Rectangle((7.5, 0.6), 2.0, 0.5, fc=PL, ec="#333333", lw=0.4))
ax.add_patch(Rectangle((0.5, 1.1), 9, 2.0, fc=FL, ec="none"))
ax.add_patch(Rectangle((0.5, 3.1), 4.4, 1.0, fc=PL, ec="#333333", lw=0.5)); ax.add_patch(Rectangle((5.6, 3.1), 3.9, 1.0, fc=PL, ec="#333333", lw=0.5))
arr(ax, (5.25, 5.2), (5.25, 1.25)); arr(ax, (4.9, 1.6), (0.8, 1.6), RET); arr(ax, (5.6, 1.6), (9.3, 1.6), RET)
ax.text(5.6, 4.6, "W", fontsize=6); ax.text(0.6, 0.15, "heater L", fontsize=5.5); ax.text(9.0, 2.3, "H", fontsize=6)
save(fig, 8)

# G9 channel flow over a flush heater (Mudawar & Maddox)
fig, ax = new(9, "channel over a heater")
ax.add_patch(Rectangle((0.5, 0.6), 9, 0.5, fc=PL, ec="#333333", lw=0.4)); heated(ax, x0=3.5, x1=6.5)
ax.add_patch(Rectangle((0.5, 1.1), 9, 2.4, fc=FL, ec="none")); ax.add_patch(Rectangle((0.5, 3.5), 9, 0.4, fc=PL, ec="#333333", lw=0.4))
arr(ax, (0.6, 2.3), (9.4, 2.3)); ax.text(3.6, 0.15, "L", fontsize=6); ax.text(9.1, 2.6, "D_h", fontsize=5.5, ha="right")
save(fig, 9)

# G10 hybrid slot jet into a pin channel (Sung & Mudawar superposition, E2-E7)
fig, ax = new(10, "slot jet + channel (hybrid)")
heated(ax)
ax.add_patch(Rectangle((0.5, 1.1), 9, 2.6, fc=FL, ec="none"))
ax.add_patch(Rectangle((4.75, 1.1), 1.0, 2.6, fc="#c5e1a5", ec="none")); ax.text(5.25, 0.15 + 0.0, "", fontsize=5)
for x in (1.4, 2.8, 7.7, 9.0):
    ax.add_patch(Rectangle((x - 0.3, 1.1), 0.6, 2.6, fc=CU, ec="#333333", lw=0.4))
ax.add_patch(Rectangle((0.5, 3.7), 4.25, 0.8, fc=PL, ec="#333333", lw=0.5)); ax.add_patch(Rectangle((5.75, 3.7), 3.75, 0.8, fc=PL, ec="#333333", lw=0.5))
arr(ax, (5.25, 5.4), (5.25, 1.3)); arr(ax, (4.8, 1.6), (0.7, 1.6), RET); arr(ax, (5.7, 1.6), (9.3, 1.6), RET)
ax.text(5.25, 3.3, "jet", fontsize=5.5, ha="center", color="#33691e"); ax.text(2.1, 3.0, "channel", fontsize=5.5, ha="center")
save(fig, 10)

# G11 gyroid lattice as a porous fin (F): section of the graded lattice
fig, ax = new(11, "lattice = porous fin (F)")
heated(ax)
xs, zs = np.linspace(0, 9, 500), np.linspace(0, 4.0, 200)
X, Z = np.meshgrid(xs, zs); k = 2 * np.pi / 1.6
f = np.sin(k * X) * np.cos(0.7) + np.sin(0.7) * np.cos(k * Z) + np.sin(k * Z) * np.cos(k * X)
c = np.interp(0.5 + 0.3 * Z / 4.0, [0.5, 0.65, 0.8], [0.0, 0.462, 0.913])
ax.add_patch(Rectangle((0.5, 1.1), 9, 4.0, fc=FL, ec="none"))
ax.imshow(np.ma.masked_where(f <= c, f), extent=(0.5, 9.5, 1.1, 5.1), origin="lower", aspect="auto",
          cmap=matplotlib.colors.ListedColormap([CU]), interpolation="nearest", zorder=3)
ax.text(9.6, 4.6, "φ 0.8", fontsize=5.2, ha="left"); ax.text(9.6, 1.3, "φ 0.5", fontsize=5.2, ha="left")
save(fig, 11)

# G12 Darcy spreading in the pin bank, top view (Happel K, E3/E5 flow split)
fig, ax = new(12, "Darcy flow, top view (E3/E5)")
ax.add_patch(Rectangle((0.3, 0.4), 9.4, 4.9, fc=FL, ec="none"))
for y0, y1 in ((0.9, 2.1), (3.2, 4.4)):
    ax.add_patch(Rectangle((4.75, y0), 0.5, y1 - y0, fc=SUP, ec="none"))
ax.add_patch(Rectangle((0.3, 0.4), 0.3, 4.9, fc=RET, ec="none")); ax.add_patch(Rectangle((9.4, 0.4), 0.3, 4.9, fc=RET, ec="none"))
for y0 in (1.5, 3.8):
    for dy in (-1.0, 0.0, 1.0):
        arr(ax, (5.3, y0), (9.2, min(5.1, max(0.6, y0 + dy))), "#555555", 0.7, 5)
        arr(ax, (4.7, y0), (0.8, min(5.1, max(0.6, y0 + dy))), "#555555", 0.7, 5)
save(fig, 12)
print("wrote figs/phase1/inverter_deprecated/corr_g1..g12.png")
