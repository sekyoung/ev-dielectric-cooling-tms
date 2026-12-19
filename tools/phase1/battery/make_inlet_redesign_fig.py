"""Inlet redesign: search results and CFD of the candidates at 120 L/min.
Reads results/phase1/battery/{batt_inlet_search.json, batt_spread_fields.npz}.  Writes
report/phase1/battery/inlet_redesign.png.  Run: .venv/bin/python tools/phase1/battery/make_inlet_redesign_fig.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LogNorm

res = os.path.join(projpaths.ROOT, "results", "phase1", "battery")
search = json.load(open(os.path.join(res, "batt_inlet_search.json")))
for r in search["evaluated"] + [search["uniform"]]:  # 204/200 interior-cell heat correction, as in tab:bat-search
    r["core71"] = 30 + (r["core71"] - 30) * 204 / 200
z = np.load(os.path.join(res, "batt_spread_fields.npz"))
ROWS = [("centre_fc_ft", "pre-D113: single centre slot 1.5 x 1.5"), ("five_fc_f", "5 holes dia 1.2, equal feed"),
        ("chamber_fc_c", "restrictor under middle exit + chamber (coarse mesh only)"), ("chamberoff_fc_f", "restrictor offset + chamber, exits dia 1.2"),
        ("chamberbig_fc_f", "selected: restrictor offset + chamber, exits dia 2.0")]
ROWS = [r for r in ROWS if f"batt_spread_{r[0]}/x" in z]

fig = plt.figure(figsize=(14, 11), layout="constrained")
top, bot = fig.subfigures(2, 1, height_ratios=(1, 2.2))
a = top.subplots(1, 1)
mark = dict(slot="ks", each="o", plenum="^", chamber="D")
col = dict(slot="k", each="tab:blue", plenum="tab:orange", chamber="tab:green")
for r in search["evaluated"]:
    lay = r["layout"]
    a.plot(r["oil_L"], r["core71"], mark[lay].lstrip("k"), color=col[lay], ms=8,
           mfc=col[lay] if r["meets"] and r["ok"] else "none")  # slot baseline is exempt from screens in the search; draw it open
    sel = lay == "chamber" and r["N"] == 5 and r["d"] == 2.0 and r["shape"] == "round" and abs(r.get("r", 0) - 1.5) < 1e-9
    if sel:  # D113 choice: meets balance, 25.2 kPa is 2 % over the 24.7 kPa screen
        a.plot(r["oil_L"], r["core71"], "*", color="tab:red", ms=17, mec="k", zorder=5)
        a.annotate("selected: r1.5, 5 x dia 2.0\n(balance met, dp +2 % over screen)", (r["oil_L"], r["core71"]),
                   xytext=(60, 45), textcoords="offset points", fontsize=8.5, color="tab:red",
                   arrowprops=dict(arrowstyle="-", color="tab:red", lw=0.8))
    elif r["layout"] != "slot" and r["meets"]:
        others = [q["core71"] for q in search["evaluated"] if q is not r and q["layout"] != "slot" and q["meets"]
                  and abs(q["oil_L"] - r["oil_L"]) < 0.5]
        up = all(r["core71"] >= c for c in others)  # of points sharing an oil volume, label the higher one above
        a.annotate(f"N{r['N']} {r['d']:g}" + (f" r{r['r']:g}" if "r" in r else ""), (r["oil_L"], r["core71"]),
                   xytext=(-40, 22 if up else -22), textcoords="offset points", fontsize=7.5,
                   arrowprops=dict(arrowstyle="-", lw=0.6, color="0.3"))
for lay in mark:
    a.plot([], [], mark[lay].lstrip("k"), color=col[lay], label=lay)
a.axhline(65, color="r", ls="--", lw=1)
a.text(60, 65.15, "65 °C limit", color="r", fontsize=8, va="bottom")
a.axhline(search["uniform"]["core71"], color="grey", ls=":", lw=1)
a.text(60, search["uniform"]["core71"] - 0.15, "uniform spread", color="grey", fontsize=8, va="top")
a.set_ylim(63.5, 78.5)  # room below the chamber cluster for its labels
a.set(xlabel="manifold oil volume [L]", ylabel="600 s core, 71.3 kW, Hele-Shaw\n(204/200 corrected) [degC]")
a.legend(title="filled = balance, dp and jet screens all met (slot = baseline)", fontsize=8)

ax = bot.subplots(len(ROWS), 2, sharex=True, sharey=True)
for i, (case, label) in enumerate(ROWS):
    f = {k: z[f"batt_spread_{case}/{k}"] for k in ("x", "y", "speed", "xB", "yB", "riseB")}
    im0 = ax[i, 0].pcolormesh(f["x"] * 1e3, f["y"] * 1e3, f["speed"], norm=LogNorm(1e-3, 5), cmap="viridis",
                              shading="auto", rasterized=True)
    im1 = ax[i, 1].pcolormesh(f["xB"] * 1e3, f["yB"] * 1e3, f["riseB"], vmin=0, vmax=30, cmap="inferno",
                              shading="auto", rasterized=True)
    for j in (0, 1):
        ax[i, j].set_aspect("equal")
    ax[i, 0].set_title(label, fontsize=9)
    ax[i, 1].set_title(f"model-B oil rise at 600 s, 33.3 kW, max {f['riseB'].max():.1f} K", fontsize=9)
    ax[i, 0].set_ylabel("y [mm]")
for j in (0, 1):
    ax[-1, j].set_xlabel("x [mm]")
bot.colorbar(im0, ax=ax[:, 0], orientation="horizontal", shrink=0.7, label="mid-gap speed, 120 L/min [m/s]")
bot.colorbar(im1, ax=ax[:, 1], orientation="horizontal", shrink=0.7, label="oil rise [K]")
out = os.path.join(projpaths.ROOT, "report", "phase1", "battery", "inlet_redesign.png")
fig.savefig(out, dpi=140)
print("wrote", out)

# Main-text comparison figure: single slot vs redesigned inlet at 120 L/min
COMPARE = [
    ("centre_fc_ft", "Single centre slot (1.5 x 1.5 mm)"),
    ("chamberbig_fc_f", "New inlet: restrictor + chamber + 5 x dia 2.0 mm"),
]
if all(f"batt_spread_{c}/x" in z for c, _ in COMPARE):
    fig2, ax2 = plt.subplots(2, 2, figsize=(11.5, 5.0), sharex=True, sharey=True, layout="constrained")
    for i, (case, label) in enumerate(COMPARE):
        f = {k: z[f"batt_spread_{case}/{k}"] for k in ("x", "y", "speed", "xB", "yB", "riseB")}
        im0 = ax2[i, 0].pcolormesh(f["x"] * 1e3, f["y"] * 1e3, f["speed"], norm=LogNorm(1e-3, 5), cmap="viridis",
                                   shading="auto", rasterized=True)
        im1 = ax2[i, 1].pcolormesh(f["xB"] * 1e3, f["yB"] * 1e3, f["riseB"], vmin=0, vmax=30, cmap="inferno",
                                   shading="auto", rasterized=True)
        for j in (0, 1):
            ax2[i, j].set_aspect("equal")
        ax2[i, 0].set_title(label, fontsize=9.5, pad=4)
        ax2[i, 1].set_title(f"Model-B oil rise at 600 s, 33.3 kW (max {f['riseB'].max():.1f} K)", fontsize=9.5, pad=4)
        ax2[i, 0].set_ylabel("y [mm]")
    for j in (0, 1):
        ax2[-1, j].set_xlabel("x [mm]")
    fig2.colorbar(im0, ax=ax2[:, 0], orientation="horizontal", shrink=0.85, label="mid-gap speed, 120 L/min [m/s]")
    fig2.colorbar(im1, ax=ax2[:, 1], orientation="horizontal", shrink=0.85, label="oil temperature rise [K]")
    out2 = os.path.join(projpaths.ROOT, "report", "phase1", "battery", "figs", "batt_inlet_compare.png")
    fig2.savefig(out2, dpi=160, bbox_inches="tight", pad_inches=0.08)
    print("wrote", out2)
