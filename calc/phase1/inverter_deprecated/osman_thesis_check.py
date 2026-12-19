"""Checks against Osman's MS thesis (refs/Osman_2021_GaTech-MS-thesis_jet-impingement-enhanced-surfaces-SiC.pdf), 2026-11-15.

1. Package conduction. Thesis Ch. 2: 3-D FEA of the same SS DBC package with a UNIFORM HTC on the DBC bottom Cu (our FD set-up),
   T_f 65 C, dies 4.46 x 5.38 mm (24 mm2). Table 3 gives the HTC needed for T_j,max = 150 C or 175 C at each heat load, i.e.
   R''_j-f = (T_j - 65) * 24 mm2 / Q at that HTC. Compared with our FD (fd_conduction.solve, 5 x 5 mm dies, 113 W) at the same HTC.
   Ch. 6: the module CFD (D_h 1.5, AR 2.5, 38 um solder) is reproduced by the FEA with a uniform 37,000 W/m2K (T_j 147.84 C at
   570 W/cm2); module R''_j-f 14.52 mm2K/W.
2. Jet-on-pin convection. Thesis Fig. 83: h_eff = Q / (A_base (T_s,avg - T_in)), A_base = 119 mm2 (Table 14), by CFD validated
   against the unit-cell experiment (Figs. 80-82, "excellent agreement" for D_h 1 / AR 3), WEG 65 C, 9.18 g/s per die
   (= 10 L/min inverter): D_h 1 / AR 3 32,900; D_h 1.5 / AR 4.5 32,800; D_h 1.5 / AR 2.5 31,550 W/m2K (read from the plot,
   +/-50). Our counterpart is h_b of model.evaluate("C1") for the same geometry (mapping of model.validate_osman).
3. Consequence for our options: A's model h_b in WEG at the same flow, and C1 (Phase 1 geometry, AC-110) with its h_b scaled by
   the factor of item 2 (an estimate: the factor is measured in WEG, Re_jet ~4300; in AC-110 Re_jet ~1200), through the same
   FD chain as A + E (3 mm ceramic-free Cu, coolant term from the lumped model).
Writes results/phase1/inverter_deprecated/osman_thesis_check.json. Run: .venv/bin/python calc/phase1/inverter_deprecated/osman_thesis_check.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import math
import os
import fd_conduction as FD
import model as M

ROOT = projpaths.ROOT
A24 = 4.46e-3 * 5.38e-3
# thesis Table 3: (heat flux W/cm2, Q per die W, HTC for <=150 C, HTC for <=175 C)
T3 = [(750, 179, 85000, 35000), (700, 168, 60000, 28000), (570, 136, 35000, 19000), (500, 120, 25000, 14000)]
out = dict(fea=[], conv={}, options={})

for qf, Q, h150, h175 in T3:
    for h, Tj in ((h150, 150.0), (h175, 175.0)):
        R_fea = (Tj - 65.0) * A24 / Q * 1e6
        R_fd = FD.solve(h, 0.5, 4)["R_fd"]
        out["fea"].append(dict(q=qf, Q=Q, h=h, R_fea=R_fea, R_fd=R_fd, ratio=R_fd / R_fea))
        print(f"h {h:6d}: thesis FEA R'' {R_fea:5.2f}, our FD {R_fd:5.2f} mm2K/W ({100 * (R_fd / R_fea - 1):+.0f} %)")
r37 = FD.solve(37000, 0.5, 4)["R_fd"]
out["fd_at_37000"] = r37
print(f"our FD at the module-equivalent 37,000: {r37:.2f} mm2K/W (thesis module CFD 14.52 incl. 38 um solder)")

SL, SD = 1.58e-3, 2.17e-3
g_os = dict(dj=2.38e-3, Hf=4e-3, SL=SL, ST=2 * math.sqrt(SD ** 2 - SL ** 2), pin=M.ellip_pin(1e-3, 3.0), r0=2.38e-3)
q_die = 9.18e-3 / 1048.0                                # 9.18 g/s of WEG per die (thesis), m3/s
r = M.evaluate("C1", g_os, 6 * q_die, dict(M.BASIS, fluid="WEG"))
H_EFF = 32900.0
fac = H_EFF / r["hb"]
out["conv"] = dict(h_eff_thesis=H_EFF, hb_model=r["hb"], factor=fac, v_jet=r["info"]["v_jet"], Re_jet=r["info"]["Re_jet"])
print(f"jet on D_h 1 / AR 3 pins, WEG: thesis h_eff {H_EFF:.0f}, our C1 h_b {r['hb']:.0f} -> model {100 * (1 / fac - 1):+.0f} %, factor {fac:.2f}")

P1 = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase1.json")))["best"]
FDJ = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase1_fd.json")))
G = {c: {k: (v if k == "n_in" else v * 1e-3) for k, v in P1[c]["g_mm"].items()} for c in ("A", "C1")}
rA_weg = M.evaluate("A", G["A"], M.BASIS["Qmod_cap"], dict(M.BASIS, fluid="WEG"))
out["A_weg_hb"] = rA_weg["hb"]
print(f"A (Phase 1 geometry) in WEG at the same flow: model h_b {rA_weg['hb']:.0f} (thesis jet-on-pin h_eff {H_EFF:.0f})")
cf = dict(layers=FD.ceramic_free_layers(3.0), split_gap=(14.0, 16.0))
for c, f in (("A", 1.0), ("C1", 1.0), ("C1", fac)):
    hb = P1[c]["hb"] * f
    Tj_dbc = 65 + FDJ[c]["fluid_K"] + 113 * FD.solve(hb, 0.5, 4)["R_fd"] * 1e-6 / M.A_DIE
    Tj_e = 65 + FDJ[c]["fluid_K"] + 113 * FD.solve(hb, 0.5, 4, **cf)["R_fd"] * 1e-6 / M.A_DIE
    key = c if f == 1.0 else c + "_corrected"
    out["options"][key] = dict(hb=hb, Tj_dbc=Tj_dbc, Tj_E=Tj_e, dp=P1[c]["dp"], fluid_K=FDJ[c]["fluid_K"])
    print(f"{key:13s} AC-110: h_b {hb:6.0f}  T_j DBC {Tj_dbc:6.1f}  T_j E 3 mm {Tj_e:6.1f}  dp {P1[c]['dp'] / 1e3:.2f} kPa")
json.dump(out, open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "osman_thesis_check.json"), "w"), indent=1)

# 4. Weighted matrix with C1 + E at the corrected h_b (sensitivity only; the baseline final_matrix.json is not changed).
import random  # noqa: E402
import final_matrix as FM  # noqa: E402  (re-runs and rewrites results/phase1/inverter_deprecated/final_matrix.json unchanged)
c1 = next(o for o in FM.opts if o["key"] == "C1+E")
hb = out["options"]["C1_corrected"]["hb"]
s = FD.solve(hb, 0.5, 4, **cf)
base_c1 = dict(c1)
c1.update(Tj=out["options"]["C1_corrected"]["Tj_E"], spread=(s["R_fd"] - s["R_fd_min"]) * 113 / M.A_DIE * 1e-6 + P1["C1"]["dT_dies"])
tot = FM.totals(FM.W)
rnd = random.Random(1)
wins = {k: 0 for k in tot}
for _ in range(5000):
    g = [rnd.gammavariate(1, 1) for _ in FM.W]
    t = FM.totals({k: x / sum(g) for k, x in zip(FM.W, g)})
    wins[max(t, key=t.get)] += 1
c1.clear(); c1.update(base_c1)
out["matrix_C1_corrected"] = dict(Tj=out["options"]["C1_corrected"]["Tj_E"], totals=tot, win_share={k: v / 5000 for k, v in wins.items()})
print("matrix with corrected C1 + E:", {k: round(v, 2) for k, v in sorted(tot.items(), key=lambda x: -x[1])[:4]},
      "wins", {k: f"{100 * v / 5000:.0f}%" for k, v in wins.items() if v})
json.dump(out, open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "osman_thesis_check.json"), "w"), indent=1)

# 5. Break-even: the h_b factor on our C1 at which C1 + E ties A + E in the baseline matrix (bisection, same scoring).
def c1_total(f):
    hb_ = P1["C1"]["hb"] * f
    s_ = FD.solve(hb_, 0.5, 4, **cf)
    c1.update(Tj=65 + FDJ["C1"]["fluid_K"] + 113 * s_["R_fd"] * 1e-6 / M.A_DIE,
              spread=(s_["R_fd"] - s_["R_fd_min"]) * 113 / M.A_DIE * 1e-6 + P1["C1"]["dT_dies"])
    t = FM.totals(FM.W)
    c1.clear(); c1.update(base_c1)
    return t["C1+E"] - t["A+E"], t
lo_, hi_ = 1.0, fac
for _ in range(25):
    mid = 0.5 * (lo_ + hi_)
    lo_, hi_ = (mid, hi_) if c1_total(mid)[0] < 0 else (lo_, mid)
out["tie_factor"] = hi_
print(f"break-even factor for C1 + E = A + E in the matrix: {hi_:.2f} (WEG value {fac:.2f})")
json.dump(out, open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "osman_thesis_check.json"), "w"), indent=1)

# 6. Logical review (2026-11-15, D41): is the factor a constant, and is the dp comparison A vs C1 meaningful?
# (a) Thesis module (D_h 1.5, a/b 2.5; Table 3 case c of the JEP paper: S_L 2.26, S_D 2.71): uniform h at which OUR FD chain
#     (incl. the lumped coolant term) reproduces the thesis module CFD R''_j-f = 14.52 (with 38 um solder -> lower bound of h).
g_mod = dict(dj=2.38e-3, Hf=4e-3, SL=2.26e-3, ST=2 * math.sqrt(2.71 ** 2 - 2.26 ** 2) * 1e-3, pin=M.ellip_pin(1.5e-3, 2.5), r0=2.38e-3)
rm = M.evaluate("C1", g_mod, 6 * q_die, dict(M.BASIS, fluid="WEG"))
fl_m = (rm["Tjmax"] - 65 - 113 * (rm["Rcond"] + rm["Rconv"]) * 1e-6 / M.A_DIE) * M.A_DIE / 113 * 1e6
lo_, hi_ = 1e4, 1e5
for _ in range(25):
    mid = math.sqrt(lo_ * hi_)
    lo_, hi_ = (mid, hi_) if FD.solve(mid, 0.5, 4)["R_fd"] + fl_m > 14.52 else (lo_, mid)
out["module_check"] = dict(hb_model=rm["hb"], h_equiv=hi_, factor=hi_ / rm["hb"], h_eff_unit_cell=31550.0,
                           factor_unit_cell=31550.0 / rm["hb"])
# (b) pressure drop: our model vs Osman's measured module dp (JEP: 4420 Pa at 3.33 L/min), and A's model vs our CFD
r_os = M.validate_osman()["res"]
cfdA = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "cfd_A_pinbank_m1.json")))
out["dp_check"] = dict(osman_model=r_os["dp"], osman_measured=4420.0, c1_model_over_meas=r_os["dp"] / 4420.0,
                       A_model_over_cfd=cfdA["dp_model"] / cfdA["dp_cfd"],
                       A_dp_cfd_level=P1["A"]["dp"] / (cfdA["dp_model"] / cfdA["dp_cfd"]),
                       C1_dp_meas_level=P1["C1"]["dp"] / (r_os["dp"] / 4420.0))
print(f"module check: model h_b {rm['hb']:.0f}, FD-equivalent uniform h {hi_:.0f} -> factor {hi_ / rm['hb']:.2f} "
      f"(unit-cell h_eff 31,550 -> {31550 / rm['hb']:.2f}); dp: C1-type model/measured {r_os['dp'] / 4420:.2f}, "
      f"A model/CFD {cfdA['dp_model'] / cfdA['dp_cfd']:.2f} -> A ~{out['dp_check']['A_dp_cfd_level'] / 1e3:.2f} kPa, "
      f"C1 ~{out['dp_check']['C1_dp_meas_level'] / 1e3:.2f} kPa")
json.dump(out, open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "osman_thesis_check.json"), "w"), indent=1)
