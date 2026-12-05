"""Radiator UA from a real catalogue instead of the assumed 500 W/K (PR2 follow-up, 2026-11-17, D51).

Source: HYDAC "Air Cooler Mobile OK-ELD 0-6 with DC motor", doc. E 5.805.3/08.16 (refs/datasheets/Hydac_OK-ELD_E5805-3-08-16.html,
mirror of the HYDAC datasheet). "Specific heat dissipation [kW/K]" vs oil flow, measured at dT = 40 K (oil inlet - air inlet),
tolerance +-5 %. Points digitised from the page image (red-curve pixels on the plot frame; axes 0-200 l/min, 0-40 kW = 0-1.0 kW/K).
Curves identified by the label positions in the datasheet's text layer (top to bottom: OK-ELD 6, 5, 4.5, 4, 3, 2, 1.5, 1, 0).
Sizes 5 and 6 start at 30 l/min, so at our radiator-branch flow (5-9 l/min) the largest usable size is OK-ELD 4.5
(P/N 3979800 12 V / 3979801 24 V; fan 0.30 kW, 385 mm, 2 284 m3/h; 76 dB(A); 5.2 l; 22.0 kg).
Back-out (epsilon-NTU, C_air >> C_oil, as calc/phase1/total_design_deprecated/phase2_loop.py): eps = P01 / C, NTU = -ln(1 - eps), UA = NTU * C,
with C of the catalogue's test oil. ASSUMED test oil: hydraulic mineral oil, rho 870 kg/m3, c_p 1.9 kJ/kgK (the datasheet gives the
pressure-drop basis 30 mm2/s but not the oil for the capacity curve).
Pressure drop (lower chart, 30 mm2/s): ~0.09-0.14 bar at 10 l/min for the larger sizes; conversion factor K = 0.35 at 10 mm2/s
(lowest tabulated) -> AC-110 at 60-70 C (4-5 mm2/s) <= 0.03-0.05 bar, i.e. <= 3-5 kPa vs the 15 kPa assumed in phase2_loop.py.
Writes results/phase1/cooling/radiator_catalogue.json.  Run: .venv/bin/python calc/phase1/cooling/radiator_catalogue.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import math
import os
import phase2_loop as P

ROOT = projpaths.ROOT
RHO, CP = 870.0, 1900.0
# NOTE (12-02, D92): the 10 l/min value 7.27 kW is on the OK-ELD 4 curve; the OK-ELD 4.5 curve starts at 10.8 l/min (8.43 kW).
# Kept as the D52 record; the Phase 2 radiator model is component_models.radiator_ua (HYDAC family fit).
DIGITISED = {"OK-ELD 4.5": {10: 7.27, 12: 8.78, 15: 10.11, 20: 12.11, 30: 14.99},   # kW at dT = 40 K
             "OK-ELD 0": {10: 1.69, 20: 1.77, 30: 1.73}}
out = {"points": {}, "loop": {}}
for size, pts in DIGITISED.items():
    for q, kw in pts.items():
        C = RHO * CP * q / 60000
        p01 = kw * 1e3 / 40
        eps = p01 / C
        ua = -math.log(1 - eps) * C
        out["points"][f"{size} @ {q} l/min"] = dict(P01=p01, C=C, eps=eps, UA=ua)
        print(f"{size:10s} {q:3d} l/min: P01 {p01:6.1f} W/K  C {C:5.0f} W/K  eps {eps:.2f}  UA {ua:5.0f} W/K")
ua_lo = out["points"]["OK-ELD 4.5 @ 10 l/min"]["UA"]
ua_hi = out["points"]["OK-ELD 4.5 @ 12 l/min"]["UA"]
for ua in (ua_lo, ua_hi, 500.0):   # 500 = the earlier assumed value
    for case, Ta in (("peak", 25.0), ("peak", 40.0), ("cont", 25.0), ("cont", 40.0)):
        b = P.best(case, Ta, ua=ua)[0]
        out["loop"][f"UA{ua:.0f}_{case}_{Ta:.0f}"] = dict(UA=ua, x=b["x"], Q_rad=b["Q_rad"], Q_ch=b["Q_ch"], W_comp=b["W_comp"],
                                                       T_mot_out=b["T_mot_out"])
        print(f"UA {ua:4.0f} {case} {Ta:.0f} C: x {b['x']:.2f}  Q_rad {b['Q_rad'] / 1e3:5.2f}  Q_ch {b['Q_ch'] / 1e3:5.2f} kW")
out["UA_catalogue"] = [ua_lo, ua_hi]
json.dump(out, open(os.path.join(ROOT, "results", "phase1", "cooling", "radiator_catalogue.json"), "w"), indent=1)
