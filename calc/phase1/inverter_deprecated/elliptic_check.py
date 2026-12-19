"""Would elliptic pins (Osman 2024: D_h = 1 mm, a/b = 3) improve design A?  Screening with the same model and constraints.

Ellipse: semi-minor axis b across the flow (frontal width w = 2b), semi-major a = r*b along the flow, height H_f = 6 mm.
Staggered bank, tightest packing allowed by the >= 1 mm clear-gap rule (D9): S_T = w + 1 mm; S_L is the smallest value
that keeps the diagonal gap (computed numerically between ellipse outlines) and the in-row streamwise gap >= 1 mm.
h: Zukauskas (as for A) with Re and Nu on the hydraulic diameter D_h = 4 A_c / P and the gap velocity through the
narrowest clear gap. This is an extrapolation (the correlation is for circular tubes), so it only screens; CFD checks it.
Fin efficiency from the actual P and A_c. Same flow (3.33 L/min/module), fluid, wall correction and stack as design A.
Second part (when the cases exist): CFD of a/b = 2 and 3 banks (tools/phase1/inverter_deprecated/cfd_case_A.py <case> 0.09 <a/b>) against the
circular coarse case on the same mesh settings; T_j of the selected package with h_b scaled by the CFD ratio.
Run: .venv/bin/python calc/phase1/inverter_deprecated/elliptic_check.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import math
import os
import numpy as np
import fluids
import model as M
import stack
import correlations as co

ROOT = projpaths.ROOT
import sys as _sys; _sys.path.insert(0, os.path.join(projpaths.ROOT, "calc")); from cfdpaths import cfd_case  # noqa: E402,E702  (cfd/<topic>/<case>, 11-25)
B = M.BASIS
Q, T_in, Qmod, Hf, GAP = B["Q_die"], B["T_in"], B["Qmod_cap"], 6e-3, 1e-3
th = np.linspace(0, 2 * np.pi, 721)


def outline(a, b, x0=0.0, y0=0.0):
    return np.c_[x0 + a * np.cos(th), y0 + b * np.sin(th)]


def min_dist(a, b, dx, dy):
    p, q = outline(a, b), outline(a, b, dx, dy)
    return np.sqrt(((p[:, None, :] - q[None, :, :]) ** 2).sum(-1)).min()


def geometry(b, r):
    a = r * b
    P = math.pi * (3 * (a + b) - math.sqrt((3 * a + b) * (a + 3 * b)))
    Ac = math.pi * a * b
    ST = 2 * b + GAP
    lo, hi = 0.0, 2 * a + GAP                       # bisection on S_L for diagonal gap >= GAP
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if min_dist(a, b, mid, ST / 2) < GAP else (lo, mid)
    SL = max(hi, (2 * a + GAP) / 2)                 # in-row neighbour at 2 S_L
    g_diag = min_dist(a, b, SL, ST / 2)
    return dict(a=a, b=b, r=r, w=2 * b, P=P, Ac=Ac, Dh=4 * Ac / P, ST=ST, SL=SL, gap_T=ST - 2 * b, gap_D=g_diag)


def evaluate(gm):
    _, A_fp = M.conduction(stack.DBC_STACK)
    p0 = fluids.props(B["fluid"], T_in)
    dT_lane = Q / ((Qmod / 3) * p0["rho"] * p0["cp"])
    T_ref = T_in + 1.5 * dT_lane
    p = fluids.props(B["fluid"], T_ref)
    V = Qmod / (Hf * 34e-3)
    vmax = V * gm["ST"] / min(gm["gap_T"], 2 * gm["gap_D"])
    n = 1 / (gm["ST"] * gm["SL"])
    wet = (1 - n * gm["Ac"]) + n * gm["P"] * Hf          # wetted area per base area
    Ts = T_ref + 25
    for _ in range(50):
        ps = fluids.props(B["fluid"], Ts)
        Re = p["rho"] * vmax * gm["Dh"] / p["mu"]
        Nu, _w = co.zukauskas_staggered(Re, p["Pr"], ps["Pr"], gm["ST"], gm["SL"], 30e-3 / gm["SL"])
        h = Nu * p["k"] / gm["Dh"]
        eta = co.fin_eff(h, gm["P"], gm["Ac"], M.K_CU, Hf)
        hb = h * ((1 - n * gm["Ac"]) + eta * n * gm["P"] * Hf)
        Rconv = M.A_DIE / (hb * M.plate_eff_area(hb, A_fp, 0.8e-3)) * 1e6
        Tb = T_ref + Q * Rconv * 1e-6 / M.A_DIE
        Ts_new = T_ref + hb / (h * wet) * (Tb - T_ref)
        if abs(Ts_new - Ts) < 0.01:
            break
        Ts = Ts_new
    return dict(gm, V=V, vmax=vmax, Re_Dh=Re, h=h, eta=eta, wet_ratio=wet, hb=hb, Rconv=Rconv)


if __name__ == "__main__":
    best = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase1.json")))["best"]["A"]
    rows = []
    print("| w [mm] | a/b | S_T | S_L | D_h | gap_D | Re_Dh | h | eta_f | wet/base | h_b | h_b/h_b(circle) |")
    for w in (0.75, 1.0):
        for r in (1.0, 1.5, 2.0, 3.0):
            e = evaluate(geometry(w / 2 * 1e-3, r))
            rows.append(e)
    hb0 = rows[0]["hb"]
    for e in rows:
        e["hb_ratio"] = e["hb"] / hb0
        print(f"| {e['w'] * 1e3:.2f} | {e['r']:.1f} | {e['ST'] * 1e3:.2f} | {e['SL'] * 1e3:.2f} | {e['Dh'] * 1e3:.2f} | "
              f"{e['gap_D'] * 1e3:.2f} | {e['Re_Dh']:.0f} | {e['h']:.0f} | {e['eta']:.2f} | {e['wet_ratio']:.2f} | "
              f"{e['hb']:.0f} | {e['hb_ratio']:.3f} |")
    print(f"check: circle row h_b = {hb0:.0f} vs phase1 A h_b = {best['hb']:.0f} (S_L differs: model uses sqrt(3)/2 S_T)")
    out = dict(screening=rows)

    # ---- CFD (same coarse mesh, flow and ~15 mm array length): circle cfd/A_pinbank_m0 vs ellipses cfd/A_ellip*_m0.
    # h_CFD = average over pins + base with isothermal pins; h_b then applies each shape's own fin efficiency (Cu, 6 mm).
    import cfd_compare as cc
    import fd_conduction as FD
    fdj = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase1_fd.json")))
    cases = {"circle": "A_pinbank_m0", "ellipse a/b=2": "A_ellip2_m0", "ellipse a/b=3": "A_ellip3_m0"}
    cfd = {}
    for name, c in cases.items():
        case = os.path.join(cfd_case(c))
        try:
            m = json.load(open(os.path.join(case, "case_meta.json")))
            sPT, it, hist = cc.last_value(case, "outletFlux")
            sP, _, _ = cc.last_value(case, "outletPhi")
            p_in, _, _ = cc.last_value(case, "inletP")
            A_wet, _, _ = cc.last_value(case, "wetArea")
        except (IndexError, FileNotFoundError):
            continue
        Tout = sPT / sP
        h = m["rho"] * m["cp"] * sPT / (A_wet * Tout / math.log(1 / (1 - Tout)))
        gm = geometry(m["d"] / 2, m.get("ab", 1.0)) if m.get("ab", 1.0) > 1 else dict(
            P=math.pi * m["d"], Ac=math.pi * m["d"] ** 2 / 4, ST=m["ST"], SL=m["SL"])
        n = 1 / (gm["ST"] * gm["SL"])
        eta = co.fin_eff(h, gm["P"], gm["Ac"], M.K_CU, m["H"])
        cfd[name] = dict(case=c, iterations=it, rows=m["NROW"], ST=gm["ST"], SL=gm["SL"], h=h, dp=m["rho"] * p_in,
                         eta=eta, hb=h * ((1 - n * gm["Ac"]) + eta * n * gm["P"] * m["H"]),
                         flux_change_last_200_it=abs(hist[-1] - hist[-5]) / abs(hist[-1]))
    if "circle" in cfd:
        ref = cfd["circle"]
        fluid = fdj["A"]["fluid_K"]
        for name, e in cfd.items():
            e["hb_ratio"] = e["hb"] / ref["hb"]
            hb_design = best["hb"] * e["hb_ratio"]                 # selected design's h_b scaled by the CFD ratio
            s = FD.solve(hb_design, 0.5, 4, layers=FD.ceramic_free_layers(3.0), split_gap=(14.0, 16.0))
            e["Tj_cf3"] = T_in + fluid + Q * s["R_fd"] * 1e-6 / M.A_DIE
            print(f"CFD {name:14s} rows {e['rows']:2d}  h = {e['h']:5.0f} W/m2K  eta_f = {e['eta']:.2f}  h_b = {e['hb']:6.0f}"
                  f"  ratio {e['hb_ratio']:.3f}  dp = {e['dp']:4.0f} Pa  Tj(CF 3 mm) = {e['Tj_cf3']:.1f} C"
                  f"  (flux change {100 * e['flux_change_last_200_it']:.2f} %)", flush=True)
    out["cfd"] = cfd
    json.dump(out, open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "elliptic_check.json"), "w"), indent=1)
