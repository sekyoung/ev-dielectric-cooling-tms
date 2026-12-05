"""Final weighted evaluation of every option of Phase 1 / 1.5 / 11-09 on one matrix (report/phase1/inverter_deprecated, last section).

Options (single-phase on package E = ceramic-free 3 mm Cu, AC-110 65 C; two-phase with R-1336mzz(Z) unless noted):
  A+E (selected), B+E, C1+E, C2+E      calc/phase1/inverter_deprecated/pr1_qa_checks.py (3-D FD, t_s = 3 mm); C1+E from cfd_C1.json when present (D43)
  F-1+E, F-2+E (gyroid)                cfd_F.json if present (h_b = A's model h_b x CFD ratio F/A, the model basis of
                                       the other single-phase rows), else the provisional estimate (estimates_tbd.json)
  D (R245fa, DBC; Phase 1)             phase1_fd.json; fails the DOE pressure limit (5.3 bar)
  A2-Z, M2-Z (DBC; 11-08)              phase15_twophase.json
  E7 (hybrid subcooled, E, 6 mm Cu)    e5_height.json (H 4 mm, t_s 6 mm, 40 K subcooling); local CHF margin from
                                       cfd_E3.json if present, else the Darcy estimate (estimates_tbd.json)
Criteria, scales and weights as the 11-08 matrix (calc/phase1/inverter_deprecated/phase15_twophase.py): Phase 1 weights x 0.85 + boiling safety 0.15;
T_j 125 -> 5 / 175 -> 1, die spread 0 -> 5 / 10 K -> 1, dp 0 -> 5 / 10 kPa -> 1. Boiling safety (5 for single-phase):
1 + 2 clip((m_local - 1)/0.5) + 2 clip(1 - x_hot/0.2), m_local = CHF margin at the die hot spot by the applicable correlation
(Zuber pool for the saturated low-velocity plates A2-Z, M2-Z; Sung & Mudawar 2006 for the subcooled slot-fed E7; the 11-08
matrix used the mean-flux margin). Gates: T_j <= 175 C, DOE pressure, >= 1 mm flow passages (D9), mean-flux CHF margin >= 1.
Qualitative scores (1-5, judgement, documented in QUAL). Scenarios, 5000 random weight sets (Dirichlet(1)) and 5000 random
+/-1 perturbations of the qualitative scores. Writes results/phase1/inverter_deprecated/final_matrix.json. Run: .venv/bin/python calc/phase1/inverter_deprecated/final_matrix.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import random
import fd_conduction as FD

ROOT = projpaths.ROOT
J = lambda n: json.load(open(projpaths.res(n + ".json")))
has = lambda n: projpaths.has_res(n + ".json")
P1, FDJ, QA, P15, E5, ES = J("phase1"), J("phase1_fd"), J("pr1_qa_checks"), J("phase15_twophase"), J("e5_height"), J("estimates_tbd")
CF = J("cfd_F") if has("cfd_F") else {}
CE = J("cfd_E3") if has("cfd_E3") else {}
Q, A = 113.0, 25e-6
P1W = dict(Tjmax=0.25, uniformity=0.10, dp=0.10, clogging=0.15, manufacturing=0.15, insulation=0.10, cost=0.15)
W = {k: 0.85 * v for k, v in P1W.items()} | {"boiling": 0.15}
QUAL = {   # judgement (1-5); single-phase on live Cu in AC-110: insulation 3 (as P1 in the 11-08 matrix)
    "A+E": dict(clogging=2, manufacturing=4, insulation=3, cost=4),    # pins on Cu (skiving/MIM/LPBF), all flow through gaps
    "B+E": dict(clogging=5, manufacturing=5, insulation=3, cost=5),
    "C1+E": dict(clogging=3, manufacturing=3, insulation=3, cost=3),
    "C2+E": dict(clogging=2, manufacturing=2, insulation=3, cost=2),
    "F-1+E": dict(clogging=1, manufacturing=2, insulation=3, cost=2),  # 0.65 mm passages need a filter; LPBF Cu lattice
    "F-2+E": dict(clogging=2, manufacturing=2, insulation=3, cost=2),  # 1.02 mm passages, tortuous 3-D path; LPBF Cu
    "D": dict(clogging=2, manufacturing=1, insulation=3, cost=1),      # Phase 1 scores (5.3 bar loop)
    "A2-Z": dict(clogging=2, manufacturing=2, insulation=3, cost=2),   # 11-08 scores
    "M2-Z": dict(clogging=2, manufacturing=1, insulation=3, cost=1.5), # 11-08 scores
    "E7": dict(clogging=2, manufacturing=1, insulation=3, cost=1),     # + slots over dies, 6 mm Cu, chiller for 24 C inlet;
}                                                                      # insulation 3 under the user's assumption (D24)


def tbd(v):
    return v is None


opts = []
spread_p1 = P1["best"]["A"]["dT_dies"]
for c in ("A", "B", "C1", "C2"):
    r = [x for x in QA["ceramic_free_fd"][c]["rows"] if x["t_s"] == 3.0][0]
    opts.append(dict(key=f"{c}+E", mode="1-phase", Tj=r["Tj_fd"], spread=r["dT_dies"], dp=P1["best"][c]["dp"],
                     flow=P1["best"][c]["Qmod_lpm"], src="model (FD)"))
if has("cfd_C1"):                                   # D43: C1 + E from our conjugate CFD in AC-110 (as F: A's model h_b x CFD ratio,
    CC = J("cfd_C1")                                 # area-scaled to the 11.33 mm model cell), instead of the separate-zone correlation
    c1 = next(o for o in opts if o["key"] == "C1+E")
    s1 = FD.solve(CC["hb_model_basis_area_scaled"], 0.5, 4, layers=FD.ceramic_free_layers(3.0), split_gap=(14.0, 16.0))
    c1.update(Tj=65.0 + FDJ["C1"]["fluid_K"] + Q * s1["R_fd"] * 1e-6 / A,
              spread=(s1["R_fd"] - s1["R_fd_min"]) * Q / A * 1e-6 + P1["best"]["C1"]["dT_dies"], src="CFD")
for k, name in (("F-1+E", "F1"), ("F-2+E", "F2")):
    cfd = CF.get(name) if isinstance(CF.get(name), dict) else None
    est = ES["gyroid"][name]
    hb = cfd["h_b_model_basis"] if cfd else est["h_b"]
    s = FD.solve(hb, 0.5, 4, layers=FD.ceramic_free_layers(3.0), split_gap=(14.0, 16.0))
    Tj = 65.0 + FDJ["A"]["fluid_K"] + Q * s["R_fd"] * 1e-6 / A
    opts.append(dict(key=k, mode="1-phase", Tj=Tj, spread=(s["R_fd"] - s["R_fd_min"]) * Q / A * 1e-6 + spread_p1,
                     dp=(cfd["dp_lane"] if cfd else est["dp_lane"]), flow=10 / 3, src="CFD" if cfd else "estimate (TBD)",
                     rule_ok=(k == "F-2+E")))
opts.append(dict(key="D", mode="2-phase", Tj=FDJ["D"]["Tj_fd"], spread=FDJ["D"]["dT_dies_fd"], dp=P1["best"]["D"]["dp"],
                 flow=P1["best"]["D"]["Qmod_lpm"], meets_DOE=False, m_mean=9, m_local=None, x_hot=0.3, src="model (FD)"))
for o in P15["options"]:
    if o["key"] in ("A2-Z", "M2-Z"):
        opts.append(dict(key=o["key"], mode="2-phase", Tj=o["Tj"], spread=o["spread"], dp=o["dp"], flow=o["Qmod_lpm"],
                         meets_DOE=o["meets_DOE"], m_mean=o["chf_margin_mean"], m_local=o["chf_margin_local_min"],
                         x_hot=o["x_peak_worst_die"], src="model (FD), Zuber"))
c7 = [c for c in E5["cases"] if abs(c["H"] - 4e-3) < 1e-9 and c["t_s"] == 6.0][0]
r7 = [x for x in c7["rows"] if x["dT_sub"] == 40][0]
e7 = ES["e3"]["H4"]
m7_rng = (e7["open_strip"]["margin40_E7"], e7["pins_to_slot"]["margin40_E7"])
if CE.get("H4_E7"):                                # CFD band flow; range = band velocity -10 % .. as computed
    m7_rng = (CE["H4_E7_U-10%"], CE["H4_E7"])
m7 = CE["H4_E7"] if CE.get("H4_E7") else sum(m7_rng) / 2
s7 = FD.solve(c7["h_b"], 0.5, 4, layers=FD.ceramic_free_layers(6.0), split_gap=(14.0, 16.0))
opts.append(dict(key="E7", mode="2-phase", Tj=c7["Tj"], spread=(s7["R_fd"] - s7["R_fd_min"]) * Q / A * 1e-6, dp=r7["dp"],
                 flow=10 / 3, meets_DOE=True, m_mean=r7["ch34_wet"] * c7["q_out"] / (66.5e4 * c7["wet"]) * c7["wet"],
                 m_local=m7, m_local_range=m7_rng, x_hot=0.0,
                 src="model (FD), Sung & Mudawar, " + ("CFD band flow" if CE.get("H4_E7") else "Darcy estimate (TBD)")))


def lin(v, best, worst):
    return float(min(5, max(1, 1 + 4 * (worst - v) / (worst - best))))


def scores(o, qual=QUAL):
    s = dict(Tjmax=lin(o["Tj"], 125, 175), uniformity=lin(o["spread"], 0, 10), dp=lin(o["dp"], 0, 10e3))
    if o["mode"] == "1-phase":
        s["boiling"] = 5.0
    else:
        m = o["m_local"] if o["m_local"] is not None else 0.0
        s["boiling"] = 1 + 2 * min(1, max(0, (m - 1) / 0.5)) + 2 * min(1, max(0, 1 - o["x_hot"] / 0.2))
    s.update(qual[o["key"]])
    gate = (o["Tj"] <= 175 and o.get("meets_DOE", True) and o.get("rule_ok", True) and o.get("m_mean", 9) >= 1)
    return s, gate


def totals(w, qual=QUAL):
    t = {}
    for o in opts:
        s, g = scores(o, qual)
        t[o["key"]] = sum(w[k] * s[k] for k in w) if g else 0.0
    return t


base = totals(W)
scen = {"baseline": W, "Phase 1 weights only": dict(P1W) | {"boiling": 0.0},
        "thermal-first": {k: (0.5 if k == "Tjmax" else 0.5 * v / (1 - W["Tjmax"])) for k, v in W.items()},
        "boiling-safety-first": {k: (0.3 if k == "boiling" else 0.7 * v / (1 - W["boiling"])) for k, v in W.items()},
        "cost/manufacturing-first": {k: (0.25 if k in ("cost", "manufacturing") else 0.5 * v / (1 - W["cost"] - W["manufacturing"]))
                                     for k, v in W.items()}}
scen_t = {n: totals(w) for n, w in scen.items()}
rnd = random.Random(1)
keys = list(W)
wins = {o["key"]: 0 for o in opts}
for _ in range(5000):
    g = [rnd.gammavariate(1, 1) for _ in keys]
    t = totals({k: x / sum(g) for k, x in zip(keys, g)})
    wins[max(t, key=t.get)] += 1
qwins = {o["key"]: 0 for o in opts}
for _ in range(5000):
    q = {k: {c: min(5, max(1, v + rnd.choice((-1, 0, 1)))) for c, v in d.items()} for k, d in QUAL.items()}
    t = totals(W, q)
    qwins[max(t, key=t.get)] += 1
# F-2's CFD dp vs Kemerli: our set-up gives F1_val (Kemerli's own case) dp / dp_paper ~ 3 while h matches within 9 %.
# Sensitivity: F-2's dp scaled to the paper's level (CFD dp / that factor); without F1_val, the Ergun-scaled estimate.
f2 = next(o for o in opts if o["key"] == "F-2+E")
val = CF.get("F1_val") if isinstance(CF.get("F1_val"), dict) else None
f2_dp_alt = (f2["dp"] / (val["dp"] / val["dp_paper"])) if (val and isinstance(CF.get("F2"), dict)) else ES["gyroid"]["F2"]["dp_lane"]
f2_dp_est = dict(f2, dp=f2_dp_alt)
f2_total_dp_est = sum(W[k] * scores(f2_dp_est)[0][k] for k in W)
# systematic bias: uniform shift of the best two-phase option's four qualitative scores at which it ties with A + E
QW = sum(W[c] for c in ("clogging", "manufacturing", "insulation", "cost"))
S = {o["key"]: scores(o)[0] for o in opts}
G = {o["key"]: scores(o)[1] for o in opts}
best1 = max((o for o in opts if o["mode"] == "1-phase"), key=lambda o: base[o["key"]])["key"]
best2 = max((o for o in opts if o["mode"] == "2-phase"), key=lambda o: base[o["key"]])["key"]
out = dict(options=opts, scores=S, gates=G, weights=W, totals=base, scenarios=scen_t,
           win_share_random_weights={k: v / 5000 for k, v in wins.items()},
           win_share_random_qual={k: v / 5000 for k, v in qwins.items()}, best_single=best1, best_two=best2,
           F2_total_at_estimated_dp=f2_total_dp_est, F2_dp_alt=f2_dp_alt,
           bias_tie_shift_best_two=(base["A+E"] - base[best2]) / QW,
           best_two_total_qual_plus1=totals(W, QUAL | {best2: {c: min(5, v + 1) for c, v in QUAL[best2].items()}})[best2])
json.dump(out, open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "final_matrix.json"), "w"), indent=1)
print("| option | T_j | spread | dp kPa | boiling | gate | total | wins (weights / qual) | source |")
for o in sorted(opts, key=lambda o: -base[o["key"]]):
    k = o["key"]
    print(f"| {k} | {o['Tj']:.1f} | {o['spread']:.1f} | {o['dp'] / 1e3:.2f} | {S[k]['boiling']:.2f} | {'ok' if G[k] else 'FAIL'} | "
          f"{base[k]:.2f} | {100 * wins[k] / 5000:.0f} % / {100 * qwins[k] / 5000:.0f} % | {o['src']} |")
for n, t in scen_t.items():
    print(f"{n}: " + ", ".join(f"{k} {v:.2f}" for k, v in sorted(t.items(), key=lambda x: -x[1])[:4]))
print(f"bias: {best2} ties with A+E at +{out['bias_tie_shift_best_two']:.2f} on all four qualitative scores; at +1: {out['best_two_total_qual_plus1']:.2f}")
print(f"F-2+E total at the paper-level dp ({f2_dp_alt / 1e3:.2f} kPa): {f2_total_dp_est:.2f}")
print("best single-phase:", best1, " best two-phase:", best2, " E7 local margin range", [round(x, 2) for x in m7_rng])
