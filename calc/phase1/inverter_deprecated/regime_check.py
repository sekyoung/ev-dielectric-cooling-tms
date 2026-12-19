"""Flow-regime and variable-property checks for the selected design A. Writes results/phase1/inverter_deprecated/regime_check.json.

Part 1  Reynolds numbers of design A next to the cases where the papers used SST k-omega
        (Osman 2024: jet Re 1,400-6,250, WEG; Lee & Kim 2024 Table 2: Re_ch,avg 35-172, DI water, pin-fin MMC).
Part 2  Temperature dependence of Pr (mostly of viscosity). AC-110: nu = 8.11 cSt at 40 C, 2.22 cSt at 100 C (datasheet).
  2a  bulk: the coolant warms 65 -> ~72 C through a module; the model already uses properties at each die's bulk T.
  2b  wall: the heated surface is hotter than the bulk, so the near-wall viscosity is lower than a constant-property
      calculation assumes. Four treatments of the A pin bank, each pushed through the same 3-D FD conduction solve as
      the report (fd_conduction.py; DBC stack and ceramic-free 3 mm):
        as_modelled : Zukauskas (Pr/Pr_s)^0.25, Pr_s at the area-mean wetted-surface temperature T_f + eta_o (T_b - T_f)
                      (model.py since 2026-11-08)
        base        : same, Pr_s at the fin-base temperature T_b (model.py before 2026-11-08; ~1.3 K optimistic)
        sieder_tate : (mu/mu_s)^0.14 at the mean surface temperature instead of (Pr/Pr_s)^0.25
        none        : constant properties (Pr_s = Pr, mu_w = mu), the CFD's assumption
  2c  ranking: A, C1, C2 (all pin banks) re-evaluated with the lumped model without the wall correction.
Run: .venv/bin/python calc/phase1/inverter_deprecated/regime_check.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import fluids
import model as M
import stack
import correlations as co
import fd_conduction as FD

ROOT = projpaths.ROOT
B = M.BASIS
best = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase1.json")))["best"]["A"]
fdj = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase1_fd.json")))
g = {k: v * 1e-3 for k, v in best["g_mm"].items()}
Q, T_in, Qmod = B["Q_die"], B["T_in"], best["Qmod_lpm"] * M.LPM
F = B["fluid"]

# bulk temperatures exactly as model.evaluate() does for A (2 dies in series per lane, 3 lanes)
p0 = fluids.props(F, T_in)
dT_lane = Q / ((Qmod / 3) * p0["rho"] * p0["cp"])
T_ref, T_out = T_in + 1.5 * dT_lane, T_in + 2 * dT_lane
p = fluids.props(F, T_ref)
pin = M.circ_pin(g["d"])
V = Qmod / (g["Hf"] * 34e-3)
NL = 30e-3 / g["SL"]
_, A_fp = M.conduction(stack.DBC_STACK)
area_ratio = 1 + (pin["P"] * g["Hf"] - pin["Ac"]) / (g["ST"] * g["SL"])     # wetted / base area

# ---------------------------------------------------------------- part 1
Dh = 2 * 6e-3 * 34e-3 / (6e-3 + 34e-3)
part1 = dict(Re_pin_max=p["rho"] * co.staggered_vmax(V, g["d"], g["ST"], g["SL"]) * g["d"] / p["mu"],
             Re_channel_Dh=V * Dh / p["nu"], Dh_channel_mm=Dh * 1e3, nu_cSt=p["nu"] * 1e6, T_ref=T_ref,
             nu_ratio_AC110_over_WEG=p["nu"] / fluids.props("WEG", T_ref)["nu"],
             osman_jet_Re=(1400, 6250), lee_kim_Re_ch=(35, 172))

# ---------------------------------------------------------------- part 2a
def h_const(T):
    q = fluids.props(F, T)
    Re = q["rho"] * co.staggered_vmax(V, g["d"], g["ST"], g["SL"]) * g["d"] / q["mu"]
    return co.zukauskas_staggered(Re, q["Pr"], q["Pr"], g["ST"], g["SL"], NL)[0] * q["k"] / g["d"]


part2a = dict(T_in=T_in, T_out=T_out, Pr_in=p0["Pr"], Pr_out=fluids.props(F, T_out)["Pr"],
              h_change_in_to_out=h_const(T_out) / h_const(T_in) - 1)


# ---------------------------------------------------------------- part 2b
def treat(mode):
    Ts = T_ref + 25.0
    for _ in range(100):
        ps = fluids.props(F, Ts)
        if mode == "none":
            Pr_s, mu_w = p["Pr"], p["mu"]
        elif mode == "sieder_tate":                     # (Pr/Pr_s')^0.25 = (mu/mu_s)^0.14
            Pr_s, mu_w = p["Pr"] * (ps["mu"] / p["mu"]) ** (0.14 / 0.25), ps["mu"]
        else:
            Pr_s, mu_w = ps["Pr"], ps["mu"]
        hb, dp_pins, _, info = M.pin_region(pin, g["ST"], g["SL"], g["Hf"], V, NL, p, Pr_s, mu_w)
        Rconv = M.A_DIE / (hb * M.plate_eff_area(hb, A_fp, 0.8e-3)) * 1e6
        Tb = T_ref + Q * Rconv * 1e-6 / M.A_DIE
        eta_o = hb / (info["h"] * area_ratio)
        Ts_new = Tb if mode == "base" else T_ref + eta_o * (Tb - T_ref)
        if abs(Ts_new - Ts) < 0.01:
            break
        Ts = Ts_new
    out = dict(hb=hb, h=info["h"], T_base=Tb, T_surf=Ts, eta_o=eta_o, Pr_b=p["Pr"], Pr_s=Pr_s,
               mu_ratio=p["mu"] / ps["mu"], dp=dp_pins + 1.5 * p["rho"] * V ** 2 / 2)
    fluid = fdj["A"]["fluid_K"]
    for tag, kw in (("dbc", {}), ("cf3", dict(layers=FD.ceramic_free_layers(3.0), split_gap=(14.0, 16.0)))):
        s = FD.solve(hb, 0.5, 4, **kw)
        out[f"Tj_{tag}"] = T_in + fluid + Q * s["R_fd"] * 1e-6 / M.A_DIE
    print(f"{mode:12s} h={out['h']:6.0f} hb={hb:6.0f} T_b={Tb:5.1f} T_s={Ts:5.1f} Pr/Pr_s={p['Pr'] / Pr_s:4.2f} "
          f"dp={out['dp']:5.0f} Tj_dbc={out['Tj_dbc']:5.1f} Tj_cf3={out['Tj_cf3']:5.1f}", flush=True)
    return out


part2b = {m: treat(m) for m in ("as_modelled", "base", "sieder_tate", "none")}

# does dropping the wall correction change the ranking? (lumped model; A, C1, C2 all use the pin-bank correlation)
allbest = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase1.json")))["best"]
_pr = M.pin_region
rank = {}
for c in ("A", "C1", "C2"):
    gc = {k: (v if k == "n_in" else v * 1e-3) for k, v in allbest[c]["g_mm"].items()}
    T0 = M.evaluate(c, gc, Qmod)["Tjmax"]
    M.pin_region = lambda pin_, ST, SL, Hf, V_, NL_, p_, Pr_s, mu_w: _pr(pin_, ST, SL, Hf, V_, NL_, p_, p_["Pr"], p_["mu"])
    T1 = M.evaluate(c, gc, Qmod)["Tjmax"]
    M.pin_region = _pr
    rank[c] = dict(Tj_lumped=T0, Tj_lumped_const_prop=T1, change=T1 - T0, phase1=allbest[c]["Tjmax"])
print("ranking check (lumped):", {c: f"{v['Tj_lumped']:.1f} -> {v['Tj_lumped_const_prop']:.1f}" for c, v in rank.items()})
ref = part2b["as_modelled"]
check = dict(hb_vs_phase1=ref["hb"] / best["hb"] - 1, Tj_dbc_vs_report=ref["Tj_dbc"] - fdj["A"]["Tj_fd"],
             Tj_cf3_vs_report=ref["Tj_cf3"] - [c for c in fdj["A_ceramic_free"] if c["t_s"] == 3.0][0]["Tj_fd"])
print("part1", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in part1.items()})
print("part2a", {k: round(v, 4) for k, v in part2a.items()})
print("reproduction check (should be ~0):", {k: round(v, 4) for k, v in check.items()})
json.dump(dict(part1=part1, part2a=part2a, part2b=part2b, ranking=rank, check=check),
          open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "regime_check.json"), "w"), indent=1)
