"""PR1 Q&A checks (2026-11-09, log Q35/Q36). Reuses the existing models; changes nothing in them.

(1) Ceramic-free 3-D FD for every single-phase candidate. Same method as calc/phase1/inverter_deprecated/fd_correct.py for A: the candidate's h_b
    is unchanged, the DBC is replaced by a split Cu spreader t_s (2 mm gap at x = 14-16 mm), and
    T_j,max = T_in + coolant term (lumped) + Q_die R''_FD / A_die. A must reproduce results/phase1/inverter_deprecated/phase1_fd.json.
    Limit: FD applies a uniform h_b, so the extra benefit of a thick spreader under a jet's local h peak is not captured
    (same assumption as the DBC ranking).
    Then the Phase 1 matrix with every single-phase candidate ceramic-free (each at its best t_s). Insulation score 3 for
    live Cu in AC-110, as P1 in calc/phase1/inverter_deprecated/phase15_twophase.py. D stays on DBC (R245fa insulation not verified).
(2) Perturbation of the team-assigned qualitative scores (clogging, manufacturing, insulation, cost), which the
    random-weight check does not test:
    (a) one at a time, each score +-1 (clipped 1-5): does the winner change?
    (b) Monte Carlo, every score shifted independently by -1/0/+1 (uniform), baseline weights, n = 5000;
    (c) the same plus random Dirichlet weights (as the existing weight check);
    (d) systematic bias: all two-phase scores +1, all A-family scores -1, both;
    (e) break-even: uniform shift of the runner-up's qualitative scores that ties the leader.
    Applied to the Phase 1 matrix (FD basis, calc/phase1/inverter_deprecated/fd_correct.py) and the Phase 1.5b matrix (calc/phase1/inverter_deprecated/phase15_twophase.py).
Writes results/phase1/inverter_deprecated/pr1_qa_checks.json.  Run: .venv/bin/python calc/phase1/inverter_deprecated/pr1_qa_checks.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import copy
import json
import os
import random

import fd_conduction as FD
import run_phase1 as RP
import phase15_twophase as P15

ROOT = projpaths.ROOT
R1 = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase1.json")))
FDJ = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase1_fd.json")))
P15J = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase15_twophase.json")))
Q, A, T_IN = 113.0, 25e-6, 65.0
QK = ("clogging", "manufacturing", "insulation", "cost")
N, SEED = 5000, 7
out = {}

# ------------------------------------------------------------------ (1) ceramic-free FD for all single-phase candidates
print("## (1) Ceramic-free 3-D FD (same h_b, split Cu spreader)")
print("| cand | DBC T_j | t_s=1 | t_s=2 | t_s=3 | t_s=4 mm | best t_s | gain [K] |")
print("|---|---|---|---|---|---|---|---|")
cf = {}
for c in ("A", "B", "C1", "C2"):
    b, f = R1["best"][c], FDJ[c]
    rows = []
    for ts in (1.0, 2.0, 3.0, 4.0):
        s = FD.solve(b["hb"], 0.5, 4, layers=FD.ceramic_free_layers(ts), split_gap=(14.0, 16.0))
        Tj = T_IN + f["fluid_K"] + Q * s["R_fd"] * 1e-6 / A
        spread = (s["R_fd"] - s["R_fd_min"]) * Q / A * 1e-6 + b["dT_dies"]
        rows.append(dict(t_s=ts, R_fd=s["R_fd"], Tj_fd=Tj, dT_dies=spread))
    bst = min(rows, key=lambda r: r["Tj_fd"])
    cf[c] = dict(DBC_Tj=f["Tj_fd"], rows=rows, best=bst, gain=f["Tj_fd"] - bst["Tj_fd"])
    print(f"| {c} | {f['Tj_fd']:.1f} | " + " | ".join(f"{r['Tj_fd']:.1f}" for r in rows) +
          f" | {bst['t_s']:.0f} | {cf[c]['gain']:.1f} |")
ref = {r["t_s"]: r["Tj_fd"] for r in FDJ["A_ceramic_free"]}
err = max(abs(r["Tj_fd"] - ref[r["t_s"]]) for r in cf["A"]["rows"])
print(f"check: A reproduces phase1_fd.json A_ceramic_free within {err:.3f} K")
assert err < 0.01
out["ceramic_free_fd"] = cf

# Phase 1 matrix inputs, DBC (as fd_correct.py) and all-ceramic-free
best_dbc = {c: dict(Tjmax=FDJ[c]["Tj_fd"], dT_dies=FDJ[c]["dT_dies_fd"], dp=R1["best"][c]["dp"])
            for c in ("A", "B", "C1", "C2", "D")}
best_cf = copy.deepcopy(best_dbc)
for c in ("A", "B", "C1", "C2"):
    best_cf[c].update(Tjmax=cf[c]["best"]["Tj_fd"], dT_dies=cf[c]["best"]["dT_dies"])
QUAL1 = {k: {c: RP.QUAL[k][c] for c in RP.CANDS} for k in QK}
QUAL1_CF = copy.deepcopy(QUAL1)
for c in ("A", "B", "C1", "C2"):
    QUAL1_CF["insulation"][c] = 3          # live Cu spreader in AC-110 (P1 scoring in phase15_twophase.py)


def p1_tot(best, qual, w=RP.WEIGHTS):
    old = RP.QUAL
    RP.QUAL = qual
    try:
        return RP.decision(best, w)[1]
    finally:
        RP.QUAL = old


def p15_tot(qual, w=P15.W):
    old = P15.QUAL
    P15.QUAL = qual
    try:
        return P15.totals(P15J["options"], w)
    finally:
        P15.QUAL = old


base_dbc, base_cf = p1_tot(best_dbc, QUAL1), p1_tot(best_cf, QUAL1_CF)
assert abs(base_dbc["A"] - FDJ["decision_fd"]["total"]["A"]) < 1e-9 and abs(base_dbc["D"] - FDJ["decision_fd"]["total"]["D"]) < 1e-9
print("\nPhase 1 matrix, DBC (reproduces fd_correct):", {c: round(v, 2) for c, v in base_dbc.items()})
print("Phase 1 matrix, all single-phase ceramic-free:", {c: round(v, 2) for c, v in base_cf.items()},
      "| T_j:", {c: round(best_cf[c]["Tjmax"], 1) for c in best_cf})
out["matrix_cf"] = dict(Tj={c: best_cf[c]["Tjmax"] for c in best_cf}, total=base_cf, insulation_cf=3)

# ------------------------------------------------------------------ (2) qualitative-score perturbation


def clip(v):
    return min(5.0, max(1.0, v))


def one_at_a_time(qual, cands, tot_fn):
    """Each single score +-1. Returns the list of edits that change the winner."""
    t0 = tot_fn(qual)
    w0 = max(t0, key=t0.get)
    flips = []
    for k in QK:
        for c in cands:
            for d in (-1, 1):
                q = copy.deepcopy(qual)
                q[k][c] = clip(q[k][c] + d) if k in q else q[k][c]
                t = tot_fn(q)
                if max(t, key=t.get) != w0:
                    flips.append(f"{c} {k} {d:+d}")
    return w0, flips


def monte_carlo(qual, cands, tot_fn, weight_keys, rand_w):
    rnd = random.Random(SEED)
    wins = {}
    for _ in range(N):
        q = copy.deepcopy(qual)
        for k in QK:
            for c in cands:
                q[k][c] = clip(q[k][c] + rnd.choice((-1, 0, 1)))
        w = None
        if rand_w:
            g = [rnd.gammavariate(1, 1) for _ in weight_keys]
            w = {k: gi / sum(g) for k, gi in zip(weight_keys, g)}
        t = tot_fn(q, w)
        win = max(t, key=t.get)
        wins[win] = wins.get(win, 0) + 1
    return {c: v / N for c, v in sorted(wins.items(), key=lambda kv: -kv[1])}


def shifted(qual, cands, d):
    q = copy.deepcopy(qual)
    for k in QK:
        for c in cands:
            q[k][c] = clip(q[k][c] + d)
    return q


res2 = {}
# --- Phase 1 matrix (DBC basis; B, C1, C2 are gated out at T_j > 175 C)
for label, best, qual in (("phase1_DBC", best_dbc, QUAL1), ("phase1_allCF", best_cf, QUAL1_CF)):
    def tf(q, w=None, best=best):
        return p1_tot(best, q, w or RP.WEIGHTS)
    t0 = tf(qual)
    feas = [c for c in t0 if t0[c] > 0]
    w0, flips = one_at_a_time(qual, feas, tf)
    wkeys = [k for k in RP.WEIGHTS if RP.WEIGHTS[k] > 0]
    mc = monte_carlo(qual, feas, tf, wkeys, False)
    mcw = monte_carlo(qual, feas, tf, wkeys, True)
    ranked = sorted(feas, key=lambda c: -t0[c])
    lead, second = ranked[0], ranked[1]
    qw = sum(RP.WEIGHTS[k] for k in QK)
    be = (t0[lead] - t0[second]) / qw
    bias = {}
    for name, up, down in (("D all +1", ["D"], []), ("A all -1", [], ["A"]), ("both", ["D"], ["A"])):
        q = shifted(shifted(qual, up, 1), down, -1)
        t = tf(q)
        bias[name] = dict(winner=max(t, key=t.get), total={c: round(v, 2) for c, v in t.items() if v > 0})
    res2[label] = dict(base={c: round(v, 3) for c, v in t0.items()}, feasible=feas, winner=w0, single_edit_flips=flips,
                       n_single_edits=2 * len(QK) * len(feas),
                       mc_scores=mc, mc_scores_and_weights=mcw, breakeven_shift=dict(runner_up=second, points=be),
                       bias=bias)

# --- Phase 1.5b matrix (P1, A1, A2-Z, M2-Z feasible; A2-N and M2-N fail the mean-CHF gate)
QUAL15 = {k: {o: P15.QUAL[o][k] for o in P15.QUAL} for k in QK}


def q15_to_p15(q):
    return {o: {k: q[k][o] for k in QK} for o in P15.QUAL}


def tf15(q, w=None):
    return p15_tot(q15_to_p15(q), w or P15.W)


t0 = tf15(QUAL15)
assert abs(t0["P1"] - P15J["totals"]["P1"]) < 1e-9 and abs(t0["M2-Z"] - P15J["totals"]["M2-Z"]) < 1e-9
feas = [o for o in t0 if t0[o] > 0]
w0, flips = one_at_a_time(QUAL15, feas, tf15)
mc = monte_carlo(QUAL15, feas, tf15, list(P15.W), False)
mcw = monte_carlo(QUAL15, feas, tf15, list(P15.W), True)
qw = sum(P15.W[k] for k in QK)
TWO = ["A2-Z", "M2-Z", "A2-N", "M2-N"]
bias = {}
for name, up, down in (("two-phase all +1", TWO, []), ("P1/A1 all -1", [], ["P1", "A1"]), ("both", TWO, ["P1", "A1"])):
    q = shifted(shifted(QUAL15, up, 1), down, -1)
    t = tf15(q)
    bias[name] = dict(winner=max(t, key=t.get), total={c: round(v, 2) for c, v in t.items() if v > 0})


def family(d):
    return dict(A_family=sum(v for k, v in d.items() if k in ("P1", "A1")),
                two_phase=sum(v for k, v in d.items() if k not in ("P1", "A1")))


res2["phase15b"] = dict(base={c: round(v, 3) for c, v in t0.items()}, feasible=feas, winner=w0, single_edit_flips=flips,
                        n_single_edits=2 * len(QK) * len(feas),
                        mc_scores=mc, mc_scores_family=family(mc), mc_scores_and_weights=mcw,
                        mc_scores_and_weights_family=family(mcw),
                        breakeven_shift=dict(runner_up="M2-Z", points=(t0["P1"] - t0["M2-Z"]) / qw,
                                             runner_up_A1=(t0["P1"] - t0["A1"]) / qw),
                        bias=bias, weights_only_reference=P15J["win_share"])
res2["phase1_DBC"]["weights_only_reference"] = FDJ["decision_fd"]["random_wins"]
out["qual_perturbation"] = res2

print("\n## (2) Qualitative-score perturbation")
for k, r in res2.items():
    pct = lambda d: {c: f"{100 * v:.0f}%" for c, v in d.items()}
    print(f"\n[{k}] base {r['base']}  winner {r['winner']}")
    print(f"  single +-1 edits that change the winner: {r['single_edit_flips'] or 'none'}")
    print(f"  MC scores +-1, baseline weights: {pct(r['mc_scores'])}")
    print(f"  MC scores +-1 and random weights: {pct(r['mc_scores_and_weights'])}")
    if "weights_only_reference" in r:
        print(f"  (weights only, existing check: {pct(r['weights_only_reference'])})")
    if "mc_scores_family" in r:
        print(f"  by family: scores {pct(r['mc_scores_family'])}; scores+weights {pct(r['mc_scores_and_weights_family'])}")
    print(f"  break-even: runner-up needs +{r['breakeven_shift']['points']:.2f} on every qualitative score")
    for n, b in r["bias"].items():
        print(f"  bias '{n}': winner {b['winner']}  {b['total']}")

json.dump(out, open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "pr1_qa_checks.json"), "w"), indent=1, default=float)
print("\nwrote results/phase1/inverter_deprecated/pr1_qa_checks.json")
