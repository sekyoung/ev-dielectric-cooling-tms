"""Model vs reference for every check of the Phase 1 model chain, grouped by which part of the chain the check tests.

Ratio = model resistance / reference resistance (for h checks: h_ref / h_model), so > 1 means the model is conservative.
  Convection only:               A pin bank h vs our CFD (results/phase1/inverter_deprecated/cfd_A_pinbank_m1.json); jets on pins: Osman thesis h_eff
                                 (CFD validated by his unit-cell test) vs our C1 h_b (results/phase1/inverter_deprecated/osman_thesis_check.json).
  Package conduction only:       our 3-D FD vs Osman thesis FEA of the same package at the same uniform HTC (8 cases).
  (The unit-cell R''_b-f comparison of osman_unitcell_check.json is not shown: its agreement came from compensating errors.)
  Lumped package chain:          Moreno 6 L/min (NREL validated model) and Moreno 2022 TPEL model (calc/model.validate_moreno);
                                 Osman module (power-module CFD, 11.8 mm2K/W) with the lumped stack (model.validate_osman).
  3-D FD design chain:           Osman module through the same FD chain as every design (tools/phase1/inverter_deprecated/make_process_numbers.py, O4).
All references are CFD, FEA or model values (the jet-on-pin CFD is validated by experiment). Band: +/-15 %.
Writes figs/phase1/inverter_deprecated/fig15_validation.png/.svg. Run: .venv/bin/python tools/phase1/inverter_deprecated/make_validation_fig.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import re
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = projpaths.ROOT
sys.path.insert(0, os.path.join(ROOT, "calc"))
import model as M  # noqa: E402

J = lambda n: json.load(open(projpaths.res(n + ".json")))
mac = dict(re.findall(r"\\newcommand\{\\pc(\w+)\}\{([^}]*)\}",
                      open(os.path.join(ROOT, "report", "phase1", "inverter_deprecated", "tables", "process_macros.tex")).read()))
num = lambda k: float(mac[k].replace("\\,", ""))

cfd, th = J("cfd_A_pinbank_m1"), J("osman_thesis_check")
BLUE, ORANGE, AQUA, YELLOW = "#2a78d6", "#eb6834", "#1baf7a", "#eda100"
fea = [x["ratio"] for x in th["fea"]]
rows = [  # (label, ratio or list of ratios, group colour, experimental?)
    ("Pin cross-flow (A), AC-110: $h$ vs our CFD", cfd["h_cfd"] / cfd["h_model"], BLUE, False),
    ("Jets on pins, WEG: $h$ vs Osman thesis (CFD validated by test)", th["conv"]["h_eff_thesis"] / th["conv"]["hb_model"], BLUE, False),
    ("Package, uniform $h$: our 3-D FD vs Osman thesis FEA (8 cases)", fea, AQUA, False),
    ("Moreno, AC-110, 6 L/min: NREL validated model", M.validate_moreno(6.0)["R"] / 17.4, ORANGE, False),
    ("Moreno 2022 TPEL, 4.1 L/min: NREL model", M.validate_moreno(4.1)["R"] / 21.2, ORANGE, False),
    ("Osman module (JEP), WEG: lumped chain", M.validate_osman()["model"] / 11.8, ORANGE, False),
    ("Osman module (JEP), WEG: 3-D FD chain", num("OsRfdBrief") / 11.8, YELLOW, False)]

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
fig, ax = plt.subplots(figsize=(7.8, 4.5))
ax.axvspan(0.85, 1.15, color="#e9e9e6", zorder=0)
ax.axvline(1.0, color="#777", lw=1, zorder=1)
for i, (lab, r, c, exp) in enumerate(rows[::-1]):
    rs = r if isinstance(r, list) else [r]
    lo, hi = min(rs + [1.0]), max(rs + [1.0])
    ax.plot([lo, hi], [i, i], color="#c9c9c4", lw=1, zorder=1)
    for x in rs:
        ax.plot(x, i, "o", ms=8 if len(rs) == 1 else 6, mfc=c if exp else "white", mec=c, mew=2, zorder=3)
    txt = (f"{100 * (min(rs) - 1):+.0f} to {100 * (max(rs) - 1):+.0f} %" if len(rs) > 1 else f"{100 * (rs[0] - 1):+.0f} %")
    edge = max(rs) if max(rs) >= 1 else min(rs)
    ax.text(edge + (0.035 if edge >= 1 else -0.035), i, txt, va="center", ha="left" if edge >= 1 else "right", fontsize=8, color="#333")
ax.set_yticks(range(len(rows)))
ax.set_yticklabels([r[0] for r in rows[::-1]])
ax.set_xlim(0.6, 2.05)
ax.set_xlabel("model / reference (resistance; >1 = model conservative)", fontsize=8.5)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
from matplotlib.lines import Line2D  # noqa: E402
ax.legend(handles=[Line2D([], [], marker="o", ls="", mfc="white", mec=BLUE, mew=2, label="convection only"),
                   Line2D([], [], marker="o", ls="", mfc="white", mec=AQUA, mew=2, label="package conduction only"),
                   Line2D([], [], marker="o", ls="", mfc="white", mec=ORANGE, mew=2, label="whole chain, lumped package"),
                   Line2D([], [], marker="o", ls="", mfc="white", mec=YELLOW, mew=2, label="whole chain, 3-D FD package")],
          loc="upper center", bbox_to_anchor=(0.3, -0.16), ncol=2, fontsize=7.5, frameon=False)
ax.text(1.0, len(rows) - 0.35, "±15 %", ha="center", fontsize=8, color="#555")
fig.tight_layout()
for ext in ("png", "svg"):
    fig.savefig(os.path.join(ROOT, "figs", "phase1", "inverter_deprecated", f"fig15_validation.{ext}"), dpi=200)
print("wrote figs/phase1/inverter_deprecated/fig15_validation.png;", ", ".join(f"{r[0][:30]} {r[1] if isinstance(r[1], list) else round(r[1], 2)}" for r in rows))
