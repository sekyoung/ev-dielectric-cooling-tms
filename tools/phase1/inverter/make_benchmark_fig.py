"""Inverter benchmark figure: R''_j-f vs pumping power per inverter heat exchanger, ours vs production hardware.
Input results/phase1/inverter/benchmark_inverter.json (calc/phase1/inverter/benchmark_inverter.py). Writes figs/phase1/inverter/fig25_inverter_benchmark.png/.svg.
Run: .venv/bin/python tools/phase1/inverter/make_benchmark_fig.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = projpaths.ROOT
B = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter", "benchmark_inverter.json")))
BLUE, ORANGE, AQUA, GREY = "#2a78d6", "#eb6834", "#1baf7a", "#6b6b6b"

fig, ax = plt.subplots(figsize=(7.2, 4.6))
for key, col, lab in (("jetc_c24", BLUE, "ours: jetc gyroid (CFD, AC-110 65 °C)"),
                      ("pins_c24", AQUA, "ours: A + E pins (CFD, AC-110 65 °C)")):
    p = B["ours"][key]
    ax.plot([x["PP_inv_W"] for x in p], [x["R_jf"] for x in p], "-o", color=col, lw=2, ms=6, label=lab)
    for x in p:  # flow labels on both curves (jetc above for the low flow, below otherwise; A + E above, coloured like the curve)
        up = key != "jetc_c24" or x["flow_inv_lpm"] < 6
        ax.annotate(f"{x['flow_inv_lpm']:.0f} L/min", (x["PP_inv_W"], x["R_jf"]), textcoords="offset points",
                    xytext=(0, 9) if up else (0, -13), ha="center", fontsize=7.5, color=col)
for key, col in (("design_point_jetc", BLUE), ("design_point_pins", AQUA)):
    d = B["ours"][key]
    ax.plot(d["PP_inv_W"], d["R_jf"], "*", ms=15, color=col, mec="white", mew=1.2)
ax.plot([], [], "*", ms=12, color=BLUE, mec="white", label="ours: jetc design point, 10 L/min, core + 3.8 kPa manifold budget")
ax.plot([], [], "*", ms=12, color=AQUA, mec="white", label="ours: A + E design point, 10 L/min, core + 3.8 kPa manifold budget")
pr = B["nrel_ac110_prototype"]
ax.plot([x["PP"] for x in pr["points"]], [x["R_jf"] for x in pr["points"]], "s", ms=6, mfc="none", mec=GREY, mew=1.5,
        label="NREL AC-110 prototype, test 1–4 L/min (70 °C)")
ax.plot(pr["model_6lpm"]["PP"], pr["model_6lpm"]["R_jf"], "s", ms=6, color=GREY, label="NREL AC-110 prototype, model 6 L/min")
off = {"2012 Nissan LEAF": (6, 0), "2014 Honda Accord HEV": (6, 0), "2015 BMW i3": (6, 0),
       "Cree 400 A SiC + Wieland CP3009": (6, 2)}
for e in B["production"]:
    if not e["R_jf"]:
        continue
    ax.plot(e["PP"], e["R_jf"], "D", ms=7, color=ORANGE, mec="white", mew=1)
    ax.annotate(e["name"], (e["PP"], e["R_jf"]), textcoords="offset points", xytext=off[e["name"]], fontsize=8,
                va="center", color="#333")
ax.plot([], [], "D", ms=7, color=ORANGE, label="production inverters, WEG 50/50 10 L/min 65 °C (NREL)")
ax.set_xscale("log")
ax.set_yscale("log")
ax.set_xlim(0.003, 8)
ax.set_ylim(12, 160)
ax.set_yticks([15, 20, 30, 50, 70, 100, 150])
ax.get_yaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
ax.get_yaxis().set_minor_formatter(matplotlib.ticker.NullFormatter())
ax.set_xlabel("Pumping power per inverter heat exchanger, Δp·V̇ [W]")
ax.set_ylabel("R''$_{j\\text{-}f}$ = A$_{die}$(T$_{j,max}$ − T$_{in}$)/Q$_{die}$ [mm²K/W]")
ax.grid(True, which="major", color="#e3e3e3", lw=0.8)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.legend(fontsize=7.5, loc="upper left", frameon=False)
fig.tight_layout()
for ext in ("png", "svg"):
    fig.savefig(os.path.join(ROOT, "figs", "phase1", "inverter", f"fig25_inverter_benchmark.{ext}"), dpi=200)
print("figs/phase1/inverter/fig25_inverter_benchmark.png")
