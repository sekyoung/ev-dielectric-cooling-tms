"""Re-score the three battery-gap options with the same-operating-point CFD (2026-11-21).

Same criteria, weights and min-max normalisation as calc/phase1/battery/batt_surface_score.py, but the thermal criteria now come from
results/phase1/battery/cfd_batt_sameop.json (55 kW, AC-110 30 C, per-cell flow 0.919 x mean = worst gap of the optimised splitter,
anisotropic cell cores): hottest cell core (replaces face T_max) and core spread (replaces face spread).
Candidates: P2 plain 2 mm, P4 plain 4 mm, R4 straight fins 4 mm. The cold plate is not scored here: it has no gap,
so pack length and manufacturability are not comparable on this scale; it is compared directly in the draft.
Weights (ASSUMED, as batt_surface_score.py): core T_max 0.35, core spread 0.20, gap dp 0.10, pack length 0.15
(2 mm gaps 1, 4 mm gaps 0), manufacturability/cost 0.20 (plain 1.0, straight fins 0.3).
Sensitivity: each weight x0.5 and x1.5 in turn.
Output: results/phase1/battery/batt_sameop_score.json.  Run: .venv/bin/python calc/phase1/battery/batt_sameop_score.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os

ROOT = projpaths.ROOT
cfd = json.load(open(os.path.join(ROOT, "results", "phase1", "battery", "cfd_batt_sameop.json")))
CASES = {"P2": "batt_cP2", "P4": "batt_cP4", "R4": "batt_cR4"}
raw = {k: dict(tmax=cfd[v]["core_max"], spread=cfd[v]["core_spread"], dp=cfd[v]["dp"],
               length=1.0 if k == "P2" else 0.0, mfg={"P2": 1.0, "P4": 1.0, "R4": 0.3}[k])
       for k, v in CASES.items()}
W0 = dict(tmax=0.35, spread=0.20, dp=0.10, length=0.15, mfg=0.20)


def norm(crit):
    vals = [raw[k][crit] for k in raw]
    lo, hi = min(vals), max(vals)
    return {k: (hi - raw[k][crit]) / (hi - lo) for k in raw}


N = dict(tmax=norm("tmax"), spread=norm("spread"), dp=norm("dp"),
         length={k: raw[k]["length"] for k in raw}, mfg={k: raw[k]["mfg"] for k in raw})


def score(w):
    s = sum(w.values())
    return {k: sum(w[c] / s * N[c][k] for c in w) for k in raw}


S = score(W0)
sens = []
for c in W0:
    for f in (0.5, 1.5):
        w = dict(W0, **{c: W0[c] * f})
        sc = score(w)
        sens.append(dict(weight=c, factor=f, winner=max(sc, key=sc.get)))
out = dict(raw=raw, weights=W0, normalised=N, score=S, winner=max(S, key=S.get), sensitivity=sens,
           winner_kept=sum(s["winner"] == max(S, key=S.get) for s in sens) / len(sens))
json.dump(out, open(os.path.join(ROOT, "results", "phase1", "battery", "batt_sameop_score.json"), "w"), indent=1)
for k in raw:
    print(k, {c: round(raw[k][c], 2) for c in raw[k]}, "score", round(S[k], 3))
print("winner", out["winner"], "kept in", out["winner_kept"] * 100, "% of weight changes")
for s in sens:
    print(s)
