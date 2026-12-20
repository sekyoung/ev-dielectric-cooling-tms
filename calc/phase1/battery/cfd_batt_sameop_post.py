"""Post-processing of the battery same-operating-point CFD set (2026-11-21).

Operating point (all cases): 55 kW (7.34 W per cell), AC-110 at 30 C inlet, per-cell flow 0.919 x (10 L/min / 177..178)
= worst gap of the optimised splitter (results/phase1/battery/batt_manifold.json, Monte Carlo median).
Cases: batt_CPA_f919 = bottom cold plate (tools/phase1/battery/cfd_case_batt_plate.py; isotropic in-plane core, see its note);
batt_cP2 / batt_cP4 / batt_cR4 = immersion gaps with anisotropic cell cores (tools/phase1/battery/cfd_case_batt_cell.py; stretched
coordinates, k 15.7/15.7/0.6 W/mK after Zhao 2026).
Per case: coolant (bulk) rise, hottest cell surface (immersion: can-to-core interface = cell surface; plate: can max),
hottest cell core, core spread, energy balance, gap/channel dp, convergence (change of core T_max over the last 10 %).
For reference the earlier estimate for P2 (face CFD + 1-D through-thickness, k_z 0.6) is scaled to FF 0.919.
Output: results/phase1/battery/cfd_batt_sameop.json.  Run: .venv/bin/python calc/phase1/battery/cfd_batt_sameop_post.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import glob
import json
import os

ROOT = projpaths.ROOT
import sys as _sys; _sys.path.insert(0, os.path.join(projpaths.ROOT, "calc")); from cfdpaths import cfd_case  # noqa: E402,E702  (cfd/<topic>/<case>, 11-25)


def series(case, name):
    fs = sorted(glob.glob(f"{case}/postProcessing/*/{name}/*/*.dat"))
    rows = [ln.split() for f in fs for ln in open(f) if ln.strip() and not ln.startswith("#")]
    return [(float(r[0]), float(r[-1])) for r in rows]


def post(case):
    m = json.load(open(f"{case}/case_meta.json"))
    plate = "a_stretch" not in m
    names = dict(core="coreTmax" if plate else "coreATmax", coremin="coreTmin" if plate else "coreATmin",
                 surf="canTmax" if plate else "faceATmax")
    s = {k: series(case, v) for k, v in dict(outT="outletT", phi="outletPhi", pin="inletP", pout="outletP", **names).items()}
    if not s["core"]:
        return None
    it = s["core"][-1][0]
    tail = [v for t, v in s["core"] if t >= 0.9 * it]
    T_in = m["T_in"]
    rise = s["outT"][-1][1] - T_in
    Q = m["Q_half"] if plate else 2 * m["Q_core"]
    return dict(kind=m["kind"], plate=plate, FF=m.get("FF", 1.0), iterations=it, cells=m["cells"], bulk_rise=rise,
                energy_err=s["phi"][-1][1] * m["cp"] * rise / Q - 1, surface_max=s["surf"][-1][1] - T_in,
                core_max=s["core"][-1][1] - T_in, core_spread=s["core"][-1][1] - s["coremin"][-1][1],
                dp=s["pin"][-1][1] - s["pout"][-1][1], Tmax_change_last10pct=max(tail) - min(tail))


if __name__ == "__main__":
    import cfdpaths; cfdpaths.need_solver_output("results/phase1/battery/cfd_batt_sameop.json", "battery")   # public release: no solver output, keep the stored result
    out = {}
    for c in ("batt_CPA_f919", "batt_cP2", "batt_cP4", "batt_cR4"):
        d = os.path.join(cfd_case(c))
        if os.path.isdir(os.path.join(d, "postProcessing")):
            r = post(d)
            if r:
                out[c] = r
    p2 = json.load(open(os.path.join(ROOT, "results", "phase1", "battery", "cfd_batt.json")))["P2"]
    q3 = 1300.0 / 177 / (0.173 * 0.125 * 0.045)
    ff = 0.919
    est_face = p2["wall_minus_outlet"] + p2["bulk_rise"] / ff
    out["estimate_P2_1D"] = dict(bulk_rise=p2["bulk_rise"] / ff, surface_max=est_face,
                                 core_max=est_face + q3 * 0.0225 ** 2 / (2 * 0.6), note="face CFD (even split) scaled to FF + 1-D core, k_z 0.6")
    json.dump(out, open(os.path.join(ROOT, "results", "phase1", "battery", "cfd_batt_sameop.json"), "w"), indent=1)
    print("| case | its | energy | bulk rise [K] | surface max [K] | core max [K] | core spread [K] | dp [Pa] | dTmax last 10 % |")
    print("|---|---|---|---|---|---|---|---|---|")
    for k, v in out.items():
        if "iterations" in v:
            print(f"| {k} | {v['iterations']:.0f} | {v['energy_err']:+.2%} | {v['bulk_rise']:.2f} | {v['surface_max']:.2f} | "
                  f"{v['core_max']:.2f} | {v['core_spread']:.2f} | {v['dp']:.1f} | {v['Tmax_change_last10pct']:.3f} |")
        else:
            print(f"| {k} (estimate) | – | – | {v['bulk_rise']:.2f} | {v['surface_max']:.2f} | {v['core_max']:.2f} | – | – | – |")
