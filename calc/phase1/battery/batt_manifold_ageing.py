"""Which battery manifold design stays even longer as the pack ages? (2026-11-21, user: decide the manifold by endurance)

Candidates (results of calc/phase1/battery/batt_manifold.py after the slot-law correction), both 4 rows x 45 gaps, row header 15 mm,
slot 1.5 x 1.0 mm:  D1 = Z rows / U pack, main header A 30 mm (kept);  D2 = Z rows / Z pack, A 25 mm (minimum volume).
Ageing mechanisms (ASSUMED magnitudes, scanned):
  V  coolant ageing: AC-110 viscosity x 1.0 / 1.25 / 1.5 / 2.0 (oxidation, contamination). Laminar friction scales with
     mu, the orifice loss does not, so header-driven maldistribution grows.  Deterministic (nominal geometry).
  F  slot fouling: a deposit of random thickness d ~ U(0, d_max) per slot narrows both slot sides by 2 d;
     d_max = 0.05 / 0.10 / 0.15 mm (slot 1.5 x 1.0 -> down to 1.2 x 0.7 mm).
  S  uneven cell swelling: each gap narrows by a random U(0, dg_max), dg_max = 0.2 / 0.35 / 0.5 mm.
  E  end of life combined: viscosity x 1.25, d_max 0.10 mm, dg_max 0.35 mm.
Random cases: N trials with nominal model coefficients (k_d 1.0, k_c 2.0, C_d 0.61, tee K 1.0), same seed per design,
so both designs see identical deposits and swelling. Metric: worst-gap flow fraction f_min (p5, p50) against the
uniformity constraint 0.898 (calc/phase1/battery/batt_manifold.py: face at most 0.5 K above the even split), battery dp p50.
A slot fully blocked by a particle is the same for both designs (that gap starves) and is a filter question, not a
manifold one: the slot's smaller side (1.0 mm) equals the DOE 1 mm particle rule.
Output: results/phase1/battery/batt_manifold_ageing.json.  Run: .venv/bin/python calc/phase1/battery/batt_manifold_ageing.py [N=60]
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import sys

import numpy as np

import batt_manifold as M

N = int(sys.argv[1]) if len(sys.argv) > 1 else 60
MU0 = M.MU
F_REQ = M.RISE / (M.RISE + 0.5)
B0, S0 = 1.5e-3, 1.0e-3
DESIGNS = {"D1 Z/U A30": (4, 45, 15e-3, 30e-3, "Z", "U"), "D2 Z/Z A25": (4, 45, 15e-3, 25e-3, "Z", "Z")}


def solve(design, g=None, b=None, s=None):
    """Pack solve with per-gap gap width g, slot width b and slot length s (arrays Nr x n, or None = nominal)."""
    Nr, n, a, A, rk, pk = design
    Q0 = M.Q_TOT / Nr
    g = np.full((Nr, n), M.G0) if g is None else g
    b = np.full((Nr, n), B0) if b is None else b
    s = np.full((Nr, n), S0) if s is None else s
    curves = [M.row_curve(n, a, rk, (b[j], s[j]), Q0, g=g[j], b=b[j])[0] for j in range(Nr)]
    Qr, dp, _ = M.pack(Nr, n, a, A, rk, pk, (B0, S0), curves=curves)
    qm = M.Q_TOT / (Nr * n)
    f = np.array([M.row(Qr[j], n, a, rk, (b[j], s[j]), g=g[j], b=b[j])[0] / qm for j in range(Nr)])
    return f, dp


def random_case(design, rng, d_max=0.0, dg_max=0.0):
    Nr, n = design[:2]
    d = rng.uniform(0, d_max, (Nr, n)) * 1e-3
    g = M.G0 - rng.uniform(0, dg_max, (Nr, n)) * 1e-3
    return solve(design, g=g, b=B0 - 2 * d, s=S0 - 2 * d)


def stats(runs):
    fm = np.array([r[0].min() for r in runs])
    dp = np.array([r[1] for r in runs])
    return dict(f_min_p5=float(np.percentile(fm, 5)), f_min_p50=float(np.percentile(fm, 50)),
                share_below_req=float(np.mean(fm < F_REQ)), dp_p50=float(np.percentile(dp, 50)),
                face55_p50=float(M.temps(np.array([np.percentile(fm, 50)]))["face_max_55"]))


out = dict(f_req=F_REQ, trials=N, V={}, F={}, S={}, E={})
for name, des in DESIGNS.items():
    for k in ("V", "F", "S", "E"):
        out[k][name] = {}
    for m in (1.0, 1.25, 1.5, 2.0):
        M.MU = MU0 * m
        f, dp = solve(des)
        out["V"][name][str(m)] = dict(f_min=float(f.min()), dp=float(dp))
    M.MU = MU0
    for dmax in (0.05, 0.10, 0.15):
        rng = np.random.default_rng(11)
        out["F"][name][str(dmax)] = stats([random_case(des, rng, d_max=dmax) for _ in range(N)])
    for dg in (0.2, 0.35, 0.5):
        rng = np.random.default_rng(12)
        out["S"][name][str(dg)] = stats([random_case(des, rng, dg_max=dg) for _ in range(N)])
    M.MU = MU0 * 1.25
    rng = np.random.default_rng(13)
    out["E"][name]["eol"] = stats([random_case(des, rng, d_max=0.10, dg_max=0.35) for _ in range(N)])
    M.MU = MU0
    print(name, json.dumps({k: out[k][name] for k in ("V", "F", "S", "E")}, indent=0)[:3000])
json.dump(out, open(os.path.join(projpaths.ROOT, "results", "phase1", "battery", "batt_manifold_ageing.json"), "w"),
          indent=1)
