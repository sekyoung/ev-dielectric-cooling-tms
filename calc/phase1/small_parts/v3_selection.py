"""V3 radiator-bypass valve: three candidates, gates, weighted matrix and weight robustness (D70 draft, 2026-11-29).

Same method as the inverter finalists (calc/phase1/inverter/cfd_finalists_matrix.py): hard gates, linear clipped 1-5 scales for the
measured criteria, qualitative 1-5 scores for the rest, weighted sum, then 5,000 Dirichlet(1) weight draws.

Candidates (data sources):
  A  AMOT model E thermostatic valve, 1/2" EF, wax element code 150 (crack 60 C, full open 71 C, 104 C max cont.),
     Viton seals; Kv 4.0; 7.5 kg (refs/datasheets/AMOT_ModelE_ThermostaticValve_0820rev16.pdf pp. 7-9, 12).
  B  Rheinmetall (Pierburg) 3-way switching valve with position feedback, High Flow CSV: <= 50 l/min, < 200 mbar at
     25 l/min, 1.8 bar closed, media -40..+140 C, 12/24 V, SENT/analog feedback, fail-safe position selectable
     (refs/datasheets/Rheinmetall_CoolantValves_page.html). Kv = 1.5 / sqrt(0.2) = 3.35 m3/h (water).
  C  Rheinmetall (Pierburg) proportional coolant valve (the V1 part): <= 60 l/min, < 350 mbar at 60 l/min, coolant
     -40..+90 C, < 1 A, no holding current, OBD II diagnosis (refs/datasheets/Rheinmetall_ProportionalCoolantValve_page_de.html,
     read 11-29). Kv = 3.6 / sqrt(0.35) = 6.08 m3/h.
  ASSUMED: B and C mass 0.5 kg each (no mass published; same basis as V1 in calc/phase1/total_design_deprecated/separate_baseline.py); Fv (AMOT viscosity
  factor, calc/phase1/small_parts/small_parts.py) applied to all three; a wax element that loses its charge returns to the cold position
  (= bypass) (usual wax-thermostat behaviour, not stated by AMOT).
Loop numbers from results/phase1/total_design_deprecated/phase2_loop.json (warm points) and the cold path of calc/phase1/total_design_deprecated/power_chain.py.
Writes results/phase1/small_parts/v3_selection.json.  Run: .venv/bin/python calc/phase1/small_parts/v3_selection.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import math
import os
import random
import small_parts as SP

ROOT = projpaths.ROOT
R = json.load(open(os.path.join(ROOT, "results", "phase1", "total_design_deprecated", "phase2_loop.json")))
COP = R["assumptions"]["COP"]

CAND = {
    "A": dict(name="AMOT model E 1/2\" EF, element 150", kv=4.0, mass=7.5, t_max=104.0, crack=60.0, full=71.0,
              failsafe=2, control=1, compat=4),
    "B": dict(name="Rheinmetall 3-way switching valve, position feedback (High Flow CSV)", kv=1.5 / math.sqrt(0.2),
              mass=0.5, t_max=140.0, crack=None, full=None, failsafe=5, control=3, compat=2),
    "C": dict(name="Rheinmetall proportional coolant valve (V1 part)", kv=3.6 / math.sqrt(0.35), mass=0.5, t_max=90.0,
              crack=None, full=None, failsafe=2, control=5, compat=2),
}
QUAL_WHY = {
    "failsafe": "A: no electrics, but a failed element sits in the bypass position (assumed); B: fail-safe position "
                "selectable -> 'through the radiator'; C: no holding current -> stays where it was on power loss",
    "control": "A: fixed set point, no override; B: on/off with position feedback; C: proportional with OBD II diagnosis",
    "compat": "A: metal body, Viton seals listed (FKM is the AC-110 basis); B, C: plastic body, seal material not stated",
}
W = dict(radiator=0.25, t_margin=0.15, mass=0.15, dp=0.10, failsafe=0.15, control=0.10, compat=0.10)
T_REQ = max(R["best"][k]["T_mot_out"] for k in R["best"])        # 99.7 C
T_LOW = min(R["best"][k]["T_mot_out"] for k in R["best"])        # 53.6 C


def lin(v, v5, v1):
    """Linear clipped score: v5 -> 5, v1 -> 1."""
    return max(1.0, min(5.0, 1 + 4 * (v - v1) / (v5 - v1)))


def cold_flow(kv):
    """Relief-limited cold-start flow [L/min] at -20 C with this V3 (calc/phase1/total_design_deprecated/power_chain.py cold_outlet, V3 swapped)."""
    def outlet(v):
        r = v / 10.0
        return (129.4e3 * r + 47.4e3 * r * r + SP.dp_filter(v, -20.0)[0] + SP.dp_kv(v, SP.KV_V1, -20.0)
                + SP.dp_kv(v, kv, -20.0))
    lo, hi = 1.0, 10.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if outlet(mid) <= SP.P_RELIEF else (lo, mid)
    return lo


out = dict(T_req=T_REQ, T_low=T_LOW, weights=W, qual_why=QUAL_WHY, cand={})
for k, c in CAND.items():
    # radiator use at the warm points: wax element open fraction from the motor outlet; electric valves fully open
    extra_comp, pts = 0.0, {}
    for p, b in R["best"].items():
        T = b["T_mot_out"]
        if c["crack"] is None:
            f = 1.0
        else:
            f = min(1.0, max(0.0, (T - c["crack"]) / (c["full"] - c["crack"])))
        if f < 1.0:
            # bypassed share of the radiator duty goes to the chiller (radiator UA ~ flow^0.565 ignored: conservative-low)
            dq = (1 - f) * b["Q_rad"]
            extra_comp = max(extra_comp, dq / COP[str(float(b["T_amb"]))])
        pts[p] = dict(T_mot_out=T, open=f, above_rating=T > c["t_max"])
    n_over = sum(v["above_rating"] for v in pts.values())
    dp_cold10 = SP.dp_kv(10.0, c["kv"], -20.0)
    dp_warm = SP.dp_kv(R["best"]["peak_40"]["x"] * 10.0, c["kv"], R["best"]["peak_40"]["T_mot_out"])
    vc = cold_flow(c["kv"])
    gates = dict(temperature=c["t_max"] >= T_REQ, radiator_full_open=extra_comp == 0.0, failsafe_radiator=c["failsafe"] >= 4)
    s = dict(radiator=lin(extra_comp, 0.0, 1000.0), t_margin=lin(c["t_max"] - T_REQ, 30.0, -10.0),
             mass=lin(c["mass"], 0.0, 8.0), dp=lin(dp_cold10, 0.0, 10e3),
             failsafe=c["failsafe"], control=c["control"], compat=c["compat"])
    total = sum(W[q] * s[q] for q in W)
    out["cand"][k] = dict(c, points=pts, n_points_above_rating=n_over, extra_comp_W=extra_comp, dp_cold10=dp_cold10,
                          dp_warm=dp_warm, cold_flow=vc, gates=gates, feasible=all(gates.values()), scores=s, total=total)
    print(f"{k} {c['name']}: Kv {c['kv']:.2f}  dp warm {dp_warm/1e3:.2f} kPa  cold(10 L/min) {dp_cold10/1e3:.1f} kPa  "
          f"cold flow {vc:.2f} L/min  extra comp {extra_comp:.0f} W  points > rating {n_over}  gates {gates}  "
          f"scores {{{', '.join(f'{q} {v:.2f}' for q, v in s.items())}}}  total {total:.2f}")

# weight robustness: Dirichlet(1) draws over the 7 criteria
random.seed(1)
wins, wins_feas = {k: 0 for k in CAND}, {k: 0 for k in CAND}
N = 5000
feas = [k for k in CAND if out["cand"][k]["feasible"]]
for _ in range(N):
    g = [random.gammavariate(1, 1) for _ in W]
    w = dict(zip(W, [x / sum(g) for x in g]))
    tot = {k: sum(w[q] * out["cand"][k]["scores"][q] for q in W) for k in CAND}
    wins[max(tot, key=tot.get)] += 1
    if feas:
        wins_feas[max(feas, key=lambda k: tot[k])] += 1
out["dirichlet"] = dict(N=N, wins={k: v / N for k, v in wins.items()}, wins_feasible={k: v / N for k, v in wins_feas.items()})
print("Dirichlet wins (all):", out["dirichlet"]["wins"], " feasible only:", out["dirichlet"]["wins_feasible"])
json.dump(out, open(os.path.join(ROOT, "results", "phase1", "small_parts", "v3_selection.json"), "w"), indent=1)
