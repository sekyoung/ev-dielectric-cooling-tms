"""Phase 1 comparison: optimise each candidate under the same constraints at equal pumping power, then run
sensitivities, the ceramic-free variant and the weighted decision matrix. Writes results/phase1/inverter_deprecated/phase1.json and prints tables.

Run: .venv/bin/python calc/phase1/inverter_deprecated/run_phase1.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import itertools
import json
import math
import os
import random
import model as M
import stack

ROOT = projpaths.ROOT
OUT = os.path.join(ROOT, "results", "phase1", "inverter_deprecated")
os.makedirs(OUT, exist_ok=True)
mm = 1e-3
W_REF = 0.25            # W per module (heat-sink hydraulic power); Osman inverter 0.74 W / 3 modules
CANDS = ["A", "B", "C1", "C2", "D"]


def grids(gap_min=1.0):
    gaps = [g for g in (0.5, 0.75, 1.0, 1.25, 1.5, 2.0) if g >= gap_min - 1e-9]
    A = [dict(d=d * mm, ST=(d + gp) * mm, SL=(d + gp) * mm * math.sqrt(3) / 2, Hf=H * mm)
         for d, gp, H in itertools.product((0.75, 1.0, 1.5, 2.0, 2.5, 3.0), gaps, (2, 3, 4, 5, 6))]
    B = [dict(dj=D * mm, H=hd * D * mm) for D, hd in itertools.product((1.0, 1.5, 2.0, 2.5, 3.0, 4.0), (1, 2, 3, 4))]
    C1 = [dict(dj=D * mm, d=d * mm, ST=(d + gp) * mm, SL=(d + gp) * mm * math.sqrt(3) / 2, Hf=H * mm, r0=D * mm)
          for D, d, gp, H in itertools.product((1.5, 2.0, 2.38, 2.5, 3.0, 4.0), (0.75, 1.0, 1.5, 2.0), gaps, (2, 3, 4, 5, 6))]
    C2 = [dict(n_in=n, ws=w * mm, d=d * mm, ST=(d + gp) * mm, SL=(d + gp) * mm * math.sqrt(3) / 2, Hf=H * mm)
          for n, w, d, gp, H in itertools.product((1, 2, 3, 4), (1.0, 1.5, 2.0), (0.75, 1.0, 1.5, 2.0), gaps, (2, 3, 4, 5, 6))]
    D = [dict(d=d * mm, ST=(d + gp) * mm, SL=(d + gp) * mm * math.sqrt(3) / 2, Hf=H * mm, x_out=x)
         for d, gp, H, x in itertools.product((0.75, 1.0, 1.5, 2.0), gaps, (2, 3, 4, 5, 6), (0.3, 0.5, 0.7))]
    return dict(A=A, B=B, C1=C1, C2=C2, D=D)


def optimise(cand, W_ref=W_REF, basis=M.BASIS, gap_min=1.0, require=("dp", "flow", "vel", "gap")):
    """Best (lowest T_j,max) design of `cand` at W_ref satisfying the constraints in `require` (D: its own set)."""
    best = None
    for g in grids(gap_min)[cand]:
        r = M.at_pumping_power(cand, g, W_ref, basis)
        keys = ("dp", "chf", "gap") if cand == "D" else require
        if not all(r["ok"][k] for k in keys if k in r["ok"]):
            continue
        if best is None or r["Tjmax"] < best["Tjmax"]:
            best = r
    return best


def curve(cand, g, basis=M.BASIS, Ws=None):
    Ws = Ws or [0.01, 0.02, 0.05, 0.1, 0.2, 0.25, 0.4, 0.6, 0.8, 1.0, 1.5, 2.0]
    out = []
    for W in Ws:
        r = M.at_pumping_power(cand, g, W, basis)
        out.append(dict(W=r["W"], R=r["R_brief"], Q=r["Qmod_lpm"], dp=r["dp"], capped=r.get("flow_capped")))
    return out


def slim(r):
    if r is None:
        return None
    g = {k: (v if not isinstance(v, float) else round(v * 1e3, 4)) for k, v in r["g"].items() if k != "pin"}
    if "x_out" in r["g"]:
        g["x_out"] = r["g"]["x_out"]
    keep = ("cand", "Qmod_lpm", "dp", "W", "Rcond", "Rconv", "R_brief", "Tjmax", "dT_dies", "hb", "v_crit", "min_gap",
            "feasible", "warn", "flow_capped")
    d = {k: r.get(k) for k in keep}
    d["g_mm"] = g
    d["ok"] = r["ok"]
    d["info"] = {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r["info"].items()}
    return d


def table(rows, title):
    print(f"\n## {title}")
    print("| cand | geometry [mm] | Q [L/min/mod] | dp [kPa] | W [W/mod] | R''cond | R''conv | R''j-f (brief) | Tj,max [C] | dT dies [K] |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        if r is None:
            continue
        g = ", ".join(f"{k}={v}" for k, v in slim(r)["g_mm"].items())
        print(f"| {r['cand']} | {g} | {r['Qmod_lpm']:.2f} | {r['dp'] / 1e3:.2f} | {r['W']:.3f} | {r['Rcond']:.2f} | "
              f"{r['Rconv']:.2f} | {r['R_brief']:.1f} | {r['Tjmax']:.1f} | {r['dT_dies']:.1f} |")


# ------------------------------------------------------------------ decision matrix
QUAL = {   # 1-5 scores with justification (5 = best)
    "clogging": dict(A=2, B=5, C1=3, C2=2, D=2,
                     why="B: only nozzles (>= 1 mm) are forced passages. C1: nozzle + pin gaps on a short path. "
                         "A/C2/D: all flow through many pin gaps (A/D along 30 mm; C2 many slot+gap passages)."),
    "manufacturing": dict(A=4, B=5, C1=3, C2=2, D=1,
                          why="Pins on DBC Cu (LPBF/skiving/MIM) needed for A, C1, C2, D. C1 adds a molded jet plate; "
                              "C2 a multi-slot manifold with tight alignment; D adds a pressure-rated loop and condenser."),
    "insulation": dict(A=4, B=4, C1=4, C2=4, D=3,
                       why="A-C2 share AC-110 (>60 kV/2 mm, materials warranty). D: refrigerant in a pressurised "
                           "loop (R245fa: 5.3 bar at 65 C), separate from Phase 2 shared fluid."),
    "cost": dict(A=4, B=5, C1=3, C2=2, D=1,
                 why="Part count and process steps: B < A < C1 < C2 << D (extra condenser, receiver, pressure parts)."),
}
WEIGHTS = dict(Tjmax=0.25, uniformity=0.10, dp=0.10, chf_or_margin=0.0, clogging=0.15, manufacturing=0.15,
               insulation=0.10, cost=0.15)


def scale(vals, lower_better=True):
    lo, hi = min(vals.values()), max(vals.values())
    if hi - lo < 1e-12:
        return {k: 3.0 for k in vals}
    return {k: 1 + 4 * ((hi - v) / (hi - lo) if lower_better else (v - lo) / (hi - lo)) for k, v in vals.items()}


T_GATE = 175.0   # C, absolute SiC rating: candidates above it are infeasible (score 0 total)


def lin(v, best, worst):
    """Absolute 1-5 score: 5 at `best`, 1 at `worst`, clipped."""
    return max(1.0, min(5.0, 5 - 4 * (v - best) / (worst - best)))


def decision(best, weights=WEIGHTS):
    names = [c for c in CANDS if best.get(c)]
    S = dict(Tjmax={c: lin(best[c]["Tjmax"], 125.0, 175.0) for c in names},       # 125 C -> 5, 175 C -> 1
             uniformity={c: lin(best[c]["dT_dies"], 0.0, 10.0) for c in names},     # 0 K -> 5, 10 K -> 1
             dp={c: lin(best[c]["dp"], 0.0, M.BASIS["dp_cap"]) for c in names})     # 0 -> 5, cap -> 1
    for k, v in QUAL.items():
        S[k] = {c: v[c] for c in names}
    total = {c: (0.0 if best[c]["Tjmax"] > T_GATE else sum(weights[k] * S[k][c] for k in weights if k in S))
             for c in names}
    return S, total


def weight_sensitivity(best, n=5000, seed=1):
    rnd = random.Random(seed)
    keys = [k for k in WEIGHTS if WEIGHTS[k] > 0]
    wins = {c: 0 for c in CANDS}
    for _ in range(n):
        w = [rnd.gammavariate(1, 1) for _ in keys]
        s = sum(w)
        W = {k: wi / s for k, wi in zip(keys, w)}
        _, tot = decision(best, W)
        wins[max(tot, key=tot.get)] += 1
    scen = {
        "baseline": WEIGHTS,
        "thermal-first": dict(WEIGHTS, Tjmax=0.40, uniformity=0.10, clogging=0.10, manufacturing=0.10, cost=0.10, insulation=0.10, dp=0.10),
        "reliability-first": dict(WEIGHTS, Tjmax=0.15, clogging=0.25, manufacturing=0.20, insulation=0.10, cost=0.10, dp=0.10, uniformity=0.10),
        "cost-first": dict(WEIGHTS, Tjmax=0.15, cost=0.30, manufacturing=0.20, clogging=0.10, dp=0.10, uniformity=0.05, insulation=0.10),
    }
    scen_res = {}
    for name, w in scen.items():
        s = sum(w.values())
        _, tot = decision(best, {k: v / s for k, v in w.items()})
        scen_res[name] = dict(sorted(tot.items(), key=lambda kv: -kv[1]))
    return {c: wins[c] / n for c in CANDS}, scen_res


def main():
    res = {}
    print(f"# Phase 1 comparison at equal heat-sink pumping power W = {W_REF} W/module (AC-110, 65 C, 113 W/die)")
    best = {c: optimise(c) for c in CANDS}
    table([best[c] for c in CANDS], f"Best feasible design per candidate (W_ref = {W_REF} W/module)")
    res["best"] = {c: slim(best[c]) for c in CANDS}
    res["curves"] = {c: curve(c, best[c]["g"]) for c in CANDS if best[c] and c != "D"}

    # ---------------- sensitivities (each candidate re-optimised)
    sens = {}
    for label, kw in [("W=0.05", dict(W_ref=0.05)), ("W=0.77 (DOE dp x flow cap)", dict(W_ref=0.77)),
                      ("T_in=40C", dict(basis=dict(M.BASIS, T_in=40.0))), ("T_in=85C", dict(basis=dict(M.BASIS, T_in=85.0))),
                      ("Q_die=172W", dict(basis=dict(M.BASIS, Q_die=172.0))), ("AC-122", dict(basis=dict(M.BASIS, fluid="AC-122"))),
                      ("filter: gap>=0.5mm", dict(gap_min=0.5, basis=dict(M.BASIS, gap_min=0.5e-3)))]:
        rows = {c: optimise(c, **kw) for c in CANDS if c != "D"}
        sens[label] = {c: (None if r is None else dict(Tjmax=round(r["Tjmax"], 1), R=round(r["R_brief"], 2),
                                                        dp=round(r["dp"]), W=round(r["W"], 3), Q=round(r["Qmod_lpm"], 2)))
                       for c, r in rows.items()}
        rank = sorted([c for c in rows if rows[c]], key=lambda c: rows[c]["Tjmax"])
        print(f"\nSensitivity {label}: ranking by Tj,max = {rank}  " +
              ", ".join(f"{c}:{rows[c]['Tjmax']:.0f}C" for c in rank))
    res["sensitivity"] = sens

    # ---------------- equal flow comparison (brief: optional) at the DOE flow cap, same geometries
    eq = {c: M.evaluate(c, best[c]["g"], M.BASIS["Qmod_cap"]) for c in CANDS if c != "D"}
    table(list(eq.values()), "Same geometries at equal flow = 3.33 L/min/module")
    res["equal_flow"] = {c: slim(r) for c, r in eq.items()}

    # ---------------- decision matrix
    S, tot = decision(best)
    print("\n## Decision matrix (1-5, weighted)")
    print("| criterion | weight | " + " | ".join(CANDS) + " |")
    print("|---|---|" + "---|" * len(CANDS))
    for k in WEIGHTS:
        if k in S:
            print(f"| {k} | {WEIGHTS[k]:.2f} | " + " | ".join(f"{S[k][c]:.2f}" if c in S[k] else "-" for c in CANDS) + " |")
    print("| **total** | 1.00 | " + " | ".join(f"**{tot[c]:.2f}**" if c in tot else "-" for c in CANDS) + " |")
    print(f"(total = 0 when T_j,max > {T_GATE:.0f} C)")
    wins, scen = weight_sensitivity(best)
    print("\nRandom-weight (Dirichlet, n=5000) win share:", {c: f"{100 * v:.0f}%" for c, v in wins.items()})
    for name, t in scen.items():
        print(f"Scenario {name}: " + ", ".join(f"{c} {v:.2f}" for c, v in t.items()))
    winner = max(tot, key=tot.get)
    res["decision"] = dict(scores=S, total=tot, weights=WEIGHTS, qual=QUAL, random_wins=wins, scenarios=scen, winner=winner)

    # ---------------- ceramic-free variant for the winner (and C1/C2 for context)
    cf = {}
    for c in ("C1", "C2", winner):
        rows = []
        for ts in (1.0, 1.5, 2.0, 3.0):
            layers = stack.ceramic_free_stack(ts * mm)
            r = M.at_pumping_power(c, best[c]["g"], W_REF, M.BASIS, stack_layers=layers, t_base=ts * mm)
            rows.append(dict(t_s=ts, R=round(r["R_brief"], 2), Tjmax=round(r["Tjmax"], 1), Rcond=round(r["Rcond"], 2),
                             Rconv=round(r["Rconv"], 2)))
        cf[c] = rows
        print(f"\nCeramic-free {c}: " + "; ".join(f"t_s={x['t_s']}mm R''={x['R']} Tj={x['Tjmax']}" for x in rows))
    res["ceramic_free"] = cf
    res["validation"] = dict(osman=dict(published=11.8, model=round(M.validate_osman()["model"], 2)),
                             moreno_h=dict(published=17300, model=round(M.validate_moreno(4.0)["h_eff"])),
                             moreno_R=dict(published=17.4, model=round(M.validate_moreno(6.0)["R"], 2)),
                             moreno22_R=dict(published=21.2, model=round(M.validate_moreno(4.1)["R"], 2)))
    res["W_ref"] = W_REF
    with open(os.path.join(OUT, "phase1.json"), "w") as f:
        json.dump(res, f, indent=1, default=str)
    print(f"\nWinner (baseline weights): {winner}. Wrote results/phase1/inverter_deprecated/phase1.json")


if __name__ == "__main__":
    main()
