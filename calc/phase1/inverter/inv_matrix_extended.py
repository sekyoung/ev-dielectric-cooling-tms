"""Finalist matrix at the DOE flow cap with par added and the brief's unscored criteria checked (review 1220 B2, R1-01, R4-15).

Inputs: results/phase1/inverter/cfd_module.json (standard-mesh module CFD at 3.33 L/min per module, AC-110 65 C, 6 x 113 W).
Rules, weights and judgement scores as calc/phase1/inverter/cfd_finalists_matrix.py (T_j = T_Cu,max + 3.6 K; scores 1-5
linear: T_j 125 -> 5 / 175 -> 1, die spread 0 -> 5 / 10 K -> 1, core dp 0 -> 5 / 10 kPa -> 1; boiling 5).
par (end-fed gyroid, same AM lattice as jetc) gets jetc's judgement scores (assumption: same printed copper lattice).
Brief criteria not in the 8-criterion matrix:
  R_th,j-f = (T_j,max - 65) / 113 W: at the common inlet and die heat a linear map of T_j,max, so not scored again
    (double counting); printed for the record.
  pumping power: hydraulic W_hyd = dp * V per module (eta_pump = 1); at equal flow it is proportional to dp, so its score
    duplicates the dp score; checked as a 9th criterion (0 W -> 5, 0.25 W/module ceiling of the correlation stage -> 1)
    in a deterministic total (weight 0.085, as dp, all weights rescaled to sum 1) and in the Dirichlet draws.
  flow uniformity: the CFD imposes equal slot flow (symmetry planes); a manifold estimate exists only for jetc, so not scored.
Robustness: 5000 Dirichlet(1) weight sets (seed 3) among the feasible finalists, 8 and 9 criteria.
Writes results/phase1/inverter/inv_matrix_extended.json.
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import random

ROOT = projpaths.ROOT
R = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter", "cfd_module.json")))["runs"]
CASES = {"A + E": "mod_pins_q3.33", "jetc": "mod_jetc_q3.33", "par": "mod_par_q3.33"}
QUAL = {"A + E": dict(clogging=2, manufacturing=4, insulation=3, cost=4),
        "jetc": dict(clogging=2, manufacturing=2, insulation=3, cost=2),
        "par": dict(clogging=2, manufacturing=2, insulation=3, cost=2)}
P1W = dict(Tjmax=0.25, uniformity=0.10, dp=0.10, clogging=0.15, manufacturing=0.15, insulation=0.10, cost=0.15)
W8 = {k: 0.85 * v for k, v in P1W.items()} | {"boiling": 0.15}
W9 = {k: v / 1.085 for k, v in (W8 | {"pump": 0.085}).items()}
lin = lambda v, a, b: max(1.0, min(5.0, 5 + (v - a) * (1 - 5) / (b - a)))

rows = {}
for n, c in CASES.items():
    r = R[c]
    Tj, sp, dp, ph = r["T_max_C"] + 3.6, max(r["T_avg_dies_C"]) - min(r["T_avg_dies_C"]), r["dp_kPa"], r["P_hyd_W"]
    s = dict(Tjmax=lin(Tj, 125, 175), uniformity=lin(sp, 0, 10), dp=lin(dp, 0, 10), boiling=5.0, pump=lin(ph, 0, 0.25)) | QUAL[n]
    rows[n] = dict(Tj=Tj, Rth_K_per_W=(Tj - 65) / 113.0, spread=sp, dp_kPa=dp, W_hyd_W_per_module=ph, scores=s,
                   total_8=sum(W8[k] * s[k] for k in W8), total_9=sum(W9[k] * s[k] for k in W9))


def wins(W, seed):
    rnd, w = random.Random(seed), {k: 0 for k in rows}
    for _ in range(5000):
        g = {c: rnd.gammavariate(1, 1) for c in W}
        w[max(rows, key=lambda k: sum(g[c] * rows[k]["scores"][c] for c in W))] += 1
    return {k: v / 5000 for k, v in w.items()}


th8, th9 = ("Tjmax", "uniformity", "dp"), ("Tjmax", "uniformity", "dp", "pump")
out = dict(basis="equal flow 3.33 L/min per module, standard mesh", rows=rows,
           wins_8=wins(W8, 3), wins_9=wins(W9, 3), wins_thermal_8=wins(th8, 3), wins_thermal_9=wins(th9, 3))
assert abs(rows["A + E"]["total_8"] - 3.19) < 0.005 and abs(rows["jetc"]["total_8"] - 2.90) < 0.005  # = cfd_finalists.json
projpaths.dump(out, os.path.join(ROOT, "results", "phase1", "inverter", "inv_matrix_extended.json"))
for k, r in rows.items():
    print(f"{k:6s} Tj {r['Tj']:.1f} Rth {r['Rth_K_per_W']:.3f} spread {r['spread']:.1f} dp {r['dp_kPa']:.2f} Whyd {r['W_hyd_W_per_module']:.3f}"
          f"  total8 {r['total_8']:.2f} total9 {r['total_9']:.2f}  scores {', '.join(f'{c} {v:.2f}' for c, v in r['scores'].items())}")
for k in ("wins_8", "wins_9", "wins_thermal_8", "wins_thermal_9"):
    print(k, {n: f"{100 * v:.0f} %" for n, v in out[k].items()})
