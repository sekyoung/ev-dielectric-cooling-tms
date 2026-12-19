"""Draw Phase 1 diagrams: figs/phase1/inverter_deprecated/fig1_basis.(png|svg) and figs/phase1/inverter_deprecated/fig2_candidates.(png|svg).

Run: .venv/bin/python tools/phase1/inverter_deprecated/make_figs.py
Numbers come from calc/phase1/inverter_deprecated/stack.py (conduction) and steps.md (basis, D8).
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import os
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch, Circle

ROOT = projpaths.ROOT
sys.path.insert(0, os.path.join(ROOT, "calc"))
import stack  # noqa: E402

OUT = os.path.join(ROOT, "figs", "phase1", "inverter_deprecated")
os.makedirs(OUT, exist_ok=True)

C_CU, C_CER, C_DIE, C_SINT = "#c87533", "#ece6d6", "#2f2f2f", "#a9a9a9"
C_FLUID, C_PLAST = "#dcecfb", "#bfbfbf"
C_SUP, C_RET, C_HEAT, C_CRIT = "#1f6fb4", "#e8790c", "#c62828", "#c62828"
plt.rcParams.update({"font.size": 9, "font.family": "DejaVu Sans"})


def box(ax, x, y, w, h, text, fc="#ffffff", ec="#333333", fs=9, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.8", fc=fc, ec=ec, lw=1.2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, weight="bold" if bold else "normal")


def arrow(ax, p0, p1, color, lw=1.8, style="-|>", ms=12):
    ax.annotate("", xy=p1, xytext=p0, arrowprops=dict(arrowstyle=style, color=color, lw=lw, mutation_scale=ms,
                                                       shrinkA=0, shrinkB=0))


def dim(ax, p0, p1, text, off=(0, 0), color="#333333", fs=8, rot=0):
    ax.annotate("", xy=p1, xytext=p0, arrowprops=dict(arrowstyle="<->", color=color, lw=0.9, shrinkA=0, shrinkB=0))
    ax.text((p0[0] + p1[0]) / 2 + off[0], (p0[1] + p1[1]) / 2 + off[1], text, ha="center", va="center",
            fontsize=fs, color=color, rotation=rot, bbox=dict(fc="white", ec="none", pad=0.5))


# =====================================================================================
# FIGURE 1 - comparison basis
# =====================================================================================
fig = plt.figure(figsize=(15, 10.5))
gs = fig.add_gridspec(2, 3, height_ratios=[1.0, 1.2], width_ratios=[0.9, 1.2, 1.05], hspace=0.12, wspace=0.12)

# ---- (a) system level ---------------------------------------------------------------
ax = fig.add_subplot(gs[0, :])
ax.set_xlim(0, 112); ax.set_ylim(-14, 33); ax.axis("off")
ax.set_title("(a) Inverter cooling loop: Phase 1 boundary and design limits", loc="left", weight="bold")
box(ax, 2, 10, 12, 9, "Pump", fc="#f3f3f3", bold=True)
box(ax, 24, 1, 9, 27, "Supply\nmanifold", fc="#eef5fc")
for i, ph in enumerate(("U", "V", "W")):
    y = 21 - 9.5 * i
    box(ax, 44, y, 22, 7, f"Half-bridge module {ph}\n6 SiC dies × 113 W = 678 W", fc="#fff7ef")
    arrow(ax, (33, y + 3.5), (44, y + 3.5), C_SUP)
    arrow(ax, (66, y + 3.5), (77, y + 3.5), C_RET)
ax.text(55, 30.0, "heat in: Q = 3 × 678 W = 2.04 kW", color=C_HEAT, ha="center", fontsize=9, weight="bold")
ax.text(38.5, 30.0, "3.33 L/min each", color=C_SUP, ha="center", fontsize=8)
box(ax, 77, 1, 9, 27, "Return\nmanifold", fc="#fdf1e6")
box(ax, 95, 10, 14, 9, "Heat exchanger\n(radiator / Phase 2\nshared loop)", fc="#f3f3f3", fs=8)
arrow(ax, (14, 14.5), (24, 14.5), C_SUP)
arrow(ax, (86, 14.5), (95, 14.5), C_RET)
ax.plot([102, 102, 8, 8], [10, -2.5, -2.5, 10], color=C_SUP, lw=1.8)
arrow(ax, (8, 6), (8, 10), C_SUP)
ax.text(55, -1.4, "cooled AC-110 returns to pump (T_in = 65 °C)", color=C_SUP, ha="center", fontsize=8)
ax.text(1.0, 30.0, "Modules in parallel → equal inlet T", fontsize=8, style="italic")
spec = ("Fluid: AmpCool AC-110 (single-phase dielectric oil)    T_in = 65 °C (sens. 40 / 85 °C)\n"
        "Total flow ≤ 10 L/min  →  3.33 L/min per module    Δp_inverter ≤ 2 psi = 13.8 kPa    particles ≤ 1 mm\n"
        "100 kW peak inverter, η = 98 %  →  2.04 kW loss  →  113 W per die (453 W/cm²); worst case η = 97 % → 172 W")
ax.text(56, -13.6, spec, ha="center", va="bottom", fontsize=8.6, family="DejaVu Sans Mono",
        bbox=dict(fc="#fafafa", ec="#999999", boxstyle="round,pad=0.4"))

# ---- (b) module top view ------------------------------------------------------------
ax = fig.add_subplot(gs[1, 0])
ax.set_title("(b) Module top view (Osman reference)", loc="left", weight="bold")
ax.set_xlim(-6, 37); ax.set_ylim(-5, 40); ax.set_aspect("equal"); ax.axis("off")
ax.add_patch(Rectangle((0, 0), 30, 34, fc=C_CER, ec="#555555", lw=1))
ax.add_patch(Rectangle((1, 1), 28, 32, fc=C_CU, ec="none", alpha=0.35))
xs, ys = (4.5, 20.5), (6.96, 14.5, 22.04)
for x in xs:
    for y in ys:
        ax.add_patch(Rectangle((x, y), 5, 5, fc=C_DIE, ec="black"))
        ax.plot(x + 2.5, y + 2.5, marker="+", color="white", ms=7, mew=1.2)
ax.add_patch(Rectangle((xs[0] + 2.5 - 8, ys[1] + 2.5 - 3.77), 16, 7.54, fill=False, ec=C_SUP, ls="--", lw=1.2))
ax.text(17.75, ys[1] + 2.5, "unit\ncell\nper die", color=C_SUP, ha="center", va="center", fontsize=6.8)
dim(ax, (0, -2.5), (30, -2.5), "30 mm")
dim(ax, (-3, 0), (-3, 34), "34 mm", rot=90)
dim(ax, (9.5, 30), (20.5, 30), "11 mm")
dim(ax, (27.5, 11.96), (27.5, 14.5), "2.54", off=(2.6, 0), fs=7)
dim(ax, (4.5, 28.2), (9.5, 28.2), "5", fs=7)
ax.text(7, 35.6, "high-side\n3 MOSFETs ∥", ha="center", fontsize=7.5)
ax.text(23, 35.6, "low-side\n3 MOSFETs ∥", ha="center", fontsize=7.5)
ax.text(15, -4.6, "+ = jet axis for B / C1 (one jet per die)", ha="center", fontsize=7, color="#444444")

# ---- (c) stack cross-section ----------------------------------------------------------
ax = fig.add_subplot(gs[1, 1])
ax.set_title("(c) Stack cross-section (not to scale)", loc="left", weight="bold")
ax.set_xlim(0, 33); ax.set_ylim(-4.5, 10.2); ax.axis("off")
layers = [("SiC die", "0.18", "300*", C_DIE, 6.0, 5, 1.1),
          ("Ag sinter", "0.05", "247", C_SINT, 6.0, 5, 0.35),
          ("Cu (top)", "0.80", "383.5", C_CU, 0.5, 16, 1.4),
          ("Si₃N₄ ceramic", "0.32", "58", C_CER, 0.5, 16, 0.9),
          ("Cu (base)", "0.80", "383.5", C_CU, 0.5, 16, 1.4)]
ytop = 8.5
ax.text(17.3, 9.5, "layer        t [mm]   k [W/mK]", fontsize=7.4, family="DejaVu Sans Mono", color="#444444")
for name, t, ktxt, col, x0, w, hv in layers:
    y0 = ytop - hv
    ax.add_patch(Rectangle((x0, y0), w, hv, fc=col, ec="#333333", lw=0.8))
    ax.text(17.3, y0 + hv / 2, f"{name:<13s}{t:>6s}   {ktxt:>6s}", va="center", fontsize=7.4, family="DejaVu Sans Mono")
    ytop = y0
ax.add_patch(Rectangle((0.5, ytop - 3.0), 16, 3.0, fc=C_FLUID, ec="#333333", lw=0.8, hatch="///"))
ax.text(8.5, ytop - 1.5, "coolant side:\ncandidate-specific\n(A, B, C1, C2, D)", ha="center", va="center", fontsize=7.8,
        bbox=dict(fc="white", ec="none", alpha=0.9))
ax.plot([6.0, 6.0 - 4.2], [7.05, ytop], ls="--", color=C_HEAT, lw=1)
ax.plot([11.0, 11.0 + 4.2], [7.05, ytop], ls="--", color=C_HEAT, lw=1)
ax.text(3.0, 7.6, "45° spreading\n(model)", color=C_HEAT, fontsize=7.2, ha="center")
arrow(ax, (8.5, 10.0), (8.5, 7.6), C_HEAT, lw=2)
ax.text(8.9, 9.6, "Q_die = 113 W", color=C_HEAT, fontsize=8, va="center")
ax.text(17.3, ytop - 1.5, "AC-110 at 65 °C:\nk = 0.134 W/mK, Pr ≈ 58", fontsize=7.4, va="center")
ax.text(17.3, -4.2, "* assumed (SiC k is T-dependent; verify\n  die thickness with a datasheet)", fontsize=6.8,
        color="#555555", va="bottom")

# ---- (d) resistance network -----------------------------------------------------------
ax = fig.add_subplot(gs[1, 2])
ax.set_title("(d) Thermal resistance network, per die", loc="left", weight="bold")
ax.set_xlim(0, 10); ax.set_ylim(-0.5, 13); ax.axis("off")
rows, _ = stack.stack_resistance(stack.DBC_STACK, spreading=True)
rows1d, _ = stack.stack_resistance(stack.DBC_STACK, spreading=False)
names = ["R_die", "R_sinter", "R_Cu,top", "R_Si₃N₄", "R_Cu,base", "R_conv"]
vals = [r for _, r in rows] + [None]
y = 12.2
ax.text(1.0, y + 0.45, "T_j", weight="bold", ha="center")
for i, (n, v) in enumerate(zip(names, vals)):
    y1 = y - 1.55
    ax.plot([1.0, 1.0], [y, y - 0.35], color="k", lw=1)
    zx = [1.0, 0.75, 1.25, 0.75, 1.25, 0.75, 1.0]
    zy = [y - 0.35 - j * 0.14 for j in range(7)]
    col = C_HEAT if n == "R_Si₃N₄" else ("#1f6fb4" if n == "R_conv" else "k")
    ax.plot(zx, zy, color=col, lw=1.4)
    ax.plot([1.0, 1.0], [zy[-1], y1], color="k", lw=1)
    lab = f"{n} = {v:.2f}" if v is not None else f"{n} = candidate-specific"
    ax.text(1.6, y - 0.78, lab, va="center", fontsize=8.5, color=col, weight="bold" if col != "k" else "normal")
    if v is not None:
        ax.add_patch(Rectangle((6.0, y - 1.0), v * 0.7, 0.45, fc=col if col != "k" else "#888888", ec="none"))
        ax.text(6.0 + v * 0.7 + 0.1, y - 0.78, f"{100 * v / sum(r for _, r in rows):.0f}%", va="center", fontsize=7.5)
    y = y1
ax.text(1.0, y - 0.35, "T_fluid (65 °C)", weight="bold", ha="center")
ax.text(6.0, 12.5, "R'' [mm²K/W] (45° spreading)", fontsize=7.5, color="#444444")
tot, tot1 = sum(r for _, r in rows), sum(r for _, r in rows1d)
cf2 = sum(r for _, r in stack.stack_resistance(stack.ceramic_free_stack(2e-3))[0])
note = (f"Σ conduction = {tot:.2f} (1-D upper bound {tot1:.1f})\n"
        f"Osman SS total (WEG) = 11.8 → R_conv ≈ {11.8 - tot:.1f} (inferred)\n"
        f"Ceramic-free variant (Moreno): removes R_Si₃N₄ and\n"
        f"one Cu layer → Σ ≈ {cf2:.1f} with a 2 mm Cu spreader\n"
        f"Units: mm²K/W per die area (25 mm²), = A_die·R_th")
ax.text(0.1, -0.4, note, fontsize=7.6, va="bottom", bbox=dict(fc="#fafafa", ec="#999999", boxstyle="round,pad=0.35"))

fig.suptitle("Fig. 1  Phase 1 comparison basis: DOE 2025 AIPM limits + Osman et al. (2024) reference module",
             fontsize=12, weight="bold", y=0.93)
fig.text(0.01, 0.005, "Sources: U.S. DRIVE EETT Roadmap 2017, App. A; Osman et al., J. Electron. Packag. 146 (2024) §3 & Table 1; "
         "AmpCool AC-1XX TDS (2026). Die layout interpreted from Osman's text (2 × 3 dies; jets centred on dies).",
         fontsize=7, color="#555555")
for ext in ("png", "svg"):
    fig.savefig(os.path.join(OUT, f"fig1_basis.{ext}"), dpi=200, bbox_inches="tight")
plt.close(fig)



# =====================================================================================
# FIGURE 2 - candidates (section through one die column: 3 dies, 7.54 mm pitch)
# =====================================================================================
DIE_X = (6.96, 14.5, 22.04)          # die left edges along the module's 34 mm side
CENTERS = [x + 2.5 for x in DIE_X]


def module(ax, ceramic=True, cu=1.6):
    """Draw dies + substrate; return y of the wetted (bottom) surface. cu = Cu spreader thickness (ceramic-free)."""
    y = 6.0
    if ceramic:
        for h, col in ((0.7, C_CU), (0.45, C_CER), (0.7, C_CU)):
            ax.add_patch(Rectangle((0, y - h), 34, h, fc=col, ec="#333333", lw=0.6)); y -= h
        top = 6.0
    else:
        ax.add_patch(Rectangle((0, y - cu), 34, cu, fc=C_CU, ec="#333333", lw=0.6)); y -= cu
        top = 6.0
    for x in DIE_X:
        ax.add_patch(Rectangle((x, top), 5, 0.12, fc=C_SINT, ec="none"))
        ax.add_patch(Rectangle((x, top + 0.12), 5, 0.6, fc=C_DIE, ec="black", lw=0.6))
        ax.annotate("", xy=(x + 2.5, top + 0.75), xytext=(x + 2.5, top + 1.7),
                    arrowprops=dict(arrowstyle="-|>", color=C_HEAT, lw=1.3, mutation_scale=9))
    return y


def pins(ax, ybase, length=2.4, w=0.9, pitch=2.0, x0=1.0, x1=33.0):
    x = x0
    while x + w <= x1:
        ax.add_patch(Rectangle((x, ybase - length), w, length, fc=C_CU, ec="#333333", lw=0.5))
        x += pitch


def fluid(ax, ytop, ybot):
    ax.add_patch(Rectangle((0, ybot), 34, ytop - ybot, fc=C_FLUID, ec="none", zorder=0))


def crit(ax, x, y, text="≥ 1 mm"):
    ax.text(x, y, text, color=C_CRIT, fontsize=10.5, weight="bold", ha="center", va="center",
            bbox=dict(fc="white", ec=C_CRIT, boxstyle="round,pad=0.22", lw=0.9))


def setup(ax, title, sub):
    ax.set_xlim(-1.5, 35.5); ax.set_ylim(-4.6, 8.6); ax.axis("off")
    ax.set_title(title, loc="left", weight="bold", fontsize=12.5, pad=4)
    ax.text(-1.0, -0.3, sub, fontsize=10.2, va="top", color="#222222", linespacing=1.28)


fig, axs = plt.subplots(4, 2, figsize=(11.8, 12.6))
fig.subplots_adjust(hspace=0.26, wspace=0.08, top=0.935, bottom=0.045)

# A - pin-fin channel
ax = axs[0, 0]; setup(ax, "A  Pin-fin channel (cross-flow)", "single inlet → outlet; all flow passes pin gaps\n"
                      "→ critical passage = pin gap\n→ long path: higher Δp and streamwise ΔT")
yb = module(ax); fluid(ax, yb, yb - 3.0); pins(ax, yb)
ax.add_patch(Rectangle((0, yb - 3.3), 34, 0.3, fc=C_PLAST, ec="#333333", lw=0.6))
for yy in (yb - 0.8, yb - 1.8):
    arrow(ax, (-1.0, yy), (35.0, yy), C_SUP, lw=1.5)
ax.text(-0.8, yb - 4.0, "in", color=C_SUP, fontsize=10.5, weight="bold")
ax.text(32.0, yb - 4.0, "out", color=C_RET, fontsize=10.5, weight="bold")
crit(ax, 12.0, yb - 2.75, "gap ≥ 1 mm")

# B - jets on flat surface
ax = axs[0, 1]; setup(ax, "B  Jet impingement on flat surface", "one round jet per die (Osman-type manifold)\n"
                      "→ critical passage = nozzle diameter\n→ high h only near stagnation (NREL 2014: +3 %)")
yb = module(ax); fluid(ax, yb, yb - 2.6)
ax.add_patch(Rectangle((0, yb - 3.3), 34, 0.7, fc=C_PLAST, ec="#333333", lw=0.6))
for c in CENTERS:
    ax.add_patch(Rectangle((c - 0.6, yb - 3.3), 1.2, 0.7, fc=C_FLUID, ec="none"))
    arrow(ax, (c, yb - 3.6), (c, yb - 0.15), C_SUP, lw=1.7)
    arrow(ax, (c - 0.4, yb - 0.5), (c - 2.6, yb - 2.2), C_RET, lw=1.1)
    arrow(ax, (c + 0.4, yb - 0.5), (c + 2.6, yb - 2.2), C_RET, lw=1.1)
crit(ax, CENTERS[0] - 3.2, yb - 3.0, "d_jet ≥ 1 mm")
dim(ax, (32.6, yb - 2.6), (32.6, yb), "H", fs=10)

# C1 - jets on pins
ax = axs[1, 0]; setup(ax, "C1  Jets on pin fins (Osman 2024)", "round jet per die onto pins in DBC Cu\n"
                      "→ stagnation h + extended pin area\n→ validation case (Osman SS: 11.8 mm²K/W)")
yb = module(ax); fluid(ax, yb, yb - 2.6); pins(ax, yb, length=1.7)
ax.add_patch(Rectangle((0, yb - 3.3), 34, 0.7, fc=C_PLAST, ec="#333333", lw=0.6))
for c in CENTERS:
    ax.add_patch(Rectangle((c - 0.6, yb - 3.3), 1.2, 0.7, fc=C_FLUID, ec="none"))
    arrow(ax, (c, yb - 3.6), (c, yb - 1.8), C_SUP, lw=1.7)
    arrow(ax, (c + 1.0, yb - 2.0), (c + 3.0, yb - 2.4), C_RET, lw=1.1)
crit(ax, CENTERS[1], yb - 3.0, "d_jet & pin gap ≥ 1 mm")

# C2 - MMC-type slot manifold over pins
ax = axs[1, 1]; setup(ax, "C2  Slot manifold over pins (Lee & Kim)",
                      "alternating inlet/outlet slots in fluid bath\n"
                      "→ short U-paths through pins: low Δp, uniform T\n→ critical passages = slot width & pin gap")
yb = module(ax); fluid(ax, yb, yb - 2.6); pins(ax, yb, length=1.7)
ax.add_patch(Rectangle((0, yb - 3.3), 34, 0.7, fc=C_PLAST, ec="#333333", lw=0.6))
slots = [2.5 + 3.3 * i for i in range(10)]
for i, s in enumerate(slots):
    ax.add_patch(Rectangle((s - 0.55, yb - 3.3), 1.1, 0.7, fc=C_FLUID, ec="none"))
    if i % 2 == 0:
        arrow(ax, (s, yb - 3.6), (s, yb - 1.9), C_SUP, lw=1.4)
    else:
        arrow(ax, (s, yb - 1.9), (s, yb - 3.6), C_RET, lw=1.4)
for i in range(0, len(slots) - 1, 2):
    ax.annotate("", xy=(slots[i + 1] - 0.3, yb - 1.95), xytext=(slots[i] + 0.3, yb - 1.95),
                arrowprops=dict(arrowstyle="-|>", color="#555555", lw=0.9, connectionstyle="arc3,rad=-0.6",
                                mutation_scale=8))
crit(ax, 17.0, yb - 3.0, "slot & gap ≥ 1 mm")

# D - two-phase
ax = axs[2, 0]; setup(ax, "D  Two-phase flow boiling (separate fluid)",
                      "R245fa / R-1336mzz(Z) in dedicated boiling loop\n"
                      "→ latent heat: high h at low mass flow\n→ adds pressure vessel, CHF margin & condenser")
yb = module(ax); fluid(ax, yb, yb - 3.0); pins(ax, yb)
ax.add_patch(Rectangle((0, yb - 3.3), 34, 0.3, fc=C_PLAST, ec="#333333", lw=0.6))
import random
random.seed(3)
for _ in range(70):
    x = random.uniform(1, 33); yy = random.uniform(yb - 2.9, yb - 0.2)
    ax.add_patch(Circle((x, yy), random.uniform(0.12, 0.3) * (0.4 + x / 34), fc="white", ec="#5a8fc4", lw=0.6))
arrow(ax, (-1.0, yb - 2.75), (2.2, yb - 2.75), C_SUP, lw=1.5)
arrow(ax, (31.8, yb - 2.75), (35.0, yb - 2.75), C_RET, lw=1.5)
ax.text(-0.8, yb - 4.0, "liquid in", color=C_SUP, fontsize=9.8, weight="bold")
ax.text(26.2, yb - 4.0, "2-phase out", color=C_RET, fontsize=9.8, weight="bold")

# E - ceramic-free package
ax = axs[2, 1]; setup(ax, "E  Ceramic-free Cu package (Moreno)",
                      "dies on thick Cu spreader, no Si₃N₄ (~47 % of R_cond)\n"
                      "→ Cu is electrically live; dielectric fluid insulates\n→ PPS/PEEK housing; used under A+E, E2–E7, F")
yb = module(ax, ceramic=False); fluid(ax, yb, yb - 2.6); pins(ax, yb, length=1.7, w=0.5, pitch=1.2)
ax.add_patch(Rectangle((0, yb - 3.3), 34, 0.7, fc=C_PLAST, ec="#333333", lw=0.6))
for s in (5.0, 17.0, 29.0):
    ax.add_patch(Rectangle((s - 0.55, yb - 3.3), 1.1, 0.7, fc=C_FLUID, ec="none"))
    arrow(ax, (s, yb - 3.6), (s, yb - 1.8), C_SUP, lw=1.5)
ax.text(17, yb + 0.8, "thick Cu spreader (electrically live)", ha="center", va="center", fontsize=9.5, color="white", weight="bold")
crit(ax, 17.0, yb - 3.0, "Moreno gap 0.43 mm → needs filter")

# E2-E7 - hybrid subcooled boiling on E
ax = axs[3, 0]; setup(ax, "E2–E7  Hybrid subcooled boiling on E",
                      "subcooled R-1336mzz(Z) jets from 1 mm slots\n"
                      "→ bulk stays liquid; bubbles collapse (Sung)\n→ E7: 6 mm Cu, 4 mm pins; needs 24 °C chiller")
yb = module(ax, ceramic=False, cu=2.4); fluid(ax, yb, yb - 2.0); pins(ax, yb, length=1.3, w=0.9, pitch=2.0)
ax.add_patch(Rectangle((0, yb - 2.7), 34, 0.7, fc=C_PLAST, ec="#333333", lw=0.6))
for c in CENTERS:
    ax.add_patch(Rectangle((c - 0.55, yb - 2.7), 1.1, 0.7, fc=C_FLUID, ec="none"))
    arrow(ax, (c, yb - 3.0), (c, yb - 0.3), C_SUP, lw=1.7)
    for dx_ in (-1.4, 1.4):
        ax.add_patch(Circle((c + dx_, yb - 0.25), 0.16, fc="white", ec="#5a8fc4", lw=0.6))
for s_ in (0.6, 33.4):
    arrow(ax, (s_, yb - 1.4), (s_, yb - 3.0), C_RET, lw=1.3)
ax.text(17, yb + 1.2, "6 mm Cu spreader (live)", ha="center", va="center", fontsize=9.5, color="white", weight="bold")
crit(ax, CENTERS[1], yb - 2.35, "slot 1 mm over dies")

# F - gyroid TPMS lattice
ax = axs[3, 1]; setup(ax, "F  Gyroid TPMS lattice, AM Cu (Kemerli 2025)",
                      "flow through graded TPMS lattice on package E\n"
                      "→ high area & mixing; graded porosity 0.5 → 0.8\n→ F-1 cell 1.6 mm (0.65 mm ✗); F-2 2.5 mm (1.02 mm ✓)")
yb = module(ax, ceramic=False)
import numpy as _np
_xs = _np.linspace(0, 34, 900); _zs = _np.linspace(0, 4.0, 160)
_X, _Z = _np.meshgrid(_xs, _zs)
_k = 2 * _np.pi / 1.6
_f = _np.sin(_k * _X) * _np.cos(0.7) + _np.sin(0.7) * _np.cos(_k * _Z) + _np.sin(_k * _Z) * _np.cos(_k * _X)
_phi = 0.5 + 0.3 * _Z / 4.0
_c = _np.interp(_phi, [0.5, 0.65, 0.8], [0.0, 0.462, 0.913])
_solid = (_f > _c).astype(float)
fluid(ax, yb, yb - 2.6)
ax.imshow(_np.ma.masked_where(_solid < 0.5, _solid), extent=(0, 34, yb, yb - 2.6), origin="upper",
          cmap=matplotlib.colors.ListedColormap([C_CU]), aspect="auto", zorder=2, interpolation="nearest")
ax.add_patch(Rectangle((0, yb - 2.9), 34, 0.3, fc=C_PLAST, ec="#333333", lw=0.6))
for yy in (yb - 0.9, yb - 1.9):
    arrow(ax, (-1.0, yy), (35.0, yy), C_SUP, lw=1.4)
ax.text(17, yb - 3.45, "porosity 0.5 at base → 0.8 at cover", ha="center", fontsize=9.2, color="#333333")

fig.suptitle("Inverter cooling candidates: cross-section through one die column (3 dies)",
             fontsize=14.5, weight="bold", y=0.975)
fig.text(0.5, 0.012, "Schematic, not to scale. Blue = supply, orange = return, red = heat input. "
         "Red tags mark flow-critical passages subject to the ≥ 1 mm particle rule.",
         ha="center", fontsize=10.0, color="#444444")
for ext in ("png", "svg"):
    fig.savefig(os.path.join(OUT, f"fig2_candidates.{ext}"), dpi=200, bbox_inches="tight")
plt.close(fig)
print("wrote figs/phase1/inverter_deprecated/fig1_basis.(png|svg), figs/phase1/inverter_deprecated/fig2_candidates.(png|svg)")


# =====================================================================================
# FIGURE 6 - selected design: A (pin-fin channel) + ceramic-free 3 mm Cu spreaders
# =====================================================================================
fig, (ax, bx) = plt.subplots(1, 2, figsize=(15, 5.6), gridspec_kw=dict(width_ratios=[1.25, 1], wspace=0.12))
# (a) section along the flow (x), through one die row
ax.set_title("(a) Section along the flow (x), one die row: not to scale vertically", loc="left", weight="bold")
ax.set_xlim(-11, 48); ax.set_ylim(-4.2, 9.6); ax.axis("off")
zb = 0.0                                  # pin tips / housing floor
Hf, ts = 3.0, 1.5                         # drawn heights (6 mm pins, 3 mm spreader -> scaled 0.5)
ax.add_patch(Rectangle((-4, zb - 0.6), 38, 0.6, fc=C_PLAST, ec="#333333", lw=0.8))          # housing floor
ax.add_patch(Rectangle((-4, zb), 4, Hf + ts + 1.2, fc=C_PLAST, ec="#333333", lw=0.8))       # inlet header wall
ax.add_patch(Rectangle((30, zb), 4, Hf + ts + 1.2, fc=C_PLAST, ec="#333333", lw=0.8))       # outlet header wall
ax.add_patch(Rectangle((0, zb), 30, Hf, fc=C_FLUID, ec="none"))
for x0, x1 in ((0, 14), (16, 30)):                                                          # split spreaders
    ax.add_patch(Rectangle((x0, zb + Hf), x1 - x0, ts, fc=C_CU, ec="#333333", lw=0.8))
    x = x0 + 0.4
    while x + 0.4 <= x1 - 0.2:
        ax.add_patch(Rectangle((x, zb), 0.42, Hf, fc=C_CU, ec="#333333", lw=0.4))
        x += 1.0
ax.add_patch(Rectangle((14, zb + Hf), 2, ts, fc=C_PLAST, ec="#333333", lw=0.8))
ax.text(15, zb + Hf + ts / 2, "PPS", ha="center", va="center", fontsize=7, rotation=90)
ax.text(15, zb + Hf + ts + 0.35, "2 mm insulating gap", ha="center", fontsize=7.2)
for x0 in (4.5, 20.5):
    ax.add_patch(Rectangle((x0, zb + Hf + ts), 5, 0.15, fc=C_SINT, ec="none"))
    ax.add_patch(Rectangle((x0, zb + Hf + ts + 0.15), 5, 0.55, fc=C_DIE, ec="black", lw=0.6))
    ax.annotate("", xy=(x0 + 2.5, zb + Hf + ts + 0.75), xytext=(x0 + 2.5, zb + Hf + ts + 2.0),
                arrowprops=dict(arrowstyle="-|>", color=C_HEAT, lw=1.5, mutation_scale=10))
    ax.text(x0 + 2.5, zb + Hf + ts + 2.2, "113 W", color=C_HEAT, ha="center", fontsize=8)
ax.text(7, zb + Hf + ts + 3.3, "high-side SiC die", ha="center", fontsize=8)
ax.text(23, zb + Hf + ts + 3.3, "low-side SiC die", ha="center", fontsize=8)
for yy in (zb + 0.9, zb + 2.1):
    arrow(ax, (0.3, yy), (29.7, yy), C_SUP, lw=1.4)
arrow(ax, (-10.5, zb + 1.5), (-4.3, zb + 1.5), C_SUP, lw=1.8)
arrow(ax, (34.2, zb + 1.5), (40.5, zb + 1.5), C_RET, lw=1.8)
ax.text(-10.8, zb + 2.0, "AC-110\n65 °C\n1.11 L/min\nper lane", fontsize=7.2, color=C_SUP, va="bottom")
ax.text(34.8, zb + 1.1, "out\n+3.3 K/lane", fontsize=7.5, color=C_RET, va="top", ha="left")
dim(ax, (42.5, zb + Hf + 0.02), (42.5, zb + Hf + ts), "", fs=7.5)
ax.text(43.1, zb + Hf + ts / 2, "t_s = 3 mm", fontsize=7.5, va="center")
dim(ax, (42.5, zb - 0.0), (42.5, zb + Hf - 0.02), "", fs=7.5)
ax.text(43.1, zb + Hf / 2, "H_f = 6 mm", fontsize=7.5, va="center")
dim(ax, (0, -1.4), (30, -1.4), "flow length 30 mm (2 dies in series), N_L ≈ 20 rows")
ax.text(-10.5, -3.9, "Cu spreaders are electrically live (high-/low-side potentials); the oil and the PPS housing insulate. "
        "Dies Ag-sintered directly on the spreader (no Si₃N₄).", fontsize=7.6, color="#333333")

# (b) top view of the pin array (one lane = one die row), to scale
bx.set_title("(b) Pin array, top view (to scale, mm)", loc="left", weight="bold")
d_, ST_, SL_ = 0.75, 1.75, 1.75 * 3 ** 0.5 / 2
bx.set_xlim(-1, 14.2); bx.set_ylim(-2.0, 6.6); bx.set_aspect("equal"); bx.axis("off")
bx.add_patch(Rectangle((0, 0), 11.5, 5.25, fc=C_FLUID, ec="#555555", lw=0.8))
for i in range(int(11.5 / SL_) + 1):
    x = 0.6 + i * SL_
    for j in range(5):
        y = j * ST_ + (0 if i % 2 == 0 else ST_ / 2)
        if 0 <= y - d_ / 2 and y + d_ / 2 <= 5.25 and x + d_ / 2 <= 11.5:
            bx.add_patch(Circle((x, y), d_ / 2, fc=C_CU, ec="#333333", lw=0.5))
arrow(bx, (-0.9, 5.9), (3.0, 5.9), C_SUP, lw=1.6)
bx.text(3.2, 5.9, "flow", color=C_SUP, va="center", fontsize=8)
x0 = 0.6 + 2 * SL_
dim(bx, (12.0, ST_), (12.0, 2 * ST_), "", fs=7.5)
bx.text(12.25, 1.5 * ST_, "S_T = 1.75", fontsize=7.5, va="center")
dim(bx, (0.6, -0.55), (0.6 + SL_, -0.55), "", fs=7.5)
bx.text(0.6 + SL_ / 2, -1.0, "S_L = 1.52", fontsize=7.5, ha="center", va="center")
bx.text(6.2, -1.75, "d = 0.75 mm pins, staggered equilateral; clear gaps 1.0 mm (= DOE 1 mm particle rule)",
        ha="center", fontsize=7.6)
fig.suptitle("Fig. 6  Selected design: A pin-fin channel on ceramic-free split Cu spreaders (per module: 3 lanes × 2 dies)",
             fontsize=12, weight="bold", y=0.99)
for ext in ("png", "svg"):
    fig.savefig(os.path.join(OUT, f"fig6_selected_design.{ext}"), dpi=200, bbox_inches="tight")
plt.close(fig)
print("wrote figs/phase1/inverter_deprecated/fig6_selected_design.(png|svg)")
