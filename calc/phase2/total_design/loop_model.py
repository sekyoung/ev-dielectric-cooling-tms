"""Integrated AC-110 loop on the component models.

Hydraulics and constraints come from calc/phase1/total_design_deprecated/phase2_loop.py (imported as P2: V, T_BIN, C, battery,
piping, DP_*, CD_NOZ, T_MOT_MAX, INV_RUNS); every component value is computed at the operating point by
calc/phase2/component_remodel/component_models.py:
  motor     Motor("conservative") (BW map loss x 1.344) at the motor speed of each case; P_ac = inverter AC output = motor
            electrical input, P_mech solved from P_ac = P_mech + loss.  A variant motor (the pessimistic set) keeps the
            default shaft power: P_ac and the battery heat basis grow by its extra loss (case_of).
  inverter  Inverter(f_sw 10 kHz): SiC switch losses + T_j from the jetc CFD scaling, solved with R_ds(T_j).
  battery   Pack().heat(P_dc) (BYD Blade 2.0, Batemo energy-balance heat), P_dc = P_ac + Q_inv, cell at T_bat,in + 2 K.
  chiller   Chiller() (12 kW glycol class): the duty must fit the plate model capacity at the minimum evaporating
            temperature 0 C [S11]; the evaporating temperature that delivers it sets COP = eta_II T_e/(T_c - T_e)
            with T_c = T_amb + 15 K; AC-110 dp from the plate model.
  pump      concentric200(): speed and electrical power at (V, dp_tot); P1 and a running P2 must stay inside the datasheet
            range 250-3500 rpm (constraint `pump_speed`).
Motor speed: BorgWarner eGearDrive 31-03 single-speed ratio 9.07 (catalogue range 6.54-9.07, the reducer family sold
  with HVH motors; listing on DirectIndustry, not checked against a BorgWarner datasheet) and a 0.355 m dynamic tyre radius
  (Hyundai Ioniq 5 RWD, 235/55R19 / 255/45R20, nominal radius 0.369-0.370 m x ~0.96; estimate) -> 67.8 rpm per km/h,
  147 km/h at 10 000 rpm.  Case speeds ASSUMED: 55 kW at 90 km/h, 100 and 150 kW at 120 km/h.
Objective: split x and motor-branch boost flow V_b that minimise auxiliary power (compressor + both pumps).
Writes results/phase2/total_design/loop_model.json.  Run: .venv/bin/python calc/phase2/total_design/loop_model.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702
import json
import math
import os

import component_models as CM
import phase2_loop as P2
import small_parts as SP

ROOT = P2.ROOT
LPM = P2.LPM
GEAR, R_TYRE = 9.07, 0.355
T_EVAP_MIN, T_CELL_OFS = 0.0, 2.0             # C, minimum evaporating temperature [S11]; K, cell above battery inlet
V_MOT_MIN = float(os.environ.get("V_MOT_MIN", 8.0))   # HVH250 rating condition >= 8 L/min ([O20]); 0 = off
F_SW = 10e3
T_INV_IN_MAX, T_MOT_IN_MAX = 65.0, 85.0   # deg C, inverter and motor coolant inlet limits
TJ_MAX = 150.0   # deg C, inverter junction design target (steps.md assumptions: design <= 150, absolute 175 for SiC)


def rpm(v_kmh):
    return v_kmh / 3.6 / R_TYRE * 60 / (2 * math.pi) * GEAR


# P_heat_basis is the power that sets the battery heat (p150: the 55 kW continuous basis, the 150 kW is a 30 s pulse)
CASES = {"cont": dict(P=55e3, v_kmh=90, P_heat_basis=55e3), "peak": dict(P=100e3, v_kmh=120, P_heat_basis=100e3),
         "p150": dict(P=150e3, v_kmh=120, P_heat_basis=55e3)}

MOT, PACK, PUMP = CM.Motor("conservative"), CM.Pack(), CM.concentric200()
MOT0 = MOT   # default motor; a variant MOT (pessimistic set) is run at MOT0's shaft power, see case_of
CH = CM.Chiller(77, 1.0e-3)   # 1.0 mm gap (DOE 1 mm rule); 77 plates = capacity of the 12 kW 0.6 mm pack at the sizing point (open_items_model.py)
INV_RUN = "mod_jetc_q3.33_c24"
INV = CM.Inverter(f_sw=F_SW, run=INV_RUN)
DP_CORE = P2.INV_RUNS[INV_RUN]["dp_kPa"] * 1e3


def case_of(case):
    """A case is a key of CASES or, for a what-if, a dict with the same fields.  With a variant motor (MOT is not MOT0) the
    case keeps the default motor's shaft power: P_ac (and the battery heat basis, in proportion) grows by the extra loss."""
    c = case if isinstance(case, dict) else CASES[case]
    if MOT is MOT0:
        return c
    n = rpm(c["v_kmh"])
    Pm = motor(c["P"], n, MOT0)["P_mech"]
    P = Pm + float(MOT.loss(Pm / (n * CM.RPM), n))
    return dict(c, P=P, P_heat_basis=c["P_heat_basis"] * P / c["P"], P_ac_default=c["P"])


