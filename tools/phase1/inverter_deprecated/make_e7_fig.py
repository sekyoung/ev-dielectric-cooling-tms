"""Figure of design E7 (best two-phase option, the team's current lead), same style as fig6_selected_design.

(a) section along x through the middle die row (vertical not to scale): 6 mm ceramic-free Cu spreaders (split, PPS gap),
    4 mm pins d = 2 mm (rows at x = 7 -/+ (2.5 + k S_L) per 15 mm cell, pin-free impingement strip under each slot, as
    tools/phase1/inverter_deprecated/cfd_case_E3.py), 1 mm inlet slots in the manifold floor under each die (x = 7, 23 mm), outlet slots at x = 0, 15, 30.
(b) top view of the module to scale: dies, slot segments only over the dies (E3 layout), outlet slots, pins.
Numbers from results/phase1/inverter_deprecated/e5_height.json (H 4 mm, t_s 6 mm, 40 K), final_matrix.json, cfd_E3.json and calc/phase1/inverter_deprecated/e2_hybrid_chf.py.
Writes figs/phase1/inverter_deprecated/fig13_e7_design.png/.svg. Run: .venv/bin/python tools/phase1/inverter_deprecated/make_e7_fig.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle

ROOT = projpaths.ROOT
sys.path.insert(0, os.path.join(ROOT, "calc"))
import e2_hybrid_chf as E  # noqa: E402

J = lambda n: json.load(open(projpaths.res(n + ".json")))
e5, fm = J("e5_height"), J("final_matrix")
c7 = [c for c in e5["cases"] if abs(c["H"] - 4e-3) < 1e-9 and c["t_s"] == 6.0][0]
r7 = [x for x in c7["rows"] if x["dT_sub"] == 40][0]
o7 = [o for o in fm["options"] if o["key"] == "E7"][0]
Qv = 10 / 3 / 60000
T_in = r7["T_in"]
T_out = T_in + E.Q_MOD / (Qv * E.rf * E.cp)
T_SAT = T_in + 40.0
C_CU, C_DIE, C_SINT, C_FLUID, C_PLAST = "#c87533", "#2f2f2f", "#a9a9a9", "#dcecfb", "#bfbfbf"
C_SUP, C_RET, C_HEAT = "#1f6fb4", "#e8790c", "#c62828"
plt.rcParams.update({"font.family": "DejaVu Sans"})


def arrow(ax, p0, p1, color, lw=1.8, ms=12):
    ax.annotate("", xy=p1, xytext=p0, arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, mutation_scale=ms,
                                                       shrinkA=0, shrinkB=0))


def dim(ax, p0, p1, text="", fs=7.5):
    ax.annotate("", xy=p1, xytext=p0, arrowprops=dict(arrowstyle="<->", color="#333333", lw=0.9, shrinkA=0, shrinkB=0))
    if text:
        ax.text((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, text, ha="center", va="center", fontsize=fs, color="#333333",
                bbox=dict(fc="white", ec="none", pad=0.5))


SL = 3.0 * 3 ** 0.5 / 2
ROWS = []
for xc in (7.0, 23.0):                      # pin rows per 15 mm cell (cfd_case_E3.py), pin edge >= 0.3 mm from an outlet
    k = 0
    while True:
        xl, xr = xc - (2.5 + k * SL), xc + (2.5 + k * SL)
        ok = [x for x in (xl, xr) if (xc - 7.5) + 1.3 <= x <= (xc + 7.5) - 1.3]
        if not ok:
            break
        ROWS += [(x, k % 2) for x in ok]
        k += 1
SLOTS_IN = (7.0, 23.0)
SLOTS_OUT = (0.0, 15.0, 30.0)
DIES_Y = ((6.96, 11.96), (14.5, 19.5), (22.04, 27.04))

fig, (ax, bx) = plt.subplots(1, 2, figsize=(15, 5.8), gridspec_kw=dict(width_ratios=[1.3, 1], wspace=0.10))
# (a) section
ax.set_title("(a) Section along x through the middle die row: not to scale vertically", loc="left", weight="bold")
ax.set_xlim(-3, 47); ax.set_ylim(-6.6, 10.2); ax.axis("off")
zb, Hf, ts = 0.0, 2.0, 3.0                                     # drawn: 4 mm pins, 6 mm spreader (scale 0.5)
ax.add_patch(Rectangle((-1.5, zb - 0.7), 33, 0.7, fc=C_PLAST, ec="#333333", lw=0.8))          # manifold floor
ax.add_patch(Rectangle((-1.5, zb), 1.5, Hf + ts + 0.8, fc=C_PLAST, ec="#333333", lw=0.8))
ax.add_patch(Rectangle((30, zb), 1.5, Hf + ts + 0.8, fc=C_PLAST, ec="#333333", lw=0.8))
ax.add_patch(Rectangle((0, zb), 30, Hf, fc=C_FLUID, ec="none"))
for x in SLOTS_IN + SLOTS_OUT:                                                               # slots in the floor
    x0, x1 = max(x - 0.5, 0.0), min(x + 0.5, 30.0)
    ax.add_patch(Rectangle((x0, zb - 0.7), x1 - x0, 0.7, fc=C_FLUID, ec="none"))
for x0, x1 in ((0, 14), (16, 30)):
    ax.add_patch(Rectangle((x0, zb + Hf), x1 - x0, ts, fc=C_CU, ec="#333333", lw=0.8))
for x, alt in ROWS:
    ax.add_patch(Rectangle((x - 1.0, zb), 2.0, Hf, fc=C_CU if alt == 0 else "#dda57a", ec="#333333", lw=0.4))
ax.add_patch(Rectangle((14, zb + Hf), 2, ts, fc=C_PLAST, ec="#333333", lw=0.8))
ax.text(15, zb + Hf + ts / 2, "PPS", ha="center", va="center", fontsize=7, rotation=90)
for x0 in (4.5, 20.5):
    ax.add_patch(Rectangle((x0, zb + Hf + ts), 5, 0.15, fc=C_SINT, ec="none"))
    ax.add_patch(Rectangle((x0, zb + Hf + ts + 0.15), 5, 0.55, fc=C_DIE, ec="black", lw=0.6))
    arrow(ax, (x0 + 2.5, zb + Hf + ts + 2.0), (x0 + 2.5, zb + Hf + ts + 0.75), C_HEAT, lw=1.5, ms=10)
    ax.text(x0 + 2.5, zb + Hf + ts + 2.2, "113 W", color=C_HEAT, ha="center", fontsize=8)
ax.text(7, zb + Hf + ts + 3.2, "high-side SiC die", ha="center", fontsize=8)
ax.text(23, zb + Hf + ts + 3.2, "low-side SiC die", ha="center", fontsize=8)
for xs in SLOTS_IN:                                                                          # jets and channel flow
    arrow(ax, (xs, zb - 2.6), (xs, zb + Hf - 0.25), C_SUP, lw=2.0)
    arrow(ax, (xs - 0.3, zb + Hf - 0.45), (xs - 5.6, zb + Hf - 0.45), C_SUP, lw=1.2, ms=9)
    arrow(ax, (xs + 0.3, zb + Hf - 0.45), (xs + 5.6, zb + Hf - 0.45), C_SUP, lw=1.2, ms=9)
    for dx in (-1.2, -0.4, 0.5, 1.3, -2.3, 2.4):                                             # bubbles at the hot base
        ax.add_patch(Circle((xs + dx, zb + Hf - 0.18 - 0.08 * abs(dx)), 0.17, fc="white", ec=C_SUP, lw=0.6))
for xo in SLOTS_OUT:
    arrow(ax, (xo, zb + 0.4), (xo, zb - 2.6), C_RET, lw=1.8)
ax.text(15, zb - 3.5, f"in: R-1336mzz(Z) liquid {T_in:.1f} °C ({T_SAT - T_in:.0f} K subcooled), 2.74 bar, 3.33 L/min/module;"
        f" slot jets {e5['U_slot']:.2f} m/s", ha="center", fontsize=7.4, color=C_SUP)
ax.text(31.8, zb - 2.2, f"out {T_out:.1f} °C\n(still {T_SAT - T_out:.0f} K subcooled)", fontsize=7.4, color=C_RET,
        va="center")
dim(ax, (40.5, zb + Hf + 0.02), (40.5, zb + Hf + ts))
ax.text(41.1, zb + Hf + ts / 2, "t_s = 6 mm Cu", fontsize=7.5, va="center")
dim(ax, (40.5, zb), (40.5, zb + Hf - 0.02))
ax.text(41.1, zb + Hf / 2, "H_f = 4 mm", fontsize=7.5, va="center")
ax.text(-2.8, -5.6, "Bubbles grow at the hot base and collapse in the subcooled bulk: every hot spot gets fresh liquid (x = 0).\n"
        "Cu spreaders are electrically live (no Si₃N₄); the refrigerant and the PPS manifold insulate (assumed, untested).",
        fontsize=7.4, color="#333333", va="center")

# (b) top view, to scale
bx.set_title("(b) Module, top view (to scale, mm)", loc="left", weight="bold")
bx.set_xlim(-2, 37); bx.set_ylim(-4.5, 37.5); bx.set_aspect("equal"); bx.axis("off")
bx.add_patch(Rectangle((0, 0), 30, 34, fc=C_FLUID, ec="#555555", lw=0.8))
for x, alt in ROWS:                                                                          # pins (d 2, S_T 3, staggered)
    y = 1.0 + 1.0 + (1.5 if alt else 0.0)
    while y + 1.0 <= 34 - 1.0:
        bx.add_patch(Circle((x, y), 1.0, fc=C_CU, ec="#555555", lw=0.4, alpha=0.75))
        y += 3.0
for xo in SLOTS_OUT:
    x0, x1 = max(xo - 0.5, 0.0), min(xo + 0.5, 30.0)
    bx.add_patch(Rectangle((x0, 0), x1 - x0, 34, fc=C_RET, ec="none", alpha=0.85))
for xd in (4.5, 20.5):
    for y0, y1 in DIES_Y:
        bx.add_patch(Rectangle((xd, y0), 5, y1 - y0, fc="none", ec=C_DIE, lw=1.4, ls=(0, (3, 1.5))))
        bx.add_patch(Rectangle((xd + 2.0, y0), 1.0, y1 - y0, fc=C_SUP, ec="none"))
        arrow(bx, (xd + 2.5, (y0 + y1) / 2), (xd - 1.6, (y0 + y1) / 2), C_SUP, lw=1.0, ms=7)
        arrow(bx, (xd + 2.5, (y0 + y1) / 2), (xd + 6.6, (y0 + y1) / 2), C_SUP, lw=1.0, ms=7)
bx.text(15, -1.6, "blue: 1 × 5 mm inlet slots, only over the 6 dies (dashed); orange: 1 mm outlet slots", ha="center",
        fontsize=7.4)
bx.text(15, -3.4, "d = 2 mm pins, S_T = 3 mm, ≥ 1 mm gaps; pin-free 3 mm impingement strip under each slot", ha="center",
        fontsize=7.4)
bx.text(15, 35.6, "die columns: high side (left), low side (right)", ha="center", fontsize=7.4, color="#333333")
fig.suptitle("E7  Two-phase lead: subcooled R-1336mzz(Z) slot jets over the dies, 4 mm pins, 6 mm ceramic-free Cu "
             f"(T_j,max {o7['Tj']:.1f} °C)", fontsize=12, weight="bold", y=0.99)
for ext in ("png", "svg"):
    fig.savefig(os.path.join(ROOT, "figs", "phase1", "inverter_deprecated", f"fig13_e7_design.{ext}"), dpi=200, bbox_inches="tight")
print("wrote figs/phase1/inverter_deprecated/fig13_e7_design.png", "T_in", round(T_in, 1), "T_out", round(T_out, 1), "rows", sorted(round(x, 2) for x, _ in ROWS))
