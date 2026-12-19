"""Gyroid F on package E as a point next to A + E: T_j,max vs heat-sink dp (PR1 talk slide).

Numbers from results/phase1/inverter_deprecated/final_matrix.json (options A+E, F-2+E, F-1+E; F2_dp_alt = F-2 dp scaled to the Kemerli paper level).
F-2 + E: T_j from the conjugate CFD h_b ratio on A's model basis; dp bar = paper-level (F2_dp_alt) .. own CFD (dp).
F-1 + E: conjugate CFD (11-10), same bar (dp / the same F1_val factor); breaks the 1 mm particle rule (hollow marker).
Writes figs/team_brief/fig14_gyroid_point.png/.svg. Run: .venv/bin/python tools/team_brief/make_gyroid_point_fig.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = projpaths.ROOT
fm = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "final_matrix.json")))
o = {x["key"]: x for x in fm["options"]}
A, F2, F1 = o["A+E"], o["F-2+E"], o["F-1+E"]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})

fig, ax = plt.subplots(figsize=(5.6, 4.0))
ax.axhline(150, ls="--", c="#555", lw=1)
ax.text(0.2, 150.6, "target 150 °C", fontsize=8, color="#555")
ax.axvline(10, ls="--", c="#555", lw=1)
ax.text(9.85, 121, "cap 10 kPa", fontsize=8, color="#555", ha="right")

ax.plot(A["dp"] / 1e3, A["Tj"], "o", ms=9, c="#2a78d6", zorder=3)
ax.annotate(f"A + E (selected)\n{A['Tj']:.1f} °C, {A['dp']/1e3:.1f} kPa", (A["dp"] / 1e3, A["Tj"]),
            xytext=(8, 6), textcoords="offset points", fontsize=9)

lo, hi = fm["F2_dp_alt"] / 1e3, F2["dp"] / 1e3
ax.plot([lo, hi], [F2["Tj"]] * 2, c="#1baa7a", lw=2.2, zorder=2)
ax.plot([lo, lo], [F2["Tj"] - 0.6, F2["Tj"] + 0.6], c="#1baa7a", lw=2.2)
ax.plot(hi, F2["Tj"], "s", ms=9, c="#1baa7a", zorder=3)
ax.annotate(f"F-2 + E (gyroid, a = 2.5 mm)\n{F2['Tj']:.1f} °C; Δp {lo:.1f} (paper level) – {hi:.1f} (our CFD) kPa",
            (lo, F2["Tj"]), xytext=(-4, -26), textcoords="offset points", fontsize=8.5)

lo1, hi1 = lo * F1["dp"] / F2["dp"], F1["dp"] / 1e3          # same paper-level factor as F-2
ax.plot([lo1, hi1], [F1["Tj"]] * 2, c="#888", lw=1.6, zorder=2)
ax.plot([lo1, lo1], [F1["Tj"] - 0.6, F1["Tj"] + 0.6], c="#888", lw=1.6)
ax.plot(hi1, F1["Tj"], "s", ms=9, mfc="none", mec="#888", mew=1.6, zorder=3)
ax.annotate(f"F-1 + E (a = 1.6 mm): {F1['Tj']:.1f} °C; Δp {lo1:.1f} – {hi1:.1f} kPa\nbreaks the 1 mm rule",
            (lo1, F1["Tj"]), xytext=(-4, 8), textcoords="offset points", fontsize=8, color="#666")

ax.set_xlim(0, 11)
ax.set_ylim(120, 155)
ax.set_xlabel("Heat-sink Δp [kPa]  (same flow 3.33 L/min per module)")
ax.set_ylabel("T_j,max [°C]  (T_in = 65 °C)")
ax.set_title("Gyroid F vs pin fins A, both on ceramic-free Cu (E)", fontsize=10, loc="left")
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.grid(alpha=0.3)
fig.tight_layout()
for ext in ("png", "svg"):
    fig.savefig(os.path.join(ROOT, "figs", "team_brief", f"fig14_gyroid_point.{ext}"), dpi=200)
print("A+E", A["Tj"], A["dp"], "F-2+E", F2["Tj"], lo, hi, "F-1+E", F1["Tj"], F1["dp"])
