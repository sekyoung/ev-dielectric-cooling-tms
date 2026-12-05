"""Why does the A + E module CFD run hotter than the Phase 1 model? (user 2026-11-26)

Phase 1 A + E (results/phase1/inverter_deprecated/phase1_fd.json, A_ceramic_free t_s = 3 mm): T_j = 65 + fluid term + Q R''_FD / A_die, with the
Zukauskas staggered-bank h (calc/phase1/inverter_deprecated/correlations.py, incl. (Pr/Pr_s)^0.25) -> h_b 18,428 W/m2K on the base, 3-D FD of the
3 mm split Cu spreader + sinter + SiC (calc/phase1/inverter_deprecated/fd_conduction.py), fluid term 1.5 lane rises = 5.0 K.
Module CFD (results/phase1/inverter/cfd_module.json, tools/phase1/inverter/cfd_case_module.py pins): same pins, flow direction, 3.33 L/min, 6 x 113 W,
AC-110 65 C inlet, 3 mm Cu, die + sinter added as 3.63 K; constant fluid properties at 65 C.
Steps: (1) Phase 1 theta_j; (2) the same correlation with constant properties (Pr_s = Pr, mu_w = mu: what the CFD
assumes); (3) the h_b that makes the Phase 1 FD chain reproduce each CFD theta_j (c16, c24) = 'FD-equivalent h_b';
(4) Richardson bounds from c16 -> c24 (r = 1.5, order 1 and 2; two meshes cannot fix the order).
Output: results/phase1/inverter/ae_gap_check.json
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import sys

from scipy.optimize import brentq

ROOT = projpaths.ROOT
sys.path.insert(0, os.path.join(ROOT, "calc"))
import fd_conduction as FD  # noqa: E402
import fluids  # noqa: E402
import model as M  # noqa: E402

Q, A, T_IN, DJ = 113.0, 25e-6, 65.0, 3.63
b = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase1.json")))["best"]["A"]
g = {k: v * 1e-3 for k, v in b["g_mm"].items()}
fluid = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase1_fd.json")))["A"]["fluid_K"]


def theta(hb):
    """theta_j = T_j - T_in of the Phase 1 chain (ceramic-free, t_s 3 mm) for a base h_b."""
    s = FD.solve(hb, 0.5, 4, layers=FD.ceramic_free_layers(3.0), split_gap=(14.0, 16.0))
    return fluid + Q * s["R_fd"] * 1e-6 / A


out = dict(phase1=dict(hb=b["hb"], theta=theta(b["hb"]), fluid_K=fluid, info=b["info"]))
pin, Qm = M.circ_pin(g["d"]), b["Qmod_lpm"] / 60000
V, NL = Qm / (g["Hf"] * 34e-3), 30e-3 / g["SL"]
p0 = fluids.props("AC-110", T_IN)
T_ref = T_IN + 1.5 * Q / ((Qm / 3) * p0["rho"] * p0["cp"])
p = fluids.props("AC-110", T_ref)
hb_c, _, _, info_c = M.pin_region(pin, g["ST"], g["SL"], g["Hf"], V, NL, p, p["Pr"], p["mu"])
out["const_prop"] = dict(T_ref=T_ref, hb=hb_c, theta=theta(hb_c), info=info_c)
cfd = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter", "cfd_module.json")))["runs"]
for c in ("mod_pins_q3.33", "mod_pins_q3.33_c24"):
    th = cfd[c]["T_max_C"] + DJ - T_IN
    out[c] = dict(theta=th, hb_equiv=brentq(lambda x: theta(x) - th, 3000, 60000))
t16, t24 = out["mod_pins_q3.33"]["theta"], out["mod_pins_q3.33_c24"]["theta"]
h16, h24 = out["mod_pins_q3.33"]["hb_equiv"], out["mod_pins_q3.33_c24"]["hb_equiv"]
out["richardson"] = {f"p{k}": dict(theta=t24 - (t16 - t24) / (1.5 ** k - 1), hb=h24 + (h24 - h16) / (1.5 ** k - 1))
                     for k in (1, 2)}
json.dump(out, open(os.path.join(ROOT, "results", "phase1", "inverter", "ae_gap_check.json"), "w"), indent=1)
P1, CP = out["phase1"], out["const_prop"]
print(f"Phase 1: h_b {P1['hb']:.0f}, theta_j {P1['theta']:.2f} K (T_j {T_IN + P1['theta']:.1f} C)")
print(f"constant properties: h_b {CP['hb']:.0f} ({CP['hb'] / P1['hb'] - 1:+.1%}), theta_j {CP['theta']:.2f} K")
for c in ("mod_pins_q3.33", "mod_pins_q3.33_c24"):
    print(f"{c}: theta_j {out[c]['theta']:.2f} K -> FD-equivalent h_b {out[c]['hb_equiv']:.0f} "
          f"({out[c]['hb_equiv'] / P1['hb'] - 1:+.1%} vs Phase 1, {out[c]['hb_equiv'] / CP['hb'] - 1:+.1%} vs const-prop)")
for k, v in out["richardson"].items():
    print(f"Richardson {k}: theta_j {v['theta']:.1f} K, h_b {v['hb']:.0f}")
