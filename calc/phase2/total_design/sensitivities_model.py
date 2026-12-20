"""Targeted review sensitivities on the Phase 2 loop and chiller models.

Three small checks kept separate from loop_model.py so the baseline model stays untouched:
  (a) shaft_power_sensitivity()       100 kW and 150 kW at the motor SHAFT (P_ac ~ 111 / 166 kW) at 40 C
                                      (and 25 C): does the 30 C battery inlet still close, chiller margin / held inlet?
  (b) condenser_preheat_sensitivity() radiator air inlet preheated by the A/C condenser by 0, 5, 10, 14.5 K
                                      at the 100 kW / 40 C sizing point: chiller duty, margin, break-even preheat, held inlet.
  (c) chiller_viscosity_sensitivity() chiller Q_max at the sizing point (Re ~ 12) with the Sieder-Tate
                                      (mu/mu_w)^0.14 and Martin (mu/mu_w)^(1/6) wall-viscosity factors, plus a laminar
                                      Leveque check and Martin (1996) validity notes.
  (d) t_bin_sweep()                   battery-inlet target 30/33/35/38 C at the sizing point, default and (child process)
                                      pessimistic models.

Writes results/phase2/total_design/sensitivities_model.json.
Run: .venv/bin/python calc/phase2/total_design/sensitivities_model.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702
import json
import math
import os
import subprocess
import sys

import component_models as CM
import fluids as F
import loop_model as L
import p150_duration_model as PD
import reliability_model as R

ROOT = projpaths.ROOT


def shaft_power_sensitivity():
    """Evaluate 100 kW and 150 kW at the motor SHAFT (120 km/h, 8130 rpm) at 40 C (and 25 C)."""
    n120 = L.rpm(120.0)
    out = {}
    for lab, P_sh, P_bat_mode in (("100kW_shaft", 100e3, "same"), ("150kW_shaft", 150e3, "cont55")):
        m = L.MOT.at_power(P_sh, n120)
        P_ac = P_sh + m["loss"]
        P_bat = P_ac if P_bat_mode == "same" else 55e3
        case = dict(P=P_ac, v_kmh=120.0, P_heat_basis=P_bat)
        rows = {}
        for Ta in (40.0, 25.0):
            b = L.best(case, Ta)[0]
            closes = bool(b is not None and b["feasible"] and not b.get("relaxed"))
            entry = dict(
                P_shaft_W=P_sh, P_ac_W=P_ac, P_bat_basis_W=P_bat, T_amb=Ta,
                motor_within_peak=m["within_peak"], closes_30C=closes,
            )
            if b is not None:
                assert abs(b["balance_err"]) < 0.01, f"{lab}_{Ta}: balance err {b['balance_err']:.3%}"
                entry.update(
                    Q_tot=b["Q_tot"], Q_mot=b["Q_mot"], Q_inv=b["Q_inv"], Q_batt=b["Q_batt"],
                    Q_rad=b["Q_rad"], Q_ch=b["Q_ch"], Q_ch_max=b["Q_ch_max"],
                    chiller_margin=(b["Q_ch_max"] / b["Q_ch"] - 1.0) if b["Q_ch"] > 0 else None,
                    shortfall_W=max(0.0, b["Q_ch"] - b["Q_ch_max"]),
                    W_aux=b["W_aux"], Tj_inv=b["Tj_inv"], T_mot_out=b["T_mot_out"],
                    T_inv_in=b["T_inv_in"], x=b["x"], V_boost=b["V_boost"], V_battery=b["V_battery"],
                    balance_err=b["balance_err"],
                )
            if not closes:
                th, rh = R.held(case, Ta)
                entry["held"] = None if rh is None else dict(
                    T_bat_in=th, T_inv_in=rh["T_inv_in"], Tj=rh["Tj_inv"], T_mot_out=rh["T_mot_out"],
                    W_aux=rh["W_aux"], **PD.cell_core(rh, th))
            rows[str(int(Ta))] = entry
        out[lab] = rows
    return out


def condenser_preheat_sensitivity():
    """Radiator inlet air preheated by dT_air = 0, 5, 10, 14.5 K at the sizing point (100 kW / 40 C)."""
    C_air_full = CM.AIR["OK-ELD 4.5"] / 3600.0 * CM.RHOA * CM.CPA
    C_air_phi06 = 0.6 * C_air_full
    b0 = L.best("peak", 40.0, dT_rad_air=0.0)[0]
    Q_cond_0 = b0["Q_ch"] + b0["W_comp"]

    # Bisection for max tolerable preheat before chiller margin hits zero at T_bat_in = 30 C
    lo, hi = 0.0, 20.0
    for _ in range(30):
        mid = 0.5 * (lo + hi)
        bm = L.best("peak", 40.0, dT_rad_air=mid)[0]
        if bm is not None and bm["feasible"] and not bm.get("relaxed"):
            lo = mid
        else:
            hi = mid

    sweeps = {}
    for dT in (0.0, 5.0, 10.0, 14.5):
        b = L.best("peak", 40.0, dT_rad_air=dT)[0]
        closes = bool(b is not None and b["feasible"] and not b.get("relaxed"))
        if b is None:
            sweeps[f"{dT:g}K"] = None
            continue
        assert abs(b["balance_err"]) < 0.01, f"preheat {dT}: balance err {b['balance_err']:.3%}"
        row = dict(
            dT_air_K=dT, T_rad_air_C=40.0 + dT, closes_30C=closes,
            Q_rad=b["Q_rad"], Q_ch=b["Q_ch"], Q_ch_max=b["Q_ch_max"],
            chiller_margin=b["Q_ch_max"] / b["Q_ch"] - 1.0,
            shortfall_W=max(0.0, b["Q_ch"] - b["Q_ch_max"]),
            W_aux=b["W_aux"], W_comp=b["W_comp"], x=b["x"], V_boost=b["V_boost"],
            T_mot_out=b["T_mot_out"], Tj_inv=b["Tj_inv"], balance_err=b["balance_err"],
        )
        if not closes:
            th, rh = R.held("peak", 40.0, kw=dict(dT_rad_air=dT))
            row["held"] = None if rh is None else dict(
                T_bat_in=th, T_inv_in=rh["T_inv_in"], Tj=rh["Tj_inv"], T_mot_out=rh["T_mot_out"],
                W_aux=rh["W_aux"], **PD.cell_core(rh, th))
        sweeps[f"{dT:g}K"] = row

    return dict(
        C_air_full_WK=C_air_full, C_air_phi06_WK=C_air_phi06,
        Q_cond_sizing_W=Q_cond_0,
        dT_cond_full_K=Q_cond_0 / C_air_full, dT_cond_phi06_K=Q_cond_0 / C_air_phi06,
        dT_air_max_30C_K=lo,
        points=sweeps,
    )


def _chiller_visc_run(ch, fluid, T_in, V_lpm, T_evap, visc_exp):
    """Evaluate Chiller `ch` with a wall-viscosity factor (mu / mu_w)^visc_exp, solving T_w self-consistently."""
    Tm = 0.5 * (T_in + T_evap + 10.0)
    p = F.props(fluid, Tm)
    n_ch = max(1, (ch.N - 1) // 2)
    vdot = V_lpm * CM.LPM
    u = vdot / (n_ch * ch.W * ch.B)
    Re = p["rho"] * u * ch.dh / p["mu"]
    xi = ch.martin(Re)
    Nu0 = 0.122 * p["Pr"] ** (1.0 / 3.0) * (xi * Re ** 2 * math.sin(2.0 * ch.PHI)) ** 0.374
    h0 = Nu0 * p["k"] / ch.dh
    R_other = ch.T_PL / ch.K_PL + 1.0 / ch.H_REF
    Tw = T_evap + 5.0
    fac = 1.0
    for _ in range(25):
        mu_w = F.props(fluid, Tw)["mu"]
        fac = (p["mu"] / mu_w) ** visc_exp if visc_exp else 1.0
        h = h0 * fac
        Tw = T_evap + (Tm - T_evap) * R_other / (1.0 / h + R_other)
    A = 2 * n_ch * ch.L * ch.W * ch.ENL
    UA = A / (1.0 / h + R_other)
    C = vdot * p["rho"] * p["cp"]
    eps = 1.0 - math.exp(-UA / C)
    Q = eps * C * (T_in - T_evap)
    return dict(
        visc_exp=visc_exp, Tm_C=Tm, Tw_C=Tw, Re=Re, Pr=p["Pr"], xi=xi,
        mu_mPa_s=p["mu"] * 1e3, mu_w_mPa_s=F.props(fluid, Tw)["mu"] * 1e3,
        visc_factor=fac, Nu=Nu0 * fac, h=h, UA=UA, NTU=UA / C, eps=eps, Q_max=Q,
        oil_res_frac=(1.0 / h) / (1.0 / h + R_other),
    )


def chiller_viscosity_sensitivity():
    """Chiller Q_max at the sizing point with (mu/mu_w)^0.14 (Sieder-Tate), (mu/mu_w)^(1/6) (Martin 1996),
    and a thermally developing laminar flat-plate Leveque check at Re ~ 12."""
    b = L.best("peak", 40.0)[0]
    T_in, V_ch, Q_req, T_evap = b["T_inv_out"], b["V_chiller"], b["Q_ch"], L.T_EVAP_MIN
    ch = L.CH
    base = _chiller_visc_run(ch, "AC-110", T_in, V_ch, T_evap, 0.0)
    st14 = _chiller_visc_run(ch, "AC-110", T_in, V_ch, T_evap, 0.14)
    m16 = _chiller_visc_run(ch, "AC-110", T_in, V_ch, T_evap, 1.0 / 6.0)
    assert abs(base["Q_max"] / ch.run("AC-110", T_in, V_ch, T_evap)["Q"] - 1) < 1e-9, "_chiller_visc_run base differs from Chiller.run"

    # Thermally developing laminar parallel-plate (Leveque) check at the same Re, Pr, dh, L (no chevron enhancement)
    p = F.props("AC-110", base["Tm_C"])
    n_ch = max(1, (ch.N - 1) // 2)
    C = V_ch * CM.LPM * p["rho"] * p["cp"]
    Gz_inv = ch.L / (ch.dh * base["Re"] * p["Pr"])
    Nu_lam0 = (7.54 ** 3 + (1.841 * Gz_inv ** (-1.0 / 3.0)) ** 3) ** (1.0 / 3.0)
    Nu_lam14 = Nu_lam0 * st14["visc_factor"]
    h_lam = Nu_lam14 * p["k"] / ch.dh
    A = 2 * n_ch * ch.L * ch.W * ch.ENL
    UA_lam = A / (1.0 / h_lam + ch.T_PL / ch.K_PL + 1.0 / ch.H_REF)
    Q_lam = (1.0 - math.exp(-UA_lam / C)) * C * (T_in - T_evap)
    # the same blend on a flat 1 mm channel (D_h = 2B, no 1.17 area enlargement): the smooth-channel lower estimate (review 1220 R3-07)
    dh_f = 2 * ch.B
    Re_f = base["Re"] * dh_f / ch.dh
    Nu_f = (7.54 ** 3 + (1.841 * (ch.L / (dh_f * Re_f * p["Pr"])) ** (-1.0 / 3.0)) ** 3) ** (1.0 / 3.0) * st14["visc_factor"]
    UA_f = 2 * n_ch * ch.L * ch.W / (dh_f / (Nu_f * p["k"]) + ch.T_PL / ch.K_PL + 1.0 / ch.H_REF)
    Q_f = (1.0 - math.exp(-UA_f / C)) * C * (T_in - T_evap)

    w_cal = ch.run("WEG", 35.0, 10.0, 5.0)
    for d in (base, st14, m16):
        d["dQ_pct_vs_default"] = 100.0 * (d["Q_max"] / base["Q_max"] - 1.0)
        d["sizing_margin_pct"] = 100.0 * (d["Q_max"] / Q_req - 1.0)
        d["closes_sizing"] = bool(d["Q_max"] >= Q_req)

    return dict(
        sizing_point=dict(T_in_C=T_in, V_ch_Lpm=V_ch, T_evap_C=T_evap, Q_req_W=Q_req, N=ch.N, B_mm=ch.B * 1e3),
        default_martin=base,
        sieder_tate_0p14=st14,
        martin_0p167=m16,
        laminar_flat_plate_leveque_0p14=dict(
            Gz_inv=Gz_inv, Nu=Nu_lam14, h=h_lam, UA=UA_lam, Q_max=Q_lam,
            dQ_pct_vs_default=100.0 * (Q_lam / base["Q_max"] - 1.0),
            sizing_margin_pct=100.0 * (Q_lam / Q_req - 1.0),
            closes_sizing=bool(Q_lam >= Q_req),
        ),
        laminar_flat_channel_leveque_0p14=dict(
            D_h=dh_f, Re=Re_f, Nu=Nu_f, UA=UA_f, Q_max=Q_f,
            dQ_pct_vs_default=100.0 * (Q_f / base["Q_max"] - 1.0),
            sizing_margin_pct=100.0 * (Q_f / Q_req - 1.0),
            closes_sizing=bool(Q_f >= Q_req),
        ),
        weg_calibration_Re=w_cal["Re"],
        martin_validity_note=(
            f"AC-110 sizing Re = {base['Re']:.1f} (Pr = {base['Pr']:.0f}) vs WEG rating Re = {w_cal['Re']:.0f}; "
            "Martin (1996) builds xi from Focke's 'laminar, with vortices' correlation, vortices from Re ~ 20, so Re ~ 11-14 "
            "is extrapolated below that regime, while the 0.374 exponent is steeper than the laminar Leveque 1/3."
        ),
    )


def motor_speed_sensitivity():
    """Gear-ratio sensitivity at 120 km/h (fixed shaft power 100/150 kW, tab:gear) and 100 kW at 90 km/h (sec:chain)."""
    r_tyre = L.R_TYRE
    ratios = (7.17, 8.28, 9.07)
    ref_n = 120.0 / 3.6 / r_tyre * 60.0 / (2.0 * math.pi) * 9.07
    ref_100 = L.MOT.at_power(100e3, ref_n)["loss"]
    ref_150 = L.MOT.at_power(150e3, ref_n)["loss"]
    gear_rows = []
    for G in ratios:
        n = 120.0 / 3.6 / r_tyre * 60.0 / (2.0 * math.pi) * G
        l100 = L.MOT.at_power(100e3, n)["loss"]
        l150 = L.MOT.at_power(150e3, n)["loss"]
        v_top = 10000.0 / (1.0 / 3.6 / r_tyre * 60.0 / (2.0 * math.pi) * G)
        gear_rows.append(dict(
            ratio=G, n_rpm_120kmh=n, loss_100kW_shaft_W=l100, loss_150kW_shaft_W=l150,
            dloss_100kW_pct=100.0 * (l100 / ref_100 - 1.0),
            dloss_150kW_pct=100.0 * (l150 / ref_150 - 1.0),
            top_speed_10krpm_kmh=v_top,
        ))
    m90 = L.motor(100e3, L.rpm(90.0))
    m120 = L.motor(100e3, L.rpm(120.0))
    return dict(
        gear_ratios_120kmh_fixed_shaft=gear_rows,
        p100_ac_90kmh=dict(n_rpm=m90["n"], eta=m90["eta"], loss_W=m90["Q"], P_mech_W=m90["P_mech"]),
        p100_ac_120kmh=dict(n_rpm=m120["n"], eta=m120["eta"], loss_W=m120["Q"], P_mech_W=m120["P_mech"]),
    )


T_BIN_SWEEP = (30.0, 33.0, 35.0, 38.0)


def t_bin_sweep():
    """Battery-inlet target 30/33/35/38 C at the sizing point (100 kW, 40 C) on the models in force (review 1220 Q1).
    A target the loop cannot close is reported with its shortfall and the lowest inlet it holds (reliability_model.held)."""
    rows, held = {}, None
    for t in T_BIN_SWEEP:
        b = L.best("peak", 40.0, t_bin=t)[0]
        closes = bool(b is not None and b["feasible"] and not b.get("relaxed"))
        e = dict(t_bin=t, closes=closes, shortfall_W=max(0.0, b["Q_ch"] - b["Q_ch_max"]) if b else None)
        if not closes:
            if held is None:
                held = R.held("peak", 40.0)
            t, b = held
            e["held_T_bat_in"] = t
        if b is not None:
            e.update(W_aux=b["W_aux"], Q_ch=b["Q_ch"], Q_ch_max=b["Q_ch_max"],
                     chiller_margin=(b["Q_ch_max"] / b["Q_ch"] - 1.0) if b["Q_ch"] > 0 else None,
                     T_mot_out=b["T_mot_out"], T_inv_in=b["T_inv_in"], Tj=b["Tj_inv"], P_ac=L.case_of("peak")["P"],
                     **PD.cell_core(b, t))
        rows[f"{e['t_bin']:.0f}"] = e
    return rows


def hv_wiring_sensitivity():
    """Estimated HV harness & pack-part heat (tab:hv, sec:loads-hv) and 662 A fast-charge adiabatic cable rise (app:sys-aux)."""
    rho_20, alpha_cu = 1.724e-8, 0.00393
    rho_90 = rho_20 * (1.0 + alpha_cu * (90.0 - 20.0))
    rho_mass, cp_cu = 8960.0, 385.0
    R_dc = rho_90 * 6.0 / 50e-6       # 2 x 3 m of 50 mm^2
    R_ac = rho_90 * 1.0 / 35e-6       # per phase: 1 m of 35 mm^2 (3 phases)
    R_pack = 200 * 20e-6 + 2 * 0.2e-3 + 0.3e-3 + 4 * 0.05e-3   # 4.9 mOhm
    loop_best = json.load(open(os.path.join(ROOT, "results", "phase2", "total_design", "loop_model.json")))["best"]
    drive = {}
    for lab, key, P_ac in (("55kW", "cont_40", 55e3), ("100kW", "peak_40", 100e3), ("150kW", "p150_40", 150e3)):
        b = loop_best[key]
        iv = L.INV.operate(P_ac, b["T_inv_in"])
        I_dc = L.PACK.heat(P_ac + iv["Q"], T=25.0)["I"]
        I_ac = iv["I_pk"] / math.sqrt(2.0)
        q_dc = I_dc ** 2 * R_dc
        q_ac = 3.0 * I_ac ** 2 * R_ac
        q_pk = I_dc ** 2 * R_pack
        q_tot = q_dc + q_ac + q_pk
        drive[lab] = dict(
            I_dc_A=I_dc, I_ac_rms_A=I_ac, Q_dc_W=q_dc, Q_ac_W=q_ac, Q_pack_parts_W=q_pk,
            Q_total_W=q_tot, frac_of_loop_heat=q_tot / b["Q_tot"],
        )
    I_fc, L_fc, t_fc = 662.0, 4.0, 600.0   # 2 x 2 m, 10 min
    fc_cables = {}
    for lab, A_m2 in (("1x95mm2", 95e-6), ("2x95mm2", 190e-6), ("2x120mm2", 240e-6)):
        q_w = I_fc ** 2 * (rho_90 * L_fc / A_m2)
        dT_k = q_w * t_fc / (rho_mass * A_m2 * L_fc * cp_cu)
        fc_cables[lab] = dict(A_per_pole_mm2=A_m2 * 1e6, Q_W=q_w, dT_adiabatic_600s_K=dT_k)
    return dict(
        rho_Cu_20C=rho_20, alpha_Cu=alpha_cu, rho_Cu_90C=rho_90, R_dc_ohm=R_dc, R_ac_phase_ohm=R_ac, R_pack_ohm=R_pack,
        drive=drive,
        fast_charge_662A=dict(I_A=I_fc, Q_pack_parts_W=I_fc ** 2 * R_pack, cables=fc_cables),
    )


def main():
    out = dict(
        shaft_power=shaft_power_sensitivity(),
        condenser_preheat=condenser_preheat_sensitivity(),
        chiller_viscosity=chiller_viscosity_sensitivity(),
        motor_speed=motor_speed_sensitivity(),
        hv_wiring=hv_wiring_sensitivity(),
    )
    pr = subprocess.run([sys.executable, os.path.abspath(__file__), "--pessimistic"], capture_output=True, text=True, check=True)
    out["t_bin_sweep"] = dict(default=t_bin_sweep(), pessimistic=json.loads(pr.stdout.strip().splitlines()[-1]))
    print("=== (d) Battery-inlet target sweep, 100 kW / 40 C ===")
    for m, rows in out["t_bin_sweep"].items():
        for k, r in rows.items():
            print(f"  {m:11s} {k} C: closes={r['closes']} " + ("" if r["closes"] else f"(short {r['shortfall_W']/1e3:.2f} kW, holds {r['held_T_bat_in']} C) ")
                  + f"W_aux {r['W_aux']:.0f} W, chiller {r['Q_ch']/1e3:.2f}/{r['Q_ch_max']/1e3:.2f} kW, mot out {r['T_mot_out']:.1f}, "
                  f"core wg {r['T_core_wg']:.1f}, Tj {r['Tj']:.1f}")
    print("=== (a) Shaft power sensitivity ===")
    for lab, rows in out["shaft_power"].items():
        for ta, r in rows.items():
            h = r.get("held")
            hstr = "" if r["closes_30C"] else (
                f" -> held T_bat_in={h['T_bat_in']:.1f} C (core_wg={h['T_core_wg']:.1f} C, mot_out={h['T_mot_out']:.1f} C)"
                if h else f" -> NO STEADY STATE <= {R.CORE_MAX:.0f} C"
            )
            print(f"  {lab:12s} {ta}C: P_ac={r['P_ac_W']/1e3:.2f} kW, Qtot={r['Q_tot']/1e3:.2f} kW, "
                  f"Q_ch={r['Q_ch']/1e3:.2f}/{r['Q_ch_max']/1e3:.2f} kW (margin {r['chiller_margin']*100:+.1f}%), "
                  f"closes_30C={r['closes_30C']}{hstr}")

    cp = out["condenser_preheat"]
    print(f"=== (b) Condenser air preheat sensitivity (Q_cond={cp['Q_cond_sizing_W']/1e3:.2f} kW, "
          f"dT_full={cp['dT_cond_full_K']:.1f} K, max_30C={cp['dT_air_max_30C_K']:.2f} K) ===")
    for k, r in cp["points"].items():
        if r is None:
            print(f"  +{k:5s}: no feasible design at any split")
            continue
        h = r.get("held")
        hstr = "" if r["closes_30C"] else (f" -> held {h['T_bat_in']:.1f} C (core_wg {h['T_core_wg']:.1f} C)" if h else " -> NONE")
        print(f"  +{k:5s} (T_air {r['T_rad_air_C']:4.1f} C): Q_rad={r['Q_rad']/1e3:.2f}, Q_ch={r['Q_ch']/1e3:.2f}/{r['Q_ch_max']/1e3:.2f} kW "
              f"(margin {r['chiller_margin']*100:+.1f}%), closes_30C={r['closes_30C']}{hstr}")

    cv = out["chiller_viscosity"]
    print(f"=== (c) Chiller viscosity-ratio sensitivity (Re={cv['default_martin']['Re']:.1f}, "
          f"WEG Re={cv['weg_calibration_Re']:.0f}) ===")
    for lab in ("default_martin", "sieder_tate_0p14", "martin_0p167", "laminar_flat_plate_leveque_0p14", "laminar_flat_channel_leveque_0p14"):
        r = cv[lab]
        vf = f"fac={r['visc_factor']:.3f} Tw={r['Tw_C']:.1f}C " if "visc_factor" in r else ""
        print(f"  {lab:32s}: {vf}Q_max={r['Q_max']/1e3:.2f} kW ({r['dQ_pct_vs_default']:+.1f}%), margin={r['sizing_margin_pct']:+.1f}%")

    projpaths.dump(out, os.path.join(ROOT, "results", "phase2", "total_design", "sensitivities_model.json"))
    print("-> results/phase2/total_design/sensitivities_model.json")


if __name__ == "__main__":
    if "--pessimistic" in sys.argv:           # child process: the pessimistic set is not undone, so it runs here
        import model_conservatism as MC
        MC.apply_pessimistic()
        print(json.dumps(t_bin_sweep()))
        sys.exit(0)
    main()
