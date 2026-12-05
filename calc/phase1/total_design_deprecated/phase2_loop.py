"""Phase 2 prototype: integrated AC-110 loop (D44-D46). Heat balance, temperatures, pressure drop, pump, radiator and chiller.

Loop (user, 11-16): battery (floor pack, forced immersion) -> pump -> inverter (gyroid F-2 on package E) -> split:
    branch 1 (fraction x):  motor -> radiator (air)      branch 2 (1 - x): bypass -> chiller (refrigerant loop separate)
    merge -> battery.  The split ratio x is set by a control valve; it moves heat from the chiller to the radiator.
Heat loads (Phase 1 basis + BYD Short Blade 2.0 200S1P, D58):
    'peak' = 100 kW AC treated as steady (conservative, as Phase 1 did for the inverter); 'cont' = 55 kW continuous;
    'p150' = DOE EDTT 2024 peak 150 kW (D53): drive heat at 150 kW treated as steady, battery at its continuous 0.97 kW,
    because the battery's 150 kW pulse (7.21 kW I^2R) lasts seconds and the cell heat capacity absorbs it (checked below).
    Q_inv = P_ac (1/eta_inv - 1), eta_inv 0.98 (Phase 1).  Q_mot = P_ac (1 - eta_mot), eta_mot 0.95 ASSUMED (team sheet
    Bmw추가.xlsx; sensitivity 0.92 = battery note, DOE App. B target is > 0.97 max efficiency).
    Drive layout (D76, [S35], user 11-30): rear-wheel drive, ONE motor on ONE inverter carries the whole P_ac; one motor branch.
    Q_batt (BYD Short Blade 2.0, 200S1P conservative 3.25 V LFP-base tier, DCIR 1.25 x 0.65 mOhm BOL in every mode,
      D65 user 11-29; was BOL 0.65 mOhm in drive mode): 4.00 kW (100 kW peak), 1.21 kW (55 kW cont.), 9.01 kW (150 kW
      pulse), 71.30 kW (4.8 C fast charge).
Flow: 10 L/min in series through battery and inverter (DOE AIPM cap, the inverter's design flow; Phase 1 basis).
Battery side (selected 4 x 51 Z/U manifold, calc/phase1/battery/batt_manifold_sb2.py): 200 cells 429 x 126 x 20 mm in 4 rows of 50 cells
    (51 gaps/row = 204 parallel gaps, g = 2 mm, flow along 126 mm height; laminar fully developed parallel plates,
    Nu = 7.54 (Shah & London 1978, as given in Incropera)); manifold + slot + gap dp = 268.6 Pa at 10 L/min.
    Peak 30 s transient check with cell heat capacity (m_cell 2.48 kg, cp_cell 1420 J/kgK; pack C = 704.3 kJ/K).
Inverter: finalized jet-fed gyroid F-2 (jetc) on package E, fine-mesh module CFD (results/phase1/inverter/cfd_module.json,
    mod_jetc_q3.33_c24: dp_core 0.86 kPa, T_Cu,max 148.9 C + 3.63 K die/sinter -> T_j 152.5 C at 65 C inlet);
    T_j shifted from the 65 C CFD point with A + E's dTj/dTin (results/phase1/inverter_deprecated/sens_AE_fd.json, 1.05).  Manifold/ports
    3.8 kPa (Phase 1 reserve).
Radiator: oil-side UA = 300 W/K at 10 l/min, backed out of the HYDAC OK-ELD 4.5 catalogue (calc/phase1/cooling/radiator_catalogue.py, D52;
    was an assumed 500 W/K), and since D66 (user 11-29) scaled with the radiator-branch flow by the catalogue's own trend,
    UA = UA10 (V_b / 10 L/min)^n, n = ln(UA20/UA10)/ln 2 = 0.565 (catalogue 10 -> 20 l/min). Below 10 l/min this is an
    EXTRAPOLATION (the branch runs 1.5-13 L/min; lowest catalogue point 10 l/min). Sensitivity: UA10 = 250 / 360 / 500 / 1000.
    Air side C_air >> C_oil -> eps = 1 - exp(-UA/C).
Chiller: duty Q_ch = (1-x) C (T_inv,out - T_ch,out); T_ch,out >= 15 C (ASSUMED: evaporator at ~5 C + 10 K approach,
    and AC-110 viscosity stays < 30 cSt).  Compressor power = Q_ch / COP, COP 2.5 at 40 C / 3.5 at 25 C ambient (ASSUMED,
    team sheet: 2.5).  Battery inlet target 30 C (team sheet; literature cell window 15-35/40 C, USABC operating <= 52 C).
Pressure drop (V in L/min): piping 6 m of 16 mm ID (laminar f = 64/Re) + fittings K = 10; battery ports K = 3 in 12 mm ID.
    D53 (replaces the team-sheet guesses 8 / 15 / 15 kPa):
    motor: oil spray onto the end windings (an i3-type jacket does not work with AC-110, calc/phase1/motor/motor_jacket_check.py);
      ASSUMED ring of 25 holes of 1.2 mm (> 1 mm particle rule), Cd 0.6: dp = 0.5 rho (Q_b1 / A / Cd)^2 (orifice).
    radiator: HYDAC OK-ELD 4.5 oil side, 0.09-0.14 bar at 10 l/min at 30 mm2/s x K = 0.35 (catalogue factor at 10 mm2/s)
      -> 5 kPa at the full 10 L/min (calc/phase1/cooling/radiator_catalogue.py), scaled linearly with branch flow (laminar).
    chiller: ASSUMED water-glycol plate chiller 10 kPa at 10 L/min, x 3 for AC-110 (laminar plate flow scales with nu;
      AC-110 8-11 cSt at 30-40 C vs ~2.5-3.5 cSt for 50 % ethylene glycol) -> 30 kPa at the full flow, linear in flow.
    The branch with the lower dp gets the valve.  Pump: eta_el 0.45 (team sheet).
    Small parts (D69, datasheets 11-29, calc/phase1/small_parts/small_parts.py): pressure-side filter F2 HYDAC LF 30 / 10 um (housing + element,
      at the battery-outlet temperature), suction strainer F1 (5 kPa at 10 L/min, -20 C, laminar; ASSUMED), split valve V1
      ports (Kv 6.1, both branches), radiator-bypass valve V3 through-port (AMOT 1/2" E, Kv 4, motor branch).
      Pump outlet = total - F1 (suction side) must stay <= 170 kPa (relief V4, DOE inverter inlet <= 25 psi): ok['p_relief'].
Constraint: motor outlet <= 100 C (ASSUMED margin to the 150 C winding target; DOE limits only the inlet, <= 85 C).
Fast charge (D67, user 11-29): external (charger-side) cooler, the vehicle is stationary. On board only the AC-110 side:
    battery -> charging pump (MAHLE eP80, <= 200 kPa) -> fast-charge HX (AC-110 / station coolant) -> battery; the drive chiller
    is not in this path. Budget at 80/120 L/min: battery manifold (calc/phase1/battery/batt_manifold_sb2.py), lines 3 m of 32 mm ID + 10 heads
    (ASSUMED), two isolation valves V2 (Rheinmetall 2-way ultra-high-flow poppet, normally open, Kv 18.0; 10 kPa each ASSUMED
    before 11-29) and a strainer F3 5 kPa (ASSUMED) -> allowance for the HX AC-110 side.
Turbo mode (user 11-25; calc/phase1/inverter/inv_basis_check.py): 150 kW drive for a duration still TBD (set by the motor); only the DOE
    coolant-flow cap is lifted (whole loop 20 L/min = 6.67 L/min per inverter module), the 13.8 kPa dp limit is kept.
    Inverter from mod_jetc_q6.67_c24 (CFD point, no interpolation). 'turbo' = battery heat stored in the pack (short turbo,
    battery at its continuous 0.97 kW); 'turbo_long' = battery 150 kW heat 7.21 kW as steady (upper bound, long turbo).
    Flow scaling ASSUMED: inverter manifold reserve ~ V^2 (minor losses), radiator/chiller dp ~ V (laminar), battery
    manifold log-log between its 10 and 80 L/min results, pipe Blasius above Re 2300; radiator UA kept at 300 W/K.
    Not in CASES, so calc/phase1/total_design_deprecated/separate_baseline.py is unchanged.
Writes results/phase1/total_design_deprecated/phase2_loop.json.  Run: .venv/bin/python calc/phase1/total_design_deprecated/phase2_loop.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import math
import os
import fluids
import small_parts as SP

ROOT = projpaths.ROOT
J = lambda n: json.load(open(projpaths.res(n + ".json")))
LPM = 1 / 60000.0
V = 10.0                                   # L/min, whole loop
T_BIN, T_CH_MIN, T_MOT_MAX = 30.0, 15.0, 100.0
ETA_INV, ETA_MOT, ETA_PUMP = 0.98, 0.95, 0.45
UA_RAD = 300.0       # D52: UA at 10 l/min from the HYDAC OK-ELD 4.5 catalogue (calc/phase1/cooling/radiator_catalogue.py), was 500 (assumed)
_RC = J("radiator_catalogue")["points"]
N_UA = math.log(_RC["OK-ELD 4.5 @ 20 l/min"]["UA"] / _RC["OK-ELD 4.5 @ 10 l/min"]["UA"]) / math.log(2.0)   # 0.565 (D66)


def ua_rad(v_branch, ua10=UA_RAD):
    """Radiator UA [W/K] at the branch flow v_branch [L/min] (D66; extrapolated below the 10 l/min catalogue point)."""
    return ua10 * (v_branch / 10.0) ** N_UA


R_CELL = 1.25 * 0.65e-3                   # Ohm, BYD SB 2.0 DCIR 1.25 x BOL in every mode (D65, user 11-29)
COP = {25.0: 3.5, 40.0: 2.5}
SB2 = J("batt_manifold_sb2")
Q_BATT_55 = 200 * (55e3 / (ETA_INV * 650.0)) ** 2 * R_CELL         # 1211 W (55 kW cont.; BOL 969 W in batt_manifold_sb2)
Q_BATT_100 = 200 * (100e3 / (ETA_INV * 650.0)) ** 2 * R_CELL        # 4005 W (100 kW peak)
Q_BATT_150 = 200 * (150e3 / (ETA_INV * 650.0)) ** 2 * R_CELL        # 9011 W (150 kW)
CASES = {"peak": dict(P=100e3, Qb=Q_BATT_100), "cont": dict(P=55e3, Qb=Q_BATT_55), "p150": dict(P=150e3, Qb=Q_BATT_55)}
TURBO = {"turbo": dict(P=150e3, Qb=Q_BATT_55, V=20.0, inv="mod_jetc_q6.67_c24"),          # user 11-25, duration TBD
         "turbo_long": dict(P=150e3, Qb=Q_BATT_150, V=20.0, inv="mod_jetc_q6.67_c24")}
ALL = {**CASES, **TURBO}
DP_RAD, DP_CH = 5e3, 30e3                  # Pa at the full 10 L/min (D53)
DP_DOE = 13.8e3                            # Pa, DOE 2 psi per component (inverter, motor)
A_NOZ, CD_NOZ = 25 * math.pi * 0.0012 ** 2 / 4, 0.6   # motor spray ring (D53, ASSUMED)
INV_JETC = J("cfd_module")["runs"]["mod_jetc_q3.33_c24"]
DP_INV_CORE = INV_JETC["dp_kPa"] * 1e3     # Pa, finalized jet-fed gyroid jetc (fine mesh c24 at 3.33 L/min/module)
DP_INV_MAN = 3.8e3                         # Pa, Phase 1 manifold/ports reserve
DTJ_DTIN = J("sens_AE_fd")["coef"]["dTj_dTin"]
S_Q = J("sens_AE_fd")["coef"]["S_Q"]
TJ_F2_65 = INV_JETC["T_max_C"] + 3.63      # deg C, T_Cu,max + 3.63 K (die + Ag sinter) at 65 C inlet
INV_RUNS = J("cfd_module")["runs"]


def C(T, v=None):
    p = fluids.props("AC-110", T)
    return p["rho"] * (v or V) * LPM * p["cp"], p


def battery(Qb, T_in, g=2e-3, v=None):
    """Cell surface temperature, gap flow; BYD Short Blade 2.0 4 x 51 Z/U (200 cells, 204 parallel gaps)."""
    n, n_cells, w, L = 204, 200, 0.429, 0.126
    A_face = 2 * w * L
    v = v or V
    Cb, p = C(T_in + 5, v)
    u = v * LPM / n / (w * g)
    h = 7.54 * p["k"] / (2 * g)
    q = Qb / n_cells / A_face
    dT_fluid = Qb / Cb
    T_surf_max = T_in + dT_fluid + q / h
    dp_gap = 12 * p["mu"] * L * u / g ** 2
    dp_man10 = SB2["chosen"]["dp10"]
    if v != V:   # turbo: log-log between the manifold's 10 and 80 L/min results (calc/phase1/battery/batt_manifold_sb2.py)
        dp_man10 *= (v / 10.0) ** (math.log(SB2["chosen"]["dp80"] / SB2["chosen"]["dp10"]) / math.log(8.0))
    dp_tot = dp_man10 if abs(g - 2e-3) < 1e-6 else dp_man10 + (dp_gap - SB2["drive_gap_physics"]["dp_gap_Pa"])
    dp_port = dp_tot - dp_gap
    dT_30s = (Qb / n_cells) * 30 / (2.48 * 1420.0)     # adiabatic cell, 30 s pulse
    return dict(h=h, u_gap=u, q_face=q, dT_fluid=dT_fluid, T_surf_max=T_surf_max, dT_conv=q / h, dp=dp_tot,
                dp_gap=dp_gap, dp_port=dp_port, Re_gap=u * 2 * g / p["nu"], dT_cell_30s_adiabatic=dT_30s)


def piping(T, v=None):
    _, p = C(T)
    D = 0.016
    u = (v or V) * LPM / (math.pi * D * D / 4)
    Re = u * D / p["nu"]
    f = 64 / Re if Re < 2300 else 0.316 * Re ** -0.25          # Blasius above 2300 (turbo; also the 35 C battery-inlet sensitivity, Re 2329)
    return dict(Re=Re, u=u, f=f, dp=f * 6.0 / D * 0.5 * p["rho"] * u * u + 10 * 0.5 * p["rho"] * u * u)


def loop(case, x, T_amb, ua=UA_RAD, eta_mot=ETA_MOT, t_bin=T_BIN):
    """ua = radiator UA at 10 L/min; the UA used is ua_rad(x v, ua) (D66)."""
    P, Qb = ALL[case]["P"], ALL[case]["Qb"]
    v = ALL[case].get("V", V)
    run = INV_RUNS[ALL[case]["inv"]] if "inv" in ALL[case] else INV_JETC
    dp_core, tj65 = run["dp_kPa"] * 1e3, run["T_max_C"] + 3.63
    Qi, Qm = P * (1 / ETA_INV - 1), P * (1 - eta_mot)
    bat = battery(Qb, t_bin, v=v)
    T_ii = t_bin + bat["dT_fluid"]
    Ci, _ = C(T_ii, v)
    T_io = T_ii + Qi / Ci
    Cm = x * C(T_io, v)[0]
    T_mo = T_io + Qm / Cm
    ua10, ua = ua, ua_rad(x * v, ua)
    T_ro = T_amb + (T_mo - T_amb) * math.exp(-ua / Cm)
    Q_rad = Cm * (T_mo - T_ro)
    Cc = (1 - x) * C(T_io, v)[0]
    T_co = (t_bin - x * T_ro) / (1 - x)
    Q_ch = Cc * (T_io - T_co)
    T_mix = t_bin
    if Q_ch < 0:                                   # radiator alone over-cools: chiller off, bypass mixes back warm
        Q_ch, T_co = 0.0, T_io
        T_mix = x * T_ro + (1 - x) * T_io          # must still reach the battery target (checked in ok)
    Qtot = Qi + Qm + Qb
    # pressure drop
    dp_man = DP_INV_MAN * (v / V) ** 2                 # minor losses ~ V^2 (ASSUMED for turbo)
    dp_inv = dp_core + dp_man
    pip = piping(T_io, v)
    dp_mot = 0.5 * C(T_io)[1]["rho"] * (x * v * LPM / A_NOZ / CD_NOZ) ** 2
    # motor_dp (user 11-29): the DOE 2 psi limit applies to the motor too, so the split may not push more flow through the
    # spray ring than 13.8 kPa allows (before: up to 66 kPa at 25 C in turbo, 27 kPa at 55 kW / 25 C).
    ok = dict(chiller_min=T_co >= T_CH_MIN - 1e-9, motor_out=T_mo <= T_MOT_MAX, motor_in=T_io <= 85.0,
              inv_in=T_ii <= 65.0, bat_in=T_mix <= t_bin + 0.05, motor_dp=dp_mot <= DP_DOE)
    dp_rad = DP_RAD * x * v / V
    dp_v1a, dp_v1b = SP.dp_kv(x * v, SP.KV_V1, T_io), SP.dp_kv((1 - x) * v, SP.KV_V1, T_io)   # V1 ports (D69)
    dp_v3 = SP.dp_kv(x * v, SP.KV_V3, T_mo)                                                 # V3 through-port (D69)
    dp_b1 = dp_mot + dp_rad + dp_v1a + dp_v3
    dp_b2 = DP_CH * (1 - x) * v / V + dp_v1b
    dp_f2, dp_f1 = SP.dp_filter(v, T_ii)[0], SP.dp_f1(v, T_ii)                              # filter F2, strainer F1 (D69)
    dp_tot = bat["dp"] + dp_inv + pip["dp"] + dp_f2 + dp_f1 + max(dp_b1, dp_b2)
    p_out = dp_tot - dp_f1                         # pump outlet, gauge vs the vented tank
    ok["p_relief"] = p_out <= SP.P_RELIEF
    W_pump = dp_tot * v * LPM / ETA_PUMP
    return dict(case=case, x=x, T_amb=T_amb, UA=ua, UA10=ua10, eta_mot=eta_mot, Q_inv=Qi, Q_mot=Qm, Q_batt=Qb, Q_tot=Qtot,
                T_bat_in=T_mix, T_inv_in=T_ii, T_inv_out=T_io, T_mot_out=T_mo, T_rad_out=T_ro, T_ch_out=T_co,
                Q_rad=Q_rad, Q_ch=Q_ch, W_comp=Q_ch / COP[T_amb], balance_err=(Q_rad + Q_ch - Qtot) / Qtot,
                V_lpm=v, Tj_inv=65.0 + (tj65 - 65.0) * (P / 100e3) ** S_Q + DTJ_DTIN * (T_ii - 65.0),   # CFD point = 100 kW
                dp=dict(battery=bat["dp"], inverter=dp_inv, inverter_core=dp_core, inverter_manifold=dp_man,
                        piping=pip["dp"], motor_spray=dp_mot, radiator=dp_rad, branch_motor_rad=dp_b1,
                        branch_chiller=dp_b2, valve=abs(dp_b1 - dp_b2), filter=dp_f2, strainer=dp_f1, v1_motor=dp_v1a,
                        v1_chiller=dp_v1b, v3=dp_v3, pump_outlet=p_out, inverter_inlet=p_out - dp_f2, total=dp_tot),
                W_pump=W_pump, battery=bat, pipe=pip, ok=ok, feasible=all(ok.values()))


def best(case, T_amb, **kw):
    """Split ratio that minimises chiller duty (then compressor power) subject to the constraints."""
    rows = [loop(case, x / 100, T_amb, **{k: v for k, v in kw.items() if k != "relax"}) for x in range(5, 100)]
    feas = [r for r in rows if r["feasible"]]
    if feas:
        return min(feas, key=lambda r: (r["Q_ch"], abs(r["T_bat_in"] - kw.get("t_bin", T_BIN)))), rows
    if not kw.get("relax", True):
        return None, rows
    # D66: with UA falling with branch flow, 150 kW / 40 C at 10 L/min cannot keep the chiller outlet >= 15 C. Keep the
    # point for the tables, flagged: best split with only the chiller-outlet limit relaxed (highest chiller outlet).
    rel = [r for r in rows if all(v for k, v in r["ok"].items() if k != "chiller_min")]
    if not rel:
        return None, rows
    r = dict(max(rel, key=lambda r: r["T_ch_out"]), relaxed=["chiller_min"])
    return r, rows


if __name__ == "__main__":
    out = dict(assumptions=dict(V_lpm=V, T_bat_in=T_BIN, T_ch_min=T_CH_MIN, T_mot_max=T_MOT_MAX, eta_inv=ETA_INV,
                                eta_mot=ETA_MOT, eta_pump=ETA_PUMP, UA_rad=UA_RAD, UA_exponent=N_UA, R_cell=R_CELL, COP=COP, Tj_F2_65=TJ_F2_65,
                                dTj_dTin=DTJ_DTIN), best={}, sweep={}, sens={})
    for case in CASES:
        for Ta in (25.0, 40.0):
            b, rows = best(case, Ta)
            k = f"{case}_{int(Ta)}"
            out["best"][k] = b
            out["sweep"][k] = [dict(x=r["x"], Q_ch=r["Q_ch"], Q_rad=r["Q_rad"], T_mot_out=r["T_mot_out"],
                                    T_ch_out=r["T_ch_out"], feasible=r["feasible"]) for r in rows]
            assert abs(b["balance_err"]) < 0.01 or b["Q_ch"] == 0.0, b["balance_err"]   # cp evaluated per component
            print(f"{k:8s} Qtot {b['Q_tot']/1e3:5.2f} kW (inv {b['Q_inv']/1e3:.2f}, mot {b['Q_mot']/1e3:.2f}, "
                  f"batt {b['Q_batt']/1e3:.2f})  x* {b['x']:.2f}  T: bat in {b['T_bat_in']:.0f} -> inv in {b['T_inv_in']:.1f}"
                  f" -> out {b['T_inv_out']:.1f} -> mot out {b['T_mot_out']:.1f} -> rad out {b['T_rad_out']:.1f}; ch out "
                  f"{b['T_ch_out']:.1f}  Q_rad {b['Q_rad']/1e3:.2f}  Q_ch {b['Q_ch']/1e3:.2f} kW  W_comp {b['W_comp']:.0f} W"
                  f"  Tj {b['Tj_inv']:.1f} C  dp {b['dp']['total']/1e3:.1f} kPa  W_pump {b['W_pump']:.1f} W"
                  + ("  ** RELAXED: chiller outlet < 15 C, infeasible **" if b.get("relaxed") else ""))
    out["turbo"] = {}
    for case in TURBO:                       # user 11-25: 150 kW turbo, DOE flow cap lifted (20 L/min), dp limit kept
        for Ta in (25.0, 40.0):
            b, rows = best(case, Ta)
            k = f"{case}_{int(Ta)}"
            out["turbo"][k] = b
            if b is None:
                print(f"{k:13s} no feasible split")
                continue
            print(f"{k:13s} {b['V_lpm']:.0f} L/min x* {b['x']:.2f} inv in {b['T_inv_in']:.1f} Tj {b['Tj_inv']:.1f} C  mot out "
                  f"{b['T_mot_out']:.1f}  Q_rad {b['Q_rad']/1e3:.2f} Q_ch {b['Q_ch']/1e3:.2f} kW  inverter dp {b['dp']['inverter']/1e3:.1f} "
                  f"(core {b['dp']['inverter_core']/1e3:.2f}) spray {b['dp']['motor_spray']/1e3:.1f} pump {b['dp']['total']/1e3:.1f} kPa "
                  f"{b['W_pump']:.1f} W  pipe Re {b['pipe']['Re']:.0f}")
    # no-radiator reference (x -> chiller takes everything) and sensitivities at the hot sizing point
    for case in CASES:
        Qtot = loop(case, 0.5, 40.0)["Q_tot"]
        out["sens"][f"{case}_no_radiator_Qch"] = Qtot
    for ua in (250.0, 360.0, 500.0, 1000.0):     # 360: catalogue at 12 l/min; 500: the earlier assumption (D51/D52)
        out["sens"][f"peak_40_UA{int(ua)}"] = best("peak", 40.0, ua=ua, relax=False)[0]
    out["sens"]["peak_40_eta092"] = best("peak", 40.0, eta_mot=0.92, relax=False)[0]        # None = no feasible split
    out["sens"]["peak_40_eta092_Tbin35"] = best("peak", 40.0, eta_mot=0.92, t_bin=35.0, relax=False)[0]
    out["sens"]["peak_40_Tbin35"] = best("peak", 40.0, t_bin=35.0, relax=False)[0]
    # Motor efficiency: HVH250-090 map (BorgWarner product sheet, read by eye) gives ~0.93-0.958 at our points; 0.92 = reference.
    for e in (0.93, 0.94):
        out["sens"][f"peak_40_eta{int(e*100)}"] = best("peak", 40.0, eta_mot=e, relax=False)[0]
        out["sens"][f"peak_40_eta{int(e*100)}_relaxed"] = best("peak", 40.0, eta_mot=e)[0]
        out["sens"][f"peak_40_eta{int(e*100)}_UA600"] = best("peak", 40.0, eta_mot=e, ua=600.0, relax=False)[0]
    out["sens"]["peak_40_eta092_UA600"] = best("peak", 40.0, eta_mot=0.92, ua=600.0, relax=False)[0]   # two OK-ELD 4.5 coolers in series (D52)
    # D67: fast-charge AC-110 path with an external (charger-side) cooler: dp budget left for the on-board HX
    fc = {}
    p30 = fluids.props("AC-110", 30.0)
    for q in (80.0, 120.0):
        D = 0.032
        u = q * LPM / (math.pi * D * D / 4)
        Re = u * D / p30["nu"]
        f = 64 / Re if Re < 2300 else 0.316 * Re ** -0.25
        qd = 0.5 * p30["rho"] * u * u
        dp_line = f * 3.0 / D * qd + 10 * qd
        dp_bat = SB2["chosen"][f"dp{q:.0f}"]
        dp_v2 = 2 * SP.dp_kv(q, SP.KV_V2_NO, 30.0, viscous=False)        # 2 x V2 normally open (D69, corrected 11-29)
        dp_v2_nc = 2 * SP.dp_kv(q, SP.KV_V2_NC, 30.0, viscous=False)     # alternative: normally closed
        dp_v5 = SP.dp_kv(q, SP.KV_V5, 30.0, viscous=False)               # check valve V5 (D72 draft; missing before 11-29)
        rest = dp_bat + dp_line + dp_v2 + SP.DP_F3 + dp_v5                # alternative NO V2 + V5 (D72)
        rest_t1 = dp_bat + dp_line + dp_v2_nc + SP.DP_F3                  # decided Track 1 (D71/D73): 2 x NC V2, no V5
        fc[f"{q:.0f}"] = dict(V_lpm=q, dp_line=dp_line, Re_line=Re, dp_valves=dp_v2, dp_valves_NC=dp_v2_nc, dp_strainer=SP.DP_F3, dp_check=dp_v5,
                              dp_battery=dp_bat, dp_without_hx=rest, hx_allowance_at_200kPa=200e3 - rest,
                              hx_allowance_NC=200e3 - rest + dp_v2 - dp_v2_nc,
                              dp_without_hx_track1=rest_t1, hx_allowance_track1=200e3 - rest_t1)
        print(f"fast charge (external cooler) {q:.0f} L/min: battery {dp_bat/1e3:.1f} + lines 32 mm {dp_line/1e3:.1f} (Re {Re:.0f}) "
              f"+ valves {dp_v2/1e3:.1f} (NC {dp_v2_nc/1e3:.1f}) + strainer 5 + check V5 {dp_v5/1e3:.1f} = {rest/1e3:.1f} kPa -> HX allowance "
              f"{(200e3 - rest)/1e3:.1f} kPa (NC {(200e3 - rest + dp_v2 - dp_v2_nc)/1e3:.1f}) (eP80 200 kPa); "
              f"decided Track 1 (NC V2, no V5): {rest_t1/1e3:.1f} kPa -> HX {(200e3 - rest_t1)/1e3:.1f} kPa")
    out["fastcharge_external"] = fc
    # DOE 2024 EDTT roadmap (App. A, 2025 AIPM nominal): peak 150 kW instead of the 2017 roadmap's 100 kW (55 kW continuous unchanged).
    # Inverter die heat and the F-2 junction, scaled from the Phase 1 CFD point with the A + E exponents (theta ~ Q^S_Q, dTj/dTin):
    th65 = TJ_F2_65 - 65.0
    out["sens"]["doe2024"] = {}
    for P_kw in (100.0, 150.0):
        qd = P_kw * 1e3 * (1 / ETA_INV - 1) / 18
        th = th65 * (P_kw / 100.0) ** S_Q               # Phase 1 CFD point = 100 kW (same scaling as loop())
        r = dict(Q_inv=P_kw * 1e3 * (1 / ETA_INV - 1), Q_die=qd, theta=th, Tj_in65=65.0 + th,
                 Tj_in_cont=65.0 + th + DTJ_DTIN * (out["best"]["cont_25"]["T_inv_in"] - 65.0))
        out["sens"]["doe2024"][f"{P_kw:.0f}kW"] = r
        print(f"DOE {P_kw:.0f} kW peak: Q_die {qd:.0f} W, F-2 Tj {r['Tj_in65']:.1f} C at a 65 C inlet, "
              f"{r['Tj_in_cont']:.1f} C at the loop's continuous inlet {out['best']['cont_25']['T_inv_in']:.1f} C")
    # p150: the battery's own 150 kW pulse (150 kW = inverter output; BYD Short Blade 2.0 200S1P, 650 V nom, 0.65 mOhm/cell).
    I150 = 150e3 / ETA_INV / 650.0
    Qb150 = Q_BATT_150
    out["sens"]["p150_batt_pulse"] = dict(I=I150, Q_batt=Qb150, dT_30s=(Qb150 - Q_BATT_55) * 30 / (200 * 2.48 * 1420.0),
                                          dT_30s_full=Qb150 * 30 / (200 * 2.48 * 1420.0))
    print(f"150 kW pulse: I {I150:.0f} A, battery I2R {Qb150 / 1e3:.2f} kW, 30 s adiabatic cell rise "
          f"{out['sens']['p150_batt_pulse']['dT_30s_full']:.2f} K")
    # USABC EV targets (version 2025-10-06): fast charge to 80 % of useable energy in 10 min at 30 C (4.8 C).
    # BYD Short Blade 2.0 200S1P (89.70 kWh, 650 V, 138 Ah, 1.25x BOL DCIR = 0.8125 mOhm):
    E_pack, V_pack = 89.70, 650.0
    P_fc = 0.8 * E_pack / (10 / 60) * 1e3
    I_fc = 4.8 * 138.0
    out["sens"]["usabc_fastcharge"] = dict(P=P_fc, I=I_fc, C_rate=4.8, Q_batt=200 * I_fc ** 2 * (1.25 * 0.65e-3))
    f = out["sens"]["usabc_fastcharge"]
    print(f"USABC 10-min fast charge: {f['P'] / 1e3:.0f} kW, {f['I']:.0f} A ({f['C_rate']:.1f}C), battery I2R heat {f['Q_batt'] / 1e3:.2f} kW")
    # gap width 1 vs 2 mm (55 kW continuous): the 1 mm particle rule (D9) is a minimum; what does the narrower gap buy and cost?
    # h with Nu = 8.235 (uniform flux, both walls; confirmed by CFD case P2v); flow share of a gap +-0.2 mm off: laminar, ~ g^3.
    out["sens"]["gap"] = {}
    for gg in (1e-3, 2e-3):
        bt = battery(Q_BATT_55, T_BIN, g=gg)
        k_f = fluids.props("AC-110", T_BIN + 5)["k"]
        h_q = 8.235 * k_f / (2 * gg)
        out["sens"]["gap"][f"{gg * 1e3:.0f}mm"] = dict(u=bt["u_gap"], Re=bt["Re_gap"], h_H1=h_q, dT_conv_H1=bt["q_face"] / h_q,
                                                      dT_fluid=bt["dT_fluid"], dp_gap=bt["dp_gap"],
                                                      flow_plus=((gg + 2e-4) / gg) ** 3, flow_minus=((gg - 2e-4) / gg) ** 3,
                                                      pack_length_change=200 * (gg - 2e-3))
        r = out["sens"]["gap"][f"{gg * 1e3:.0f}mm"]
        print(f"gap {gg * 1e3:.0f} mm: u {r['u'] * 1e3:.1f} mm/s, Re {r['Re']:.2f}, h(8.235) {r['h_H1']:.0f}, wall-coolant {r['dT_conv_H1']:.2f} K, "
              f"rise {r['dT_fluid']:.1f} K, dp_gap {r['dp_gap']:.1f} Pa, flow +-0.2 mm x{r['flow_plus']:.2f}/x{r['flow_minus']:.2f}")
    for k in ("peak_40_UA250", "peak_40_UA360", "peak_40_UA500", "peak_40_UA1000", "peak_40_eta092", "peak_40_eta092_Tbin35", "peak_40_Tbin35", "peak_40_eta092_UA600", "peak_40_eta93", "peak_40_eta93_relaxed", "peak_40_eta93_UA600", "peak_40_eta94", "peak_40_eta94_relaxed", "peak_40_eta94_UA600"):
        s = out["sens"][k]
        if s is None:
            print(f"sens {k:21s} no feasible split ratio")
            continue
        print(f"sens {k:21s} x* {s['x']:.2f}  Q_rad {s['Q_rad']/1e3:.2f}  Q_ch {s['Q_ch']/1e3:.2f} kW  T_mot_out {s['T_mot_out']:.1f}")
    b = out["best"]["cont_25"]["battery"]
    print(f"battery (cont): h {b['h']:.0f} W/m2K, Re_gap {b['Re_gap']:.1f}, fluid rise {b['dT_fluid']:.1f} K, surface max "
          f"{b['T_surf_max']:.1f} C, dp {b['dp']:.0f} Pa; peak 30 s adiabatic cell rise "
          f"{out['best']['peak_25']['battery']['dT_cell_30s_adiabatic']:.2f} K")
    json.dump(out, open(os.path.join(ROOT, "results", "phase1", "total_design_deprecated", "phase2_loop.json"), "w"), indent=1)
