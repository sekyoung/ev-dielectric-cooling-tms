"""Separate-loop baseline on the component models vs the integrated loop.

Baseline = the same parts as the integrated loop (calc/phase2/total_design/loop_model.py), split into two AC-110 loops, no split valve, no boost:
  drive loop (10 L/min): pump P1 -> F2 -> inverter (jetc) -> motor spray (42 x 1.2 mm) -> V3 -> radiator (HYDAC OK-ELD 4.5,
      UA from component_models.radiator_ua, 384 W/K at 10 L/min) -> F1/tank -> pump.
      Spray ring of the separate design only: the smallest hole count of 1.2 mm that meets 13.8 kPa in every case (43 holes; the integrated loop keeps 42).  All drive heat to the radiator.  Steady state: inverter inlet = radiator
      outlet, closed form T_inv,in = T_amb + Q e / (C (1 - e)), e = exp(-UA/C).  10 L/min is both DOE component caps
      (App. A inverter, App. B motor) and the spray ring's 13.8 kPa point.
  battery loop (10 L/min): pump -> F2 -> battery (4 x 51 gaps) -> chiller (12 kW class, T_evap >= 0 C) -> F1/tank -> pump.
      Chiller outlet = battery inlet 30 C; the chiller must deliver the whole battery heat (capacity check), its
      evaporating temperature sets the COP (same model as loop_model).
Heat loads, inverter T_j, chiller, pumps, piping, small parts: identical calls to calc/phase2/total_design/loop_model.py.  Limits: inverter inlet
<= 65 C (our basis), motor outlet <= 100 C ([S12]), motor inlet <= 85 C, T_j <= 150 C, chiller capacity.
Parts/mass (difference basis): integrated = P1 + boost P2, V1, V3, V4, F1, F2, one tank (9.4 % expansion + 1 L, incl. the 2.9 L fast-charge stubs), 6 m + 1 m (boost
branch, ASSUMED) of hose; separate = 2 pumps, V3, 2 x V4, 2 x F1, 2 x F2, two tanks, 12 m of hose.  Unit masses and tank rule
from calc/phase1/total_design_deprecated/separate_baseline.py.  Common parts (radiator, chiller, fast-charge set) are not in the difference.
Writes results/phase2/total_design/separate_model.json.  Run: .venv/bin/python calc/phase2/total_design/separate_model.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702
import json
import math
import os
import warnings

import component_models as CM
import loop_model as L
import phase2_loop as P2
import small_parts as SP

ROOT = P2.ROOT
V = 10.0
CASES = {k: v for k, v in L.CASES.items()}


def drive(case, Ta, H, n_holes):
    c = CASES[case]
    inv = L.INV
    Qm = H["Q_mot"]
    T_ii = Ta + 20.0
    for _ in range(40):                                   # inverter heat and C depend weakly on temperature
        iv = inv.operate(c["P"], T_ii)
        Q = iv["Q"] + Qm
        C = P2.C(T_ii + 0.5 * Q / 300.0, V)[0]
        e = math.exp(-CM.radiator_ua(V) / C)
        T_new = Ta + Q * e / (C * (1 - e))
        if abs(T_new - T_ii) < 1e-4:
            break
        T_ii = T_new
    else:
        warnings.warn(f"separate_model.drive did not converge in 40 rounds ({case}, {Ta:.0f} C ambient)")
    T_io = T_ii + iv["Q"] / C
    T_mo = T_io + Qm / C
    rho = P2.C(T_io)[1]["rho"]
    dp_spray = L.spray_dp(rho, V, L.A_SPRAY * n_holes / L.N_HOLES)
    dp = (L.DP_CORE + P2.DP_INV_MAN + dp_spray + P2.DP_RAD + P2.piping(T_io, V)["dp"]
          + SP.dp_filter(V, T_ii)[0] + SP.dp_f1(V, T_ii) + SP.dp_kv(V, SP.KV_V3, T_mo))
    pump = L.PUMP.power(V, dp, "AC-110", T_ii)
    ok = dict(inv_in=T_ii <= L.T_INV_IN_MAX, motor_out=T_mo <= P2.T_MOT_MAX, motor_in=T_io <= L.T_MOT_IN_MAX, Tj=iv["Tj"] <= L.TJ_MAX,
              motor_dp=dp_spray <= P2.DP_DOE, p_relief=dp - SP.dp_f1(V, T_ii) <= SP.P_RELIEF, pump_speed=pump["feasible"])
    return dict(n_holes=n_holes, Q_rad=Q, Q_inv=iv["Q"], T_inv_in=T_ii, T_inv_out=T_io, T_mot_out=T_mo, Tj=iv["Tj"], dp=dp, dp_spray=dp_spray,
                pump=pump, W_pump=pump["P_el"], ok=ok, feasible=all(ok.values()))


def battery(case, Ta, H):
    Qb = H["Q_batt"]
    b = P2.battery(Qb, P2.T_BIN, v=V)
    T_bo = P2.T_BIN + b["dT_fluid"]
    ch = L.chiller(T_bo, V, Qb, Ta)
    dp = b["dp"] + ch["dp"] + P2.piping(P2.T_BIN + 5, V)["dp"] + SP.dp_filter(V, T_bo)[0] + SP.dp_f1(V, T_bo)
    pump = L.PUMP.power(V, dp, "AC-110", P2.T_BIN)
    ok = dict(chiller_cap=ch["ok"], p_relief=dp - SP.dp_f1(V, T_bo) <= SP.P_RELIEF, pump_speed=pump["feasible"])
    W_comp = ch["W_comp"]
    return dict(Q_ch=Qb, Q_ch_max=ch["Q_max"], T_evap=ch["T_evap"], COP=ch["COP"], W_comp=W_comp, T_bat_out=T_bo, dp=dp,
                pump=pump, W_pump=pump["P_el"], ok=ok, feasible=all(ok.values()))


# P2 boost-branch check valve: Circle Seal 200-series -4PP Al, 0.145 kg, Kv 5.71 m3/h.  P1 fast-charge isolation valve:
# Rheinmetall 2-Way Inline CSV 776.65.8 NO, 0.50 kg assumed, Kv 5.67 m3/h.
UNIT = {"pump": 1.5, "split valve V1": 0.5, "bypass valve V3": SP.M_V3, "relief V4": 0.2, "strainer F1": 0.2, "filter F2": SP.M_F2,
        "check valve P2": SP.M_CHK_P2, "isolation valve P1": SP.M_ISO_P1}
COUNT = {"integrated": {"pump": 2, "split valve V1": 1, "bypass valve V3": 1, "relief V4": 1, "strainer F1": 1, "filter F2": 1,
                        "check valve P2": 1, "isolation valve P1": 1},
         "separate": {"pump": 2, "split valve V1": 0, "bypass valve V3": 1, "relief V4": 2, "strainer F1": 2, "filter F2": 2,
                      "check valve P2": 0, "isolation valve P1": 0}}
HOSE_M = {"integrated": 7.0, "separate": 12.0}


def parts_mass():
    # battery manifold oil: D113 headers + gap chambers (selected row of batt_inlet_search.json) + D114 return collectors and
    # second row return headers (batt_return_collector.json); common to both layouts
    sel = next(r for r in json.load(open(projpaths.res("batt_inlet_search.json")))["evaluated"]
               if (r["layout"], r["N"], r["d"], r["shape"], r.get("r")) == ("chamber", 5, 2.0, "round", 1.5))
    V_GAPS = 204 * 0.429 * 0.126 * 2e-3 * 1e3 + sel["oil_L"] + sum(json.load(open(projpaths.res("batt_return_collector.json")))["oil_L"].values())
    vp = lambda m: math.pi / 4 * 0.016 ** 2 * m * 1e3
    inv = {"integrated": V_GAPS + 5.2 + vp(7.0) + 1.0 + 0.5 + 0.3,
           "separate drive": 5.2 + vp(6.0) + 1.0 + 0.3, "separate battery": V_GAPS + vp(6.0) + 0.5}
    # fast charge through the charger only: the battery-side FC stubs stay filled on board (32 mm lines 2.4 L) + inlet-filter housing 0.5 L (ASSUMED)
    V_FC = 2.4 + 0.5
    tank = {k: 0.094 * (v + (V_FC if k != "separate drive" else 0.0)) + 1.0 for k, v in inv.items()}
    tanks = {"integrated": [tank["integrated"]], "separate": [tank["separate drive"], tank["separate battery"]]}
    fluid = {"integrated": inv["integrated"] + 1.0, "separate": inv["separate drive"] + inv["separate battery"] + 2.0}
    rho = P2.C(40.0)[1]["rho"]
    out = {}
    for k in ("integrated", "separate"):
        m = sum(UNIT[p] * n for p, n in COUNT[k].items()) + sum(0.3 + 0.15 * t for t in tanks[k]) + 0.40 * HOSE_M[k]
        out[k] = dict(count=COUNT[k], tanks_L=tanks[k], hose_m=HOSE_M[k], parts_kg=m, fluid_L=fluid[k],
                      fluid_kg=fluid[k] * rho / 1e3, total_kg=m + fluid[k] * rho / 1e3,
                      n_parts=sum(COUNT[k].values()) + len(tanks[k]))
    # Sizing-point dp of the two added valves (100 kW / 40 C: P2 at 8 L/min, P1 at 10 L/min, at the loop's inverter inlet)
    T_si = json.load(open(os.path.join(ROOT, "results", "phase2", "total_design", "loop_model.json")))["best"]["peak_40"]["T_inv_in"]
    dp_chk_flow = SP.dp_kv(8.0, SP.KV_CHK_P2, T_si)
    dp_iso = SP.dp_kv(10.0, SP.KV_ISO_P1, T_si)
    out["added_valves"] = dict(
        check_valve_P2=dict(part="Circle Seal 200-series -4PP Al (1/2 in NPT)", mass_kg=SP.M_CHK_P2, Kv=SP.KV_CHK_P2,
                            dp_flow_8Lpm_Pa=dp_chk_flow, dp_crack_Pa=SP.DP_CRACK_P2,
                            dp_total_8Lpm_Pa=dp_chk_flow + SP.DP_CRACK_P2),
        isolation_valve_P1=dict(part="Rheinmetall 2-Way Inline CSV 776.65.8 NO", mass_kg=SP.M_ISO_P1, Kv=SP.KV_ISO_P1,
                                dp_10Lpm_Pa=dp_iso),
        delta_parts=out["separate"]["n_parts"] - out["integrated"]["n_parts"],
        delta_dry_kg=out["separate"]["parts_kg"] - out["integrated"]["parts_kg"],
        delta_wet_kg=out["separate"]["total_kg"] - out["integrated"]["total_kg"],
        note="If the separate battery loop also carries a matching fast-charge isolation valve (common to both), delta becomes 2 fewer parts, 3.04 kg dry, 4.65 kg wet.",
    )
    return out


if __name__ == "__main__":
    integ = json.load(open(os.path.join(ROOT, "results", "phase2", "total_design", "loop_model.json")))["best"]
    pts = [(c, Ta, L.heat_loads(c, P2.T_BIN, V)) for c in CASES for Ta in (25.0, 40.0)]
    n_holes = next(n for n in range(L.N_HOLES, 80) if all(drive(c, Ta, H, n)["ok"]["motor_dp"] for c, Ta, H in pts))
    print(f"separate drive spray ring: {n_holes} x 1.2 mm (integrated {L.N_HOLES})")
    out = dict(points={}, parts=parts_mass(), n_holes=n_holes)
    print("case           | integrated: aux W, comp W, pumps W, Tj, result | separate: aux W, comp W, pumps W, Tj, inv in, "
          "mot out, drive / battery")
    for case in CASES:
        for Ta in (25.0, 40.0):
            k = f"{case}_{int(Ta)}"
            H = L.heat_loads(case, P2.T_BIN, V)
            d, b = drive(case, Ta, H, n_holes), battery(case, Ta, H)
            I = integ[k]
            sep = dict(aux=b["W_comp"] + d["W_pump"] + b["W_pump"], W_comp=b["W_comp"], W_pumps=d["W_pump"] + b["W_pump"],
                       Tj=d["Tj"], drive=d, battery=b, feasible=d["feasible"] and b["feasible"])
            ii = dict(aux=I["W_aux"], W_comp=I["W_comp"], W_pumps=I["W_pump"] + I["W_boost"], Tj=I["Tj_inv"],
                      feasible=not I.get("relaxed"), short=max(0.0, I["Q_ch"] - I["Q_ch_max"]))
            out["points"][k] = dict(integrated=ii, separate=sep)
            fails = [n for n, v in {**d["ok"], **b["ok"]}.items() if not v]
            print(f"{k:14s} | {ii['aux']:5.0f} {ii['W_comp']:5.0f} {ii['W_pumps']:4.0f} {ii['Tj']:5.1f} "
                  f"{'ok' if ii['feasible'] else 'short %.2f' % (ii['short'] / 1e3):10s} | {sep['aux']:5.0f} {sep['W_comp']:5.0f} "
                  f"{sep['W_pumps']:4.0f} {d['Tj']:5.1f} {d['T_inv_in']:5.1f} {d['T_mot_out']:6.1f} "
                  f"{'ok' if not fails else 'FAILS ' + ','.join(fails)}  (Q_rad {d['Q_rad']/1e3:.2f}, Q_ch {b['Q_ch']/1e3:.2f}/{b['Q_ch_max']/1e3:.2f} kW, T_evap {b['T_evap'] if b['T_evap'] is None else round(b['T_evap'], 1)})")
    for k, v in out["parts"].items():
        if k == "added_valves":
            print(f"added valves: P2 check {v['check_valve_P2']['mass_kg']:.3f} kg ({v['check_valve_P2']['dp_total_8Lpm_Pa']/1e3:.2f} kPa incl. crack), "
                  f"P1 iso {v['isolation_valve_P1']['mass_kg']:.2f} kg ({v['isolation_valve_P1']['dp_10Lpm_Pa']/1e3:.2f} kPa) -> "
                  f"delta {v['delta_parts']} parts, {v['delta_dry_kg']:.2f} kg dry, {v['delta_wet_kg']:.2f} kg wet")
            continue
        print(f"{k:10s} parts {v['n_parts']} (+ common), balance-of-loop {v['parts_kg']:.1f} kg, tanks {', '.join(f'{t:.1f}' for t in v['tanks_L'])} L, "
              f"fluid {v['fluid_L']:.1f} L ({v['fluid_kg']:.1f} kg), total {v['total_kg']:.1f} kg")
    projpaths.dump(out, os.path.join(ROOT, "results", "phase2", "total_design", "separate_model.json"))
    print("-> results/phase2/total_design/separate_model.json")
