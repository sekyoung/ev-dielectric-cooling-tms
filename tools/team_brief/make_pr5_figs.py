"""PR5 talk data plots (report/team_brief/2026_12_8_PR5/figs/):
  pr5_s07_radiator_fit.png  slide 7: 5-step fit banner + HYDAC OK-ELD family curves & UA bars
  pr5_s07b_ac110_nu.png     slide 7b: AC-110 kinematic viscosity nu(T), Walther fit vs pessimistic x1.12
  pr5_robust.png            slide 13: default vs pessimistic held battery inlet & worst cell core
  pr5_s12b_rjf.png          slide 12b: inverter area-specific thermal resistance R''_j-f benchmark
  pr5_s12c_cost.png         slide 12c: small-part price ranges vs production EVs (12-06 team cost studies)
Run: .venv/bin/python tools/team_brief/make_pr5_figs.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.gridspec import GridSpec  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Patch  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.ticker import ScalarFormatter, NullFormatter  # noqa: E402
import numpy as np  # noqa: E402

import fluids as F  # noqa: E402

ROOT = projpaths.ROOT
OUT = os.path.join(ROOT, "report", "team_brief", "2026_12_8_PR5", "figs")
os.makedirs(OUT, exist_ok=True)


def load_json(name):
    with open(projpaths.res(name)) as f:
        return json.load(f)


FP = load_json("family_priors.json")
CM = load_json("component_models.json")
MS = load_json("model_summary.json")
LM = load_json("loop_model.json")
MC = load_json("model_conservatism.json")
BI = load_json("benchmark_inverter.json")

# Common styling (matches PR4_talk.tex & make_pr4_figs.py)
INK = "#1a1a1a"
SUB = "#5a5a5a"
GRID = "#e0e0e0"
TRACK = "#ececec"
NAVY = "#1a4f8a"
BLUE = "#257de0"
LBLUE = "#7ab3ef"
ORANGE = "#eb6834"
GREEN = "#0a8a23"
RED = "#c0282a"
GREY = "#8c8c8c"

plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "font.family": "DejaVu Sans",
    "font.size": 9.5,
    "axes.edgecolor": SUB,
    "axes.labelcolor": INK,
    "axes.labelsize": 10.0,
    "axes.titlesize": 10.8,
    "xtick.color": SUB,
    "ytick.color": SUB,
    "xtick.labelsize": 9.2,
    "ytick.labelsize": 9.2,
    "axes.grid": True,
    "grid.color": GRID,
    "grid.linewidth": 0.6,
    "axes.spines.top": False,
    "axes.spines.right": False,
})

NREL_89404_NU_70C = 3.984  # unverified search excerpt (request.md); plotted open
RAD_PESS_FACTOR = 0.90     # model_conservatism.py
VISC_PESS_FACTOR = 1.12    # model_conservatism.py
TARGET_BAT_IN_C = 30.0
LIMIT_CORE_C = 52.0


def _rad_ranges():
    fits = FP["D_radiator"]["fits"]
    ua_proto = fits["phi0.8"]["ok_eld_45"]["10lpm_lam"]["UA_loop_model"]
    ua_now = CM["radiator"]["fit"]["UA10"]
    cat_vals = [v["ok_eld_45"]["10lpm_lam"]["UA_eff_test"] for v in fits.values()]
    lam_vals = [v["ok_eld_45"]["10lpm_lam"]["UA_eff_loop_basis"] for v in fits.values()]
    turb_vals = [
        v["ok_eld_45"][k]["UA_eff_loop_basis"]
        for v in fits.values()
        for k in ("10lpm_turb_nut20", "10lpm_turb_nut30")
    ]
    nrmse_vals = [v["score"]["NRMSE"] * 100 for v in MS["fits"]["radiator_family"]["fits"].values()]
    return {
        "ua_proto": ua_proto,
        "ua_now": ua_now,
        "cat": (min(cat_vals), max(cat_vals)),
        "lam": (min(lam_vals), max(lam_vals)),
        "turb": (min(turb_vals), max(turb_vals)),
        "nrmse": (min(nrmse_vals), max(nrmse_vals)),
    }


def check_slide_numbers():
    """Fail loudly if underlying JSONs or fluids.py drift from PR5_contents.md."""
    # Chiller sizing margin (100 kW, 40 C)
    pk40 = LM["best"]["peak_40"]
    margin_pct = (pk40["Q_ch_max"] / pk40["Q_ch"] - 1.0) * 100.0
    assert abs(margin_pct - 14.2) < 0.1, f"Chiller margin {margin_pct:.2f} != 14.2 %"
    assert abs(MC["chiller"]["margin_sizing"] * 100.0 - margin_pct) < 0.05

    # Inverter benchmark
    assert abs(BI["ours"]["design_point_jetc"]["R_jf"] - 19.36) < 0.01
    assert abs(BI["ours"]["design_point_jetc"]["PP_inv_W"] - 0.78) < 0.01
    for idx, expected in enumerate((124.0, 69.0, 49.7, 21.75)):
        assert abs(BI["production"][idx]["R_jf"] - expected) < 0.05
    assert abs(BI["nrel_ac110_prototype"]["points"][2]["R_jf"] - 20.5) < 0.05
    assert abs(BI["nrel_ac110_prototype"]["points"][2]["PP"] - 0.12) < 0.01

    # Radiator fit & family check
    R = FP["D_radiator"]
    assert sum(len(v) for v in R["digitised"].values()) == 203
    assert abs(R["digitised"]["OK-ELD 4"]["10"] - 7.27) < 0.01
    st = R["curve_ends"]["OK-ELD 4.5"]["start"]
    assert abs(st[0] - 10.8) < 0.05 and abs(st[1] - 8.43) < 0.01
    rr = _rad_ranges()
    assert abs(rr["ua_proto"] - 300.0) < 0.1
    assert abs(rr["ua_now"] - 384.23) < 0.05
    assert abs((rr["ua_now"] - rr["ua_proto"]) / rr["ua_proto"] - 0.281) < 0.005
    assert abs(RAD_PESS_FACTOR * rr["ua_now"] - 345.8) < 0.1
    assert abs(rr["cat"][0] - 377.0) < 0.5 and abs(rr["cat"][1] - 390.5) < 0.5
    assert abs(rr["lam"][0] - 385.8) < 0.5 and abs(rr["lam"][1] - 396.0) < 0.5
    assert abs(rr["turb"][0] - 485.9) < 0.5 and abs(rr["turb"][1] - 548.4) < 0.5
    assert abs(rr["nrmse"][0] - 1.3) < 0.1 and abs(rr["nrmse"][1] - 2.7) < 0.1

    # AC-110 viscosity
    for T_t, nu_t in zip(F.T_TAB, F.AC110["nu_cSt"]):
        assert abs(F.ac110(T_t)["nu"] * 1e6 - nu_t) < 0.01
    assert abs(F._nu_hot(0.0) - 43.10) < 0.02
    assert abs(F._nu_hot(-20.0) - 169.85) < 0.1
    assert abs(F.ac110(-20.0)["nu"] * 1e6 - 153.85) < 0.05
    nu70 = F.ac110(70.0)["nu"] * 1e6
    assert abs(nu70 - 3.80) < 0.01
    kem_key = next(iter(FP["A_viscosity"]["ac110_70C"]))
    nu_kem = FP["A_viscosity"]["ac110_70C"][kem_key]["data"]
    assert abs((nu70 - nu_kem) / nu_kem * 100.0 - (-12.5)) < 0.1
    assert abs((nu70 - NREL_89404_NU_70C) / NREL_89404_NU_70C * 100.0 - (-4.7)) < 0.1
    assert abs((VISC_PESS_FACTOR * nu70 - nu_kem) / nu_kem * 100.0 - (-2.1)) < 0.1

    # Robustness & limits
    for c in ("cont_25", "cont_40", "peak_25", "peak_40", "p150_25", "p150_40"):
        assert LM["best"][c]["T_bat_in"] == 30.0
    ph = MC["pessimistic_hold"]
    for c in ("cont_25", "cont_40", "peak_25"):
        assert ph[c]["T_bat_in"] == 30.0
    assert abs(ph["peak_40"]["T_bat_in"] - 38.0) < 0.01
    assert ph["p150_25"] is None and ph["p150_40"] is None
    assert abs(ph["cont_25"]["T_core_wg"] - 35.8) < 0.1
    assert abs(ph["cont_40"]["T_core_wg"] - 34.7) < 0.1
    assert abs(ph["peak_25"]["T_core_wg"] - 43.4) < 0.1
    assert abs(ph["peak_40"]["T_core_wg"] - 51.01) < 0.05
    assert abs(MC["pessimistic"]["p150_25"]["short"] / 1e3 - 1.36) < 0.02
    assert abs(MC["pessimistic"]["p150_40"]["short"] / 1e3 - 4.38) < 0.02
    assert f"{MC['pessimistic']['p150_25']['short'] / 1e3:.1f}" == "1.4"
    assert f"{MC['pessimistic']['p150_40']['short'] / 1e3:.1f}" == "4.4"


def _save(fig, fname):
    path = os.path.join(OUT, fname)
    fig.savefig(path, dpi=300, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)
    print("->", os.path.relpath(path, ROOT))


def make_s07_radiator_fit():
    R = FP["D_radiator"]
    rr = _rad_ranges()

    fig = plt.figure(figsize=(10.8, 4.7))
    gs = GridSpec(2, 2, figure=fig, height_ratios=[0.22, 1.0], hspace=0.34, wspace=0.36)

    # Top 5-step banner
    ax_top = fig.add_subplot(gs[0, :])
    ax_top.set_xlim(-0.02, 1.02)
    ax_top.set_ylim(0, 1)
    ax_top.axis("off")
    steps = [
        ("1. Digitise data\n203 pts, 6 sizes", "#f2f2f2", "#6b6b6b"),
        ("2. Physical form\ncross-flow ε–NTU", "#eaf2fb", BLUE),
        ("3. Least-squares fit\n1.3–2.7 % NRMSE", "#eaf2fb", BLUE),
        ("4. Family check\ncaught 28 % error", "#e8f6ec", GREEN),
        ("5. Conservative bound\nlaminar · pess. ×0.9", "#fdf0ea", ORANGE),
    ]
    bw, gap = 0.170, 0.034
    x0 = 0.007
    for i, (txt, fc, ec) in enumerate(steps):
        xi = x0 + i * (bw + gap)
        box = FancyBboxPatch(
            (xi, 0.14), bw, 0.72,
            boxstyle="round,pad=0.02,rounding_size=0.04",
            facecolor=fc, edgecolor=ec, linewidth=1.4,
        )
        ax_top.add_patch(box)
        ax_top.text(xi + bw / 2, 0.50, txt, ha="center", va="center",
                    fontsize=8.7, fontweight="bold" if i >= 3 else "normal", color=INK)
        if i < len(steps) - 1:
            ax_top.annotate(
                "", xy=(xi + bw + gap - 0.004, 0.50), xytext=(xi + bw + 0.004, 0.50),
                arrowprops=dict(arrowstyle="-|>", color=SUB, lw=1.4, mutation_scale=11),
            )

    # (a) Digitised family curves
    ax_l = fig.add_subplot(gs[1, 0])
    muted = {
        "OK-ELD 6": "#7c8ea6",
        "OK-ELD 5": "#4d79a8",
        "OK-ELD 3": "#999999",
        "OK-ELD 2": "#bcbcbc",
    }
    for name, pts in R["digitised"].items():
        q = np.array(sorted(float(k) for k in pts))
        y = np.array([pts[str(int(k)) if str(int(k)) in pts else str(k)] for k in q])
        if name == "OK-ELD 4.5":
            col, lw, zo = GREEN, 2.5, 4
        elif name == "OK-ELD 4":
            col, lw, zo = ORANGE, 2.1, 3
        else:
            col, lw, zo = muted[name], 1.35, 2
        ax_l.plot(q, y, color=col, lw=lw, label=name, zorder=zo)

    q_wrong = R["digitised"]["OK-ELD 4"]["10"]
    ax_l.plot([10], [q_wrong], "x", color=INK, ms=8.5, mew=2.1, zorder=6)
    ax_l.annotate(
        f"Prototype {rr['ua_proto']:.0f} W/K\n= OK-ELD 4 (wrong curve)",
        xy=(10, q_wrong), xytext=(56, 2.2),
        fontsize=8.3, color=INK, fontweight="bold",
        arrowprops=dict(arrowstyle="->", color=INK, lw=1.0),
    )

    st = R["curve_ends"]["OK-ELD 4.5"]["start"]
    ax_l.plot([st[0]], [st[1]], "o", color=GREEN, ms=6.5, mec="white", mew=1.2, zorder=6)
    ax_l.annotate(
        f"OK-ELD 4.5 starts\nat {st[0]:.1f} L/min, {st[1]:.2f} kW",
        xy=(st[0], st[1]), xytext=(88, 12.8), va="center",
        fontsize=8.0, color=GREEN, fontweight="bold",
        arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.0),
    )

    ax_l.set_xlim(0, 185)
    ax_l.set_ylim(0, 40)
    ax_l.set_xlabel("Oil flow [L/min]")
    ax_l.set_ylabel("Heat dissipation at ΔT = 40 K [kW]")
    ax_l.set_title("(a) HYDAC OK-ELD family curves", loc="left", fontweight="bold", color=INK)
    ax_l.legend(loc="upper left", ncol=2, frameon=False, fontsize=7.9, columnspacing=0.9, handlelength=1.4)

    # (b) Horizontal UA comparison bars
    ax_r = fig.add_subplot(gs[1, 1])
    ua_pess = RAD_PESS_FACTOR * rr["ua_now"]
    bars = [
        ("Prototype\n(OK-ELD 4)", rr["ua_proto"], rr["ua_proto"], ORANGE, "solid",
         f"{rr['ua_proto']:.0f} W/K"),
        ("Pessimistic\n(best-estimate ×0.9)", ua_pess, ua_pess, "#f6c4b0", "pess",
         f"{ua_pess:.0f} W/K"),
        ("Catalogue family\n(1.3–2.7 % NRMSE)", rr["cat"][0], rr["cat"][1], BLUE, "range",
         f"{rr['cat'][0]:.0f}–{rr['cat'][1]:.0f} W/K"),
        ("AC-110 laminar\n(best estimate, used)", rr["ua_now"], rr["lam"][1], GREEN, "default",
         f"{rr['ua_now']:.0f} W/K (best estimate; {rr['lam'][0]:.0f}–{rr['lam'][1]:.0f})"),
        ("AC-110 turbulent\n(Re$^m$ Pr$^{1/3}$ upper)", rr["turb"][0], rr["turb"][1], LBLUE, "range",
         f"{rr['turb'][0]:.0f}–{rr['turb'][1]:.0f} W/K"),
    ]
    for i, (lab, lo, hi, col, kind, txt) in enumerate(bars):
        if kind == "solid":
            ax_r.barh(i, lo, height=0.56, color=col, zorder=3)
        elif kind == "pess":
            ax_r.barh(i, lo, height=0.56, color=col, edgecolor=RED, hatch="///", lw=1.1, zorder=3)
        elif kind == "default":
            ax_r.barh(i, lo, height=0.56, color=col, zorder=3)
            ax_r.plot([rr["lam"][0], rr["lam"][1]], [i, i], color=INK, lw=2.0, zorder=4)
            ax_r.plot([rr["lam"][0], rr["lam"][1]], [i, i], "|", color=INK, ms=8, mew=1.5, zorder=4)
        else:
            ax_r.barh(i, lo, height=0.56, color=col, alpha=0.38, zorder=2)
            ax_r.barh(i, hi - lo, left=lo, height=0.56, color=col, edgecolor=col, zorder=3)

        tx_x = max(lo, hi) + 10
        ax_r.text(
            tx_x, i, txt, va="center", ha="left",
            fontsize=8.3,
            fontweight="bold" if kind == "default" else "normal",
            color=GREEN if kind == "default" else INK,
        )

    ax_r.axvline(ua_pess, color=RED, ls="--", lw=1.1, zorder=4)
    ax_r.set_yticks(range(len(bars)))
    ax_r.set_yticklabels([b[0] for b in bars], fontsize=8.5, color=INK)
    ax_r.invert_yaxis()
    ax_r.set_xlim(0, 765)
    ax_r.set_xlabel("OK-ELD 4.5 UA at 10 L/min [W/K]")
    ax_r.set_title("(b) Model UA vs family bounds (10 L/min)", loc="left", fontweight="bold", color=INK)
    ax_r.grid(axis="y", visible=False)

    _save(fig, "pr5_s07_radiator_fit.png")


def make_s07b_ac110_nu():
    T_grid = np.linspace(-20.0, 100.0, 241)
    nu_mod = np.array([F.ac110(float(t))["nu"] * 1e6 for t in T_grid])
    nu_hot_cold = np.array([F._nu_hot(float(t)) for t in T_grid if t <= 40.0])
    T_hot_cold = np.array([t for t in T_grid if t <= 40.0])

    kem_key = next(iter(FP["A_viscosity"]["ac110_70C"]))
    nu_kem = FP["A_viscosity"]["ac110_70C"][kem_key]["data"]
    nu70 = F.ac110(70.0)["nu"] * 1e6
    pct_kem = (nu70 - nu_kem) / nu_kem * 100.0
    pct_nrel = (nu70 - NREL_89404_NU_70C) / NREL_89404_NU_70C * 100.0
    weg_nu = F.weg()["nu"] * 1e6

    fig, ax = plt.subplots(figsize=(7.6, 4.8))

    # Layer 1: operating window + cold start line
    ax.axvspan(30.0, 100.0, color="#ededed", alpha=0.75, zorder=0)
    ax.text(65.0, 245.0, "operating window", ha="center", va="center", fontsize=8.8, color=SUB)
    ax.axvline(-20.0, color=SUB, ls=":", lw=1.2, zorder=1)
    ax.text(-18.2, 22.0, "cold start\n−20 °C", ha="left", va="center", fontsize=8.5, color=SUB)

    # Layer 2: pessimistic x1.12 band
    ax.fill_between(
        T_grid, nu_mod, VISC_PESS_FACTOR * nu_mod,
        color=ORANGE, alpha=0.28, zorder=2, label="pessimistic ×1.12",
    )
    ax.plot(T_grid, VISC_PESS_FACTOR * nu_mod, color=ORANGE, lw=0.9, alpha=0.85, zorder=2)

    # Layer 3: Walther model curve (dashed < 0 C extrapolated, solid >= 0 C)
    m_ext = T_grid <= 0.0
    m_int = T_grid >= 0.0
    ax.plot(T_grid[m_int], nu_mod[m_int], color=NAVY, lw=2.3, zorder=4,
            label="Walther (ASTM D341): 0/40 °C (<40), 40/100 °C (≥40)")
    ax.plot(T_grid[m_ext], nu_mod[m_ext], color=NAVY, lw=2.1, ls="--", zorder=4,
            label="Walther extrapolated (< 0 °C)")

    # Layer 4: superseded 40/100-only fit
    ax.plot(T_hot_cold, nu_hot_cold, color="#777777", lw=1.35, ls="--", zorder=3,
            label="40/100-only fit (old, 43.1 cSt @ 0 °C)")
    ax.annotate(
        "40/100-only fit (old)", xy=(-14.0, F._nu_hot(-14.0)), xytext=(-4.0, 155.0),
        fontsize=8.2, color=SUB,
        arrowprops=dict(arrowstyle="->", color=SUB, lw=0.9),
    )

    # Layer 5: AmpCool TDS points
    ax.plot(F.T_TAB, F.AC110["nu_cSt"], "o", color=INK, ms=6.5, zorder=6,
            label="AmpCool TDS (fitted: 0, 40, 100 °C)")

    # Layer 6: 70 C published interpolations / excerpts (open diamonds)
    ax.plot([70.0], [nu_kem], "D", mfc="white", mec=RED, mew=1.9, ms=7.5, zorder=7,
            label="Kemerli 2025: interpolation of same TDS")
    ax.annotate(
        f"{pct_kem:+.1f} %", xy=(70.0, nu_kem), xytext=(78.0, 9.5),
        fontsize=8.8, fontweight="bold", color=RED,
        arrowprops=dict(arrowstyle="->", color=RED, lw=1.0),
    )

    ax.plot([70.0], [NREL_89404_NU_70C], "D", mfc="white", mec=SUB, mew=1.7, ms=6.8, zorder=7,
            label="NREL 89404: unverified (search excerpt)")
    ax.annotate(
        f"{pct_nrel:+.1f} %", xy=(70.0, NREL_89404_NU_70C), xytext=(47.0, 2.0),
        fontsize=8.6, fontweight="bold", color=SUB,
        arrowprops=dict(arrowstyle="->", color=SUB, lw=1.0),
    )

    # Layer 7: WEG 50/50 at 65 C
    ax.plot([65.0], [weg_nu], "s", color="#666666", ms=6.5, zorder=6,
            label="WEG 50/50 @ 65 °C (AC-110 3.7× ν, 2.8× μ)")
    ax.text(67.2, weg_nu, "WEG", va="center", ha="left", fontsize=8.5, fontweight="bold", color="#555555")

    ax.set_yscale("log")
    ax.set_xlim(-24, 104)
    ax.set_ylim(0.85, 320)
    ax.set_xticks([-20, 0, 20, 40, 60, 80, 100])
    ax.set_yticks([1, 2, 5, 10, 20, 50, 100, 300])
    ax.yaxis.set_major_formatter(ScalarFormatter())
    ax.yaxis.set_minor_formatter(NullFormatter())
    ax.set_xlabel("Oil temperature T [°C]")
    ax.set_ylabel("Kinematic viscosity ν [cSt]")

    handles, labels = ax.get_legend_handles_labels()
    handles.append(Patch(facecolor="#ededed", edgecolor="none", label="operating window (30–100 °C)"))
    labels.append("operating window (30–100 °C)")
    ax.legend(
        handles, labels, loc="upper right", bbox_to_anchor=(0.99, 0.89),
        fontsize=7.6, frameon=True, facecolor="white", edgecolor="#dcdcdc", framealpha=0.94,
    )

    _save(fig, "pr5_s07b_ac110_nu.png")


def make_s13_robust():
    cases = [
        ("cont_25", "55 kW\n25 °C"),
        ("cont_40", "55 kW\n40 °C"),
        ("peak_25", "100 kW\n25 °C"),
        ("peak_40", "100 kW\n40 °C (sizing)"),
        ("p150_25", "150 kW*\n25 °C"),
        ("p150_40", "150 kW*\n40 °C"),
    ]
    base = 25.0
    ylim_top = 55.5
    w = 0.28
    fig, ax = plt.subplots(figsize=(8.8, 4.4))

    # Highlight sizing column
    ax.axvspan(2.50, 3.50, color="#fff5ee", zorder=0)

    for i, (key, _) in enumerate(cases):
        t_def = LM["best"][key]["T_bat_in"]
        ax.bar(i - 0.16, t_def - base, bottom=base, width=w, color=BLUE, zorder=3)

        ph = MC["pessimistic_hold"][key]
        if ph is not None:
            t_pess = ph["T_bat_in"]
            t_core = ph["T_core_wg"]
            ax.bar(i + 0.16, t_pess - base, bottom=base, width=w, color=ORANGE, zorder=3)
            if t_pess > TARGET_BAT_IN_C + 0.05:
                ax.text(i + 0.16, t_pess + 0.45, f"{t_pess:.1f}", ha="center", va="bottom",
                        fontsize=8.5, fontweight="bold", color=ORANGE)

            ax.plot([i + 0.36, i + 0.36], [t_pess, t_core], color=SUB, ls=":", lw=1.0, zorder=4)
            ax.plot(i + 0.36, t_core, marker="D", color=RED, ms=7.2, mec="white", mew=1.0, zorder=6)
            if key != "peak_40":
                ax.text(i + 0.36, t_core + 0.7, f"{t_core:.1f}", ha="center", va="bottom",
                        fontsize=8.5, fontweight="bold", color=RED)
        else:
            short_kw = MC["pessimistic"][key]["short"] / 1e3
            bx = i + 0.16
            ax.bar(bx, ylim_top - base, bottom=base, width=w,
                   facecolor="#fdf2ef", edgecolor=RED, hatch="///", lw=0.0, zorder=2)
            ax.plot([bx - w / 2, bx - w / 2], [base, ylim_top], color=RED, lw=1.1, zorder=3)
            ax.plot([bx + w / 2, bx + w / 2], [base, ylim_top], color=RED, lw=1.1, zorder=3)
            ax.text(
                bx, 40.5, f"no steady\nstate\n−{short_kw:.1f} kW",
                ha="center", va="center", fontsize=7.8, fontweight="bold", color=RED,
                bbox=dict(boxstyle="round,pad=0.22", facecolor="white", edgecolor="none", alpha=0.92),
                zorder=5,
            )

    # Reference lines
    ax.axhline(TARGET_BAT_IN_C, color=SUB, ls="--", lw=1.1, zorder=2)
    ax.text(5.48, TARGET_BAT_IN_C, " 30 °C\n target", ha="left", va="center", fontsize=8.4, color=SUB)
    ax.axhline(LIMIT_CORE_C, color=RED, ls="-", lw=1.6, zorder=4)
    ax.text(-0.46, LIMIT_CORE_C + 0.45, "Cell core ≤ 52 °C (hard limit)", ha="left", va="bottom",
            fontsize=8.8, fontweight="bold", color=RED)

    # Sizing-point callout
    pk_ph = MC["pessimistic_hold"]["peak_40"]
    margin_k = LIMIT_CORE_C - pk_ph["T_core_wg"]
    ax.annotate(
        f"Sizing (100/40): inlet {pk_ph['T_bat_in']:.1f} °C,\ncore {pk_ph['T_core_wg']:.1f} °C ({margin_k:.1f} K margin)",
        xy=(3.36, pk_ph["T_core_wg"]), xytext=(1.05, 48.0),
        fontsize=8.5, fontweight="bold", color=INK,
        bbox=dict(boxstyle="round,pad=0.3", facecolor="white", edgecolor=RED, lw=1.0),
        arrowprops=dict(arrowstyle="->", color=RED, lw=1.1),
        zorder=7,
    )

    ax.set_xticks(range(len(cases)))
    ax.set_xticklabels([c[1] for c in cases], fontsize=9.0, color=INK)
    ax.set_xlim(-0.55, 6.08)
    ax.set_ylim(base, ylim_top)
    ax.set_ylabel("Temperature [°C]")
    ax.grid(axis="x", visible=False)

    legend_handles = [
        Patch(facecolor=BLUE, label="Best-estimate battery inlet (30.0 °C)"),
        Patch(facecolor=ORANGE, label="Pessimistic lowest inlet held"),
        Line2D([0], [0], marker="D", color="none", markerfacecolor=RED, markeredgecolor="white",
               markersize=7.5, label="Pessimistic worst cell core (weakest gap)"),
        Patch(facecolor="#fdf2ef", edgecolor=RED, hatch="///", label="Pessimistic: no steady state (shortfall)"),
    ]
    ax.legend(
        handles=legend_handles, loc="upper center", bbox_to_anchor=(0.5, -0.15),
        ncol=2, frameon=False, fontsize=8.4, columnspacing=1.5,
    )
    ax.text(
        0.5, -0.34,
        "*150 kW steady check uses 30 s pulse battery heat; best-estimate cell cores are not stored in JSON.",
        ha="center", va="top", fontsize=7.6, color=SUB, transform=ax.transAxes,
    )

    _save(fig, "pr5_robust.png")


def make_s12b_rjf():
    p = BI["production"]
    nrel_p = BI["nrel_ac110_prototype"]["points"][2]
    ours = BI["ours"]["design_point_jetc"]

    rows = [
        (f"{p[0]['name']}\n({p[0]['coolant']}, NREL meas./CFD)", p[0]["R_jf"], p[0]["PP"], GREY, False),
        (f"{p[1]['name']}\n({p[1]['coolant']}, NREL meas./CFD)", p[1]["R_jf"], p[1]["PP"], GREY, False),
        (f"{p[2]['name']}\n({p[2]['coolant']}, NREL meas./CFD)", p[2]["R_jf"], p[2]["PP"], GREY, False),
        (f"Cree 400 A SiC + Wieland\n({p[3]['coolant']}, back-calc.)", p[3]["R_jf"], p[3]["PP"], ORANGE, False),
        (f"NREL AC-110 prototype\n(test, {nrel_p['flow']} L/min)", nrel_p["R_jf"], nrel_p["PP"], LBLUE, False),
        (f"Ours: jetc F-2 + pkg E\n(AC-110, {ours['flow_inv_lpm']:.0f} L/min, CFD)", ours["R_jf"], ours["PP_inv_W"], NAVY, True),
    ]
    rows.sort(key=lambda r: r[1], reverse=True)

    fig, ax = plt.subplots(figsize=(9.0, 4.2))
    y = np.arange(len(rows))
    for i, (lab, rjf, pp, col, is_ours) in enumerate(rows):
        ax.barh(i, rjf, height=0.58, color=col, zorder=3)
        r_str = f"{rjf:.0f}" if rjf >= 60 else f"{rjf + 1e-6:.1f}"
        pp_str = f"{pp:.2f}" if pp < 0.9 else f"{pp:.1f}"
        ax.text(
            rjf + 1.8, i, f"{r_str}  ({pp_str} W PP)",
            va="center", ha="left", fontsize=8.8,
            fontweight="bold" if is_ours else "normal",
            color=NAVY if is_ours else INK,
        )

    ours_r = ours["R_jf"]
    cree_r = p[3]["R_jf"]
    ax.axvline(ours_r, color=NAVY, ls="--", lw=1.2, zorder=2)

    # Callout 1: reduction vs 2012-2015 IGBTs
    red_lo = (1.0 - ours_r / p[2]["R_jf"]) * 100.0
    red_hi = (1.0 - ours_r / p[0]["R_jf"]) * 100.0
    ax.annotate(
        f"−{red_lo:.0f} to −{red_hi:.0f} % vs 2012–2015 IGBTs\n(mainly ceramic-free pkg E)",
        xy=(ours_r, 1.8), xytext=(95.0, 1.75),
        fontsize=8.6, fontweight="bold", color=INK,
        bbox=dict(boxstyle="round,pad=0.32", facecolor="#f4f7fb", edgecolor=NAVY, lw=0.9),
        arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.0),
        zorder=5,
    )

    # Callout 2: bracket between Cree (row 3) and Ours (row 5)
    bx = 58.0
    ax.plot([bx - 2.0, bx, bx, bx - 2.0], [3.0, 3.0, 5.0, 5.0], color=SUB, lw=1.3, zorder=4)
    ax.text(
        bx + 3.0, 4.0,
        f"Parity with modern SiC ({cree_r + 1e-6:.1f} vs {ours_r:.1f})\nwithin ±6 K CFD uncertainty",
        va="center", ha="left", fontsize=8.5, color=INK,
    )

    ax.set_yticks(y)
    ax.set_yticklabels([r[0] for r in rows], fontsize=8.8, color=INK)
    ax.get_yticklabels()[-1].set_fontweight("bold")
    ax.get_yticklabels()[-1].set_color(NAVY)
    ax.invert_yaxis()
    ax.set_xlim(0, 170)
    ax.set_xlabel("Inverter area-specific thermal resistance  $R''_{j\\text{-}f}$ [mm$^2$K/W]")
    ax.grid(axis="y", visible=False)

    _save(fig, "pr5_s12b_rjf.png")

# Slide 12c: small-part reference prices, 2026-12-06 team cost studies (report/team_brief/2026_12_6_discussion/
# cost_evaluation.md). Retail web prices, USD at ECB 2026-12-04 (GBP 1.29489, EUR 1.08010, KRW 1/1319.85 USD).
# Hollow marker = price not re-verified on the web. PR5 only, not in the final report.
COST_ITEMS = [  # (label, ours low, ours high, grade, [(car, USD, verified)])
    ("V1 split valve\n(proportional)", 50, 150, "D",
     [("Model 3", 192.00, False), ("ID.4", 195.15, True)]),
    ("V3 3-way valve", 113, 247, "C",
     [("EV6", 246.63, True), ("Ioniq 5", 113.34, True), ("EV9", 178.28, True), ("Mach-E", 86.30, True)]),
    ("Oil lines 16 mm\n(ours: 9.2 m set)", 92, 230, "B",
     [("EV6", 40.10, True), ("Ioniq 5", 32.49, True), ("EV9", 41.53, True), ("Mach-E", 119.48, True),
      ("Model 3", 165.00, True), ("ID.4", 44.27, True), ("AMG GT", 69.40, True)]),
    ("5 L expansion tank", 50, 150, "B",
     [("EV6", 125.85, True), ("Ioniq 5", 120.65, True), ("EV9", 81.92, True), ("Mach-E", 69.82, True),
      ("Model 3", 84.00, False), ("ID.4", 46.79, True), ("AMG GT", 72.03, True)]),
    ("Temp. sensors\n(ours: 2 NTC)", 43, 64, "C",
     [("EV6", 31.93, True), ("Ioniq 5", 44.00, True), ("EV9", 39.44, True), ("Mach-E", 3.35, True),
      ("ID.4", 21.70, True), ("AMG GT", 123.35, True)]),
    ("F2 filter\n(HYDAC LF 30)", 225, 408, "A", []),
    ("V6 drain + bleed", 11, 11, "D",
     [("EV6", 8.48, True), ("Ioniq 5", 12.83, True), ("EV9", 8.48, True), ("Mach-E", 11.73, True),
      ("Model 3", 3.50, True)]),
]
COST_CARS = {"EV6": "o", "Ioniq 5": "s", "EV9": "D", "Mach-E": "^", "Model 3": "v", "ID.4": "P", "AMG GT": "*"}


def make_s12c_cost():
    lo = sum(r[1] for r in COST_ITEMS)
    hi = sum(r[2] for r in COST_ITEMS)
    assert (lo, hi) == (584, 1260), (lo, hi)  # cost_evaluation.md section 4
    fig, ax = plt.subplots(figsize=(6.4, 4.9))
    for i, (lab, a, b, g, pts) in enumerate(COST_ITEMS):
        ax.plot([a, b], [i, i], color=NAVY, lw=7, solid_capstyle="butt", alpha=0.85, zorder=3)
        if a == b:  # single budget value: draw a tick so it shows
            ax.plot([a], [i], marker="|", ms=13, mew=3, color=NAVY, zorder=3)
        if not pts:
            ax.text(a, i + 0.3, "no OEM equivalent listed", fontsize=7.6, color=SUB, va="center", ha="right")
        for k, (car, usd, ok) in enumerate(pts):
            ax.scatter(usd, i + 0.26 + 0.035 * (k % 2), marker=COST_CARS[car], s=34, zorder=4, lw=0.9,
                       facecolor=SUB if ok else "white", edgecolor=SUB)
        ax.text(560, i, g, ha="center", va="center", fontsize=10, fontweight="bold",
                color={"A": GREEN, "B": NAVY, "C": ORANGE, "D": RED}[g])
    ax.text(560, -0.85, "grade", ha="center", fontsize=8, color=SUB)
    ax.set_xscale("log")
    ax.set_xlim(2.5, 700)
    ax.set_xticks([3, 10, 30, 100, 300])
    ax.set_xticklabels(["3", "10", "30", "100", "300"])
    ax.set_yticks(range(len(COST_ITEMS)))
    ax.set_yticklabels([r[0] for r in COST_ITEMS], fontsize=8.6, color=INK)
    ax.set_ylim(len(COST_ITEMS) - 0.4, -1.1)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Price per item [USD, retail, 2026-12]")
    h = [Patch(color=NAVY, label="ours: plausible range")]
    h += [Line2D([], [], ls="", marker=m, color=SUB, label=c) for c, m in COST_CARS.items()]
    ax.legend(handles=h, loc="lower center", bbox_to_anchor=(0.45, 1.0), ncol=4, fontsize=7.6, frameon=False, handlelength=1.6,
              handletextpad=0.4, columnspacing=0.9)
    ax.text(0.0, -0.17, f"Sum of 7 items: USD {lo}\u2013{hi:,} (team point USD 825 inside).  Hollow = not re-verified.",
            transform=ax.transAxes, fontsize=7.8, color=SUB)
    _save(fig, "pr5_s12c_cost.png")


def main():
    check_slide_numbers()
    make_s07_radiator_fit()
    make_s07b_ac110_nu()
    make_s13_robust()
    make_s12b_rjf()
    make_s12c_cost()


if __name__ == "__main__":
    main()
