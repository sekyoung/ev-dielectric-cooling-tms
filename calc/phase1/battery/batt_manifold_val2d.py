"""Validation of the manifold network method (calc/phase1/battery/batt_manifold.py) against the 2-D row CFD (tools/phase1/battery/cfd_case_batt_row2d.py).

The model is run in PLANAR mode with exactly the CFD's geometry and slot law (porous zone coefficients from the case's
case_meta.json), with the nominal momentum coefficients (k_d 1.0, k_c 2.0) and their Monte Carlo ranges as a band.
CFD gap flows: line sample at mid-height of the gaps, flow per gap = sum(U_y dx) over its cells.
Metric: per-gap flow fraction f = gap flow / mean; max |f_model - f_cfd|, worst gap, row dp.
Output: results/phase1/battery/batt_manifold_val2d.json.  Run: .venv/bin/python calc/phase1/battery/batt_manifold_val2d.py [case_dir=cfd/batt_row2d]
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import glob
import json
import os
import sys

import numpy as np

import batt_manifold as M

ROOT = projpaths.ROOT
import sys as _sys; _sys.path.insert(0, os.path.join(projpaths.ROOT, "calc")); from cfdpaths import cfd_case  # noqa: E402,E702  (cfd/<topic>/<case>, 11-25)
case = sys.argv[1] if len(sys.argv) > 1 else os.path.join(cfd_case("batt_row2d"))
m = json.load(open(os.path.join(case, "case_meta.json")))
M.PLANAR = True
n, P, G = m["n"], m["pitch"], m["gap"]
Qr = m["Q2"] / m["dz"]                                   # per unit depth
Rg = 12 * M.MU * M.L / G ** 3
slot = (m["b"], m["s"]) if m["slot"] else None


def slot_cfd(q3, slot):
    """Slot law exactly as imposed in the CFD porous zone (first [C4] form, parallel-plate friction 12 mu t v / b^2);
    kept here after the 11-21 revision of M.slot_dp so that model and CFD use the same law (this check tests the
    network method, not the slot law)."""
    if slot is None:
        return 0.0 * q3
    v = q3 / (slot[0] * slot[1])
    return 0.5 * M.RHO * (v / M.NOM["cd"]) ** 2 * np.sign(v) + 12 * M.MU * M.T_SLOT * v / slot[0] ** 2


def model(kd, kc):
    bdp = lambda q: Rg * q + slot_cfd(q * M.W, slot)
    q, dp = M.manifold(Qr, n, bdp, m["a2"], P, "Z", kd, kc, scale=Rg * Qr / n + 1)
    return q / (Qr / n), dp


f_nom, dp_nom = model(1.0, 2.0)
band = [model(kd, kc)[0] for kd in (0.5, 1.0) for kc in (1.0, 2.6)]
lo, hi = np.min(band, axis=0), np.max(band, axis=0)
fs = sorted(glob.glob(os.path.join(case, "postProcessing", "sample", "*", "gapsMid_p_U.xy")), key=lambda p: float(p.split(os.sep)[-2]))
d = np.loadtxt(fs[-1])
x, Uy = d[:, 0], d[:, 3]
idx = np.floor(x / P).astype(int)
dx = G / 8
q_cfd = np.array([Uy[idx == i].sum() * dx for i in range(n)])
f_cfd = q_cfd / q_cfd.mean()
pin = [ln.split() for ln in open(sorted(glob.glob(os.path.join(case, "postProcessing", "inletP", "*", "*.dat")))[-1])
       if ln.strip() and not ln.startswith("#")]
dp_cfd = float(pin[-1][-1]) * M.RHO                     # kinematic -> Pa (outlet p = 0)
it = float(pin[-1][0])
res = dict(case=os.path.basename(case), iterations=it, flow_closure=float(q_cfd.sum() / Qr - 1),
           f_cfd=f_cfd.tolist(), f_model=f_nom.tolist(), f_model_lo=lo.tolist(), f_model_hi=hi.tolist(),
           max_abs_diff=float(np.abs(f_nom - f_cfd).max()), fmin_cfd=float(f_cfd.min()), fmin_model=float(f_nom.min()),
           fmax_cfd=float(f_cfd.max()), fmax_model=float(f_nom.max()), dp_cfd=dp_cfd, dp_model=float(dp_nom),
           cfd_inside_band=float(np.mean((f_cfd >= lo - 1e-3) & (f_cfd <= hi + 1e-3))))
json.dump(res, open(os.path.join(ROOT, "results", "phase1", "battery", "batt_manifold_val2d.json"), "w"), indent=1)
print(f"{res['case']}: {it:.0f} its, CFD flow closure {res['flow_closure']:+.2%}")
print(f"worst gap f: CFD {res['fmin_cfd']:.3f}, model {res['fmin_model']:.3f}; best gap: CFD {res['fmax_cfd']:.3f}, model {res['fmax_model']:.3f}")
print(f"max |f_model - f_cfd| {res['max_abs_diff']:.3f}; CFD inside the k_d/k_c band at {res['cfd_inside_band']:.0%} of gaps")
print(f"row dp: CFD {dp_cfd:.1f} Pa, model {dp_nom:.1f} Pa ({dp_nom / dp_cfd - 1:+.1%})")
