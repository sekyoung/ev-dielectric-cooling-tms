"""Battery cooling vs an industry-typical EV cold plate on the cold-plate metrics of Goswami & Guggari (Boyd, 2022)
(user, 11-26: metrics + industry reference; no measured production-pack data is public).

Metrics (Boyd 2022, Eqs. 1-6; all at the cooled surface, steady):
    eps  = (T_out - T_in) / (T_surf,max - T_in)          effectiveness (fluid use), 0..1
    R    = (T_surf,max - T_in) / Q                         [K/W]
    dT_s = T_surf,max - T_surf,min                         surface uniformity
    P    = dp * V_dot                                      cooling (hydraulic) power [W]
  plus, for our cases only, the hottest cell core above inlet (what the cell actually sees; Boyd stops at the plate).
Cases
  Boyd baseline / finned: Al cold plate 250 x 500 x 10 mm, 1000 W uniform on both faces (A = 2 x 0.125 m2), 30/70
    EG-water 5 L/min, 20 C inlet, FloTHERM CFD. Baseline: T_max ~27 C, dT_s 5.4 K, fluid rise ~3.1 K, dp 2276 Pa,
    eps 0.44, P 0.19 W. The paper states R = 0.07 C/W, which contradicts its own T_max and Q ((27-20)/1000 = 0.007 K/W;
    eps 0.44 = 3.1/7 agrees with the temperatures) -> 0.007 used, typo noted.
    Fins 5 mm pitch: T_max 25.3 C, eps 0.60, P 0.25 W, dT_s 4.1 K. (pp. 5, 8)
  Ours, drive (55 kW, steady): BYD Short Blade 2.0, 200 cells, pack Q = current 55 kW heat (results/phase2/total_design/
    loop_model.json, cont_25, 1.42 kW; was the 969 W constant-resistance basis until 12-04), AC-110 10 L/min, 30 C.
    Rise = Q / C_dot; face and core steps scale linearly with Q from the batt_manifold_sb2 point (laminar gaps, fixed flow:
    same manifold split): hottest face = 30 + (33.67 - 30) Q / 969 W (nominal 4 x 51 manifold, battery_notes.typ
    'Why 10 L/min CFD is skipped'), face min ~ T_in + dT_wf (gap-inlet face, 1-D, drive_gap_physics) -> ESTIMATE;
    pack dp 268.6 Pa incl. manifold and slots; gap-only dp 3.06 Pa. Cooled area = 200 cells x 2 faces x 429 x 126 mm.
    Core: dT_core_1D above the face (1-D).
  Ours, 4.8 C fast charge (600 s transient, t = 600 s, results/phase1/battery/cfd_batt_sb2.json), 120 L/min, 30 C, worst-gap flow
    FF 0.955: immersion gap (batt_sb2_gap_fc) and bottom cold plate in AC-110 (batt_sb2_plate_fc; surface = TIM top).
    Q = heat into the coolant at t = 600 s (pack scale); transient, so eps and R are instantaneous values.
    Pack dp immersion 24.7 kPa (slots + manifold, batt_manifold_sb2) / gap only 35 Pa; plate channels only 6.93 kPa.
    Surface min not sampled in the transient runs -> dT_s not given; cell core spread (max - min) given instead.
Writes results/phase1/battery/benchmark_battery.json.  Run: .venv/bin/python calc/phase1/battery/benchmark_battery.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os

import phase2_loop as P2

ROOT = projpaths.ROOT
J = lambda n: json.load(open(projpaths.res(n + ".json")))
M, C = J("batt_manifold_sb2"), J("cfd_batt_sb2")
LPM = 1.0 / 60000.0
N_CELL, W_CELL, H_CELL, T_CELL = 200, 0.429, 0.126, 0.020
A_FACES = N_CELL * 2 * W_CELL * H_CELL           # immersion: both large faces wetted
A_BOTTOM = N_CELL * W_CELL * T_CELL              # cold plate: cell bottoms


def case(name, kind, coolant, T_in, flow, Q, rise, dTs_max, A, dp, dTs=None, core=None, core_spread=None, dp_local=None,
         src="", evid=""):
    R = dTs_max / Q
    d = dict(name=name, kind=kind, coolant=coolant, T_in=T_in, flow_lpm=flow, Q_W=Q, rise_K=rise,
             dT_surfmax_K=dTs_max, eps=rise / dTs_max, R_KW=R, A_m2=A, dp_Pa=dp,
             P_W=dp * flow * LPM, dT_surf_K=dTs, dT_core_max_K=core, core_spread_K=core_spread, src=src, evid=evid)
    if dp_local is not None:
        d.update(dp_local_Pa=dp_local, P_local_W=dp_local * flow * LPM)
    return d


g, p = C["batt_sb2_gap_fc"], C["batt_sb2_plate_fc"]
drv = M["drive_gap_physics"]
Q55 = J("loop_model")["best"]["cont_25"]["Q_batt"]
k55 = Q55 / M["cell_pack"]["Q_55_pack_W"]       # all steps are linear in Q at fixed flow
rise55 = Q55 / P2.C(35.0, 10.0)[0]
assert abs(rise55 / (k55 * M["cell_pack"]["RISE_55_K"]) - 1) < 0.02, "Q / C_dot and the scaled manifold rise disagree"
face_max = (33.67 - 30.0) * k55
rows = [
    case("Boyd typical cold plate (baseline)", "industry", "EG/water 30/70", 20, 5, 1000, 3.1, 7.0, 0.25, 2276,
         dTs=5.4, src="Goswami & Guggari 2022 (Boyd), p. 5", evid="supplier CFD, not a production pack"),
    case("Boyd typical cold plate (fins, 5 mm pitch)", "industry", "EG/water 30/70", 20, 5, 1000, 3.1, 5.3, 0.25, 0,
         dTs=4.1, src="Goswami & Guggari 2022 (Boyd), p. 8", evid="supplier CFD; dp not stated, P = 0.25 W"),
    case("Ours: immersion, drive 55 kW", "ours", "AC-110", 30, 10, Q55, rise55, face_max, A_FACES,
         M["chosen"]["dp10"], dTs=face_max - k55 * drv["dT_wf_K"], core=face_max + k55 * drv["dT_core_1D_K"],
         dp_local=drv["dp_gap_Pa"], src="batt_manifold_sb2.json, loop_model.json (Q)", evid="network model + 1-D gap (CFD-validated at 120 L/min)"),
    case("Ours: immersion, 4.8 C fast charge", "ours", "AC-110", 30, 120, g["Q_cool_end_pack_kW"] * 1e3,
         g["bulk_rise_K"], g["T_face_max_C"] - 30, A_FACES, C["pack_4x51_nominal_120Lpm"]["dp_pack_120_Pa"],
         core=g["T_core_max_C"] - 30, core_spread=g["core_spread_K"], dp_local=g["dp_Pa"],
         src="cfd_batt_sb2.json (batt_sb2_gap_fc, t = 600 s)", evid="3-D transient CHT CFD"),
    case("Our cold-plate baseline, 4.8 C fast charge", "ours-baseline", "AC-110", 30, 120, p["Q_cool_end_pack_kW"] * 1e3,
         p["bulk_rise_K"], p["T_tim_max_C"] - 30, A_BOTTOM, p["dp_Pa"], core=p["T_core_max_C"] - 30,
         core_spread=p["core_spread_K"], src="cfd_batt_sb2.json (batt_sb2_plate_fc, t = 600 s)",
         evid="3-D transient CHT CFD; dp = plate channels only"),
]
rows[1]["P_W"], rows[1]["dp_Pa"] = 0.25, None      # Boyd gives P directly for the finned case
out = dict(definition="eps = (T_out-T_in)/(T_surf,max-T_in); R = (T_surf,max-T_in)/Q; P = dp*V_dot "
                      "(Goswami & Guggari 2022); core = hottest cell core above inlet",
           limits=dict(USABC_2025_cell_max_C=65, USABC_2020_cell_max_C=52, Boyd_uniformity_K=5,
                       Boyd_range_C=[20, 40]),
           cases=rows)
json.dump(out, open(os.path.join(ROOT, "results", "phase1", "battery", "benchmark_battery.json"), "w"), indent=1)

f = lambda x, n=2: "—" if x is None else f"{x:.{n}f}"
print(f"{'case':44s} {'Q[W]':>7s} {'rise':>5s} {'Tsmax':>6s} {'eps':>5s} {'R[K/W]':>9s} "
      f"{'dTs':>5s} {'P[W]':>6s} {'Plocal':>6s} {'core':>5s} {'spread':>6s}")
for r in rows:
    print(f"{r['name']:44s} {r['Q_W']:7.0f} {r['rise_K']:5.2f} {r['dT_surfmax_K']:6.2f} {r['eps']:5.2f} "
          f"{r['R_KW']:9.2e} {f(r['dT_surf_K'],1):>5s} {r['P_W']:6.2f} "
          f"{f(r.get('P_local_W'),3):>6s} {f(r['dT_core_max_K'],1):>5s} {f(r['core_spread_K'],1):>6s}")
