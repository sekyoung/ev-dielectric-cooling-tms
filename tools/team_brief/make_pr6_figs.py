"""PR6 final-talk figures (report/team_brief/2026_12_16_PR6/figs/, 200 dpi):
  pr6_s02_journey.png   slide 2: 3-stage method strip + AI-review feedback loop
  pr6_s03_fluid.png     slide 3: AC-110 / WEG 50-50 ratios at 65 C + insulation callout
  pr6_s04_matrix.png    slide 4: 10 L/min T_j, 3 kPa matrix, jetc section, F-2 gyroid 3-D iso + eq.
  pr6_s05_battery.png   slide 5: geometry, pack manifold schematic, battery CFD maps
  pr6_s06_loop.png      slide 6: loop schematic cropped from td_loop.png
  pr6_s07_sankey.png    slide 7: sizing-point (100 kW / 40 C) heat-flow diagram
  pr6_s08_tradeoff.png  slide 8: 6-case auxiliary power (M0 vs separate + M1) & delta cards
  pr6_s09_evidence.png  slide 9: 3-panel validation (CFD parity, pump fit, loop balance)
  pr6_s10_materials.png slide 10: loop materials/safety callouts + priced-parts cost bar
Run: /home/<user>/Desktop/thermoproject/.venv/bin/python tools/team_brief/make_pr6_figs.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.gridspec import GridSpec  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Patch, PathPatch, Rectangle  # noqa: E402
from matplotlib.path import Path  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from mpl_toolkits.mplot3d.art3d import Poly3DCollection  # noqa: E402
from skimage.measure import marching_cubes  # noqa: E402
import numpy as np  # noqa: E402

import fluids as F  # noqa: E402
import component_models as CM_mod  # noqa: E402
from pr6_inlet_section import draw_inlet_section  # noqa: E402

ROOT = projpaths.ROOT
OUT = os.path.join(ROOT, "report", "team_brief", "2026_12_16_PR6", "figs")
os.makedirs(OUT, exist_ok=True)


def load_json(name):
    with open(projpaths.res(name)) as f:
        return json.load(f)


LM = load_json("loop_model.json")
SM = load_json("separate_model.json")
FP15 = load_json("flowpath_model_dT15.json")
CF = load_json("cfd_finalists.json")
CB = load_json("cfd_batt_sb2.json")
BM = load_json("batt_manifold_sb2.json")
C_SPREAD = load_json("cfd_batt_spread.json")
B_SEARCH = load_json("batt_inlet_search.json")
IB = load_json("inv_basis_check.json")
CMOD = load_json("cfd_module.json")
CREPRO = load_json("cfd_repro.json")
C200 = load_json("concentric200_chart.json")
MS = load_json("model_summary.json")
FC = load_json("fastcharge_cells.json")

# Shared PR6 deck palette (spec_visual_common.md)
INK = "#1A1A1A"
SUB = "#5A5A5A"
GRID = "#E0E0E0"
TRACK = "#ECECEC"

# Role colours (exact hex from spec_visual_common.md)
C_BATT = "#2E9E5B"   # battery (green)
C_INV = "#2F6DB5"    # inverter (blue)
C_MOT = "#E07B24"    # motor (orange)
C_OIL = "#E8A317"    # AC-110 oil / loop (amber)
C_CH = "#7B4FA8"     # refrigerant / chiller (purple)
C_RAD = "#7A8A99"    # radiator / ambient air (slate)
C_RISK = "#D64545"   # open / risk accent (red)

# Temperature colour map endpoints (diverging 25-85 C)
T_COLD = "#2C7BB6"
T_MID = "#FFFFBF"
T_HOT = "#D7191C"

# Soft tints derived from role colours (card fills, hatched backgrounds, secondary bars)
BATT_TINT = "#EBF6EF"
INV_TINT = "#EBF2FA"
INV_MID = "#6B9AD0"
INV_LIGHT = "#A6C4E5"
MOT_TINT = "#FDF2E9"
OIL_TINT = "#FDF6E7"
OIL_DARK = "#9A6808"
OIL_LIGHT = "#F5D07A"
CH_TINT = "#F3EEF8"
RAD_TINT = "#F1F3F5"
RAD_LIGHT = "#CBD3DA"
RISK_TINT = "#FBECEC"

plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "font.family": "DejaVu Sans",
    "font.size": 9.5,
    "axes.edgecolor": SUB,
    "axes.labelcolor": INK,
    "axes.labelsize": 10.0,
    "axes.titlesize": 10.6,
    "xtick.color": SUB,
    "ytick.color": SUB,
    "xtick.labelsize": 9.0,
    "ytick.labelsize": 9.0,
    "axes.grid": True,
    "grid.color": GRID,
    "grid.linewidth": 0.6,
    "axes.spines.top": False,
    "axes.spines.right": False,
})

DPI = 200
CASES_ORDER = [
    ("cont_25", "55 kW\n25 °C"),
    ("cont_40", "55 kW\n40 °C"),
    ("peak_25", "100 kW\n25 °C"),
    ("peak_40", "100 kW\n40 °C\n(sizing)"),
    ("p150_25", "150 kW*\n25 °C"),
    ("p150_40", "150 kW*\n40 °C"),
]

# Slide 4 F-2 gyroid lattice parameters (C_inverter_selection.tex tab:inv-lattice, 03a_inverter.tex:101)
F2_GYROID = dict(a_mm=2.5, H_mm=4.0, phi_root=0.5, phi_cover=0.8, passing_sphere_mm=1.02)

# Slide 5 BYD Blade 2.0 cell & immersion gap geometry (03b_battery.tex tab:bat-cell/manifold, E_battery_design.tex tab:bat-geomdata)
BATT_GEO = dict(
    cell_w_mm=429.0,
    cell_h_mm=126.0,
    cell_t_mm=20.0,
    gap_mm=2.0,
    pitch_mm=22.0,
    slot_b_mm=1.5,
    slot_s_mm=1.5,
    chamber_w_mm=10.0,
    chamber_h_mm=10.0,
    n_exits=5,
    exit_d_mm=2.0,
    plate_t_mm=1.0,
    row_hdr_mm=20.0,
    main_hdr_mm=35.0,
)

# Slide 10 priced-parts breakdown (13_cost.tex tab:price; USD single-unit list/estimate)
S10_COST_ITEMS = [
    ("Radiator + fan", 2140, 2140),
    ("Valves, F2, 6 L tank, hose", 700, 1260),
    ("AC-110 (51.2 L)", 510, 1540),
    ("Chiller (proxy)", 540, 540),
    ("Relief + strainer", 60, 180),
]


def _inv_sizing_tj():
    """Sizing-point T_j for A+E, jetc, par at 10 L/min via eq:inv-tj (03a_inverter.tex tab:inv-headline)."""
    pk40 = LM["best"]["peak_40"]
    q_die = pk40["Q_inv"] / 18.0
    t_in = pk40["T_inv_in"]
    out = {}
    for label, key in [("A+E", "mod_pins_q3.33_c24"), ("jetc", "mod_jetc_q3.33_c24"), ("par", "mod_par_q3.33")]:
        tj_ref = CMOD["runs"][key]["T_max_C"] + 3.63
        theta_ref = tj_ref - 65.0
        out[label] = 65.0 + theta_ref * (q_die / 113.4) ** 0.968 + 1.053 * (t_in - 65.0)
    return out


def check_slide_numbers():
    """Assert every plotted number against results JSONs, fluids.py, and final report."""
    # Slide 3: AC-110 / WEG 50-50 ratios at 65 C (02_basis.tex)
    a, w = F.ac110(65.0), F.weg(65.0)
    assert round(a["k"] / w["k"], 2) == 0.32
    assert round(a["mu"] / w["mu"], 1) == 2.8
    assert round((a["rho"] * a["cp"]) / (w["rho"] * w["cp"]), 2) == 0.50
    assert F.AC110["dielectric_kV_2mm"] == ">60"

    # Slide 4: inverter sizing-point T_j & 3 kPa matrix (03a_inverter.tex tab:inv-headline, tab:inv-matrix)
    tjs = _inv_sizing_tj()
    assert round(tjs["A+E"], 1) == 75.2, tjs
    assert round(tjs["jetc"], 1) == 73.4, tjs
    assert round(LM["best"]["peak_40"]["Tj_inv"], 1) == 73.4
    assert round(tjs["par"], 1) == 72.7, tjs

    m3 = CF["basis"]["equal_dp_3kPa"]
    assert round(m3["A + E (pins)"]["total"], 2) == 3.27
    assert round(m3["Jet-fed gyroid (jetc)"]["total"], 2) == 3.02
    assert round(m3["Sung-type hybrid"]["total"], 2) == 3.09
    assert round(m3["Sung-type hybrid"]["Tj"], 1) == 267.0
    assert 16.0 <= IB["bases"]["pins"]["eqdp_3"]["inv_lpm"] <= 17.0
    assert 19.0 <= IB["bases"]["jetc"]["eqdp_3"]["inv_lpm"] <= 20.0
    # F-2 gyroid geometry (C_inverter_selection.tex:59-61, 03a_inverter.tex:101)
    assert F2_GYROID["a_mm"] == 2.5
    assert F2_GYROID["H_mm"] == 4.0
    assert F2_GYROID["phi_root"] == 0.5 and F2_GYROID["phi_cover"] == 0.8
    assert F2_GYROID["passing_sphere_mm"] == 1.02 and F2_GYROID["passing_sphere_mm"] >= 1.0

    # Slide 5: Blade 2.0 cell, 2 mm gap, redesigned chamber inlet (03b_battery.tex, E_battery_design.tex)
    blade = next(c for c in FC["cells"] if "Short Blade 2.0" in c["cell"])
    assert blade["dims_mm"] == "429x126x20"
    assert blade["design_fit"]["flow_len_mm"] == BATT_GEO["cell_h_mm"]
    assert blade["design_fit"]["cell_thickness_mm"] == BATT_GEO["cell_t_mm"]
    assert BATT_GEO["cell_t_mm"] + BATT_GEO["gap_mm"] == BATT_GEO["pitch_mm"] == 22.0
    assert BM["chosen"]["slot_mm"] == [BATT_GEO["slot_b_mm"], BATT_GEO["slot_s_mm"]]
    assert BM["chosen"]["a_mm"] == BATT_GEO["row_hdr_mm"] == 20.0
    assert BM["chosen"]["A_mm"] == BATT_GEO["main_hdr_mm"] == 35.0
    assert BM["chosen"]["row"] == "Z" and BM["chosen"]["pack"] == "U"
    ch_new = next(
        r for r in B_SEARCH["evaluated"]
        if r["layout"] == "chamber" and r["N"] == 5 and r["d"] == 2.0 and r["r"] == 1.5
    )
    assert round(ch_new["dp120_Pa"] / 1e3, 1) == 25.2
    assert round(ch_new["oil_L"], 1) == 16.8
    assert round(ch_new["mc_p5_18"], 3) == 0.912
    assert round(ch_new["mc_p5_120"], 3) == 0.932
    scale_204_200 = lambda t: 30.0 + (t - 30.0) * (204.0 / 200.0)
    assert round(scale_204_200(C_SPREAD["batt_spread_centre_fc_ct"]["core_600s"]["fc_bound"]), 1) == 88.7
    assert round(scale_204_200(C_SPREAD["batt_spread_centre_fc_ft"]["core_600s"]["fc_bound"]), 1) == 94.2
    assert round(scale_204_200(C_SPREAD["batt_spread_chamberbig_fc_f"]["core_600s"]["fc_bound"]), 1) == 64.8
    assert round(scale_204_200(C_SPREAD["batt_spread_chamberbig_fc_f"]["core_600s"]["fc_model"]), 1) == 46.3
    assert round(CB["batt_sb2_plate_fc"]["T_core_max_C"], 1) == 88.1

    # Slide 7: sizing-point heat flow (loop_model.json best.peak_40, ±0.01 kW)
    pk40 = LM["best"]["peak_40"]
    assert abs(pk40["Q_mot"] / 1e3 - 9.99) < 0.01
    assert abs(pk40["Q_batt"] / 1e3 - 4.05) < 0.01
    assert abs(pk40["Q_inv"] / 1e3 - 0.84) < 0.01
    assert abs(pk40["Q_tot"] / 1e3 - 14.88) < 0.01
    assert abs(pk40["Q_rad"] / 1e3 - 7.33) < 0.01
    assert abs(pk40["Q_ch"] / 1e3 - 7.59) < 0.01
    assert abs(pk40["Q_ch_max"] / 1e3 - 8.66) < 0.01
    assert abs(pk40["balance_err"] * 100.0 - 0.23) < 0.01
    assert abs((pk40["Q_ch_max"] / pk40["Q_ch"] - 1.0) * 100.0 - 14.2) < 0.1

    # Slide 8: integrated M0 vs separate + M1 (separate_model.json, flowpath_model_dT15.json, 14_separate_summary.tex)
    assert round(SM["points"]["peak_40"]["integrated"]["aux"]) == 3113
    assert round(SM["points"]["peak_40"]["separate"]["aux"]) == 963
    assert SM["points"]["p150_40"]["separate"]["feasible"] is False
    assert round(SM["points"]["p150_40"]["separate"]["drive"]["T_mot_out"]) == 114
    assert SM["parts"]["integrated"]["n_parts"] == 10
    assert SM["parts"]["separate"]["n_parts"] == 11
    assert round(SM["parts"]["added_valves"]["delta_wet_kg"], 1) == 4.2
    assert round(SM["points"]["peak_40"]["integrated"]["Tj"]) == 73
    assert round(SM["points"]["peak_40"]["separate"]["Tj"]) == 92
    m1 = FP15["cases"]["peak_40"]["M1"]
    assert round(m1["W_aux"]) == 1469
    assert round(m1["dT_battery"], 1) == 14.4
    # slide 8 bullet: sizing-point aux-energy penalty at 120 km/h (14_separate_summary.tex, 17.9 Wh/km)
    pk = SM["points"]["peak_40"]
    assert round((pk["integrated"]["aux"] - pk["separate"]["aux"]) / 120.0, 1) == 17.9
    # slide 4 footnote: sizing load basis
    assert round(LM["best"]["peak_40"]["Q_inv"] / 18.0, 1) == 46.9
    assert round(LM["best"]["peak_40"]["T_inv_in"], 1) == 37.6

    # Slide 9: CFD parity (D_inverter_cfd.tex tab:inv-val), pump fit, loop heat balance
    osman_meas = [x["R_paper"] for x in CREPRO["comparison"]["osman"]]
    osman_cfd = [CREPRO["runs"]["osman"]["2_fine"][k]["R_mm2KW"] for k in ("6.17", "9.25", "13.8")]
    moreno_meas = [x["R_paper"] for x in CREPRO["comparison"]["moreno"]]
    moreno_cfd = [x["R_2"] for x in CREPRO["comparison"]["moreno"]]
    for got, exp in zip(osman_meas, (13.55, 11.60, 10.33)):
        assert abs(got - exp) < 0.01
    for got, exp in zip(osman_cfd, (11.25, 10.15, 9.35)):
        assert abs(got - exp) < 0.02
    for got, exp in zip(moreno_meas, (31.9, 25.3, 20.2)):
        assert abs(got - exp) < 0.05
    for got, exp in zip(moreno_cfd, (27.7, 22.5, 18.5)):
        assert abs(got - exp) < 0.06

    p_score = MS["fits"]["pump_concentric200"]["score"]
    assert p_score["N"] == 138
    assert round(p_score["RMSE"], 2) == 0.10

    for c, _ in CASES_ORDER:
        err_pct = abs(LM["best"][c]["balance_err"]) * 100.0
        assert 0.0 < err_pct < 0.30, (c, err_pct)

    # Slide 10: materials, safety and cost (12_materials.tex, 13_cost.tex tab:price, 02_basis.tex)
    assert F.AC110["flash_C"] == 193
    assert F.AC110["dielectric_kV_2mm"] == ">60"
    assert round(51.2 * 10, -1) == 510 and round(51.2 * 30, -1) == 1540
    s10_lo = sum(lo for _, lo, _ in S10_COST_ITEMS)
    s10_hi = sum(hi for _, _, hi in S10_COST_ITEMS)
    assert round(s10_lo, -2) == 4000 and round(s10_hi, -2) == 5700, (s10_lo, s10_hi)
    # Integrated-vs-separate differential (13_cost.tex): USD 522-923 added minus V1 (USD 50-150) -> 370-870
    assert round(522 - 150, -1) == 370 and round(923 - 50, -1) == 870


def _shaded_box(x0, x1, y0, y1, z0, z1, base_rgb, alpha=1.0):
    """Build 6 quads + 2-light Lambertian/specular RGBA colours for an axis-aligned 3-D box (no diagonal lines)."""
    v = np.array([
        [x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0],
        [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1],
    ], dtype=float)
    # 6 faces, outward CCW winding
    quad_idx = np.array([
        (0, 3, 2, 1),  # -z
        (4, 5, 6, 7),  # +z
        (0, 1, 5, 4),  # -y
        (2, 3, 7, 6),  # +y
        (0, 4, 7, 3),  # -x
        (1, 2, 6, 5),  # +x
    ])
    quads = v[quad_idx]

    v0, v1, v2 = quads[:, 0], quads[:, 1], quads[:, 2]
    normals = np.cross(v1 - v0, v2 - v0)
    normals = normals / np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 1e-12)

    light1 = np.array([-0.45, -0.60, 0.66])
    light1 /= np.linalg.norm(light1)
    light2 = np.array([0.60, -0.55, 0.58])
    light2 /= np.linalg.norm(light2)
    diff = 0.56 * np.clip(normals @ light1, 0.0, 1.0) + 0.24 * np.clip(normals @ light2, 0.0, 1.0)
    shade = np.clip(0.40 + diff, 0.32, 1.12)

    base = np.asarray(base_rgb, dtype=float)
    rgb = np.clip(base[None, :] * shade[:, None], 0.0, 1.0)
    spec = np.clip(normals @ light1, 0.0, 1.0) ** 10
    rgb = np.clip(rgb + 0.18 * spec[:, None], 0.0, 1.0)
    rgba = np.concatenate([rgb, np.full((len(quads), 1), alpha)], axis=1)
    return quads, rgba


def _render_battery_cells_3d(ax):
    """Render exploded 3-D cutaway of 3 BYD Blade 2.0 cells, 2 mm gaps, 1.50 mm slot + 10x10 mm chamber + 5x2.0 mm exits, and return header."""
    t_cell = BATT_GEO["cell_t_mm"]     # 20 mm
    g = BATT_GEO["gap_mm"]             # 2 mm
    h = BATT_GEO["cell_h_mm"]          # 126 mm
    a_hdr = BATT_GEO["row_hdr_mm"]     # 20 mm square row supply & return headers (Z-type row)
    w_ch = BATT_GEO["chamber_w_mm"]    # 10 mm chamber width
    h_ch = BATT_GEO["chamber_h_mm"]    # 10 mm chamber height
    y_cut = 96.0                       # cutaway along the 429 mm face so 2 mm gaps + exits read clearly

    # Palette RGBs (0..1)
    rgb_cell = np.array([0.180, 0.620, 0.357])    # C_BATT #2E9E5B
    rgb_cu = np.array([0.85, 0.49, 0.21])         # warm copper tabs
    rgb_oil = np.array([0.910, 0.639, 0.090])     # C_OIL #E8A317
    rgb_plate = np.array([0.478, 0.541, 0.600])   # C_RAD #7A8A99 drilled plates
    rgb_cham = np.array([0.420, 0.604, 0.816])    # INV_MID #6B9AD0 10x10 mm foot chamber
    rgb_hdr_in = np.array([0.173, 0.482, 0.714])  # T_COLD #2C7BB6 supply header (cool in)
    rgb_hdr_out = np.array([0.843, 0.098, 0.110]) # T_HOT #D7191C return header (warm out)
    rgb_slot = np.array([0.102, 0.302, 0.451])    # deep blue-ink slot / exit openings

    n_cells = 3
    pitch = t_cell + g                 # 22 mm
    x_total = n_cells * pitch + g      # 68 mm (4 gaps + 3 cells)

    # Exploded vertical spacing: supply header -> 1.50 mm restrictor plate -> 10x10 mm chambers -> 5x2.0 mm exit plate -> cells -> return header
    z_u0, z_u1 = -3.0, 0.0             # upper drilled plate (5x dia 2.0 mm exits; 1 mm actual, 3 mm visual)
    z_c0, z_c1 = z_u0 - h_ch, z_u0     # 10 x 10 mm foot chamber along each gap
    z_l0, z_l1 = z_c0 - 3.0, z_c0      # lower plate with 1.50 x 1.50 mm restrictor slot (offset between exits)
    z_h0, z_h1 = z_l0 - a_hdr, z_l0    # 20 x 20 mm square row supply header
    z_lift = 24.0                      # exploded gap between upper plate and cell bottoms
    z_cell_top = z_lift + h            # 150 mm
    z_ret_gap = 18.0                   # exploded gap between cell tops and row return header
    z_r0, z_r1 = z_cell_top + z_ret_gap, z_cell_top + z_ret_gap + a_hdr

    ax.computed_zorder = False

    # 1. Bottom square row supply header (20 x 20 mm, cool in from left)
    y_h0, y_h1 = 36.0, 36.0 + a_hdr
    sy_c = 0.5 * (y_h0 + y_h1)
    quads_h, rgba_h = _shaded_box(-10.0, x_total + 2.0, y_h0, y_h1, z_h0, z_h1, rgb_hdr_in, alpha=0.98)
    ax.add_collection3d(Poly3DCollection(quads_h, facecolors=rgba_h, edgecolors="#1A4D73", linewidths=0.45, zorder=1))
    ax.quiver(-28.0, sy_c, 0.5 * (z_h0 + z_h1), 17.5, 0.0, 0.0,
              color=T_COLD, arrow_length_ratio=0.35, linewidth=2.3, zorder=3)

    # 2. Lower plate + offset 1.50 mm restrictor slots feeding the 10 x 10 mm chambers
    quads_lp, rgba_lp = _shaded_box(-5.0, x_total + 5.0, 0.0, y_cut, z_l0, z_l1, rgb_plate, alpha=0.95)
    ax.add_collection3d(Poly3DCollection(quads_lp, facecolors=rgba_lp, edgecolors="#4B5661", linewidths=0.40, zorder=2))
    gap_xs = [i * pitch for i in range(n_cells + 1)]
    for gx in gap_xs:
        xc = gx + 0.5 * g
        # Offset 1.50 mm restrictor slot (at y = 46 mm, between exits at y = 20 and y = 76 mm)
        quads_s, rgba_s = _shaded_box(xc - 1.3, xc + 1.3, 43.5, 48.5, z_l1, z_l1 + 1.5, rgb_slot, alpha=1.0)
        ax.add_collection3d(Poly3DCollection(quads_s, facecolors=rgba_s, edgecolors=INK, linewidths=0.30, zorder=2.5))
        # 10 x 10 mm chamber running along the foot of the gap
        quads_ch, rgba_ch = _shaded_box(xc - 0.5 * w_ch, xc + 0.5 * w_ch, 0.0, y_cut,
                                        z_c0, z_c1, rgb_cham, alpha=0.82)
        ax.add_collection3d(Poly3DCollection(quads_ch, facecolors=rgba_ch, edgecolors="#1F4E80", linewidths=0.45, zorder=3))

    # 3. Upper drilled plate + visible dia 2.0 mm exits along each gap + cool blue rising arrows
    quads_up, rgba_up = _shaded_box(-5.0, x_total + 5.0, 0.0, y_cut, z_u0, z_u1, rgb_plate, alpha=0.96)
    ax.add_collection3d(Poly3DCollection(quads_up, facecolors=rgba_up, edgecolors="#4B5661", linewidths=0.45, zorder=4))
    exit_ys = (18.0, 74.0)  # two of the five dia 2.0 mm exits visible in this cutaway (restrictor offset at y=46)
    for gx in gap_xs:
        xc = gx + 0.5 * g
        for ey in exit_ys:
            quads_e, rgba_e = _shaded_box(xc - 1.4, xc + 1.4, ey - 2.2, ey + 2.2,
                                          z_u1, z_u1 + 2.0, rgb_slot, alpha=1.0)
            ax.add_collection3d(Poly3DCollection(quads_e, facecolors=rgba_e, edgecolors=INK, linewidths=0.30, zorder=4.5))
            ax.quiver(xc, ey, z_u1 + 2.2, 0.0, 0.0, z_lift - 4.0,
                      color=T_COLD, arrow_length_ratio=0.34, linewidth=1.55, zorder=5)

    # 4. 3 BYD Blade 2.0 cells interleaved with 2 internal 2 mm oil gaps
    for i in range(n_cells):
        cx0 = g + i * pitch
        cx1 = cx0 + t_cell
        quads_c, rgba_c = _shaded_box(cx0, cx1, 0.0, y_cut, z_lift, z_cell_top, rgb_cell, alpha=0.98)
        ax.add_collection3d(Poly3DCollection(quads_c, facecolors=rgba_c, edgecolors="#185932",
                                             linewidths=0.50, zorder=6 + 2 * i))
        quads_t, rgba_t = _shaded_box(cx0 + 4.5, cx1 - 4.5, y_cut - 18.0, y_cut - 6.0,
                                      z_cell_top, z_cell_top + 6.0, rgb_cu, alpha=1.0)
        ax.add_collection3d(Poly3DCollection(quads_t, facecolors=rgba_t, edgecolors="#8A4B1C",
                                             linewidths=0.35, zorder=13))
        if i < n_cells - 1:
            gx = cx1
            quads_o, rgba_o = _shaded_box(gx + 0.15, gx + g - 0.15, 0.0, y_cut,
                                          z_lift, z_cell_top, rgb_oil, alpha=0.88)
            ax.add_collection3d(Poly3DCollection(quads_o, facecolors=rgba_o, edgecolors=OIL_DARK,
                                                 linewidths=0.35, zorder=7 + 2 * i))

    # 5. Warm orange/red upward drain arrows leaving each 2 mm gap into the top row return header
    for gx in gap_xs:
        xc = gx + 0.5 * g
        ax.quiver(xc, sy_c, z_cell_top + 1.5, 0.0, 0.0, z_ret_gap - 2.5,
                  color=T_HOT, arrow_length_ratio=0.40, linewidth=1.8, zorder=14)

    # 6. Top square row return header (20 x 20 mm, warm out to right)
    quads_r, rgba_r = _shaded_box(-2.0, x_total + 10.0, y_h0, y_h1, z_r0, z_r1, rgb_hdr_out, alpha=0.96)
    ax.add_collection3d(Poly3DCollection(quads_r, facecolors=rgba_r, edgecolors="#8A1416", linewidths=0.45, zorder=15))
    ax.quiver(x_total + 10.0, sy_c, 0.5 * (z_r0 + z_r1), 16.5, 0.0, 0.0,
              color=T_HOT, arrow_length_ratio=0.35, linewidth=2.3, zorder=16)

    ax.set_xlim(-29.0, x_total + 28.0)
    ax.set_ylim(-5.0, y_cut + 5.0)
    ax.set_zlim(z_h0 - 5.0, z_r1 + 5.0)
    ax.set_box_aspect((x_total + 57.0, y_cut + 10.0, z_r1 - z_h0 + 10.0))
    ax.view_init(elev=18, azim=-56)
    ax.set_axis_off()
    ax.patch.set_alpha(0.0)


def make_s05_battery_full():
    """Backup B17 (was slide 5): (a) 3-D Blade cells + 2 mm gaps + chamber/exits, (b) pack manifold, (c) single-slot vs new-inlet CFD."""
    cmp_img = plt.imread(os.path.join(ROOT, "report", "phase1", "battery", "figs", "batt_inlet_compare.png"))
    assert cmp_img.shape[:2] == (817, 1852), cmp_img.shape  # crop boxes below depend on the source layout

    scale_204_200 = lambda t: 30.0 + (t - 30.0) * (204.0 / 200.0)
    t_slot_lo = scale_204_200(C_SPREAD["batt_spread_centre_fc_ct"]["core_600s"]["fc_bound"])
    t_slot_hi = scale_204_200(C_SPREAD["batt_spread_centre_fc_ft"]["core_600s"]["fc_bound"])
    t_new_71 = scale_204_200(C_SPREAD["batt_spread_chamberbig_fc_f"]["core_600s"]["fc_bound"])
    t_new_33 = scale_204_200(C_SPREAD["batt_spread_chamberbig_fc_f"]["core_600s"]["fc_model"])
    t_plate = CB["batt_sb2_plate_fc"]["T_core_max_C"]
    assert round(t_slot_lo) == 89 and round(t_slot_hi) == 94
    assert round(t_new_71, 1) == 64.8 and round(t_new_33, 1) == 46.3
    assert round(t_plate, 1) == 88.1

    ch = BM["chosen"]
    assert (ch["Nr"], ch["n"], ch["a_mm"], ch["A_mm"], ch["row"], ch["pack"]) == (4, 51, 20, 35, "Z", "U")
    ch_new = next(
        r for r in B_SEARCH["evaluated"]
        if r["layout"] == "chamber" and r["N"] == 5 and r["d"] == 2.0 and r["r"] == 1.5
    )
    dp18 = LM["best"]["peak_40"]["dp"]["battery"]
    assert round(dp18 / 1e3, 2) == 0.77 and LM["best"]["peak_40"]["V_battery"] == 18.0
    dp120_new = ch_new["dp120_Pa"] / 1e3
    f18_new = ch_new["mc_p5_18"]
    f120_new = ch_new["mc_p5_120"]

    fig = plt.figure(figsize=(11.8, 3.95))
    head = dict(fontsize=12.0, fontweight="bold", color=INK, ha="left", va="top")

    # (a) 3-D isometric cutaway of Blade 2.0 cells, 2 mm gaps, 1.50 mm slot + 10x10 mm chamber + 5x dia 2.0 mm exits
    ax_3d = fig.add_axes([-0.035, 0.07, 0.30, 0.87], projection="3d")
    _render_battery_cells_3d(ax_3d)
    fig.text(0.0, 1.0, "(a) Cells, gaps & chamber inlet", **head)
    fig.text(0.222, 0.89, "20 mm return\n(warm out →)", ha="left", va="top",
             fontsize=9.2, fontweight="bold", color=T_HOT, linespacing=1.15)
    fig.text(0.222, 0.66, "20 mm cells\n+ 2 mm gaps", ha="left", va="center",
             fontsize=9.2, fontweight="bold", color=C_BATT, linespacing=1.15)
    fig.text(0.222, 0.47, "126 mm flow ↑", ha="left", va="center",
             fontsize=9.2, fontweight="bold", color=OIL_DARK)
    fig.text(0.222, 0.30, "5×Ø2.0 mm exits\n10×10 mm chamber", ha="left", va="center",
             fontsize=9.0, fontweight="bold", color=C_INV, linespacing=1.18)
    fig.text(0.222, 0.13, "1.50×1.50 mm restrictor\n+ 20 mm supply", ha="left", va="center",
             fontsize=9.0, fontweight="bold", color=T_COLD, linespacing=1.15)
    fig.text(0.165, 0.04, "429×126×20 mm · +11 mm height",
             ha="center", va="top", fontsize=9.4, color=INK)

    # (b) manifold schematic: 4 Z-type rows, ports at one end (U-type pack)
    ax = fig.add_axes([0.365, 0.27, 0.215, 0.61])
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    for r in range(4):
        y = 1.0 + 2.3 * r
        ax.plot([1.0, 8.2], [y, y], color=T_COLD, lw=2.8)
        ax.plot([2.0, 9.2], [y + 1.3, y + 1.3], color=T_HOT, lw=2.8)
        for x in np.linspace(2.3, 7.9, 9):
            ax.annotate("", xy=(x, y + 1.25), xytext=(x, y + 0.05),
                        arrowprops=dict(arrowstyle="-|>", color=C_OIL, lw=1.1))
    ax.plot([1.0, 1.0], [1.0, 9.8], color=T_COLD, lw=4.5)
    ax.plot([9.2, 9.2], [2.3, 9.8], color=T_HOT, lw=4.5)
    ax.annotate("", xy=(1.0, 8.9), xytext=(1.0, 10.4), arrowprops=dict(arrowstyle="-|>", color=T_COLD, lw=2.8))
    ax.annotate("", xy=(9.2, 10.4), xytext=(9.2, 8.9), arrowprops=dict(arrowstyle="-|>", color=T_HOT, lw=2.8))
    ax.text(1.5, 10.1, "in", fontsize=10.8, fontweight="bold", color=T_COLD, va="center")
    ax.text(8.7, 10.1, "out", fontsize=10.8, fontweight="bold", color=T_HOT, va="center", ha="right")
    fig.text(0.365, 1.0, "(b) 4 rows × 51 gaps", **head)
    fig.text(0.472, 0.25,
             f"18 L/min: Δp {dp18 / 1e3:.2f} kPa, p5 {f18_new:.3f}\n"
             f"120 L/min: Δp {dp120_new:.1f} kPa, p5 {f120_new:.3f}\n"
             f"headers + ch.: {ch_new['oil_L']:.1f} L (+8.8 L)",
             ha="center", va="top", fontsize=9.6, color=INK, linespacing=1.32)

    # (c) Single-slot jet short-circuit vs redesigned chamber + 5x dia 2.0 mm inlet (from batt_inlet_compare.png)
    fig.text(0.605, 1.0, "(c) 4.8 C in-gap spread, 600 s", **head)
    x_spd, w_col = 0.605, 0.188
    x_tmp = 0.808
    h_map = 0.235

    # Row 1: Single slot (89-94 C at 71.3 kW)
    y_r1 = 0.635
    fig.text(0.605, 0.922, f"Single slot: {t_slot_lo:.0f}–{t_slot_hi:.0f} °C @ 71.3 kW (jet short-circuit)",
             ha="left", va="top", fontsize=10.0, fontweight="bold", color=C_RISK)
    for x0, xs in ((x_spd, slice(103, 956)), (x_tmp, slice(985, 1838))):
        ax_m = fig.add_axes([x0, y_r1, w_col, h_map])
        ax_m.imshow(cmp_img[38:288, xs], aspect="auto", interpolation="antialiased")
        ax_m.set_xticks([]); ax_m.set_yticks([])
        for sp in ax_m.spines.values():
            sp.set_visible(True); sp.set_color(C_RISK); sp.set_linewidth(1.1)

    # Row 2: New chamber + 5x dia 2.0 mm inlet (64.8 C at 71.3 kW, 46.3 C at 33.3 kW)
    y_r2 = 0.305
    fig.text(0.605, 0.592, f"New inlet: {t_new_71:.1f} °C @ 71.3 kW · {t_new_33:.1f} °C @ 33.3 kW",
             ha="left", va="top", fontsize=10.0, fontweight="bold", color=C_BATT)
    for x0, xs in ((x_spd, slice(103, 956)), (x_tmp, slice(985, 1838))):
        ax_m = fig.add_axes([x0, y_r2, w_col, h_map])
        ax_m.imshow(cmp_img[341:591, xs], aspect="auto", interpolation="antialiased")
        ax_m.set_xticks([]); ax_m.set_yticks([])
        for sp in ax_m.spines.values():
            sp.set_visible(True); sp.set_color(C_BATT); sp.set_linewidth(1.1)

    # Clean vector colorbars below the two heatmap columns
    cax_s = fig.add_axes([x_spd, 0.215, w_col, 0.038])
    sm_s = matplotlib.cm.ScalarMappable(norm=matplotlib.colors.LogNorm(1e-3, 5.0), cmap="viridis")
    sm_s.set_array([])
    cb_s = fig.colorbar(sm_s, cax=cax_s, orientation="horizontal")
    cb_s.set_ticks([1e-3, 1e-1, 1.0])
    cb_s.set_ticklabels(["10⁻³", "0.1", "1"])
    cb_s.ax.tick_params(labelsize=8.8, pad=1, length=2.5)
    cb_s.set_label("Mid-gap speed [m/s]", fontsize=9.2, color=INK, labelpad=2)

    cax_t = fig.add_axes([x_tmp, 0.215, w_col, 0.038])
    sm_t = matplotlib.cm.ScalarMappable(norm=matplotlib.colors.Normalize(0.0, 30.0), cmap="inferno")
    sm_t.set_array([])
    cb_t = fig.colorbar(sm_t, cax=cax_t, orientation="horizontal")
    cb_t.set_ticks([0, 15, 30])
    cb_t.ax.tick_params(labelsize=8.8, pad=1, length=2.5)
    cb_t.set_label("Oil rise @ 33.3 kW [K]", fontsize=9.2, color=INK, labelpad=2)

    # Bottom summary strip comparing vs cold plate
    fig.text(0.800, 0.04, f"vs cold plate {t_plate:.1f} °C · thin 0.2 K nominal margin to 65 °C",
             ha="center", va="top", fontsize=9.4, fontweight="bold", color=SUB)

    _save(fig, "pr6_s05_battery_full.png")


def make_s05_battery():
    """Slide 5 (big-hall layout): 3-D cells cutaway with zoom-in callout to report Fig. 5(c) gap-inlet section,
    and 600 s oil-rise maps single slot vs new inlet. Canvas 7.0 in wide, placed at ~0.80x; manifold/speed maps on B17."""
    cmp_img = plt.imread(os.path.join(ROOT, "report", "phase1", "battery", "figs", "batt_inlet_compare.png"))
    assert cmp_img.shape[:2] == (817, 1852), cmp_img.shape  # crop boxes below depend on the source layout
    scale_204_200 = lambda t: 30.0 + (t - 30.0) * (204.0 / 200.0)  # noqa: E731
    t_slot_lo = scale_204_200(C_SPREAD["batt_spread_centre_fc_ct"]["core_600s"]["fc_bound"])
    t_slot_hi = scale_204_200(C_SPREAD["batt_spread_centre_fc_ft"]["core_600s"]["fc_bound"])
    t_new_71 = scale_204_200(C_SPREAD["batt_spread_chamberbig_fc_f"]["core_600s"]["fc_bound"])
    assert round(t_slot_lo) == 89 and round(t_slot_hi) == 94 and round(t_new_71, 1) == 64.8

    fig = plt.figure(figsize=(7.0, 2.12))

    # Left: 3-D Blade 2.0 cutaway (cells, 2 mm gaps, inlet foot, top return header)
    ax_3d = fig.add_axes([-0.065, -0.02, 0.275, 1.04], projection="3d")
    _render_battery_cells_3d(ax_3d)
    ax_3d.set_box_aspect(ax_3d.get_box_aspect(), zoom=1.18)

    # Middle: zoom-in callout of the inlet foot (report Fig. 5c gap-inlet section along W)
    px0, py0, pw, ph = 0.180, 0.03, 0.382, 0.94
    ax_in = fig.add_axes([px0 + 0.006, py0 + 0.015, pw - 0.010, ph - 0.03], zorder=3)
    draw_inlet_section(ax_in, fs=1.45, compact=True)

    # Overlay: thin callout box around the 3-D inlet foot + two leader lines to the section panel
    ax_ov = fig.add_axes([0.0, 0.0, 1.0, 1.0], zorder=4)
    ax_ov.set_xlim(0.0, 1.0)
    ax_ov.set_ylim(0.0, 1.0)
    ax_ov.axis("off")
    ax_ov.patch.set_alpha(0.0)
    bx0, by0, bw, bh = 0.005, 0.055, 0.142, 0.245
    ax_ov.add_patch(Rectangle((bx0, by0), bw, bh, fc="none", ec=C_INV, lw=1.2, ls="-"))
    ax_ov.add_patch(Rectangle((px0, py0), pw, ph, fc="none", ec=C_INV, lw=1.2, ls="-"))
    ax_ov.plot([bx0 + bw, px0], [by0 + bh, py0 + ph], color=C_INV, lw=1.0, ls="--", alpha=0.85)
    ax_ov.plot([bx0 + bw, px0], [by0, py0], color=C_INV, lw=1.0, ls="--", alpha=0.85)

    # Right: 600 s oil-rise CFD maps (single slot vs chamber + 5 exits)
    x_m, w_m, h_m = 0.584, 0.246, 0.32
    for (rows, y0, col, head, val) in (
        (slice(38, 288), 0.55, C_RISK, "Single slot", f"{t_slot_lo:.0f}–{t_slot_hi:.0f} °C"),
        (slice(341, 591), 0.08, C_BATT, "Chamber + 5 exits", f"{t_new_71:.1f} °C"),
    ):
        ax_m = fig.add_axes([x_m, y0, w_m, h_m])
        ax_m.imshow(cmp_img[rows, 985:1838], aspect="auto", interpolation="antialiased")
        ax_m.set_xticks([]); ax_m.set_yticks([])
        for sp in ax_m.spines.values():
            sp.set_visible(True); sp.set_color(col); sp.set_linewidth(2.0)
        fig.text(x_m, y0 + h_m + 0.025, head, ha="left", va="bottom", fontsize=12.5, fontweight="bold", color=col)
        fig.text(x_m + w_m + 0.015, y0 + h_m / 2, val, ha="left", va="center", fontsize=16.5, fontweight="bold", color=col)
    fig.text(x_m + w_m + 0.015, 0.88, "core at\n71.3 kW", ha="left", va="center", fontsize=11.5, color=SUB, linespacing=1.05)

    _save(fig, "pr6_s05_battery.png")


def _walk(o):
    """All dicts nested in a JSON object."""
    if isinstance(o, dict):
        yield o
        o = list(o.values())
    if isinstance(o, list):
        for v in o:
            yield from _walk(v)


def make_s06_loop():
    """Slide 6: the total-design loop schematic without its own title lines and margins."""
    img = plt.imread(os.path.join(ROOT, "report", "phase2", "total_design", "td_loop.png"))
    assert img.shape[:2] == (902, 1714), img.shape
    crop = img[122:825, 25:1650]
    h, w = crop.shape[:2]
    fig = plt.figure(figsize=(w / DPI, h / DPI))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.imshow(crop, interpolation="antialiased")
    ax.axis("off")
    _save(fig, "pr6_s06_loop.png")


def _save(fig, fname):
    path = os.path.join(OUT, fname)
    fig.savefig(path, dpi=DPI, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)
    print("->", os.path.relpath(path, ROOT))


def make_s02_journey():
    """Slide 2 (big-hall layout): 3-stage method strip with AI-review feedback loop.
    Canvas 6.9 x 2.5 in so it is placed at ~0.8x: 12-14 pt fonts read as ~10-11 pt on the slide."""
    fig, ax = plt.subplots(figsize=(6.9, 2.5))
    ax.set_xlim(0.0, 7.0)
    ax.set_ylim(0.0, 2.5)
    ax.axis("off")

    stages = [
        ("1  CFD", "inverter coolers\n+ battery gaps", INV_TINT, C_INV, C_INV),
        ("2  Part models", "6 parts + oil,\nfrom public data", OIL_TINT, C_OIL, OIL_DARK),
        ("3  Loop search", "least aux. power,\n6 cases, all limits", BATT_TINT, C_BATT, C_BATT),
    ]
    bw, bh, gap, x0, y_bot = 2.10, 1.55, 0.27, 0.06, 0.80
    centers = []
    for i, (title, body, fc, ec, tc) in enumerate(stages):
        xi = x0 + i * (bw + gap)
        centers.append(xi + bw / 2.0)
        ax.add_patch(FancyBboxPatch((xi, y_bot), bw, bh, boxstyle="round,pad=0.04,rounding_size=0.10",
                                    facecolor=fc, edgecolor=ec, linewidth=2.2, zorder=3))
        ax.text(xi + bw / 2.0, y_bot + bh - 0.30, title, ha="center", va="center",
                fontsize=13, fontweight="bold", color=tc, zorder=4)
        ax.text(xi + bw / 2.0, y_bot + 0.55, body, ha="center", va="center",
                fontsize=12, color=INK, linespacing=1.3, zorder=4)
        if i < len(stages) - 1:
            ax.annotate("", xy=(xi + bw + gap - 0.03, y_bot + bh / 2.0), xytext=(xi + bw + 0.05, y_bot + bh / 2.0),
                        arrowprops=dict(arrowstyle="-|>", color=INK, lw=2.2, mutation_scale=16), zorder=5)

    # Return loop: AI review -> fix -> rerun (Stage 3 back to Stage 2)
    y_ret = 0.30
    x_from, x_to = centers[2], centers[1]
    ax.plot([x_from, x_from], [y_bot - 0.05, y_ret], color=C_MOT, lw=2.2, zorder=4)
    ax.plot([x_from, x_to], [y_ret, y_ret], color=C_MOT, lw=2.2, zorder=4)
    ax.annotate("", xy=(x_to, y_bot - 0.05), xytext=(x_to, y_ret),
                arrowprops=dict(arrowstyle="-|>", color=C_MOT, lw=2.2, mutation_scale=16), zorder=5)
    ax.text(0.5 * (x_from + x_to), y_ret, "AI review → check → fix → rerun", ha="center", va="center",
            fontsize=13, fontweight="bold", color=C_MOT,
            bbox=dict(boxstyle="round,pad=0.25", facecolor=MOT_TINT, edgecolor=C_MOT, lw=1.5), zorder=6)

    _save(fig, "pr6_s02_journey.png")


def make_s03_fluid():
    """Slide 3 (big-hall layout): three AC-110 / WEG 50-50 ratios at 65 C + one insulation number.
    Canvas 6.9 x 2.2 in fills the slide width at ~0.8x: 12-15 pt fonts read as ~10-12 pt on the slide.
    Absolute property values and flash point / PFAS / GWP moved to the slide's source line."""
    a, w = F.ac110(65.0), F.weg(65.0)
    r_k = a["k"] / w["k"]
    r_cap = (a["rho"] * a["cp"]) / (w["rho"] * w["cp"])
    r_mu = a["mu"] / w["mu"]

    fig = plt.figure(figsize=(6.9, 2.2))
    gs = GridSpec(1, 2, figure=fig, width_ratios=[1.75, 1.0], wspace=0.08)

    ax = fig.add_subplot(gs[0, 0])
    items = [("Conductivity", r_k, C_OIL, f"{r_k:.2f}×"),
             ("Heat / litre", r_cap, C_OIL, f"{r_cap:.2f}×"),
             ("Viscosity", r_mu, C_RISK, f"{r_mu:.1f}×")]
    for i, (_, val, col, lbl) in enumerate(items):
        ax.barh(i, val, height=0.62, color=col, zorder=3)
        ax.text(max(val, 1.0) + 0.08, i, lbl, va="center", ha="left", fontsize=15, fontweight="bold", color=col, zorder=5)
    ax.axvline(1.0, color=C_RAD, ls="--", lw=2.0, zorder=4)
    ax.text(1.06, -0.62, "water–glycol = 1", ha="left", va="center", fontsize=12, fontweight="bold", color=C_RAD)
    ax.set_yticks(range(len(items)))
    ax.set_yticklabels([it[0] for it in items], fontsize=13, color=INK)
    ax.invert_yaxis()
    ax.set_xlim(0.0, 3.6)
    ax.set_ylim(2.5, -0.95)
    ax.set_xticks([0, 1, 2, 3])
    ax.tick_params(axis="x", labelsize=12)
    ax.tick_params(axis="y", length=0)
    ax.set_xlabel("AC-110 / water–glycol at 65 °C", fontsize=12)
    ax.grid(axis="y", visible=False)

    ax_c = fig.add_subplot(gs[0, 1])
    ax_c.set_xlim(0, 1)
    ax_c.set_ylim(0, 1)
    ax_c.axis("off")
    ax_c.add_patch(FancyBboxPatch((0.03, 0.06), 0.94, 0.88, boxstyle="round,pad=0.02,rounding_size=0.06",
                                  facecolor=OIL_TINT, edgecolor=C_OIL, linewidth=2.2, zorder=2))
    ax_c.text(0.50, 0.78, "Insulates", ha="center", va="center", fontsize=14, fontweight="bold", color=OIL_DARK)
    ax_c.text(0.50, 0.56, "> 60 kV", ha="center", va="center", fontsize=24, fontweight="bold", color=C_BATT)
    ax_c.text(0.50, 0.37, "per 2 mm gap", ha="center", va="center", fontsize=13, color=INK)
    ax_c.text(0.50, 0.19, "on live 650 V copper", ha="center", va="center", fontsize=12, color=SUB)

    _save(fig, "pr6_s03_fluid.png")


