"""Figures for the chiller chapters of report/phase1/cooling/cooling_notes.typ (D65-D68, 2026-11-29).

ch1_duty.png       drive-chiller duty per sizing case, before 11-29 (0.65 mOhm, constant UA) vs the D65/D66 basis
                   (results/phase1/total_design_deprecated/phase2_loop.json), with the 6.5 kW rating; "before" values from the requirement table of the notes
ch2_fc_time.png    fast-charge time vs on-board chiller capacity (option C lumped bound of the notes: stored heat 15.5 MJ,
                   Q_4.8 = 71.3 kW, Q ~ C^2, t = 0.8 / C h), with the USABC 10 min target and option B's 45 kW mean
ch4_fc_hx_v2.png   FC HX mass vs pass arrangement for the NO / NC dp allowance, and the vehicle power penalty of each V2
                   option (results/phase1/total_design_deprecated/fc_hx_sizing.json, calc/phase1/total_design_deprecated/fc_hx_sizing.py)
ch5_fc_options.png / ch6_fc_options_scores.png / ch7_fc_two_track.png  fast-charge cooling architectures B / B-light /
                   B2 (charger-side HX) and the two-track result (results/phase1/total_design_deprecated/fc_cooling_options.json, calc/phase1/total_design_deprecated/fc_cooling_options.py)
ch3_fc_budget.png  fast-charge loop dp budget at 120 L/min, V2 normally open vs normally closed (results/phase1/total_design_deprecated/phase2_loop.json
                   fastcharge_external), against the 100 kPa HX spec
Colours: dataviz reference palette (categorical slots, validated light mode; every mark is labelled directly).
Writes report/phase1/cooling/ch*.png.  Run: .venv/bin/python tools/phase1/cooling/make_chiller_figs.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = projpaths.ROOT
OUT = os.path.join(ROOT, "report", "phase1", "cooling")
INK, SUB, GRID, LIGHT = "#1a1a1a", "#5a5a5a", "#d9d9d9", "#bdbdbd"
BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN = "#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": SUB, "axes.labelcolor": INK, "xtick.color": SUB,
                     "ytick.color": SUB, "font.family": "DejaVu Sans"})
R = json.load(open(os.path.join(ROOT, "results", "phase1", "total_design_deprecated", "phase2_loop.json")))


def save(fig, name):
    p = os.path.join(OUT, name)
    fig.savefig(p, dpi=220, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    print(p)


def duty():
    rows = [("55 kW continuous, 40 °C", 2.23, R["best"]["cont_40"]["Q_ch"]),
            ("sizing point: 100 kW as steady, 40 °C", 4.82, R["best"]["peak_40"]["Q_ch"]),
            ("short turbo 150 kW, 40 °C (20 L/min)", 5.08, R["turbo"]["turbo_40"]["Q_ch"]),
            ("long turbo, 40 °C (battery steady)", 10.39, R["turbo"]["turbo_long_40"]["Q_ch"])]
    fig, ax = plt.subplots(figsize=(7.4, 2.8))
    h = 0.36
    for i, (lab, old, new) in enumerate(rows):
        y = i
        ax.barh(y + h / 2 + 0.02, old, height=h, color=LIGHT, edgecolor="white")
        ax.barh(y - h / 2 - 0.02, new / 1e3, height=h, color=BLUE, edgecolor="white")
        ax.text(old + 0.15, y + h / 2 + 0.02, f"{old:.2f}", va="center", fontsize=7, color=SUB)
        ax.text(6.65 if 6.0 < new / 1e3 < 6.65 else new / 1e3 + 0.15, y - h / 2 - 0.02, f"{new / 1e3:.2f} kW", va="center", fontsize=7.5, color=INK,
                weight="bold")
    ax.axvline(6.5, color=INK, lw=1.0, ls="--")
    ax.text(6.65, 2.5, "rated ≥ 6.5 kW (D68); long turbo not covered", fontsize=7, color=INK, va="center")
    ax.set_yticks(range(len(rows)), [r[0] for r in rows], fontsize=8)
    ax.set_xlim(0, 15)
    ax.set_xlabel("chiller duty into AC-110 [kW]")
    ax.grid(True, axis="x", color=GRID, lw=0.5)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend([plt.Rectangle((0, 0), 1, 1, color=LIGHT), plt.Rectangle((0, 0), 1, 1, color=BLUE)],
              ["before 11-29 (0.65 mΩ, constant UA)", "D65/D66 basis (1.25 × DCIR, UA vs branch flow)"],
              frameon=False, fontsize=7, loc="lower right")
    fig.tight_layout()
    save(fig, "ch1_duty.png")


def fc_time():
    E, Q48 = 15.5e6, 71.3e3            # J stored at the verified 4.8 C case (22 K bulk), W at 4.8 C (cooling_notes.typ)

    def c_rate(qch):                   # largest C with (Q48 (C/4.8)^2 - qch) * 0.8/C h <= E; capped at 4.8 C
        lo, hi = 0.3, 4.8
        f = lambda c: (Q48 * (c / 4.8) ** 2 - qch) * 0.8 / c * 3600 - E
        if f(hi) <= 0:
            return hi
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            lo, hi = (mid, hi) if f(mid) <= 0 else (lo, mid)
        return lo
    qs = [q * 0.5 for q in range(0, 131)]
    ts = [0.8 / c_rate(q * 1e3) * 60 for q in qs]
    fig, ax = plt.subplots(figsize=(7.0, 2.9))
    ax.plot(qs, ts, color=BLUE, lw=2.0)
    ax.axhline(10, color=INK, lw=1.0, ls="--")
    ax.text(64, 10.4, "USABC target 10 min (4.8 C)", ha="right", va="bottom", fontsize=7, color=INK)
    for q, lab in ((6.3, "drive chiller\n(option C)"), (10, ""), (15, ""), (30, "")):
        t = 0.8 / c_rate(q * 1e3) * 60
        ax.plot(q, t, "o", ms=7, color=BLUE, mec="white", mew=2, zorder=5)
        ax.annotate(f"{q:g} kW → {t:.0f} min" + (f"\n{lab}" if lab else ""), (q, t), xytext=(7, 4),
                    textcoords="offset points", fontsize=7, color=INK)
    ax.axvspan(45, 65, color=AQUA, alpha=0.15, lw=0)
    ax.text(55, 17.5, "option B (adopted, D67):\noff-board station coolant\n≥ 45 kW mean, 61 kW peak",
            ha="center", va="top", fontsize=7, color=INK)
    ax.set_xlim(0, 65)
    ax.set_ylim(8, 21.5)
    ax.set_xlabel("cooling available during the charge [kW]")
    ax.set_ylabel("0–80 % charge time [min]")
    ax.grid(True, color=GRID, lw=0.5)
    ax.spines[["top", "right"]].set_visible(False)
    fig.text(0.01, 0.01, "lumped bound: the pack may store at most the 15.5 MJ of the verified 4.8 C case; heat ∝ C²; "
             "conservative at lower C", fontsize=6.5, color=SUB)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    save(fig, "ch2_fc_time.png")


def fc_budget():
    f = R["fastcharge_external"]["120"]
    # rows: label, V2 dp, V5 dp, HX allowance (decided Track 1 first; D71)
    rows = [("Track 1: V2 normally closed, no V5", f["dp_valves_NC"], 0.0, f["hx_allowance_track1"]),
            ("alternative: V2 normally open + V5", f["dp_valves"], f["dp_check"], f["hx_allowance_at_200kPa"])]
    need = json.load(open(os.path.join(ROOT, "results", "phase1", "total_design_deprecated", "fc_hx_sizing.json")))["best_100"]["NC"]["dp_oil"] / 1e3
    parts = [("battery manifold + gaps", BLUE), ("lines 32 mm", YELLOW), ("2 × V2", ORANGE), ("strainer F3", AQUA),
             ("check V5", MAGENTA)]
    fig, ax = plt.subplots(figsize=(7.4, 2.0))
    for i, (lab, dpv, dp5, hx) in enumerate(rows):
        y, left = 1 - i, 0.0
        for (name, c), w in zip(parts, (f["dp_battery"], f["dp_line"], dpv, f["dp_strainer"], dp5)):
            w = w / 1e3
            if w <= 0:
                continue
            ax.barh(y, w, left=left, height=0.5, color=c, edgecolor="white", linewidth=1.5)
            ax.text(left + w / 2, y, f"{w:.0f}", ha="center", va="center", fontsize=7, color=INK)
            left += w
        ok = hx >= need * 1e3
        ax.barh(y, hx / 1e3, left=left, height=0.5, color="white", edgecolor=GREEN if ok else "#8a8a8a", linewidth=1.5)
        ax.text(left + hx / 2e3, y, f"left for the FC HX: {hx / 1e3:.0f} kPa  " + ("✓" if ok else "✗"),
                ha="center", va="center", fontsize=7.5, color=INK, weight="bold")
    ax.text(199, -0.36, f"the 2-pass B427-type HX needs {need:.0f} kPa (D71)", ha="right", va="top", fontsize=6.8,
            color=SUB)
    ax.axvline(200 - need, color=INK, lw=1.0, ls="--")
    ax.text(200 - need + 1, 1.42, "HX need starts here", fontsize=7, color=INK, va="center")
    ax.set_yticks([1, 0], [r[0] for r in rows], fontsize=8)
    ax.set_xlim(0, 200)
    ax.set_ylim(-0.6, 1.6)
    ax.set_xlabel("MAHLE eP80 head at 120 L/min [kPa] (200 kPa max)")
    ax.grid(True, axis="x", color=GRID, lw=0.5)
    ax.spines[["top", "right"]].set_visible(False)
    hs = [plt.Rectangle((0, 0), 1, 1, color=c) for _, c in parts]
    ax.legend(hs, [p[0] for p in parts], ncol=5, frameon=False, fontsize=7, loc="upper center",
              bbox_to_anchor=(0.45, -0.42))
    fig.tight_layout()
    save(fig, "ch3_fc_budget.png")


def fc_hx_v2():
    H = json.load(open(os.path.join(ROOT, "results", "phase1", "total_design_deprecated", "fc_hx_sizing.json")))
    rows = [("1", H["station_flow"]["100"])] + [(k, H["passes_100"][k]) for k in ("2", "3", "4")]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.4, 2.9), gridspec_kw=dict(width_ratios=(1.1, 1)))
    w = 0.36
    for i, (ps, d) in enumerate(rows):
        for j, (c, col) in enumerate((("NO", BLUE), ("NC", ORANGE))):
            r = d["cases"][c]
            x = i + (j - 0.5) * (w + 0.03)
            a1.bar(x, r["mass"], width=w, color=col, edgecolor="white")
            a1.text(x, r["mass"] + 1, f"{r['mass']:.0f}", ha="center", fontsize=6.5, color=INK)
    a1.set_xticks(range(len(rows)), [f"{ps} pass\n" + ("Δp-limited" if d["cases"]["NO"]["binding"] == "dp" else "UA-limited")
                                  for ps, d in rows], fontsize=7.5)
    a1.set_ylim(0, 100)
    a1.set_ylabel("FC HX mass [kg]")
    a1.set_title("SWEP B427 HX, 61 kW, 120 L/min AC-110", fontsize=8.5, loc="left", color=INK)
    a1.legend([plt.Rectangle((0, 0), 1, 1, color=BLUE), plt.Rectangle((0, 0), 1, 1, color=ORANGE)],
              ["V2 normally open + V5 (HX ≤ 100.7 kPa)", "V2 normally closed + V5 (HX ≤ 81.2 kPa)"], frameon=False, fontsize=6.8,
              loc="upper left")
    a1.grid(True, axis="y", color=GRID, lw=0.5)
    a1.spines[["top", "right"]].set_visible(False)
    O = H["options"]
    keys = ["NC, no V5", "NO + V5", "NC + V5", "NO held + V5"]
    for i, k in enumerate(keys):
        y = len(keys) - 1 - i
        lo, hi = O[k]["P_W"]
        a2.barh(y, hi, height=0.5, color=LIGHT, edgecolor="white")
        a2.barh(y, lo, height=0.5, color=ORANGE if k.startswith("NC") else BLUE, edgecolor="white")
        a2.text(max(hi, 0) + 0.6, y, (f"{lo:.0f}–{hi:.0f} W" if hi > 0.05 else "0 W") + f"  ({O[k]['barriers']} barrier"
                + ("s)" if O[k]["barriers"] > 1 else ")"), va="center", fontsize=7, color=INK)
    a2.set_yticks(range(len(keys) - 1, -1, -1), keys, fontsize=7.5)
    a2.set_xlim(0, 40)
    a2.set_xlabel("battery power while driving [W]")
    a2.set_title("penalty of each V2 option", fontsize=8.5, loc="left", color=INK)
    a2.grid(True, axis="x", color=GRID, lw=0.5)
    a2.spines[["top", "right"]].set_visible(False)
    fig.text(0.01, 0.01, "Penalty vs the lightest arrangement; mass at 2.6–4.2 W/kg (regen 60 % / none, WLTC); coils 1/3 to full 0.8 A each. "
             "Station coolant 100 L/min at 20 °C (assumed).", fontsize=6.3, color=SUB)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    save(fig, "ch4_fc_hx_v2.png")


def _box(ax, x, y, w, h, txt, ec=INK, fc="#f2f2f2", fs=6.8, lw=1.0):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=ec,
                                lw=lw))
    ax.text(x, y, txt, ha="center", va="center", fontsize=fs, color=INK)


def fc_options():
    O = json.load(open(os.path.join(ROOT, "results", "phase1", "total_design_deprecated", "fc_cooling_options.json")))["opt"]
    fig, axs = plt.subplots(1, 3, figsize=(7.6, 3.5))
    titles = {"B": "B. on-board HX (B427)", "B-light": "B-light. on-board HX, light frame", "B2": "B2. HX at the charger"}
    for ax, k in zip(axs, ("B", "B-light", "B2")):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis("off")
        ax.set_title(titles[k], fontsize=8, loc="left", color=INK, weight="bold")
        ax.axhline(5.0, xmin=0.02, xmax=0.98, color=SUB, lw=1.0, ls=(0, (4, 2)))
        ax.text(9.8, 5.15, "vehicle", ha="right", va="bottom", fontsize=6.3, color=SUB)
        ax.text(9.8, 4.85, "charger", ha="right", va="top", fontsize=6.3, color=SUB)
        _box(ax, 2.3, 8.6, 4.0, 1.0, "battery (AC-110)", ec=BLUE)
        ax.plot([2.3, 2.3], [8.1, 7.05], color=BLUE, lw=1.4)
        if k in ("B", "B-light"):
            _box(ax, 2.2, 6.6, 3.0, 0.9, "eP80 + F3 + V2", fc="white", ec=ORANGE)
            _box(ax, 7.0, 7.6, 3.6, 1.4, "FC HX\n" + ("45 kg" if k == "B" else "≈ 17 kg"), ec=ORANGE, lw=1.6)
            ax.annotate("", (5.2, 7.2), (3.7, 6.6), arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=1.2))
            ax.annotate("", (4.3, 8.6), (5.2, 8.0), arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=1.2))
            ax.text(4.0, 6.0, "AC-110", fontsize=6, color=BLUE)
            ax.plot([6.4, 6.4], [6.9, 5.0], color=GREEN, lw=1.4)
            ax.plot([7.6, 7.6], [6.9, 5.0], color=GREEN, lw=1.4)
            ax.text(7.0, 5.6, "water-\nglycol", ha="center", va="center", fontsize=6, color=GREEN)
            _box(ax, 7.0, 3.2, 3.6, 1.2, "station chiller\n(water-glycol)", ec=GREEN)
            ax.plot([6.4, 6.4], [5.0, 3.8], color=GREEN, lw=1.4)
            ax.plot([7.6, 7.6], [5.0, 3.8], color=GREEN, lw=1.4)
        else:
            _box(ax, 2.2, 6.6, 3.0, 0.9, "inlet filter + relief\n+ sensor", fc="white", ec=ORANGE)
            ax.plot([1.6, 1.6], [6.15, 5.0], color=BLUE, lw=1.4)
            ax.plot([2.8, 2.8], [6.15, 5.0], color=BLUE, lw=1.4)
            ax.plot([1.6, 1.6], [5.0, 3.9], color=BLUE, lw=1.4)
            ax.plot([2.8, 2.8], [5.0, 3.9], color=BLUE, lw=1.4)
            ax.text(3.0, 5.55, "AC-110", fontsize=6, color=BLUE)
            _box(ax, 4.6, 2.9, 7.6, 2.0, "charger: pump, FC HX / chiller,\nfilter, dryer, dielectric + fluid check,\nreservoir & level control",
                 ec=BLUE, lw=1.6)
        o = O[k]
        ax.text(0.2, 1.2 if k != "B2" else 1.0, f"on board {o['mass']:.1f} kg → {o['P_drive'][0]:.0f}–{o['P_drive'][1]:.0f} W driving\n"
                f"battery inlet {o['T_in']:.0f} °C, core {o['T_core']:.1f} °C", fontsize=6.6, color=INK, va="center")
    fig.tight_layout(pad=0.4)
    save(fig, "ch5_fc_options.png")


def fc_options_scores():
    S = json.load(open(os.path.join(ROOT, "results", "phase1", "total_design_deprecated", "fc_cooling_options.json")))
    W, O = S["weights"], S["opt"]
    lab = dict(driving="driving penalty", margin="charge thermal margin", integrity="dielectric integrity",
               interface="interface / standard", complexity="vehicle complexity")
    colr = dict(driving=AQUA, margin=BLUE, integrity=MAGENTA, interface="#8a8a8a", complexity=YELLOW)
    keys = ("B", "B-light", "B2")
    fig, ax = plt.subplots(figsize=(7.4, 2.3))
    for i, k in enumerate(keys):
        y, left = 2 - i, 0.0
        for q in W:
            w = W[q] * O[k]["scores"][q]
            ax.barh(y, w, left=left, height=0.55, color=colr[q], edgecolor="white", linewidth=1.5)
            left += w
        ax.text(left + 0.05, y, f"{left:.2f}   (wins {S['dirichlet']['wins'][k]*100:.0f} % of weight draws)", va="center",
                fontsize=7.5, color=INK)
    ax.set_yticks([2, 1, 0], ["B. on-board, B427", "B-light. on-board, light frame", "B2. HX at the charger"], fontsize=8)
    ax.set_xlim(0, 5.6)
    ax.set_xlabel("weighted score (max 5)")
    ax.grid(True, axis="x", color=GRID, lw=0.5)
    ax.spines[["top", "right"]].set_visible(False)
    hs = [plt.Rectangle((0, 0), 1, 1, color=colr[q]) for q in W]
    ax.legend(hs, [f"{lab[q]} {W[q]:.2f}" for q in W], ncol=5, frameon=False, fontsize=6.5, loc="upper center",
              bbox_to_anchor=(0.42, -0.32))
    fig.tight_layout()
    save(fig, "ch6_fc_options_scores.png")


def fc_two_track():
    import matplotlib.image as mpimg
    O = json.load(open(os.path.join(ROOT, "results", "phase1", "total_design_deprecated", "fc_cooling_options.json")))["opt"]
    H = json.load(open(os.path.join(ROOT, "results", "phase1", "total_design_deprecated", "fc_hx_sizing.json")))["best_100"]["NC"]
    fig = plt.figure(figsize=(7.6, 3.6))
    ax = fig.add_axes((0.0, 0.08, 0.2, 0.8))
    ax.imshow(mpimg.imread(os.path.join(OUT, "photos", "fc_swep_b427.png")))
    ax.axis("off")
    fig.text(0.02, 0.95, "Track 1 — B-light: dielectric stays on board", fontsize=8.5, weight="bold", color=INK)
    t1 = [f"B427-type plate pack, 2-pass, {H['N']} plates,", f"AC-110 Δp {H['dp_oil']/1e3:.0f} kPa at 120 L/min",
          f"light automotive frame ≈ {O['B-light']['parts']['FC HX (B427 plates, light frame)']:.0f} kg", f"  (industrial B427: {H['mass']:.0f} kg)",
          "station water-glycol ≤ 20 °C via dry-break", "  couplings; AC-110 never leaves",
          "on board: eP80, F3, 2 × V2 (NC), flow meter",
          f"on-board FC mass {O['B-light']['mass']:.1f} kg → {O['B-light']['P_drive'][0]:.0f}–{O['B-light']['P_drive'][1]:.0f} W driving",
          f"battery inlet 30 °C → core {O['B-light']['T_core']:.1f} °C (≤ 65 °C)"]
    fig.text(0.22, 0.86, "\n".join(t1), fontsize=6.8, color=INK, va="top", linespacing=1.45)
    fig.text(0.62, 0.95, "Track 2 — B2: HX at the charger", fontsize=8.5, weight="bold", color=INK)
    t2 = ["AC-110 leaves through two DN32 dry-break couplings;",
          "charger: pump, HX/chiller, filter, dryer, dielectric-",
          "strength + fluid-type check, level control",
          "on board: inlet filter, relief to tank, sensor",
          "  (V2, V5, eP80, F3, HX, flow meter removed)",
          f"on-board FC mass {O['B2']['mass']:.1f} kg → {O['B2']['P_drive'][0]:.0f}–{O['B2']['P_drive'][1]:.0f} W driving",
          f"battery inlet 20 °C → core ≈ {O['B2']['T_core']:.1f} °C (12 K margin)",
          "prior art: Lightening Energy US 8,350,526 (2011),",
          "US 2017/0297431 (2014): coolant into the battery,",
          "off-board pump 'may effectively reduce vehicle weight'"]
    fig.text(0.62, 0.86, "\n".join(t2), fontsize=6.8, color=INK, va="top", linespacing=1.45)
    fig.text(0.01, 0.01, "Photo: SWEP B427 product sheet (industrial frame with 4\" flanges; Track 1 uses its plate pack in a light frame). "
             "Common fallback: on-board chiller only, ≈ 19 min.", fontsize=6, color=SUB)
    save(fig, "ch7_fc_two_track.png")


if __name__ == "__main__":
    duty()
    fc_time()
    fc_budget()
    fc_hx_v2()
    fc_options()
    fc_options_scores()
    fc_two_track()
