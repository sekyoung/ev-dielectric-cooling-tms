"""150 kW drive with the full battery discharge heat on the selected 4x51 immersion pack (12-04): inputs, manifold
network and Monte Carlo at the loop battery flow, 2-D transient FD pack map, and post-processing of the two 3-D CFD
cases batt_sb2_{gap,plate}_p150 when they have run.

Heat: Pack().heat(P_dc, T = inlet + 2 K) of calc/phase2/component_remodel (default model), P_dc = 150 kW + inverter loss
(p150_duration_model.p150_start), held constant. Flow: V_battery of loop_model.json best.p150_40. AC-110 at the 30 C inlet.
Run: .venv/bin/python calc/phase1/battery/batt_p150.py   (before the cases: writes the inputs; after: adds the CFD)
     .venv/bin/python tools/phase1/battery/cfd_case_batt_sb2.py p150
Writes results/phase1/battery/batt_p150.json.
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os

import numpy as np

import batt_manifold as M
import batt_manifold_sb2 as SB2
import cfd_batt_sb2_post as POST
import fluids
import loop_model as L
import p150_duration_model as P150
from cfdpaths import cfd_case

ROOT = projpaths.ROOT
OUT = os.path.join(ROOT, "results", "phase1", "battery", "batt_p150.json")
T_IN, T_END = 30.0, 1800


def main():
    P_DC150 = 150e3 + P150.p150_start()[0]["Q_inv"]
    Qp = L.PACK.heat(P_DC150, T=T_IN + L.T_CELL_OFS)["Q"]
    I = L.PACK.heat(P_DC150, T=T_IN + L.T_CELL_OFS)["I"]
    V = json.load(open(os.path.join(ROOT, "results", "phase2", "total_design", "loop_model.json")))["best"]["p150_40"]["V_battery"]
    qc = Qp / SB2.N_CELLS
    p = fluids.ac110(T_IN)
    # network and 2-D FD at the inlet-temperature properties (module globals of this process only)
    SB2.RHO, SB2.MU, SB2.CP_F, SB2.K_F, SB2.PR = (p[k] for k in ("rho", "mu", "cp", "k", "Pr"))
    M.RHO, M.MU = p["rho"], p["mu"]
    ch = json.load(open(os.path.join(ROOT, "results", "phase1", "battery", "batt_manifold_sb2.json")))["chosen"]
    Nr, n, sl = ch["Nr"], ch["n"], tuple(ch["slot_mm"])
    nom = SB2.eval_at_flow(V, Nr, n, ch["a_mm"], ch["A_mm"], ch["row"], ch["pack"], sl)
    M.Q_TOT = V / 60000.0
    _, dp, f = M.pack(Nr, n, ch["a_mm"] * 1e-3, ch["A_mm"] * 1e-3, ch["row"], ch["pack"], tuple(x * 1e-3 for x in sl))

    rng, mc = np.random.default_rng(2026), []      # same distributions and seed as batt_manifold_sb2 run_mc, +-0.03 mm
    for _ in range(200):
        co = dict(k_d=rng.uniform(0.5, 1.0), k_c=rng.uniform(1.0, 2.6), cd=rng.uniform(0.5, 0.7), k_tee=rng.uniform(0.5, 1.5))
        g = SB2.G0 + rng.uniform(-0.2e-3, 0.2e-3, (Nr, n))
        b = sl[0] * 1e-3 + rng.uniform(-0.03e-3, 0.03e-3, (Nr, n))
        mc.append(SB2.eval_at_flow(V, Nr, n, ch["a_mm"], ch["A_mm"], ch["row"], ch["pack"], sl, co=co, g=g, b=b))
    pct = lambda k: [float(np.percentile([m[k] for m in mc], q)) for q in (5, 50, 95)]
    fmin, dpmc = pct("f_min"), pct("dp")
    ff = round(fmin[1], 3)
    inputs = dict(P_dc_kW=P_DC150 / 1e3, I_A=I, Q_pack_W=Qp, Q_cell_W=qc, V_Lpm=V, T_in_C=T_IN, t_end_s=T_END, FF=ff,
                  mcp_WK=p["rho"] * V / 60000 * p["cp"], rise_steady_K=Qp / (p["rho"] * V / 60000 * p["cp"]), props=p)
    network = dict(nominal=nom, dp_Pa=float(dp), f_min=float(f.min()), f_max=float(f.max()), mc_trials=len(mc),
                   fmin_p5_p50_p95=fmin, dp_p5_p50_p95=dpmc)

    def fd(ff_, t):
        return SB2.transient_2d_gap(V, T_IN, 2.0, ff_, Nr * n, t_end=t, q_cell=qc)

    fs = np.linspace(f.min() - 0.02, f.max() + 0.02, 7)
    tc = np.interp(f, fs, [fd(x, T_END)["T_core_max_C"] for x in fs])
    fd_out = dict(core_matrix=tc.tolist(), core_range=[float(tc.min()), float(tc.max())],
                  at_f={k: {str(t): fd(x, t) for t in (30, T_END, 7200)} for k, x in (("p50", ff), ("p5", fmin[0]))},
                  coldplate_1d={str(t): SB2.transient_1d_coldplate(T_IN, 500.0, t_end=t, q_cell=qc) for t in (30, T_END, 7200)})
    out = dict(inputs=inputs, network=network, chosen=ch, fd=fd_out)

    SB2.Q_FC_PACK = Qp                             # pack scaling inside the fast-charge post functions
    for key, name, post in (("gap", "batt_sb2_gap_p150", POST.post_gap_fc), ("plate", "batt_sb2_plate_p150", POST.post_plate_fc)):
        d = cfd_case(name)
        if not os.path.isdir(os.path.join(d, "postProcessing")):
            continue
        r = post(d, name) if key == "gap" else post(d)
        r["case"] = name
        s = r["series"]
        i30 = s["t_s"].index(30.0)
        r["at_30s"] = {k: v[i30] for k, v in s.items() if k != "t_s"}
        m = json.load(open(os.path.join(d, "case_meta.json")))
        r["energy"] = POST.energy_audit(r, m, Qp, key == "gap")
        out["cfd_" + key] = r
    projpaths.dump(out, OUT)
    print(json.dumps(dict(inputs=inputs, network={k: v for k, v in network.items() if k != "nominal"},
                          core_map=fd_out["core_range"], fd={k: {t: v["T_core_max_C"] for t, v in d.items()} for k, d in fd_out["at_f"].items()},
                          plate1d=fd_out["coldplate_1d"]), indent=1))
    for key in ("gap", "plate"):
        if "cfd_" + key in out:
            print(key, {k: v for k, v in out["cfd_" + key].items() if k != "series"})


if __name__ == "__main__":
    main()
