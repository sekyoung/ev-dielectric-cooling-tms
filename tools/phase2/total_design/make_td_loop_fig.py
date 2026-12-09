"""Schematic of the rebuilt integrated loop (new total design, D80/D81): main loop + motor-branch boost pump, annotated with the
100 kW / 40 C sizing point from results/phase2/total_design/loop_model.json.  Writes report/phase2/total_design/td_loop.png.
Run: .venv/bin/python tools/phase2/total_design/make_td_loop_fig.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch, Polygon

ROOT = projpaths.ROOT
b = json.load(open(os.path.join(ROOT, "results", "phase2", "total_design", "loop_model.json")))["best"]["peak_40"]

fig, ax = plt.subplots(figsize=(10.8, 5.6))
ax.set_xlim(0, 120)
ax.set_ylim(0, 58)
ax.axis("off")
INK, MUTED, ACC = "#222222", "#555555", "#1a4f8a"


def box(x, y, w, h, title, sub=""):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.3", fc="white", ec=INK, lw=1.3))
    ax.text(x + w / 2, y + h / 2 + (1.7 if sub else 0), title, ha="center", va="center", fontsize=10.5, weight="bold", color=INK)
    if sub:
        ax.text(x + w / 2, y + h / 2 - 1.9, sub, ha="center", va="center", fontsize=8.8, color=MUTED)


def arrow(p, q, label="", off=(0, 1.4), color=INK):
    ax.annotate("", xy=q, xytext=p, arrowprops=dict(arrowstyle="-|>", color=color, lw=1.4, shrinkA=0, shrinkB=0))
    if label:
        ax.text((p[0] + q[0]) / 2 + off[0], (p[1] + q[1]) / 2 + off[1], label, ha="center", va="bottom",
                fontsize=8.8, color=color, bbox=dict(fc="white", ec="none", pad=0.6))


f = lambda v: f"{v:.1f}"
# main path (bottom row, left to right) and returns (top row)
box(1.5, 22, 16.5, 9.5, "Battery", f"Q {b['Q_batt']/1e3:.2f} kW\n{f(b['V_battery'])} L/min")
box(21.0, 5, 15.0, 8.5, "Tank + F1", "5 L, vented")
box(40.5, 5, 18.5, 8.5, "Main pump P1", f"{f(b['V_lpm'])} L/min, {b['dp']['total']/1e3:.0f} kPa")
box(63.5, 5, 21.0, 8.5, "F2 + Inverter", f"Q {b['Q_inv']/1e3:.2f} kW, $T_j$ {b['Tj_inv']:.0f} °C")
box(90.0, 20.5, 24.0, 10.5, "Chiller (12 kW)", f"Q {b['Q_ch']/1e3:.2f} / max {b['Q_ch_max']/1e3:.2f} kW\n$T_{{evap}}$ {b['T_evap']:.1f} °C, out {f(b['T_ch_out'])} °C")
box(63.5, 40.5, 22.0, 9.5, "Motor HVH250", f"Q {b['Q_mot']/1e3:.2f} kW, {f(b['V_motor'])} L/min\n{f(b['T_mot_in'])} → {f(b['T_mot_out'])} °C")
box(90.0, 40.5, 25.5, 9.5, "Radiator", f"OK-ELD 4.5, Q {b['Q_rad']/1e3:.2f} kW\nout {f(b['T_rad_out'])} °C")
box(40.5, 40.5, 18.5, 9.5, "Boost pump P2", f"{f(b['V_boost'])} L/min, {b['dp']['boost']/1e3:.0f} kPa")
ax.patches[-1].set_edgecolor(ACC)
M = (83.0, 33.0)                                                   # merge node (radiator + chiller outlets)
ax.plot(*M, "o", color=INK, ms=5.5)

arrow((9.7, 21.5), (20.6, 9.5), f"{f(b['T_inv_in'])} °C", off=(-4.2, -1.6))
arrow((36.5, 9.25), (40.0, 9.25))
arrow((59.5, 9.25), (63.0, 9.25))
arrow((85.0, 9.25), (101.0, 20.0), f"{f(b['V_chiller'])} L/min, {f(b['T_inv_out'])} °C", off=(6.5, -2.2))
arrow((74.0, 14.0), (74.0, 40.0), color=MUTED)
VY = 19.5                                                          # V1 split valve on the motor port (bow-tie symbol)
ax.add_patch(Polygon([(72.6, VY - 1.4), (75.4, VY - 1.4), (72.6, VY + 1.4), (75.4, VY + 1.4)], closed=True, fc="white", ec=INK, lw=1.3, zorder=5))
ax.text(71.6, VY, f"V1 split x = {b['x']:.2f}\n{b['x'] * b['V_lpm']:.0f} L/min to motor", fontsize=8.8, color=MUTED, ha="right", va="center",
        bbox=dict(fc="white", ec="none", pad=0.6))
arrow((28.0, 14.0), (45.5, 40.0), "", color=ACC)
ax.text(32.5, 21.0, "suction\nheader", fontsize=8.8, color=ACC, ha="right", bbox=dict(fc="white", ec="none", pad=0.5))
arrow((59.5, 45.25), (63.0, 45.25), color=ACC)
arrow((86.0, 45.25), (89.5, 45.25))
arrow((102.5, 40.0), (M[0] + 0.8, M[1] + 0.5))
arrow((89.5, 27.0), (M[0] + 0.7, M[1] - 0.5))
# battery return with line jumps over the suction header and the V1 motor port
P0, P1 = np.array(M), np.array([18.5, 27.5])
d = (P1 - P0) / np.linalg.norm(P1 - P0)
nrm = np.array([-d[1], d[0]]) * np.sign(d[0])                      # hop upward
def cross(a, c):                                                   # intersection parameter along P0->P1 with segment a->c
    A = np.array([[P1[0] - P0[0], a[0] - c[0]], [P1[1] - P0[1], a[1] - c[1]]])
    return np.linalg.solve(A, np.array(a) - P0)[0]
ts = sorted(cross(a, c) for a, c in [((74.0, 14.0), (74.0, 40.0)), ((28.0, 14.0), (45.5, 40.0))])
r, pts = 1.0, [P0]
for t in ts:
    c0 = P0 + (P1 - P0) * t
    th = np.linspace(np.pi, 0, 15)
    pts += list(c0 + np.outer(np.cos(th) * r, d) + np.outer(np.sin(th) * r, nrm))
pts = np.array(pts + [P1 - d * 2.0])
ax.plot(pts[:, 0], pts[:, 1], color=INK, lw=1.4, solid_capstyle="butt")
arrow(tuple(P1 - d * 2.0), tuple(P1))
ax.text(58.5, 33.4, f"mix → battery in {f(b['T_bat_in'])} °C", fontsize=8.8, color=INK, ha="center",
        bbox=dict(fc="white", ec="none", pad=0.6))
ax.text(1.5, 55.2, "Integrated AC-110 thermal loop — sizing point (100 kW, 40 °C ambient)",
        fontsize=11.8, weight="bold", color=INK)
ax.text(1.5, 52.0, f"Compressor {b['W_comp']:.0f} W (COP {b['COP']:.2f}); pumps {b['W_pump']:.0f} + {b['W_boost']:.0f} W; "
        "blue = motor-branch boost", fontsize=9.4, color=MUTED)
out = os.path.join(ROOT, "report", "phase2", "total_design", "td_loop.png")
fig.savefig(out, dpi=200, bbox_inches="tight")
print("->", os.path.relpath(out, ROOT))
