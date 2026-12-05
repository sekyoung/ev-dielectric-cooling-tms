"""Fast-charge cooling architecture: on-board HX (B), on-board light-frame HX (B-light), charger-side HX with AC-110
looped out through the charger (B2) (D73 draft, 2026-11-30; user 11-30: "move the HX to the charger side ... we could go
two track").

Same method as calc/phase1/small_parts/v3_selection.py: gates, linear clipped 1-5 scales for measured criteria, qualitative 1-5 scores,
weighted sum, 5,000 Dirichlet(1) weight draws.

Common to all options (not counted): battery, 32 mm lines from the battery tees to the vehicle inlet, the two vehicle-side
dry-break coupling halves, the charge-current interlock, the fallback C (on-board chiller only, ~19 min).
On-board fast-charge parts per option:
  B       FC HX SWEP B427 2-pass 25 plates 45.3 kg (results/phase1/total_design_deprecated/fc_hx_sizing.json, D71), MAHLE eP80 1.45 kg (1.3-1.6 kg,
          pump_notes.typ D62), strainer F3 0.5 kg (ASSUMED), 2 x V2 normally closed 2 x 0.5 kg (ASSUMED, no mass published),
          flow meter 0.2 kg (ASSUMED).
  B-light the same with the B427 plate pack in a light automotive frame: 25 x 0.59 kg + 2.5 kg end plates/ports (ASSUMED).
  B2      charger supplies and takes back AC-110 through the couplings (charger: pump, HX/chiller, filter, dryer,
          dielectric-strength and fluid-type check, reservoir/level control). With the inlet couplings sealed when
          unplugged, the FC stub is dead-ended and the stopped PD drive pump blocks the drive loop, so V2, V5, eP80, F3, HX
          and flow meter leave the vehicle. The vehicle keeps (ASSUMED, own protection against the charger): inlet filter
          10 um rated 120 L/min 1.5 kg, relief to the tank 0.2 kg, dielectric/moisture sensor 0.1 kg.
Charge thermal margin: battery CFD at 4.8 C, 120 L/min, inlet 30 C -> core max 62.63 C (results/phase1/battery/cfd_batt_sb2.json,
  batt_sb2_gap_fc); limit 65 C.  B, B-light: HX with 20 C station coolant gives the 30 C battery inlet (D71).  B2: the
  charger can supply AC-110 at the station-coolant temperature 20 C directly (one HX approach fewer; ASSUMED same chiller
  temperature) -> core max 52.69 C from the same CFD at a 20 C inlet (batt_sb2_gap_fc_T20, 11-30; AC-110 properties at
  22 C; core-to-inlet rise 32.69 K vs 32.63 K at 30 C).
Driving penalty: 2.55-4.15 W/kg (results/phase1/total_design_deprecated/fc_hx_sizing.json, WLTC, regen 60 % / none); mid value used for the score.
Writes results/phase1/total_design_deprecated/fc_cooling_options.json.  Run: .venv/bin/python calc/phase1/total_design_deprecated/fc_cooling_options.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import random

ROOT = projpaths.ROOT
H = json.load(open(os.path.join(ROOT, "results", "phase1", "total_design_deprecated", "fc_hx_sizing.json")))
CFD = json.load(open(os.path.join(ROOT, "results", "phase1", "battery", "cfd_batt_sb2.json")))
B, B20 = CFD["batt_sb2_gap_fc"], CFD["batt_sb2_gap_fc_T20"]
WKG = H["penalty"]["W_per_kg"]
W_LO, W_HI = WKG["regen_0.6"], WKG["regen_0.0"]
HX = H["best_100"]["NC"]
T_CORE30, T_LIM = B["T_core_max_C"], 65.0
RISE = T_CORE30 - B["T_in_C"]

PARTS = {
    "B": {"FC HX (B427, 2-pass, 25 plates)": HX["mass"], "eP80 charging pump": 1.45, "strainer F3": 0.5,
          "2 x V2 (normally closed)": 1.0, "flow meter": 0.2},
    "B-light": {"FC HX (B427 plates, light frame)": HX["N"] * 0.59 + 2.5, "eP80 charging pump": 1.45, "strainer F3": 0.5,
                "2 x V2 (normally closed)": 1.0, "flow meter": 0.2},
    "B2": {"inlet filter 10 um": 1.5, "relief to tank": 0.2, "dielectric/moisture sensor": 0.1},
}
T_IN = {"B": 30.0, "B-light": 30.0, "B2": 20.0}
QUAL = {   # dielectric integrity, interface/standard burden, vehicle complexity (1-5, 5 = best)
    "B": dict(integrity=5, interface=3, complexity=2),
    "B-light": dict(integrity=5, interface=3, complexity=2),
    "B2": dict(integrity=2, interface=2, complexity=4),
}
QUAL_WHY = {
    "integrity": "B, B-light: the dielectric never leaves the vehicle (only station water-glycol crosses the plug); B2: the "
                 "vehicle's AC-110 mixes with the charger loop's ~15 L used by other vehicles -> particles, water, foreign "
                 "fluid reach the coolant that insulates package E unless the charger filters, dries and checks it",
    "interface": "B, B-light: water-glycol coupling, close to the liquid-cooled cable loops chargers already run (no "
                 "battery-coolant standard yet, B15); B2: an AC-110-specific loop and fluid standard at every charger",
    "complexity": "B, B-light: HX + pump + strainer + 2 valves + flow meter on board (B-light needs a custom frame); "
                  "B2: couplings + inlet filter + relief + sensor",
}
W = dict(driving=0.25, margin=0.20, integrity=0.25, interface=0.15, complexity=0.15)


def lin(v, v5, v1):
    return max(1.0, min(5.0, 1 + 4 * (v - v1) / (v5 - v1)))


out = dict(weights=W, qual_why=QUAL_WHY, T_core30=T_CORE30, rise=RISE, opt={})
for k in PARTS:
    m = sum(PARTS[k].values())
    p_mid = m * 0.5 * (W_LO + W_HI)
    t_core = B20["T_core_max_C"] if T_IN[k] == 20.0 else T_CORE30     # both from CFD
    s = dict(driving=lin(p_mid, 0.0, 200.0), margin=lin(T_LIM - t_core, 15.0, 0.0), **QUAL[k])
    tot = sum(W[q] * s[q] for q in W)
    out["opt"][k] = dict(parts=PARTS[k], mass=m, P_drive=(m * W_LO, m * W_HI), T_in=T_IN[k], T_core=t_core,
                         margin=T_LIM - t_core, scores=s, total=tot,
                         gates=dict(usabc_10min=t_core <= T_LIM, fallback_C=True))
    print(f"{k:8s}: on-board FC mass {m:5.1f} kg -> {m*W_LO:4.0f}-{m*W_HI:4.0f} W while driving; battery inlet {T_IN[k]:.0f} C, "
          f"core {t_core:.1f} C (margin {T_LIM-t_core:.1f} K); scores {{{', '.join(f'{q} {v:.2f}' for q, v in s.items())}}} "
          f"total {tot:.2f}")
random.seed(1)
N = 5000
wins = {k: 0 for k in PARTS}
for _ in range(N):
    g = [random.gammavariate(1, 1) for _ in W]
    w = dict(zip(W, [x / sum(g) for x in g]))
    tot = {k: sum(w[q] * out["opt"][k]["scores"][q] for q in W) for k in PARTS}
    wins[max(tot, key=tot.get)] += 1
out["dirichlet"] = dict(N=N, wins={k: v / N for k, v in wins.items()})
print("Dirichlet wins:", out["dirichlet"]["wins"])
json.dump(out, open(os.path.join(ROOT, "results", "phase1", "total_design_deprecated", "fc_cooling_options.json"), "w"), indent=1)
