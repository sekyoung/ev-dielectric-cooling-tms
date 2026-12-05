"""Heatmap of the weighted matrix of all options (results/phase1/inverter_deprecated/final_matrix.json, calc/phase1/inverter_deprecated/final_matrix.py), same style as
fig11_decision (tools/phase1/inverter_deprecated/make_phase15b_figs.py). Used on the PR1 talk slide "All options on one matrix" (11-10: replaces the
six-option slide and the table slide). Order: by baseline total, gated options last.
Writes figs/phase1/inverter_deprecated/fig12_final_matrix.png/.svg. Run: .venv/bin/python tools/phase1/inverter_deprecated/make_final_matrix_fig.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

ROOT = projpaths.ROOT
D = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "final_matrix.json")))
INK, INK2 = "#0b0b0b", "#52514e"
SEQ = LinearSegmentedColormap.from_list("seq", ["#f2f6fc", "#9dc0ee", "#2a78d6", "#0d3b80"])
plt.rcParams.update({"font.size": 9, "font.family": "DejaVu Sans", "axes.edgecolor": INK2, "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK2})
opts = {o["key"]: o for o in D["options"]}
ORDER = sorted(opts, key=lambda k: (not D["gates"][k], -D["totals"][k]))
LAB = {"A+E": "A + E\npin channel\nAC-110 (pick)", "E7": "E7\nsubcooled jets\nR-1336mzz(Z)",
       "M2-Z": "M2-Z\nmanifold, DBC\nR-1336mzz(Z)", "C1+E": "C1 + E\njets on pins\nAC-110",
       "F-2+E": "F-2 + E\ngyroid 2.5 mm\nAC-110", "A2-Z": "A2-Z\nA plate, DBC\nR-1336mzz(Z)",
       "C2+E": "C2 + E\nslot manifold\nAC-110", "B+E": "B + E\nflat jets\nAC-110", "F-1+E": "F-1 + E\ngyroid 1.6 mm\nAC-110",
       "D": "D\npin channel\nR245fa"}
crit = list(D["weights"])
names = {"Tjmax": "T_j,max", "uniformity": "die-to-die spread", "dp": "pressure drop", "clogging": "clogging",
         "manufacturing": "manufacturing", "insulation": "insulation", "cost": "cost / supply", "boiling": "boiling safety"}
M = np.array([[D["scores"][k][c] for k in ORDER] for c in crit], dtype=float)
fig, ax = plt.subplots(figsize=(12.5, 5.0))
ax.imshow(M, cmap=SEQ, vmin=1, vmax=5, aspect="auto")
for i in range(len(crit)):
    for j in range(len(ORDER)):
        v = M[i, j]
        ax.text(j, i, f"{v:.1f}", ha="center", va="center", fontsize=8.5, color="white" if v > 3.6 else INK)
ax.set_yticks(range(len(crit)))
ax.set_yticklabels([f"{names[c]}  ({D['weights'][c]:.3f})" for c in crit], fontsize=8.5)
ax.set_xticks(range(len(ORDER)))
ax.set_xticklabels([LAB[k] for k in ORDER], fontsize=8)
ax.xaxis.tick_top()
gate_txt = lambda k: ("gated\n(T_j > 175)" if opts[k]["Tj"] > 175 else "gated\n(1 mm rule)" if k == "F-1+E" else "gated\n(DOE pressure)")
for j, k in enumerate(ORDER):
    lab = f"{D['totals'][k]:.2f}" if D["gates"][k] else gate_txt(k)
    ax.text(j, len(crit) + 0.15, lab, ha="center", va="top", fontsize=9.5 if D["gates"][k] else 8, color=INK, weight="bold")
    ax.text(j, len(crit) + 0.95, f"wins {100 * D['win_share_random_weights'][k]:.0f} %", ha="center", va="top", fontsize=8,
            color=INK2)
ax.text(-0.62, len(crit) + 0.15, "weighted total", ha="right", va="top", fontsize=8.5, weight="bold")
ax.text(-0.62, len(crit) + 0.95, "random weights", ha="right", va="top", fontsize=8, color=INK2)
ax.axvline(sum(D["gates"].values()) - 0.5, color=INK2, lw=1.0, ls=(0, (3, 2)))
ax.set_ylim(len(crit) + 1.6, -0.5)
for s in ax.spines.values():
    s.set_visible(False)
ax.tick_params(length=0)
ax.set_title("All options on one matrix (scores 1–5; weights in brackets; gates: T_j ≤ 175 °C, DOE pressure, ≥ 1 mm passages, "
             "mean CHF margin ≥ 1)", fontsize=9, loc="left", pad=50)
for ext in ("png", "svg"):
    fig.savefig(os.path.join(ROOT, "figs", "phase1", "inverter_deprecated", f"fig12_final_matrix.{ext}"), dpi=200, bbox_inches="tight")
print("wrote figs/phase1/inverter_deprecated/fig12_final_matrix.png")