def _render_f2_gyroid_3d(ax):
    """Render 2x2 cells x 4 mm graded F-2 copper gyroid (marching_cubes) with light shading & axis triad."""
    a = F2_GYROID["a_mm"]
    h = F2_GYROID["H_mm"]
    phi0, phi1 = F2_GYROID["phi_root"], F2_GYROID["phi_cover"]
    L = 2.0 * a  # 2 x 2 unit cells = 5.0 x 5.0 mm

    # Exact unit-cell CDF of f(x,y,z) -> c(phi) such that fluid fraction (f <= c) equals phi
    s_ = np.linspace(0.0, 2.0 * np.pi, 64, endpoint=False)
    Xs, Ys, Zs = np.meshgrid(s_, s_, s_, indexing="ij")
    fp = np.sort((np.sin(Xs) * np.cos(Ys) + np.sin(Ys) * np.cos(Zs) + np.sin(Zs) * np.cos(Xs)).ravel())
    c_of_phi = lambda p: np.interp(p, np.linspace(0.0, 1.0, fp.size), fp)  # noqa: E731

    nx, ny, nz = 52, 52, 42
    xg = np.linspace(0.0, L, nx)
    yg = np.linspace(0.0, L, ny)
    zg = np.linspace(0.0, h, nz)
    X, Y, Z = np.meshgrid(xg, yg, zg, indexing="ij")
    k = 2.0 * np.pi / a
    f_val = np.sin(k * X) * np.cos(k * Y) + np.sin(k * Y) * np.cos(k * Z) + np.sin(k * Z) * np.cos(k * X)
    phi_z = phi0 + (phi1 - phi0) * (Z / h)
    g = f_val - c_of_phi(phi_z)  # solid where g > 0

    # Verify mean fluid fraction matches mean target porosity (0.65) within 1.5 %
    fluid_frac = float(np.mean(g <= 0.0))
    assert abs(fluid_frac - 0.5 * (phi0 + phi1)) < 0.015, fluid_frac

    # Pad with -1 on all 6 faces so cut boundary planes are capped as solid copper
    dx, dy, dz = xg[1] - xg[0], yg[1] - yg[0], zg[1] - zg[0]
    g_pad = np.pad(g, 1, mode="constant", constant_values=-1.0)
    verts, faces, _, _ = marching_cubes(g_pad, level=0.0, spacing=(dx, dy, dz))
    verts -= np.array([dx, dy, dz])

    tris = verts[faces]
    # Outward normals for Lambertian + subtle specular copper shading
    # (marching_cubes on g > 0 produces inward normals, so negate)
    v0, v1, v2 = tris[:, 0], tris[:, 1], tris[:, 2]
    normals = -np.cross(v1 - v0, v2 - v0)
    nlen = np.linalg.norm(normals, axis=1, keepdims=True)
    normals = normals / np.maximum(nlen, 1e-12)

    light1 = np.array([-0.45, -0.60, 0.66])
    light1 /= np.linalg.norm(light1)
    light2 = np.array([0.60, -0.55, 0.58])
    light2 /= np.linalg.norm(light2)
    diff = 0.58 * np.clip(normals @ light1, 0.0, 1.0) + 0.24 * np.clip(normals @ light2, 0.0, 1.0)
    shade = np.clip(0.36 + diff, 0.30, 1.15)

    base_cu = np.array([0.85, 0.49, 0.21])  # warm copper (#d97d36)
    face_rgb = np.clip(base_cu[None, :] * shade[:, None], 0.0, 1.0)
    spec = np.clip(normals @ light1, 0.0, 1.0) ** 10
    face_rgb = np.clip(face_rgb + 0.24 * spec[:, None], 0.0, 1.0)

    mesh = Poly3DCollection(tris, facecolors=face_rgb, edgecolors="none", antialiaseds=False)
    ax.add_collection3d(mesh)

    # Compact axis triad in clear front-left margin
    o = np.array([-0.95, -0.75, 0.0])
    tlen = 1.45
    for vec, lab, col in (
        (np.array([tlen, 0, 0]), "x", INK),
        (np.array([0, tlen, 0]), "y", INK),
        (np.array([0, 0, tlen]), "z", C_INV),
    ):
        ax.plot([o[0], o[0] + vec[0]], [o[1], o[1] + vec[1]], [o[2], o[2] + vec[2]],
                color=col, lw=1.4, zorder=10)
        tip = o + vec * 1.32
        ax.text(tip[0], tip[1], tip[2], lab, fontsize=9.0, fontweight="bold",
                color=col, ha="center", va="center")

    ax.set_xlim(-1.2, L + 0.15)
    ax.set_ylim(-1.1, L + 0.15)
    ax.set_zlim(-0.15, h + 0.15)
    ax.set_box_aspect((L + 1.35, L + 1.25, h + 0.3))
    ax.view_init(elev=22, azim=-52)
    ax.set_axis_off()
    ax.patch.set_alpha(0.0)


