"""Pick the 'overall best' battery-gap surface option by a weighted score (2026-11-21, user: rerun heat best, pressure
best and overall best under the optimised flow splitter).

Candidates and their CFD results (results/phase1/battery/cfd_batt.json, 55 kW, even split): P2 plain 2 mm (design), P4 plain 4 mm,
R4 straight fins 4 mm, W4 Zhao wavy fins 4 mm, S2 Suresh rippled walls 2 mm (2-D, values scaled to the full heat).
Heat best = lowest face T_max (R4); pressure best = lowest gap dp (P4).
Criteria and weights (ASSUMED, sensitivity below):
  face T_max 0.35, face spread 0.20, gap dp 0.10 (small weight: with the optimised slots, 443 Pa per gap, the gap's own
  8-19 Pa hardly changes the split, results/phase1/battery/batt_manifold.json), pack length 0.15 (2 mm gaps 1, 4 mm gaps +4 % length 0),
  manufacturability and cost 0.20 (plain cell faces 1.0, rippled walls 0.5, straight fins 0.3, wavy fins 0.2; ASSUMED).
Each quantitative criterion is min-max normalised over the candidates (best = 1, worst = 0).
Sensitivity: each weight x0.5 and x1.5 in turn (others renormalised); report how often the winner changes.
Output: results/phase1/battery/batt_surface_score.json.  Run: .venv/bin/python calc/phase1/battery/batt_surface_score.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os

ROOT = projpaths.ROOT
cfd = json.load(open(os.path.join(ROOT, "results", "phase1", "battery", "cfd_batt.json")))
C = {"P2": "P2", "P4": "P4", "R4": "R4", "W4": "W4", "S2": "S2"}
raw = {k: dict(tmax=cfd[v]["face_max_scaled"], spread=cfd[v]["face_spread_scaled"], dp=cfd[v]["dp"],
               length=1.0 if k in ("P2", "S2") else 0.0, mfg={"P2": 1.0, "P4": 1.0, "S2": 0.5, "R4": 0.3, "W4": 0.2}[k])
       for k, v in C.items()}
W0 = dict(tmax=0.35, spread=0.20, dp=0.10, length=0.15, mfg=0.20)


def norm(crit, lower_better=True):
    vals = [raw[k][crit] for k in raw]
    lo, hi = min(vals), max(vals)
    return {k: ((hi - raw[k][crit]) if lower_better else (raw[k][crit] - lo)) / (hi - lo) for k in raw}


N = dict(tmax=norm("tmax"), spread=norm("spread"), dp=norm("dp"), length={k: raw[k]["length"] for k in raw},
         mfg={k: raw[k]["mfg"] for k in raw})


def score(w):
    s = sum(w.values())
    return {k: sum(w[c] / s * N[c][k] for c in w) for k in raw}


base = score(W0)
win = max(base, key=base.get)
flips = []
for c in W0:
    for fac in (0.5, 1.5):
        w = dict(W0)
        w[c] *= fac
        sc = score(w)
        flips.append(dict(weight=c, factor=fac, winner=max(sc, key=sc.get)))
out = dict(raw=raw, weights=W0, normalised=N, score=base, overall_best=win, heat_best=min(raw, key=lambda k: raw[k]["tmax"]),
           pressure_best=min(raw, key=lambda k: raw[k]["dp"]), sensitivity=flips,
           winner_kept=sum(f["winner"] == win for f in flips) / len(flips))
json.dump(out, open(os.path.join(ROOT, "results", "phase1", "battery", "batt_surface_score.json"), "w"), indent=1)
print("| option | T_max [K] | spread [K] | dp [Pa] | length | mfg | score |")
print("|---|---|---|---|---|---|---|")
for k in sorted(base, key=base.get, reverse=True):
    r = raw[k]
    print(f"| {k} | {r['tmax']:.2f} | {r['spread']:.2f} | {r['dp']:.1f} | {r['length']:.0f} | {r['mfg']:.1f} | {base[k]:.3f} |")
print(f"heat best {out['heat_best']}, pressure best {out['pressure_best']}, overall best {win}; "
      f"winner kept in {out['winner_kept']:.0%} of the weight variations ({[f['winner'] for f in flips]})")
