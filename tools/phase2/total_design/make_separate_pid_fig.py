"""P&ID-style schematic of the separate-loop baseline (brief Phase 2 item 1; user 12-02): drive loop (inverter + motor ->
radiator) and battery loop (battery -> chiller), each with its own pump, tank, strainer, filter and relief, plus the separate
refrigerant loop.  Annotated with the 100 kW / 40 C sizing point of results/phase2/total_design/separate_model.json.
Writes report/phase2/total_design/td_separate.png.  Run: .venv/bin/python tools/phase2/total_design/make_separate_pid_fig.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

ROOT = projpaths.ROOT
S = json.load(open(os.path.join(ROOT, "results", "phase2", "total_design", "separate_model.json")))
d = S["points"]["peak_40"]["separate"]
dr, bt = d["drive"], d["battery"]
tanks = S["parts"]["separate"]["tanks_L"]
INK, MUTED, ACC, REF = "#222222", "#555555", "#1a4f8a", "#8a3b12"

fig, ax = plt.subplots(figsize=(11.8, 7.2))
ax.set_xlim(0, 128)
ax.set_ylim(-5.5, 65)
ax.axis("off")


def box(x, y, w, h, title, sub="", ec=INK):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.35,rounding_size=1.2", fc="white", ec=ec, lw=1.25))
    ax.text(x + w / 2, y + h / 2 + (1.4 if sub else 0), title, ha="center", va="center", fontsize=9.8, weight="bold", color=INK)
    if sub:
        ax.text(x + w / 2, y + h / 2 - 1.9, sub, ha="center", va="center", fontsize=7.9, color=MUTED)


def arrow(p, q, label="", off=(0, 1.3), color=INK, ls="-"):
    ax.annotate("", xy=q, xytext=p, arrowprops=dict(arrowstyle="-|>", color=color, lw=1.25, ls=ls, shrinkA=0, shrinkB=0))
    if label:
        ax.text((p[0] + q[0]) / 2 + off[0], (p[1] + q[1]) / 2 + off[1], label, ha="center", va="bottom",
                fontsize=8.2, color=color, bbox=dict(fc="white", ec="none", pad=0.8), zorder=5)


def sensor(x, y, tag):
    ax.add_patch(plt.Circle((x, y), 1.45, fc="white", ec=ACC, lw=1.1, zorder=6))
    ax.text(x, y, tag, ha="center", va="center", fontsize=7.0, weight="bold", color=ACC, zorder=7)


f = lambda v: f"{v:.1f}"
W, GAP = 17.8, 8.8
X = [2 + i * (W + GAP) for i in range(5)]            # column x positions (wide gaps prevent label clipping)


def loop_row(y, title, items, temps, ret_label, relief_tank, sensors=()):
    ax.text(2, y + 14.8, title, fontsize=10.2, weight="bold", color=INK)
    for i, (t, sub) in enumerate(items):
        box(X[i], y, W, 8.2, t, sub)
    n = len(items)
    for i in range(n - 1):
        arrow((X[i] + W + 0.4, y + 4.1), (X[i + 1] - 0.4, y + 4.1), temps[i], off=(0, 1.4))
    # return line over the top: last process box -> tank
    xe, xs = X[n - 1] + W / 2, X[0] + W / 2
    ax.plot([xe, xe, xs], [y + 8.6, y + 11.8, y + 11.8], color=INK, lw=1.25)
    arrow((xs, y + 11.8), (xs, y + 8.6))
    ax.text((xe + xs) / 2, y + 12.2, ret_label, ha="center", fontsize=8.0, color=MUTED)
    # relief V4: pump outlet -> back to the tank (dashed, below the row)
    xp, xt = X[1] + W / 2, X[0] + W / 2
    ax.plot([xp, xp, xt], [y - 0.4, y - 3.0, y - 3.0], color=MUTED, lw=1.0, ls="--")
    arrow((xt, y - 3.0), (xt, y - 0.4), color=MUTED)
    ax.text((xp + xt) / 2, y - 5.2, relief_tank, ha="center", fontsize=7.8, color=MUTED)
    for gi, tag in sensors:
        for k, c in enumerate(tag):
            sensor(X[gi] + W + GAP / 2 + 3.2 * (k - (len(tag) - 1) / 2), y + 1.3, c)


loop_row(45, "Drive loop (AC-110, 10 L/min)",
         [("Tank 1 + F1", f"{tanks[0]:.1f} L, vented"), ("Pump P1", f"{dr['dp']/1e3:.0f} kPa, {dr['W_pump']:.0f} W"),
          ("F2 + Inverter", f"Q {dr['Q_inv']/1e3:.2f} kW, $T_j$ {dr['Tj']:.0f} °C"),
          ("Motor spray", f"out {f(dr['T_mot_out'])} °C, {dr['dp_spray']/1e3:.1f} kPa"),
          ("V3 + Radiator", f"Q {dr['Q_rad']/1e3:.2f} kW")],
         ["", f"{f(dr['T_inv_in'])} °C", f"{f(dr['T_inv_out'])} °C", ""],
         f"radiator outlet {f(dr['T_inv_in'])} °C → tank 1 → inverter", "relief V4, 1.7 bar", sensors=((1, "PT"), (3, "T")))
loop_row(21, "Battery loop (AC-110, 10 L/min)",
         [("Tank 2 + F1", f"{tanks[1]:.1f} L, vented"), ("Pump P2", f"{bt['dp']/1e3:.0f} kPa, {bt['W_pump']:.0f} W"),
          ("F2 + Battery", f"Q {bt['Q_ch']/1e3:.2f} kW"),
          ("Chiller 12 kW", f"{bt['Q_ch']/1e3:.2f} / {bt['Q_ch_max']/1e3:.2f} kW")],
         ["", "30.0 °C", f"{f(bt['T_bat_out'])} °C"], f"chiller outlet 30.0 °C → tank 2 ($T_{{evap}}$ {bt['T_evap']:.0f} °C)",
         "relief V4, 1.7 bar", sensors=((1, "T"), (2, "T")))
# refrigerant loop (bottom, separate fluid)
ax.text(2, 4.5, "Refrigerant loop\n(R-1234yf,\nseparate from\nAC-110)", fontsize=9.2, weight="bold", color=REF, va="center")
box(X[1], 1.0, W, 7.2, "Compressor", f"{bt['W_comp']:.0f} W, COP {bt['COP']:.1f}", ec=REF)
box(X[2], 1.0, W, 7.2, "Condenser", "front end", ec=REF)
box(X[3] + 3.0, 1.0, W, 7.2, "EXV", "(+ cabin EXV, EPR)", ec=REF)
arrow((X[1] + W + 0.4, 4.6), (X[2] - 0.4, 4.6), color=REF)
arrow((X[2] + W + 0.4, 4.6), (X[3] + 2.6, 4.6), color=REF)
arrow((X[3] + 3.0 + W / 2 + 2.5, 8.6), (X[3] + W - 2.0, 20.6), color=REF)
arrow((X[3] + 3.0, 20.6), (X[1] + W / 2, 8.6), color=REF)
ax.text(64, -3.6, "Sizing point: 100 kW, 40 °C ambient   |   T = temperature sensor, P = pressure sensor   |   dashed = relief V4 to tank",
        ha="center", fontsize=8.2, color=MUTED)
out = os.path.join(ROOT, "report", "phase2", "total_design", "td_separate.png")
fig.savefig(out, dpi=200, bbox_inches="tight")
print("->", os.path.relpath(out, ROOT))