def motor(P_ac, n, m=None):
    m = m or MOT
    Pm = 0.95 * P_ac
    for _ in range(30):
        Pm = P_ac - float(m.loss(Pm / (n * CM.RPM), n))
    r = m.at_power(Pm, n)
    return dict(r, P_mech=Pm, n=n, Q=P_ac - Pm)


def heat_loads(case, t_bin, v, vbat=None):
    c = case_of(case)
    mot = motor(c["P"], rpm(c["v_kmh"]))
    vb = v if vbat is None else vbat
    T_ii = t_bin + 5.0
    for _ in range(5):
        iv = INV.operate(c["P"], T_ii)
        Pb = c["P_heat_basis"] + INV.losses(c["P_heat_basis"], 650.0, iv["Tj"])["Q"]
        Qb = PACK.heat(Pb, T=t_bin + T_CELL_OFS)["Q"]
        T_ii = t_bin + Qb / P2.C(t_bin + 5, vb)[0]
    return dict(mot=mot, inv=iv, Q_mot=mot["Q"], Q_inv=iv["Q"], Q_batt=Qb, P_dc=Pb)


def chiller(T_in, v_b, Q_req, T_amb):
    """Evaporating temperature that delivers Q_req (bisection), capacity at T_EVAP_MIN, COP and dp."""
    cap = CH.run("AC-110", T_in, v_b, T_EVAP_MIN)
    if Q_req <= 0:
        return dict(Q_max=cap["Q"], T_evap=None, COP=None, W_comp=0.0, dp=CH.run("AC-110", T_in, v_b, T_in, T_mean=T_in)["dp"], ok=True)
    if Q_req > cap["Q"]:
        COP = CH.cop(T_amb, T_EVAP_MIN)
        return dict(Q_max=cap["Q"], T_evap=T_EVAP_MIN, COP=COP, W_comp=Q_req / COP, dp=cap["dp"], ok=False)
    lo, hi = T_EVAP_MIN, T_in - 0.01
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if CH.run("AC-110", T_in, v_b, mid)["Q"] > Q_req else (lo, mid)
    r = CH.run("AC-110", T_in, v_b, lo)
    COP = CH.cop(T_amb, lo)
    return dict(Q_max=cap["Q"], T_evap=lo, COP=COP, W_comp=Q_req / COP, dp=r["dp"], ok=True)


# Motor-branch boost: a second Concentric 200 e-OP draws battery-outlet oil (suction header, after strainer F1) and feeds it
# into the motor branch beside the inverter, so the motor flow x V + V_b is not limited by the inverter's flow.
# DOE EDTT 2024 / EETT 2017 App. A (inverter) and App. B (motor) BOTH cap coolant flow at 10 L/min, 2 psi and 85 C inlet per
# component; battery, chiller, radiator and the loop total are not capped.  Spray ring 42 holes of 1.2 mm [S15] gives 13.8 kPa
# at 10 L/min (AC-110 ~50 C, Cd 0.6); holes stay > 1 mm.
N_HOLES = 42
A_SPRAY = N_HOLES * math.pi * 0.0012 ** 2 / 4


def spray_dp(rho, V_lpm, A=None):
    """Spray-ring orifice drop [Pa] at V_lpm [L/min] through area A (default: the ring, A_SPRAY at call time), Cd = P2.CD_NOZ."""
    return 0.5 * rho * (V_lpm * LPM / (A_SPRAY if A is None else A) / P2.CD_NOZ) ** 2


