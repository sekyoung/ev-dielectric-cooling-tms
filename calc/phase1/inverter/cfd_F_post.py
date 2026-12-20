"""Post-process the gyroid (F) conjugate CFD cases from tools/phase1/inverter/cfd_case_F.py (postProcessing copied back from <host>).

F1 is read from cfd/F1_c28 when present (11-10). F1_val (Kemerli validation, flux BC; read from cfd/F1_val_c28 when present, the 28-cells-per-cell mesh of 11-10): h_K = q / (T_s - T_in) with T_s = area-average T of the heated slab bottom
  (Kemerli Eq. 7) vs the paper's 31,619 W/m2K (Table 3, parallel flow, 0.4 m/s); dp vs the paper's 1,191 Pa
  (= 3.4292e-3 W / (0.4 m/s x 4 mm x 1.8 mm)); energy balance wall heat flux vs q A_heated.
F1, F2, F2_c28 (fixed 105 C lattice root, our AC-110 conditions): exactly calc/phase1/inverter_deprecated/cht_check.py's definition,
  Q = wall heat flux into the fluid, T_out = T_in + Q/(mdot cp), h_b = Q / (A_base dT_lm), A_base = L a.
  T_j,max on A + ceramic-free Cu 3 mm with the same 3-D FD solve and coolant term as calc/phase1/inverter_deprecated/tpms_check.py, two ways:
  (direct) with the CFD h_b; (ratio) with A's CFD-corrected h_b (results/phase1/inverter_deprecated/cht_check.json) x h_b(F)/h_b(A, same CHT
  set-up, cfd/A_cht_m0), which cancels biases common to both conjugate CFD set-ups. Tj_ratio is on A's CHT-corrected
  basis (A = Tj_A_cfd_corrected, 147.2 C); Tj_ratio_model applies the same ratio to A's model h_b (phase1_fd.json), the
  basis of every other single-phase option in the final matrix (A + E = 144.8 C there).
  dp per 15 mm strip -> x2 for the 30 mm lane; hydraulic power for the inverter = dp_lane x 10 L/min.
Also kemerli_variants / kemerli_grid_28_40 (dp, flow, pumping power and h of the T5/T6 variant cases).
Writes results/phase1/inverter/cfd_F.json. Run: .venv/bin/python calc/phase1/inverter/cfd_F_post.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import contextlib
import io
import json
import math
import os
import cht_check as C
import fd_conduction as FD

ROOT = projpaths.ROOT
import sys as _sys; _sys.path.insert(0, os.path.join(projpaths.ROOT, "calc")); from cfdpaths import cfd_case  # noqa: E402,E702  (cfd/<topic>/<case>, 11-25)
import cfdpaths; cfdpaths.need_solver_output("results/phase1/inverter/cfd_F.json", "inverter")   # public release: no solver output, keep the stored result  # noqa: E402,E702
FDJ = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase1_fd.json")))
CHT = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "cht_check.json")))
Q_DIE, A_DIE, T_IN_C = 113.0, 25e-6, 65.0
LPM = 1 / 60000


def last(case, fo, fname="surfaceFieldValue.dat", col=1):
    rows = C.series(case, fo, fname)
    return float(rows[-1][col]) if rows else None


def wall_q(case):
    """Sum over patches of |integral| from the last wallHeatFlux write (Time patch min max integral)."""
    rows = C.series(case, "wallQ", "wallHeatFlux.dat")
    if not rows:
        return None, None
    t = max(float(r[0]) for r in rows)
    return sum(abs(float(r[-1])) for r in rows if float(r[0]) == t), t


def tj(hb):
    s = FD.solve(hb, 0.5, 4, layers=FD.ceramic_free_layers(3.0), split_gap=(14.0, 16.0))
    return float(T_IN_C + FDJ["A"]["fluid_K"] + Q_DIE * s["R_fd"] * 1e-6 / A_DIE)


out = {}
for name in ("F1_val", "F1", "F2", "F2_c28", "F2_c36"):   # F2_c36: 11-19 trial T19 (mesh convergence)
    case = os.path.join(cfd_case(name))
    if name == "F1_val" and os.path.isdir(os.path.join(cfd_case("F1_val_c28"), "postProcessing")):
        case = os.path.join(cfd_case("F1_val_c28"))      # 11-10: the 20-cell mesh had a sealed fluid pocket
    if name == "F1" and os.path.isdir(os.path.join(cfd_case("F1_c28"), "postProcessing")):
        case = os.path.join(cfd_case("F1_c28"))          # 11-10: 28 cells/cell, pocket fix + scaled minVol
    if not os.path.isdir(os.path.join(case, "postProcessing")):
        out[name] = "TBD (no results yet)"
        continue
    m = json.load(open(os.path.join(case, "case_meta.json")))
    Q, it = wall_q(case)
    dp = last(case, "inletP") - last(case, "outletP")
    Vdot = m["u"] * m["H"] * m["a"]
    r = dict(case=os.path.basename(case), iterations=it, Q=Q, dp=dp, Vdot=Vdot)
    if m["bc"] == "flux":
        Ts = last(case, "heatedT")
        r.update(Q_in=m["q"] * m["A_base"], energy_balance=Q / (m["q"] * m["A_base"]) - 1, T_s=Ts,
                 h_K=m["q"] / (Ts - m["T_in"]), h_K_paper=31619.0, dp_paper=3.4292e-3 / (0.4 * 4e-3 * 1.8e-3))
        r["h_K_vs_paper"] = r["h_K"] / r["h_K_paper"] - 1
        r["dp_vs_paper"] = dp / r["dp_paper"] - 1
    else:
        mdot = last(case, "outletPhi")
        T_out = m["T_in"] + Q / (mdot * m["cp"])
        dTlm = (T_out - m["T_in"]) / math.log((m["T_root"] - m["T_in"]) / (m["T_root"] - T_out))
        hb = Q / (m["A_base"] * dTlm)
        hb_A_cfd = CHT["real"]["h_b"]
        hb_A_corr = FDJ["A"]["hb"] * CHT["hb_correction"]
        dp_lane = 2 * dp
        r.update(mdot=mdot, T_out=T_out, dTlm=dTlm, h_b=hb, hb_ratio_to_A_cfd=hb / hb_A_cfd,
                 Tj_direct=tj(hb), Tj_ratio=tj(hb_A_corr * hb / hb_A_cfd), Tj_A_cfd_corrected=CHT["Tj_cf3_corrected"],
                 h_b_model_basis=FDJ["A"]["hb"] * hb / hb_A_cfd, Tj_ratio_model=tj(FDJ["A"]["hb"] * hb / hb_A_cfd),
                 dp_lane=dp_lane, P_hyd_inverter=dp_lane * 10 * LPM)
    out[name] = r
if isinstance(out.get("F2"), dict) and isinstance(out.get("F2_c28"), dict):
    out["grid_F2_hb_change"] = out["F2_c28"]["h_b"] / out["F2"]["h_b"] - 1
if isinstance(out.get("F2_c28"), dict) and isinstance(out.get("F2_c36"), dict):
    out["grid_F2_hb_change_28_36"] = out["F2_c36"]["h_b"] / out["F2_c28"]["h_b"] - 1
# T20: the F-2 lattice on a 0.8 mm Cu base with uniform flux, 28 vs 36 cells per unit cell; means over the second half
# of the run (cfd_repro_post.last, as the module cases)
with contextlib.redirect_stdout(io.StringIO()):
    import cfd_repro_post as REPRO
for name in ("F2f_c28", "F2f_c36"):
    m = json.load(open(os.path.join(cfd_case(name), "case_meta.json")))
    Ts, it = REPRO.last(name, "heatedT")
    out[name] = dict(case=name, iterations=it, T_s=Ts, R_mm2KW=(Ts - m["T_in"]) / m["q"] * 1e6,
                     dp=REPRO.last(name, "inletP")[0] - REPRO.last(name, "outletP")[0])
out["grid_F2f_28_36"] = {k: out["F2f_c36"][k] / out["F2f_c28"][k] - 1 for k in ("R_mm2KW", "dp")}
# T5/T6: the Kemerli dp factor, flow-definition and mesh variants (a = 1.8 mm cases; F1_val_c28 is the 1.6 mm case)
for name in ("F1_val_c28", "F1_val18o_c28", "F1_val18_c28", "F1_val18_c40"):
    case = cfd_case(name)
    m = json.load(open(os.path.join(case, "case_meta.json")))
    dp = last(case, "inletP") - last(case, "outletP")
    Vdot = abs(last(case, "outletPhi")) / m["rho"]
    h = m["q"] / (last(case, "heatedT") - m["T_in"])
    out.setdefault("kemerli_variants", {})[name] = dict(
        dp=dp, Vdot=Vdot, flow_ratio=Vdot / (m["u"] * m["H"] * m["a"]), P_pump_mW=dp * Vdot * 1e3,
        h_K=h, h_vs_paper=h / 31619.0 - 1,
        dp_ratio_nominal=dp / (3.4292e-3 / (0.4 * 4e-3 * 1.8e-3)),  # paper dp back-calculated at the nominal flow
        P_pump_vs_paper=dp * Vdot / 3.4292e-3 - 1)  # = dp vs paper when its dp is back-calculated at our flow
v = out["kemerli_variants"]
out["kemerli_grid_28_40"] = {k: v["F1_val18_c40"][k] / v["F1_val18_c28"][k] - 1 for k in ("h_K", "dp")}
json.dump(out, open(os.path.join(ROOT, "results", "phase1", "inverter", "cfd_F.json"), "w"), indent=1)
for k, v in out.items():
    print(k, v if not isinstance(v, dict) else {a: (round(float(b), 4) if isinstance(b, float) else b) for a, b in v.items()})
