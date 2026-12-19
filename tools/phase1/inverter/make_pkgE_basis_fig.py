"""Basis figure of OUR selected package (user 11-25: replaces the Phase 1 Osman/DBC figure fig1_basis in the appendices):
ceramic-free Cu package E with the jet-fed gyroid jetc (D59) -> figs/phase1/inverter/fig24_pkgE_basis.(png|svg).
Same four panels as fig1_basis (tools/phase1/inverter_deprecated/make_figs.py): (a) inverter loop boundary and limits, (b) module top view,
(c) stack cross-section, (d) per-die resistance chain.
Numbers: calc/phase1/inverter_deprecated/stack.py (die, sinter, Cu spreader 3 mm, 45 deg spreading model), results/phase1/inverter/cfd_module.json
(mod_jetc_q3.33_c24 = design point of D59: fine mesh, 3.33 L/min per module, 65 C inlet), die + sinter added 1-D as in
calc/phase1/inverter/cfd_module_post.py (T_j = T_Cu,max + 3.63 K). Limits: DOE (steps.md D8/D50), turbo D60.
Usage: .venv/bin/python tools/phase1/inverter/make_pkgE_basis_fig.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Rectangle, FancyBboxPatch  # noqa: E402

ROOT = projpaths.ROOT
sys.path.insert(0, os.path.join(ROOT, "calc"))
import stack  # noqa: E402

OUT = os.path.join(ROOT, "figs", "phase1", "inverter")
C_CU, C_DIE, C_SINT, C_FLUID, C_LAT = "#c87533", "#2f2f2f", "#a9a9a9", "#dcecfb", "#d9a066"
C_SUP, C_RET, C_HEAT = "#1f6fb4", "#e8790c", "#c62828"
plt.rcParams.update({"font.size": 9, "font.family": "DejaVu Sans"})

RUN = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter", "cfd_module.json")))["runs"]["mod_jetc_q3.33_c24"]
Q_DIE, A_DIE, T_IN = 113.0, 25.0, 65.0                     # W, mm^2, C
R_DIE = 0.18e-3 / 300 * 1e6                                # mm^2K/W, 1-D (2.71 K at 113 W)
R_SINT = 0.05e-3 / 247 * 1e6                               # mm^2K/W, 1-D (0.91 K)
R_CFD = RUN["R_max_mm2KW"]                                 # hottest Cu under a die -> inlet (Cu + lattice + coolant)
R_TOT = R_DIE + R_SINT + R_CFD
TJ = T_IN + Q_DIE * R_TOT / A_DIE
R_CU45 = dict(stack.stack_resistance(stack.ceramic_free_stack(3e-3))[0])["Cu spreader"]
R_DBC = sum(r for _, r in stack.stack_resistance(stack.DBC_STACK)[0])
R_E45 = sum(r for _, r in stack.stack_resistance(stack.ceramic_free_stack(3e-3))[0])


def box(ax, x, y, w, h, text, fc="#ffffff", ec="#333333", fs=9, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.8", fc=fc, ec=ec, lw=1.2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, weight="bold" if bold else "normal")


def arrow(ax, p0, p1, color, lw=1.8):
    ax.annotate("", xy=p1, xytext=p0, arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, mutation_scale=12,
                                                       shrinkA=0, shrinkB=0))


def dim(ax, p0, p1, text, off=(0, 0), fs=8, rot=0):
    ax.annotate("", xy=p1, xytext=p0, arrowprops=dict(arrowstyle="<->", color="#333333", lw=0.9, shrinkA=0, shrinkB=0))
    ax.text((p0[0] + p1[0]) / 2 + off[0], (p0[1] + p1[1]) / 2 + off[1], text, ha="center", va="center",
            fontsize=fs, rotation=rot, bbox=dict(fc="white", ec="none", pad=0.5))


fig = plt.figure(figsize=(15, 10.5))
gs = fig.add_gridspec(2, 3, height_ratios=[1.0, 1.2], width_ratios=[0.9, 1.2, 1.05], hspace=0.12, wspace=0.12)

# ---- (a) inverter boundary in the integrated loop --------------------------------------
ax = fig.add_subplot(gs[0, :])
ax.set_xlim(0, 112); ax.set_ylim(-14, 33); ax.axis("off")
ax.set_title("(a) Inverter in the integrated AC-110 loop: boundary and design limits", loc="left", weight="bold")
box(ax, 2, 10, 12, 9, "Drive pump\n(from battery\nimmersion)", fc="#f3f3f3", fs=8.5)
box(ax, 24, 1, 9, 27, "Supply\nmanifold\n(concept)", fc="#eef5fc")
for i, ph in enumerate(("U", "V", "W")):
    y = 21 - 9.5 * i
    box(ax, 44, y, 22, 7, f"Module {ph}: jetc gyroid on Cu (E)\n6 SiC dies × 113 W = 678 W", fc="#fff7ef", fs=8.5)
    arrow(ax, (33, y + 3.5), (44, y + 3.5), C_SUP)
    arrow(ax, (66, y + 3.5), (77, y + 3.5), C_RET)
ax.text(55, 30.0, "heat in: Q = 3 × 678 W = 2.04 kW", color=C_HEAT, ha="center", fontsize=9, weight="bold")
ax.text(38.5, 30.0, "3.33 L/min each", color=C_SUP, ha="center", fontsize=8)
box(ax, 77, 1, 9, 27, "Return\nmanifold\n(concept)", fc="#fdf1e6")
box(ax, 95, 7.5, 16, 14, "Rest of the loop:\nV1 split → motor (+ P2 boost)\n→ radiator | chiller\n→ merge → battery", fc="#f3f3f3", fs=7.6)
arrow(ax, (14, 14.5), (24, 14.5), C_SUP)
arrow(ax, (86, 14.5), (95, 14.5), C_RET)
ax.plot([103.0, 103.0, 8, 8], [7.5, -2.5, -2.5, 10], color=C_SUP, lw=1.8)
arrow(ax, (8, 6), (8, 10), C_SUP)
ax.text(55, -1.4, "one shared dielectric loop; inverter modules in parallel → equal inlet T", color=C_SUP,
        ha="center", fontsize=8.2)
spec = ("Fluid: AmpCool AC-110 (single-phase dielectric oil)    CFD reference T_in = 65 °C\n"
        f"Total flow 10 L/min (DOE cap) → 3.33 L/min per module   Δp_core = {RUN['dp_kPa']:.2f} kPa (+ 3.8 kPa manifold reserve)   passages ≥ 1 mm\n"
        "Reference 100 kW peak (η = 98 %) → 2.04 kW → 113 W per die (453 W/cm²); actual SiC loop loss computed per case")
ax.text(56, -13.6, spec, ha="center", va="bottom", fontsize=8.4, family="DejaVu Sans Mono",
        bbox=dict(fc="#fafafa", ec="#999999", boxstyle="round,pad=0.4"))

# ---- (b) module top view ---------------------------------------------------------------
ax = fig.add_subplot(gs[1, 0])
ax.set_title("(b) Module top view (package E, jetc cover)", loc="left", weight="bold")
ax.set_xlim(-6, 37); ax.set_ylim(-9, 40); ax.set_aspect("equal"); ax.axis("off")
ax.add_patch(Rectangle((0, 0), 30, 34, fc=C_CU, ec="#555555", lw=1, alpha=0.55))
xs, ys = (4.5, 20.5), (6.96, 14.5, 22.04)
for x in xs:
    for y in ys:
        ax.add_patch(Rectangle((x, y), 5, 5, fc=C_DIE, ec="black"))
        ax.add_patch(Rectangle((x + 2, y), 1, 5, fc=C_SUP, ec="none", alpha=0.9))
for (s0, s1) in ((0, 0.5), (14.5, 15.5), (29.5, 30)):
    ax.add_patch(Rectangle((s0, 0), s1 - s0, 34, fc=C_HEAT, ec="none"))
dim(ax, (0, -2.5), (30, -2.5), "30 mm")
dim(ax, (-3, 0), (-3, 34), "34 mm", rot=90)
dim(ax, (9.5, 30), (20.5, 30), "11 mm")
dim(ax, (27.5, 11.96), (27.5, 14.5), "2.54", off=(2.6, 0), fs=7)
dim(ax, (4.5, 28.2), (9.5, 28.2), "5", fs=7)
ax.text(7, 35.6, "high-side\n3 MOSFETs ∥", ha="center", fontsize=7.5)
ax.text(23, 35.6, "low-side\n3 MOSFETs ∥", ha="center", fontsize=7.5)
ax.text(15, -4.6, "blue = 1 × 5 mm inlet slot under each die (jet);\nred = outlet strips (middle, ends)", va="top",
        ha="center", fontsize=7, color="#444444")

# ---- (c) stack cross-section -----------------------------------------------------------
ax = fig.add_subplot(gs[1, 1])
ax.set_title("(c) Stack cross-section (not to scale)", loc="left", weight="bold")
ax.set_xlim(0, 33); ax.set_ylim(-5.0, 10.2); ax.axis("off")
layers = [("SiC die", "0.18", "300*", C_DIE, 6.0, 5, 0.8),
          ("Ag sinter", "0.05", "247", C_SINT, 6.0, 5, 0.3),
          ("Cu spreader", "3.00", "383.5", C_CU, 0.5, 16, 3.0)]
ytop = 8.5
ax.text(17.3, 9.5, "layer         t [mm]   k [W/mK]", fontsize=7.4, family="DejaVu Sans Mono", color="#444444")
for name, t, ktxt, col, x0, w, hv in layers:
    y0 = ytop - hv
    ax.add_patch(Rectangle((x0, y0), w, hv, fc=col, ec="#333333", lw=0.8))
    ax.text(17.3, y0 + hv / 2, f"{name:<13s}{t:>6s}   {ktxt:>6s}", va="center", fontsize=7.4, family="DejaVu Sans Mono")
    ytop = y0
y_cu = ytop                                                   # lattice root
H_DRAW = 3.2                                                  # drawn lattice height (4 mm real)
xx = np.linspace(0.5, 16.5, 500)
zz = np.linspace(y_cu - H_DRAW, y_cu, 140)
XX, ZZ = np.meshgrid(xx, zz)
k2 = 2 * np.pi / 2.0                                          # drawn cell 2 units (a = 2.5 mm real)
f = np.sin(k2 * XX) + np.sin(k2 * ZZ) * np.cos(k2 * XX)
phi = 0.5 + 0.3 * (y_cu - ZZ) / H_DRAW
solid = f > np.quantile(f, 0.5) + 0.9 * (phi - 0.5) * 2       # rough graded look (schematic)
solid &= ~((np.abs(XX - 8.5) < 0.45) & (ZZ < y_cu - 0.8))     # cleared jet column under the slot
img = np.where(solid[..., None], np.array(matplotlib.colors.to_rgba(C_LAT)), np.array(matplotlib.colors.to_rgba(C_FLUID)))
ax.imshow(img, extent=(0.5, 16.5, y_cu - H_DRAW, y_cu), origin="lower", aspect="auto", zorder=1)
ax.add_patch(Rectangle((0.5, y_cu - H_DRAW), 16, H_DRAW, fill=False, ec="#333333", lw=0.8, zorder=2))
ax.add_patch(Rectangle((0.5, y_cu - H_DRAW - 0.5), 7.55, 0.5, fc="#555555", ec="k", lw=0.6, zorder=2))
ax.add_patch(Rectangle((8.95, y_cu - H_DRAW - 0.5), 7.55, 0.5, fc="#555555", ec="k", lw=0.6, zorder=2))
arrow(ax, (8.5, y_cu - H_DRAW - 2.0), (8.5, y_cu - 0.9), C_SUP, lw=2)
for d in (-1, 1):
    ax.annotate("", (8.5 + d * 5, y_cu - 2.0), (8.5 + d * 0.6, y_cu - 1.0),
                arrowprops=dict(arrowstyle="-|>", color=C_SUP, lw=1.1, connectionstyle=f"arc3,rad={0.25 * d}"), zorder=3)
ax.text(8.5, y_cu - H_DRAW - 2.4, "AC-110 jet through the 1 mm slot", ha="center", va="top", fontsize=7.4, color=C_SUP)
ax.text(17.3, y_cu - H_DRAW / 2, "F-2 gyroid, AM Cu, 4.0 mm\na = 2.5 mm, φ 0.5 → 0.8\n(cleared column under the slot)",
        fontsize=7.4, va="center")
ax.text(17.3, y_cu - H_DRAW - 0.25, "cover with slot / outlet strips", fontsize=7.4, va="center")
ax.plot([6.0, 6.0 - 3.0], [7.4, y_cu], ls="--", color=C_HEAT, lw=1)
ax.plot([11.0, 11.0 + 3.0], [7.4, y_cu], ls="--", color=C_HEAT, lw=1)
ax.text(2.6, 7.9, "45° spreading\n(model)", color=C_HEAT, fontsize=7.2, ha="center")
arrow(ax, (8.5, 10.0), (8.5, 8.0), C_HEAT, lw=2)
ax.text(8.9, 9.6, "Q_die = 113 W", color=C_HEAT, fontsize=8, va="center")
ax.text(17.3, -4.9, "No Si₃N₄: the Cu spreader is at switch potential;\nthe dielectric coolant insulates (package E).\n"
        "* assumed SiC k (T-dependent)", fontsize=7.0, color="#555555", va="bottom")

# ---- (d) resistance chain ----------------------------------------------------------------
ax = fig.add_subplot(gs[1, 2])
ax.set_title("(d) Thermal resistance chain, per die", loc="left", weight="bold")
ax.set_xlim(0, 10); ax.set_ylim(-0.5, 13); ax.axis("off")
items = [("R_die", R_DIE, "k"), ("R_sinter", R_SINT, "k"), ("R_Cu+gyroid+coolant (CFD)", R_CFD, C_SUP)]
y = 12.2
ax.text(1.0, y + 0.45, "T_j", weight="bold", ha="center")
for n, v, col in items:
    y1 = y - 2.2
    ax.plot([1.0, 1.0], [y, y - 0.6], color="k", lw=1)
    zx = [1.0, 0.75, 1.25, 0.75, 1.25, 0.75, 1.0]
    zy = [y - 0.6 - j * 0.16 for j in range(7)]
    ax.plot(zx, zy, color=col, lw=1.4)
    ax.plot([1.0, 1.0], [zy[-1], y1], color="k", lw=1)
    ax.text(1.6, y - 1.1, f"{n} = {v:.2f}", va="center", fontsize=8.5, color=col, weight="normal" if col == "k" else "bold")
    ax.add_patch(Rectangle((6.0, y - 1.75), v * 0.17, 0.4, fc=col if col != "k" else "#888888", ec="none"))
    ax.text(6.0 + v * 0.17 + 0.1, y - 1.55, f"{100 * v / R_TOT:.0f}%", va="center", fontsize=7.5)
    y = y1
ax.text(1.0, y - 0.35, f"T_in ({T_IN:.0f} °C)", weight="bold", ha="center")
ax.text(6.0, 12.5, "R'' [mm²K/W]", fontsize=7.5, color="#444444")
note = (f"R''_j-f = {R_TOT:.2f} → T_j = {T_IN:.0f} + 113·{R_TOT:.2f}/25 = {TJ:.1f} °C\n"
        f"(CFD jetc, fine mesh c24, 3.33 L/min/module, 65 °C)\n"
        f"Die + sinter 1-D (+3.6 K). CFD term = hottest Cu under a\n"
        f"die − T_in; of it, Cu 3 mm ≈ {R_CU45:.1f} by the 45° model,\n"
        f"so gyroid + coolant ≈ {R_CFD - R_CU45:.0f} (estimate).\n"
        f"Conduction: Osman DBC {R_DBC:.2f} → package E {R_E45:.2f} (45° model)\n"
        f"Units: mm²K/W per die area (25 mm²), = A_die·R_th")
ax.text(0.1, -0.4, note, fontsize=7.6, va="bottom", bbox=dict(fc="#fafafa", ec="#999999", boxstyle="round,pad=0.35"))

fig.suptitle("Selected inverter package: ceramic-free Cu package E with the jet-fed gyroid (jetc), integrated AC-110 loop",
             fontsize=12, weight="bold", y=0.93)
fig.text(0.01, 0.005, "Sources: U.S. DRIVE EETT Roadmap App. A (2017/2024); 45° conduction spreading model; module CFD (fine mesh c24); "
         "AmpCool AC-1XX TDS.",
         fontsize=7.4, color="#555555")
for ext in ("png", "svg"):
    fig.savefig(os.path.join(OUT, f"fig24_pkgE_basis.{ext}"), dpi=200, bbox_inches="tight")
print(f"wrote figs/phase1/inverter/fig24_pkgE_basis.(png|svg)  R''_j-f {R_TOT:.2f}, T_j {TJ:.1f} C")
