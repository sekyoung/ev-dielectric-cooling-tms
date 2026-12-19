"""E3 / E4: slot layouts for the hybrid (subcooled R-1336mzz(Z)) M2 plate on ceramic-free Cu 3 mm, at the DOE flow cap.
User 11-09: adopt a variant only if it makes the result more reliable (inside the correlation ranges) and does not harm the
DOE conditions or the performance.

  E2   1 mm slot over each die column, 34 mm long (calc/phase1/inverter_deprecated/e2_hybrid_chf.py)                 slot area 2 x 1 x 34 = 68 mm2
  E3   1 mm slot segments only over the dies, 5 mm long (3 per column)                     slot area 6 x 1 x 5  = 30 mm2
  E4a  jet zone = whole die with one die-sized nozzle, 5 x 5 mm                              slot area 6 x 25     = 150 mm2
  E4b  jet zone = whole die with three 1 mm slots per die at 2 mm pitch, 5 mm long          slot area 6 x 3 x 5  = 90 mm2
Slot velocity U = Q / slot area at Q = 3.33 L/min/module (DOE cap). Same CHF method as E2 (Sung & Mudawar 2006, Eq. 7:
Mudawar & Wadsworth 1991 over the jet footprint, Mudawar & Maddox over the rest; functions from e2_hybrid_chf.py with the
geometry as arguments). Mudawar & Wadsworth unit length per jet: 15 mm cell (E2, E3, E4a), 2 mm pitch (E4b).
Channel velocity: frontal velocity over the full 34 mm lane (as E2, conservative) and, for die-only slots, over the
three 5 mm die bands only (upper bound if the flow stays over the dies). Channel length = (15 mm - jet zone width)/2.
Local check on the 3-D FD base-flux map (CF3), wetted-area basis as in Phase 1.5 (q_wet = q_base h_tp/h_b), and the
flat-surface basis: jet CHF vs the highest flux inside the jet footprints, channel CHF vs the highest flux outside them.
Pressure drop (subcooled liquid at T_in, R-1336mzz(Z) by CoolProp at p_sat(T_sat), mu_l from phase15_r1336.transport_Z):
K_NOZ rho U^2/2 + staggered pin bank (Gaddis-Gnielinski, model.py) over 7.5 mm + K_OUT rho v_out^2/2 at the middle
outlet slot (1 x 34 mm, takes half the module flow). Hydraulic power for the inverter = dp x 10 L/min.
DOE: flow cap, dp <= 10 kPa heat-sink share (13.8 kPa total), passages >= 1 mm, pressure limit (T_sat 63.8 C at 25 psig).
Writes results/phase1/inverter_deprecated/e3_e4_slots.json. Run: .venv/bin/python calc/phase1/inverter_deprecated/e3_e4_slots.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import numpy as np
import CoolProp.CoolProp as CP
import model as M
import correlations as co
import fd_conduction as FD
import e2_hybrid_chf as E

ROOT = projpaths.ROOT
Qv = 10 / 3 * M.LPM
fd = E.FDMAP["CF3"]
q, xc, yc = fd["q_base"], fd["xc_mm"], fd["yc_mm"]
wet = E.pk["CF3"]["wet"]
in_die_y = np.zeros(yc.size, bool)
for y0, y1 in FD.DIES_Y:
    in_die_y |= (yc > y0) & (yc < y1)


def strips(centres, half):
    m = np.zeros(xc.size, bool)
    for c in centres:
        m |= np.abs(xc - c) <= half
    return m


SX = E.P15.SLOTS_X
VARIANTS = {
    "E2": dict(area=2 * 1e-3 * 34e-3, w=1e-3, l=15e-3, zone_w=1e-3, fp=np.outer(strips(SX, 0.5), np.ones(yc.size, bool)),
               band=34e-3),
    "E3": dict(area=6 * 1e-3 * 5e-3, w=1e-3, l=15e-3, zone_w=1e-3, fp=np.outer(strips(SX, 0.5), in_die_y), band=15e-3),
    "E4a": dict(area=6 * 5e-3 * 5e-3, w=5e-3, l=15e-3, zone_w=5e-3, fp=np.outer(strips(SX, 2.5), in_die_y), band=15e-3),
    "E4b": dict(area=6 * 3 * 1e-3 * 5e-3, w=1e-3, l=2e-3, zone_w=5e-3,
                fp=np.outer(strips([c + d for c in SX for d in (-2, 0, 2)], 0.5), in_die_y), band=15e-3),
}
pin = M.circ_pin(E.g["d"])
dT_bulk = E.Q_MOD / (Qv * E.rf * E.cp)
dTsat_dp = (E.Ts + 273.15) * (1 / E.rg - 1 / E.rf) / E.hfg          # Clausius-Clapeyron [K/Pa]
out = dict(Q_lpm=10 / 3, dT_bulk=dT_bulk, Tj_CF3=E.pk["CF3"]["Tj"], variants={})
print(f"DOE cap 3.33 L/min/module; bulk heating {dT_bulk:.1f} K; T_j,max (CF3, all variants) {E.pk['CF3']['Tj']:.1f} C")
print("| variant | U slot [m/s] | in U range | W/(L-W) | dp [kPa] | P_hyd inverter [W] | dT_sub | jet zone (wet / flat) | "
      "channel zone, 34 mm / die band (wet) | limiting (wet) |")
for name, v in VARIANTS.items():
    U = Qv / v["area"]
    l_ch = (15e-3 - v["zone_w"]) / 2
    q_fp = q[v["fp"]].max()
    q_out = q[~v["fp"]].max()
    res = dict(U=U, W_over_LminusW=v["w"] / (v["l"] - v["w"]), q_peak_jet_zone=float(q_fp), q_peak_outside=float(q_out),
               rows=[])
    for dT in (20, 30, 40):
        T_in = E.Ts - dT
        rho = CP.PropsSI("D", "T", T_in + 273.15, "P", E.s["p"], E.Z)
        mu = E.P15.FLUIDS[E.Z]["tr"](T_in)["mu_l"]
        V = (Qv / 4) / (E.HF * 34e-3)
        vmax = co.staggered_vmax(V, pin["w"], E.g["ST"], E.g["SL"])
        dp = (M.K_NOZ * rho * U ** 2 / 2
              + co.gaddis_gnielinski_dp(vmax, pin["Dh"], E.g["ST"], E.g["SL"], 7.5e-3 / E.g["SL"], rho, mu, mu)
              + M.K_OUT * rho * ((Qv / 2) / (1e-3 * 34e-3)) ** 2 / 2)
        dT_out = max(dT - dT_bulk, 0.0)
        qj = E.chf_jet(U, dT, v["w"], v["l"])
        qc34 = E.chf_ch((Qv / 4) / (E.HF * 34e-3), dT_out, l_ch)
        qcb = E.chf_ch((Qv / 4) / (E.HF * v["band"]), dT_out, l_ch)
        row = dict(dT_sub=dT, T_in=T_in, dp=dp, P_hyd=dp * 10 * M.LPM, dTsat_drop=dTsat_dp * dp, q_jet=qj, q_ch34=qc34,
                   q_ch_band=qcb, jet_wet=qj / (q_fp * wet), jet_flat=qj / q_fp, ch34_wet=qc34 / (q_out * wet),
                   chband_wet=qcb / (q_out * wet), ch34_flat=qc34 / q_out)
        row["limiting_wet_cons"] = min(row["jet_wet"], row["ch34_wet"])
        row["limiting_wet_band"] = min(row["jet_wet"], row["chband_wet"])
        res["rows"].append(row)
        print(f"| {name} | {U:.2f} | {'yes' if 1 <= U <= 13 else 'no'} | {v['w'] / (v['l'] - v['w']):.3f} | {dp / 1e3:.2f} | "
              f"{row['P_hyd']:.2f} | {dT} | {row['jet_wet']:.2f} / {row['jet_flat']:.2f} | "
              f"{row['ch34_wet']:.2f} / {row['chband_wet']:.2f} | {row['limiting_wet_cons']:.2f}-{row['limiting_wet_band']:.2f} |")
    out["variants"][name] = res
    print(f"    {name}: peak base flux in jet zones {q_fp / 1e4:.1f}, outside {q_out / 1e4:.1f} W/cm2")
json.dump(out, open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "e3_e4_slots.json"), "w"), indent=1)
print(f"T_sat drop across the plate at the largest dp: {max(r['dTsat_drop'] for v in out['variants'].values() for r in v['rows']):.2f} K")
