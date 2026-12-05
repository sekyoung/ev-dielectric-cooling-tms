"""Separate-loop baseline vs the integrated loop (brief Phase 2; D54, 2026-11-17).

Baseline = the same parts as the integrated loop (calc/phase1/total_design_deprecated/phase2_loop.py), split into two AC-110 loops, no split valve:
  drive loop  (10 L/min): pump -> inverter F-2 -> motor (oil spray) -> radiator (HYDAC OK-ELD 4.5, UA 300 W/K at its full 10 L/min, D66) -> pump.
              All drive heat goes to the radiator; the inverter inlet = radiator outlet (must be <= 65 C, DOE <= 85 C).
  battery loop (10 L/min): pump -> battery immersion (same 2 mm gaps) -> chiller -> pump; chiller takes all battery heat
              (the battery inlet target 30 C is too close to a 25-40 C ambient for a radiator; as in the i3, whose
              battery is cooled by refrigerant only).
Why AC-110 in both and not water-glycol in the drive loop: the F-2 inverter cools a ceramic-free package directly, which
needs a dielectric (Phase 1, D35).  The i3 itself (water-glycol drive loop, refrigerant-cooled battery) is the backup reference.
Same models and assumptions as phase2_loop.py (heat loads, UA, COP, pump eta 0.45, orifice motor spray, 30 kPa chiller,
5 kPa radiator, piping).  ASSUMED for the separate loops: 6 m pipe per loop (the integrated loop has 6 m in total, the drive
and battery loops each need a run to the front end) -> per loop 6 m; radiator fan 0.30 kW in both designs (HYDAC).
Part list and masses (D69 parts, re-run 11-29): pump Concentric 200 e-OP 1.5 kg (D62), filter HYDAC LF 30 0.82 kg and
bypass valve Rheinmetall 3-way switching valve (D70, 11-30; 0.5 kg ASSUMED, calc/phase1/small_parts/small_parts.py); ASSUMED: split valve 0.5 kg (no mass published), relief
cartridge 0.2 kg, suction strainer 0.2 kg, tank 0.3 kg + 0.15 kg per litre gross (gross = 9.4 % expansion of its loop's
inventory + 1 L reserve), 16 mm hose 0.40 kg/m. Radiator, chiller and the fast-charge set (Track 1: charging pump, 2 x NC V2, F3,
FC HX, coupling, 32 mm lines) are the same in both designs and are counted but not weighed in the difference.
Small-parts dp in both designs: filter F2 + suction strainer F1 per loop, bypass V3 through-port in the drive loop.
Fluid inventory from the geometry (battery gaps 22.1 L + headers 8.06 L, HYDAC cooler 5.2 L).
Cost: not estimated (no supplier prices); the part difference is listed instead.
Writes results/phase1/total_design_deprecated/separate_baseline.json.  Run: .venv/bin/python calc/phase1/total_design_deprecated/separate_baseline.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import math
import os
import phase2_loop as P
import small_parts as SP

ROOT = projpaths.ROOT
FAN = 300.0
out = dict(points={}, parts={}, mass={})


def drive(case, Ta):
    p = P.CASES[case]["P"]
    Qi, Qm = p * (1 / P.ETA_INV - 1), p * (1 - P.ETA_MOT)
    Q = Qi + Qm
    # steady state: T_rad,out = T_inv,in; iterate C on the mean temperature
    T_ii = Ta + 10
    for _ in range(30):
        Cd = P.C(T_ii + 0.5 * Q / 300)[0]
        eps = 1 - math.exp(-P.ua_rad(P.V) / Cd)
        T_mo = Ta + Q / (Cd * eps)
        T_ii = T_mo - Q / Cd
    T_io = T_ii + Qi / Cd
    rho = P.C(T_io)[1]["rho"]
    dp = (P.DP_INV_CORE + P.DP_INV_MAN + 0.5 * rho * (P.V * P.LPM / P.A_NOZ / P.CD_NOZ) ** 2 + P.DP_RAD + P.piping(T_io)["dp"]
          + SP.dp_filter(P.V, T_ii)[0] + SP.dp_f1(P.V, T_ii) + SP.dp_kv(P.V, SP.KV_V3, T_mo))
    Tj = 65.0 + (P.TJ_F2_65 - 65.0) * (p / 100e3) ** P.S_Q + P.DTJ_DTIN * (T_ii - 65.0)
    ok = T_ii <= 65.0 and T_mo <= P.T_MOT_MAX and Tj <= 150.0   # Tj: our design target (Phase 1)
    return dict(Q=Q, T_inv_in=T_ii, T_inv_out=T_io, T_mot_out=T_mo, Tj=Tj, dp=dp, W_pump=dp * P.V * P.LPM / P.ETA_PUMP, ok=ok)


def batt(case, Ta):
    Qb = P.CASES[case]["Qb"]
    b = P.battery(Qb, P.T_BIN)
    T_bo = P.T_BIN + b["dT_fluid"]
    dp = b["dp"] + P.DP_CH + P.piping(P.T_BIN + 5)["dp"] + SP.dp_filter(P.V, T_bo)[0] + SP.dp_f1(P.V, T_bo)
    return dict(Q_ch=Qb, W_comp=Qb / P.COP[Ta], dp=dp, W_pump=dp * P.V * P.LPM / P.ETA_PUMP, T_ch_out=P.T_BIN)


for case in P.CASES:
    for Ta in (25.0, 40.0):
        k = f"{case}_{int(Ta)}"
        I = P.best(case, Ta)[0]
        d, b = drive(case, Ta), batt(case, Ta)
        sep_aux = d["W_pump"] + b["W_pump"] + b["W_comp"] + FAN
        int_aux = I["W_pump"] + I["W_comp"] + FAN
        out["points"][k] = dict(
            integrated=dict(x=I["x"], Q_rad=I["Q_rad"], Q_ch=I["Q_ch"], W_comp=I["W_comp"], W_pump=I["W_pump"], Tj=I["Tj_inv"],
                            T_inv_in=I["T_inv_in"], T_mot_out=I["T_mot_out"], aux=int_aux),
            separate=dict(Q_rad=d["Q"], Q_ch=b["Q_ch"], W_comp=b["W_comp"], W_pump=d["W_pump"] + b["W_pump"], Tj=d["Tj"],
                          T_inv_in=d["T_inv_in"], T_mot_out=d["T_mot_out"], drive_ok=d["ok"], aux=sep_aux,
                          dp_drive=d["dp"], dp_batt=b["dp"]))
        print(f"{k:8s} integrated: Q_ch {I['Q_ch'] / 1e3:4.2f} kW  comp {I['W_comp']:5.0f} W  pump {I['W_pump']:4.1f} W  "
              f"Tj {I['Tj_inv']:5.1f}  aux {int_aux:5.0f} W | separate: Q_ch {b['Q_ch'] / 1e3:4.2f}  comp {b['W_comp']:5.0f}  "
              f"pumps {d['W_pump'] + b['W_pump']:4.1f}  inv in {d['T_inv_in']:5.1f}  mot out {d['T_mot_out']:5.1f}  Tj {d['Tj']:5.1f}"
              f"  {'ok' if d['ok'] else 'LIMIT'}  aux {sep_aux:5.0f} W")

# parts and masses (D69, re-run 11-29; see docstring for sources)
V_GAPS = 204 * 0.429 * 0.126 * 2e-3 * 1e3 + P.SB2["chosen"]["header_L"]   # BYD SB 2.0 4x51 gaps + headers
V_PIPE = math.pi / 4 * 0.016 ** 2 * 6.0 * 1e3
INV = {"integrated": V_GAPS + 5.2 + V_PIPE + 1.0 + 0.5 + 0.3,             # gaps, cooler, pipe, motor, chiller, inverter
       "separate drive": 5.2 + V_PIPE + 1.0 + 0.3, "separate battery": V_GAPS + V_PIPE + 0.5}
TANK = {k: 0.094 * v + 1.0 for k, v in INV.items()}                        # gross L
TANK["integrated"] = max(TANK["integrated"], 6.0)                           # 6 L tank (D69; 5 -> 6 L incl. the FC Track 1 volume, user 11-30 T1)
M_TANK = lambda L: 0.3 + 0.15 * L
UNIT = {"pump": 1.5, "split valve V1": 0.5, "bypass valve V3": SP.M_V3, "relief V4": 0.2, "strainer F1": 0.2,
        "filter F2": SP.M_F2}
COUNT = {"integrated": {"pump": 1, "split valve V1": 1, "bypass valve V3": 1, "relief V4": 1, "strainer F1": 1, "filter F2": 1},
         "separate": {"pump": 2, "split valve V1": 0, "bypass valve V3": 1, "relief V4": 2, "strainer F1": 2, "filter F2": 2}}
TANKS = {"integrated": [TANK["integrated"]], "separate": [TANK["separate drive"], TANK["separate battery"]]}
HOSE_M = {"integrated": 6.0, "separate": 12.0}
SENSORS = {"integrated": 7, "separate": 8}       # 6 NTC + 1 p / (3 NTC + 1 p) x 2
COMMON = ["radiator", "chiller", "charging pump", "V2 x 2 (NC)", "strainer F3", "FC HX", "coupling"]   # FC Track 1 (D71/D73: no V5)
FLUID = {"integrated": INV["integrated"] + 1.0, "separate": INV["separate drive"] + INV["separate battery"] + 2 * 1.0}
RHO = P.C(40.0)[1]["rho"]
for k in ("integrated", "separate"):
    m_parts = sum(UNIT[p] * n for p, n in COUNT[k].items()) + sum(M_TANK(L) for L in TANKS[k]) + 0.40 * HOSE_M[k]
    n_parts = sum(COUNT[k].values()) + len(TANKS[k]) + len(COMMON)
    out["parts"][k] = dict(COUNT[k], tanks=len(TANKS[k]), tank_L=TANKS[k], hose_m=HOSE_M[k], sensors=SENSORS[k],
                           common=COMMON, total=n_parts)
    out["mass"][k] = dict(parts=m_parts, fluid_L=FLUID[k], fluid_kg=FLUID[k] * RHO / 1e3, total_diff_basis=m_parts + FLUID[k] * RHO / 1e3)
    print(f"{k:10s} parts {n_parts} (+{SENSORS[k]} sensors; {len(COMMON)} common)  balance-of-loop mass {m_parts:.1f} kg  "
          f"tanks {', '.join(f'{L:.1f}' for L in TANKS[k])} L  fluid {FLUID[k]:.1f} L ({FLUID[k] * RHO / 1e3:.1f} kg)  "
          f"total {m_parts + FLUID[k] * RHO / 1e3:.1f} kg")
out["V_gaps"], out["V_pipe"] = V_GAPS, V_PIPE
json.dump(out, open(os.path.join(ROOT, "results", "phase1", "total_design_deprecated", "separate_baseline.json"), "w"), indent=1)