def make_s04_matrix_full():
    """Backup B16 (was slide 4): (a) 10 L/min T_j, (b) 3 kPa matrix, (c) jetc section, (d) F-2 gyroid 3-D iso + eq."""
    tjs = _inv_sizing_tj()
    m3 = CF["basis"]["equal_dp_3kPa"]
    lpm_lo = IB["bases"]["pins"]["eqdp_3"]["inv_lpm"]
    lpm_hi = IB["bases"]["jetc"]["eqdp_3"]["inv_lpm"]

    fig = plt.figure(figsize=(11.6, 3.95))
    ax_l = fig.add_axes([0.050, 0.14, 0.205, 0.77])
    ax_r = fig.add_axes([0.325, 0.14, 0.195, 0.77])
    ax_g = fig.add_axes([0.555, 0.605, 0.435, 0.315])
    ax_d3 = fig.add_axes([0.545, 0.005, 0.215, 0.470], projection="3d")
    ax_eq = fig.add_axes([0.765, 0.02, 0.230, 0.450])

    # (a) T_j at 10 L/min sizing point vs 150 C limit (with margin bars)
    left_rows = [
        ("A+E", tjs["A+E"], INV_MID, False),
        ("jetc", tjs["jetc"], C_INV, True),
        ("par", tjs["par"], INV_LIGHT, False),
    ]
    for i, (lab, tj, col, bold) in enumerate(left_rows):
        margin = 150.0 - tj
        ax_l.barh(i, tj, height=0.58, color=col, zorder=3)
        ax_l.barh(i, margin, left=tj, height=0.58, color=BATT_TINT, edgecolor="#B7DFC2", lw=0.9, zorder=2)
        ax_l.text(tj - 3.5, i, f"{tj:.1f}", va="center", ha="right",
                  fontsize=11.5, fontweight="bold", color="white", zorder=4)

    ax_l.text(112.5, 1.0, "> 70 K\nmargin", va="center", ha="center",
              fontsize=11.0, fontweight="bold", color=C_BATT, zorder=5)
    ax_l.axvline(150.0, color=C_RISK, ls="--", lw=1.8, zorder=5)
    ax_l.text(153.0, -0.52, "150 °C", ha="left", va="top", fontsize=11.0, fontweight="bold", color=C_RISK)

    ax_l.set_yticks(range(len(left_rows)))
    ax_l.set_yticklabels([r[0] for r in left_rows], fontsize=11.5, color=INK)
    ax_l.get_yticklabels()[1].set_fontweight("bold")
    ax_l.get_yticklabels()[1].set_color(C_INV)
    ax_l.invert_yaxis()
    ax_l.set_xlim(0, 178)
    ax_l.set_xticks([0, 50, 100, 150])
    ax_l.tick_params(axis="x", labelsize=10.5)
    ax_l.set_ylim(2.55, -0.68)
    ax_l.set_xlabel("$T_j$ at 10 L/min [°C]", fontsize=11.5)
    ax_l.set_title("(a) 10 L/min sizing", loc="left", fontsize=12.2, fontweight="bold", color=INK)
    ax_l.grid(axis="y", visible=False)

    # (b) 3 kPa weighted matrix totals (03a_inverter.tex tab:inv-matrix)
    right_rows = [
        ("A+E", m3["A + E (pins)"]["total"], INV_MID, False, f"{m3['A + E (pins)']['total']:.2f}"),
        ("jetc", m3["Jet-fed gyroid (jetc)"]["total"], C_INV, True, f"{m3['Jet-fed gyroid (jetc)']['total']:.2f}"),
        ("Sung", m3["Sung-type hybrid"]["total"], C_RISK, False, f"{m3['Sung-type hybrid']['total']:.2f}*"),
    ]
    for i, (lab, score, col, bold, txt) in enumerate(right_rows):
        if lab == "Sung":
            ax_r.barh(i, score, height=0.58, facecolor=RISK_TINT, edgecolor=C_RISK, hatch="///", lw=1.3, zorder=3)
        else:
            ax_r.barh(i, score, height=0.58, color=col, zorder=3)
        ax_r.text(
            score + 0.12, i, txt, va="center", ha="left", fontsize=11.5, fontweight="bold",
            color=C_RISK if lab == "Sung" else (C_INV if bold else INK),
        )

    ax_r.set_yticks(range(len(right_rows)))
    ax_r.set_yticklabels([r[0] for r in right_rows], fontsize=11.5, color=INK)
    ax_r.get_yticklabels()[1].set_fontweight("bold")
    ax_r.get_yticklabels()[1].set_color(C_INV)
    ax_r.get_yticklabels()[2].set_color(C_RISK)
    ax_r.invert_yaxis()
    ax_r.set_xlim(0, 5.1)
    ax_r.set_xticks([0, 1, 2, 3, 4, 5])
    ax_r.tick_params(axis="x", labelsize=10.5)
    ax_r.set_ylim(2.95, -0.68)
    ax_r.set_xlabel("Score [/5]  (*infeasible)", fontsize=11.0)
    ax_r.set_title(f"(b) 3 kPa ({lpm_lo:.0f}–{lpm_hi:.0f} L/min)", loc="left",
                   fontsize=11.8, fontweight="bold", color=INK)
    ax_r.grid(axis="y", visible=False)

    # (c) jetc section cropped from fig23_jetc_views.png
    img = plt.imread(os.path.join(ROOT, "figs", "phase1", "inverter", "fig23_jetc_views.png"))
    assert img.shape[:2] == (1689, 2845), img.shape  # crop box depends on the source layout
    ax_g.imshow(img[1070:1378, 1480:2220], interpolation="antialiased")
    ax_g.axis("off")
    ax_g.set_anchor("N")
    ax_g.set_title("(c) Jet-fed gyroid (jetc)", loc="left", fontsize=12.2, fontweight="bold", color=INK)
    ax_g.text(0.50, -0.05, "SiC on 3 mm Cu · 4 mm gyroid · jets in (blue), out (red)",
              transform=ax_g.transAxes, ha="center", va="top", fontsize=10.2, color=INK)

    # (d) Isometric 3-D view of the graded F-2 gyroid + equation with parameters
    fig.text(0.555, 0.500, "(d) F-2 gyroid lattice (2×2 cells, 5×5×4 mm)",
             ha="left", va="top", fontsize=12.0, fontweight="bold", color=INK)
    _render_f2_gyroid_3d(ax_d3)

    ax_eq.set_xlim(0, 1)
    ax_eq.set_ylim(0, 1)
    ax_eq.axis("off")
    eq_lines = [
        (0.92, r"$f = \sin(kx)\cos(ky)$", INK, 10.2, "normal"),
        (0.79, r"$\quad + \sin(ky)\cos(kz)$", INK, 10.2, "normal"),
        (0.66, r"$\quad + \sin(kz)\cos(kx)$", INK, 10.2, "normal"),
        (0.50, r"Solid: $f > c(\phi)$,  $k = 2\pi/a$", C_INV, 10.2, "bold"),
        (0.35, f"$a = {F2_GYROID['a_mm']:.1f}$ mm,  $H = {F2_GYROID['H_mm']:.0f}$ mm", INK, 10.2, "normal"),
        (0.21, f"$\\phi(z)$: {F2_GYROID['phi_root']:.1f} (root) → {F2_GYROID['phi_cover']:.1f} (cover)", C_MOT, 10.2, "bold"),
        (0.06, f"Passing sphere {F2_GYROID['passing_sphere_mm']:.2f} mm (≥1 mm)", C_BATT, 9.8, "bold"),
    ]
    for y_pos, txt, col, fsz, fw in eq_lines:
        ax_eq.text(0.0, y_pos, txt, ha="left", va="top", fontsize=fsz, color=col, fontweight=fw)

    _save(fig, "pr6_s04_matrix_full.png")


