"""Can an i3-type spiral water jacket cool the motor if it carries AC-110 instead of water-glycol? (PR2 follow-up, 2026-11-17, D53)

Geometry: 2015 BMW i3 motor, spiral Al cooling jacket around the stator, channel about 25 x 11.5 mm (DOE/NREL FY2017 Electrification
APR, as in the team sheet Bmw추가.xlsx S23); stator OD 242 mm, stack length 132 mm (DOE 2017 EETT roadmap App. C, ORNL).
ASSUMED: jacket mean diameter 0.26 m, rib 5 mm between turns -> turns = 132 / (25 + 5) = 4.4, channel length = pi * 0.26 * 4.4.
Heat-transfer area = the stator-side wall of the channel (25 mm wide x length). Fully developed flow:
  laminar Nu = 5.0 for a 2.2:1 rectangular duct with one heated wall (approximately, Shah & London 1978); f Re = 69 (aspect 2.2).
  turbulent (Re > 3 000): Gnielinski; 2 300-3 000 = transitional: laminar value, Gnielinski as the upper bound Nu with Petukhov f (Incropera Ch. 8).
Fluids: AC-110 at 70 C (calc/fluids.py), WEG 50/50 at 65 C (Osman Table 1 constants, calc/fluids.py).
Question: UA of the jacket and the stator-to-coolant temperature difference for Q_mot = 5 kW, and the jacket pressure drop.
Writes results/phase1/motor/motor_jacket_check.json.  Run: .venv/bin/python calc/phase1/motor/motor_jacket_check.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import math
import os
import fluids

ROOT = projpaths.ROOT
W, H = 25e-3, 11.5e-3
Dh = 2 * W * H / (W + H)
turns = 0.132 / (W + 5e-3)
L = math.pi * 0.26 * turns
A_ht = W * L
Q_MOT = 5000.0
out = dict(Dh=Dh, L=L, turns=turns, A_ht=A_ht, cases={})


def run(fluid, T, lpm):
    p = fluids.props(fluid, T)
    u = lpm / 60000 / (W * H)
    Re = u * Dh / p["nu"]
    f_t = (0.790 * math.log(Re) - 1.64) ** -2
    Nu_t = (f_t / 8) * (Re - 1000) * p["Pr"] / (1 + 12.7 * math.sqrt(f_t / 8) * (p["Pr"] ** (2 / 3) - 1)) if Re > 2300 else None
    if Re < 3000:                       # laminar or transitional: laminar value (Gnielinski is valid from Re 3 000), turbulent as upper bound
        Nu, f = 5.0, 69.0 / Re
    else:
        Nu, f = Nu_t, f_t
    h = Nu * p["k"] / Dh
    h_up = (Nu_t if Nu_t else Nu) * p["k"] / Dh
    UA = h * A_ht
    dp = f * L / Dh * 0.5 * p["rho"] * u * u
    r = dict(fluid=fluid, T=T, lpm=lpm, u=u, Re=Re, Nu=Nu, h=h, UA=UA, dT_wall=Q_MOT / UA, dp=dp, h_upper=h_up, dT_wall_upper=Q_MOT / (h_up * A_ht))
    print(f"{fluid:7s} {lpm:4.1f} l/min: Re {Re:6.0f}  h {h:6.0f} (upper {h_up:5.0f}) W/m2K  UA {UA:6.1f} W/K  "
          f"dT(5 kW) {Q_MOT / UA:7.0f} K (upper-h {Q_MOT / (h_up * A_ht):5.0f} K)  dp {dp / 1e3:5.2f} kPa")
    return r


print(f"channel Dh {Dh * 1e3:.1f} mm, length {L:.2f} m ({turns:.1f} turns), heated area {A_ht:.3f} m2")
for fl, T, q in (("WEG", 65.0, 10.0), ("WEG", 65.0, 4.0), ("AC-110", 70.0, 10.0), ("AC-110", 70.0, 3.8)):
    out["cases"][f"{fl}_{q:.1f}"] = run(fl, T, q)
json.dump(out, open(os.path.join(ROOT, "results", "phase1", "motor", "motor_jacket_check.json"), "w"), indent=1)
