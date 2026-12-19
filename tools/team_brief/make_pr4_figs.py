"""PR4 talk figures (report/team_brief/2026_11_30_PR4/figs/):
  pr4_power_chain.png  battery power P_elec,tot vs shaft power P_mech per operating point, and where the difference goes
                       (results/phase1/total_design_deprecated/power_chain.json, calc/phase1/total_design_deprecated/power_chain.py)
  pr4_pump_head.png    drive-pump head by part and mode (slide-size sp3_head.png, data from make_small_parts_figs.head_rows)
  pr4_limits.png       DOE / USABC / own limits vs the loop's worst value (results/phase1/total_design_deprecated/phase2_loop.json, power_chain.json,
                       cfd_batt_sb2.json; values as quoted in report/phase1/total_design_deprecated/total_design_deprecated_notes.typ)
Run: .venv/bin/python tools/team_brief/make_pr4_figs.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = projpaths.ROOT
OUT = os.path.join(ROOT, "report", "team_brief", "2026_11_30_PR4", "figs")
os.makedirs(OUT, exist_ok=True)
J = lambda f: json.load(open(projpaths.res(f)))
PC, LOOP = J("power_chain.json"), J("phase2_loop.json")
INK, SUB, GRID, TRACK = "#1a1a1a", "#5a5a5a", "#d9d9d9", "#ececec"
BLUE, ORANGE, AQUA, YELLOW, MAGENTA = "#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": SUB, "axes.labelcolor": INK, "xtick.color": SUB,
                     "ytick.color": SUB, "font.family": "DejaVu Sans"})

# ---------------------------------------------------------------- 1. power chain
pts = [("55 kW, 25 °C", PC["integrated"]["cont_25"]), ("55 kW, 40 °C", PC["integrated"]["cont_40"]),
       ("100 kW, 25 °C", PC["integrated"]["peak_25"]), ("100 kW, 40 °C\n(sizing point)", PC["integrated"]["peak_40"]),
       ("150 kW, 40 °C\n(10 L/min)", PC["integrated"]["p150_40"]),
       ("turbo 150 kW, 40 °C\n(20 L/min, long)", PC["integrated"]["turbo_long_40"])]
c = PC["cold_m20"]["R_wu2021"]  # -20 C, 55 kW, cabin heating 3.7 kW, DCIR x4.33 (calc/phase1/total_design_deprecated/power_chain.py)
eta_inv = PC["assumptions"]["eta_inv"]
cold = {"P_elec_tot": c["P_elec_tot"], "P_mech": c["P_mech"], "Q_mot": c["P_ac"] - c["P_mech"],
        "Q_inv": c["P_ac"] / eta_inv - c["P_ac"], "P_aux": c["P_aux"], "P_cab": c["P_cab"]}
pts.append(("55 kW, −20 °C\n(cold start)", cold))
labels = [p[0] for p in pts][::-1]
rows = [p[1] for p in pts][::-1]
segs = [("motor loss", "Q_mot", ORANGE), ("inverter loss", "Q_inv", AQUA),
        ("thermal aux (compressor, pump, fan)", "P_aux", YELLOW), ("cabin A/C or heating", "P_cab", MAGENTA)]

fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.0, 3.9), gridspec_kw={"width_ratios": [1.0, 1.15], "wspace": 0.08})
y = range(len(rows))
a1.barh([i + 0.19 for i in y], [r["P_elec_tot"] / 1e3 for r in rows], height=0.36, color="#9a9a9a", label="battery $P_{elec,tot}$")
a1.barh([i - 0.19 for i in y], [r["P_mech"] / 1e3 for r in rows], height=0.36, color=BLUE, label="shaft $P_{mech}$")
for i, r in zip(y, rows):
    a1.text(r["P_elec_tot"] / 1e3 + 2, i + 0.19, f"{r['P_elec_tot'] / 1e3:.1f}", va="center", fontsize=7, color=SUB)
    a1.text(r["P_mech"] / 1e3 + 2, i - 0.19, f"{r['P_mech'] / 1e3:.1f}", va="center", fontsize=7, color=INK)
a1.set_yticks(list(y)); a1.set_yticklabels(labels, fontsize=7.6)
a1.set_xlim(0, 190); a1.set_xlabel("power [kW]")
a1.legend(loc="lower right", fontsize=7, frameon=False)
a1.set_title("(a) battery power vs shaft power", loc="left", fontsize=8.5, color=INK)

left = [0.0] * len(rows)
for name, k, col in segs:
    w = [r[k] / 1e3 for r in rows]
    a2.barh(list(y), w, left=left, height=0.6, color=col, edgecolor="white", linewidth=1.0, label=name)
    left = [l + v for l, v in zip(left, w)]
for i, r in zip(y, rows):
    a2.text(left[i] + 0.2, i, f"$P_{{mech}}/P_{{elec,tot}}$ = {r['P_mech'] / r['P_elec_tot']:.3f}", va="center",
            fontsize=7, color=INK)
a2.set_yticks(list(y)); a2.set_yticklabels([])
a2.set_xlim(0, 24); a2.set_xlabel("$P_{elec,tot} - P_{mech}$ [kW]")
a2.legend(loc="upper center", fontsize=6.8, frameon=False, ncol=2, bbox_to_anchor=(0.5, -0.13))
a2.set_title("(b) where the difference goes", loc="left", fontsize=8.5, color=INK)
for ax in (a1, a2):
    ax.grid(axis="x", color=GRID, lw=0.6); ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
fig.text(0.01, -0.12, "Integrated loop; η_inv 0.98, η_mot 0.95 [S3], DC/DC 0.93, cabin A/C 1.5 kW at 40 °C, heating 3.7 kW at −20 °C; "
         "calc/phase1/total_design_deprecated/power_chain.py → results/phase1/total_design_deprecated/power_chain.json", fontsize=6.3, color=SUB)
fig.savefig(os.path.join(OUT, "pr4_power_chain.png"), dpi=220, bbox_inches="tight")
plt.close(fig)

# ---------------------------------------------------------------- 2. limits checklist
best = LOOP["best"]
drive = list(best.values())
turbo = LOOP["turbo"]
cfd = J("cfd_batt_sb2.json")
cold_rule = PC["cold_rule"]


def worst(key, sub=None):
    vals = [(b[sub][key] if sub else b[key]) for b in drive]
    return max(vals)


fc_core = cfd["batt_sb2_gap_fc"]["T_core_max_C"]
# (label, value, limit, unit, source of limit, where the worst value occurs)
L = [
    ("Coolant flow, drive", 10.0, 10.0, "L/min", "DOE", "all drive points (turbo 20: our extension)"),
    ("Inverter Δp", worst("inverter", "dp") / 1e3, 13.8, "kPa", "DOE 2 psi", "core 0.86 + manifold reserve 3.8"),
    ("Motor spray Δp", worst("motor_spray", "dp") / 1e3, 13.8, "kPa", "DOE 2 psi", "capped by the split valve; cold start held at 13.8"),
    ("Inverter inlet pressure", cold_rule["dp_outlet"] / 1e3, 172.4, "kPa", "DOE 25 psi", "−20 °C start (drive ≤ 51, turbo 133)"),
    ("Inverter inlet T", worst("T_inv_in"), 85.0, "°C", "DOE", "100 kW, 40 °C"),
    ("Motor coolant outlet T", worst("T_mot_out"), 100.0, "°C", "ours [S12]", "55 kW, 40 °C (low branch flow)"),
    ("Inverter T_j, 100 kW", best["peak_40"]["Tj_inv"], 150.0, "°C", "our target", "sizing point"),
    ("Inverter T_j, 150 kW @ 10 L/min", best["p150_40"]["Tj_inv"], 175.0, "°C", "SiC absolute", "DOE peak (turbo 20 L/min: 140.1)"),
    ("Cell surface, drive", worst("T_surf_max", "battery"), 65.0, "°C", "USABC", "100 kW taken as steady"),
    ("Cell core, 4.8 C fast charge", fc_core, 65.0, "°C", "USABC", "CHT CFD, 120 L/min, 30 °C inlet"),
]
fig, ax = plt.subplots(figsize=(8.6, 4.4))
n = len(L)
for i, (lab, v, lim, u, src, where) in enumerate(L):
    yy = n - 1 - i
    f = v / lim
    ax.barh(yy, 1.0, height=0.66, color=TRACK)
    col = ORANGE if f > 0.95 else BLUE
    ax.barh(yy, f, height=0.66, color=col)
    ax.text(-0.02, yy + 0.12, lab, ha="right", va="center", fontsize=9.5, color=INK)
    ax.text(-0.02, yy - 0.27, f"{src} · {where}", ha="right", va="center", fontsize=6.6, color=SUB)
    ax.text(1.03, yy, f"{v:.1f} / {lim:g} {u}", va="center", fontsize=9.5, color=INK, fontweight="bold")
ax.axvline(1.0, color=INK, lw=1.0)
ax.set_xlim(0, 1.0); ax.set_ylim(-0.6, n - 0.4)
ax.set_xticks([]); ax.set_yticks([])
for s_ in ax.spines.values():
    s_.set_visible(False)
ax.text(1.0, n - 0.3, "limit", ha="center", fontsize=8, color=INK)
fig.text(0.01, -0.02, "Bar = worst value ÷ limit (own unit). Blue < 95 %; orange ≥ 95 % = at the limit (set by control, or a weak spot). "
         "Worst of the six drive points (55/100/150 kW × 25/40 °C) unless noted.\nresults/phase2_loop.json, power_chain.json, "
         "cfd_batt_sb2.json; tools/team_brief/make_pr4_figs.py", fontsize=6.3, color=SUB)
fig.savefig(os.path.join(OUT, "pr4_limits.png"), dpi=220, bbox_inches="tight")
plt.close(fig)
print("wrote", OUT)

# ---------------------------------------------------------------- 3. pump head (slide-size version of sp3_head.png)
import sys
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "calc"))
import make_small_parts_figs as SPF  # noqa: E402  (same data as report/phase1/small_parts/sp3_head.png)
import small_parts as SP  # noqa: E402

rows, parts = SPF.head_rows()
short = {"battery": "battery", "inverter": "inverter", "piping": "lines 6 m", "filter": "filter F2",
         "strainer": "strainer F1", "branch": "branch: chiller side (warm) / motor spray + V3 (cold)"}
labels = ["drive 100 kW, 40 °C\n10 L/min", "turbo 150 kW, 40 °C\n20 L/min", "cold start −20 °C\n6.2 L/min"]
fig, ax = plt.subplots(figsize=(7.6, 3.4))
for i, ((_, d), lab) in enumerate(zip(rows, labels)):
    y, left = len(rows) - 1 - i, 0.0
    for k, _, c in parts:
        w = d[k] / 1e3
        ax.barh(y, w, left=left, height=0.62, color=c, edgecolor="white", linewidth=1.5)
        if w > 9:
            ax.text(left + w / 2, y, f"{w:.0f}", ha="center", va="center", fontsize=9, color=INK)
        left += w
    ax.text(left + 2, y, f"{left:.0f} kPa", va="center", fontsize=10.5, color=INK, weight="bold")
ax.axvline(SP.P_RELIEF / 1e3, color=INK, lw=1.0, ls="--")
ax.text(SP.P_RELIEF / 1e3 - 1.5, 2.42, "relief V4\n170 kPa", fontsize=8.5, color=INK, va="top", ha="right")
ax.set_yticks(range(len(rows)), labels[::-1], fontsize=10)
ax.set_xlim(0, 200)
ax.set_xlabel("drive-pump head [kPa]", fontsize=10)
ax.tick_params(axis="x", labelsize=9)
ax.grid(True, axis="x", color=GRID, lw=0.5); ax.set_axisbelow(True)
for s_ in ("top", "right"):
    ax.spines[s_].set_visible(False)
hs = [plt.Rectangle((0, 0), 1, 1, color=c) for _, _, c in parts]
ax.legend(hs, [short[k] for k, _, _ in parts], ncol=3, frameon=False, fontsize=8.5, loc="upper center",
          bbox_to_anchor=(0.42, -0.2))
fig.savefig(os.path.join(OUT, "pr4_pump_head.png"), dpi=220, bbox_inches="tight")
plt.close(fig)
print("wrote pr4_pump_head.png")
