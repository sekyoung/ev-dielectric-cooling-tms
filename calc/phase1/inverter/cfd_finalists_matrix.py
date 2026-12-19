"""Final decision among the three inverter finalists, every thermal and Δp input from the same module CFD
(tools/phase1/inverter/cfd_case_module.py -> calc/phase1/inverter/cfd_module_post.py -> results/phase1/inverter/cfd_module.json); user 11-20.

Finalists: Sung-type hybrid (feed sung), jet-fed gyroid (feed jetc), A + E (feed pins).
Per finalist, from its flow sweep (1.67 / 3.33 / 6.67 L/min per module):
  T_j     = T_Cu,max + 3.6 K (SiC die 0.18 mm / 300 W/mK + Ag sinter 50 um / 247 W/mK at 113 W per 25 mm2, calc/phase1/inverter_deprecated/stack.py)
  spread  = max - min of the die maxima in the domain (die-to-die uniformity)
  dp      = static inlet - outlet [kPa]
Two operating bases, as the brief allows: (a) equal flow 3.33 L/min (the design flow); (b) equal Δp, each design's
flow chosen so that Δp = 3 kPa (log-log interpolation along its sweep; well inside the DOE 13.8 kPa).
Scores and weights as calc/phase1/inverter_deprecated/final_matrix.py (single-phase: boiling safety 5): T_j 125 -> 5 / 175 -> 1, spread 0 -> 5 /
10 K -> 1, dp 0 -> 5 / 10 kPa -> 1; weights Phase 1 x 0.85 + boiling 0.15. Qualitative scores: A + E and gyroid as
final_matrix.QUAL; Sung-type hybrid 3 / 3 / 3 / 3 (assumption, report/phase1/inverter/instruction.md Q2).
Robustness: 5000 Dirichlet(1) random weight sets over all criteria, and the same with the qualitative criteria
removed (thermal + uniformity + dp only). Writes results/phase1/inverter/cfd_finalists.json.
Usage: .venv/bin/python calc/phase1/inverter/cfd_finalists_matrix.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import glob
import json
import math
import os
import random

from cfdpaths import cfd_case

ROOT = projpaths.ROOT
R = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter", "cfd_module.json")))["runs"]
STACK = 3.6
FIN = {"Sung-type hybrid": "sung_jets3",   # Sung's jet rows: 3 jet holes per channel per die (11-21; 1-jet "sung" also infeasible)
        "Jet-fed gyroid (jetc)": "jetc", "A + E (pins)": "pins"}
QUAL = {"Sung-type hybrid": dict(clogging=3, manufacturing=3, insulation=3, cost=3),
        "Jet-fed gyroid (jetc)": dict(clogging=2, manufacturing=2, insulation=3, cost=2),
        "A + E (pins)": dict(clogging=2, manufacturing=4, insulation=3, cost=4)}
P1W = dict(Tjmax=0.25, uniformity=0.10, dp=0.10, clogging=0.15, manufacturing=0.15, insulation=0.10, cost=0.15)
W = {k: 0.85 * v for k, v in P1W.items()} | {"boiling": 0.15}
lin = lambda v, a, b: max(1.0, min(5.0, 5 + (v - a) * (1 - 5) / (b - a)))


def sweep(feed):
    if feed not in {r["variant"] for r in R.values()}:
        return []
    pts = sorted((r["dp_kPa"], r["T_max_C"] + STACK, max(r["T_avg_dies_C"]) - min(r["T_avg_dies_C"]), r["Q_lpm"])
                 for c, r in R.items() if r["variant"] == feed)
    return pts


def interp(pts, dp, i_val):
    if len(pts) < 2:
        return None
    k = 0 if dp < pts[1][0] else len(pts) - 2 if dp >= pts[-2][0] else max(j for j in range(len(pts) - 1) if pts[j][0] <= dp)
    (p0, *v0), (p1, *v1) = pts[k], pts[k + 1]
    f = (math.log(dp) - math.log(p0)) / (math.log(p1) - math.log(p0))
    a, b = v0[i_val - 1], v1[i_val - 1]
    return a + f * (b - a)


out = {"basis": {}, "notes": "T_j = T_Cu,max + 3.6 K; spread from die-mean temperatures"}
for basis in ("equal_flow_3.33", "equal_dp_3kPa", "equal_dp_3kPa_c24"):
    rows = {}
    for name, feed in FIN.items():
        if basis.endswith("_c24"):                       # fine mesh: sung_jets3 -> sung_c24_jets3, others + _c24
            feed = "sung_c24_jets3" if feed == "sung_jets3" else feed + "_c24"
        pts = sweep(feed)
        if basis == "equal_flow_3.33":
            p = [x for x in pts if abs(x[3] - 3.33) < 0.01]
            if not p:
                continue
            dp, Tj, sp = p[0][0], p[0][1], p[0][2]
        else:
            dp = 3.0
            Tj, sp = interp(pts, dp, 1), interp(pts, dp, 2)
            if Tj is None:
                continue
        s = dict(Tjmax=lin(Tj, 125, 175), uniformity=lin(sp, 0, 10), dp=lin(dp * 1e3, 0, 10e3), boiling=5.0) | QUAL[name]
        rows[name] = dict(Tj=Tj, spread=sp, dp_kPa=dp, scores=s, total=sum(W[c] * s[c] for c in W))
    if len(rows) < 2:
        continue
    rnd = random.Random(1)
    wins, wins_th = {k: 0 for k in rows}, {k: 0 for k in rows}
    th = ("Tjmax", "uniformity", "dp")
    for _ in range(5000):
        g = {c: rnd.gammavariate(1, 1) for c in W}
        t = sum(g.values())
        wins[max(rows, key=lambda k: sum(g[c] / t * rows[k]["scores"][c] for c in W))] += 1
        g2 = {c: rnd.gammavariate(1, 1) for c in th}
        t2 = sum(g2.values())
        wins_th[max(rows, key=lambda k: sum(g2[c] / t2 * rows[k]["scores"][c] for c in th))] += 1
    for k in rows:
        rows[k].update(win_share=wins[k] / 5000, win_share_thermal_only=wins_th[k] / 5000)
    out["basis"][basis] = rows
    # feasibility: SiC junction limit 175 C (scale end, Phase 1); head-to-head Dirichlet among the feasible finalists
    feas = [k for k in rows if rows[k]["Tj"] <= 175]
    rnd = random.Random(2)
    w2 = {k: 0 for k in feas}
    for _ in range(5000):
        g = {c: rnd.gammavariate(1, 1) for c in W}
        w2[max(feas, key=lambda k: sum(g[c] * rows[k]["scores"][c] for c in W))] += 1
    w3 = {k: 0 for k in feas}
    for _ in range(5000):
        g = {c: rnd.gammavariate(1, 1) for c in th}
        w3[max(feas, key=lambda k: sum(g[c] * rows[k]["scores"][c] for c in th))] += 1
    for k in rows:
        rows[k].update(feasible=k in feas, win_share_feasible=w2.get(k, 0) / 5000,
                       win_share_thermal_only_feasible=w3.get(k, 0) / 5000)

# Total-pressure estimate (static + dynamic-head change, uniform patch velocities u = Q_domain / patch area) for jetc and
# A + E, from the areas in the function-object headers; manifold-to-manifold bound: no outlet recovery (Borda-Carnot
# K = 1 at the outlet) without / with inlet slot contraction (K_IN, assumed).
K_IN = 0.5


def area(case, fo):
    with open(sorted(glob.glob(os.path.join(cfd_case(case), "postProcessing", "fluid", fo, "*", "surfaceFieldValue.dat")))[0]) as fh:
        return float(next(ln for ln in fh if ln.startswith("# Area")).split(":")[1])


dyn = {"cases_3.33": {}, "K_in": K_IN}
for suf in ("", "_c24"):
    lead = {}
    for kind in ("static", "total"):
        tj = {}
        for feed in ("jetc", "pins"):
            pts = []
            for case, r in R.items():
                if r["variant"] != feed + suf:
                    continue
                m = json.load(open(os.path.join(cfd_case(case), "case_meta.json")))
                a_in, a_out = area(case, "inletP"), area(case, "outletP")
                u_in, u_out, rho = m["Q_domain"] / a_in, m["Q_domain"] / a_out, m["fluid"]["rho"]
                term = 0.5 * rho * (u_in ** 2 - u_out ** 2) / 1e3
                if not suf and abs(r["Q_lpm"] - 3.33) < 0.01:
                    lo = r["dp_kPa"] + 0.5 * rho * u_in ** 2 / 1e3
                    dyn["cases_3.33"][feed] = dict(A_in_mm2=a_in * 1e6, A_out_mm2=a_out * 1e6, u_in=u_in, u_out=u_out,
                                                  dp_static_kPa=r["dp_kPa"], dyn_kPa=term, dp_total_kPa=r["dp_kPa"] + term,
                                                  dp_manifold_kPa=[lo, lo + K_IN * 0.5 * rho * u_in ** 2 / 1e3])
                pts.append((r["dp_kPa"] + (term if kind == "total" else 0.0), r["dT_max"]))
            pts.sort()
            k = max([j for j in range(len(pts) - 1) if pts[j][0] <= 3.0], default=0)
            (p0, t0), (p1, t1) = pts[k], pts[k + 1]
            tj[feed] = math.exp(math.log(t0) + math.log(3.0 / p0) / math.log(p1 / p0) * math.log(t1 / t0))
        lead[kind] = tj["pins"] - tj["jetc"]
    dyn["jetc_lead_at_3kPa_K" + (suf or "_c16")] = lead
out["total_dp_estimate"] = dyn
json.dump(out, open(os.path.join(ROOT, "results", "phase1", "inverter", "cfd_finalists.json"), "w"), indent=1)
print(json.dumps(dyn, indent=1))
for basis, rows in out["basis"].items():
    print(f"\n{basis}")
    print("| finalist | T_j [C] | spread [K] | dp [kPa] | total | Dirichlet wins (all criteria) | wins (thermal + uniformity + dp only) |")
    for k, r in sorted(rows.items(), key=lambda kv: -kv[1]["total"]):
        print(f"| {k} | {r['Tj']:.1f} | {r['spread']:.1f} | {r['dp_kPa']:.2f} | {r['total']:.2f} | {100 * r['win_share']:.0f} % | {100 * r['win_share_thermal_only']:.0f} % |"
              + (f" feasible-only wins {100 * r['win_share_feasible']:.0f} %" if r["feasible"] else " T_j > 175 C: infeasible"))