def loop(case, x, T_amb, vb=0.0, t_bin=P2.T_BIN, H=None, dT_rad_air=0.0, v_mot_min=None):
    c = case_of(case)
    v = P2.V                                             # inverter flow (DOE cap 10 L/min)
    vm_min = V_MOT_MIN if v_mot_min is None else v_mot_min
    vbat = v + vb
    vm, vc = x * v + vb, (1 - x) * v
    H = H or heat_loads(case, t_bin, v, vbat=vbat)
    Qm, Qb = H["Q_mot"], H["Q_batt"]
    bat = P2.battery(Qb, t_bin, v=vbat)
    T_ii = t_bin + bat["dT_fluid"]                       # battery outlet = inverter inlet = boost suction
    iv = INV.operate(c["P"], T_ii)
    Qi, Tj = iv["Q"], iv["Tj"]
    T_io = T_ii + Qi / P2.C(T_ii, v)[0]
    T_mi = (x * v * T_io + vb * T_ii) / vm
    Cm = P2.C(T_mi, vm)[0]
    T_mo = T_mi + Qm / Cm
    ua = CM.radiator_ua(vm)
    T_ra = T_amb + dT_rad_air                             # radiator air inlet (clean ambient by default; > T_amb if preheated by condenser)
    T_ro = T_ra + (T_mo - T_ra) * math.exp(-ua / Cm)
    Q_rad = Cm * (T_mo - T_ro)
    Cc = P2.C(T_io, vc)[0] if vc > 0 else 0.0
    T_co = (vbat * t_bin - vm * T_ro) / vc if vc > 0 else T_io
    Q_ch, T_mix = Cc * (T_io - T_co), t_bin
    if Q_ch <= 0:
        Q_ch, T_co, T_mix = 0.0, T_io, (vm * T_ro + vc * T_io) / vbat
    ch = chiller(T_io, max(vc, 1e-3), Q_ch, T_amb)
    W_comp = ch["W_comp"]
    dp_inv = DP_CORE + P2.DP_INV_MAN * (v / P2.V) ** 2
    pip = P2.piping(T_io, vbat)                          # whole 6 m at the battery flow (conservative)
    dp_mot = spray_dp(P2.C(T_mi)[1]["rho"], vm)
    dp_m = dp_mot + P2.DP_RAD * vm / P2.V + SP.dp_kv(vm, SP.KV_V3, T_mo)
    dp_b1 = dp_m + SP.dp_kv(x * v, SP.KV_V1, T_io)
    dp_b2 = ch["dp"] + SP.dp_kv(vc, SP.KV_V1, T_io)
    dp_f2, dp_f1 = SP.dp_filter(v, T_ii)[0], SP.dp_f1(vbat, T_ii)
    dp_iso, dp_chk = SP.dp_kv(v, SP.KV_ISO_P1, T_ii), SP.dp_check_p2(vb, T_ii)
    dp_p1_branch = max(dp_b1, dp_b2) if x > 0 else dp_b2     # x = 0: V1 closes the motor port, P1 sees only the chiller path
    dp_tot = bat["dp"] + dp_inv + pip["dp"] + dp_f2 + dp_f1 + dp_iso + dp_p1_branch
    dp_boost = dp_f1 + bat["dp"] + pip["dp"] + dp_m + dp_chk
    pump = PUMP.power(v, dp_tot, "AC-110", t_bin)
    pump_suction = PUMP.power(v, dp_tot, "AC-110", T_ii)
    boost = PUMP.power(vb, dp_boost, "AC-110", t_bin) if vb > 0 else dict(n=0.0, P_el=0.0, feasible=True, eta_vol=None)
    ok = dict(chiller_cap=ch["ok"], motor_out=T_mo <= P2.T_MOT_MAX, motor_in=T_mi <= T_MOT_IN_MAX, inv_in=T_ii <= T_INV_IN_MAX,
              bat_in=T_mix <= t_bin + 0.05, motor_dp=dp_mot <= P2.DP_DOE, motor_flow=vm <= v + 1e-9,
              motor_flow_min=vm >= min(vm_min, v) - 1e-9,
              p_relief=dp_tot - dp_f1 <= SP.P_RELIEF, tj=Tj <= TJ_MAX,
              pump_speed=pump["feasible"] and boost["feasible"])
    Qtot = Qi + Qm + Qb
    W_aux = W_comp + pump["P_el"] + boost["P_el"]
    return dict(case=case, x=x, V_boost=vb, T_amb=T_amb, V_lpm=v, V_motor=vm, V_chiller=vc, V_battery=vbat,
                n_motor=H["mot"]["n"], eta_mot=H["mot"]["eta"],
                motor_in_map=H["mot"]["in_map"], motor_within_peak=H["mot"]["within_peak"],
                eta_inv=iv["eta"], Tj_inv=Tj,
                Q_inv=Qi, Q_mot=Qm, Q_batt=Qb, Q_tot=Qtot, T_bat_in=T_mix, T_inv_in=T_ii, T_inv_out=T_io, T_mot_in=T_mi,
                T_mot_out=T_mo, T_rad_out=T_ro, T_ch_out=T_co, Q_rad=Q_rad, Q_ch=Q_ch, Q_ch_max=ch["Q_max"],
                T_evap=ch["T_evap"], COP=ch["COP"], W_comp=W_comp, W_aux=W_aux, balance_err=(Q_rad + Q_ch - Qtot) / Qtot,
                dp=dict(battery=bat["dp"], inverter=dp_inv, piping=pip["dp"], motor_spray=dp_mot, branch_motor_rad=dp_b1,
                        branch_chiller=dp_b2, chiller=ch["dp"], filter=dp_f2, strainer=dp_f1, iso_valve=dp_iso, check_valve=dp_chk, total=dp_tot,
                        boost=dp_boost),
                pump=pump,
                pump_suction=dict(T_in=T_ii, n=pump_suction["n"], P_el=pump_suction["P_el"],
                                  dn=pump_suction["n"] - pump["n"], dP=pump_suction["P_el"] - pump["P_el"],
                                  feasible=pump_suction["feasible"]),
                W_pump=pump["P_el"], boost=boost, W_boost=boost["P_el"], ok=ok, feasible=all(ok.values()),
                pump_speed=pump["feasible"] and boost["feasible"])


