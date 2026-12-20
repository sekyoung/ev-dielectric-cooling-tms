"""Post-processing of the bottom-cold-plate baseline (tools/phase1/battery/cfd_case_batt_plate.py; cases cfd/batt_CPW, cfd/batt_CPA).

Reads the function-object logs: outlet bulk T, core T max/avg/min, can and TIM max, inlet/outlet p. Energy check:
m_dot c_p (T_out - T_in) against the generated 3.67 W per half cell. Convergence: change of core T_max over the last
10 % of the iterations.
Comparison with immersion (results/phase1/battery/cfd_batt.json, P2): the immersion CFD models only the 0.5 mm can, with the heat put
on its outer face. Its cell core is hotter than the face by the 1-D through-thickness rise of a slab with uniform
generation cooled on both faces, dT = q''' b^2 / (2 k_z), b = 22.5 mm, k_z = 0.6 W/mK (Zhao 2026 Table 2), sensitivity
k_z = 1.0 W/mK. Both are rises above the 30 C inlet at 55 kW.
Output: results/phase1/battery/cfd_batt_plate.json.  Run: .venv/bin/python calc/phase1/battery/cfd_batt_plate_post.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import glob
import json
import os

ROOT = projpaths.ROOT
import sys as _sys; _sys.path.insert(0, os.path.join(projpaths.ROOT, "calc")); from cfdpaths import cfd_case  # noqa: E402,E702  (cfd/<topic>/<case>, 11-25)


def last(case, name):
    fs = sorted(glob.glob(f"{case}/postProcessing/*/{name}/*/*.dat"))
    rows = [ln.split() for f in fs for ln in open(f) if ln.strip() and not ln.startswith("#")]
    return [(float(r[0]), float(r[-1])) for r in rows]


def post(case):
    m = json.load(open(f"{case}/case_meta.json"))
    T_in = m["T_in"]
    ser = {n: last(case, n) for n in ("outletT", "outletPhi", "coreTmax", "coreTavg", "coreTmin", "canTmax", "timTmax", "inletP", "outletP")}
    if not ser["coreTmax"]:
        return None
    it = ser["coreTmax"][-1][0]
    tail = [v for t, v in ser["coreTmax"] if t >= 0.9 * it]
    mdot = ser["outletPhi"][-1][1]
    rise = ser["outletT"][-1][1] - T_in
    return dict(kind=m["kind"], fluid=m["fluid"], iterations=it, cells=m["cells"],
                bulk_rise=rise, energy_err=mdot * m["cp"] * rise / m["Q_half"] - 1,
                core_max=ser["coreTmax"][-1][1] - T_in, core_avg=ser["coreTavg"][-1][1] - T_in,
                core_spread=ser["coreTmax"][-1][1] - ser["coreTmin"][-1][1],
                can_max=ser["canTmax"][-1][1] - T_in, tim_max=ser["timTmax"][-1][1] - T_in,
                dp=ser["inletP"][-1][1] - ser["outletP"][-1][1], Tmax_change_last10pct=max(tail) - min(tail))


if __name__ == "__main__":
    import cfdpaths; cfdpaths.need_solver_output("results/phase1/battery/cfd_batt_plate.json", "battery")   # public release: no solver output, keep the stored result
    out = {}
    for c in ("batt_CPW", "batt_CPA"):
        r = post(os.path.join(cfd_case(c)))
        if r:
            out[c] = r
    p2 = json.load(open(os.path.join(ROOT, "results", "phase1", "battery", "cfd_batt.json")))["P2"]
    qv = 1300.0 / 177 / (0.173 * 0.125 * 0.045)
    for kz in (0.6, 1.0):
        out[f"immersion_P2_core_kz{kz}"] = dict(face_max=p2["face_max"], through=qv * 0.0225 ** 2 / (2 * kz),
                                                core_max=p2["face_max"] + qv * 0.0225 ** 2 / (2 * kz))
    json.dump(out, open(os.path.join(ROOT, "results", "phase1", "battery", "cfd_batt_plate.json"), "w"), indent=1)
    for k, v in out.items():
        print(k, {a: (round(b, 3) if isinstance(b, float) else b) for a, b in v.items()})
