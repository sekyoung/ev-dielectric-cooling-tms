"""Power chain of the drive: battery electrical power P_elec -> shaft power P_mech (user 11-25, first principles).

Energy balance on the HV bus (steady, per operating point):
    P_elec = P_dc,inv + P_aux,HV                 battery terminal power (what the battery delivers)
    P_dc,inv = P_ac / eta_inv                    inverter DC input; Q_inv = P_dc,inv - P_ac
    P_mech = eta_mot * P_ac                      motor shaft power;  Q_mot = P_ac - P_mech
    => P_mech = P_elec - P_aux,HV - Q_inv - Q_mot           (asserted to close)
    P_chem = P_elec + Q_batt                     chemical power drawn inside the cells (I^2 R heat on top)
P_ac (100 / 55 / 150 kW) is the case power of calc/phase1/total_design_deprecated/phase2_loop.py: the inverter AC output = motor electrical input
(the model's Q_inv = P_ac (1/eta_inv - 1), Q_mot = P_ac (1 - eta_mot)).
Aux (all thermal-management consumers, electrical input):
    compressor  W_comp = Q_ch / COP (phase2_loop.py; COP taken on compressor electrical input, HV e-compressor)
    pump(s)     W_pump (phase2_loop.py, already electrical: hydraulic / 0.45)
    radiator fan 0.30 kW (HYDAC OK-ELD 4.5 catalogue, 12/24 V DC motor)
    Pump and fan are low-voltage parts -> fed through the DC/DC converter, eta_dcdc 0.93 (ASSUMED, typical HV/12 V).
Neglected (user 11-25: minor loads): displays, ECUs, lights, BMS, gate drivers, valve actuators (each << 0.1 kW).
Cabin A/C (outside the brief's loop, but not minor, user 11-25): counted as a separate electrical load P_cab on the
    battery, not in the coolant loop and not in P_mech.  ASSUMED [S26]: steady cooling 1.5 kW electrical at 40 C ambient
    (ADAC 2024, Tesla Model Y, 35 C outside / 20 C inside, steady: 1.3-1.5 kW; NREL Farrington et al. 1999: ~1 kW
    steady for a small sedan), 0 at 25 C (near cabin set point; blower only, minor).  Pull-down / peak 3.0 kW
    (Farrington 1999: 7 kW thermal / net COP 2.33) as the sensitivity.  It shares the compressor with the battery chiller
    in a common refrigerant loop, so the compressor must cover W_comp + P_cab.  Cabin heating (PTC, kW-class) only matters
    in the cold-start point, not at 25/40 C.
Gearbox: P_wheel = eta_gear P_mech, eta_gear 0.97 ASSUMED (single-speed reducer); shown because 3 % of 100 kW
is larger than the whole thermal aux load.
Battery feedback: the loop model sets I = P_ac / (eta_inv V_nom) and ignores the aux current.  With the aux load the
current is I' = P_elec / V_nom, so Q_batt' = Q_batt (P_elec / P_dc,inv)^2.  Reported one-pass (not fed back into the
loop); upper bound of the extra compressor power dQ_batt / COP.
Cold start (user 11-25), point 'cold_m20': -20 C ambient, pack and coolant soaked at -20 C, 55 kW continuous drive.
    Warm-up configuration: radiator bypassed (V3), chiller branch open but chiller off (D75/T2) -> compressor 0, fan 0.
    Pump (D62, updated 11-29): the positive-displacement Concentric 200 e-OP; with the filter F2 and valves (D69) the path
    needs more than the 170 kPa relief at 10 L/min; cold-start rule D75/T2 (11-30): chiller branch open with the chiller off,
      pump speed limited so the motor spray stays <= 13.8 kPa (solved below) -> 6.2 L/min (relief-limited 7.20 L/min with
      21 kPa across the spray before 11-30; 65.5 W at 10 L/min without the filter, 11-29; before D62 a ~50 kPa
      centrifugal pump at ~2 L/min).
    Cabin heating ASSUMED [S27] 3.7 kW electrical, resistance heater: DOE/ANL 2024 program record (Walsh et al.),
      Fig. 6: HVAC incl. battery thermal management 1.8-3.7 kW at 0 F (-18 C) / 20 F (-7 C) for a 72 F cabin; the
      resistance-only BEV at 0 F is the upper value. Our loop needs no battery heater (drive heat), so 3.7 kW is a bound.
    Battery resistance at -20 C [S28]: x4.33 of the 25 C value, MEASURED on prismatic 40 Ah LFP cells by EIS
      (Wu et al. 2021, IOP Conf. Ser. EES 675:012220, Table 2, 100 % SOC): R_ohm + R_ct = 4.92 + 34.08 = 39.00 mOhm at
      -20 C vs 4.40 + 4.61 = 9.00 mOhm at 25 C.  Bounds x3 .. x5 (P3 automotive white paper 2022: ~5x Li-ion general,
      3x LFP cathode charge transfer).  Its I^2 R stays in the pack and helps the warm-up.
    Warm-up -20 -> +15 C: pack 704.3 kJ/K (SB 2.0) + circulating AC-110 (39.3 L minus the 5.2 L radiator), no heat
      loss to ambient, constant heat rates (R multiplier held at its -20 C value: fast bound for x5, x1 = slow bound).
Inputs: results/phase1/total_design_deprecated/phase2_loop.json, results/phase1/total_design_deprecated/separate_baseline.json.  Writes results/phase1/total_design_deprecated/power_chain.json.
Run: .venv/bin/python calc/phase1/total_design_deprecated/power_chain.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os

ROOT = projpaths.ROOT
J = lambda n: json.load(open(projpaths.res(n + ".json")))
L, S = J("phase2_loop"), J("separate_baseline")
A = L["assumptions"]
ETA_INV, ETA_MOT = A["eta_inv"], A["eta_mot"]
COP = {float(k): v for k, v in A["COP"].items()}
V_NOM, R_CELL, N_CELL = 650.0, 1.25 * 0.65e-3, 200   # SB 2.0 200S1P, 1.25 x BOL DCIR as in phase2_loop.py (D65)
FAN, ETA_DCDC, ETA_GEAR = 300.0, 0.93, 0.97
P_CAB = {25.0: 0.0, 40.0: 1500.0}           # W electrical, steady cabin A/C [S26]
P_CAB_PEAK = 3000.0                         # W, pull-down (sensitivity)
P_CASE = {"peak": 100e3, "cont": 55e3, "p150": 150e3, "turbo": 150e3, "turbo_long": 150e3}


def chain(P_ac, W_comp, W_pump, Q_batt_loop, T_amb):
    P_dc = P_ac / ETA_INV
    Q_inv, P_mech = P_dc - P_ac, ETA_MOT * P_ac
    Q_mot = P_ac - P_mech
    aux = W_comp + (W_pump + FAN) / ETA_DCDC
    P_elec = P_dc + aux
    assert abs(P_elec - aux - Q_inv - Q_mot - P_mech) < 1e-6 * P_elec
    I0, I1 = P_dc / V_NOM, P_elec / V_NOM
    Qb_inst = N_CELL * I1 ** 2 * R_CELL                      # instantaneous I^2 R with the aux current
    dQb = Q_batt_loop * ((I1 / I0) ** 2 - 1)                 # extra heat vs the loop model's battery load
    cab = P_CAB[T_amb]
    Pt = P_elec + cab                                         # whole-vehicle battery power (minor LV loads neglected)
    It = Pt / V_NOM
    res_cab = dict(P_cab=cab, P_elec_tot=Pt, eta_tot_to_mech=P_mech / Pt, I_batt_tot=It,
                   dQ_batt_cab=N_CELL * R_CELL * (It ** 2 - I1 ** 2),
                   P_elec_tot_pulldown=P_elec + P_CAB_PEAK, eta_tot_pulldown=P_mech / (P_elec + P_CAB_PEAK))
    return dict(**res_cab, P_ac=P_ac, P_dc_inv=P_dc, Q_inv=Q_inv, Q_mot=Q_mot, P_mech=P_mech, P_wheel=ETA_GEAR * P_mech,
                W_comp=W_comp, W_pump=W_pump, W_fan=FAN, W_dcdc_loss=(W_pump + FAN) * (1 / ETA_DCDC - 1), P_aux=aux,
                P_elec=P_elec, aux_share=aux / P_elec, eta_elec_to_mech=P_mech / P_elec, I_batt=I1,
                Q_batt_inst=Qb_inst, P_chem=P_elec + Qb_inst, eta_chem_to_mech=P_mech / (P_elec + Qb_inst),
                dQ_batt_aux=dQb, dW_comp_max=dQb / COP[T_amb])


out = dict(assumptions=dict(eta_inv=ETA_INV, eta_mot=ETA_MOT, eta_dcdc=ETA_DCDC, eta_gear=ETA_GEAR, V_nom=V_NOM,
                            R_cell=R_CELL, fan_W=FAN, P_cab=P_CAB, P_cab_pulldown=P_CAB_PEAK), integrated={}, separate={})
for k, b in L["best"].items():
    case, Ta = k.split("_")
    out["integrated"][k] = chain(P_CASE[case], b["W_comp"], b["W_pump"], b["Q_batt"], float(Ta))
    s = S["points"][k]["separate"]
    out["separate"][k] = chain(P_CASE[case], s["W_comp"], s["W_pump"], b["Q_batt"], float(Ta))
for k, b in L["turbo"].items():
    Ta = float(k.split("_")[-1])
    out["integrated"][k] = chain(P_CASE[b["case"]], b["W_comp"], b["W_pump"], b["Q_batt"], Ta)

# ---- cold start ---------------------------------------------------------------------------------------------------
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fluids as F
C_PACK, V_COOL, T0, T1 = 704.3e3, (39.3 - 5.2) * 1e-3, -20.0, 15.0
P_CAB_HEAT, ETA_PUMP = 3700.0, A["eta_pump"]
# Cold warm-up path at -20 C (D62 PD pump; pump_notes.typ: 176.9 kPa at 10 L/min without filter) + small parts (D69,
# calc/phase1/small_parts/small_parts.py): laminar terms ~V (piping viscous 88.7, inverter core 36.5, battery manifold 4.2 kPa), turbulent ~V^2
# (fittings 2.9, motor spray 40.5, inverter manifold 4.0 kPa), filter F2, split valve V1 port (x = 1), bypass valve V3 port.
# The relief V4 (170 kPa, upstream of F2) caps the pump outlet.
# Cold-start rule (D75 T2, user 11-30): V1 opens the chiller branch too (chiller and compressor OFF, refrigerant idle), the
# radiator stays bypassed by V3, and the pump speed is limited so the motor spray ring stays at the DOE 13.8 kPa.  The
# spray dp is turbulent (rho u^2), so the motor's ceiling is the same flow at any temperature (5.8 L/min); the chiller
# branch is laminar: 30 kPa at 10 L/min and 30 C ([S15]) scaled with the viscosity ratio (x15.1 at -20 C -> 453 kPa),
# so it takes little flow when cold and more as the oil warms.  Before 11-30: x = 1, relief-limited 7.20 L/min with
# 21.0 kPa across the spray (> 13.8 kPa, review T2).
import math
import small_parts as SP
_p, _p30 = F.props("AC-110", -20.0), F.props("AC-110", 30.0)
NU_RATIO = _p["nu"] / _p30["nu"]
A_SPRAY = 25 * math.pi * 0.0012 ** 2 / 4
spray = lambda q: 0.5 * _p["rho"] * (q / 60e3 / A_SPRAY / 0.6) ** 2
chiller_cold = lambda q: 30e3 * (q / 10.0) * NU_RATIO
def rest(v):                       # series path without the parallel branches: laminar ~V, turbulent ~V^2 less the spray term
    r = v / 10.0
    return 129.4e3 * r + (47.4e3 - 40.5e3) * r * r + SP.dp_filter(v, -20.0)[0]
def split(v):                      # motor share x with equal branch dp (motor: spray + V1 + V3; chiller: chiller + V1)
    lo, hi = 0.3, 1.0
    for _ in range(60):
        x = 0.5 * (lo + hi)
        f = (spray(x * v) + SP.dp_kv(x * v, SP.KV_V1, -20.0) + SP.dp_kv(x * v, SP.KV_V3, -20.0)
             - chiller_cold((1 - x) * v) - SP.dp_kv((1 - x) * v, SP.KV_V1, -20.0))
        lo, hi = (x, hi) if f < 0 else (lo, x)
    x = 0.5 * (lo + hi)
    return x, spray(x * v) + SP.dp_kv(x * v, SP.KV_V1, -20.0) + SP.dp_kv(x * v, SP.KV_V3, -20.0)
def cold_state(v):
    x, db = split(v)
    return dict(v=v, x=x, outlet=rest(v) + db, spray=spray(x * v))
lo, hi = 1.0, 10.0                 # largest flow with outlet <= relief and spray <= 13.8 kPa
for _ in range(60):
    mid = 0.5 * (lo + hi)
    st = cold_state(mid)
    lo, hi = (mid, hi) if (st["outlet"] <= SP.P_RELIEF and st["spray"] <= 13.8e3) else (lo, mid)
COLD = cold_state(lo)
V_COLD = lo
DP_COLD = COLD["outlet"] + SP.dp_f1(V_COLD, -20.0)            # pump head = outlet + suction strainer
print(f"cold -20 C (rule D75/T2: chiller branch open, chiller off, spray <= 13.8 kPa): {V_COLD:.2f} L/min "
      f"(motor {COLD['x']*V_COLD:.2f}, chiller {(1-COLD['x'])*V_COLD:.2f}; {V_COLD/3:.2f} per module), spray "
      f"{COLD['spray']/1e3:.1f} kPa, outlet {COLD['outlet']/1e3:.0f} kPa, pump head {DP_COLD/1e3:.1f} kPa")
pc = F.ac110(0.5 * (T0 + T1))
C_cool = pc["rho"] * pc["cp"] * V_COOL
P = 55e3
P_dc = P / ETA_INV
W_pump_c = DP_COLD * V_COLD / 60e3 / ETA_PUMP
cold = {}
R_X_WU = (4.9223 + 34.0816) / (4.3953 + 4.6068)        # Wu 2021 Table 2: 4.333
for m in (1.0, 3.0, R_X_WU, 5.0):
    aux = W_pump_c / ETA_DCDC
    P_el = P_dc + aux
    P_tot = P_el + P_CAB_HEAT
    I = P_tot / V_NOM
    Qb = N_CELL * I ** 2 * R_CELL * m
    Q_in = (P_dc - P) + P * (1 - ETA_MOT) + Qb
    cold["R_wu2021" if m == R_X_WU else f"R_x{m:g}"] = dict(R_mult=m, P_ac=P, P_aux=aux, W_pump=W_pump_c, V_lpm=V_COLD, P_cab=P_CAB_HEAT,
                             P_elec=P_el, P_elec_tot=P_tot, P_mech=ETA_MOT * P, eta_tot_to_mech=ETA_MOT * P / P_tot,
                             I_batt=I, Q_batt=Qb, Q_into_loop=Q_in, C_pack=C_PACK, C_coolant=C_cool,
                             warmup_min=(C_PACK + C_cool) * (T1 - T0) / Q_in / 60.0,
                             nu_cSt=F.ac110(T0)["nu"] * 1e6)
out["cold_m20"] = cold
out["cold_rule"] = dict(V_lpm=V_COLD, x_motor=COLD["x"], dp_spray=COLD["spray"], dp_outlet=COLD["outlet"], dp_head=DP_COLD, nu_ratio=NU_RATIO)
for k, r in cold.items():
    print(f"cold -20C 55 kW {k}: P_elec {r['P_elec']/1e3:.2f}  cab {r['P_cab']/1e3:.1f}  tot {r['P_elec_tot']/1e3:.2f}  "
          f"P_mech {r['P_mech']/1e3:.2f}  eta {r['eta_tot_to_mech']:.3f}  Qb {r['Q_batt']/1e3:.2f}  Q_in {r['Q_into_loop']/1e3:.2f} kW  "
          f"warm-up {r['warmup_min']:.0f} min  (C_cool {r['C_coolant']/1e3:.1f} kJ/K, pump {r['W_pump']:.1f} W)")

json.dump(out, open(os.path.join(ROOT, "results", "phase1", "total_design_deprecated", "power_chain.json"), "w"), indent=1)
print(f"{'point':16s} {'P_elec':>7s} {'aux':>6s} {'Q_inv':>6s} {'Q_mot':>6s} {'P_mech':>7s} {'P_whl':>6s} "
      f"{'eta':>6s} {'I':>5s} {'Qb':>6s} {'dQb':>5s} {'dWc':>4s} {'cab':>5s} {'Ptot':>7s} {'eta_t':>6s} {'eta_pd':>6s}  [kW, A, W]")
for loop in ("integrated", "separate"):
    for k, r in out[loop].items():
        print(f"{loop[:3]} {k:12s} {r['P_elec']/1e3:7.2f} {r['P_aux']/1e3:6.2f} {r['Q_inv']/1e3:6.2f} "
              f"{r['Q_mot']/1e3:6.2f} {r['P_mech']/1e3:7.2f} {r['P_wheel']/1e3:6.2f} {r['eta_elec_to_mech']:6.3f} "
              f"{r['I_batt']:5.0f} {r['Q_batt_inst']/1e3:6.2f} {r['dQ_batt_aux']:5.0f} {r['dW_comp_max']:4.0f} "
              f"{r['P_cab']/1e3:5.2f} {r['P_elec_tot']/1e3:7.2f} {r['eta_tot_to_mech']:6.3f} {r['eta_tot_pulldown']:6.3f}")
