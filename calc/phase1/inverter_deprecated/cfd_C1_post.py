"""Post-process the conjugate CFD of C1 (jet on Cu pins) in AC-110 (tools/phase1/inverter_deprecated/cfd_case_C1.py, cfd/C1_cht_m0), D43.

Same data reduction as calc/phase1/inverter_deprecated/cht_check.py for A: Q = wall heat flux into the fluid (base + pin surfaces),
T_out = T_in + Q / (mdot cp), dT_lm with the fixed root temperature, h_b = Q / (A_base dT_lm), A_base = 7.5 x 5.25 mm.
Compared with: A's conjugate CFD in the same set-up (results/phase1/inverter_deprecated/cht_check.json, cfd/A_cht_m0) -> ratio h_b(C1)/h_b(A);
our C1 correlation model (phase1.json, 10,778) and its Osman-factor estimate (osman_thesis_check.json).
T_j,max through the same 3-D FD chain as every option (coolant term of C1 from the lumped model), two ways as for F:
  model basis  : A's model h_b x CFD ratio C1/A  (comparable with A + E = 144.8 C)
  direct       : the raw CFD h_b                 (comparable with A's raw CHT h_b)
Cell-width caveat: the CFD cell is 10.5 mm wide (model 11.33), same flow per die; "area-scaled" = h_b x 10.5/11.33 keeps the
conductance per die when the coefficient is applied to the 11.33 mm cell (conservative).
dp: static p at the inlet minus outlet + jet dynamic head (nozzle contraction loss not included).
Writes results/phase1/inverter_deprecated/cfd_C1.json. Run: .venv/bin/python calc/phase1/inverter_deprecated/cfd_C1_post.py [case=cfd/C1_cht_m0]
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import math
import os
import sys
import cht_check as C
import fd_conduction as FD

ROOT = projpaths.ROOT
import sys as _sys; _sys.path.insert(0, os.path.join(projpaths.ROOT, "calc")); from cfdpaths import cfd_case  # noqa: E402,E702  (cfd/<topic>/<case>, 11-25)
import cfdpaths; cfdpaths.need_solver_output("results/phase1/inverter_deprecated/cfd_C1.json", "inverter_deprecated")   # public release: no solver output, keep the stored result  # noqa: E402,E702
case = os.path.join(ROOT, sys.argv[1] if len(sys.argv) > 1 else "cfd/inverter_deprecated/C1_cht_m0")
m = json.load(open(os.path.join(case, "case_meta.json")))
J = lambda n: json.load(open(projpaths.res(n + ".json")))
P1, FDJ, CHT, OT = J("phase1"), J("phase1_fd"), J("cht_check"), J("osman_thesis_check")

q = C.series(case, "wallQ", "wallHeatFlux.dat")
qs = {}
for r in q:
    qs.setdefault(int(float(r[0])), {})[r[1]] = abs(float(r[-1]))
its = sorted(qs)
Qw = [sum(qs[i].values()) for i in its]
Q = Qw[-1]
mdot = abs(float(C.series(case, "outletPhi", "surfaceFieldValue.dat")[-1][1]))
p_in = float(C.series(case, "inletP", "surfaceFieldValue.dat")[-1][1])
T_out = m["T_in"] + Q / (mdot * m["cp"])
dTlm = (T_out - m["T_in"]) / math.log((m["T_root"] - m["T_in"]) / (m["T_root"] - T_out))
hb = Q / (m["A_base"] * dTlm)
phiT = float(C.series(case, "outletFlux", "surfaceFieldValue.dat")[-1][1])
Q_enth = m["cp"] * (abs(phiT) - mdot * m["T_in"])
back = [j for j, i in enumerate(its) if i <= its[-1] - 500]
hbA_cfd, hbA_model, hbC_model = CHT["real"]["h_b"], P1["best"]["A"]["hb"], P1["best"]["C1"]["hb"]
ratio = hb / hbA_cfd
scale = 10.5 / (34 / 3)
cf = dict(layers=FD.ceramic_free_layers(3.0), split_gap=(14.0, 16.0))
fl = FDJ["C1"]["fluid_K"]


def tj(h, **kw):
    return float(65 + fl + 113 * FD.solve(h, 0.5, 4, **kw)["R_fd"] * 1e-6 / 25e-6)


out = dict(case=os.path.basename(case), iterations=its[-1], Q=Q, Q_enthalpy=Q_enth, enthalpy_vs_wall=Q_enth / Q - 1,
           mdot=mdot, mdot_design=m["Q4"] * m["rho"], T_out=T_out, dTlm=dTlm, h_b=hb, A_base=m["A_base"],
           Q_history_last=[Qw[j] for j in range(max(0, len(Qw) - 12), len(Qw))],
           Q_change_last_500_it=(abs(Qw[-1] - Qw[back[-1]]) / Qw[-1] if back else None),
           Q_minmax_last_third=[min(Qw[2 * len(Qw) // 3:]), max(Qw[2 * len(Qw) // 3:])],
           hb_A_cfd=hbA_cfd, ratio_to_A_cfd=ratio, ratio_area_scaled=ratio * scale,
           hb_model_basis=hbA_model * ratio, hb_model_basis_area_scaled=hbA_model * ratio * scale,
           hb_C1_correlation=hbC_model, cfd_over_correlation=hbA_model * ratio / hbC_model,
           cfd_over_correlation_area_scaled=hbA_model * ratio * scale / hbC_model,
           osman_factor=OT["conv"]["factor"], tie_factor=OT["tie_factor"],
           dp_static=p_in - 1e5, dp_total=p_in - 1e5 + 0.5 * m["rho"] * m["V"] ** 2,
           Tj_E_model_basis=tj(hbA_model * ratio, **cf), Tj_E_model_basis_area_scaled=tj(hbA_model * ratio * scale, **cf),
           Tj_DBC_model_basis=tj(hbA_model * ratio), Tj_E_direct=tj(hb, **cf),
           Tj_AE=[c for c in FDJ["A_ceramic_free"] if c["t_s"] == 3.0][0]["Tj_fd"], Tj_AE_cht=CHT["Tj_cf3_corrected"])
json.dump(out, open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "cfd_C1.json"), "w"), indent=1)
for k, v in out.items():
    print(f"{k:32s} {v:.5g}" if isinstance(v, float) else f"{k:32s} {v}")

# macros for the report, the process record and the talk
T = os.path.join(ROOT, "report", "phase1", "inverter_deprecated", "tables", "cfdC1_macros.tex")
mac = dict(ccHb=f"{hb:,.0f}", ccRatio=f"{ratio:.2f}", ccRatioS=f"{ratio * scale:.2f}", ccHbM=f"{hbA_model * ratio:,.0f}",
           ccHbMS=f"{hbA_model * ratio * scale:,.0f}", ccFac=f"{out['cfd_over_correlation']:.2f}",
           ccFacS=f"{out['cfd_over_correlation_area_scaled']:.2f}", ccTjE=f"{out['Tj_E_model_basis']:.1f}",
           ccTjES=f"{out['Tj_E_model_basis_area_scaled']:.1f}", ccTjDBC=f"{out['Tj_DBC_model_basis']:.1f}",
           ccDp=f"{out['dp_total'] / 1e3:.2f}", ccBal=f"{100 * out['enthalpy_vs_wall']:.2f}", ccIt=f"{its[-1]}",
           ccFlow=f"{100 * (mdot / out['mdot_design'] - 1):+.1f}", ccHbA=f"{hbA_cfd:,.0f}")
if os.path.isdir(os.path.dirname(T)):   # the Phase 1 TeX record is not in the public release
    open(T, "w").write("% generated by calc/phase1/inverter_deprecated/cfd_C1_post.py\n" + "".join(f"\\newcommand{{\\{k}}}{{{v.replace(',', chr(92) + ',')}}}\n" for k, v in mac.items()))
