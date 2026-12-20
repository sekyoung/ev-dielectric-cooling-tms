"""Post-processing of the battery-gap conjugate CFD (tools/phase1/battery/cfd_case_batt.py; cases cfd/batt_P2, P4, R4, W4, W4_coarse).

For each case: energy balance (outlet enthalpy flow vs imposed q'' x area), coolant bulk rise, cell-face temperatures (outer can
faces = cell surface; max, area mean, min) as rises over T_in, wall-to-coolant temperature difference, face spread, pressure
drop over the 125 mm gap, and an effective h = q'' / (T_face,mean - T_bulk,mean) with T_bulk,mean = T_in + rise/2 (bulk heats
linearly under uniform flux).
Check of the set-up (P2v: thin, poorly conducting can, so the wall flux stays uniform): fully developed laminar flow between parallel plates with uniform flux on both walls,
Nu = 8.235 on D_h = 2g (Shah & London 1978, Table 'parallel plates, H1, both walls heated'); calc/phase1/total_design_deprecated/phase2_loop.py used the
constant-wall-temperature value 7.54 (conservative by 8 %).
Gravity cases (P2g, W4g; upward flow, Boussinesq): the static-pressure difference includes the hydrostatic head rho0 g L,
which is subtracted to give the frictional dp. They are compared with P2 / W4 to show the buoyancy effect.
Scale to the 100 kW (30 s, as steady) heat: all rises x 4.30 / 1.30 (linear problem: constant properties, no buoyancy).
Writes results/phase1/battery/cfd_batt.json.  Run: .venv/bin/python calc/phase1/battery/cfd_batt_post.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import glob
import json
import os

ROOT = projpaths.ROOT
import sys as _sys; _sys.path.insert(0, os.path.join(projpaths.ROOT, "calc")); from cfdpaths import cfd_case  # noqa: E402,E702  (cfd/<topic>/<case>, 11-25)
import cfdpaths; cfdpaths.need_solver_output("results/phase1/battery/cfd_batt.json", "battery")   # public release: no solver output, keep the stored result  # noqa: E402,E702
CASES = ["P2", "P4", "R4", "W4", "W4_coarse", "P2g", "W4g", "P2v", "S2", "F2"]   # S2/F2: tools/phase1/battery/cfd_case_batt_ripple.py (2-D)
NU_H = 8.235


def series(case, path):
    files = sorted(glob.glob(os.path.join(case, "postProcessing", path, "*", "surfaceFieldValue*.dat")))
    rows = {}
    for fn in files:
        for line in open(fn):
            if line.strip() and not line.startswith("#"):
                v = line.split()
                rows[float(v[0])] = float(v[1])
    return [rows[t] for t in sorted(rows)], sorted(rows)


def last(case, path):
    v, _ = series(case, path)
    return v[-1]


out = {}
for k in CASES:
    case = os.path.join(cfd_case(f"batt_{k}"))
    if not glob.glob(os.path.join(case, "postProcessing", "canA", "faceATmax", "*", "*.dat")):
        print(f"{k}: no results yet")
        continue
    m = json.load(open(os.path.join(case, "case_meta.json")))
    Ti = m["T_in"]
    To, phi = last(case, "fluid/outletT"), last(case, "fluid/outletPhi")
    Q = phi * m["cp"] * (To - Ti)
    rise = To - Ti
    fA = dict(max=last(case, "canA/faceATmax") - Ti, mean=last(case, "canA/faceAT") - Ti, min=last(case, "canA/faceATmin") - Ti)
    fB = dict(max=last(case, "canB/faceBTmax") - Ti, mean=last(case, "canB/faceBT") - Ti, min=last(case, "canB/faceBTmin") - Ti)
    Tmax = max(fA["max"], fB["max"])
    Tmean = 0.5 * (fA["mean"] + fB["mean"])
    h_eff = m["q_flux"] / (Tmean - rise / 2)
    tm, it = series(case, "canA/faceATmax")
    conv = abs(tm[-1] - tm[max(0, len(tm) - 5)])          # change over the last 4 samples (200 iterations)
    dp = last(case, "fluid/inletP") - last(case, "fluid/outletP")
    if m.get("gravity"):
        dp -= m["rho"] * 9.81 * m["L"]
    r = dict(kind=m["kind"], gap_mm=m["gap"] * 1e3, fins=m["fins"], cells=m["cells"], iterations=it[-1],
             energy_err=Q / m["Q_in"] - 1, bulk_rise=rise, face_max=Tmax, face_mean=Tmean, face_min=min(fA["min"], fB["min"]),
             face_spread=Tmax - min(fA["min"], fB["min"]), wall_minus_outlet=Tmax - rise, h_eff=h_eff, dp=dp,
             Tmax_change_last200=conv, faceA=fA, faceB=fB, scale_peak=4300 / 1300,
             face_max_scaled=Tmax / (1 + Q / m["Q_in"] - 1), face_spread_scaled=(Tmax - min(fA["min"], fB["min"])) / (Q / m["Q_in"]))
    # *_scaled: rises divided by the fraction of the imposed heat that leaves with the coolant (linear problem). Brackets the
    # energy deficit: if the missing heat never entered (flux BC on the sheared S2 faces), the scaled value is the right one.
    if k == "P2v":                                        # fully developed at the outlet: h = q'' / (T_wall,out - T_bulk,out)
        r["h_fd"] = m["q_flux"] / (Tmax - rise)
        r["h_analytic_H1"] = NU_H * m["k"] / (2 * m["gap"])
        r["h_vs_analytic"] = r["h_fd"] / r["h_analytic_H1"] - 1
    out[k] = r
    print(f"{k:9s} cells {m['cells'] / 1e6:.2f} M  it {it[-1]:.0f}  energy {100 * r['energy_err']:+.2f} %  rise {rise:.2f} K  face max "
          f"{Tmax:.2f} / mean {Tmean:.2f} / min {r['face_min']:.2f} K  wall-outlet {r['wall_minus_outlet']:+.2f} K  h_eff {h_eff:.0f}  "
          f"dp {dp:.1f} Pa  dTmax(200 it) {conv:.1e}" + (f"  h_fd {r['h_fd']:.0f} vs H1 {r['h_analytic_H1']:.0f} ({100 * r['h_vs_analytic']:+.1f} %)" if k == "P2v" else ""))
if "P4" in out and "W4" in out:
    for f in ("R4", "W4"):
        if f in out:
            out[f"{f}_vs_P4"] = dict(dTmax=out[f]["face_max"] - out["P4"]["face_max"],
                                     dTmax_rel=(out[f]["face_max"] - out["P4"]["face_max"]) / out["P4"]["face_max"],
                                     dspread_rel=(out[f]["face_spread"] - out["P4"]["face_spread"]) / out["P4"]["face_spread"],
                                     dp_ratio=out[f]["dp"] / out["P4"]["dp"])
            print(f"{f} vs P4: T_max {out[f + '_vs_P4']['dTmax']:+.3f} K ({100 * out[f + '_vs_P4']['dTmax_rel']:+.1f} %), spread "
                  f"{100 * out[f + '_vs_P4']['dspread_rel']:+.1f} %, dp x{out[f + '_vs_P4']['dp_ratio']:.2f}")
if "W4" in out and "W4_coarse" in out:
    out["mesh_W4"] = dict(dTmax=out["W4_coarse"]["face_max"] - out["W4"]["face_max"],
                          dp_rel=out["W4_coarse"]["dp"] / out["W4"]["dp"] - 1)
    print(f"mesh (W4 coarse - fine): T_max {out['mesh_W4']['dTmax']:+.3f} K, dp {100 * out['mesh_W4']['dp_rel']:+.1f} %")
for g, b in (("P2g", "P2"), ("W4g", "W4")):
    if g in out and b in out:
        out[f"{g}_vs_{b}"] = dict(dTmax=out[g]["face_max"] - out[b]["face_max"], dspread=out[g]["face_spread"] - out[b]["face_spread"],
                                  dp_rel=out[g]["dp"] / out[b]["dp"] - 1)
        print(f"buoyancy {g} - {b}: T_max {out[g + '_vs_' + b]['dTmax']:+.3f} K, spread {out[g + '_vs_' + b]['dspread']:+.3f} K, "
              f"dp {100 * out[g + '_vs_' + b]['dp_rel']:+.1f} %")
for f, b in (("S2", "F2"), ("S2", "P2"), ("F2", "P2")):
    if f in out and b in out:
        out[f"{f}_vs_{b}"] = dict(dTmax=out[f]["face_max"] - out[b]["face_max"], dspread=out[f]["face_spread"] - out[b]["face_spread"],
                                  dp_ratio=out[f]["dp"] / out[b]["dp"],
                                  dTmax_scaled=out[f]["face_max_scaled"] - out[b]["face_max_scaled"],
                                  dspread_scaled=out[f]["face_spread_scaled"] - out[b]["face_spread_scaled"])
        c = out[f + '_vs_' + b]
        print(f"{f} vs {b}: T_max {c['dTmax']:+.3f} K (scaled to full heat {c['dTmax_scaled']:+.3f}), spread {c['dspread']:+.3f} K "
              f"(scaled {c['dspread_scaled']:+.3f}), dp x{c['dp_ratio']:.2f}")
json.dump(out, open(os.path.join(ROOT, "results", "phase1", "battery", "cfd_batt.json"), "w"), indent=1)
