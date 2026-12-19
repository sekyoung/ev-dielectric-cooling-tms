"""Does the wavy-channel idea (Chamanroy & Khoshvaght-Aliabadi 2019) fit the inverter cold plate? (user question, 2026-11-09)

Paper: refs/Chamanroy-Khoshvaght_2019_IJTS_wavy-miniature-heat-sink-wavy-pin-fins.pdf (Int. J. Therm. Sci. 146:106071).
    Water at 300 K, Al heat sink, 8 square channels 1 x 1 mm, L = 100 mm; wavy: wavelength 10 mm, amplitude 1 mm.
    Inlet velocity 0.0335-0.3349 m/s (the paper states Re 100-1000; with D_h = 1 mm these velocities give Re ~ 40-390).
    Only the smooth straight/wavy channels are validated by experiment (+/-5 %); the pin-fin cases are CFD only.
    Pins 2.5 mm (streamwise) x 0.5 mm (spanwise), centred in the 1 mm channel -> 0.25 mm side gaps.
    Table 4 (very fine grid, 0.3349 m/s): smooth straight h 2411.1 W/m2K, dp 171.1 Pa; smooth wavy h 2795.4, dp 231.1 Pa.
Water at 300 K: Incropera et al., Fundamentals of Heat and Mass Transfer, 7th ed., Table A.6 (rho 997, mu 855e-6, Pr 5.83).

Checks (project models unchanged):
1. Regime: Re, Pr, laminar thermal entrance length L_th = 0.05 Re Pr D_h (Shah & London), L/L_th and L/lambda,
   for the paper and for design A's lane (flow length 30 mm, 3.33 L/min/module, AC-110 at 65 C; calc/phase1/inverter_deprecated/model.py).
2. Gap to close: straight plate fins in A's envelope (1 mm channel = D9 gap rule, 0.75 mm Cu fin = A's pin diameter,
   H 6 mm, L 30 mm, same flow), Stephan parallel-plate Nu as in model.validate_moreno. The ratio h_b(A) / h_b(straight)
   is the enhancement a wavy channel would need just to match design A.
3. Scaling of the paper's pinned channel to the >= 1 mm gap rule (D9): how many wavelengths fit in A's 30 mm lane.
Writes results/phase1/inverter_deprecated/wavy_check.json. Run: .venv/bin/python calc/phase1/inverter_deprecated/wavy_check.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import fluids
import correlations as co

ROOT = projpaths.ROOT
K_CU = 383.5
hb_A = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase1.json")))["best"]["A"]["hb"]

# 1a. paper regime (water 300 K, D_h = 1 mm, L = 100 mm, lambda = 10 mm)
rho_w, mu_w, Pr_w, Dh_p, L_p, lam = 997.0, 855e-6, 5.83, 1e-3, 100e-3, 10e-3
paper = {}
for V in (0.0335, 0.3349):
    Re = rho_w * V * Dh_p / mu_w
    Lth = 0.05 * Re * Pr_w * Dh_p
    paper[f"V={V}"] = dict(Re=Re, Pr=Pr_w, L_th_mm=Lth * 1e3, L_over_Lth=L_p / Lth, L_over_lambda=L_p / lam)
paper["smooth_wavy_vs_straight_at_Vmax"] = dict(h_ratio=2795.4 / 2411.1, dp_ratio=231.1 / 171.1)

# 1b + 2. design A envelope with straight plate fins, same flow
p = fluids.props("AC-110", 65.0)
Q = 10 / 3 / 60e3                       # m3/s per module
W, H, L, s, t = 34e-3, 6e-3, 30e-3, 1e-3, 0.75e-3
V = Q / (W * H * s / (s + t))
Dh = 2 * s
Re = V * Dh / p["nu"]
Lth = 0.05 * Re * p["Pr"] * Dh
Nu = co.stephan_parallel_plates(Re, p["Pr"], L, Dh)
h = Nu * p["k"] / Dh
eta = co.fin_eff(h, 2.0, t, K_CU, H)
hb = h * (s + 2 * H * eta) / (s + t)
inverter = dict(V=V, Re=Re, Pr=p["Pr"], L_th_mm=Lth * 1e3, L_over_Lth=L / Lth, L_over_lambda_paper=L / lam,
                h_straight=h, eta=eta, hb_straight=hb, hb_A=hb_A, enhancement_needed=hb_A / hb)

# 3. scale the paper's pinned channel so the 0.25 mm side gap becomes 1 mm
k = 1e-3 / 0.25e-3
scaled = dict(factor=k, channel_mm=1 * k, lambda_mm=lam * 1e3 * k, wavelengths_in_30mm=L / (lam * k))

out = dict(paper=paper, inverter_lane=inverter, scaled_to_gap_rule=scaled)
json.dump(out, open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "wavy_check.json"), "w"), indent=1)

for key, d in paper.items():
    print(f"paper {key}: " + ", ".join(f"{a} {b:.3g}" for a, b in d.items()))
print(f"inverter lane (straight fins, AC-110 65 C): V {V:.3f} m/s, Re {Re:.0f}, Pr {p['Pr']:.1f}, "
      f"L_th {Lth * 1e3:.0f} mm, L/L_th {L / Lth:.3f}, L/lambda {L / lam:.1f}")
print(f"  h {h:.0f} W/m2K, eta {eta:.2f}, h_b straight {hb:.0f} vs A {hb_A:.0f} -> enhancement needed x{hb_A / hb:.2f}")
print(f"paper pinned channel scaled x{k:.0f} to 1 mm gaps: channel {scaled['channel_mm']:.0f} mm, "
      f"lambda {scaled['lambda_mm']:.0f} mm, {scaled['wavelengths_in_30mm']:.2f} wavelengths in A's 30 mm lane")
