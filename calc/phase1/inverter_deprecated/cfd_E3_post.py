"""Post-process the E3/E5 liquid-side CFD (tools/phase1/inverter_deprecated/cfd_case_E3.py; postProcessing copied back from <host>).

From system/postFlux (run after the solve): volume flow through the planes x = 4.5 and 9.5 mm (die edges), limited to the
middle-die half band (y 17-19.5 mm), the outer-die band (22.04-27.04 mm) and the full half width (17-34 mm).
Channel velocity actually over each die band U_band = Q_band / (H w_band), compared with the two bounds used in
calc/phase1/inverter_deprecated/e3_e4_slots.py / e5_height.py: flow spread over the whole lane (34 mm) and flow kept over the die bands (15 mm).
The channel-zone CHF margin is then recomputed with the CFD velocity (smaller of the two bands and both die edges),
same correlation (Mudawar & Maddox via e2_hybrid_chf.chf_ch, L = 7 mm, lane D_h at H) and the same peak flux outside the
slots and wetted ratio as the correlation scripts (results/phase1/inverter_deprecated/e3_e4_slots.json for H = 6 mm, e5_height.json for 4 mm);
for H = 4 mm also E7 (same flow field, 6 mm spreader) -> out["H4_E7"].
Band flows are scaled by (Q/4)/inletPhi: the fixed slot velocity sits on a snapped inlet patch ~3 % smaller than nominal,
so the CFD supplies the flow split and the design flow sets the level. The jet solution is not strictly steady (residuals
plateau at 3-5e-3, inlet pressure swings about +-6-9 % over the last 1,500 it = about +-5 % in velocity) and only the
3,000-it snapshot is saved, so the margins are also given at 0.9 x the band velocity (key "_U-10%").
Writes results/phase1/inverter_deprecated/cfd_E3.json. Run: .venv/bin/python calc/phase1/inverter_deprecated/cfd_E3_post.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import cht_check as C
import e2_hybrid_chf as E

ROOT = projpaths.ROOT
import sys as _sys; _sys.path.insert(0, os.path.join(projpaths.ROOT, "calc")); from cfdpaths import cfd_case  # noqa: E402,E702  (cfd/<topic>/<case>, 11-25)
import cfdpaths; cfdpaths.need_solver_output("results/phase1/inverter_deprecated/cfd_E3.json", "inverter_deprecated")   # public release: no solver output, keep the stored result  # noqa: E402,E702
E34 = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "e3_e4_slots.json")))
E5 = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "e5_height.json")))
W_BAND = dict(mid=2.5e-3, out=5e-3, full=17e-3)
Qv = 10 / 3 / 60000
dT_bulk = E.Q_MOD / (Qv * E.rf * E.cp)
out = {}
for H_mm in (6, 4):
    case = os.path.join(cfd_case(f"E3_liq_H{H_mm}"))
    if not os.path.isdir(os.path.join(case, "postProcessing", "qR_mid")):
        out[f"H{H_mm}"] = "TBD (no results yet)"
        continue
    m = json.load(open(os.path.join(case, "case_meta.json")))
    H = m["H"]
    inlet = abs(float(C.series(case, "inletPhi", "surfaceFieldValue.dat")[-1][1]))
    scale = (Qv / 4) / inlet
    q = {f"{s}_{b}": abs(float(C.series(case, f"q{s}_{b}", "surfaceFieldValue.dat")[-1][1])) * scale
         for s in ("L", "R") for b in W_BAND}
    U = {k: v / (H * W_BAND[k.split("_")[1]]) for k, v in q.items()}
    U_band = min(U["L_mid"], U["L_out"], U["R_mid"], U["R_out"])
    U34, U15 = (Qv / 4) / (H * 34e-3), (Qv / 4) / (H * 15e-3)
    if H_mm == 6:
        q_out, wet = E34["variants"]["E3"]["q_peak_outside"], E.pk["CF3"]["wet"]
    else:
        c = [c for c in E5["cases"] if abs(c["H"] - 4e-3) < 1e-9 and c["t_s"] == 3.0][0]
        q_out, wet = c["q_out"], c["wet"]
    D_ch = 2 * H * 34e-3 / (H + 34e-3)
    rows = []
    for dT in (20, 30, 40):
        dT_out = max(dT - dT_bulk, 0.0)
        rows.append(dict(dT_sub=dT, margin_ch_cfd=E.chf_ch(U_band, dT_out, 7e-3, D_ch) / (q_out * wet),
                         margin_ch_34=E.chf_ch(U34, dT_out, 7e-3, D_ch) / (q_out * wet),
                         **{"margin_ch_cfd_U-10%": E.chf_ch(0.9 * U_band, dT_out, 7e-3, D_ch) / (q_out * wet)},
                         margin_ch_band=E.chf_ch(U15, dT_out, 7e-3, D_ch) / (q_out * wet)))
    if H_mm == 4:                                   # E7 = same flow field (H 4 mm) on the 6 mm spreader (lower peak flux)
        c7 = [c for c in E5["cases"] if abs(c["H"] - 4e-3) < 1e-9 and c["t_s"] == 6.0][0]
        out["H4_E7"] = E.chf_ch(U_band, max(40 - dT_bulk, 0.0), 7e-3, D_ch) / (c7["q_out"] * c7["wet"])
        out["H4_E7_U-10%"] = E.chf_ch(0.9 * U_band, max(40 - dT_bulk, 0.0), 7e-3, D_ch) / (c7["q_out"] * c7["wet"])
    dp = C.series(case, "inletP", "surfaceFieldValue.dat")
    out[f"H{H_mm}"] = dict(inlet_flow_vs_design=inlet / (Qv / 4) - 1, flows=q, U=U, U_band_min=U_band, U_bound_34mm=U34, U_bound_band=U15,
                           position_between_bounds=(U_band - U34) / (U15 - U34), share_R_in_bands=(q["R_mid"] + q["R_out"]) / q["R_full"],
                           dp_inlet_kinematic=float(dp[-1][1]) if dp else None, rho=m["rho"], rows=rows)
json.dump(out, open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "cfd_E3.json"), "w"), indent=1)
for k, v in out.items():
    print(k, v if not isinstance(v, dict) else {a: b for a, b in v.items() if a in ("U_band_min", "U_bound_34mm", "U_bound_band", "position_between_bounds", "share_R_in_bands", "rows")})