def make_s04_matrix():
    """Slide 4 (big-hall layout): (a) T_j at 10 L/min vs 150 C, (b) 3 kPa matrix score, (c) printed gyroid.
    Canvas 6.9 in wide, placed at ~0.8x; the jetc section and gyroid equation are on backup B16."""
    tjs = _inv_sizing_tj()
    m3 = CF["basis"]["equal_dp_3kPa"]

    fig = plt.figure(figsize=(6.9, 2.35))
    ax_l = fig.add_axes([0.085, 0.20, 0.29, 0.66])
    ax_r = fig.add_axes([0.475, 0.20, 0.22, 0.66])
    ax_d3 = fig.add_axes([0.715, 0.04, 0.28, 0.86], projection="3d")

    rows = [("A+E", "A+E (pins)", INV_MID), ("jetc", "Jet-fed gyroid (jetc)", C_INV), ("par", None, INV_LIGHT)]
    for i, (lab, _, col) in enumerate(rows):
        tj = tjs[lab]
        ax_l.barh(i, tj, height=0.62, color=col, zorder=3)
        ax_l.barh(i, 150.0 - tj, left=tj, height=0.62, color=BATT_TINT, edgecolor="#B7DFC2", lw=0.9, zorder=2)
        ax_l.text(tj - 4, i, f"{tj:.1f}", va="center", ha="right", fontsize=13, fontweight="bold", color="white", zorder=4)
    ax_l.text(113, 1.0, "> 70 K", va="center", ha="center", fontsize=13, fontweight="bold", color=C_BATT, zorder=5)
    ax_l.axvline(150.0, color=C_RISK, ls="--", lw=2.0, zorder=5)
    ax_l.text(147, -0.62, "limit 150 °C", ha="right", va="center", fontsize=12, fontweight="bold", color=C_RISK)
    ax_l.set_yticks(range(3))
    ax_l.set_yticklabels([r[0] for r in rows], fontsize=13, color=INK)
    ax_l.get_yticklabels()[1].set_fontweight("bold")
    ax_l.get_yticklabels()[1].set_color(C_INV)
    ax_l.invert_yaxis()
    ax_l.set_xlim(0, 160)
    ax_l.set_ylim(2.5, -0.95)
    ax_l.set_xticks([0, 50, 100, 150])
    ax_l.tick_params(axis="x", labelsize=12)
    ax_l.tick_params(axis="y", length=0)
    ax_l.set_xlabel("$T_j$ at 10 L/min [°C]", fontsize=12)
    ax_l.grid(axis="y", visible=False)

    for i, (lab, key, col) in enumerate(rows[:2]):
        sc = m3[key if lab == "jetc" else "A + E (pins)"]["total"]
        ax_r.barh(i, sc, height=0.62, color=col, zorder=3)
        ax_r.text(sc + 0.12, i, f"{sc:.2f}", va="center", ha="left", fontsize=13, fontweight="bold",
                  color=C_INV if lab == "jetc" else INK)
    ax_r.set_yticks(range(2))
    ax_r.set_yticklabels([r[0] for r in rows[:2]], fontsize=13, color=INK)
    ax_r.get_yticklabels()[1].set_fontweight("bold")
    ax_r.get_yticklabels()[1].set_color(C_INV)
    ax_r.invert_yaxis()
    ax_r.set_xlim(0, 4.6)
    ax_r.set_ylim(1.6, -0.75)
    ax_r.set_xticks([0, 1, 2, 3, 4])
    ax_r.tick_params(axis="x", labelsize=12)
    ax_r.tick_params(axis="y", length=0)
    ax_r.set_xlabel("Matrix score [/5]", fontsize=12)
    ax_r.grid(axis="y", visible=False)

    _render_f2_gyroid_3d(ax_d3)
    fig.text(0.855, 0.06, "jetc: printed\ncopper gyroid", ha="center", va="bottom", fontsize=12,
             fontweight="bold", color=C_MOT, linespacing=1.1)

    _save(fig, "pr6_s04_matrix.png")


