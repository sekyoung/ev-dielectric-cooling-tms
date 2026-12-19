"""Pack sizing and USABC 10-min fast-charge evaluation across candidate EV cells.

Reads:
  report/team_brief/2026_11_22_discussion/cell_specs.csv
  calc/fluids.py (AC-110 properties)
Writes:
  results/phase1/battery/fastcharge_cells.json

Assumptions & open-data verification (explicit):
  1. Cell voltage windows (V_max, V_cut) were absent from the discussion xlsx and verified from open/datasheet data:
     - Samsung SDI 94Ah: 4.15 V / 2.70 V (Samsung SDI 94Ah datasheet & D45, verified)
     - Tesla 4680: 4.20 V / 2.50 V (BatteryDesign / teardown open data, verified)
     - Tesla / Panasonic 21700: 4.20 V / 2.50 V (Panasonic / AboutEnergy datasheet, verified)
     - BYD Blade C102F (1.0): 3.80 V / 2.00 V (BYD C102F datasheet absolute cutoffs; 3.65/2.50 V std op.)
     - BYD Short Blade 2.0: 3.65 V / 2.50 V (LFP-base 3.24 V plateau confirmed by Batemo; exact BMS cutoffs proprietary)
     - LG Energy Solution E63 / Bolt: 4.20 V / 2.50 V (LG Chem E63/E63B datasheet, verified)
     (Sensitivities for marketed 3.80 V/4.30 V LMFP Blade 2.0 and Batemo-measured 140.88 Ah Short Blade 2.0 are separate.)
  2. Series count targets the 650 V class inverter while respecting DOE's 775 V max operating voltage:
     N_s = min(round(650 / V_nom), floor(775 / V_max)).
     DOE operating range 525-775 V (USDRIVE 2017/2024 App. A/B, D50); V_min < 525 V is flagged as caution.
     USABC 2025 min operating voltage check: V_min > 0.55 * V_max.
  3. Parallel count keeps at least the 61.2 kWh baseline pack energy:
     N_p = ceil(61.2 kWh / (N_s * V_nom * Ah)). (USABC 2020 usable energy >= 45 kWh.)
  4. DOE 2024 peak drive power: 150 kW inverter output -> P_batt,peak = 150 / 0.98 = 153.06 kW (eta_inv = 0.98).
  5. USABC 2025 fast-charge target: 80% of usable energy in 10 min at 30 C -> average C-rate = 0.8 / (1/6 h) = 4.8C
     (approximating usable energy by nominal energy E_pack).
  6. Irreversible I^2*R heat during fast charge uses Sheet-2 simulator's 1.25x DCIR multiplier
     (DCIR_eff = 1.25 * DCIR_25C); reversible entropic heat and tab/busbar losses are omitted.
  7. Core-to-face steady conduction bound (uniform volumetric heat q''' = Q_cell / V_cell):
     - Prismatic / pouch cooled on both large faces (thickness t): dT_core = q''' * t^2 / (8 * k_perp)
     - Cylindrical cooled radially (diameter D): dT_core = q''' * D^2 / (16 * k_perp)
  8. Required average heat removal Q_rem to hold bulk cell temperature <= T_lim after 10 min starting from 30 C:
     Q_rem = max(0, Q_pack - C_pack * (T_lim - 30) / 600), evaluated for T_lim = 52 C (USABC 2020) and 65 C (USABC 2025).
  9. Coolant properties: AmpCool AC-110 evaluated at 32.0 C (~mean of 30 C inlet) via fluids.props("AC-110", 32.0);
     DOE flow limit = 10 L/min; assumed target coolant rise = 5 K (comparable to 4.4 K at 55 kW baseline).
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)

import csv
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(projpaths.ROOT)
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fluids  # noqa: E402

CELL_CSV = ROOT / "report" / "team_brief" / "2026_11_22_discussion" / "cell_specs.csv"
OUT_JSON = ROOT / "results" / "phase1" / "battery" / "fastcharge_cells.json"

BASELINE_E_KWH = 61.2
DOE_VNOM_TARGET = 650.0
DOE_VMAX_LIMIT = 775.0
DOE_VMIN_LIMIT = 525.0
DOE_PEAK_KW = 150.0
ETA_INV = 0.98
P_PEAK_BATT_KW = DOE_PEAK_KW / ETA_INV
USABC_FC_FRAC = 0.80
USABC_FC_TIME_S = 600.0
C_FC_REQ = USABC_FC_FRAC / (USABC_FC_TIME_S / 3600.0)  # 4.8 C
DCIR_FC_FACTOR = 1.25
T_START_C = 30.0
T_LIM_2020_C = 52.0
T_LIM_2025_C = 65.0
DOE_FLOW_LPM = 10.0
COOLANT_DT_TARGET_K = 5.0
GAP_MM = 2.0
TARGET_FLOW_LEN_MM = 125.0

VOLTAGE_WINDOWS = {
    "Samsung SDI 94Ah": (4.15, 2.70, "Samsung SDI 94Ah datasheet & D45 (verified)"),
    "Tesla 4680": (4.20, 2.50, "BatteryDesign / teardown open data (verified)"),
    "Tesla / Panasonic 21700": (4.20, 2.50, "Panasonic / AboutEnergy datasheet (verified)"),
    "BYD Blade C102F (1.0)": (3.80, 2.00, "BYD C102F datasheet abs. cutoffs (3.65/2.50 V std op.)"),
    "BYD Short Blade 2.0": (3.65, 2.50, "LFP-base plateau confirmed by Batemo 3.24 V; exact BMS cutoffs proprietary"),
    "LG Energy Solution E63 / Bolt": (4.20, 2.50, "LG Chem E63 datasheet (verified)"),
}

MARKETED_NOTES = {
    "Samsung SDI 94Ah": "Datasheet: 2.0-2.1 kg max; 0.5C cont. chg; 150 A (1.6C) cont. dis. / 409-413 A (4.3C) 5s peak; 0.75-0.99 mOhm DCIR",
    "Tesla 4680": "Batemo/teardown: 22.5-23.4 Ah, ~3.70 V, 232-233 Wh/kg, ~88.7 A peak, 7+-2 mOhm HPPC DCIR",
    "Tesla / Panasonic 21700": "Panasonic/Batemo: 4.7-5.0 Ah, 3.60-3.70 V, 250-263 Wh/kg, 2.4-4C cont. dis., 12-25 mOhm DCIR",
    "BYD Blade C102F (1.0)": "Batemo: 945x90.5x13.9 mm, 2536.3 g, 140.19 Ah, 3.24 V, 604 W/kg peak; datasheet: 1.5C chg, 2C dis, 3.0+-0.2 mOhm (30s)",
    "BYD Short Blade 2.0": "10-70% in 5 min (7.2C avg); 10-97% in 9 min (5.8C avg); 8-10C peak; 16C dis.; ~50% lower DCIR; 4-cell TR containment; Batemo 430x126x20.5 mm, 140.88 Ah, 3.24 V, 1182 W/kg peak",
    "LG Energy Solution E63 / Bolt": "LG E63 datasheet: 0.33C std / 0.5C max cont. chg, 3.0C max cont. dis., <1.0-1.4 mOhm DCIR",
}


def parse_geometry(dims_str: str, fmt: str):
    """Return geometry dict: shape, dims_mm, t_min_mm, flow_len_mm, volume_m3."""
    if dims_str.startswith("D"):
        m = re.match(r"^D([0-9.]+)x([0-9.]+)$", dims_str)
        if not m:
            raise ValueError(f"Unexpected cylindrical dims: {dims_str}")
        d_mm, h_mm = float(m.group(1)), float(m.group(2))
        vol_m3 = math.pi / 4.0 * (d_mm * 1e-3) ** 2 * (h_mm * 1e-3)
        return dict(
            shape="cyl",
            dims_mm=[d_mm, h_mm],
            t_min_mm=d_mm,
            flow_len_mm=None,
            vol_m3=vol_m3,
            vol_L=vol_m3 * 1e3,
        )
    parts = [float(x) for x in dims_str.split("x")]
    if len(parts) != 3:
        raise ValueError(f"Unexpected prismatic/pouch dims: {dims_str}")
    vol_m3 = parts[0] * parts[1] * parts[2] * 1e-9
    t_min_mm = min(parts)
    # Two large-face sides are the two largest dimensions; choose the one nearest 125 mm for coolant flow length
    large_sides = sorted(parts)[1:]
    flow_len_mm = min(large_sides, key=lambda s: abs(s - TARGET_FLOW_LEN_MM))
    return dict(
        shape="slab",
        dims_mm=parts,
        t_min_mm=t_min_mm,
        flow_len_mm=flow_len_mm,
        vol_m3=vol_m3,
        vol_L=vol_m3 * 1e3,
    )


def evaluate_cell(row: dict, ac_props: dict) -> dict:
    name = row["cell"]
    mass_kg = float(row["mass_kg"])
    ah = float(row["Ah"])
    v_nom = float(row["V_nom"])
    c_chg_max = float(row["C_chg_max"])
    c_dis_max = float(row["C_dis_max"])
    dcir_mohm = float(row["DCIR_mOhm"])
    cp = float(row["cp_JkgK"])
    k_par = float(row["k_par_WmK"])
    k_perp = float(row["k_perp_WmK"])

    geom = parse_geometry(row["dims_mm"], row["format"])
    v_max_cell, v_cut_cell, v_src = VOLTAGE_WINDOWS[name]

    # Series / parallel sizing
    n_s = min(round(DOE_VNOM_TARGET / v_nom), math.floor(DOE_VMAX_LIMIT / v_max_cell))
    v_nom_pack = n_s * v_nom
    v_max_pack = n_s * v_max_cell
    v_min_pack = n_s * v_cut_cell
    n_p = math.ceil((BASELINE_E_KWH * 1e3) / (n_s * v_nom * ah))
    n_cells = n_s * n_p

    e_cell_wh = ah * v_nom
    e_pack_kwh = n_cells * e_cell_wh / 1e3
    mass_pack_kg = n_cells * mass_kg
    vol_pack_L = n_cells * geom["vol_L"]

    # Cell energy/power densities (USABC 2025 cell targets: 300 Wh/kg, 700 Wh/L, 700 W/kg)
    wh_kg = e_cell_wh / mass_kg
    wh_L = e_cell_wh / geom["vol_L"]
    w_kg_peak = c_dis_max * e_cell_wh / mass_kg

    # Voltage checks
    doe_vmax_ok = v_max_pack <= DOE_VMAX_LIMIT
    doe_vmin_ok = v_min_pack >= DOE_VMIN_LIMIT
    usabc_vmin_ok = v_min_pack > 0.55 * v_max_pack

    # Peak discharge power check (150 kW inverter -> 153.06 kW battery)
    p_dis_avail_kw = c_dis_max * n_p * ah * v_nom_pack / 1e3
    c_dis_req = P_PEAK_BATT_KW / e_pack_kwh
    peak_pass = p_dis_avail_kw >= P_PEAK_BATT_KW

    # USABC 2025 fast charge (80% in 10 min -> 4.8 C)
    fc_rate_pass = c_chg_max >= C_FC_REQ
    p_fc_kw = USABC_FC_FRAC * e_pack_kwh / (USABC_FC_TIME_S / 3600.0)
    i_cell_fc = C_FC_REQ * ah
    dcir_eff_ohm = dcir_mohm * DCIR_FC_FACTOR * 1e-3
    q_cell_fc_w = (i_cell_fc ** 2) * dcir_eff_ohm
    q_pack_fc_kw = n_cells * q_cell_fc_w / 1e3
    m_cp_cell = mass_kg * cp
    c_pack_jk = n_cells * m_cp_cell
    dt_adiabatic_10min = q_cell_fc_w * USABC_FC_TIME_S / m_cp_cell

    # Core-to-face steady conduction bound
    q_vol = q_cell_fc_w / geom["vol_m3"]
    t_m = geom["t_min_mm"] * 1e-3
    if geom["shape"] == "slab":
        dt_core_k = q_vol * (t_m ** 2) / (8.0 * k_perp)
    else:
        dt_core_k = q_vol * (t_m ** 2) / (16.0 * k_perp)

    # Required heat removal to keep bulk <= T_lim at end of 10 min from 30 C
    mcp_10lpm_wk = ac_props["rho"] * (DOE_FLOW_LPM / 60000.0) * ac_props["cp"]
    thermal_targets = {}
    for label, t_lim in (("52C_usabc2020", T_LIM_2020_C), ("65C_usabc2025", T_LIM_2025_C)):
        q_rem_w = max(0.0, q_pack_fc_kw * 1e3 - c_pack_jk * (t_lim - T_START_C) / USABC_FC_TIME_S)
        dt_cool_10lpm = q_rem_w / mcp_10lpm_wk
        flow_5k_lpm = q_rem_w / (ac_props["rho"] * ac_props["cp"] * COOLANT_DT_TARGET_K) * 60000.0
        thermal_targets[label] = dict(
            T_lim_C=t_lim,
            Q_rem_kW=round(q_rem_w / 1e3, 2),
            dT_coolant_10Lpm_K=round(dt_cool_10lpm, 1),
            flow_for_5K_Lpm=round(flow_5k_lpm, 1),
        )

    # Immersion gap design fit
    if geom["shape"] == "slab":
        n_gaps_1row = n_cells + 1
        stack_len_mm = n_cells * (geom["t_min_mm"] + GAP_MM)
        design_fit = dict(
            compatible=True,
            format=row["format"],
            n_gaps_1row=n_gaps_1row,
            flow_len_mm=round(geom["flow_len_mm"], 1),
            cell_thickness_mm=round(geom["t_min_mm"], 1),
            stack_len_m=round(stack_len_mm / 1e3, 2),
            note=f"keeps 2 mm gap immersion; flow along {geom['flow_len_mm']:g} mm side",
        )
    else:
        design_fit = dict(
            compatible=False,
            format=row["format"],
            n_gaps_1row=None,
            flow_len_mm=None,
            cell_thickness_mm=round(geom["t_min_mm"], 1),
            stack_len_m=None,
            note="cylindrical cell requires new cross-flow bundle design (breaks no-big-change rule)",
        )

    return dict(
        cell=name,
        format=row["format"],
        chem=row["chem"],
        dims_mm=row["dims_mm"],
        mass_kg=mass_kg,
        Ah=ah,
        V_nom=v_nom,
        V_max_cell=v_max_cell,
        V_cut_cell=v_cut_cell,
        V_window_source=v_src,
        C_chg_max=c_chg_max,
        C_dis_max=c_dis_max,
        DCIR_mOhm=dcir_mohm,
        cp_JkgK=cp,
        k_par_WmK=k_par,
        k_perp_WmK=k_perp,
        N_s=n_s,
        N_p=n_p,
        N_cells=n_cells,
        config=f"{n_s}S{n_p}P",
        V_nom_pack=round(v_nom_pack, 2),
        V_max_pack=round(v_max_pack, 2),
        V_min_pack=round(v_min_pack, 2),
        V_min_ratio_Vmax=round(v_min_pack / v_max_pack, 3),
        DOE_Vmax_ok=doe_vmax_ok,
        DOE_Vmin_525V_ok=doe_vmin_ok,
        USABC_Vmin_ok=usabc_vmin_ok,
        E_pack_kWh=round(e_pack_kwh, 2),
        mass_pack_kg=round(mass_pack_kg, 1),
        vol_pack_cells_L=round(vol_pack_L, 1),
        Wh_kg=round(wh_kg, 1),
        Wh_L=round(wh_L, 1),
        W_kg_peak=round(w_kg_peak, 1),
        P_dis_avail_kW=round(p_dis_avail_kw, 1),
        C_dis_req_153kW=round(c_dis_req, 2),
        peak_153kW_pass=peak_pass,
        C_fc_req=round(C_FC_REQ, 2),
        fc_rate_pass=fc_rate_pass,
        P_charge_fc_kW=round(p_fc_kw, 1),
        I_cell_fc_A=round(i_cell_fc, 1),
        Q_cell_fc_W=round(q_cell_fc_w, 1),
        Q_pack_fc_kW=round(q_pack_fc_kw, 2),
        dT_adiabatic_10min_K=round(dt_adiabatic_10min, 1),
        dT_core_steady_K=round(dt_core_k, 1),
        C_pack_kJK=round(c_pack_jk / 1e3, 1),
        thermal_targets=thermal_targets,
        design_fit=design_fit,
        marketed_fc_note=MARKETED_NOTES[name],
    )


def main():
    ac_props = fluids.props("AC-110", 32.0)
    mcp_10lpm_wk = ac_props["rho"] * (DOE_FLOW_LPM / 60000.0) * ac_props["cp"]

    with CELL_CSV.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    results = [evaluate_cell(r, ac_props) for r in rows]

    # Sensitivity 1: marketed LMFP Blade 2.0 tier (~3.80 V nominal, 4.30 V max, 2.50 V cut)
    sb2 = next(r for r in results if r["cell"] == "BYD Short Blade 2.0")
    v_nom_lmfp, v_max_lmfp, v_cut_lmfp = 3.80, 4.30, 2.50
    ns_lmfp = min(round(DOE_VNOM_TARGET / v_nom_lmfp), math.floor(DOE_VMAX_LIMIT / v_max_lmfp))
    np_lmfp = math.ceil((BASELINE_E_KWH * 1e3) / (ns_lmfp * v_nom_lmfp * sb2["Ah"]))
    n_lmfp = ns_lmfp * np_lmfp
    v_max_pack_lmfp = round(ns_lmfp * v_max_lmfp, 1)
    v_min_pack_lmfp = round(ns_lmfp * v_cut_lmfp, 1)
    sens_sb2_lmfp = dict(
        V_nom_cell=v_nom_lmfp,
        V_max_cell=v_max_lmfp,
        V_cut_cell=v_cut_lmfp,
        N_s=ns_lmfp,
        N_p=np_lmfp,
        config=f"{ns_lmfp}S{np_lmfp}P",
        V_nom_pack=round(ns_lmfp * v_nom_lmfp, 1),
        V_max_pack=v_max_pack_lmfp,
        V_min_pack=v_min_pack_lmfp,
        V_min_ratio_Vmax=round(v_min_pack_lmfp / v_max_pack_lmfp, 3),
        USABC_Vmin_ok=v_min_pack_lmfp > 0.55 * v_max_pack_lmfp,
        E_pack_kWh=round(n_lmfp * sb2["Ah"] * v_nom_lmfp / 1e3, 2),
        mass_pack_kg=round(n_lmfp * sb2["mass_kg"], 1),
        Q_pack_fc_kW=round(n_lmfp * sb2["Q_cell_fc_W"] / 1e3, 2),
    )

    # Sensitivity 2: Batemo lab-measured BYD Blade 2.0 (430x126x20.5 mm, 2.50 kg, 140.88 Ah, 3.24 V, 1182 W/kg peak)
    bat_ah, bat_v, bat_m, bat_wkg = 140.88, 3.24, 2.50, 1182.0
    ns_bat = min(round(DOE_VNOM_TARGET / bat_v), math.floor(DOE_VMAX_LIMIT / 3.65))
    np_bat = math.ceil((BASELINE_E_KWH * 1e3) / (ns_bat * bat_v * bat_ah))
    n_bat = ns_bat * np_bat
    mass_bat = round(n_bat * bat_m, 1)
    p_peak_bat_kw = round(bat_wkg * mass_bat / 1e3, 1)
    sens_sb2_batemo = dict(
        dims_mm="430x126x20.5",
        mass_kg=bat_m,
        Ah=bat_ah,
        V_nom_cell=bat_v,
        V_max_cell=3.65,
        V_cut_cell=2.50,
        N_s=ns_bat,
        N_p=np_bat,
        config=f"{ns_bat}S{np_bat}P",
        V_nom_pack=round(ns_bat * bat_v, 2),
        V_max_pack=round(ns_bat * 3.65, 2),
        E_pack_kWh=round(n_bat * bat_ah * bat_v / 1e3, 2),
        mass_pack_kg=mass_bat,
        P_peak_batemo_kW=p_peak_bat_kw,
        peak_ratio_vs_153kW=round(p_peak_bat_kw / P_PEAK_BATT_KW, 2),
    )

    payload = dict(
        basis=dict(
            baseline_pack_kWh=BASELINE_E_KWH,
            DOE_Vnom_target_V=DOE_VNOM_TARGET,
            DOE_V_operating_range_V=[DOE_VMIN_LIMIT, DOE_VMAX_LIMIT],
            DOE_peak_inverter_kW=DOE_PEAK_KW,
            eta_inv=ETA_INV,
            P_peak_batt_kW=round(P_PEAK_BATT_KW, 2),
            USABC_fc_rule="80% U.E. in 10 min at 30 C (4.8C)",
            DCIR_fc_multiplier=DCIR_FC_FACTOR,
            T_start_C=T_START_C,
            AC110_at_32C={k: round(v, 4) for k, v in ac_props.items()},
            AC110_mcp_10Lpm_WK=round(mcp_10lpm_wk, 2),
        ),
        cells=results,
        sensitivity_short_blade2_lmfp_3p8V=sens_sb2_lmfp,
        sensitivity_short_blade2_batemo_measured=sens_sb2_batemo,
    )

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    with OUT_JSON.open("w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    print(f"Wrote {OUT_JSON}")
    for c in results:
        t52 = c["thermal_targets"]["52C_usabc2020"]
        t65 = c["thermal_targets"]["65C_usabc2025"]
        print(
            f"{c['cell']:30s} | {c['config']:8s} | {c['E_pack_kWh']:5.1f} kWh | "
            f"{c['mass_pack_kg']:5.1f} kg | Pdis {c['P_dis_avail_kW']:6.1f} kW ({'PASS' if c['peak_153kW_pass'] else 'FAIL'}) | "
            f"FC {c['C_chg_max']:3.1f}C ({'PASS' if c['fc_rate_pass'] else 'FAIL'}) | "
            f"Qpack {c['Q_pack_fc_kW']:6.2f} kW | ad.dT {c['dT_adiabatic_10min_K']:5.1f} K | "
            f"core {c['dT_core_steady_K']:4.1f} K | 52C flow {t52['flow_for_5K_Lpm']:5.1f} L/m | "
            f"65C flow {t65['flow_for_5K_Lpm']:5.1f} L/m"
        )


if __name__ == "__main__":
    main()
