"""Hand checks behind the 11-20 literature comparison (report/phase1/battery/battery_notes.typ, report/phase1/total_design_deprecated/total_design_deprecated_notes.typ).

Each check sets a claim from the five narrative reviews (Esen 2026, Das 2026, Khalaf 2025, Rallabandi 2024, Priyadi 2025)
against our Phase 2 numbers. Inputs:
  results/phase1/total_design_deprecated/phase2_loop.json, results/phase1/total_design_deprecated/separate_baseline.json (Phase 2 loop, D44-D54);
  cell 2.1 kg, c_p 1 kJ/kgK (assumed, as in the Phase 2 process record [O3]); 177 cells;
  AC-110 properties from calc/fluids.py (datasheet 0/40/100 degC; below 0 degC the Walther fit is extrapolated, pour point -57 degC);
  TEC COP <= 1.3 (Priyadi 2025 Sec. 6.2; Khalaf 2025); chiller COP 2.5 at 40 degC (Phase 2 [S13]);
  paraffin latent heat 180-220 kJ/kg (Das 2026, PCM table).
Run: .venv/bin/python calc/phase1/total_design_deprecated/review_checks.py  ->  results/phase1/total_design_deprecated/review_checks.json
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import fluids as F

ROOT = projpaths.ROOT
J = lambda n: json.load(open(projpaths.res(n + ".json")))
SB = J("separate_baseline")["points"]

N_CELL, M_CELL, CP_CELL = 177, 2.1, 1000.0            # [-], kg, J/kgK (assumed, [O3])
Q = dict(peak=dict(inv=2.04e3, mot=5.00e3, batt=4.30e3), cont=dict(inv=1.12e3, mot=2.75e3, batt=1.30e3))  # W, Phase 2 CASES
out = {}

# 1. TEC instead of the chiller for the battery heat (COP <= 1.3) vs the vapour-compression chiller (COP 2.5)
out["tec"] = {c: dict(Q_batt_W=q["batt"], W_tec_min_W=q["batt"] / 1.3, W_chiller_W=q["batt"] / 2.5) for c, q in Q.items()}

# 2. PCM: what the 30 s battery peak does to the cells with no cooling at all, and the PCM mass that would absorb it
C_pack = N_CELL * M_CELL * CP_CELL                          # J/K
E_peak = Q["peak"]["batt"] * 30.0
out["pcm"] = dict(C_pack_kJ_K=C_pack / 1e3, E_peak_30s_kJ=E_peak / 1e3, dT_pack_no_cooling_K=E_peak / C_pack,
                  m_paraffin_kg=(E_peak / 220e3, E_peak / 180e3))

# 3. Cold start: drive waste heat (inverter + motor) routed to the battery (chiller bypass, radiator closed), no losses
dT_pre = 15.0 - (-20.0)                                     # -20 degC soak to the 15 degC lower end of the cell window
out["preheat"] = {c: dict(Q_drive_W=q["inv"] + q["mot"], minutes=C_pack * dT_pre / (q["inv"] + q["mot"]) / 60.0,
                          K_per_h=(q["inv"] + q["mot"]) / C_pack * 3600.0) for c, q in Q.items()}
out["preheat"]["dT_K"] = dT_pre

# 4. AC-110 viscosity at cold start vs the warm operating point (laminar dp scales with nu at fixed flow)
nu = {T: F.ac110(T)["nu"] * 1e6 for T in (-30, -20, -10, 0, 30, 40)}
out["viscosity_cSt"] = {str(T): round(v, 1) for T, v in nu.items()}
out["nu_ratio_m20_to_30"] = nu[-20] / nu[30]

# 5. Das 2026 metrics for our loop: auxiliary power as a share of drive power
out["energy_ratio_pct"] = {k: dict(integrated=100 * v["integrated"]["aux"] / (1e3 * dict(peak=100, cont=55, p150=150)[k.split("_")[0]]),
                                   separate=100 * v["separate"]["aux"] / (1e3 * dict(peak=100, cont=55, p150=150)[k.split("_")[0]]))
                           for k, v in SB.items()}

# 6. Das 2026 h ranges vs our laminar gap (Nu 8.235, 2 mm gap -> D_h 4 mm, AC-110 at 32 degC)
out["h_gap_W_m2K"] = 8.235 * F.ac110(32.0)["k"] / 4e-3

json.dump(out, open(os.path.join(ROOT, "results", "phase1", "total_design_deprecated", "review_checks.json"), "w"), indent=1)
for k, v in out.items():
    print(k, v)
