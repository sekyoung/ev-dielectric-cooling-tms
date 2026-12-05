"""Figure for the family-priors draft: what the product families / physics predict that one datasheet does not state.
Reads results/phase2/component_remodel/family_priors.json (calc/phase2/component_remodel/family_priors.py) and writes
report/phase2/component_remodel/fp_family.png.  Run: .venv/bin/python tools/phase2/component_remodel/make_family_figs.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = projpaths.ROOT
D = json.load(open(os.path.join(ROOT, "results", "phase2", "component_remodel", "family_priors.json")))
OUT = os.path.join(ROOT, "report", "phase2", "component_remodel", "fp_family.png")
S = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]       # categorical slots 1-6, fixed order
INK, INK2, GRID = "#1a1a1a", "#6b6b6b", "#e6e6e6"
plt.rcParams.update({"font.size": 8.5, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
                     "axes.spines.top": False, "axes.spines.right": False, "lines.linewidth": 1.6,
                     "legend.frameon": False, "legend.fontsize": 7.2})
fig, ax = plt.subplots(2, 3, figsize=(13.0, 7.8))

# (a) Walther hold-out errors
a = ax[0, 0]
A = D["A_viscosity"]
lab = [f"{g} (0 °C)" for g in A["ampcool_0C"]] + [f"PAO {g.split()[1]} (−40 °C)" for g in A["pao_m40C"]]
err = [v["err"] * 100 for v in A["ampcool_0C"].values()] + [v["err"] * 100 for v in A["pao_m40C"].values()]
a.bar(range(len(err)), err, color=S[0], width=0.6)
for i, e in enumerate(err):
    a.text(i, e + (3.5 if e >= 0 else -9.5), f"{e:+.1f}%", ha="center", fontsize=6.8, color=INK)
a.set_xticks(range(len(err)))
a.set_xticklabels(lab, rotation=32, ha="right", fontsize=7.2)
a.set_ylabel("Walther 40/100 °C prediction error [%]")
a.set_title("(a) Viscosity: predict an unseen temperature", loc="left", fontsize=9.0, color=INK)
a.axhline(0, color=INK2, lw=0.8)
a.set_ylim(-18, 145)

# (b) gerotor slip vs viscosity
b = ax[0, 1]
B = D["B_gerotor"]
mu = np.array(B["slip_exponent"]["10.0"]["mu"]) * 1e3
sl = np.array(B["slip_lpm"]).mean(1)
aa = B["slip_exponent"]["10.0"]["a"]
b.loglog(mu, sl, "o", color=S[0], ms=6, label="Schumacher 2024, measured (5 bar)")
mm = np.geomspace(mu.min() * 0.8, mu.max() * 1.2)
c = np.exp(np.mean(np.log(sl) + aa * np.log(mu)))
b.loglog(mm, c * mm ** -aa, color=S[0], lw=1.4, label=f"fit: slip ∝ μ^−{aa:.2f} (current model)")
b.loglog(mm, sl[0] * (mm / mu[0]) ** -1, "--", color=S[1], lw=1.3, label="ideal laminar slip ∝ μ^−1")
for T, x, y in zip(B["fig7"]["T"], mu, sl):
    b.annotate(f"{T:.0f} °C", (x, y), textcoords="offset points", xytext=(5, 4), fontsize=7.0, color=INK2)
b.set_xlabel("oil viscosity μ [mPa·s]")
from matplotlib.ticker import ScalarFormatter, NullFormatter  # noqa: E402
for axis in (b.xaxis, b.yaxis):
    axis.set_major_formatter(ScalarFormatter())
    axis.set_minor_formatter(NullFormatter())
b.set_xticks([5, 10, 20, 50])
b.set_yticks([0.3, 0.5, 1, 2, 3])
b.set_ylabel("slip flow [L/min]")
b.set_title("(b) Gerotor slip vs viscosity", loc="left", fontsize=9.0, color=INK)
b.legend(loc="lower left", fontsize=7.2)

# (c) radiator family
cax = ax[0, 2]
R = D["D_radiator"]
for i, (s, pts) in enumerate(R["digitised"].items()):
    q = np.array(sorted(float(k) for k in pts))
    cax.plot(q, [pts[str(int(k)) if str(int(k)) in pts else str(k)] for k in q], color=S[i], lw=1.5, label=s)
cax.plot([10], [7.27], "x", color=INK, ms=7, mew=1.6)
cax.annotate("earlier UA 300 W/K basis\n= OK-ELD 4 curve at 10 L/min", (10, 7.27), xytext=(55, 2.8),
             fontsize=6.8, color=INK, arrowprops=dict(arrowstyle="-", color=INK2, lw=0.7))
st = R["curve_ends"]["OK-ELD 4.5"]["start"]
cax.plot([st[0]], [st[1]], "o", color=S[2], ms=5, mec="white", mew=1.0)
cax.annotate(f"OK-ELD 4.5 starts at {st[0]:.1f} L/min", (st[0], st[1]), xytext=(55, 11.8), fontsize=6.8, color=INK,
             arrowprops=dict(arrowstyle="-", color=INK2, lw=0.7))
cax.set_xlim(0, 185)
cax.set_xlabel("oil flow [L/min]")
cax.set_ylabel("heat dissipation at ΔT 40 K [kW]")
cax.set_title("(c) HYDAC OK-ELD radiators, sizes 2–6", loc="left", fontsize=9.0, color=INK)
cax.legend(loc="upper left", ncol=2, bbox_to_anchor=(0.0, 1.0))
cax.set_ylim(0, 40)

# (d) radiator UA used by the loop vs family estimate
d = ax[1, 0]
f = R["fits"]
UA_NOW = json.load(open(os.path.join(ROOT, "results", "phase2", "component_remodel", "component_models.json")))["radiator"]["fit"]["UA10"]
rows = [("prototype loop model", [f["phi0.8"]["ok_eld_45"]["10lpm_lam"]["UA_loop_model"]] * 2, S[1]),
        ("present loop model (used)", [UA_NOW] * 2, S[2]),
        ("catalogue basis, family fit", [min(v["ok_eld_45"]["10lpm_lam"]["UA_eff_test"] for v in f.values()),
                                         max(v["ok_eld_45"]["10lpm_lam"]["UA_eff_test"] for v in f.values())], S[0]),
        ("AC-110, laminar bound", [min(v["ok_eld_45"]["10lpm_lam"]["UA_eff_loop_basis"] for v in f.values()),
                                   max(v["ok_eld_45"]["10lpm_lam"]["UA_eff_loop_basis"] for v in f.values())], S[0]),
        ("AC-110, Re^m Pr^1/3 bound", [min(v["ok_eld_45"][k]["UA_eff_loop_basis"] for v in f.values() for k in ("10lpm_turb_nut20", "10lpm_turb_nut30")),
                                       max(v["ok_eld_45"][k]["UA_eff_loop_basis"] for v in f.values() for k in ("10lpm_turb_nut20", "10lpm_turb_nut30"))], S[0])]
for i, (l, (lo, hi), col) in enumerate(rows):
    d.barh(i, max(hi - lo, 6), left=lo if hi - lo >= 6 else lo - 3, height=0.5, color=col)
    d.text(hi + 8, i, f"{lo:.0f}" + (f"–{hi:.0f}" if hi - lo > 1 else "") + " W/K", va="center", fontsize=7.2, color=INK)
d.set_yticks(range(len(rows)), [r[0] for r in rows], fontsize=7.4)
d.invert_yaxis()
d.set_xlim(0, 660)
d.set_xlabel("OK-ELD 4.5 UA at 10 L/min [W/K]")
d.set_title("(d) Radiator UA: model vs family", loc="left", fontsize=9.0, color=INK)

# (e) chiller capacity vs refrigerant-side h
e = ax[1, 1]
E = D["E_chiller"]
for i, (k, lab) in enumerate((("full_10lpm_50C_Te5", "10 L/min, 50 °C in, T_evap 5 °C"), ("sizing_6lpm_50.4C_Te5", "6 L/min, 50.4 °C in (earlier sizing point), T_evap 5 °C"))):
    pts = sorted((float(h), r) for h, r in E[k]["cap_ratio"].items())
    e.plot([p[0] for p in pts], [p[1] for p in pts], "-o", color=S[i], ms=4, label=lab)
    e.plot([E[k]["h_cooper"]], [E[k]["cap_ratio"][f"{E[k]['h_cooper']:.0f}"]], "D", color=S[i], ms=7, mfc="white", mew=1.4)
    hs = 0.7 * E[k]["h_cooper"]                                      # superheat-zone allowance
    e.plot([hs], [E[k]["cap_ratio"][f"{hs:.0f}"]], "D", color=S[i], ms=7, mec="white")
e.axvline(3000, color=INK2, lw=0.8, ls=":")
e.text(3080, 1.065, "model default\n3000 W/(m²·K)", fontsize=6.8, color=INK2)
e.set_xlabel("refrigerant-side h [W/(m²·K)]   ◇ Cooper 1984, ◆ ×0.7 (superheat zone)")
e.set_ylabel("chiller capacity / default")
e.set_title("(e) Chiller: R-1234yf boiling h", loc="left", fontsize=9.0, color=INK)
e.legend(loc="lower right")

# (f) battery heat-law hold-out
g = ax[1, 2]
Fb = D["F_battery"]
ymax = 0.0
for i, (cell, lab) in enumerate((("BYD-Blade-2-0", "BYD Blade 2.0 (model)"), ("BYD-Blade-C102F", "BYD C102F (LFP)"), ("Tesla-4680", "Tesla 4680 (NMC)"))):
    r = Fb[cell]
    I, q = np.array(r["I"]), np.array(r["q"])
    Q = {"BYD-Blade-2-0": 140.88, "BYD-Blade-C102F": 140.0, "Tesla-4680": 22.5}[cell]
    ymax = max(ymax, float((q / Q).max()))
    h = r.get("holdout")
    if h:
        errs = ", ".join(f"{x*100:+.0f}%" for x in h["err"])
        lab += f" ({h['I_fit_max']/Q:.1f}C→×{max(h['ratio']):.2f}: {errs})"
        k = I > h["I_fit_max"] + 1e-6
        g.plot(I[k] / Q, q[k] / Q, "o", color=S[i], ms=8, mfc="white", mew=1.6)
    g.plot(I / Q, q / Q, "o-", color=S[i], ms=4, lw=1.2, label=lab)
g.set_xlabel("C-rate [1/h]")
g.set_ylabel("heat per Ah [W/Ah]")
g.set_ylim(0, ymax * 1.42)
g.set_title("(f) Battery heat law, hold-out test", loc="left", fontsize=9.0, color=INK)
g.legend(loc="upper left", fontsize=6.7, frameon=True, facecolor="white", edgecolor="none", framealpha=0.88)
g.text(0.98, 0.04, "open marker = held-out point", transform=g.transAxes, ha="right", fontsize=7.0, color=INK2)

fig.tight_layout()
fig.savefig(OUT, dpi=200)
print("->", os.path.relpath(OUT, ROOT))