def _ribbon(ax, x0, y0_bot, y0_top, x1, y1_bot, y1_top, color, alpha=0.35):
    """Smooth cubic Bezier flow band from (x0, [y0_bot, y0_top]) to (x1, [y1_bot, y1_top])."""
    xm = 0.5 * (x0 + x1)
    verts = [
        (x0, y0_top),
        (xm, y0_top), (xm, y1_top), (x1, y1_top),
        (x1, y1_bot),
        (xm, y1_bot), (xm, y0_bot), (x0, y0_bot),
        (x0, y0_top),
    ]
    codes = [
        Path.MOVETO,
        Path.CURVE4, Path.CURVE4, Path.CURVE4,
        Path.LINETO,
        Path.CURVE4, Path.CURVE4, Path.CURVE4,
        Path.CLOSEPOLY,
    ]
    ax.add_patch(PathPatch(Path(verts, codes), facecolor=color, edgecolor="none", alpha=alpha, zorder=2))


def make_s07_sankey():
    """Slide 7: Heat-flow diagram at 100 kW / 40 C sizing point."""
    pk40 = LM["best"]["peak_40"]
    q_mot = pk40["Q_mot"] / 1e3
    q_bat = pk40["Q_batt"] / 1e3
    q_inv = pk40["Q_inv"] / 1e3
    q_tot = pk40["Q_tot"] / 1e3
    q_rad = pk40["Q_rad"] / 1e3
    q_ch = pk40["Q_ch"] / 1e3
    q_ch_max = pk40["Q_ch_max"] / 1e3
    bal_pct = pk40["balance_err"] * 100.0
    margin_pct = (q_ch_max / q_ch - 1.0) * 100.0
    w_pumps = pk40["W_pump"] + pk40["W_boost"]
    w_comp = pk40["W_comp"]

    fig, ax = plt.subplots(figsize=(7.2, 2.45))  # big hall: was 11.8 x 3.95 in; summary strip moved to the bullets
    ax.set_xlim(-0.1, 10.9)
    ax.set_ylim(-1.3, 17.7)
    ax.axis("off")

    xL, wL = 2.70, 0.40
    xM, wM = 5.10, 0.46
    xR, wR = 7.50, 0.40

    # Center spine: total 14.88 kW centered vertically
    yM_bot = 1.0
    yM_top = yM_bot + q_tot
    ax.add_patch(FancyBboxPatch(
        (xM, yM_bot), wM, q_tot,
        boxstyle="round,pad=0.02,rounding_size=0.08",
        facecolor=C_OIL, edgecolor=OIL_DARK, lw=1.0, zorder=4,
    ))
    ax.text(xM + wM / 2.0, yM_top + 0.45, f"Loop {q_tot:.2f} kW",
            ha="center", va="bottom", fontsize=13.5, fontweight="bold", color=OIL_DARK)

    # Left inputs (bottom to top: inverter, battery, motor) with small gaps on left column
    gap_l = 0.55
    left_specs = [
        ("Inverter", q_inv, C_INV),
        ("Battery", q_bat, C_BATT),
        ("Motor", q_mot, C_MOT),
    ]
    yL_cur = yM_bot - 0.55
    yM_in = yM_bot
    for name, q, col in left_specs:
        ax.add_patch(FancyBboxPatch(
            (xL, yL_cur), wL, q,
            boxstyle="round,pad=0.02,rounding_size=0.06",
            facecolor=col, edgecolor=col, lw=0.8, zorder=4,
        ))
        _ribbon(ax, xL + wL, yL_cur, yL_cur + q, xM, yM_in, yM_in + q, col, alpha=0.35)
        pct = q / q_tot * 100.0
        dy = {"Inverter": -0.5, "Battery": 0.5}.get(name, 0.0)  # keep the two-line labels apart over the thin inverter band
        ax.text(xL - 0.18, yL_cur + q / 2.0 + dy, f"{name}\n{q:.2f} kW",
                ha="right", va="center", fontsize=13, fontweight="bold", color=col)
        yL_cur += q + gap_l
        yM_in += q

    # Right outputs (bottom to top: chiller + headroom, radiator)
    # Scale right bands proportionally to q_tot so spine closes cleanly (balance +0.23 %)
    q_rej = q_rad + q_ch
    h_ch = q_tot * (q_ch / q_rej)
    h_rad = q_tot * (q_rad / q_rej)
    h_head = h_ch * (q_ch_max - q_ch) / q_ch

    gap_r = 0.85
    yR_ch = yM_bot - 0.50
    yR_rad = yR_ch + h_ch + gap_r

    # Chiller used bar
    ax.add_patch(FancyBboxPatch(
        (xR, yR_ch), wR, h_ch,
        boxstyle="round,pad=0.02,rounding_size=0.06",
        facecolor=C_CH, edgecolor=C_CH, lw=0.8, zorder=4,
    ))
    # Chiller headroom extension (dashed outline below/attached to chiller bar)
    ax.add_patch(FancyBboxPatch(
        (xR, yR_ch - h_head), wR, h_head,
        boxstyle="round,pad=0.02,rounding_size=0.05",
        facecolor=CH_TINT, edgecolor=C_CH, ls="--", lw=1.3, zorder=3,
    ))
    _ribbon(ax, xM + wM, yM_bot, yM_bot + h_ch, xR, yR_ch, yR_ch + h_ch, C_CH, alpha=0.34)
    ax.text(xR + wR + 0.18, yR_ch + h_ch / 2.0 + 0.25,
            f"Chiller\n{q_ch:.2f} kW",
            ha="left", va="center", fontsize=13, fontweight="bold", color=C_CH)
    ax.text(xR + wR + 0.18, yR_ch - h_head / 2.0 - 0.10,
            f"max {q_ch_max:.2f} kW",
            ha="left", va="center", fontsize=12, fontweight="bold", color=C_CH)

    # Radiator bar
    ax.add_patch(FancyBboxPatch(
        (xR, yR_rad), wR, h_rad,
        boxstyle="round,pad=0.02,rounding_size=0.06",
        facecolor=C_RAD, edgecolor=C_RAD, lw=0.8, zorder=4,
    ))
    _ribbon(ax, xM + wM, yM_bot + h_ch, yM_top, xR, yR_rad, yR_rad + h_rad, C_RAD, alpha=0.38)
    ax.text(xR + wR + 0.18, yR_rad + h_rad / 2.0,
            f"Radiator\n{q_rad:.2f} kW",
            ha="left", va="center", fontsize=13, fontweight="bold", color=C_RAD)

    _save(fig, "pr6_s07_sankey.png")


