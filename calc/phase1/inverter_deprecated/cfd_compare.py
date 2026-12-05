"""Compare the CFD result of design A's pin bank with the analytical model on a like-for-like basis.

CFD (cfd/<case>): passive temperature T in [0, 1], walls (pins + base under the array) at T = 1, inlet T = 0.
    Q / (T_w - T_in) = rho cp * sum(phi T)_outlet ;  T_out = sum(phi T) / sum(phi)
    h_CFD = rho cp sum(phi T) / (A_wet * dT_lm),  dT_lm = T_out / ln(1 / (1 - T_out))
    dp_CFD = rho * <p>_inlet (kinematic p, outlet p = 0; buffers add a negligible amount)
Model: Zukauskas staggered bank (N_L = 10, Pr/Pr_s = 1) and Gaddis-Gnielinski (10 rows, mu_w = mu), same V.
Run: .venv/bin/python calc/phase1/inverter_deprecated/cfd_compare.py cfd/A_pinbank_m1
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import glob
import json
import math
import os
import sys
import correlations as co


def last_value(case, fo):
    files = sorted(glob.glob(os.path.join(case, "postProcessing", fo, "*", "surfaceFieldValue.dat")))
    rows = [l.split() for l in open(files[-1]) if l.strip() and not l.startswith("#")]
    return float(rows[-1][1]), int(float(rows[-1][0])), [float(r[1]) for r in rows]


def main(case):
    m = json.load(open(os.path.join(case, "case_meta.json")))
    sumPhiT, it, hist = last_value(case, "outletFlux")
    sumPhi, _, _ = last_value(case, "outletPhi")
    p_in, _, _ = last_value(case, "inletP")
    try:
        A_wet, _, _ = last_value(case, "wetArea")
    except (IndexError, FileNotFoundError):
        A_wet = None
    d, ST, SL, H, N = m["d"], m["ST"], m["SL"], m["H"], m["NROW"]
    A_an = N * math.pi * d * H + m["LARR"] * ST - N * math.pi * d * d / 4
    A_wet = A_wet or A_an
    rho, cp, k, nu = m["rho"], m["cp"], m["k"], m["nu"]
    T_out = sumPhiT / sumPhi
    dTlm = T_out / math.log(1 / (1 - T_out))
    h_cfd = rho * cp * sumPhiT / (A_wet * dTlm)
    dp_cfd = rho * p_in
    # model, like for like
    vmax = co.staggered_vmax(m["V"], d, ST, SL)
    Re = vmax * d / nu
    Nu, warn = co.zukauskas_staggered(Re, m["Pr"], m["Pr"], ST, SL, N)
    h_mod = Nu * k / d
    dp_mod = co.gaddis_gnielinski_dp(vmax, d, ST, SL, N, rho, nu * rho, nu * rho)
    conv = abs(hist[-1] - hist[-5]) / abs(hist[-1]) if len(hist) > 5 else float("nan")
    res = dict(case=case, iterations=it, T_out=T_out, A_wet_cfd=A_wet, A_wet_analytic=A_an, h_cfd=h_cfd, h_model=h_mod,
               h_ratio_model_over_cfd=h_mod / h_cfd, dp_cfd=dp_cfd, dp_model=dp_mod, dp_ratio_model_over_cfd=dp_mod / dp_cfd,
               Re_max=Re, Pr=m["Pr"], flux_change_last_200_it=conv, warn=warn)
    for kk, v in res.items():
        print(f"{kk:28s} {v:.5g}" if isinstance(v, float) else f"{kk:28s} {v}")
    out = os.path.join(projpaths.ROOT, "results", "phase1", "inverter_deprecated",
                       f"cfd_{os.path.basename(case.rstrip('/'))}.json")
    json.dump(res, open(out, "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
