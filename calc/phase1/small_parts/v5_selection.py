"""V5 fast-charge check valve: three candidates, gates, weighted matrix and weight robustness (D72 draft, 2026-11-29).

Role (D71 draft): with V2 normally open and unpowered in drive, V5 is the only drive-mode barrier of the fast-charge
branch; in charging it passes 120 L/min of AC-110 (30 C), so its dp comes out of the FC HX allowance.
Same method as calc/phase1/small_parts/v3_selection.py: hard gates, linear clipped 1-5 scales, qualitative 1-5 scores, weighted sum,
5,000 Dirichlet(1) weight draws.

Candidates (1-1/4" class; data sources in refs/datasheets/):
  A  Bonomi S250-1-1/4", inline spring disc check, AISI 316, FKM (Viton) seat "bubble tight", cracking 1/2 psi,
     -4..302 F (-20..150 C), 250 psi WOG, Cv 35.84, 0.62 lb, female NPT (Bonomi_S250_InlineSpringCheck.pdf).
  B  Circle Seal 264A1-10PP, 200 series inline poppet check, 6061-T6 Al body, fluorosilicone O-ring (code 64:
     -80..+350 F, 0.5-1 psig cracking, defined at 5 cc/min), "zero leakage", 3000 psig, Cv 23.2 (pipe 10-12 column),
     1.60 lb (aluminium, -10PP), female NPT; PED: Al bodies limited to 93 C (CircleSeal_CheckValves_Catalog.pdf pp. 3-8).
  C  Spirax Sarco DCV4 DN40 disc check (wafer, no DN32 in the range), CF3M body, Viton soft seat (option, -25..+205 C,
     EN 12266-1 rate A "providing a differential pressure exists"), opening 20-28 mbar with the standard spring,
     Kv 26, 1.15 kg; between ASME 150/300 flanges (SpiraxSarco_DCV4_DiscCheck_TI-P134-04.pdf).
ASSUMED: two DN40 flanges + bolts for C 1.2 kg; Kv law turbulent, no viscosity factor (Re in the 32 mm line ~ 7,000,
  as for V2 in calc/phase1/total_design_deprecated/phase2_loop.py); AC-110 at 30 C.
Writes results/phase1/small_parts/v5_selection.json.  Run: .venv/bin/python calc/phase1/small_parts/v5_selection.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import random
import small_parts as SP

ROOT = projpaths.ROOT
FC = json.load(open(os.path.join(ROOT, "results", "phase1", "total_design_deprecated", "phase2_loop.json")))["fastcharge_external"]["120"]
ALLOW_NO_BEFORE_V5 = FC["hx_allowance_at_200kPa"] + FC["dp_check"]     # 111.1 kPa: HX allowance without V5
DP_MAX = ALLOW_NO_BEFORE_V5 - 100e3                                    # V5 may take this and leave the HX its 100 kPa

CAND = {
    "A": dict(name="Bonomi S250-1-1/4\" (inline spring disc, 316, FKM)", kv=35.84 / 1.156, mass=0.62 * 0.4536,
              t_min=-20.0, crack=0.5 * 6.895e3, tight=4, integ=4),
    "B": dict(name="Circle Seal 264A1-10PP (200 series poppet, Al, fluorosilicone)", kv=23.2 / 1.156, mass=1.60 * 0.4536,
              t_min=-62.0, crack=1.0 * 6.895e3, tight=5, integ=4),
    "C": dict(name="Spirax Sarco DCV4 DN40 (wafer disc, CF3M, Viton seat)", kv=26.0, mass=1.15 + 1.2,
              t_min=-25.0, crack=2.8e3, tight=4, integ=2),
}
QUAL_WHY = {
    "tight": "A: FKM seat 'bubble tight'; B: 'zero leakage', cracking defined at 5 cc/min; C: Viton soft seat EN 12266-1 "
             "rate A only 'providing a differential pressure exists' (drive-mode reverse dp is only 0.3-0.9 kPa)",
    "integ": "A, B: female NPT inline, any orientation, adapters to the 32 mm tube; C: wafer between two DN40 flanges "
             "(adds flanges and bolts, one size up from the 32 mm line)",
}
W = dict(dp=0.25, tight=0.25, cold=0.15, mass=0.20, integ=0.15)


def lin(v, v5, v1):
    return max(1.0, min(5.0, 1 + 4 * (v - v1) / (v5 - v1)))


out = dict(dp_max=DP_MAX, allowance_without_v5=ALLOW_NO_BEFORE_V5, weights=W, qual_why=QUAL_WHY, cand={})
for k, c in CAND.items():
    dp = max(SP.dp_kv(120.0, c["kv"], 30.0, viscous=False), c["crack"])
    gates = dict(soft_seat_tight=c["tight"] >= 4, dp_120=dp <= DP_MAX, cold_soak=c["t_min"] <= -40.0)
    s = dict(dp=lin(dp, 0.0, 15e3), tight=c["tight"], cold=lin(c["t_min"], -40.0, -10.0), mass=lin(c["mass"], 0.0, 3.0),
             integ=c["integ"])
    total = sum(W[q] * s[q] for q in W)
    out["cand"][k] = dict(c, dp120=dp, hx_allow_NO=ALLOW_NO_BEFORE_V5 - dp, hx_allow_NC=FC["hx_allowance_NC"] + FC["dp_check"] - dp,
                          gates=gates, feasible=all(gates.values()), scores=s, total=total)
    print(f"{k} {c['name']}: Kv {c['kv']:.1f}  dp(120 L/min) {dp/1e3:.1f} kPa -> HX NO {(ALLOW_NO_BEFORE_V5-dp)/1e3:.1f} kPa  "
          f"mass {c['mass']:.2f} kg  t_min {c['t_min']:.0f} C  gates {gates}  "
          f"scores {{{', '.join(f'{q} {v:.2f}' for q, v in s.items())}}}  total {total:.2f}")
random.seed(1)
N = 5000
wins, wins_f = {k: 0 for k in CAND}, {k: 0 for k in CAND}
feas = [k for k in CAND if out["cand"][k]["feasible"]]
for _ in range(N):
    g = [random.gammavariate(1, 1) for _ in W]
    w = dict(zip(W, [x / sum(g) for x in g]))
    tot = {k: sum(w[q] * out["cand"][k]["scores"][q] for q in W) for k in CAND}
    wins[max(tot, key=tot.get)] += 1
    if feas:
        wins_f[max(feas, key=lambda k: tot[k])] += 1
out["dirichlet"] = dict(N=N, wins={k: v / N for k, v in wins.items()}, wins_feasible={k: v / N for k, v in wins_f.items()})
print("Dirichlet wins (all):", out["dirichlet"]["wins"], " feasible only:", out["dirichlet"]["wins_feasible"])
json.dump(out, open(os.path.join(ROOT, "results", "phase1", "small_parts", "v5_selection.json"), "w"), indent=1)