def make_s08_tradeoff():
    """Slide 8 (big-hall layout): aux power M0 vs separate + sizing-point delta cards; M1 marker in backup B18."""
    fig = plt.figure(figsize=(6.9, 2.15))
    gs = GridSpec(1, 2, figure=fig, width_ratios=[1.40, 1.0], wspace=0.10)

    ax = fig.add_subplot(gs[0, 0])
    w = 0.36
    x = np.arange(len(CASES_ORDER))
    short_x = ["55\n25°", "55\n40°", "100\n25°", "100\n40°", "150\n25°", "150\n40°"]

    # Highlight sizing point column
    ax.axvspan(2.52, 3.48, color=OIL_TINT, zorder=0)

    for i, (key, _) in enumerate(CASES_ORDER):
        pt = SM["points"][key]
        w_int = pt["integrated"]["aux"]
        w_sep = pt["separate"]["aux"]
        feas_sep = pt["separate"]["feasible"]

        ax.bar(i - w / 2.0, w_int, width=w, color=C_OIL, edgecolor=OIL_DARK, lw=0.6, zorder=3)
        if feas_sep:
            ax.bar(i + w / 2.0, w_sep, width=w, color=RAD_LIGHT, edgecolor=C_RAD, lw=0.9, zorder=3)
        else:
            ax.bar(i + w / 2.0, w_sep, width=w, facecolor=RISK_TINT, edgecolor=C_RISK, hatch="///", lw=1.3, zorder=3)

        if key == "peak_40":
            ax.text(i - w / 2.0, w_int + 85, f"{w_int:,.0f}", ha="center", va="bottom",
                    fontsize=12.5, fontweight="bold", color=OIL_DARK)
            ax.text(i + w / 2.0 + 0.08, w_sep + 65, f"{w_sep:,.0f}", ha="center", va="bottom",
                    fontsize=12.5, fontweight="bold", color=C_RAD)
        elif key == "p150_40":
            ax.text(i - w / 2.0, w_int + 85, f"{w_int:,.0f}", ha="center", va="bottom",
                    fontsize=12.5, fontweight="bold", color=OIL_DARK)

    # Stamp on failed separate case at 150 kW / 40 C
    t_mot_fail = SM["points"]["p150_40"]["separate"]["drive"]["T_mot_out"]
    w_sep_fail = SM["points"]["p150_40"]["separate"]["aux"]
    ax.annotate(
        f"FAILS\n{t_mot_fail:.0f} °C",
        xy=(5 + w / 2.0, w_sep_fail + 50), xytext=(5.15, 1780),
        ha="center", va="center", fontsize=12.5, fontweight="bold", color=C_RISK,
        bbox=dict(boxstyle="round,pad=0.25", facecolor=RISK_TINT, edgecolor=C_RISK, lw=1.2),
        arrowprops=dict(arrowstyle="->", color=C_RISK, lw=1.4),
        zorder=6,
    )

    ax.set_xticks(x)
    ax.set_xticklabels(short_x, fontsize=12, color=INK)
    ax.get_xticklabels()[3].set_fontweight("bold")
    ax.set_xlim(-0.55, 5.75)
    ax.set_ylim(0, 4700)
    ax.set_yticks([0, 1000, 2000, 3000])
    ax.set_yticklabels(["0", "1k", "2k", "3k"], fontsize=12)
    ax.set_ylabel("Aux power [W]", fontsize=12.5)
    ax.set_title("Aux power, 6 cases", loc="left", fontsize=13.5, fontweight="bold", color=INK)
    ax.grid(axis="x", visible=False)

    handles = [
        Patch(facecolor=C_OIL, edgecolor=OIL_DARK, label="One loop (M0)"),
        Patch(facecolor=RAD_LIGHT, edgecolor=C_RAD, label="Separate"),
    ]
    ax.legend(handles=handles, loc="upper left", ncol=2, frameon=False, columnspacing=0.8,
              fontsize=12, handlelength=1.1, borderpad=0.2, labelspacing=0.25)

    # Right panel: 4 clean sizing-point delta cards (no secondary sub-lines)
    ax_r = fig.add_subplot(gs[0, 1])
    ax_r.set_xlim(0, 1)
    ax_r.set_ylim(0, 1)
    ax_r.axis("off")
    ax_r.set_title("One loop vs two", loc="left",
                   fontsize=13.5, fontweight="bold", color=INK)

    n_int = SM["parts"]["integrated"]["n_parts"]
    n_sep = SM["parts"]["separate"]["n_parts"]
    d_wet = SM["parts"]["added_valves"]["delta_wet_kg"]
    tj_int = SM["points"]["peak_40"]["integrated"]["Tj"]
    tj_sep = SM["points"]["peak_40"]["separate"]["Tj"]

    cards = [
        ("Parts", f"{n_int} vs {n_sep}", C_BATT, BATT_TINT),
        ("Wet mass", f"−{d_wet:.1f} kg", C_BATT, BATT_TINT),
        ("Cost", "−$370–870", C_BATT, BATT_TINT),
        ("$T_j$", f"{tj_int:.0f} vs {tj_sep:.0f} °C", C_INV, INV_TINT),
    ]
    ch = 0.195
    cgap = 0.042
    y_top = 0.955
    for idx, (label, big, col, fc) in enumerate(cards):
        yb = y_top - (idx + 1) * ch - idx * cgap
        ax_r.add_patch(FancyBboxPatch(
            (0.02, yb), 0.96, ch,
            boxstyle="round,pad=0.015,rounding_size=0.04",
            facecolor=fc, edgecolor=col, lw=1.4, zorder=2,
        ))
        ax_r.text(0.05, yb + ch * 0.50, label, ha="left", va="center", fontsize=12, color=INK)
        ax_r.text(0.95, yb + ch * 0.50, big, ha="right", va="center", fontsize=13.5, fontweight="bold", color=col)

    _save(fig, "pr6_s08_tradeoff.png")


def make_s08_tradeoff_full():
    """Slide 8: Auxiliary power (6 cases, M0 vs separate + M1 marker) & sizing-point delta cards."""
    fig = plt.figure(figsize=(9.6, 3.15))
    gs = GridSpec(1, 2, figure=fig, width_ratios=[1.60, 1.0], wspace=0.14)

    ax = fig.add_subplot(gs[0, 0])
    w = 0.36
    x = np.arange(len(CASES_ORDER))
    short_x = ["55\n25°", "55\n40°", "100\n25°", "100\n40°", "150\n25°", "150\n40°"]

    # Highlight sizing point column
    ax.axvspan(2.52, 3.48, color=OIL_TINT, zorder=0)

    for i, (key, _) in enumerate(CASES_ORDER):
        pt = SM["points"][key]
        w_int = pt["integrated"]["aux"]
        w_sep = pt["separate"]["aux"]
        feas_sep = pt["separate"]["feasible"]

        ax.bar(i - w / 2.0, w_int, width=w, color=C_OIL, edgecolor=OIL_DARK, lw=0.6, zorder=3)
        if feas_sep:
            ax.bar(i + w / 2.0, w_sep, width=w, color=RAD_LIGHT, edgecolor=C_RAD, lw=0.9, zorder=3)
        else:
            ax.bar(i + w / 2.0, w_sep, width=w, facecolor=RISK_TINT, edgecolor=C_RISK, hatch="///", lw=1.3, zorder=3)

        if key == "peak_40":
            ax.text(i - w / 2.0, w_int + 85, f"{w_int:,.0f}", ha="center", va="bottom",
                    fontsize=11.0, fontweight="bold", color=OIL_DARK)
            ax.text(i + w / 2.0 + 0.08, w_sep + 65, f"{w_sep:,.0f}", ha="center", va="bottom",
                    fontsize=11.0, fontweight="bold", color=C_RAD)
        elif key == "p150_40":
            ax.text(i - w / 2.0, w_int + 85, f"{w_int:,.0f}", ha="center", va="bottom",
                    fontsize=11.0, fontweight="bold", color=OIL_DARK)

    # Stamp on failed separate case at 150 kW / 40 C
    t_mot_fail = SM["points"]["p150_40"]["separate"]["drive"]["T_mot_out"]
    w_sep_fail = SM["points"]["p150_40"]["separate"]["aux"]
    ax.annotate(
        f"FAILS\n{t_mot_fail:.0f} °C",
        xy=(5 + w / 2.0, w_sep_fail + 50), xytext=(5.15, 1780),
        ha="center", va="center", fontsize=11.0, fontweight="bold", color=C_RISK,
        bbox=dict(boxstyle="round,pad=0.25", facecolor=RISK_TINT, edgecolor=C_RISK, lw=1.2),
        arrowprops=dict(arrowstyle="->", color=C_RISK, lw=1.4),
        zorder=6,
    )

    # M1 marker at sizing point (100 kW / 40 C)
    m1 = FP15["cases"]["peak_40"]["M1"]
    ax.plot(3 - w / 2.0, m1["W_aux"], marker="D", color=C_CH, ms=8.5, mec="white", mew=1.3, zorder=7)
    ax.annotate(
        f"M1: {m1['W_aux']:,.0f} W\n({m1['dT_battery']:.1f} K)",
        xy=(3 - w / 2.0, m1["W_aux"]), xytext=(1.55, 2220),
        ha="center", va="center", fontsize=10.8, fontweight="bold", color=C_CH,
        bbox=dict(boxstyle="round,pad=0.25", facecolor=CH_TINT, edgecolor=C_CH, lw=1.2),
        arrowprops=dict(arrowstyle="->", color=C_CH, lw=1.3),
        zorder=7,
    )

    ax.set_xticks(x)
    ax.set_xticklabels(short_x, fontsize=10.8, color=INK)
    ax.get_xticklabels()[3].set_fontweight("bold")
    ax.set_xlim(-0.55, 5.75)
    ax.set_ylim(0, 4100)
    ax.set_yticks([0, 1000, 2000, 3000])
    ax.set_yticklabels(["0", "1k", "2k", "3k"], fontsize=11.0)
    ax.set_ylabel("Aux power [W]", fontsize=11.8)
    ax.set_title("(a) Aux power: M0 vs separate (bold: sizing)", loc="left", fontsize=12.4, fontweight="bold", color=INK)
    ax.grid(axis="x", visible=False)

    handles = [
        Patch(facecolor=C_OIL, edgecolor=OIL_DARK, label="M0 (oil)"),
        Patch(facecolor=RAD_LIGHT, edgecolor=C_RAD, label="Separate"),
        Patch(facecolor=RISK_TINT, edgecolor=C_RISK, hatch="///", label="Fails"),
        Line2D([0], [0], marker="D", color="none", markerfacecolor=C_CH, markeredgecolor="white",
               markersize=7.5, label="M1"),
    ]
    ax.legend(handles=handles, loc="upper left", ncol=2, frameon=True, facecolor="white",
              edgecolor=GRID, fontsize=9.8, columnspacing=0.8, handlelength=1.1, borderpad=0.3)

    # Right panel: 4 clean sizing-point delta cards (no secondary sub-lines)
    ax_r = fig.add_subplot(gs[0, 1])
    ax_r.set_xlim(0, 1)
    ax_r.set_ylim(0, 1)
    ax_r.axis("off")
    ax_r.set_title("(b) Sizing deltas (M0 vs sep.)", loc="left",
                   fontsize=12.4, fontweight="bold", color=INK)

    n_int = SM["parts"]["integrated"]["n_parts"]
    n_sep = SM["parts"]["separate"]["n_parts"]
    d_wet = SM["parts"]["added_valves"]["delta_wet_kg"]
    tj_int = SM["points"]["peak_40"]["integrated"]["Tj"]
    tj_sep = SM["points"]["peak_40"]["separate"]["Tj"]

    cards = [
        ("Hydraulic parts", f"{n_int} vs {n_sep}", C_BATT, BATT_TINT),
        ("Wet mass", f"−{d_wet:.1f} kg", C_BATT, BATT_TINT),
        ("Cost, prelim.", "−$370–870", C_BATT, BATT_TINT),
        ("Inverter $T_j$", f"{tj_int:.0f} vs {tj_sep:.0f} °C", C_INV, INV_TINT),
    ]
    ch = 0.195
    cgap = 0.042
    y_top = 0.955
    for idx, (label, big, col, fc) in enumerate(cards):
        yb = y_top - (idx + 1) * ch - idx * cgap
        ax_r.add_patch(FancyBboxPatch(
            (0.02, yb), 0.96, ch,
            boxstyle="round,pad=0.015,rounding_size=0.04",
            facecolor=fc, edgecolor=col, lw=1.4, zorder=2,
        ))
        ax_r.text(0.05, yb + ch * 0.50, label, ha="left", va="center", fontsize=11.0, color=INK)
        ax_r.text(0.95, yb + ch * 0.50, big, ha="right", va="center", fontsize=12.4, fontweight="bold", color=col)

    _save(fig, "pr6_s08_tradeoff_full.png")


