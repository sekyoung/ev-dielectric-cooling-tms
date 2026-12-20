"""Is each component model conservative (biased to more heat / less capacity / more pump work than its evidence), and do the
design conclusions survive a deliberately pessimistic parameter set?  Feeds report/phase2/component_remodel/component_remodel_notes.typ.

Part A, per model against its own source data (no new assumptions):
  motor     default "conservative" loss vs every digitised point of the BW map and of the Remy map; model peak efficiency vs the
            datasheet peaks (95.8 % BW, 94 % Remy); all loss to oil (real motors lose some to air: conservative).
  inverter  switching energies taken at 150 C (largest of 25/125/150 C in the datasheet table); R_DS(on) typical vs the only
            published maximum (3.70 vs 2.75 mOhm at 25 C, x 1.345): effect on the heat.
  battery   model heat vs the energy-balance points; an independent lower bound from the measured surface temperature rise
            (adiabatic, surface <= mean cell temperature: q >= m c dT_s / t); crossover with the prototype basis
            (1.25 x 0.65 mOhm); Arrhenius credit above the 25 C data temperature (NOT conservative: quantified).
  chiller   capacity margin at the sizing point; calibration basis (class mid-point) -> not demonstrably conservative.
  compressor fitted COP vs measured R1234yf EV system COP (Song et al. 2023, Energies 16:8017, Figs. 5c/6b: 50 % load,
            condenser coolant 20/30/40 C; cabin mode 3.52/3.05/2.01, chiller mode 4.20/3.87, inoperable at 40 C).
  radiator  catalogue UA (HYDAC, +-5 %, measured with a mineral test oil thicker than AC-110 -> lower h than in AC-110).
  pumps     model speed / power vs the single spec point.
Part B, the whole loop (calc/phase2/total_design/loop_model.py) with a PESSIMISTIC set applied together:
  motor loss x K = 1.344 (Remy-map level, BW x 1.81: the upper bound of the two maps; at least the extrapolated map-A fit
  outside map A; at the default shaft power, so P_ac grows); inverter R_DS(on) x 1.345 (max) and switching
  energy x 1.3; battery heat x 1.10 and no Arrhenius credit above 25 C; chiller capacity x 0.8 and dp x 1.3; compressor
  COP x 0.8 (model 2.47 vs Song 2.01 at a 40 C sink); AC-110 viscosity x 1.12 ([O26]: the Walther fit reads 12.5 %
  below Kemerli 2025 at 70 C); radiator UA x 0.9; pump slip x 1.5, both friction readings in full and motor+controller 0.75.  Which cases still close, by how much the auxiliary power and temperatures move.
Part C: under the same set, the lowest battery inlet temperature each case can hold (0.5 K steps up to 52 C, USABC
  operating limit), i.e. what a chiller shortfall costs in cell temperature; cell core stored with it
  (p150_duration_model.cell_core).
Writes results/phase2/component_remodel/model_conservatism.json.  Run: .venv/bin/python calc/phase2/component_remodel/model_conservatism.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702
import json
import math
import os

import numpy as np

import component_models as CM
import fluids as F
import loop_model as L
import p150_duration_model as PD    # imported before apply_pessimistic: its constants are the default models'
import phase2_loop as P2
import reliability_model as R

ROOT = L.ROOT
cmj = json.load(open(os.path.join(ROOT, "results", "phase2", "component_remodel", "component_models.json")))


class PessMotor(CM.Motor):
    """Pessimistic motor: default loss x K (Remy-map level, the median map-A/map-B ratio inside both maps); where the point lies
    outside map A's digitised envelope (above 7875 rpm, e.g. the 100 and 150 kW cases at 8133 rpm) at least the map-A fit,
    extrapolated (review 1220 C1).  Set on this instance only."""

    def __init__(self):
        super().__init__("conservative")
        self.c = self.c * CM.MOTOR_FIT["conservative_K"]
        self.remy = CM.Motor("remy")
        self.env_a = np.array(self.remy.env, float).T

    def loss(self, T, n, **kw):
        base = super().loss(T, n, **kw)
        en, eT = self.env_a
        T_, n_ = np.abs(np.asarray(T, float)), np.asarray(n, float)
        out = (n_ < en.min()) | (n_ > en.max()) | (T_ > np.interp(n_, en, eT))
        return np.where(out, np.maximum(base, self.remy.loss(T, n, **kw)), base)


CFD_D, LAW_GAP_150 = (0.085, 0.17), 1.1   # App. D item 4 (one-sided CFD band), tab:inv-loopcheck (150 kW, c24-scaled)


def apply_pessimistic():
    """Switch the loop's component models (calc/phase2/total_design/loop_model.py objects, in place, for this process) to the pessimistic set
    of the safe-use rule: motor loss at the Remy-map level (x K = 1.344, at least the extrapolated map-A fit outside map A, at the
    default shaft power); inverter R_DS(on) x 1.345 (datasheet
    maximum) and switching energy x 1.3; battery heat x 1.10 and no Arrhenius credit above 25 C; chiller capacity x 0.8 and
    dp x 1.3; compressor COP x 0.8 (Song 2023); AC-110 viscosity x 1.12 ([O26]); radiator UA x 0.9; pump slip x 1.5, both friction readings in full and motor+controller 0.75.  Lasts for the whole process and is not undone: only a script that runs in its own process may call it
    (main() below does; the default results are made in other processes).  A second call does nothing.  Then L.best(case, T_amb) as usual.
    Use: check any conclusion that depends on the 30 C battery-inlet target or on a 150 kW steady state."""
    if getattr(L, "PESSIMISTIC", False):
        return
    L.PESSIMISTIC = True
    L.MOT = PessMotor()        # Remy level = BW x K^2 (K = sqrt of the median Remy/BW ratio), map-A fit outside map A; L.case_of keeps the default shaft power
    iv = L.INV
    iv.rc, iv.ea, iv.eb = iv.rc * 1.345, iv.ea * 1.3, iv.eb * 1.3
    cell = L.PACK.cell
    cell.R_h, cell.b_h = cell.R_h * 1.10, cell.b_h * 1.10
    run = L.CH.run

    # only Q and dp are scaled (the loop reads nothing else); T_out, eps, UA of the returned dict stay at the default values
    def run_pess(fluid, T_in, V, T_evap=5.0, T_mean=None):
        r = dict(run(fluid, T_in, V, T_evap, T_mean=T_mean))
        r["Q"], r["dp"] = 0.8 * r["Q"], 1.3 * r["dp"]
        return r
    L.CH.run = run_pess
    cop = L.CH.cop
    L.CH.cop = lambda T_amb, T_evap=5.0, eta_II=None: 0.8 * cop(T_amb, T_evap, eta_II)
    ac = F.ac110

    def ac110_pess(T):                                       # [O26]: 4.34 (Kemerli) / 3.80 cSt (fit) at 70 C = ratio 1.142; x1.12 is a judgement below the full ratio (App. F)
        p = dict(ac(T))
        p["mu"], p["nu"], p["Pr"] = 1.12 * p["mu"], 1.12 * p["nu"], 1.12 * p["Pr"]
        return p
    F.ac110 = ac110_pess
    ua = CM.radiator_ua
    CM.radiator_ua = lambda v: 0.9 * ua(v)
    L.PUMP.K_s, L.PUMP.f_p, L.PUMP.f_c, L.PUMP.eta_mc = L.PUMP.K_s * 1.5, 1.0, 1.0, 0.75


def main():
    out = {}

    # A. motor
    m = CM.Motor("conservative")
    mot = {}
    for src in ("bw", "remy"):
        n, T, eta = CM.digitise_motor_map(src)
        em = m.eta(T, n)
        d = (em - eta) * 100                                    # model - map, %-pt; negative = model less efficient = conservative
        mot[src] = dict(n_points=int(len(n)), frac_conservative=float(np.mean(d <= 0)), mean_dpt=float(d.mean()),
                        p5_dpt=float(np.percentile(d, 5)), p95_dpt=float(np.percentile(d, 95)), max_dpt=float(d.max()))
    grid = [(T, nn) for nn in range(1000, 10001, 250) for T in range(10, 316, 5) if T <= m.T_max(nn, 650.0)]
    mot["peak_eta_model"] = float(max(m.eta(T, nn) for T, nn in grid))
    mot["peak_eta_datasheet"] = dict(bw=0.958, remy=0.94)
    out["motor"] = mot
    print(f"MOTOR conservative vs BW map: {mot['bw']['frac_conservative']*100:.1f} % of {mot['bw']['n_points']} points conservative, "
          f"model - map mean {mot['bw']['mean_dpt']:+.2f} %-pt (p95 {mot['bw']['p95_dpt']:+.2f}); vs Remy map: "
          f"{mot['remy']['frac_conservative']*100:.1f} % conservative, mean {mot['remy']['mean_dpt']:+.2f} %-pt; "
          f"model peak eta {mot['peak_eta_model']*100:.2f} % (datasheets 95.8 / 94)")

    # A. inverter
    inv = L.INV
    E_on = {25: 19.48, 125: 19.85, 150: 20.16}
    E_off = {25: 17.61, 125: 17.95, 150: 18.21}
    b = json.load(open(os.path.join(ROOT, "results", "phase2", "total_design", "loop_model.json")))["best"]["peak_40"]
    T_inv_in = b["T_inv_in"]                                   # sizing-point inverter inlet from the loop (was 37.6 C before D117)
    base = inv.operate(100e3, T_inv_in)
    rc0 = inv.rc.copy()
    inv.rc = rc0 * 1.345
    rmax = inv.operate(100e3, T_inv_in)
    inv.rc = rc0
    out["inverter"] = dict(E_tot_mJ={k: E_on[k] + E_off[k] for k in E_on}, base=dict(Q=base["Q"], Tj=base["Tj"]),
                           rds_max=dict(Q=rmax["Q"], Tj=rmax["Tj"]))
    print(f"INVERTER E_on+E_off at 25/125/150 C: {[round(E_on[k]+E_off[k],2) for k in (25,125,150)]} mJ (model uses 150 C = largest); "
          f"100 kW: typ R_DS {base['Q']/1e3:.2f} kW Tj {base['Tj']:.1f} C -> max R_DS {rmax['Q']/1e3:.2f} kW Tj {rmax['Tj']:.1f} C")

    # A. battery
    cell = L.PACK.cell
    eb = cmj["battery"]["energy_balance"]
    rows = []
    d = CM.digitise_batemo()
    for I, q in zip(eb["I"], eb["q"]):
        rows.append(dict(I=I, q_energy=q, q_model=cell.heat(I, 25.0), dev=cell.heat(I, 25.0) / q - 1))
    ref_E = d["E_Wh"][np.argmin(np.abs(d["P"] - 45))]
    lb = []
    for P, E, t, Ts in zip(d["P"], d["E_Wh"], d["t_s"], d["T_surf"]):
        if 100 < P <= 1700:
            I = cell.Q_AH * 3600 / t
            q_lb = cell.M * cell.CP * (Ts - 25.0) / t           # adiabatic, surface: lower bound of the mean heat
            lb.append(dict(P=P, I=I, q_lower_bound=q_lb, q_model=cell.heat(I, 25.0), ratio=cell.heat(I, 25.0) / q_lb))
    Is = np.linspace(20, 700, 681)
    old = lambda I: 1.25 * 0.65e-3 * I * I
    cross = float(Is[np.argmax([cell.heat(I, 25.0) < old(I) for I in Is])])
    arr32 = cell.rfac(32.0)
    out["battery"] = dict(energy_balance=rows, lower_bound=lb, crossover_with_old_basis_A=cross,
                          arrhenius_32C=arr32, loop_current_100kW=L.PACK.heat(L.heat_loads("peak", b["T_bat_in"], b["V_battery"])["P_dc"], T=b["T_bat_in"] + L.T_CELL_OFS)["I"])
    print("BATTERY model vs energy balance: " + ", ".join(f"{r['I']:.0f} A {r['dev']*100:+.1f} %" for r in rows))
    print("        model / adiabatic lower bound: " + ", ".join(f"{r['I']:.0f} A x{r['ratio']:.2f}" for r in lb))
    print(f"        model >= old 1.25 x 0.65 mOhm basis below {cross:.0f} A per cell (drive: 86-266 A); Arrhenius factor at 32 C x{arr32:.3f} (D119: no credit above 25 C)")

    # A. chiller, radiator, pumps
    out["chiller"] = dict(margin_sizing=b["Q_ch_max"] / b["Q_ch"] - 1, rating_basis="12 kW glycol class mid-point, 10 kPa WEG (survey 5-15)")
    out["radiator"] = dict(tolerance="+-5 % (HYDAC)", oil="catalogue mineral oil thicker than AC-110 -> catalogue h lower")
    out["pump"] = dict(spec_point="D, K_s fitted to the datasheet chart (Spirax S6 at 95 C, D111); slip exponent 0.66 and Wilson torque from Schumacher 2024 (D93)")
    print(f"CHILLER capacity margin at the sizing point {out['chiller']['margin_sizing']*100:.1f} %")
    song = {20: (3.52, 4.20), 30: (3.05, 3.87), 40: (2.01, None)}   # sink C: (cabin, chiller) system COP, Song 2023
    out["compressor"] = {f"{T}C": dict(model=CM.Chiller.cop(T, 5.0), song_cabin=c, song_chiller=h) for T, (c, h) in song.items()}
    print("COMPRESSOR COP model (T_evap 5 C) vs Song 2023 cabin / chiller mode: " + ", ".join(
        f"{k} {v['model']:.2f} vs {v['song_cabin']:.2f}/{v['song_chiller'] if v['song_chiller'] else 'inoperable'}"
        for k, v in out["compressor"].items()))

    # B. pessimistic set through the whole loop
    default = json.load(open(os.path.join(ROOT, "results", "phase2", "total_design", "loop_model.json")))["best"]
    apply_pessimistic()
    pess, unclosed = {}, {}
    print("PESSIMISTIC SET (all at once) vs default:")
    for case in L.CASES:
        for Ta in (25.0, 40.0):
            key = f"{case}_{int(Ta)}"
            (r, rows), o = L.best(case, Ta), default[key]
            if r is None:
                pess[key] = None
                # no split meets the motor limits: the coolest-motor state with only the chiller and motor-outlet limits relaxed
                cand = [x for x in rows if all(v for k, v in x["ok"].items() if k not in ("chiller_cap", "motor_out"))]
                if cand:
                    m = min(cand, key=lambda x: x["T_mot_out"])
                    unclosed[key] = dict(T_mot_out_min=m["T_mot_out"], Tj=m["Tj_inv"], T_inv_in=m["T_inv_in"], Q_tot=m["Q_tot"],
                                         Q_mot=m["Q_mot"], Q_inv=m["Q_inv"], Q_batt=m["Q_batt"], W_aux=m["W_aux"],
                                         short=max(0.0, m["Q_ch"] - m["Q_ch_max"]), x=m["x"], V_boost=m["V_boost"], P_ac=L.case_of(case)["P"])
                    print(f"  {key:14s} no state: coolest motor outlet {m['T_mot_out']:.1f} C (Tj {m['Tj_inv']:.1f}, "
                          f"Q {m['Q_tot']/1e3:.2f} kW, short {unclosed[key]['short']/1e3:.2f} kW)")
                print(f"  {key:14s} no feasible split (default: {'short' if o.get('relaxed') else 'closes'})")
                continue
            sh = max(0.0, r["Q_ch"] - r["Q_ch_max"]) if r.get("relaxed") else 0.0
            pess[key] = dict(Q_tot=r["Q_tot"], Q_mot=r["Q_mot"], Q_inv=r["Q_inv"], Q_batt=r["Q_batt"], W_aux=r["W_aux"],
                             Tj=r["Tj_inv"], T_mot_out=r["T_mot_out"], short=sh, P1_rpm=r["pump"]["n"],
                             P1_rpm_suction=r["pump_suction"]["n"], T_inv_in=r["T_inv_in"],
                             default=dict(Q_tot=o["Q_tot"], W_aux=o["W_aux"], Tj=o["Tj_inv"],
                                          short=max(0.0, o["Q_ch"] - o["Q_ch_max"]) if o.get("relaxed") else 0.0))
            print(f"  {key:14s} Q {r['Q_tot']/1e3:5.2f} kW (default {o['Q_tot']/1e3:5.2f}) aux {r['W_aux']:5.0f} W ({o['W_aux']:5.0f}) "
                  f"Tj {r['Tj_inv']:5.1f} ({o['Tj_inv']:5.1f}) mot out {r['T_mot_out']:5.1f} "
                  f"{'SHORT %.2f kW' % (sh/1e3) if sh else 'closes'}")
    out["pessimistic"] = pess
    out["pessimistic_unclosed"] = unclosed
    # C. the lowest battery inlet each case can hold under the pessimistic set (chiller at capacity),
    # against the cell limits (USABC operating <= 52 C; project cell design limit 65 C core, T6)
    hold = {}
    print("PESSIMISTIC SET: lowest battery inlet that closes (target 30 C):")
    for case in L.CASES:
        for Ta in (25.0, 40.0):
            key = f"{case}_{int(Ta)}"
            t, r = R.held(case, Ta)
            tb = None if r is None else dict(T_bat_in=t, T_inv_in=r["T_inv_in"], Tj=r["Tj_inv"], T_mot_out=r["T_mot_out"],
                                             W_aux=r["W_aux"], P1_rpm=r["pump"]["n"], P1_rpm_suction=r["pump_suction"]["n"],
                                             **PD.cell_core(r, t))
            hold[key] = tb
            print(f"  {key:14s} " + (f"not within {R.CORE_MAX:.0f} C" if tb is None else
                  f"battery inlet {tb['T_bat_in']:.1f} C (inverter in {tb['T_inv_in']:.1f}, Tj {tb['Tj']:.1f}, motor out {tb['T_mot_out']:.1f}, "
                  f"P1 {tb['P1_rpm']:.0f}/{tb['P1_rpm_suction']:.0f} rpm, "
                  f"cell core mean/outlet/weakest gap {tb['T_core']:.1f}/{tb['T_core_hot']:.1f}/{tb['T_core_wg']:.1f})"))
    out["pessimistic_hold"] = hold
    # unclosed pessimistic 150 kW rows (tab:safe / tab:pess-loop)
    t_fail_25 = next(30.0 + 0.5 * i for i in range(45) if L.best("p150", 25.0, t_bin=30.0 + 0.5 * i)[0] is None)
    b_prev_25 = L.best("p150", 25.0, t_bin=t_fail_25 - 0.5)[0] if t_fail_25 > 30.0 else None   # None: no state even at 30 C
    sh_40 = (pess["p150_40"] or unclosed.get("p150_40") or {}).get("short")   # unclosed: shortfall of the coolest-motor state
    out["pessimistic_p150_notes"] = dict(
        p150_25_first_infeasible_t_bin_C=t_fail_25,
        p150_25_last_relaxed_t_bin_C=t_fail_25 - 0.5 if b_prev_25 else None,
        p150_25_last_relaxed_T_mot_out_C=b_prev_25["T_mot_out"] if b_prev_25 else None,
        p150_40_shortfall_W=sh_40,
        p150_40_60s_coolant_rise_K=sh_40 * 60.0 / PD.C_F if sh_40 is not None else None,
    )
    # 150 kW T_j with the one-sided CFD allowance (review 1220 C2): true theta_j = (law theta_j + law gap) / (1 - d),
    # d = 0.085-0.17 (App. D item 4); law gap +1.1 K at 150 kW (c24-scaled, tab:inv-loopcheck); limit T_vj,op 150 C
    tr = json.load(open(os.path.join(ROOT, "results", "phase2", "total_design", "p150_duration_model.json")))["pessimistic_60s"]
    band = {}
    st = {k: pess[f"p150_{k}"] or unclosed.get(f"p150_{k}") for k in ("25", "40")}
    for lab, Tj, Ti in [(f"steady_{k}", st[k]["Tj"], st[k]["T_inv_in"]) for k in ("25", "40") if st[k]] + \
                       [(f"transient60s_{k}", tr[k]["max_Tj"], tr[k]["T_inv_in_at_max_Tj"]) for k in ("25", "40")]:
        lo, hi = (Ti + (Tj - Ti + LAW_GAP_150) / (1 - d) for d in CFD_D)
        band[lab] = dict(Tj_law=Tj, T_inv_in=Ti, Tj_low=lo, Tj_high=hi, margin_to_150_K=150.0 - hi)
    out["p150_tj_cfd_band"] = dict(d=CFD_D, law_gap_K=LAW_GAP_150, points=band)
    print("150 kW T_j with CFD allowance: " + ", ".join(f"{k} {v['Tj_law']:.1f} -> {v['Tj_low']:.1f}-{v['Tj_high']:.1f} C" for k, v in band.items()))
    # D. the 100 kW held states with the Leveque chiller estimate (chevron geometry) instead of the pessimistic x0.8 capacity
    sv = json.load(open(os.path.join(ROOT, "results", "phase2", "total_design", "sensitivities_model.json")))["chiller_viscosity"]
    k_lev = 1.0 + sv["laminar_flat_plate_leveque_0p14"]["dQ_pct_vs_default"] / 100.0
    run08 = L.CH.run
    L.CH.run = lambda *a, **kw: dict(run08(*a, **kw), Q=run08(*a, **kw)["Q"] * k_lev / 0.8)
    lev = {}
    for key, (case, Ta) in {"peak_25": ("peak", 25.0), "peak_40": ("peak", 40.0)}.items():
        t, r = R.held(case, Ta)
        lev[key] = None if r is None else dict(T_bat_in=t, Tj=r["Tj_inv"], T_mot_out=r["T_mot_out"], **PD.cell_core(r, t))
    L.CH.run = run08
    out["pessimistic_hold_leveque"] = dict(capacity_factor=k_lev, points=lev)
    print("PESSIMISTIC + Leveque chiller (x%.3f): " % k_lev + ", ".join(
        f"{k} {v['T_bat_in']:.1f} C core {v['T_core_wg']:.1f} C" if v else f"{k} none" for k, v in lev.items()))
    projpaths.dump(out, os.path.join(ROOT, "results", "phase2", "component_remodel", "model_conservatism.json"))
    print("-> results/phase2/component_remodel/model_conservatism.json")


if __name__ == "__main__":
    projpaths.need_refs("results/phase2/component_remodel/model_conservatism.json", "refs/datasheets", "report/phase1/motor/photos/hvh250_map.png")
    main()