def best(case, T_amb, boost=True, **kw):
    """Split x and boost flow V_b minimising auxiliary power (compressor + both pumps) under the constraints."""
    v = P2.V
    t_bin = kw.get("t_bin", P2.T_BIN)
    vbs = [i * 0.5 for i in range(int(2 * v) + 1)] if boost else [0.0]
    Hs = {vb: heat_loads(case, t_bin, v, vbat=v + vb) for vb in vbs}
    rows = [loop(case, x / 100, T_amb, vb=vb, H=Hs[vb], **kw) for vb in vbs for x in range(0, 100)
            if x * v / 100 + vb > 0 and x * v / 100 + vb <= v + 1e-9]
    feas = [r for r in rows if r["feasible"]]
    if feas:
        return min(feas, key=lambda r: (r["W_aux"], r["Q_ch"])), rows
    rel = [r for r in rows if all(v for k, v in r["ok"].items() if k != "chiller_cap")]
    if not rel:
        return None, rows
    return dict(min(rel, key=lambda r: r["Q_ch"] - r["Q_ch_max"]), relaxed=["chiller_cap"]), rows


def old_design_on_models():
    """The prototype Phase 2 design (no boost, 25-hole spray ring, no motor flow minimum) run on the component models, with
    (B) its own chiller class (9 kW glycol, T_evap >= 5 C) and (B2) the current chiller (12 kW, >= 0 C).  Isolates what the
    models alone change.  Restores the module state afterwards."""
    global CH, T_EVAP_MIN, A_SPRAY
    keep = (CH, T_EVAP_MIN, A_SPRAY)
    out = {}
    try:
        for lab, (Q, tev) in {"B_old_chiller": (9e3, 5.0), "B2_d81_chiller": (12e3, 0.0)}.items():
            fit = CM.calibrate_chiller(Q_rating=Q)
            CH, T_EVAP_MIN, A_SPRAY = CM.Chiller(fit["N"], fit["B"]), tev, 25 * math.pi * 0.0012 ** 2 / 4
            out[lab] = {f"{c}_{int(Ta)}": best(c, Ta, boost=False, v_mot_min=0.0)[0] for c in CASES for Ta in (25.0, 40.0)}
    finally:
        CH, T_EVAP_MIN, A_SPRAY = keep
    return out


