"""Manifold network + tolerance Monte Carlo with several inlet holes per gap (2026-12-15, inlet redesign step 1).

Same network, grid choice (4 x 51, Z rows / U pack, row headers a = 20 mm, mains A = 35 mm) and Monte Carlo ranges as
calc/phase1/battery/batt_manifold_sb2.py; only the gap inlet changes: N holes of side d in parallel (square).  The hole
law is the report's (orifice C_d + laminar friction through the 1 mm plate) with C_d = 0.61 (law as in the report) or
C_d = 0.70, calibrated on the 3-D CFD of one gap (results/phase1/battery/cfd_batt_spread.json: 16.1 kPa for one
1.5 mm slot and 9.8 kPa for three 1 mm slots at 120 L/min, law 21.2 and 12.4 kPa).  C_d in the Monte Carlo: nominal
+/- 0.1.  Flows: 18 L/min (drive sizing point) and 120 L/min (fast charge); AC-110 at 32 C.
Header variants: "one"  = one row/return/main header set as today, the N holes see the same pressure;
                 "each" = one header set per hole position (the network then carries 1/N of the flow).
Output: results/phase1/battery/batt_manifold_holes.json.  Run: .venv/bin/python calc/phase1/battery/batt_manifold_holes.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import os
from multiprocessing import Pool

import numpy as np

import batt_manifold as M
import batt_manifold_sb2 as SB      # sets the SB2 pack constants and smooth friction on M

NR, NG, A_ROW, A_MAIN, ROW, PACK = 4, 51, 20, 35, "Z", "U"
FLOWS = (18.0, 120.0)
_LAW = M.slot_dp                    # the report's one-hole law


def set_holes(n_holes):
    M.slot_dp = lambda q, slot, b=None, cd=0.61: _LAW(q / n_holes, slot, b, cd)


def evaluate(args):
    n_holes, d, headers, cd, trials = args
    set_holes(n_holes)
    split = n_holes if headers == "each" else 1
    if headers == "each":
        set_holes(1)                # one hole per branch, 1/N of the flow per header set
    sl = (d, d)
    co = dict(M.NOM, cd=cd)
    M.NOM["cd"] = cd
    base = M.slot_dp
    M.slot_dp = lambda q, slot, b=None, cd=cd: base(q, slot, b, cd)      # worst_case() calls it without cd
    out = dict(n_holes=n_holes, hole_mm=d, headers=headers, cd=cd)
    for V in FLOWS:
        r = SB.eval_at_flow(V / split, NR, NG, A_ROW, A_MAIN, ROW, PACK, sl, co=co)
        q_row = V / 60000 / split / NR
        out[f"V{V:g}"] = dict(f_min=r["f_min"], f_wc=r["f_wc"], dp_Pa=r["dp"],
                              hole_dp_Pa=float(M.slot_dp(V / 60000 / (NR * NG) / split, (d * 1e-3, d * 1e-3))),
                              v_row_header=q_row / (A_ROW * 1e-3) ** 2,
                              v_main_header=V / 60000 / split / (A_MAIN * 1e-3) ** 2)
    rng = np.random.default_rng(2026)
    res = {V: [] for V in FLOWS}
    for _ in range(trials):
        c = dict(k_d=rng.uniform(0.5, 1.0), k_c=rng.uniform(1.0, 2.6), cd=rng.uniform(cd - 0.1, cd + 0.1),
                 k_tee=rng.uniform(0.5, 1.5))
        g = M.G0 + rng.uniform(-0.2e-3, 0.2e-3, (NR, NG))
        b = d * 1e-3 + rng.uniform(-0.03e-3, 0.03e-3, (NR, NG))
        # per-branch drill error: fully correlated between the N holes of a gap (conservative)
        M.slot_dp = lambda q, slot, b=None, cd=cd: base(q, slot, b, cd)
        for V in FLOWS:
            m = SB.eval_at_flow(V / split, NR, NG, A_ROW, A_MAIN, ROW, PACK, sl, co=c, g=g, b=b)
            res[V].append((m["f_min"], m["dp"]))
    for V in FLOWS:
        a = np.array(res[V])
        out[f"V{V:g}"]["mc_f_min_p5_p50_p95"] = np.percentile(a[:, 0], (5, 50, 95)).tolist()
        out[f"V{V:g}"]["mc_dp_p5_p50_p95"] = np.percentile(a[:, 1], (5, 50, 95)).tolist()
    return out


def main():
    cases = [(1, 1.5, "one", cd, 200) for cd in (0.61, 0.70)]
    cases += [(3, d, h, cd, 200) for d in (1.0, 1.5) for h in ("one", "each") for cd in (0.61, 0.70)]
    with Pool(6, maxtasksperchild=1) as pool:      # one fresh process per case: the module is patched
        res = pool.map(evaluate, cases)
    # the unpatched law at C_d = 0.61 must reproduce the report's selected design (f_min 0.967 nominal at 120 L/min)
    ref = res[0]["V120"]
    assert abs(ref["f_min"] - 0.967) < 0.002 and abs(ref["dp_Pa"] - 24.7e3) < 300, ref
    for r in res:
        print(r["n_holes"], "x", r["hole_mm"], r["headers"], "cd", r["cd"], " ".join(
            f"| V{V:g}: f_min {r[f'V{V:g}']['f_min']:.3f} wc {r[f'V{V:g}']['f_wc']:.3f} "
            f"p5 {r[f'V{V:g}']['mc_f_min_p5_p50_p95'][0]:.3f} dp {r[f'V{V:g}']['dp_Pa']:.0f} "
            f"v {r[f'V{V:g}']['v_row_header']:.2f}/{r[f'V{V:g}']['v_main_header']:.2f}" for V in FLOWS))
    projpaths.dump(res, os.path.join(projpaths.ROOT, "results", "phase1", "battery", "batt_manifold_holes.json"))


if __name__ == "__main__":
    main()
