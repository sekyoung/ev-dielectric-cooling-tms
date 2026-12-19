"""Battery benchmark figure: cold-plate effectiveness vs cooling power (Goswami & Guggari 2022 metrics), ours vs an
industry-typical cold plate. Input results/phase1/battery/benchmark_battery.json (calc/phase1/battery/benchmark_battery.py).
Writes figs/phase1/battery/fig26_battery_benchmark.png/.svg.  Run: .venv/bin/python tools/phase1/battery/make_batt_benchmark_fig.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = projpaths.ROOT
B = json.load(open(os.path.join(ROOT, "results", "phase1", "battery", "benchmark_battery.json")))["cases"]
BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
style = {  # name -> (colour, marker, label builder(r), offset)
    "Boyd typical cold plate (baseline)": (ORANGE, "D", lambda r: f"Boyd plate, baseline\n{r['Q_W']/1e3:.0f} kW, {r['flow_lpm']:.0f} L/min EG-water", (8, -4)),
    "Boyd typical cold plate (fins, 5 mm pitch)": (ORANGE, "D", lambda r: "Boyd plate, fins", (8, 4)),
    "Ours: immersion, drive 55 kW": (BLUE, "o", lambda r: f"ours: immersion, drive\n{r['Q_W']/1e3:.2f} kW, {r['flow_lpm']:.0f} L/min", (8, -2)),
    "Ours: immersion, 4.8 C fast charge": (BLUE, "s", lambda r: f"ours: immersion, 4.8 C\n{r['Q_W']/1e3:.1f} kW, {r['flow_lpm']:.0f} L/min", (-8, 12)),
    "Our cold-plate baseline, 4.8 C fast charge": (AQUA, "s", lambda r: f"our cold-plate CFD, 4.8 C\n{r['Q_W']/1e3:.1f} kW, {r['flow_lpm']:.0f} L/min", (8, 0)),
}
fig, ax = plt.subplots(figsize=(7.2, 4.5))
for r in B:
    col, mk, lab_fn, off = style[r["name"]]
    ax.plot(r["P_W"], r["eps"], mk, ms=9, color=col, mec="white", mew=1.2)
    ax.annotate(lab_fn(r), (r["P_W"], r["eps"]), textcoords="offset points", xytext=off, fontsize=8.4, color="#222",
                ha="right" if off[0] < 0 else "left", va="center")
ax.plot([], [], "o", color=BLUE, label="ours: AC-110 immersion (model / CFD)")
ax.plot([], [], "s", color=AQUA, label="ours: bottom cold plate in AC-110 (CFD baseline)")
ax.plot([], [], "D", color=ORANGE, label="industry-typical Al cold plate (supplier CFD, Boyd 2022)")
ax.set_xscale("log")
ax.set_xlim(0.02, 300)
ax.set_ylim(0, 1.0)
ax.set_xlabel("Cooling power P = Δp·V̇ (pack incl. manifold; plates: plate only) [W]")
ax.set_ylabel("Effectiveness ε = (T$_{out}$ − T$_{in}$)/(T$_{surf,max}$ − T$_{in}$)")
ax.grid(True, which="major", color="#e3e3e3", lw=0.8)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.legend(fontsize=7.5, loc="lower right", frameon=False)
fig.tight_layout()
for ext in ("png", "svg"):
    fig.savefig(os.path.join(ROOT, "figs", "phase1", "battery", f"fig26_battery_benchmark.{ext}"), dpi=200)
print("figs/phase1/battery/fig26_battery_benchmark.png")
