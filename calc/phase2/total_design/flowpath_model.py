"""Series / parallel / mixed flow paths on the same component models (brief Phase 2 item 3; user 12-02).

Every layout uses the parts, heat loads, hydraulics, constraints and objective of loop_model.py (component models of
component_models.py, D92/D93), so only the flow path differs.  Layouts (AC-110 throughout, battery inlet held at 30 C):
  M0 mixed (current design, D80/D81): P1 -> F2 -> inverter -> split V1: x to the motor branch (+ boost P2 from the battery
     outlet) -> radiator -> merge; 1 - x -> chiller -> merge -> battery -> tank -> P1.  = loop_model.best().
  S  series: P1 -> chiller -> battery -> inverter -> motor -> radiator -> tank -> P1, one flow V (DOE cap 10 L/min, turbo 20).
  P  parallel: P1 -> chiller -> three parallel branches (battery V_bat, inverter V_inv = DOE cap, motor V_mot) -> merge ->
     radiator -> tank -> P1.  One supply temperature (30 C) for all three; total flow through radiator and chiller.
  M1 mixed, radiator returning to the pump suction (the open "radiator return point" question of the total design):
     P1 -> F2 -> inverter -> split V1: x -> motor branch (+ boost P2 from the suction header) -> radiator -> suction header;
     1 - x -> chiller -> battery -> suction header.  The battery sees only chiller outlet oil (no mixing penalty); the
     inverter sees the mixed header.
Search: the free flows (x, V_b; V_bat, V_mot) on grids, objective least auxiliary power (compressor + pumps), constraints as
loop_model (inverter inlet <= 65 C, motor inlet <= 85 C, outlet <= 100 C, spray <= 13.8 kPa, 8 <= motor flow <= cap, chiller
capacity at T_evap >= 0 C, battery inlet <= 30 C, pump outlet <= 170 kPa relief).  A pump above 3500 rpm (Concentric 200 base
variant) is reported, not imposed, as in loop_model.  Uniformity metric: battery coolant rise (inlet -> outlet).
Run: .venv/bin/python calc/phase2/total_design/flowpath_model.py -> results/phase2/total_design/flowpath_model.json
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import math
import os

import component_models as CM
import loop_model as L
import phase2_loop as P2
import small_parts as SP

ROOT = projpaths.ROOT
LPM = P2.LPM
T_B = P2.T_BIN                       # 30 C battery inlet
DT_BAT_MAX = float(os.environ.get("DT_BAT_MAX", 10.0))   # K, battery coolant rise limit (ASSUMED uniformity criterion: outlet <= 40 C; M0 reaches 9.4 K)


def C(T, v):
    return P2.C(T, v)[0]


def chill(T_in, v, Q, T_amb):
    ch = L.chiller(T_in, max(v, 1e-3), Q, T_amb)
    return ch, (Q / ch["COP"] if Q > 0 else 0.0)


def spray_dp(T, vm):
    return 0.5 * P2.C(T)[1]["rho"] * (vm * LPM / L.A_SPRAY / P2.CD_NOZ) ** 2


def finish(lab, case, T_amb, H, Tj, temps, flows, Q_ch, ch, W_comp, dp_main, dp_boost, v_main, v_boost, extra_ok, dp_f1=0.0):
    pump = L.PUMP.power(v_main, dp_main, "AC-110", T_B)
    boost = L.PUMP.power(v_boost, dp_boost, "AC-110", T_B) if v_boost > 0 else dict(n=0.0, P_el=0.0, feasible=True)
    ok = dict(chiller_cap=ch["ok"], inv_in=temps["T_inv_in"] <= 65.0, motor_in=temps["T_mot_in"] <= 85.0,
              motor_out=temps["T_mot_out"] <= P2.T_MOT_MAX, bat_in=temps["T_bat_in"] <= T_B + 0.05,
              bat_out=temps["T_bat_out"] <= T_B + DT_BAT_MAX,
              p_relief=dp_main - dp_f1 <= SP.P_RELIEF + 1e-6, tj=Tj <= L.TJ_MAX, **extra_ok)
    return dict(layout=lab, case=case, T_amb=T_amb, Q_tot=H["Q_inv"] + H["Q_mot"] + H["Q_batt"], Tj=Tj, **temps, **flows,
                dT_battery=temps["T_bat_out"] - temps["T_bat_in"], Q_ch=Q_ch, Q_ch_max=ch["Q_max"], T_evap=ch["T_evap"],
                W_comp=W_comp, W_pumps=pump["P_el"] + boost["P_el"], W_aux=W_comp + pump["P_el"] + boost["P_el"],
                dp_main=dp_main, dp_boost=dp_boost, n_pump=pump["n"], n_boost=boost["n"],
                pump_speed_ok=bool(pump["n"] <= 3500 and boost["n"] <= 3500), ok=ok, feasible=all(ok.values()))


def series(case, T_amb, H):
    c = L.CASES[case]
    v = c.get("V", P2.V)
    inv = L.INV[c.get("inv", "mod_jetc_q3.33_c24")]
    bat = P2.battery(H["Q_batt"], T_B, v=v)
    T_bo = T_B + bat["dT_fluid"]
    T_io = T_bo + H["Q_inv"] / C(T_bo, v)
    T_mo = T_io + H["Q_mot"] / C(T_io, v)
    Cm = C(T_io, v)
    T_ro = T_amb + (T_mo - T_amb) * math.exp(-CM.radiator_ua(v) / Cm)
    Q_ch = max(0.0, C(T_ro, v) * (T_ro - T_B))
    ch, W = chill(T_ro, v, Q_ch, T_amb)
    T_bi = T_B if Q_ch > 0 else T_ro
    dp_m = spray_dp(T_io, v)
    dp_f1 = SP.dp_f1(v, T_B)
    dp = (bat["dp"] + L.DP_CORE[c.get("inv", "mod_jetc_q3.33_c24")] + P2.DP_INV_MAN * (v / P2.V) ** 2 + P2.piping(T_io, v)["dp"]
          + dp_m + P2.DP_RAD * v / P2.V + SP.dp_kv(v, SP.KV_V3, T_mo) + ch["dp"] + SP.dp_filter(v, T_B)[0] + dp_f1
          + SP.dp_kv(v, SP.KV_ISO_P1, T_B))                            # P1 isolation valve, as loop_model (D107)
    Tj = inv.operate(c["P"], T_bo)["Tj"]
    return finish("S", case, T_amb, H, Tj, dict(T_bat_in=T_bi, T_bat_out=T_bo, T_inv_in=T_bo, T_mot_in=T_io, T_mot_out=T_mo,
                                                 T_rad_out=T_ro), dict(V_inv=v, V_mot=v, V_bat=v, V_total=v),
                  Q_ch, ch, W, dp, 0.0, v, 0.0, dict(motor_dp=dp_m <= P2.DP_DOE, motor_flow_min=v >= min(L.V_MOT_MIN, v)), dp_f1=dp_f1)


def parallel(case, T_amb, H, v_bat, v_mot):
    c = L.CASES[case]
    v_inv = c.get("V", P2.V)
    inv = L.INV[c.get("inv", "mod_jetc_q3.33_c24")]
    vt = v_bat + v_inv + v_mot
    bat = P2.battery(H["Q_batt"], T_B, v=v_bat)
    T_bo = T_B + bat["dT_fluid"]
    T_io = T_B + H["Q_inv"] / C(T_B, v_inv)
    T_mo = T_B + H["Q_mot"] / C(T_B, v_mot)
    T_mix = (v_bat * T_bo + v_inv * T_io + v_mot * T_mo) / vt
    Cr = C(T_mix, vt)
    T_ro = T_amb + (T_mix - T_amb) * math.exp(-CM.radiator_ua(vt) / Cr)
    Q_ch = max(0.0, C(T_ro, vt) * (T_ro - T_B))
    ch, W = chill(T_ro, vt, Q_ch, T_amb)
    dp_m = spray_dp(T_B, v_mot)
    dp_inv = L.DP_CORE[c.get("inv", "mod_jetc_q3.33_c24")] + P2.DP_INV_MAN * (v_inv / P2.V) ** 2
    dp_branch = max(bat["dp"], dp_inv, dp_m)              # the others get balancing valves
    dp_f1 = SP.dp_f1(vt, T_B)
    dp = (ch["dp"] + dp_branch + P2.DP_RAD * vt / P2.V + SP.dp_kv(vt, SP.KV_V3, T_mix) + P2.piping(T_mix, vt)["dp"]
          + SP.dp_filter(vt, T_B)[0] + dp_f1 + SP.dp_kv(vt, SP.KV_ISO_P1, T_B))
    Tj = inv.operate(c["P"], T_B)["Tj"]
    return finish("P", case, T_amb, H, Tj, dict(T_bat_in=T_B if Q_ch > 0 else T_ro, T_bat_out=T_bo, T_inv_in=T_B, T_mot_in=T_B,
                                                 T_mot_out=T_mo, T_rad_out=T_ro),
                  dict(V_inv=v_inv, V_mot=v_mot, V_bat=v_bat, V_total=vt), Q_ch, ch, W, dp, 0.0, vt, 0.0,
                  dict(motor_dp=dp_m <= P2.DP_DOE, motor_flow_min=v_mot >= L.V_MOT_MIN - 1e-9, motor_flow=v_mot <= v_inv + 1e-9), dp_f1=dp_f1)


def mixed_return(case, T_amb, H, x, vb):
    c = L.CASES[case]
    v = c.get("V", P2.V)
    inv = L.INV[c.get("inv", "mod_jetc_q3.33_c24")]
    vm, vc = x * v + vb, (1 - x) * v
    T_h = T_B + 10.0
    for _ in range(60):
        T_io = T_h + H["Q_inv"] / C(T_h, v)
        T_mi = (x * v * T_io + vb * T_h) / vm
        Cm = C(T_mi, vm)
        T_mo = T_mi + H["Q_mot"] / Cm
        T_ro = T_amb + (T_mo - T_amb) * math.exp(-CM.radiator_ua(vm) / Cm)
        bat = P2.battery(H["Q_batt"], T_B, v=vc)
        T_bo = T_B + bat["dT_fluid"]
        T_new = (vm * T_ro + vc * T_bo) / (vm + vc)
        if abs(T_new - T_h) < 1e-4:
            break
        T_h = 0.5 * (T_h + T_new)
    Q_ch = max(0.0, C(T_io, vc) * (T_io - T_B))
    ch, W = chill(T_io, vc, Q_ch, T_amb)
    dp_m = spray_dp(T_mi, vm)
    dp_mb = dp_m + P2.DP_RAD * vm / P2.V + SP.dp_kv(vm, SP.KV_V3, T_mo)
    dp_cb = ch["dp"] + bat["dp"] + SP.dp_kv(vc, SP.KV_V1, T_io)
    dp_inv = L.DP_CORE[c.get("inv", "mod_jetc_q3.33_c24")] + P2.DP_INV_MAN * (v / P2.V) ** 2
    pip = P2.piping(T_io, v + vb)["dp"]
    dp_f1 = SP.dp_f1(v + vb, T_h)
    dp = (dp_inv + SP.dp_filter(v, T_h)[0] + dp_f1 + pip + SP.dp_kv(v, SP.KV_ISO_P1, T_h)
          + max(dp_mb + SP.dp_kv(x * v, SP.KV_V1, T_io), dp_cb))
    dp_boost = dp_f1 + pip + dp_mb + SP.dp_check_p2(vb, T_h)
    Tj = inv.operate(c["P"], T_h)["Tj"]
    return finish("M1", case, T_amb, H, Tj, dict(T_bat_in=T_B if Q_ch > 0 else T_io, T_bat_out=T_bo, T_inv_in=T_h, T_mot_in=T_mi,
                                                  T_mot_out=T_mo, T_rad_out=T_ro),
                  dict(V_inv=v, V_mot=vm, V_bat=vc, V_total=v + vb, x=x, V_boost=vb), Q_ch, ch, W, dp, dp_boost, v, vb,
                  dict(motor_dp=dp_m <= P2.DP_DOE, motor_flow_min=vm >= min(L.V_MOT_MIN, v) - 1e-9, motor_flow=vm <= v + 1e-9,
                       battery_flow=vc > 0.5), dp_f1=dp_f1)


def pick(rows):
    """Least aux power among feasible rows; else relax the chiller capacity, then the pump relief (reported, flagged)."""
    feas = [r for r in rows if r["feasible"]]
    if feas:
        return min(feas, key=lambda r: r["W_aux"])
    rel = [r for r in rows if all(v for k, v in r["ok"].items() if k != "chiller_cap")]
    if rel:
        return dict(min(rel, key=lambda r: r["Q_ch"] - r["Q_ch_max"]), relaxed="chiller_cap")
    rel = [r for r in rows if all(v for k, v in r["ok"].items() if k != "p_relief")]
    return dict(min(rel, key=lambda r: r["W_aux"]), relaxed="p_relief") if rel else None


def main():
    out = {}
    for case in ("cont", "peak", "p150"):
        v = L.CASES[case].get("V", P2.V)
        H = L.heat_loads(case, T_B, v)
        for Ta in (25.0, 40.0):
            k = f"{case}_{int(Ta)}"
            m0 = L.best(case, Ta)[0]
            r = dict(M0=dict(layout="M0", W_aux=m0["W_aux"], W_comp=m0["W_comp"], W_pumps=m0["W_pump"] + m0["W_boost"], Tj=m0["Tj_inv"],
                             T_mot_out=m0["T_mot_out"], T_inv_in=m0["T_inv_in"], dT_battery=m0["T_inv_in"] - m0["T_bat_in"],
                             V_bat=m0["V_battery"], V_total=m0["V_battery"], Q_ch=m0["Q_ch"], Q_ch_max=m0["Q_ch_max"],
                             dp_main=m0["dp"]["total"], n_pump=m0["pump"]["n"],
                             feasible=m0["feasible"] and m0["T_inv_in"] - m0["T_bat_in"] <= DT_BAT_MAX,   # same rise limit as S, P, M1
                             pump_speed_ok=m0["pump_speed"]))
            r["S"] = series(case, Ta, H)
            vm_grid = [8.0, 9.0, 10.0] if v <= 10 else [8.0, 10.0, 12.0, 15.0, 20.0]
            r["P"] = pick([parallel(case, Ta, H, vb_, vm_) for vb_ in [4.0, 6.0, 8.0, 10.0, 12.0, 15.0, 18.0] for vm_ in vm_grid])
            r["M1"] = pick([mixed_return(case, Ta, H, x / 20, vb / 2) for x in range(0, 20) for vb in range(0, int(2 * v) + 1)
                            if x * v / 20 + vb / 2 >= min(L.V_MOT_MIN, v) - 1e-9 and x * v / 20 + vb / 2 <= v + 1e-9])
            out[k] = r
            print(f"{k:9s} " + " | ".join(
                f"{lab}: " + ("none" if s is None else
                              f"{'ok' if s['feasible'] else ('SHORT %.2f' % ((s['Q_ch'] - s['Q_ch_max']) / 1e3) if s.get('relaxed') == 'chiller_cap' else ('OVER RELIEF' if s.get('relaxed') == 'p_relief' else 'FAIL'))}"
                              f" aux {s['W_aux']:.0f} W (pumps {s['W_pumps']:.0f}) Tj {s['Tj']:.0f} mot {s['T_mot_out']:.0f} dTbat {s['dT_battery']:.1f}"
                              f" V {s['V_total']:.0f} dp {s['dp_main']/1e3:.0f} kPa {s['n_pump']:.0f} rpm")
                for lab, s in r.items()))
            for lab, s in r.items():
                if s and not s["feasible"] and "ok" in s:
                    print(f"          {lab} fails: " + ", ".join(kk for kk, vv in s["ok"].items() if not vv))
    name = "flowpath_model.json" if DT_BAT_MAX == 10.0 else f"flowpath_model_dT{DT_BAT_MAX:.0f}.json"
    projpaths.dump(dict(dT_bat_max=DT_BAT_MAX, cases=out), os.path.join(ROOT, "results", "phase2", "total_design", name))
    print("-> results/phase2/total_design/" + name)


if __name__ == "__main__":
    main()