if __name__ == "__main__":
    old = json.load(open(os.path.join(ROOT, "results", "phase1", "total_design_deprecated", "phase2_loop.json")))
    out = dict(assumptions=dict(gear=GEAR, r_tyre=R_TYRE, f_sw=F_SW, T_evap_min=T_EVAP_MIN, motor="conservative (BW x 1.344)",
                                chiller="12 kW glycol class", V_mot_min=V_MOT_MIN, cases=CASES), best={})
    print(f"motor speed: {rpm(1):.1f} rpm per km/h; 90 km/h {rpm(90):.0f} rpm, 120 km/h {rpm(120):.0f} rpm")
    for case in CASES:
        for Ta in (25.0, 40.0):
            b, _ = best(case, Ta)
            k = f"{case}_{int(Ta)}"
            out["best"][k] = b
            assert b is None or abs(b["balance_err"]) < 0.01, f"{k}: heat balance off by {b['balance_err']:.2%}"
            o = old["best"].get(k) or old["turbo"].get(k)
            if b is None:
                print(f"{k:14s} no split meets the constraints")
                continue
            print(f"{k:14s} Qtot {b['Q_tot']/1e3:5.2f} kW (inv {b['Q_inv']/1e3:.2f} mot {b['Q_mot']/1e3:.2f} batt {b['Q_batt']/1e3:.2f})"
                  f" x* {b['x']:.2f} boost {b['V_boost']:.1f} L/min (motor {b['V_motor']:.1f}, chiller {b['V_chiller']:.1f}, battery {b['V_battery']:.1f})"
                  f" boost pump {b['W_boost']:.0f} W {b['dp']['boost']/1e3:.0f} kPa Q_rad {b['Q_rad']/1e3:.2f} Q_ch {b['Q_ch']/1e3:.2f}/{b['Q_ch_max']/1e3:.2f} kW"
                  f" T_evap {b['T_evap'] if b['T_evap'] is None else round(b['T_evap'], 1)} W_comp {b['W_comp']:.0f} W"
                  f" Tj {b['Tj_inv']:.1f} mot_out {b['T_mot_out']:.1f} dp {b['dp']['total']/1e3:.1f} kPa pump {b['W_pump']:.0f} W"
                  f" {b['pump']['n']:.0f} rpm{'' if b['pump_speed'] else ' (>3500)'}"
                  f"{'' if b['motor_in_map'] else ' [motor point outside map]'}{' ** RELAXED: chiller capacity **' if b.get('relaxed') else ''}")
            if o:
                print(f"{'':14s} old: Qtot {o['Q_tot']/1e3:5.2f} (inv {o['Q_inv']/1e3:.2f} mot {o['Q_mot']/1e3:.2f} batt {o['Q_batt']/1e3:.2f})"
                      f" x* {o['x']:.2f} Q_rad {o['Q_rad']/1e3:.2f} Q_ch {o['Q_ch']/1e3:.2f} W_comp {o['W_comp']:.0f} Tj {o['Tj_inv']:.1f}"
                      f" dp {o['dp']['total']/1e3:.1f}")
    nf = best("cont", 40.0, v_mot_min=0.0)[0]
    out["no_motor_floor_cont_40"] = dict(V_motor=nf["V_motor"], V_chiller=nf["V_chiller"], V_boost=nf["V_boost"], x=nf["x"],
                                         Q_rad=nf["Q_rad"], Q_ch=nf["Q_ch"], W_comp=nf["W_comp"], W_aux=nf["W_aux"],
                                         T_mot_out=nf["T_mot_out"])
    ps_rows = [v["pump_suction"] for v in out["best"].values() if v is not None]
    out["pump_warm_suction_range"] = dict(
        T_in_min=min(r["T_in"] for r in ps_rows), T_in_max=max(r["T_in"] for r in ps_rows),
        dn_min=min(r["dn"] for r in ps_rows), dn_max=max(r["dn"] for r in ps_rows),
        dP_min=min(r["dP"] for r in ps_rows), dP_max=max(r["dP"] for r in ps_rows),
    )
    out["old_design_on_models"] = old_design_on_models()
    print("old Phase 2 design (no boost, 25-hole ring) on the models:")
    for lab, rows in out["old_design_on_models"].items():
        print("  " + lab + ": " + ", ".join(f"{k} " + ("none" if r is None else (f"short {(r['Q_ch'] - r['Q_ch_max'])/1e3:.2f}" if r.get("relaxed") else "ok"))
                                          for k, r in rows.items()))
    projpaths.dump(out, os.path.join(ROOT, "results", "phase2", "total_design", "loop_model.json"))
    print("-> results/phase2/total_design/loop_model.json")
