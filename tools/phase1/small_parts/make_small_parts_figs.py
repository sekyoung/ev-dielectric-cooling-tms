"""Figures for report/phase1/small_parts/small_parts_notes.typ (D69, 2026-11-29).

sp1_layout.png      where every small part sits in the integrated loop and the fast-charge branch (schematic, not to scale)
sp2_dp_curves.png   dp vs flow of F2 / V1 port / V3 / F1 at 30 C and -20 C (calc/phase1/small_parts/small_parts.py, datasheets)
sp3_head.png        where the pump head goes: drive 100 kW / 40 C, turbo 150 kW / 40 C (results/phase1/total_design_deprecated/phase2_loop.json) and cold
                    start -20 C at the relief-limited flow (calc/phase1/total_design_deprecated/power_chain.py terms, results/phase1/total_design_deprecated/power_chain.json)
sp4_v3_elements.png AMOT model E element ranges (datasheet p. 9) vs the motor-outlet band of the loop
sp5_v3_candidates.png  the three V3 candidates: product photos (report/phase1/small_parts/photos/, maker pages/datasheets) + key data
sp6_v3_scores.png      weighted score contributions per candidate (results/phase1/small_parts/v3_selection.json, calc/phase1/small_parts/v3_selection.py)
sp7_v3_final.png       the selected V3: photo, port assignment / fail-safe, key data for the total design
sp8_v5_candidates.png, sp9_v5_scores.png, sp10_v5_final.png   the same for the V5 check valve (results/phase1/small_parts/v5_selection.json)
Colours: dataviz reference palette (categorical slots 1-6, validated light mode; every mark is labelled directly).
Writes report/phase1/small_parts/*.png.  Run: .venv/bin/python tools/phase1/small_parts/make_small_parts_figs.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle

ROOT = projpaths.ROOT
sys.path.insert(0, os.path.join(ROOT, "calc"))
import small_parts as SP

OUT = os.path.join(ROOT, "report", "phase1", "small_parts")
INK, SUB, GRID = "#1a1a1a", "#5a5a5a", "#d9d9d9"
BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN = "#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": SUB, "axes.labelcolor": INK, "xtick.color": SUB,
                     "ytick.color": SUB, "font.family": "DejaVu Sans"})
R = json.load(open(os.path.join(ROOT, "results", "phase1", "total_design_deprecated", "phase2_loop.json")))


def style(ax):
    ax.grid(True, color=GRID, lw=0.5)
    ax.spines[["top", "right"]].set_visible(False)


def save(fig, name):
    p = os.path.join(OUT, name)
    fig.savefig(p, dpi=220)
    plt.close(fig)
    print(p)


# ---- sp1: layout ------------------------------------------------------------------------------------------------
def layout():
    fig, ax = plt.subplots(figsize=(7.6, 4.9))
    ax.set_xlim(0, 17)
    ax.set_ylim(-1.6, 8.6)
    ax.axis("off")
    CAT = {"valve": ORANGE, "filter": AQUA, "tank": BLUE, "sensor": MAGENTA}

    def line(pts, **kw):
        xs, ys = zip(*pts)
        ax.plot(xs, ys, color=kw.get("c", INK), lw=kw.get("lw", 1.4), ls=kw.get("ls", "-"), zorder=1)

    def arrow(x0, y0, x1, y1, c=INK):
        ax.annotate("", (x1, y1), (x0, y0), arrowprops=dict(arrowstyle="-|>", color=c, lw=1.2, mutation_scale=9), zorder=2)

    def big(x, y, w, h, txt):
        ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                    fc="#f2f2f2", ec=INK, lw=1.0, zorder=3))
        ax.text(x, y, txt, ha="center", va="center", fontsize=7.5, color=INK, zorder=4)

    def small(x, y, tag, cat, w=0.75, h=0.5, sub=None, subpos="above"):
        ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.01,rounding_size=0.08",
                                    fc="white", ec=CAT[cat], lw=2.0, zorder=3))
        ax.text(x, y, tag, ha="center", va="center", fontsize=7.5, weight="bold", color=INK, zorder=4)
        if sub:
            dy = h / 2 + 0.12
            ax.text(x, y + dy if subpos == "above" else y - dy, sub, ha="center",
                    va="bottom" if subpos == "above" else "top", fontsize=6.3, color=SUB, zorder=4)

    def sensor(x, y, tag):
        ax.add_patch(Circle((x, y), 0.19, fc="white", ec=MAGENTA, lw=1.6, zorder=5))
        ax.text(x, y, tag, ha="center", va="center", fontsize=5.6, color=INK, zorder=6)

    def bleed(x, y):
        ax.plot([x], [y], marker="v", ms=6, color=ORANGE, mec="white", mew=0.8, zorder=6)

    Y, YU, YL, YB, YF = 6.0, 7.5, 4.6, 2.3, 0.3
    # main drive path
    line([(1.0, YB), (0.6, YB), (0.6, Y), (1.0, Y)])
    small(1.4, Y, "T", "tank", w=0.8, h=0.75, sub="tank 6 L\n(level switch)")
    line([(1.8, Y), (2.5, Y)]); small(2.85, Y, "F1", "filter", sub="strainer")
    line([(3.2, Y), (3.75, Y)]); big(4.25, Y, 1.0, 0.75, "drive\npump")
    line([(4.75, Y), (6.2, Y)])
    # relief V4 back to the pump suction
    line([(5.15, Y), (5.15, Y - 1.0), (3.45, Y - 1.0), (3.45, Y)])
    small(4.3, Y - 1.0, "V4", "valve", sub="relief 1.7 bar", subpos="below")
    sensor(5.15, Y + 0.45, "P"); line([(5.15, Y), (5.15, Y + 0.26)], lw=0.8)
    small(6.55, Y, "F2", "filter", sub="10 µm, Δp ind.")
    line([(6.9, Y), (7.55, Y)]); sensor(7.25, Y - 0.45, "T"); line([(7.25, Y), (7.25, Y - 0.26)], lw=0.8)
    big(8.45, Y, 1.7, 0.85, "inverter\n(jetc + E)"); bleed(8.45, Y + 0.5)
    line([(9.3, Y), (9.95, Y)]); small(10.3, Y, "V1", "valve")
    ax.text(10.75, Y - 0.32, "split x", ha="left", va="top", fontsize=6.3, color=SUB)
    # motor / radiator branch
    line([(10.3, Y + 0.25), (10.3, YU), (10.9, YU)])
    big(11.6, YU, 1.3, 0.7, "motor\n(spray)")
    line([(12.25, YU), (12.85, YU)]); sensor(12.55, YU - 0.45, "T"); line([(12.55, YU), (12.55, YU - 0.26)], lw=0.8)
    small(13.2, YU, "V3", "valve", sub="radiator bypass")
    line([(13.55, YU), (14.05, YU)]); big(14.75, YU, 1.3, 0.7, "radiator"); bleed(14.75, YU + 0.4)
    line([(15.4, YU), (16.2, YU), (16.2, YB)])
    sensor(15.8, YU + 0.42, "T"); line([(15.8, YU), (15.8, YU + 0.23)], lw=0.8)
    line([(13.2, YU - 0.25), (13.2, YU - 0.8), (16.2, YU - 0.8)], ls=(0, (3, 2)))
    ax.text(14.75, YU - 0.95, "warm-up bypass", ha="center", va="top", fontsize=6.3, color=SUB)
    # chiller branch
    line([(10.3, Y - 0.25), (10.3, YL), (13.95, YL)])
    big(14.75, YL, 1.6, 0.7, "chiller")
    line([(15.55, YL), (16.2, YL)]); sensor(15.85, YL + 0.42, "T"); line([(15.85, YL), (15.85, YL + 0.23)], lw=0.8)
    ax.text(14.75, YL - 0.45, "refrigerant loop (separate)", ha="center", va="top", fontsize=6.3, color=SUB)
    # battery return
    line([(16.2, YB), (11.6, YB)]); sensor(13.6, YB + 0.42, "T"); line([(13.6, YB), (13.6, YB + 0.23)], lw=0.8)
    big(9.6, YB, 4.0, 0.9, "battery pack (immersion)"); bleed(7.9, YB + 0.55)
    line([(7.6, YB), (1.0, YB)]); sensor(6.2, YB + 0.42, "T"); line([(6.2, YB), (6.2, YB + 0.23)], lw=0.8)
    for x0, y0, x1, y1 in ((2.0, YB, 1.3, YB), (16.2, 3.6, 16.2, 3.2), (5.6, Y, 5.9, Y), (9.4, Y, 9.7, Y)):
        arrow(x0, y0, x1, y1)
    # fast-charge branch
    FC = "#7a7a7a"
    line([(5.0, YB), (5.0, YF), (14.5, YF), (14.5, YB)], c=FC, lw=1.6)
    small(5.0, 1.3, "V2", "valve")
    small(14.5, 1.3, "V2", "valve")
    for xv in (5.0, 14.5):
        ax.text(xv + 0.48, 1.3, "NC", ha="left", va="center", fontsize=6.3, color=SUB)
    small(6.2, YF, "F3", "filter")
    big(7.9, YF, 1.6, 0.6, "eP80\npump")
    sensor(10.6, YF, "FM")
    big(12.4, YF, 1.6, 0.6, "FC HX")
    line([(12.4, YF - 0.3), (12.4, -0.95)], c=FC, ls=(0, (3, 2)))
    small(12.4, -1.15, "C", "valve", w=0.6, h=0.4)
    ax.text(12.85, -1.15, "dry-break coupling →\nstation coolant", ha="left", va="center", fontsize=6.3, color=SUB)
    ax.text(5.15, -0.6, "fast-charge loop, Track 1 (only while charging; drive pump stopped)", ha="left", va="top",
            fontsize=6.5, color=SUB)
    arrow(10.95, YF, 11.4, YF, c=FC)
    # legend
    lx, ly = 0.3, 8.35
    for i, (lab, c) in enumerate((("valve", ORANGE), ("filter / strainer", AQUA), ("tank", BLUE),
                                  ("sensor (T temperature, P pressure, FM flow)", MAGENTA))):
        x = lx + [0, 1.4, 3.8, 5.0][i]
        ax.add_patch(FancyBboxPatch((x, ly - 0.15), 0.32, 0.3, boxstyle="round,pad=0.01,rounding_size=0.05",
                                    fc="white", ec=c, lw=2.0))
        ax.text(x + 0.45, ly, lab, va="center", fontsize=6.8, color=INK)
    ax.plot([11.9], [ly], marker="v", ms=6, color=ORANGE, mec="white")
    ax.text(12.1, ly, "V6 bleed point", va="center", fontsize=6.8, color=INK)
    fig.tight_layout(pad=0.2)
    save(fig, "sp1_layout.png")


# ---- sp2: dp curves ------------------------------------------------------------------------------------------------
def dp_curves():
    import numpy as np
    v = np.linspace(0.5, 22, 90)
    fig, axs = plt.subplots(1, 2, figsize=(7.4, 3.0))
    items = (("F2 filter (HYDAC LF 30)", lambda q, T: SP.dp_filter(q, T)[0], AQUA),
             ("V1 one port (Kv 6.1)", lambda q, T: SP.dp_kv(q, SP.KV_V1, T), ORANGE),
             ("V3 through port (Kv 3.35)", lambda q, T: SP.dp_kv(q, SP.KV_V3, T), YELLOW),
             ("F1 strainer (budget)", lambda q, T: SP.dp_f1(q, T), BLUE))
    for ax, T, vmax in ((axs[0], 30.0, 22), (axs[1], -20.0, 10)):
        vv = v[v <= vmax]
        ends = []
        for lab, f, c in items:
            y = [f(q, T) / 1e3 for q in vv]
            ax.plot(vv, y, color=c, lw=2.0)
            ends.append([y[-1], lab.split(" (")[0]])
        ends.sort()
        gap = 0.075 * max(e[0] for e in ends)          # declutter the end labels
        for i in range(1, len(ends)):
            ends[i][0] = max(ends[i][0], ends[i - 1][0] + gap)
        for y, lab in ends:
            ax.text(vv[-1] + 0.2, y, lab, fontsize=7, color=INK, va="center")
        style(ax)
        ax.set_xlim(0, vmax * 1.28)
        ax.set_ylim(bottom=0)
        ax.set_xlabel("flow through the part [L/min]")
    axs[0].set_title("AC-110 at 30 °C (warm drive)", fontsize=9, loc="left", color=INK)
    axs[1].set_title("AC-110 at −20 °C (cold start)", fontsize=9, loc="left", color=INK)
    axs[0].set_ylabel("Δp [kPa]")
    for q, lab in ((10, "drive"), (20, "turbo")):
        axs[0].axvline(q, color=SUB, lw=0.7, ls=":")
        axs[0].text(q, axs[0].get_ylim()[1] * 0.97, lab, fontsize=7, color=SUB, ha="right", va="top", rotation=90)
    vcold = json.load(open(os.path.join(ROOT, "results", "phase1", "total_design_deprecated", "power_chain.json")))["cold_rule"]["V_lpm"]
    axs[1].axvline(vcold, color=SUB, lw=0.7, ls=":")
    axs[1].text(vcold, axs[1].get_ylim()[1] * 0.97, f"cold flow {vcold:.2f}", fontsize=7, color=SUB, ha="right", va="top",
                rotation=90)
    fig.text(0.01, 0.01, "F2 = housing + element (HYDAC sizing formula, element ∝ viscosity); V1/V3 Kv with the AMOT viscosity "
             "factor; F1 5 kPa at 10 L/min, −20 °C (assumed)", fontsize=6.5, color=SUB)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    save(fig, "sp2_dp_curves.png")


# ---- sp3: where the pump head goes --------------------------------------------------------------------------------
def head_rows():
    """Pump-head terms per mode [Pa] and the part legend (also used by tools/team_brief/make_pr4_figs.py)."""
    dpd, dpt = R["best"]["peak_40"]["dp"], R["turbo"]["turbo_40"]["dp"]

    def warm(d):
        return dict(battery=d["battery"], inverter=d["inverter"], piping=d["piping"],
                    branch=d["branch_chiller"], filter=d["filter"], strainer=d["strainer"])
    cr = json.load(open(os.path.join(ROOT, "results", "phase1", "total_design_deprecated", "power_chain.json")))["cold_rule"]
    vc, xm = cr["V_lpm"], cr["x_motor"]
    r = vc / 10.0
    # calc/phase1/total_design_deprecated/power_chain.py cold path (rule D75): laminar ~V, turbulent ~V^2 terms at -20 C; parallel branch = motor side
    # (spray at 13.8 kPa + V1 + V3; the idle chiller branch has the same dp)
    cold = dict(battery=4.2e3 * r, inverter=36.5e3 * r + 4.0e3 * r * r, piping=88.7e3 * r + 2.9e3 * r * r,
                branch=cr["dp_spray"] + SP.dp_kv(xm * vc, SP.KV_V1, -20.0) + SP.dp_kv(xm * vc, SP.KV_V3, -20.0),
                filter=SP.dp_filter(vc, -20.0)[0], strainer=SP.dp_f1(vc, -20.0))
    rows = [("drive 100 kW, 40 °C\n10 L/min", warm(dpd)), ("turbo 150 kW, 40 °C\n20 L/min", warm(dpt)),
            (f"cold start −20 °C\n{vc:.2f} L/min (spray-limited, D75)", cold)]
    parts = [("battery", "battery", BLUE), ("inverter", "inverter", ORANGE), ("piping", "lines 6 m", YELLOW),
             ("branch", "parallel branch incl. V1 (warm: chiller side; cold: motor spray 13.8 kPa + V3)", GREEN), ("filter", "filter F2", AQUA),
             ("strainer", "strainer F1", MAGENTA)]
    return rows, parts


def head():
    rows, parts = head_rows()
    fig, ax = plt.subplots(figsize=(7.4, 2.9))
    for i, (lab, d) in enumerate(rows):
        y, left = len(rows) - 1 - i, 0.0
        for k, _, c in parts:
            w = d[k] / 1e3
            ax.barh(y, w, left=left, height=0.55, color=c, edgecolor="white", linewidth=1.5)
            if w > 7:
                ax.text(left + w / 2, y, f"{w:.0f}", ha="center", va="center", fontsize=7, color=INK)
            left += w
        ax.text(left + 2, y, f"{left:.0f} kPa", va="center", fontsize=8, color=INK, weight="bold")
    ax.axvline(SP.P_RELIEF / 1e3, color=INK, lw=1.0, ls="--")
    ax.text(SP.P_RELIEF / 1e3 + 1.5, 2.45, "relief V4 170 kPa\n(pump outlet)", fontsize=7, color=INK, va="top")
    ax.set_yticks(range(len(rows)), [r[0] for r in rows][::-1], fontsize=8)
    ax.set_xlim(0, 215)
    ax.set_xlabel("pump head [kPa]")
    ax.grid(True, axis="x", color=GRID, lw=0.5)
    ax.spines[["top", "right"]].set_visible(False)
    hs = [plt.Rectangle((0, 0), 1, 1, color=c) for _, _, c in parts]
    ax.legend(hs, [p[1] for p in parts], ncol=2, frameon=False, fontsize=7, loc="upper center",
              bbox_to_anchor=(0.45, -0.22))
    fig.tight_layout()
    save(fig, "sp3_head.png")


# ---- sp4: AMOT element ranges vs the motor-outlet band ---------------------------------------------------------
def v3_elements():
    # AMOT model E datasheet 0820rev16 p. 9: code, crack-open, full-open, max continuous [C]
    E = [("085", 26, 33, 65), ("095", 30, 40, 50), ("100", 33, 42, 75), ("110", 38, 47, 82), ("120", 44, 55, 88),
         ("130", 49, 60, 95), ("140", 54, 66, 99), ("150", 60, 71, 104), ("160", 66, 77, 110), ("170", 72, 82, 115),
         ("175", 77, 85, 115), ("180", 79, 87, 118), ("190", 85, 93, 118), ("205", 93, 103, 110), ("237", 107, 123, 123)]
    warm = [R["best"][k]["T_mot_out"] for k in R["best"]]
    lo, hi = min(warm), max(warm)
    fig, ax = plt.subplots(figsize=(7.4, 3.6))
    ax.axvspan(lo, hi, color=MAGENTA, alpha=0.13, lw=0)
    ax.text((lo + hi) / 2, len(E) - 0.1, f"motor outlet in the loop {lo:.1f}–{hi:.1f} °C\n(must be fully open over it)",
            ha="center", va="bottom", fontsize=7, color=INK)
    for i, (code, c0, c1, mx) in enumerate(E):
        y = len(E) - 1 - i
        ok_open, ok_max = c1 <= lo, mx >= hi
        ax.plot([c0, c1], [y, y], color=YELLOW, lw=5, solid_capstyle="butt")
        ax.plot([c1, mx], [y, y], color=BLUE, lw=5, solid_capstyle="butt")
        why = [] if ok_open else [f"full open {c1} > {lo:.1f}"]
        why += [] if ok_max else [f"max {mx} < {hi:.1f}"]
        ax.text(max(mx, c1) + 1.5, y, "✗ " + ", ".join(why) if why else "✓", va="center", fontsize=6.3, color=SUB)
    ax.set_yticks(range(len(E)), [f"code {e[0]}" for e in E][::-1], fontsize=7)
    ax.set_ylim(-0.7, len(E) + 0.9)
    ax.set_xlim(20, 165)
    ax.set_xlabel("element temperature [°C]")
    ax.grid(True, axis="x", color=GRID, lw=0.5)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend([plt.Line2D([], [], color=YELLOW, lw=5), plt.Line2D([], [], color=BLUE, lw=5)],
              ["opening (crack → full open)", "fully open, up to the max continuous rating"],
              frameon=False, fontsize=7, loc="upper right")
    fig.tight_layout()
    save(fig, "sp4_v3_elements.png")


# ---- V3 selection (calc/phase1/small_parts/v3_selection.py) ---------------------------------------------------------------------------
def _photo(ax, name):
    import matplotlib.image as mpimg
    ax.imshow(mpimg.imread(os.path.join(OUT, "photos", name)))
    ax.axis("off")


def v3_candidates():
    S = json.load(open(os.path.join(ROOT, "results", "phase1", "small_parts", "v3_selection.json")))
    C = S["cand"]
    cols = [("A", "v3_amot_model_e.png", "A. AMOT model E (wax, passive)",
             ["element 150: crack 60, full open 71 °C", "max cont. 104 °C, Viton seals", "Kv 4.0, 1/2\" EF body, 7.5 kg",
              "no power, no wiring"]),
            ("B", "v3_rheinmetall_3way_csv.png", "B. Rheinmetall 3-way switching valve",
             ["on/off poppet, position feedback (SENT/analog)", "media −40…+140 °C, ≤ 50 L/min",
              "< 200 mbar at 25 L/min (Kv 3.35), 12/24 V", "fail-safe position selectable"]),
            ("C", "v3_rheinmetall_pcv.png", "C. Rheinmetall proportional valve",
             ["proportional, no holding current, OBD II", "coolant −40…+90 °C, ≤ 60 L/min",
              "< 350 mbar at 60 L/min (Kv 6.1), < 1 A", "same part as the split valve V1"])]
    fig = plt.figure(figsize=(7.6, 3.7))
    for i, (k, img, title, lines) in enumerate(cols):
        ax = fig.add_axes((0.02 + i * 0.33, 0.40, 0.29, 0.52))
        _photo(ax, img)
        fig.text(0.165 + i * 0.33, 0.95, title, ha="center", fontsize=8.5, weight="bold", color=INK)
        g = C[k]["gates"]
        mark = lambda ok: "✓" if ok else "✗"
        txt = "\n".join(lines) + (f"\n\nrated ≥ {S['T_req']:.1f} °C {mark(g['temperature'])}   full radiator use {mark(g['radiator_full_open'])}\n"
                                  f"fail-safe through radiator {mark(g['failsafe_radiator'])}")
        fig.text(0.03 + i * 0.33, 0.36, txt, ha="left", va="top", fontsize=6.6, color=INK, linespacing=1.35)
    fig.text(0.01, 0.01, "Photos: AMOT datasheet 0820rev16 p. 1 (flanged body shown; 1/2\" EF is threaded); Rheinmetall product pages "
             "(3-way CSV family photo; PCV cut-away).", fontsize=6, color=SUB)
    save(fig, "sp5_v3_candidates.png")


def v3_scores():
    S = json.load(open(os.path.join(ROOT, "results", "phase1", "small_parts", "v3_selection.json")))
    W, C = S["weights"], S["cand"]
    lab = dict(radiator="radiator use", t_margin="temperature margin", mass="mass", dp="Δp (cold)",
               failsafe="fail-safe", control="control", compat="AC-110 compatibility")
    colr = dict(radiator=BLUE, t_margin=ORANGE, mass=AQUA, dp=YELLOW, failsafe=MAGENTA, control=GREEN, compat="#8a8a8a")
    fig, ax = plt.subplots(figsize=(7.4, 2.5))
    names = {"A": "A. AMOT wax", "B": "B. Rheinmetall 3-way switching", "C": "C. Rheinmetall proportional"}
    for i, k in enumerate(("A", "B", "C")):
        y, left = 2 - i, 0.0
        for q in W:
            w = W[q] * C[k]["scores"][q]
            ax.barh(y, w, left=left, height=0.55, color=colr[q], edgecolor="white", linewidth=1.5)
            left += w
        ok = C[k]["feasible"]
        ax.text(left + 0.05, y, f"{left:.2f}" + ("" if ok else "  (fails a gate)"), va="center", fontsize=8,
                color=INK, weight="bold" if ok else "normal")
    ax.set_yticks([2, 1, 0], [names[k] for k in ("A", "B", "C")], fontsize=8)
    ax.set_xlim(0, 5.3)
    ax.set_xlabel("weighted score (max 5)")
    ax.grid(True, axis="x", color=GRID, lw=0.5)
    ax.spines[["top", "right"]].set_visible(False)
    hs = [plt.Rectangle((0, 0), 1, 1, color=colr[q]) for q in W]
    ax.legend(hs, [f"{lab[q]} {W[q]:.2f}" for q in W], ncol=4, frameon=False, fontsize=6.8, loc="upper center",
              bbox_to_anchor=(0.42, -0.3))
    fig.tight_layout()
    save(fig, "sp6_v3_scores.png")


def v3_final():
    S = json.load(open(os.path.join(ROOT, "results", "phase1", "small_parts", "v3_selection.json")))
    b = S["cand"]["B"]
    fig = plt.figure(figsize=(7.4, 3.2))
    _photo(fig.add_axes((0.0, 0.06, 0.36, 0.88)), "v3_rheinmetall_3way_csv.png")
    ax = fig.add_axes((0.37, 0.0, 0.63, 1.0))
    ax.set_xlim(0, 10)
    ax.set_ylim(-0.6, 6.0)
    ax.axis("off")
    # port schematic: motor -> V3 -> radiator (de-energised) / bypass (energised)
    ax.add_patch(FancyBboxPatch((0.2, 4.6), 1.5, 0.8, boxstyle="round,pad=0.02,rounding_size=0.1", fc="#f2f2f2", ec=INK))
    ax.text(0.95, 5.0, "motor\noutlet", ha="center", va="center", fontsize=7)
    ax.add_patch(FancyBboxPatch((2.6, 4.65), 1.0, 0.7, boxstyle="round,pad=0.02,rounding_size=0.08", fc="white", ec=ORANGE, lw=2))
    ax.text(3.1, 5.0, "V3", ha="center", va="center", fontsize=8, weight="bold")
    ax.annotate("", (2.6, 5.0), (1.7, 5.0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.2))
    ax.annotate("", (6.0, 5.0), (3.6, 5.0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.8))
    ax.text(6.1, 5.0, "radiator  (de-energised = fail-safe)", va="center", fontsize=7)
    ax.plot([3.1, 3.1], [4.65, 4.0], color=INK, lw=1.0, ls=(0, (3, 2)))
    ax.annotate("", (6.0, 4.0), (3.1, 4.0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.0, ls=(0, (3, 2))))
    ax.text(6.1, 4.0, "bypass  (energised: warm-up only)", va="center", fontsize=7)
    spec = [("Part", "Rheinmetall (Pierburg) 3-way switching valve with\nposition feedback, High Flow CSV"),
            ("Duty", f"motor branch 1.5–10 L/min, AC-110 up to {S['T_req']:.1f} °C"),
            ("Rating", "≤ 50 L/min, media −40…+140 °C, 1.8 bar closed"),
            ("Δp in AC-110", f"{b['dp_warm']/1e3:.2f} kPa warm (100 kW, 40 °C), {b['dp_cold10']/1e3:.1f} kPa at 10 L/min, −20 °C"),
            ("Control", "12/24 V, on/off by the motor-outlet NTC, SENT/analog\nposition feedback; energised only below ≈ 50 °C"),
            ("Mass", "≈ 0.5 kg (assumed; not published)")]
    y = 3.45
    for k, v in spec:
        ax.text(0.2, y, k, fontsize=7, weight="bold", color=INK, va="top")
        ax.text(2.2, y, v, fontsize=7, color=INK, va="top", linespacing=1.3)
        y -= 0.42 * (1 + v.count("\n")) + 0.12
    fig.text(0.01, 0.01, "Photo: Rheinmetall product page (3-way CSV family).", fontsize=6, color=SUB)
    save(fig, "sp7_v3_final.png")


def v5_candidates():
    S = json.load(open(os.path.join(ROOT, "results", "phase1", "small_parts", "v5_selection.json")))
    C = S["cand"]
    cols = [("A", "v5_bonomi_s250.png", "A. Bonomi S250 (spring disc)",
             ["316 SS, FKM seat 'bubble tight'", "cracking 0.5 psi, −20…+150 °C", "Cv 35.84 (Kv 31.0), 0.28 kg",
              "1-1/4\" female NPT, any orientation"]),
            ("B", "v5_circleseal_200.png", "B. Circle Seal 264A1-10PP (poppet)",
             ["6061 Al, fluorosilicone O-ring, 'zero leakage'", "cracking 0.5–1 psig, −62…+177 °C",
              "Cv 23.2 (Kv 20.1), 0.73 kg", "1-1/4\" female NPT"]),
            ("C", "v5_spirax_dcv4.png", "C. Spirax Sarco DCV4 DN40 (wafer)",
             ["CF3M, Viton soft seat (rate A with Δp)", "opening 20–28 mbar, −25…+205 °C (Viton)",
              "Kv 26, 1.15 kg + flanges", "between ASME flanges, no DN32"])]
    fig = plt.figure(figsize=(7.6, 3.6))
    mark = lambda ok: "✓" if ok else "✗"
    for i, (k, img, title, lines) in enumerate(cols):
        _photo(fig.add_axes((0.04 + i * 0.33, 0.44, 0.25, 0.46)), img)
        fig.text(0.165 + i * 0.33, 0.95, title, ha="center", fontsize=8.5, weight="bold", color=INK)
        c, g = C[k], C[k]["gates"]
        txt = "\n".join(lines) + (f"\nΔp at 120 L/min {c['dp120']/1e3:.1f} kPa\n\ntight soft seat {mark(g['soft_seat_tight'])}   "
                                  f"Δp ≤ {S['dp_max']/1e3:.1f} kPa {mark(g['dp_120'])}\n−40 °C soak {mark(g['cold_soak'])}")
        fig.text(0.03 + i * 0.33, 0.40, txt, ha="left", va="top", fontsize=6.6, color=INK, linespacing=1.35)
    fig.text(0.01, 0.01, "Photos/drawing: Zoro product page (Bonomi), Circle Seal catalog p. 3 (200 series), Spirax Sarco TI-P134-04 p. 1.",
             fontsize=6, color=SUB)
    save(fig, "sp8_v5_candidates.png")


def v5_scores():
    S = json.load(open(os.path.join(ROOT, "results", "phase1", "small_parts", "v5_selection.json")))
    W, C = S["weights"], S["cand"]
    lab = dict(dp="Δp at 120 L/min", tight="seat tightness", cold="cold rating", mass="mass", integ="integration")
    colr = dict(dp=YELLOW, tight=MAGENTA, cold=BLUE, mass=AQUA, integ="#8a8a8a")
    names = {"A": "A. Bonomi S250", "B": "B. Circle Seal 264A1-10PP", "C": "C. Spirax DCV4 DN40"}
    fig, ax = plt.subplots(figsize=(7.4, 2.3))
    for i, k in enumerate(("A", "B", "C")):
        y, left = 2 - i, 0.0
        for q in W:
            w = W[q] * C[k]["scores"][q]
            ax.barh(y, w, left=left, height=0.55, color=colr[q], edgecolor="white", linewidth=1.5)
            left += w
        ok = C[k]["feasible"]
        ax.text(left + 0.05, y, f"{left:.2f}" + ("" if ok else "  (fails a gate)"), va="center", fontsize=8, color=INK,
                weight="bold" if ok else "normal")
    ax.set_yticks([2, 1, 0], [names[k] for k in ("A", "B", "C")], fontsize=8)
    ax.set_xlim(0, 5.3)
    ax.set_xlabel("weighted score (max 5)")
    ax.grid(True, axis="x", color=GRID, lw=0.5)
    ax.spines[["top", "right"]].set_visible(False)
    hs = [plt.Rectangle((0, 0), 1, 1, color=colr[q]) for q in W]
    ax.legend(hs, [f"{lab[q]} {W[q]:.2f}" for q in W], ncol=5, frameon=False, fontsize=6.8, loc="upper center",
              bbox_to_anchor=(0.42, -0.32))
    fig.tight_layout()
    save(fig, "sp9_v5_scores.png")


def v5_final():
    S = json.load(open(os.path.join(ROOT, "results", "phase1", "small_parts", "v5_selection.json")))
    b = S["cand"]["B"]
    fig = plt.figure(figsize=(7.4, 3.2))
    _photo(fig.add_axes((0.01, 0.12, 0.34, 0.76)), "v5_circleseal_200.png")
    ax = fig.add_axes((0.37, 0.0, 0.63, 1.0))
    ax.set_xlim(0, 10)
    ax.set_ylim(-0.6, 6.0)
    ax.axis("off")
    for x, t in ((0.9, "eP80\npump"), (5.1, "FC HX")):
        ax.add_patch(FancyBboxPatch((x - 0.7, 4.6), 1.4, 0.8, boxstyle="round,pad=0.02,rounding_size=0.1", fc="#f2f2f2", ec=INK))
        ax.text(x, 5.0, t, ha="center", va="center", fontsize=7)
    ax.add_patch(FancyBboxPatch((2.5, 4.65), 1.0, 0.7, boxstyle="round,pad=0.02,rounding_size=0.08", fc="white", ec=ORANGE, lw=2))
    ax.text(3.0, 5.0, "V5", ha="center", va="center", fontsize=8, weight="bold")
    ax.annotate("", (2.5, 5.0), (1.6, 5.0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.4))
    ax.annotate("", (4.4, 5.0), (3.5, 5.0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.4))
    ax.text(6.0, 5.25, "charging: 120 L/min forward", va="center", fontsize=7)
    ax.text(6.0, 4.75, "driving: closed by the 0.3–0.9 kPa\nreverse Δp (drive-mode barrier)", va="center", fontsize=7)
    spec = [("Part", "Circle Seal 264A1-10PP: 200 series inline poppet check,\n1-1/4\" female NPT, 6061-T6 Al, fluorosilicone O-ring"),
            ("Rating", "3000 psig; −62…+177 °C (O-ring; PED Al ≤ 93 °C); zero leakage"),
            ("Cracking", "0.5–1 psig (3.4–6.9 kPa), defined at 5 cc/min"),
            ("Δp in AC-110", f"{b['dp120']/1e3:.1f} kPa at 120 L/min, 30 °C (Cv 23.2) → FC HX {b['hx_allow_NO']/1e3:.1f} kPa (V2 NO)"),
            ("Mass", f"{b['mass']:.2f} kg (catalog, aluminium −10PP)")]
    y = 3.45
    for k, v in spec:
        ax.text(0.2, y, k, fontsize=7, weight="bold", color=INK, va="top")
        ax.text(2.2, y, v, fontsize=7, color=INK, va="top", linespacing=1.3)
        y -= 0.42 * (1 + v.count("\n")) + 0.12
    fig.text(0.01, 0.01, "Photo: Circle Seal check valves catalog p. 3 (200 series; −10PP size differs in detail).", fontsize=6, color=SUB)
    save(fig, "sp10_v5_final.png")


if __name__ == "__main__":
    layout()
    dp_curves()
    head()
    v3_elements()
    v3_candidates()
    v3_scores()
    v3_final()
    v5_candidates()
    v5_scores()
    v5_final()
