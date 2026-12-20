"""P&ID of the separate-loop baseline in the style of the integrated P&ID (fig27, make_td_pid_fig.py): drive loop
(inverter + motor -> radiator) and battery loop (battery -> chiller), each with its own pump, tank, strainer F1, filter F2,
relief V4 and level switch, the separate refrigerant loop, and the thermal controller (ECU) with its sensor inputs and
actuator outputs (dashed).  Colours: black AC-110, orange valves and filters, teal sensors and control signals, purple
refrigerant.  Annotated with the 100 kW / 40 C sizing point of results/phase2/total_design/separate_model.json.
Writes report/phase2/total_design/td_separate.png.  Run: .venv/bin/python tools/phase2/total_design/make_separate_pid_fig.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702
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
tanks = list(S["parts"]["separate"]["tanks_L"])
INK, MUTED, VAL, SIG, REF = "#222222", "#555555", "#c25e00", "#11736f", "#6a3d9a"

fig, ax = plt.subplots(figsize=(11.8, 7.6))
ax.set_xlim(0, 150)
ax.set_ylim(-9, 74)
ax.axis("off")


def box(x, y, w, h, title, sub="", ec=INK, fc="white", fs=9.0):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3,rounding_size=0.8", fc=fc, ec=ec, lw=1.2, zorder=3))
    ax.text(x + w / 2, y + h / 2 + (1.3 if sub else 0), title, ha="center", va="center", fontsize=fs, weight="bold", color=ec, zorder=4)
    if sub:
        ax.text(x + w / 2, y + h / 2 - 1.5, sub, ha="center", va="center", fontsize=7.2, color=MUTED, zorder=4)


def line(pts, color=INK, ls="-", lw=1.25, arrow=True):
    xs, ys = zip(*pts)
    ax.plot(xs[:-1] if arrow else xs, ys[:-1] if arrow else ys, color=color, ls=ls, lw=lw, zorder=2)
    if arrow:
        ax.annotate("", xy=pts[-1], xytext=pts[-2], zorder=2,
                    arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, ls=ls, shrinkA=0, shrinkB=0))


def tag(x, y, t, color=VAL):
    """Inline valve or filter: small orange box on the line."""
    ax.text(x, y, t, ha="center", va="center", fontsize=7.6, weight="bold", color=color, zorder=6,
            bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=color, lw=1.1))


def sensor(x, y, t, xl=None, yl=None):
    """Sensor bubble; (xl, yl) = point on the line it measures (solid stub)."""
    if xl is not None:
        ax.plot([xl, x], [yl, y], color=SIG, lw=0.9, zorder=2)
    ax.add_patch(plt.Circle((x, y), 1.55, fc="#eef6f6", ec=SIG, lw=1.1, zorder=6))
    ax.text(x, y, t, ha="center", va="center", fontsize=6.6, weight="bold", color=SIG, zorder=7)


def sig(pts):
    line(pts, color=SIG, ls=(0, (3, 2)), lw=0.9, arrow=False)


f = lambda v: f"{v:.1f}"
BUS = 38.0                                           # control-signal bus between the two loops


def loop_row(y, title, tank, pump, hx, hx2, sensors_extra):
    """One AC-110 loop: tank + F1 -> pump -> F2 -> hx (inverter / battery) -> hx2 (motor + V3 + radiator / chiller) -> tank."""
    ax.text(2 if y > BUS else 13, y + 16.5, title, fontsize=9.8, weight="bold", color=INK)
    box(2, y - 3, 15, 6, *tank)
    tag(21, y, "F1")
    ax.add_patch(plt.Circle((29, y), 2.6, fc="white", ec=INK, lw=1.2, zorder=3))
    ax.text(29, y, pump[0], ha="center", va="center", fontsize=8.4, weight="bold", zorder=4)
    ax.text(29, y - 3.2, pump[1], ha="center", va="top", fontsize=6.8, color=MUTED, zorder=5,
            bbox=dict(fc="white", ec="none", pad=0.3))
    tag(41, y, "F2")
    line([(17.3, y), (19.6, y)])
    line([(22.4, y), (26.4, y)])
    line([(31.6, y), (39.6, y)])
    line([(42.4, y), (49.7, y)])
    box(50, y - 3.5, 20, 7, hx[0], hx[1])
    sensor(35, y + 5.5, "PT", 35, y)                  # pump outlet: pressure + temperature
    sensor(41, y + 6.5, "ΔP", 41, y + 1.2)            # F2 clogging indicator
    sensor(9.5, y + 7.5, "L", 9.5, y + 3.3)           # tank level switch
    ax.text(46.2, y - 0.9, hx[2], ha="center", va="top", fontsize=6.8, color=INK)
    # relief V4 (pump outlet -> tank), dashed orange
    line([(33, y), (33, y - 8), (9.5, y - 8), (9.5, y - 3.3)], color=VAL, ls=(0, (4, 2)), lw=1.0)
    tag(21, y - 8, "V4")
    ax.text(21, y - 10.6, "relief 1.7 bar", ha="center", fontsize=6.8, color=VAL)
    hx2(y)
    for s in sensors_extra:
        sensor(*s)
    # control-signal stubs from this row's sensors and pump to the bus
    if y > BUS:                                       # drive row: the level signal goes round tank 1
        sig([(9.5 - 1.55, y + 7.5), (1.0, y + 7.5), (1.0, BUS)])
    for xs, ys in ((35, y + 5.5), (41, y + 6.5), (29, y + 2.6)) + (() if y > BUS else ((9.5, y + 7.5),)):
        sig([(xs, ys + (1.55 if ys > y + 3 else 0) * (1 if BUS > y else -1)), (xs, BUS)])


def drive_hx2(y):
    line([(70.3, y), (77.7, y)])
    box(78, y - 3.5, 20, 7, "Motor", f"out {f(dr['T_mot_out'])} °C, {dr['dp_spray']/1e3:.1f} kPa")
    ax.text(74, y - 0.9, f"{f(dr['T_inv_out'])} °C", ha="center", va="top", fontsize=6.8)
    line([(98.3, y), (102.6, y)])
    tag(104.5, y, "V3")
    line([(106.4, y), (109.7, y)])
    box(110, y - 3.5, 22, 7, "Radiator + Fan", f"OK-ELD 4.5, Q {dr['Q_rad']/1e3:.2f} kW")
    box(116.5, y - 9.5, 9, 3.2, "Fan", fs=7.6)
    line([(132.3, y), (135, y), (135, y + 12), (9.5, y + 12), (9.5, y + 3.3)])
    ax.text(68, y + 12.6, f"radiator outlet {f(dr['T_inv_in'])} °C → tank 1 → P1 → inverter (10 L/min)", ha="center", fontsize=7.4, color=MUTED)
    line([(104.5, y + 1.3), (104.5, y + 8), (135, y + 8)], color=VAL, ls=(0, (4, 2)), lw=1.0)
    ax.text(119, y + 8.6, "warm-up bypass (V3)", ha="center", fontsize=6.8, color=VAL)
    sig([(104.5, y - 1.3), (104.5, BUS)])
    sig([(121, y - 9.5), (121, BUS)])


def battery_hx2(y):
    line([(70.3, y), (77.7, y)])
    box(78, y - 3.5, 20, 7, "Chiller 12 kW", f"{bt['Q_ch']/1e3:.2f} / {bt['Q_ch_max']/1e3:.2f} kW")
    ax.text(74, y - 0.9, f"{f(bt['T_bat_out'])} °C", ha="center", va="top", fontsize=6.8)
    line([(98.3, y), (101, y), (101, y + 12), (9.5, y + 12), (9.5, y + 3.3)])
    ax.text(52, y + 12.6, f"chiller outlet 30.0 °C → tank 2 → P2 → battery ({bt['V']:.1f} L/min)", ha="center", fontsize=7.4, color=MUTED)
    sig([(104.5, y + 7.5 + 1.55), (104.5, BUS)])


loop_row(50, "Drive loop (AC-110)", ("Tank 1", f"{tanks[0]:.1f} L, vented"),
         ("P1", f"{dr['dp']/1e3:.0f} kPa, {dr['W_pump']:.0f} W"),
         ("Inverter", f"Q {dr['Q_inv']/1e3:.2f} kW, $T_j$ {dr['Tj']:.0f} °C", f"{f(dr['T_inv_in'])} °C"), drive_hx2,
         [(100.3, 56.0, "T", 100.3, 50)])
loop_row(18, "Battery loop (AC-110)", ("Tank 2", f"{tanks[1]:.1f} L, vented"),
         ("P2", f"{bt['dp']/1e3:.0f} kPa, {bt['W_pump']:.0f} W"),
         ("Battery", f"Q {bt['Q_ch']/1e3:.2f} kW, core {bt['T_core_wg']:.1f} °C", "30.0 °C"), battery_hx2,
         [(104.5, 25.5, "PS", 101, 25.5)])
sig([(100.3, 56.0 - 1.55), (100.3, BUS)])
# controller and bus
sig([(1.0, BUS), (128, BUS)])
box(109, 22.5, 39, 10.5, "", ec=SIG, fc="#eef6f6")
ax.text(128.5, 30.6, "Thermal Control Unit (ECU)", ha="center", va="center", fontsize=8.6, weight="bold", color=SIG, zorder=5)
ax.text(128.5, 26.0, "Inputs: PT ×2, T, L ×2, ΔP ×2, PS\nOutputs: P1, P2, V3, Fan, Comp./EXV", ha="center", va="center", fontsize=7.0, color=SIG, zorder=5)
sig([(128, BUS), (128, 33.3)])
# refrigerant loop (bottom, separate fluid)
ax.text(2, 1.5, "Refrigerant loop\n(R-1234yf, separate\nfrom AC-110)", fontsize=8.6, weight="bold", color=REF, va="center")
box(40, 0.5, 18, 6.5, "E-compressor", f"{bt['W_comp']:.0f} W, COP {bt['COP']:.1f}", ec=REF)
box(64, 0.5, 16, 6.5, "Condenser", "front end", ec=REF)
box(86, 0.5, 18, 6.5, "EXV", "(+ cabin EXV, EPR)", ec=REF)
rls = (0, (4, 2))
line([(58.3, 3.75), (63.7, 3.75)], color=REF, ls=rls)
line([(80.3, 3.75), (85.7, 3.75)], color=REF, ls=rls)
line([(95, 7.3), (95, 11), (92, 11), (92, 14.2)], color=REF, ls=rls)
line([(84, 14.2), (84, 11), (49, 11), (49, 7.3)], color=REF, ls=rls)
ax.text(66, 11.6, f"suction, $T_{{evap}}$ {bt['T_evap']:.0f} °C", ha="center", fontsize=6.8, color=REF)
sig([(124, 22.2), (124, 3.75), (104.3, 3.75)])
sig([(124, 3.75), (124, -2.5), (49, -2.5), (49, 0.2)])
ax.text(75, -6.8, "Sizing point 100 kW, 40 °C   |   Black: AC-110   Orange: valves, filters   Teal: sensors (PT pressure-temperature, T temperature, "
        "L level, ΔP F2 clogging, PS pressure switch) and ECU signals (dashed)   Purple: R-1234yf",
        ha="center", fontsize=6.9, color=MUTED)
out = os.path.join(ROOT, "report", "phase2", "total_design", "td_separate.png")
fig.savefig(out, dpi=200, bbox_inches="tight")
print("->", os.path.relpath(out, ROOT))
