"""Post-processing of the You et al. 2024 validation cases (tools/phase1/inverter/cfd_case_you.py -> cfd/you_v*) -> results/phase1/inverter/cfd_you.json.

Reference: H. You et al., Int. Commun. Heat Mass Transf. 159:108278 (2024), uniform gyroid channel (refs/You_2024_...).
  Measured R_total [C/kW] at v_in 0.1/0.2/0.3/0.4/0.5 m/s (Fig. 6a): 87.2/67.0/58.9/52.5/49.8; their CFD: 85.1/67.8/
  59.5/53.5/50.3; their CFD dp at 0.2 m/s: 535.5 Pa (Table 7; their CFD vs measured dp within +-7.9 %).
Data reduction (paper Eq. 23): R_total = (T_ws,avg - T_fluid,avg) / Q with T_fluid,avg = (T_in + T_out)/2,
  T_out from the outlet mass-weighted T; Q = q'' x heater area; dp between the planes at x = 0.1 and 95.9 mm.
Geometry 'fig5' (paper Fig. 5: no wall, heated top face of the domain shared by solid and fluid): T_ws is the
  area-weighted mean over both heater patches.
Averaging: the solutions oscillate about a steady mean (laminar and SST alike), so every quantity is averaged over the
  samples from iteration N_SKIP on (default 250; written every 50 iterations).
Usage: .venv/bin/python calc/phase1/inverter/cfd_you_post.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import glob
import json
import os
import numpy as np

ROOT = projpaths.ROOT
import sys as _sys; _sys.path.insert(0, os.path.join(projpaths.ROOT, "calc")); from cfdpaths import cfd_case  # noqa: E402,E702  (cfd/<topic>/<case>, 11-25)
import cfdpaths; cfdpaths.need_solver_output("results/phase1/inverter/cfd_you.json", "inverter")   # public release: no solver output, keep the stored result  # noqa: E402,E702
CFD = os.path.join(ROOT, "cfd")
N_SKIP = 250
REF = dict(v=[0.1, 0.2, 0.3, 0.4, 0.5], R_meas=[87.2, 67.0, 58.9, 52.5, 49.8], R_cfd=[85.1, 67.8, 59.5, 53.5, 50.3],
           dp_cfd={0.2: 535.5}, bound_R_pct=4.0, bound_dp_pct=7.9)


def series(case, region, fo):
    """All samples of a surfaceFieldValue output, restart files (surfaceFieldValue_0.dat, ...) merged by time."""
    rows = []
    for f in glob.glob(os.path.join(cfd_case(case), "postProcessing", region, fo, "*", "surfaceFieldValue*.dat")):
        if not any(l.strip() and not l.startswith("#") for l in open(f)):
            continue                                       # empty file left by a run that stopped at solver start
        a = np.loadtxt(f, comments="#", ndmin=2)
        if a.size:
            rows.append(a[:, :2])
    if not rows:
        return None
    a = np.vstack(rows)
    _, i = np.unique(a[:, 0], return_index=True)
    return a[i]


def reduce(case):
    m = json.load(open(os.path.join(cfd_case(case), "case_meta.json")))
    s = {k: series(case, r, k) for r, k in [("solid", "heaterT"), ("solid", "heaterA"), ("fluid", "outletFlux"),
                                           ("fluid", "outletPhi"), ("fluid", "planeP0"), ("fluid", "planeP96")]}
    if any(v is None for v in s.values()):
        return None
    t = s["heaterT"][:, 0]
    keep = t >= N_SKIP
    w = lambda k: s[k][np.isin(s[k][:, 0], t[keep]), 1]
    Th, A = w("heaterT"), np.mean(w("heaterA") / w("heaterT"))
    if m.get("geom") == "fig5":        # heated face shared by solid and fluid: area-weighted mean over both patches
        sf = {k: series(case, "fluid", k) for k in ("heaterTf", "heaterAf")}
        wf = lambda k: sf[k][np.isin(sf[k][:, 0], t[keep]), 1]
        IA = w("heaterA") + wf("heaterAf")
        Af = w("heaterA") / w("heaterT") + wf("heaterAf") / wf("heaterTf")
        Th, A = IA / Af, np.mean(Af)
    phi = w("outletPhi")
    T_out = np.mean(w("outletFlux") / phi)
    Q = m["q"] * A
    T_f = (m["T_in"] + T_out) / 2
    R = (np.mean(Th) - T_f) / Q * 1e3
    dp = w("planeP0") - w("planeP96")
    return dict(case=case, v_in=m["v_in"], turb=m.get("turb", "laminar"), geom=m.get("geom", "rig"), last_iteration=float(t[-1]), samples=int(keep.sum()),
                A_heater_mm2=A * 1e6, Q=Q, Q_out=float(np.mean(phi) * m["cp"] * (T_out - m["T_in"])),
                energy_balance=float(np.mean(phi) * m["cp"] * (T_out - m["T_in"]) / Q - 1),
                T_heater_C=float(np.mean(Th) - 273.15), T_heater_std=float(np.std(Th)), T_out_C=float(T_out - 273.15),
                R_total=float(R), dp_Pa=float(np.mean(dp)), dp_std=float(np.std(dp)))


res = {"reference": REF, "N_SKIP": N_SKIP, "runs": {}}
for d in sorted(glob.glob(os.path.join(cfd_case("you_v*")))):
    case = os.path.basename(d)
    if not os.path.exists(os.path.join(d, "case_meta.json")):
        continue
    r = reduce(case)
    if r is None:
        continue
    i = REF["v"].index(round(r["v_in"], 3))
    r.update(R_meas=REF["R_meas"][i], R_vs_meas=r["R_total"] / REF["R_meas"][i] - 1, R_paper_cfd=REF["R_cfd"][i])
    if r["v_in"] in REF["dp_cfd"]:
        r.update(dp_paper=REF["dp_cfd"][r["v_in"]], dp_vs_paper=r["dp_Pa"] / REF["dp_cfd"][r["v_in"]] - 1)
    res["runs"][case] = r

json.dump(res, open(os.path.join(ROOT, "results", "phase1", "inverter", "cfd_you.json"), "w"), indent=1)
for c, r in res["runs"].items():
    print(f"{c}: {r['turb']}, v {r['v_in']} m/s, it {r['last_iteration']:.0f} ({r['samples']} samples), "
          f"R_total {r['R_total']:.1f} vs {r['R_meas']} C/kW ({100 * r['R_vs_meas']:+.1f} %), dp {r['dp_Pa']:.0f} Pa"
          + (f" vs {r['dp_paper']} ({100 * r['dp_vs_paper']:+.1f} %)" if "dp_paper" in r else "")
          + f", energy {100 * r['energy_balance']:+.2f} %, T_h std {r['T_heater_std']:.2f} K")
