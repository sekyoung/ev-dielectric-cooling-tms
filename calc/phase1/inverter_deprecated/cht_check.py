"""Fin-efficiency check from the conjugate CFD (tools/phase1/inverter_deprecated/cfd_case_A_cht.py): real Cu pins vs isothermal pins, same mesh.

For each run: Q = cp (sum(phi T)_out - mdot T_in) (enthalpy balance; cross-checked with the wallHeatFlux integral),
dT_lm with the root temperature, h_b = Q / (A_base dT_lm) per array footprint A_base = L_arr S_T.
  eta_o(CFD)   = h_b(real Cu) / h_b(isothermal pins)
  eta_o(model) = [(1 - n A_c) + eta_f n P H] / [(1 - n A_c) + n P H],  eta_f = tanh(mL)/(mL) at h = h_wet of the
                 isothermal run (the model's assumption: uniform h, adiabatic tip, isothermal root).
The ratio eta_o(CFD)/eta_o(model) scales the selected design's h_b; T_j of the ceramic-free 3 mm package follows from
the same 3-D FD solve as the report. Writes results/phase1/inverter_deprecated/cht_check.json.
Run: .venv/bin/python calc/phase1/inverter_deprecated/cht_check.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import glob
import json
import math
import os
import correlations as co
import model as M
import fd_conduction as FD

ROOT = projpaths.ROOT
import sys as _sys; _sys.path.insert(0, os.path.join(projpaths.ROOT, "calc")); from cfdpaths import cfd_case  # noqa: E402,E702  (cfd/<topic>/<case>, 11-25)


def series(case, fo, fname):
    f = sorted(glob.glob(os.path.join(case, "postProcessing", "**", fo, "*", fname), recursive=True))
    rows = []
    for x in f:
        rows += [l.split() for l in open(x) if l.strip() and not l.startswith("#")]
    return rows


def reduce(case):
    m = json.load(open(os.path.join(case, "case_meta.json")))
    phiT = series(case, "outletFlux", "surfaceFieldValue.dat")
    phi = series(case, "outletPhi", "surfaceFieldValue.dat")
    q = series(case, "wallQ", "wallHeatFlux.dat")
    mdot = float(phi[-1][1])
    Q_enth = m["cp"] * (float(phiT[-1][1]) - mdot * m["T_in"])     # cross-check: small difference of large numbers
    qs = {}
    for r in q:                                                    # Time patch min max integral
        qs.setdefault(int(float(r[0])), {})[r[1]] = abs(float(r[-1]))
    its = sorted(qs)
    Qw = [sum(qs[i].values()) for i in its]
    Q = Qw[-1]                                                     # converged wall heat flux = primary value
    back = [j for j, i in enumerate(its) if i <= its[-1] - 200]
    T_out = m["T_in"] + Q / (mdot * m["cp"])
    dTlm = (T_out - m["T_in"]) / math.log((m["T_root"] - m["T_in"]) / (m["T_root"] - T_out))
    A_base = m["LARR"] * m["ST"]
    return dict(case=os.path.basename(case), iterations=its[-1], mdot=mdot, Q=Q, Q_enthalpy=Q_enth,
                enthalpy_vs_wall=Q_enth / Q - 1, T_out=T_out, dTlm=dTlm, h_b=Q / (A_base * dTlm), A_base=A_base,
                Q_change_last_200_it=abs(Qw[-1] - Qw[back[-1]]) / Qw[-1] if back else None, meta=m)


if __name__ == "__main__":
    real = reduce(os.path.join(cfd_case("A_cht_m0")))
    out = dict(real=real)
    iso_case = os.path.join(cfd_case("A_cht_m0_iso"))
    if os.path.exists(os.path.join(iso_case, "postProcessing")):
        iso = reduce(iso_case)
        m = real["meta"]
        d, H = m["d"], m["H"]
        P, Ac, n = math.pi * d, math.pi * d * d / 4, 1 / (m["ST"] * m["SL"])
        wet_ratio = (1 - n * Ac) + n * P * H
        h_wet = iso["h_b"] / wet_ratio                              # isothermal pins: h_b = h * wetted/base
        eta_f = co.fin_eff(h_wet, P, Ac, m["k_cu"], H)
        eta_o_model = ((1 - n * Ac) + eta_f * n * P * H) / wet_ratio
        eta_o_cfd = real["h_b"] / iso["h_b"]
        corr = eta_o_cfd / eta_o_model
        best = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase1.json")))["best"]["A"]
        fdj = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase1_fd.json")))
        s = FD.solve(best["hb"] * corr, 0.5, 4, layers=FD.ceramic_free_layers(3.0), split_gap=(14.0, 16.0))
        Tj = 65.0 + fdj["A"]["fluid_K"] + 113.0 * s["R_fd"] * 1e-6 / M.A_DIE
        Tj_ref = [c for c in fdj["A_ceramic_free"] if c["t_s"] == 3.0][0]["Tj_fd"]
        out.update(iso=iso, h_wet_iso=h_wet, h_wet_layered_m0=json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "cfd_A_pinbank_m0.json")))["h_cfd"],
                   eta_f_model=eta_f, eta_o_model=eta_o_model, eta_o_cfd=eta_o_cfd, hb_correction=corr,
                   Tj_cf3_corrected=Tj, Tj_cf3_report=Tj_ref)
        print(f"real Cu : Q = {real['Q']:.4f} W (enthalpy {100 * real['enthalpy_vs_wall']:+.2f} %), h_b = {real['h_b']:.0f}, it {real['iterations']:.0f}, "
              f"dQ/200it = {100 * real['Q_change_last_200_it']:.3f} %")
        print(f"iso pins: Q = {iso['Q']:.4f} W (enthalpy {100 * iso['enthalpy_vs_wall']:+.2f} %), h_b = {iso['h_b']:.0f}, h_wet = {h_wet:.0f} "
              f"(layered isothermal run: {out['h_wet_layered_m0']:.0f})")
        print(f"eta_o CFD = {eta_o_cfd:.3f}, model = {eta_o_model:.3f} (eta_f = {eta_f:.3f}) -> h_b correction x{corr:.3f}; "
              f"Tj(CF 3 mm) {Tj_ref:.1f} -> {Tj:.1f} C")
    else:
        print(f"real Cu only: Q = {real['Q']:.4f} W, enthalpy {100 * real['enthalpy_vs_wall']:+.2f} %, h_b = {real['h_b']:.0f}, it {real['iterations']:.0f}")
    out["real"].pop("meta", None)
    if "iso" in out:
        out["iso"].pop("meta", None)
    json.dump(out, open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "cht_check.json"), "w"), indent=1)
