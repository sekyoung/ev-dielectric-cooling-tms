"""Validation figure of the component models against their own source data: report/phase2/component_remodel/cm_validation.png.
Panels: (a) motor efficiency error model - map for every digitised point of both maps (left of 0 = model less efficient =
conservative); (b) battery heat vs current: Batemo energy balance, adiabatic lower bound, model, prototype basis; (c) inverter
switching energy E_on + E_off (150 C chart points) and the fit; (d) Concentric 200 datasheet chart (digitised), the fit, and P1/P2 at the sizing point;
(e) chiller capacity vs AC-110 flow at the sizing inlet (default and the pessimistic x 0.8), with the sizing duty; (f) lowest
battery inlet held under the pessimistic set vs the 52 C USABC limit.  Data: results/phase2/component_remodel/component_models.json,
results/phase2/component_remodel/model_conservatism.json, calc/phase2/component_remodel/component_models.py.  Palette: reference categorical slots 1-3 (dataviz skill).
Run: .venv/bin/python tools/phase2/component_remodel/make_component_fit_figs.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = projpaths.ROOT
import component_models as CM  # noqa: E402
import loop_model as LM  # noqa: E402

C1, C2, C3 = "#257de0", "#f47230", "#00b894"
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 8.8, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED,
                     "ytick.color": MUTED, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
                     "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False})
CMJ = json.load(open(os.path.join(ROOT, "results", "phase2", "component_remodel", "component_models.json")))
CONS = json.load(open(os.path.join(ROOT, "results", "phase2", "component_remodel", "model_conservatism.json")))
LMJ = json.load(open(os.path.join(ROOT, "results", "phase2", "total_design", "loop_model.json")))
B40 = LMJ["best"]["peak_40"]
fig, ax = plt.subplots(2, 3, figsize=(12.8, 7.6))

m = CM.Motor("conservative")
bins = np.linspace(-8, 6, 57)
# panel (a) re-reads the two map images (Remy PDF in refs/, BW crop in photos/), neither is in the public release: then the stored figure stays
HAVE_MAPS = not projpaths.refs_missing("report/phase2/component_remodel/cm_validation.png", "refs/datasheets", "report/phase1/motor/photos/hvh250_map.png")
for src, col, lab in ((("bw", C1, "vs BorgWarner map"), ("remy", C2, "vs Remy -090 map")) if HAVE_MAPS else ()):
    n, T, eta = CM.digitise_motor_map(src)
    d = (m.eta(T, n) - eta) * 100
    ax[0, 0].hist(d, bins=bins, color=col, alpha=0.55, label=f"{lab} ({np.mean(d <= 0)*100:.0f} % ≤ 0)",
                  edgecolor="white", linewidth=0.4)
ax[0, 0].axvline(0, color=INK, lw=1)
ax[0, 0].text(-7.6, ax[0, 0].get_ylim()[1] * 0.55, "← model less\nefficient than map\n(conservative)", fontsize=7.5, color=MUTED, va="top")
ax[0, 0].set(xlabel="motor efficiency, model − map [%-pt]", ylabel="map points", title="(a) Motor HVH250-090, default model")
ax[0, 0].set_ylim(0, ax[0, 0].get_ylim()[1] * 1.22)
ax[0, 0].legend(loc="upper right", fontsize=7.2)

cell = CM.Cell()
eb = CMJ["battery"]["energy_balance"]
I = np.linspace(20, 680, 200)
ax[0, 1].plot(I, [cell.heat(i, 25.0) for i in I], color=C1, lw=2, label="model (Butler–Volmer, 25 °C)")
ax[0, 1].plot(I, 1.25 * 0.65e-3 * I ** 2, color=C3, lw=2, ls="--", label="prototype basis 1.25 × 0.65 mΩ")
ax[0, 1].scatter(eb["I"], eb["q"], s=36, color=C1, edgecolor="white", linewidth=1.2, zorder=3, label="Batemo energy balance")
lb = CONS["battery"]["lower_bound"]
ax[0, 1].scatter([r["I"] for r in lb], [r["q_lower_bound"] for r in lb], s=40, marker="v", color=C2, edgecolor="white",
                 linewidth=1.2, zorder=3, label="lower bound (surface rise)")
ax[0, 1].axvspan(563, 680, color=GRID, alpha=0.6, lw=0)
ax[0, 1].text(570, 30, "beyond data\n(4.8 C charge\n= 662 A)", fontsize=7, color=MUTED)
ax[0, 1].set(xlabel="cell current [A]", ylabel="heat per cell [W]", title="(b) Battery BYD Blade 2.0 cell heat")
ax[0, 1].legend(loc="upper left", fontsize=7.2)

inv = CM.Inverter()
Ip, Ep = np.array(inv.E_TOT_150, float).T
Ii = np.linspace(0, 820, 100)
ax[0, 2].plot(Ii, (inv.ea * Ii + inv.eb * Ii ** 2) * 1e3, color=C1, lw=2, label="fit a·I + b·I²")
ax[0, 2].scatter(Ip, Ep, s=36, color=C1, edgecolor="white", linewidth=1.2, zorder=3, label="datasheet chart, 150 °C")
ax[0, 2].scatter([400, 400], [37.09, 37.80], s=34, marker="s", color=C2, edgecolor="white", linewidth=1.2, zorder=3,
                 label="table at 25 / 125 °C (lower)")
ax[0, 2].set(xlabel="drain current I_D [A]", ylabel="E_on + E_off [mJ]", title="(c) Inverter switch FS03MR12A6MA1B")
ax[0, 2].legend(loc="upper left", fontsize=7.5)

# (d) selected pump: Concentric 200 e-OP gerotor pump, datasheet chart (Spirax S6, 95 C) and the fit
pmp = CM.concentric200()
with open(projpaths.res("concentric200_chart.json")) as fh:
    CHART = json.load(fh)
dp_c = np.array(CHART["dp_bar"]) * 100                    # kPa
dp_k = np.linspace(0, 520, 120)
for k, (rpm, qs) in enumerate(CHART["flow_lpm"].items()):
    n_ = float(rpm)
    ax[1, 0].scatter(dp_c[::2], qs[::2], s=9, color=C1, alpha=0.55, zorder=3, label="datasheet chart (ATF, 95 °C)" if k == 0 else None)
    ax[1, 0].plot(dp_k, [max(0.0, (pmp.D * n_ / 60 - pmp.slip(d * 1e3, pmp.mu_ref)) / CM.LPM) for d in dp_k], color=C1, lw=1.1,
                  label="fit, chart oil" if k == 0 else None)
    ax[1, 0].text(522, (pmp.D * n_ / 60 - pmp.slip(520e3, pmp.mu_ref)) / CM.LPM, f"{n_:.0f}", fontsize=6.5, color=MUTED, va="center")
T_suc = LM.P2.T_BIN                                        # loop_model evaluates P1/P2 speeds at the battery inlet (30 C)
for n_, lab, ls in ((B40["pump"]["n"], "P1", "-"), (B40["boost"]["n"], "P2", "--")):
    ax[1, 0].plot(dp_k, [pmp.flow(n_, d * 1e3, "AC-110", T_suc) for d in dp_k], color=C2, lw=1.8, ls=ls,
                  label=f"{n_:.0f} rpm ({lab}), AC-110 {T_suc:.0f} °C")
dp_p1_k, dp_p2_k = B40["dp"]["total"] / 1e3, B40["dp"]["boost"] / 1e3
ax[1, 0].scatter([dp_p1_k, dp_p2_k], [B40["V_lpm"], B40["V_boost"]], s=60, marker="D", color=INK, zorder=5)
ax[1, 0].annotate(f"P1 sizing\n{B40['V_lpm']:.0f} L/min, {dp_p1_k:.1f} kPa", (dp_p1_k, B40["V_lpm"]),
                  xytext=(dp_p1_k + 150, 12.9), fontsize=7.4, color=INK,
                  arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7))
ax[1, 0].annotate(f"P2 boost\n{B40['V_boost']:.0f} L/min, {dp_p2_k:.1f} kPa", (dp_p2_k, B40["V_boost"]),
                  xytext=(dp_p2_k + 20, -0.6), fontsize=7.4, color=INK, zorder=6, bbox=dict(fc="white", ec="none", alpha=1.0),
                  arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7))
ax[1, 0].set(xlabel="pressure rise Δp [kPa]", ylabel="delivery flow [L/min]",
             title="(d) Selected pump: Concentric 200 e-OP", xlim=(0, 590), ylim=(-0.8, 17))
ax[1, 0].legend(loc="upper center", fontsize=6.6, ncol=2, framealpha=0.95)

# uses the exact loop_model.CH and the sizing point from loop_model.json
ch = LM.CH
T_ch_in = B40["T_inv_out"]
V = np.linspace(2, 16, 60)
cap = np.array([ch.run("AC-110", T_ch_in, v, 0.0)["Q"] for v in V]) / 1e3
ax[1, 1].plot(V, cap, color=C1, lw=2, label="model, $T_{evap}$ = 0 °C")
ax[1, 1].plot(V, 0.8 * cap, color=C2, lw=2, ls="--", label="pessimistic × 0.8")
Vc_s, Qc_s = B40["V_chiller"], B40["Q_ch"] / 1e3
ax[1, 1].scatter([Vc_s], [Qc_s], s=60, marker="D", color=INK, zorder=4)
ax[1, 1].annotate(f"duty at 100 kW / 40 °C\n{Qc_s:.2f} kW, {Vc_s:.0f} L/min", (Vc_s, Qc_s),
                  xytext=(9.4, 3.6), fontsize=7.4, color=INK,
                  arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7))
ax[1, 1].set(xlabel=f"AC-110 flow [L/min] (inlet {T_ch_in:.1f} °C)", ylabel="capacity [kW]",
             title=f"(e) Chiller, 12 kW class ({ch.N} plates, {ch.B*1e3:g} mm gap)", ylim=(0, max(cap) * 1.15))
ax[1, 1].legend(loc="upper left", fontsize=7.5)

hold = CONS["pessimistic_hold"]
names = {"cont": "55 kW", "peak": "100 kW", "p150": "150 kW"}
labs, vals = [], []
for c in ("cont", "peak", "p150"):
    for Ta in (25, 40):
        h = hold[f"{c}_{Ta}"]
        labs.append(f"{names[c]}, {Ta} °C")
        vals.append(h["T_bat_in"] if h else np.nan)
y = np.arange(len(labs))[::-1]
v = np.array(vals)
ax[1, 2].plot(v[~np.isnan(v)], y[~np.isnan(v)], "o", color=C1, ms=7)   # dots: the axis starts at 25 C, bar lengths would mislead
for yy, vv in zip(y, v):
    ax[1, 2].text(30.8 if np.isnan(vv) else vv + 0.5, yy, "none ≤ 52 °C" if np.isnan(vv)
                  else f"{vv:.1f}", va="center", fontsize=7.5, color=INK if not np.isnan(vv) else MUTED)
ax[1, 2].axvline(30, color=MUTED, lw=1, ls=":")
ax[1, 2].axvline(52, color=INK, lw=1)
ax[1, 2].text(52.5, y[0] - 0.15, "USABC\n52 °C", fontsize=7.3, color=INK, va="center")
ax[1, 2].text(30.4, y[0] + 0.55, "target 30 °C", fontsize=7.3, color=MUTED, va="bottom")
ax[1, 2].set(yticks=y, yticklabels=labs, xlim=(25, 62), ylim=(-0.75, len(labs) - 0.15),
             xlabel="battery inlet held [°C]",
             title="(f) Pessimistic set: battery inlet held\n('none' = time-limited event only)")
ax[1, 2].grid(axis="y", visible=False)
fig.tight_layout()
out = os.path.join(ROOT, "report", "phase2", "component_remodel", "cm_validation.png")
if HAVE_MAPS:
    fig.savefig(out, dpi=200)
    print("->", os.path.relpath(out, ROOT))
