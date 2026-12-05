"""Does the C1 (jet + pin bank, handled separately) model reproduce a MEASURED jet-on-pin cooler? (user Q, 2026-11-15)

Reference: Osman et al. 2024 (refs/Osman_2024_JEP_...), unit-cell experiments, Sec. 3.2 and 4.2, Fig. 18.
  HSUT: LPBF Cu elliptic pins D_h 1 mm, a/b 3, H_f 4 mm, S_L 1.58, S_D 2.17 mm (Table 3 case b) on a 0.8 mm Cu base
  (Fig. 8b), one 2.38 mm jet, WEG 50/50 at 65 C (Table 1 properties), heat from a 5 x 5 mm Cu block through solder.
  R''_th,b-f = (T_s - T_f,in) / q'', q'' on the 5 x 5 mm area, T_s = HSUT base temperature (Eq. 2): base-to-fluid, no DBC.
  Unit-cell flows 6.17 / 9.25 / 13.8 cm3/s = module 37 / 55.6 / 83.4 cm3/s (2.2 / 3.33 / 5 L/min).
  Measured R''_b-f (Fig. 18, blue squares, digitised from the plot, about +/-0.3 mm2K/W): 13.1 / 11.2 / 10.3 mm2K/W
  (experimental uncertainty 5.3-6.5 %). Table 4 gives 11.6 at Re 4150 (about the middle flow).
Model: calc/phase1/inverter_deprecated/model.py evaluate("C1") unchanged, the same geometry mapping as model.validate_osman, but with no DBC stack:
  a negligible placeholder layer, so heat enters the base over the 25 mm2 die area (as through the Cu block), t_base 0.8 mm.
  (An empty stack list would fall back to the DBC stack inside evaluate.) Model R''_b-f = R_brief (R''_conv + coolant term).
Also: the same model for A and C1 (Phase 1 geometries) in WEG and AC-110 on this no-stack basis, to see whether the model
itself predicts jets on pins ahead of the pin channel in either fluid.
Writes results/phase1/inverter_deprecated/osman_unitcell_check.json. Run: .venv/bin/python calc/phase1/inverter_deprecated/osman_unitcell_check.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import math
import os
import model as M

ROOT = projpaths.ROOT
NOSTACK = [("none", 1e-9, 383.5, "placeholder: heat enters the base over the die area")]
SL, SD = 1.58e-3, 2.17e-3
G_OS = dict(dj=2.38e-3, Hf=4e-3, SL=SL, ST=2 * math.sqrt(SD ** 2 - SL ** 2), pin=M.ellip_pin(1e-3, 3.0), r0=2.38e-3)
MEAS = [(2.2, 13.1), (3.33, 11.2), (5.0, 10.3)]          # module-equivalent L/min, measured R''_b-f (Fig. 18)
WEG = dict(M.BASIS, fluid="WEG", T_in=65.0)

out = dict(points=[], fluids={})
for Q, Rm in MEAS:
    r = M.evaluate("C1", G_OS, Q * M.LPM, WEG, stack_layers=NOSTACK, t_base=0.8e-3)
    assert r["Rcond"] < 1e-3
    out["points"].append(dict(Q_module_lpm=Q, R_meas=Rm, R_model=r["R_brief"], ratio=r["R_brief"] / Rm,
                              v_jet=r["info"]["v_jet"], Re_jet=r["info"]["Re_jet"], hb=r["hb"], warn=r["warn"]))
    print(f"{Q:4.2f} L/min eq.: jet {r['info']['v_jet']:.2f} m/s, Re {r['info']['Re_jet']:.0f}, h_b {r['hb']:.0f} -> "
          f"R''_b-f model {r['R_brief']:.2f} vs measured {Rm} ({100 * (r['R_brief'] / Rm - 1):+.0f} %)")

P1 = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase1.json")))["best"]
G = {c: {k: (v if k == "n_in" else v * 1e-3) for k, v in P1[c]["g_mm"].items()} for c in ("A", "C1", "C2")}
G["C1-Osman"] = G_OS
for fl in ("WEG", "AC-110"):
    b = dict(M.BASIS, fluid=fl)
    out["fluids"][fl] = {}
    for c, g in G.items():
        r = M.evaluate("C1" if c.startswith("C1") else c, g, M.BASIS["Qmod_cap"], b, stack_layers=NOSTACK, t_base=0.8e-3)
        out["fluids"][fl][c] = dict(hb=r["hb"], R_bf=r["R_brief"], dp=r["dp"])
    print(f"{fl}: R''_b-f (no stack) " + ", ".join(f"{c} {v['R_bf']:.2f}" for c, v in out["fluids"][fl].items()))
json.dump(out, open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "osman_unitcell_check.json"), "w"), indent=1)
