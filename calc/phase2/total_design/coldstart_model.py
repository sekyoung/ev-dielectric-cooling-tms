"""Cold-start warm-up -20 -> +15 C on the component models.

Lumped balance: pack + circulating AC-110 warm together, no loss to ambient (radiator bypassed by V3, chiller off),
55 kW continuous drive at 90 km/h (6100 rpm), cabin resistance heater 3.7 kW from the battery [S27].
Every heat rate is recomputed at the current temperature T instead of being held at its -20 C value:
  battery  Pack().heat(P_dc + P_cab + P_aux, T): Butler-Volmer law x Arrhenius (factor 4.32 at -20 C, Ea 20.4 kJ/mol)
  motor    Motor("conservative").loss(T, n, T_wind = T_rotor = T + 40 K ASSUMED): copper resistance and magnet flux follow the
           winding/rotor temperature (cold copper: less loss; cold magnets: higher kE, less current)
  inverter Inverter(10 kHz).losses(P_ac, 650 V, T_j = T + 30 K ASSUMED): cold R_DS(on)
  pump     Concentric 200 at the cold hydraulic point cold_point(): (chiller branch open, compressor off, radiator
           bypassed, spray <= 13.8 kPa, outlet <= relief) on the current Phase 2 loop (42-hole ring, 1.0 mm chiller, iso valve),
           boost off (proposed)
Variants: cell resistance rise at -20 C from Yi et al. 2018 (RSC Adv. 8, Table 1, EIS, 1 Ah LFP, vs 20 C):
x3.74 / 5.11 / 6.20 at 100 / 50 / 0 % SOC; the default Ea 20.4 kJ/mol gives x3.75 over 20 -> -20 C, i.e. the full-SOC
case, so Ea is raised on a separate Pack instance to hit x5.11 and x6.20 (more heat: faster warm-up, but less power).
Cabin heater during warm-up 7 kW (Humphries & Loiselle-Lapointe 2026, WEVJ 17:168: heat-pump Model 3 peak 8.75 kW,
4-5 kW mean over the first cycles at -10 C; ANL 2024 program record Table 2: 3.73 kW steady at -17.8 C = the 3.7 kW basis).
Power check: pack current at -20 C and the 25 C rating it needs if the cell's limits fall like the only public LFP map
(EVE LF280 spec v.E, Table 4 / Table 2 at 50 % SOC: 30 s pulse 0.3x, continuous 0.1x of the 25 C value at -20 C).
Where 55 kW breaks the 2.5 V/cell cut-off, a derated warm-up drives at the largest power within it (warmup_derated).
C = pack 200 x 2.48 kg (tab:bat-cell) x 1420 J/kgK + AC-110 34.3 L (loop without the radiator) at the mean temperature.
dT/dt = Q_in(T) / C, integrated with 0.25 K steps.  Writes results/phase2/total_design/coldstart_model.json.
Run: .venv/bin/python calc/phase2/total_design/coldstart_model.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702
import functools
import json
import math
import os

import component_models as CM
import fluids as F
import loop_model as L
import phase2_loop as P2
import small_parts as SP
from p150_duration_model import C_PACK   # one pack heat capacity for both transient models

ROOT = P2.ROOT
T0, T1, P_AC, N = -20.0, 15.0, 55e3, L.rpm(90)
P_CAB, ETA_DCDC = 3700.0, 0.93
pc = F.ac110(0.5 * (T0 + T1))
C_COOL = pc["rho"] * pc["cp"] * 34.3e-3
C = C_PACK + C_COOL
INV = L.INV
T_CFD = 65.0                                  # inlet temperature of the inverter module CFD point


def cold_hydraulics(v, T=T0):
    """Loop dp [Pa] at v [L/min], isothermal at T, boost off: V1 splits so both open branches have equal dp."""
    mu = lambda t: F.props("AC-110", t)["mu"]
    spray = lambda q: L.spray_dp(F.props("AC-110", T)["rho"], q)
    motor_b = lambda q: spray(q) + SP.dp_kv(q, SP.KV_V3, T) + SP.dp_kv(q, SP.KV_V1, T)          # radiator bypassed by V3
    chill_b = lambda q: (L.CH.run("AC-110", T, max(q, 1e-3), T, T_mean=T)["dp"] if q > 0 else 0.0) + SP.dp_kv(q, SP.KV_V1, T)
    lo, hi = 0.0, 1.0
    for _ in range(50):
        x = 0.5 * (lo + hi)
        lo, hi = (x, hi) if motor_b(x * v) < chill_b((1 - x) * v) else (lo, x)
    x = 0.5 * (lo + hi)
    bat32 = P2.battery(0.0, P2.T_BIN, v=v)["dp"]                       # manifold + gaps are laminar: scale with mu (32 C basis)
    dp = dict(battery=bat32 * mu(T) / mu(32.0),
              inverter_core=L.DP_CORE * (v / P2.V) * mu(T) / mu(T_CFD),   # shortcut: CFD dp scaled as fully
              inverter_manifold=P2.DP_INV_MAN * (v / P2.V) ** 2,                                # laminar (upper bound); cold CFD if it matters
              piping=P2.piping(T, v)["dp"], filter=SP.dp_filter(v, T)[0], strainer=SP.dp_f1(v, T),
              iso_valve=SP.dp_kv(v, SP.KV_ISO_P1, T), branch=motor_b(x * v))
    tot = sum(dp.values())
    dp.update(motor_spray=spray(x * v), chiller_branch=chill_b((1 - x) * v), total=tot, outlet=tot - dp["strainer"])
    return x, dp


@functools.lru_cache(maxsize=None)
def cold_point(T=T0):
    """Largest P1 flow <= 10 L/min with motor spray <= 13.8 kPa, pump outlet <= relief and speed <= 3500 rpm at T."""
    def checks(v):
        x, dp = cold_hydraulics(v, T)
        p = L.PUMP.power(v, dp["total"], "AC-110", T)
        return x, dp, p, dict(flow_cap=v <= P2.V + 1e-9, motor_spray=dp["motor_spray"] <= P2.DP_DOE,
                              p_relief=dp["outlet"] <= SP.P_RELIEF, pump_speed=p["feasible"])
    lo, hi = 0.5, P2.V
    if all(checks(hi)[3].values()):
        lo = hi
    for _ in range(50):
        m = 0.5 * (lo + hi)
        lo, hi = (m, hi) if all(checks(m)[3].values()) else (lo, m)
    x, dp, p, ok = checks(lo)
    assert all(ok.values()), f"no cold point: {ok}"
    binding = [k for k, v in checks(min(lo + 0.01, P2.V + 0.01))[3].items() if not v]
    # motor-side flow the 13.8 kPa spray cap alone would allow through this ring at T
    cap = L.A_SPRAY * P2.CD_NOZ * math.sqrt(2 * P2.DP_DOE / F.props("AC-110", T)["rho"]) / P2.LPM
    return dict(T=T, V_lpm=lo, x_motor=x, V_motor=x * lo, V_chiller=(1 - x) * lo, dp=dp, pump=p, W_pump=p["P_el"], binding=binding,
                n_holes=L.N_HOLES, V_motor_spray_cap=cap, spray_cap_binds="motor_spray" in binding,
                nu_cSt=F.props("AC-110", T)["nu"] * 1e6)


def pack_with(r20):
    """Separate Pack whose R(-20 C)/R(20 C) = r20 (Ea set on its own cell instance; L.PACK stays default)."""
    p = CM.Pack()
    p.cell.EA = math.log(r20) * 8.314 / (1 / 253.15 - 1 / 293.15)
    return p


def p_max(pack, T, soc=0.5, v_cut=None):
    """Deliverable pack power [W] at T: the lower of the matched-load maximum and the cell cut-off (steady R0 + R1)."""
    c = pack.cell
    vc = c.V_CUT if v_cut is None else v_cut
    V, R = pack.NS * c.ocv(soc), pack.NS * (c.R0 + c.R1) * c.rfac(T)
    I = min(V / (2 * R), (V - pack.NS * vc) / R)
    return I * (V - I * R)


def rates(T, dT_wind=40.0, dT_j=30.0, pack=L.PACK, p_cab=P_CAB, p_ac=P_AC, q_volt=False):
    Pm = 0.9 * p_ac
    for _ in range(30):
        Pm = p_ac - float(L.MOT.loss(Pm / (N * CM.RPM), N, T_wind=T + dT_wind, T_rotor=T + dT_wind))
    Qm = p_ac - Pm
    Qi = INV.losses(p_ac, 650.0, T + dT_j)["Q"]
    P_bat = p_ac + Qi + p_cab + cold_point()["W_pump"] / ETA_DCDC
    b = pack.heat(P_bat, T=T)
    # q_volt: voltage-consistent heat I (V_ocv - V_term) of the same pack (lower than the Stage 1 heat law; stage 6b F08)
    Qb = b["I"] * (pack.NS * pack.cell.ocv(0.5) - b["V_term"]) if q_volt else b["Q"]
    return dict(Q_mot=Qm, Q_inv=Qi, Q_batt=Qb, Q_in=Qm + Qi + Qb, P_bat=P_bat, I=b["I"])


def warmup(**kw):
    T, t, dT, trace = T0, 0.0, 0.25, []
    while T < T1:
        r = rates(T + dT / 2, **kw)
        t += C * dT / r["Q_in"]
        if abs((T - T0) % 5) < 1e-9:
            trace.append(dict(T=T, t_min=t / 60, **{k: v for k, v in r.items()}))
        T += dT
    return t / 60, trace


def p_ac_max(T, pack=L.PACK, **kw):
    """Largest drive power <= P_AC whose battery draw stays within p_max (2.5 V/cell cut-off) at T (bisection)."""
    lo, hi = 0.0, P_AC
    for _ in range(40):
        m = 0.5 * (lo + hi)
        try:
            ok = rates(T, pack=pack, p_ac=m, **kw)["P_bat"] <= p_max(pack, T)
        except ValueError:                                   # beyond the matched-load maximum
            ok = False
        lo, hi = (m, hi) if ok else (lo, m)
    return lo


def warmup_derated(**kw):
    """Drive at the largest power the pack gives within the
    cut-off, up to 55 kW (a BMS power limit; real BMS keep a margin, so slightly lower and longer).  Returns drive power
    at -20 C [W], minutes until the full 55 kW, minutes to 15 C."""
    T, t, dT, P0, t_full = T0, 0.0, 0.25, None, None
    while T < T1:
        Tm = T + dT / 2
        p = p_ac_max(Tm, **kw)
        P0 = p if P0 is None else P0
        if t_full is None and p >= 0.999 * P_AC:
            t_full = t
        t += C * dT / rates(Tm, p_ac=p, **kw)["Q_in"]
        T += dT
    return P0, (t_full if t_full is not None else t) / 60, t / 60


if __name__ == "__main__":
    COLD = cold_point()
    W_PUMP = COLD["W_pump"]
    out = dict(C_pack=C_PACK, C_cool=C_COOL, W_pump=W_PUMP, cold_point=COLD, cases={})
    d = COLD["dp"]
    print(f"cold point -20 C: {COLD['V_lpm']:.2f} L/min (motor {COLD['V_motor']:.2f}, chiller {COLD['V_chiller']:.2f}), head "
          f"{d['total']/1e3:.1f} kPa, outlet {d['outlet']/1e3:.1f} kPa, spray {d['motor_spray']/1e3:.2f} kPa (cap flow "
          f"{COLD['V_motor_spray_cap']:.1f} L/min), binding {COLD['binding']}, {COLD['pump']['n']:.0f} rpm, {W_PUMP:.1f} W")
    print("  dp [kPa]: " + ", ".join(f"{k} {v/1e3:.2f}" for k, v in d.items()))
    for lab, kw in {"base (winding +40 K, Tj +30 K)": {}, "winding +20 K": dict(dT_wind=20.0),
                    "winding +60 K": dict(dT_wind=60.0), "R x5.11 (Yi 2018, 50 % SOC)": dict(pack=pack_with(5.11)),
                    "R x6.20 (Yi 2018, 0 % SOC)": dict(pack=pack_with(6.20)), "cabin heater 7 kW": dict(p_cab=7000.0),
                    "R x6.20 + heater 7 kW": dict(pack=pack_with(6.20), p_cab=7000.0)}.items():
        pk = kw.get("pack", L.PACK)
        pm = p_max(pk, T0)
        P_need = rates(T1, **kw)["P_bat"]
        T_ok = next((T for T in [T0 + 0.25 * i for i in range(141)] if p_max(pk, T) >= 1.01 * P_need), None)
        flag = "" if T_ok == T0 else f" | BELOW 2.5 V/cell CUT-OFF: max {pm/1e3:.1f} kW at -20 C, {P_need/1e3:.1f} kW from {T_ok} C"
        der = None
        if T_ok != T0:
            P0, tf, tw = warmup_derated(**kw)
            der = dict(P_drive_m20=P0, full_power_after_min=tf, warmup_min=tw)
            flag += (f"\n{'':34s}derated drive: {P0/1e3:.1f} kW at -20 C, full 55 kW after {tf:.1f} min, "
                     f"15 C after {tw:.1f} min")
        try:
            tmin, trace = warmup(**kw)
        except ValueError as e:                              # beyond the matched-load maximum: no warm-up at this power
            out["cases"][lab] = dict(warmup_min=None, P_max_m20=pm, P_need=P_need, T_deliverable=T_ok, derated=der)
            print(f"{lab:32s}: NOT DELIVERABLE ({e}){flag}")
            continue
        r0, r1 = rates(T0, **kw), rates(T1, **kw)
        c0 = r0["I"] / CM.Cell.Q_AH
        out["cases"][lab] = dict(warmup_min=tmin, trace=trace, I_m20=r0["I"], C_m20=c0, P_max_m20=pm, P_need=P_need,
                                 T_deliverable=T_ok, need_25C_C_pulse=c0 / 0.3, need_25C_C_cont=c0 / 0.1, derated=der,
                                 heat_m20={k: r0[k] for k in ("Q_batt", "Q_mot", "Q_inv")},
                                 heat_15={k: r1[k] for k in ("Q_batt", "Q_mot", "Q_inv")})
        print(f"{lab:32s}: warm-up {tmin:5.1f} min | at -20 C: batt {r0['Q_batt']/1e3:.2f} mot {r0['Q_mot']/1e3:.2f} "
              f"inv {r0['Q_inv']/1e3:.2f} kW, {r0['P_bat']/1e3:.1f} kW (max {pm/1e3:.0f}) at {r0['I']:.0f} A = {c0:.2f} C (EVE-like map needs "
              f"{c0/0.3:.1f} C pulse / {c0/0.1:.1f} C cont. at 25 C) | at 15 C: batt {r1['Q_batt']/1e3:.2f} mot "
              f"{r1['Q_mot']/1e3:.2f} inv {r1['Q_inv']/1e3:.2f} kW{flag}")
    # Stage 6b F08: base case with the voltage-consistent battery heat (warm-up is longer: the Stage 1 law is the larger)
    tv, _ = warmup(q_volt=True)
    rv = rates(T0, q_volt=True)
    out["warmup_volt_heat"] = dict(warmup_min=tv, Q_batt_m20=rv["Q_batt"], Q_batt_m20_stage1=rates(T0)["Q_batt"],
                                   rise_vs_base=tv / out["cases"]["base (winding +40 K, Tj +30 K)"]["warmup_min"] - 1)
    print(f"voltage-consistent battery heat: warm-up {tv:.1f} min, Q_batt at -20 C {rv['Q_batt']/1e3:.2f} kW "
          f"(Stage 1 law {out['warmup_volt_heat']['Q_batt_m20_stage1']/1e3:.2f} kW), {100*out['warmup_volt_heat']['rise_vs_base']:+.0f} %")
    old_w = {k: v["warmup_min"] for k, v in json.load(open(projpaths.res("power_chain.json")))["cold_m20"].items()}
    print(f"C = {C/1e3:.0f} kJ/K (pack {C_PACK/1e3:.0f} + coolant {C_COOL/1e3:.0f}); pump {W_PUMP:.0f} W; "
          f"prototype record: {old_w['R_wu2021']:.0f} min ({min(old_w.values()):.0f}-{max(old_w.values()):.0f})")
    # Cold cut-off voltage sensitivity at -20 C (50 % SOC, default pack)
    c0 = L.PACK.cell
    V_ocv = L.PACK.NS * c0.ocv(0.5)
    R_m20 = L.PACK.NS * (c0.R0 + c0.R1) * c0.rfac(T0)
    P_need_m20 = rates(T0)["P_bat"]
    I_need_m20 = (V_ocv - math.sqrt(V_ocv ** 2 - 4 * R_m20 * P_need_m20)) / (2 * R_m20)
    V_cell_need = (V_ocv - I_need_m20 * R_m20) / L.PACK.NS
    out["cutoff_sensitivity"] = dict(
        T_C=T0, soc=0.5, P_need_m20_W=P_need_m20, I_need_m20_A=I_need_m20, V_cell_at_Pneed_V=V_cell_need,
        P_max_by_Vcut_W={f"{vc:.1f}V": p_max(L.PACK, T0, soc=0.5, v_cut=vc) for vc in (2.5, 2.2, 2.0)},
    )
    print(f"cut-off check at -20 C: P_need {P_need_m20/1e3:.2f} kW -> {V_cell_need:.3f} V/cell; "
          + ", ".join(f"{k}: {v/1e3:.1f} kW" for k, v in out["cutoff_sensitivity"]["P_max_by_Vcut_W"].items()))
    projpaths.dump(out, os.path.join(ROOT, "results", "phase2", "total_design", "coldstart_model.json"))
    print("-> results/phase2/total_design/coldstart_model.json")