def make_s09_evidence():
    """Slide 9 (big-hall layout): CFD parity + pump fit; heat-balance panel in backup B19."""
    fig, (ax_a, ax_b) = plt.subplots(1, 2, figsize=(6.9, 2.05), gridspec_kw={"wspace": 0.30})

    # (a) CFD vs measured R'' parity plot
    osman_meas = np.array([x["R_paper"] for x in CREPRO["comparison"]["osman"]])
    osman_cfd = np.array([CREPRO["runs"]["osman"]["2_fine"][k]["R_mm2KW"] for k in ("6.17", "9.25", "13.8")])
    moreno_meas = np.array([x["R_paper"] for x in CREPRO["comparison"]["moreno"]])
    moreno_cfd = np.array([x["R_2"] for x in CREPRO["comparison"]["moreno"]])

    grid_r = np.linspace(6.0, 35.0, 50)
    ax_a.fill_between(grid_r, 0.90 * grid_r, 1.10 * grid_r, color=INV_TINT, zorder=1, label="±10%")
    ax_a.plot(grid_r, grid_r, color=SUB, ls="--", lw=1.2, zorder=2)
    ax_a.scatter(osman_meas, osman_cfd, s=62, color=C_INV, marker="o", zorder=5, label="Osman")
    ax_a.scatter(moreno_meas, moreno_cfd, s=62, color=C_MOT, marker="s", zorder=5, label="Moreno")

    ax_a.text(
        0.96, 0.05, "8–17% low\n+3–7 K on $T_j$",
        transform=ax_a.transAxes, ha="right", va="bottom",
        fontsize=12, fontweight="bold", color=C_RISK,
        bbox=dict(boxstyle="round,pad=0.22", facecolor=RISK_TINT, edgecolor=C_RISK, lw=1.0),
    )
    ax_a.set_xlim(6, 35)
    ax_a.set_ylim(6, 35)
    ax_a.set_xticks([10, 20, 30])
    ax_a.set_yticks([10, 20, 30])
    ax_a.tick_params(labelsize=12)
    ax_a.set_xlabel("Test $R''$ [mm²K/W]", fontsize=12.5)
    ax_a.set_ylabel("CFD $R''$", fontsize=12.5)
    ax_a.set_title("CFD vs test", loc="left", fontsize=13.5, fontweight="bold", color=INK)
    ax_a.legend(loc="upper left", frameon=True, facecolor="white", edgecolor=GRID,
                fontsize=11.5, handletextpad=0.3, borderpad=0.25)

    # (b) Concentric 200 pump datasheet chart vs fitted model
    cp = CM_mod.concentric200()
    dp_bar = np.array(C200["dp_bar"], float)
    dp_pa = dp_bar * 1e5
    speeds = sorted(C200["flow_lpm"].keys(), key=float)
    # Oil-amber colour ramp from light amber to deep amber
    oil_ramp = matplotlib.colors.LinearSegmentedColormap.from_list("oil_ramp", [OIL_LIGHT, C_OIL, OIL_DARK])
    cols = oil_ramp(np.linspace(0.05, 1.0, len(speeds)))

    all_mod, all_dat = [], []
    for col, sp in zip(cols, speeds):
        n_rpm = float(sp)
        q_dat = np.array(C200["flow_lpm"][sp], float)
        q_mod = (cp.D * n_rpm / 60.0 - cp.K_s * dp_pa / cp.mu_ref) / CM_mod.LPM
        all_mod.extend(q_mod.tolist())
        all_dat.extend(q_dat.tolist())
        ax_b.plot(dp_bar, q_mod, color=col, lw=1.8, zorder=3)
        ax_b.scatter(dp_bar[::3], q_dat[::3], s=22, color=col, facecolors="white", linewidths=1.2, zorder=4)

    rmse_chk = float(np.sqrt(np.mean((np.array(all_mod) - np.array(all_dat)) ** 2)))
    rmse_ms = MS["fits"]["pump_concentric200"]["score"]["RMSE"]
    assert abs(rmse_chk - rmse_ms) < 1e-6, (rmse_chk, rmse_ms)

    ax_b.text(
        0.03, 0.96, f"RMSE {rmse_ms:.2f}",
        transform=ax_b.transAxes, ha="left", va="top",
        fontsize=12, fontweight="bold", color=OIL_DARK,
        bbox=dict(boxstyle="round,pad=0.20", facecolor=OIL_TINT, edgecolor=C_OIL, lw=1.0),
    )
    ax_b.set_xlim(0.3, 5.3)
    ax_b.set_ylim(0, 14.8)
    ax_b.set_xticks([1, 2, 3, 4, 5])
    ax_b.set_yticks([0, 4, 8, 12])
    ax_b.tick_params(labelsize=12)
    ax_b.set_xlabel("Δp [bar]", fontsize=12.5)
    ax_b.set_ylabel("Flow [L/min]", fontsize=12.5)
    ax_b.set_title("Pump model vs datasheet", loc="left", fontsize=13.5, fontweight="bold", color=INK)
    h_b = [
        Line2D([0], [0], marker="o", ls="", mfc="white", mec=OIL_DARK, ms=5.0, label="Data"),
        Line2D([0], [0], color=OIL_DARK, lw=1.8, label="Fit"),
    ]
    ax_b.legend(handles=h_b, loc="upper right", ncol=1, frameon=True, facecolor="white", edgecolor=GRID,
                fontsize=11.5, handlelength=1.1, handletextpad=0.35, borderpad=0.25)

    _save(fig, "pr6_s09_evidence.png")


def make_s09_evidence_full():
    """Slide 9: 3-panel validation evidence (CFD parity, Concentric 200 fit, loop balance)."""
    fig, (ax_a, ax_b, ax_c) = plt.subplots(1, 3, figsize=(11.6, 3.35), gridspec_kw={"wspace": 0.36})

    # (a) CFD vs measured R'' parity plot
    osman_meas = np.array([x["R_paper"] for x in CREPRO["comparison"]["osman"]])
    osman_cfd = np.array([CREPRO["runs"]["osman"]["2_fine"][k]["R_mm2KW"] for k in ("6.17", "9.25", "13.8")])
    moreno_meas = np.array([x["R_paper"] for x in CREPRO["comparison"]["moreno"]])
    moreno_cfd = np.array([x["R_2"] for x in CREPRO["comparison"]["moreno"]])

    grid_r = np.linspace(6.0, 35.0, 50)
    ax_a.fill_between(grid_r, 0.90 * grid_r, 1.10 * grid_r, color=INV_TINT, zorder=1, label="±10%")
    ax_a.plot(grid_r, grid_r, color=SUB, ls="--", lw=1.2, zorder=2)
    ax_a.scatter(osman_meas, osman_cfd, s=62, color=C_INV, marker="o", zorder=5, label="Osman")
    ax_a.scatter(moreno_meas, moreno_cfd, s=62, color=C_MOT, marker="s", zorder=5, label="Moreno")

    ax_a.text(
        0.96, 0.05, "8–17% low\n+3–7 K on $T_j$",
        transform=ax_a.transAxes, ha="right", va="bottom",
        fontsize=10.6, fontweight="bold", color=C_RISK,
        bbox=dict(boxstyle="round,pad=0.22", facecolor=RISK_TINT, edgecolor=C_RISK, lw=1.0),
    )
    ax_a.set_xlim(6, 35)
    ax_a.set_ylim(6, 35)
    ax_a.set_xticks([10, 20, 30])
    ax_a.set_yticks([10, 20, 30])
    ax_a.tick_params(labelsize=11.0)
    ax_a.set_xlabel("Test $R''$ [mm²K/W]", fontsize=11.5)
    ax_a.set_ylabel("CFD $R''$ [mm²K/W]", fontsize=11.5)
    ax_a.set_title("(a) CFD vs test", loc="left", fontsize=12.4, fontweight="bold", color=INK)
    ax_a.legend(loc="upper left", frameon=True, facecolor="white", edgecolor=GRID,
                fontsize=9.8, handletextpad=0.4, borderpad=0.3)

    # (b) Concentric 200 pump datasheet chart vs fitted model
    cp = CM_mod.concentric200()
    dp_bar = np.array(C200["dp_bar"], float)
    dp_pa = dp_bar * 1e5
    speeds = sorted(C200["flow_lpm"].keys(), key=float)
    # Oil-amber colour ramp from light amber to deep amber
    oil_ramp = matplotlib.colors.LinearSegmentedColormap.from_list("oil_ramp", [OIL_LIGHT, C_OIL, OIL_DARK])
    cols = oil_ramp(np.linspace(0.05, 1.0, len(speeds)))

    all_mod, all_dat = [], []
    for col, sp in zip(cols, speeds):
        n_rpm = float(sp)
        q_dat = np.array(C200["flow_lpm"][sp], float)
        q_mod = (cp.D * n_rpm / 60.0 - cp.K_s * dp_pa / cp.mu_ref) / CM_mod.LPM
        all_mod.extend(q_mod.tolist())
        all_dat.extend(q_dat.tolist())
        ax_b.plot(dp_bar, q_mod, color=col, lw=1.8, zorder=3)
        ax_b.scatter(dp_bar[::3], q_dat[::3], s=22, color=col, facecolors="white", linewidths=1.2, zorder=4)

    rmse_chk = float(np.sqrt(np.mean((np.array(all_mod) - np.array(all_dat)) ** 2)))
    rmse_ms = MS["fits"]["pump_concentric200"]["score"]["RMSE"]
    assert abs(rmse_chk - rmse_ms) < 1e-6, (rmse_chk, rmse_ms)

    ax_b.text(
        0.03, 0.96, f"RMSE {rmse_ms:.2f}",
        transform=ax_b.transAxes, ha="left", va="top",
        fontsize=10.2, fontweight="bold", color=OIL_DARK,
        bbox=dict(boxstyle="round,pad=0.20", facecolor=OIL_TINT, edgecolor=C_OIL, lw=1.0),
    )
    ax_b.set_xlim(0.3, 5.3)
    ax_b.set_ylim(0, 14.8)
    ax_b.set_xticks([1, 2, 3, 4, 5])
    ax_b.set_yticks([0, 4, 8, 12])
    ax_b.tick_params(labelsize=11.0)
    ax_b.set_xlabel("Δp [bar]", fontsize=11.5)
    ax_b.set_ylabel("Flow [L/min]", fontsize=11.5)
    ax_b.set_title("(b) Pump fit", loc="left", fontsize=12.4, fontweight="bold", color=INK)
    h_b = [
        Line2D([0], [0], marker="o", ls="", mfc="white", mec=OIL_DARK, ms=5.0, label="Data"),
        Line2D([0], [0], color=OIL_DARK, lw=1.8, label="Fit"),
    ]
    ax_b.legend(handles=h_b, loc="upper right", ncol=1, frameon=True, facecolor="white", edgecolor=GRID,
                fontsize=9.6, handlelength=1.1, handletextpad=0.35, borderpad=0.25)

    # (c) Loop heat-balance residual across all 6 cases (loop_model.py:160)
    short_labels = ["55\n25°", "55\n40°", "100\n25°", "100\n40°", "150\n25°", "150\n40°"]
    errs = [abs(LM["best"][k]["balance_err"]) * 100.0 for k, _ in CASES_ORDER]
    x_c = np.arange(len(short_labels))
    bar_cols = [C_OIL if k == "peak_40" else OIL_LIGHT for k, _ in CASES_ORDER]
    ax_c.bar(x_c, errs, width=0.58, color=bar_cols, edgecolor=OIL_DARK, lw=0.6, zorder=3)

    ax_c.axhline(0.30, color=C_BATT, ls="--", lw=1.5, zorder=4)
    ax_c.text(0.06, 0.312, "≤ 0.23 % (all < 0.3 %)", ha="left", va="bottom",
              fontsize=10.8, fontweight="bold", color=C_BATT)
    ax_c.set_xticks(x_c)
    ax_c.set_xticklabels(short_labels, fontsize=11.0, color=INK)
    ax_c.get_xticklabels()[3].set_fontweight("bold")
    ax_c.set_ylim(0, 0.38)
    ax_c.set_yticks([0, 0.1, 0.2, 0.3])
    ax_c.tick_params(axis="y", labelsize=11.0)
    ax_c.set_xlabel("Drive case: power [kW] / ambient [°C]", fontsize=11.5)
    ax_c.set_ylabel(r"$|Q_\mathrm{rad} + Q_\mathrm{ch} - Q_\mathrm{in}| / Q_\mathrm{in}$ [%]", fontsize=11.5)
    ax_c.set_title("(c) Heat balance", loc="left", fontsize=12.4, fontweight="bold", color=INK)
    ax_c.grid(axis="x", visible=False)

    _save(fig, "pr6_s09_evidence_full.png")


