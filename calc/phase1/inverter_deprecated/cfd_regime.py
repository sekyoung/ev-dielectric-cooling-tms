"""Read the two flow-regime CFD checks (tools/phase1/inverter_deprecated/cfd_case_A_checks.py) and compare them with the steady laminar coarse-mesh
run (cfd/A_pinbank_m0, results/phase1/inverter_deprecated/cfd_A_pinbank_m0.json). Writes results/phase1/inverter_deprecated/regime_cfd.json.

SST : h and dp from calc/phase1/inverter_deprecated/cfd_compare.py (same data reduction as the laminar runs), plus nu_t/nu (max, volume mean)
      and the wall y+ from the function objects.
TR  : transient laminar run. h(t) and dp(t) from the outlet enthalpy flux and inlet pressure every 10 steps; cross-stream
      velocity U_y at probes 1 d behind centred pins (rows 2, 6, 10). Peak-to-peak U_y / V_max 10-30 ms after the start
      and over the last 20 ms: decay inside the bank means no shedding.
Run: .venv/bin/python calc/phase1/inverter_deprecated/cfd_regime.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import glob
import json
import os
import re
import numpy as np
import cfd_compare

ROOT = projpaths.ROOT
import sys as _sys; _sys.path.insert(0, os.path.join(projpaths.ROOT, "calc")); from cfdpaths import cfd_case  # noqa: E402,E702  (cfd/<topic>/<case>, 11-25)
CFD = os.path.join(ROOT, "cfd")
lam = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "cfd_A_pinbank_m0.json")))


def table(case, fo, name):
    f = sorted(glob.glob(os.path.join(cfd_case(case), "postProcessing", fo, "*", name)))[-1]
    return [l.split() for l in open(f) if l.strip() and not l.startswith("#")]


out = {}
# ---------------------------------------------------------------- SST k-omega
case = os.path.join(cfd_case("A_pinbank_m0_sst"))
if os.path.exists(os.path.join(case, "postProcessing", "nutStats")):
    cfd_compare.main(case)
    s = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "cfd_A_pinbank_m0_sst.json")))
    nu = json.load(open(os.path.join(case, "case_meta.json")))["nu"]
    # domain max sits in the inlet buffer (the imposed inlet value); in-bank values come from system/nutDict
    # (postProcess on cellZone 'bank' = x 2-17.2 mm, made by topoSet, and on cross-sections at several x)
    nut_dom = float(re.findall(r"\)\s+\d+\s+([0-9.eE+-]+)", open(glob.glob(os.path.join(
        case, "postProcessing", "nutStats", "*", "fieldMinMax.dat"))[-1]).read())[-1])
    yp = [r for r in table("A_pinbank_m0_sst", "yPlus", "yPlus.dat")]
    planes = {float(os.path.basename(d)[4:]): float(table("A_pinbank_m0_sst", os.path.basename(d), "surfaceFieldValue.dat")[-1][1]) / nu
              for d in glob.glob(os.path.join(case, "postProcessing", "nutX*"))}
    out["sst"] = dict(h=s["h_cfd"], dp=s["dp_cfd"], iterations=s["iterations"],
                      h_change_vs_laminar=s["h_cfd"] / lam["h_cfd"] - 1, dp_change_vs_laminar=s["dp_cfd"] / lam["dp_cfd"] - 1,
                      nut_over_nu_domain_max=nut_dom / nu,
                      nut_over_nu_max=float(table("A_pinbank_m0_sst", "bankMax", "volFieldValue.dat")[-1][1]) / nu,
                      nut_over_nu_volmean=float(table("A_pinbank_m0_sst", "bankAvg", "volFieldValue.dat")[-1][1]) / nu,
                      nut_over_nu_plane_avg={f"x={1e3 * x:.1f}mm": v for x, v in sorted(planes.items())},
                      yplus_max=max(float(r[3]) for r in yp))

# ---------------------------------------------------------------- transient laminar
case = os.path.join(cfd_case("A_pinbank_m0_tr"))
done = os.path.exists(os.path.join(case, "log.pimpleFoam")) and "\nEnd" in open(os.path.join(case, "log.pimpleFoam")).read()
if done and os.path.exists(os.path.join(case, "postProcessing", "probes")):      # only a finished run
    m = json.load(open(os.path.join(case, "case_meta.json")))
    rho, cp = m["rho"], m["cp"]
    t = np.array([float(r[0]) for r in table("A_pinbank_m0_tr", "outletFlux", "surfaceFieldValue.dat")])
    phiT = np.array([float(r[1]) for r in table("A_pinbank_m0_tr", "outletFlux", "surfaceFieldValue.dat")])
    phi = np.array([float(r[1]) for r in table("A_pinbank_m0_tr", "outletPhi", "surfaceFieldValue.dat")])
    pin = np.array([float(r[1]) for r in table("A_pinbank_m0_tr", "inletP", "surfaceFieldValue.dat")])
    n = min(len(t), len(phi), len(pin))
    t, phiT, phi, pin = t[:n], phiT[:n], phi[:n], pin[:n]
    Tout = phiT / phi
    h = rho * cp * phiT / (lam["A_wet_cfd"] * Tout / np.log(1 / (1 - Tout)))
    L = 2e-3 + m["LARR"] + 4e-3
    t_ft = L / m["V"]
    W = 0.02                                                   # final window: last 20 ms (~3 shedding periods)
    win = t >= t[-1] - W
    f = sorted(glob.glob(os.path.join(case, "postProcessing", "probes", "*", "U")))[-1]
    rows = [l for l in open(f) if l.strip() and not l.startswith("#")]
    tp = np.array([float(l.split()[0]) for l in rows])
    U = np.array([[list(map(float, v.split())) for v in re.findall(r"\(([^)]*)\)", l)] for l in rows])
    vmax = m["V"] * m["ST"] / (m["ST"] - m["d"])
    amp = lambda t0, t1: np.ptp(U[(tp >= t0) & (tp < t1), :, 1], axis=0) / vmax     # per-probe peak-to-peak U_y
    early, final = amp(0.010, 0.030), amp(tp[-1] - W, tp[-1] + 1)
    out["transient"] = dict(t_end=float(t[-1]), flow_through_s=t_ft, n_flow_through=float(t[-1] / t_ft),
                            h_mean_last=float(h[win].mean()), h_ptp_rel=float(np.ptp(h[win]) / h[win].mean()),
                            h_change_vs_steady=float(h[win].mean() / lam["h_cfd"] - 1),
                            dp_mean_last=float(rho * pin[win].mean()), dp_ptp_rel=float(np.ptp(pin[win]) / pin[win].mean()),
                            dp_change_vs_steady=float(rho * pin[win].mean() / lam["dp_cfd"] - 1),
                            # probes 0-3: 1 d behind centred pins of rows 2 and 6 (inside the bank); 4-5: behind row 10
                            uy_ptp_early_10_30ms=[float(x) for x in early], uy_ptp_final=[float(x) for x in final],
                            uy_ptp_final_interior_max=float(final[:4].max()), uy_ptp_final_lastrow_max=float(final[4:].max()),
                            uy_max_ptp_over_vmax=float(final.max()))
    out["transient_series"] = dict(t=t.tolist(), h=h.tolist(), dp=(rho * pin).tolist(),
                                   tp=tp[::5].tolist(), uy=U[::5, :, 1].tolist())

for kk, v in out.items():
    if kk != "transient_series":
        print(kk, json.dumps(v, indent=1))
json.dump(out, open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "regime_cfd.json"), "w"))