def make_s10_materials():
    """Slide 10 (big-hall layout): materials/safety status list + priced-parts bars; schematic in backup B20."""
    fig = plt.figure(figsize=(6.9, 2.55))

    # Left: status list (12_materials.tex, 02_basis.tex), done = green, open = red
    ax_l = fig.add_axes([0.0, 0.0, 0.50, 1.0])
    ax_l.set_xlim(0, 1)
    ax_l.set_ylim(0, 1)
    ax_l.axis("off")
    ax_l.text(0.02, 0.97, "Materials & safety", ha="left", va="top", fontsize=13.5, fontweight="bold", color=INK)
    rows = [
        ("✓", "Seals FKM / HNBR, no EPDM", C_BATT, BATT_TINT),
        ("✓", "Desiccant + 10 µm filter", C_BATT, BATT_TINT),
        ("?", "Glycol-valve seals in oil", C_RISK, RISK_TINT),
        ("!", "Fire load 48 L, flash 193 °C", C_RISK, RISK_TINT),
        ("!", "Vent gas near live 650 V", C_RISK, RISK_TINT),
        ("!", "Inverter Cu: insulated split", C_RISK, RISK_TINT),
    ]
    rh, rg, y0 = 0.115, 0.020, 0.855
    for i, (mark, text, col, fc) in enumerate(rows):
        yb = y0 - i * (rh + rg) - rh
        ax_l.add_patch(FancyBboxPatch((0.02, yb), 0.95, rh, boxstyle="round,pad=0.008,rounding_size=0.03",
                                      facecolor=fc, edgecolor=col, lw=1.3, zorder=2))
        ax_l.text(0.065, yb + rh / 2, mark, ha="center", va="center", fontsize=13, fontweight="bold", color=col, zorder=3)
        ax_l.text(0.12, yb + rh / 2, text, ha="left", va="center", fontsize=12, fontweight="bold", color=INK, zorder=3)

    # Right: priced parts (13_cost.tex tab:price)
    fig.text(0.55, 0.97, "Priced parts: USD 4.0–5.7 k", ha="left", va="top", fontsize=13.5, fontweight="bold", color=INK)
    ax_r = fig.add_axes([0.745, 0.30, 0.25, 0.56])
    short = ["Radiator + fan", "Valves, tank, hose", "AC-110 oil", "Chiller", "Relief, strainer"]
    cols = [C_RAD, C_INV, C_OIL, C_CH, C_RAD]
    for i, ((_, lo, hi), c) in enumerate(zip(S10_COST_ITEMS, cols)):
        ax_r.barh(i, lo, height=0.62, color=c, zorder=3)
        if hi > lo:
            ax_r.barh(i, hi - lo, left=lo, height=0.62, facecolor="white", edgecolor=c, lw=1.0, hatch="///", zorder=3)
    ax_r.set_yticks(np.arange(len(short)))
    ax_r.set_yticklabels(short, fontsize=11.5, color=INK)
    ax_r.invert_yaxis()
    ax_r.set_xlim(0, 2300)
    ax_r.set_xticks([0, 1000, 2000])
    ax_r.set_xticklabels(["0", "1k", "2k"], fontsize=11.5)
    ax_r.set_xlabel("USD, one unit", fontsize=11.5)
    ax_r.grid(axis="y", visible=False)
    fig.text(0.55, 0.035, "One loop vs two: −USD 370–870", ha="left", va="bottom",
             fontsize=12.5, fontweight="bold", color=C_BATT)

    _save(fig, "pr6_s10_materials.png")


def make_s10_materials_full():
    """Slide 10: loop materials & safety callouts (left) + priced-parts cost breakdown (right)."""
    fig = plt.figure(figsize=(11.8, 4.35))

    # ---- Left panel: loop schematic with materials & safety callouts (12_materials.tex, 02_basis.tex)
    ax_l = fig.add_axes([0.01, 0.02, 0.465, 0.95])
    ax_l.set_xlim(0.0, 10.0)
    ax_l.set_ylim(0.0, 10.0)
    ax_l.axis("off")

    ax_l.text(0.05, 9.88, "(a) Materials & safety on the AC-110 loop",
              ha="left", va="top", fontsize=12.6, fontweight="bold", color=INK)

    # Top row: seals (specified) and glycol valves (open/unconfirmed)
    ax_l.add_patch(FancyBboxPatch(
        (0.10, 7.90), 4.45, 1.25, boxstyle="round,pad=0.05,rounding_size=0.18",
        facecolor=BATT_TINT, edgecolor=C_BATT, lw=1.5, zorder=3,
    ))
    ax_l.text(2.32, 8.52, "Seals: FKM / HNBR ✓\nEPDM ✗",
              ha="center", va="center", fontsize=10.4, fontweight="bold", color=INK, linespacing=1.28, zorder=4)

    ax_l.add_patch(FancyBboxPatch(
        (4.85, 7.90), 5.05, 1.25, boxstyle="round,pad=0.05,rounding_size=0.18",
        facecolor=RISK_TINT, edgecolor=C_RISK, lw=1.6, zorder=3,
    ))
    ax_l.text(7.38, 8.52, "Glycol-valve seals (V1, V3)\nunconfirmed in oil",
              ha="center", va="center", fontsize=10.2, fontweight="bold", color=C_RISK, linespacing=1.28, zorder=4)

    # Return loop line (Inverter -> Motor / Rad / Chiller -> Battery)
    ax_l.plot([8.42, 8.42, 1.55, 1.55], [6.40, 7.22, 7.22, 6.40], color=C_OIL, lw=2.2, zorder=2)
    ax_l.annotate("", xy=(1.55, 6.38), xytext=(1.55, 6.95),
                  arrowprops=dict(arrowstyle="-|>", color=C_OIL, lw=2.0, mutation_scale=12), zorder=3)
    ax_l.text(4.98, 7.22, " Motor · Radiator · Chiller ", ha="center", va="center",
              fontsize=9.8, fontweight="bold", color=OIL_DARK,
              bbox=dict(boxstyle="round,pad=0.18", facecolor=OIL_TINT, edgecolor=C_OIL, lw=1.1), zorder=4)
    # Pointer from glycol-valve box down to return loop
    ax_l.annotate("", xy=(7.15, 7.25), xytext=(7.38, 7.86),
                  arrowprops=dict(arrowstyle="->", color=C_RISK, lw=1.4), zorder=4)

    # Main components: Battery pack (left) and Inverter Pkg E (right)
    ax_l.add_patch(FancyBboxPatch(
        (0.10, 4.30), 2.90, 2.05, boxstyle="round,pad=0.05,rounding_size=0.20",
        facecolor=BATT_TINT, edgecolor=C_BATT, lw=1.8, zorder=3,
    ))
    ax_l.text(1.55, 5.62, "Battery pack", ha="center", va="center",
              fontsize=11.0, fontweight="bold", color=C_BATT, zorder=4)
    ax_l.text(1.55, 4.86, "48.3 L loop (51.2 FC)", ha="center", va="center",
              fontsize=9.6, color=INK, zorder=4)

    ax_l.add_patch(FancyBboxPatch(
        (6.95, 4.30), 2.95, 2.05, boxstyle="round,pad=0.05,rounding_size=0.20",
        facecolor=INV_TINT, edgecolor=C_INV, lw=1.8, zorder=3,
    ))
    ax_l.text(8.42, 5.62, "Inverter (Pkg E)", ha="center", va="center",
              fontsize=11.0, fontweight="bold", color=C_INV, zorder=4)
    ax_l.text(8.42, 4.86, "live 650 V Cu", ha="center", va="center",
              fontsize=10.2, color=INK, zorder=4)

    # Feed line Battery -> Inverter
    ax_l.annotate("", xy=(6.90, 4.84), xytext=(3.06, 4.84),
                  arrowprops=dict(arrowstyle="-|>", color=C_OIL, lw=2.4, mutation_scale=13), zorder=3)

    # Vent gas callout (open) between Battery and Inverter
    ax_l.annotate("", xy=(6.90, 5.82), xytext=(3.06, 5.82),
                  arrowprops=dict(arrowstyle="-|>", color=C_RISK, lw=1.8, ls="--", mutation_scale=12), zorder=4)
    ax_l.text(4.98, 5.82, "Vent gas → 650 V", ha="center", va="center",
              fontsize=9.8, fontweight="bold", color=C_RISK,
              bbox=dict(boxstyle="round,pad=0.22", facecolor=RISK_TINT, edgecolor=C_RISK, lw=1.3), zorder=5)

    # Bottom row: 3 callouts (Fire load, Oil purity, Pkg-E split)
    ax_l.add_patch(FancyBboxPatch(
        (0.10, 1.38), 3.10, 2.02, boxstyle="round,pad=0.05,rounding_size=0.18",
        facecolor=RISK_TINT, edgecolor=C_RISK, lw=1.6, zorder=3,
    ))
    ax_l.text(1.65, 2.39, "Fire load\n≈ 48 L oil (51 L FC)\nflash 193 °C",
              ha="center", va="center", fontsize=9.8, fontweight="bold", color=C_RISK, linespacing=1.25, zorder=4)
    ax_l.annotate("", xy=(1.65, 4.25), xytext=(1.65, 3.46),
                  arrowprops=dict(arrowstyle="->", color=C_RISK, lw=1.5), zorder=4)

    ax_l.add_patch(FancyBboxPatch(
        (3.45, 1.38), 3.10, 2.02, boxstyle="round,pad=0.05,rounding_size=0.18",
        facecolor=BATT_TINT, edgecolor=C_BATT, lw=1.5, zorder=3,
    ))
    ax_l.text(5.00, 2.39, "Desiccant +\n10 µm filter F2\n>60 kV / 2 mm",
              ha="center", va="center", fontsize=10.0, fontweight="bold", color=C_BATT, linespacing=1.25, zorder=4)
    ax_l.annotate("", xy=(5.00, 4.78), xytext=(5.00, 3.46),
                  arrowprops=dict(arrowstyle="->", color=C_BATT, lw=1.5), zorder=4)

    ax_l.add_patch(FancyBboxPatch(
        (6.80, 1.38), 3.10, 2.02, boxstyle="round,pad=0.05,rounding_size=0.18",
        facecolor=RISK_TINT, edgecolor=C_RISK, lw=1.6, zorder=3,
    ))
    ax_l.text(8.35, 2.39, "Pkg-E hi/lo-side\ninsulated split\n(live Cu)",
              ha="center", va="center", fontsize=10.1, fontweight="bold", color=C_RISK, linespacing=1.25, zorder=4)
    ax_l.annotate("", xy=(8.35, 4.25), xytext=(8.35, 3.46),
                  arrowprops=dict(arrowstyle="->", color=C_RISK, lw=1.5), zorder=4)

    # Legend strip at bottom of panel (a)
    ax_l.add_patch(FancyBboxPatch(
        (0.15, 0.22), 0.38, 0.46, boxstyle="round,pad=0.02,rounding_size=0.08",
        facecolor=RISK_TINT, edgecolor=C_RISK, lw=1.5, zorder=3,
    ))
    ax_l.text(0.70, 0.45, "open = not yet assessed", ha="left", va="center",
              fontsize=10.3, fontweight="bold", color=C_RISK)
    ax_l.add_patch(FancyBboxPatch(
        (5.65, 0.22), 0.38, 0.46, boxstyle="round,pad=0.02,rounding_size=0.08",
        facecolor=BATT_TINT, edgecolor=C_BATT, lw=1.5, zorder=3,
    ))
    ax_l.text(6.20, 0.45, "specified / mitigated", ha="left", va="center",
              fontsize=10.3, fontweight="bold", color=C_BATT)

    # ---- Right top panel: priced parts cost bar (13_cost.tex tab:price)
    fig.text(0.525, 0.96, "(b) Priced parts: USD 4,000–5,700",
             ha="left", va="top", fontsize=12.6, fontweight="bold", color=INK)
    ax_r = fig.add_axes([0.705, 0.36, 0.285, 0.53])
    y_pos = np.arange(len(S10_COST_ITEMS))
    role_bar_cols = [
        (C_RAD, RAD_LIGHT),   # Radiator + fan
        (C_INV, INV_LIGHT),   # Valves, F2, 6 L tank, hose
        (C_OIL, OIL_LIGHT),   # AC-110 (51.2 L)
        (C_CH, CH_TINT),      # Chiller (proxy)
        (C_RAD, RAD_LIGHT),   # Relief + strainer
    ]
    for i, ((name, lo, hi), (c_hi, c_rng)) in enumerate(zip(S10_COST_ITEMS, role_bar_cols)):
        if lo == hi:
            ax_r.barh(i, hi, height=0.58, color=c_hi, zorder=3)
            lbl = f"≈${hi:,}"
        else:
            ax_r.barh(i, lo, height=0.58, color=c_hi, zorder=3)
            ax_r.barh(i, hi - lo, left=lo, height=0.58, facecolor=c_rng, edgecolor=c_hi, lw=0.9, zorder=3)
            lbl = f"${lo:,}–{hi:,}"
        ax_r.text(hi + 70, i, lbl, va="center", ha="left", fontsize=10.5, fontweight="bold", color=INK)

    ax_r.set_yticks(y_pos)
    ax_r.set_yticklabels([it[0] for it in S10_COST_ITEMS], fontsize=10.4, color=INK)
    ax_r.invert_yaxis()
    ax_r.set_xlim(0, 3200)
    ax_r.set_xticks([0, 1000, 2000, 3000])
    ax_r.set_xticklabels(["0", "1k", "2k", "3k"], fontsize=10.4)
    ax_r.set_xlabel("Single-unit price [USD]", fontsize=10.8)
    ax_r.grid(axis="y", visible=False)

    # ---- Right bottom panel: integrated-vs-separate saving + unpriced grey line
    ax_rb = fig.add_axes([0.525, 0.02, 0.465, 0.22])
    ax_rb.set_xlim(0.0, 1.0)
    ax_rb.set_ylim(0.0, 1.0)
    ax_rb.axis("off")

    ax_rb.add_patch(FancyBboxPatch(
        (0.025, 0.46), 0.95, 0.48, boxstyle="round,pad=0.015,rounding_size=0.05",
        facecolor=BATT_TINT, edgecolor=C_BATT, lw=1.5, zorder=2,
    ))
    ax_rb.text(0.05, 0.70, "Integrated vs separate:", ha="left", va="center",
               fontsize=10.8, color=INK, zorder=3)
    ax_rb.text(0.95, 0.70, "−USD 370–870 (prelim.)", ha="right", va="center",
               fontsize=11.4, fontweight="bold", color=C_BATT, zorder=3)

    ax_rb.text(
        0.01, 0.34,
        "Unpriced / not est.: pumps, jetc plates, battery housing + added\n"
        "inlet plate/chambers, spray ring, P2/P1 valves, 3 sensors, FC, ctrl.",
        ha="left", va="top", fontsize=9.5, color=SUB, linespacing=1.28,
    )

    _save(fig, "pr6_s10_materials_full.png")


def main():
    check_slide_numbers()
    make_s02_journey()
    make_s03_fluid()
    make_s04_matrix()
    make_s04_matrix_full()
    make_s05_battery()
    make_s05_battery_full()
    make_s06_loop()
    make_s07_sankey()
    make_s08_tradeoff()
    make_s08_tradeoff_full()
    make_s09_evidence()
    make_s09_evidence_full()
    make_s10_materials()
    make_s10_materials_full()


if __name__ == "__main__":
    main()
