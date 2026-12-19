"""Return side of the D113 gap: collector along the 429 mm gap top, drained at one point into the row return header (2026-12-16, D114).

The D113 models (gap_spread_model, batt_inlet_search) put uniform p = 0 along the whole 2 x 429 mm gap top, but the
only return part defined was the 20 mm square row return header, which runs along the row and crosses each gap top at
one point.  Here each gap top opens into an s x s square collector along W (mirror of the 10 x 10 mm inlet chamber),
which joins the row return header at x_d.  Both drains are held at one pressure: this needs the two row return headers of a row
to merge in a symmetric Y into ONE main-return tap (separate taps W/2 apart differ by 110-700 Pa at 120 L/min; round-13
high review, 12-16).  Collector pressure relative to the drain, per side:
  friction  dp/dx = 28.455 mu V / s^2   (laminar square duct, Darcy fRe = 56.91, Shah & London 1978)
  combining k_c rho (V_d^2 - V(x)^2) / 2, k_c = 2.0 (the report's return-header value, eq. bat-header)
with V(x) the collector velocity from the gap outflow beyond x.  The gap flow (Hele-Shaw, 5 equal exits of D113) is
re-solved with this outlet pressure until the outflow settles.  Thermal: model B, 600 s at 71.3 / 33.3 kW (120 L/min,
weakest gap at MC p5 0.932) and steady drive 4.05 kW at 18 L/min (weakest gap 0.912), as batt_inlet_search.core.
Exit split check: spread of the gap pressure over the five exits / one exit's orifice dp (C_d 0.70); small = the equal
split that Hele-Shaw assumes holds.
Output: results/phase1/battery/batt_return_collector.json.  Run: .venv/bin/python calc/phase1/battery/batt_return_collector.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import os

import numpy as np

import batt_inlet_search as S
import batt_manifold as M
import gap_spread_model as H

N_EX, D_EX, K_C = 5, 2.0e-3, 2.0
EXITS = [(H.W * (2 * i + 1) / (2 * N_EX), D_EX, D_EX) for i in range(N_EX)]
CASES = dict(fc71=(71.3e3, 120.0, 0.932, 600), fc33=(33.3e3, 120.0, 0.932, 600), drive=(4.05e3, 18.0, 0.912, None))
SIDES_MM = (6, 8, 10, 12, 15)
DRAINS = ((0.5,), (0.4,), (0.25, 0.75))   # drain positions along W, x/W
json_load = lambda name: __import__("json").load(open(projpaths.res(name)))
RISE = lambda T: 30 + (T - 30) * 1.02     # 204/200 interior-cell heat correction, as in the report


def collector_ops(x, s, xds, far_old=None):
    """Linear operator P with p_out = P @ fo: collector pressure above each gap column relative to its nearest drain.
    The combining term is linearised on the previous collector flow far_old (Picard)."""
    nx, dx = x.size, x[1] - x[0]
    near = np.argmin(np.abs(x[:, None] - np.asarray(xds)[None, :]), axis=1)
    P = np.zeros((nx, nx))
    far_now = np.zeros(nx)
    for k, xd in enumerate(xds):
        for side in ((near == k) & (x > xd), (near == k) & (x <= xd)):
            if not side.any():
                continue
            idx = np.where(side)[0]
            order = idx if x[idx[0]] > xd else idx[::-1]    # from the drain outward
            n = order.size
            F = np.triu(np.ones((n, n)))                     # far[m] = sum of fo beyond and at column m
            fr = np.tril(np.ones((n, n))) @ F * (28.455 * H.MU / s ** 4 * dx)
            fo_ = far_old[order] if far_old is not None else np.zeros(n)
            kc = K_C * H.RHO / (2 * s ** 4) * (np.outer(np.ones(n), fo_[0] * F[0]) - fo_[:, None] * F)
            P[np.ix_(order, order)] = fr + kc
    return P


def run(Q_pack, V_pack, f, t_end, s=None, xd=None, d=1.0e-3, R=None):
    g = H.Gap(EXITS, f * V_pack / 60000 / 204, d)
    fl = g.flow()
    pout, it = None, 0
    if s is not None:                                    # fo = fo0 + R pout (linear), pout = P fo: solve directly
        fo0, far = fl[2], None
        xds = np.asarray(xd) * H.W
        for it in range(1, 30):
            P = collector_ops(g.x, s, xds, far)
            fo = np.linalg.solve(np.eye(g.nx) - R @ P, fo0)
            far_new = np.zeros(g.nx)
            near = np.argmin(np.abs(g.x[:, None] - xds[None, :]), axis=1)
            for k, xk in enumerate(xds):                  # collector flow beyond each column, for the Picard term
                for side in ((near == k) & (g.x > xk), (near == k) & (g.x <= xk)):
                    if side.any():
                        idx = np.where(side)[0]
                        order = idx if g.x[idx[0]] > xk else idx[::-1]
                        far_new[order] = np.cumsum(fo[order][::-1])[::-1]
            done = far is not None and np.abs(far_new - far).max() < 1e-6 * g.q
            far = far_new
            if done:
                break
        else:
            raise RuntimeError(f"collector Picard s={s} xd={xd}")
        pout = P @ fo
        fl = g.flow(pout=pout)
        assert np.abs(fl[2] - fo).max() < 1e-6 * g.q, "linear response"
    To, Ts = g.heat(fl, Q_pack / 204, "cell", t_end)
    t = H.temps(g, Q_pack / 204, To, Ts)
    fo = fl[2] / g.dx / (g.q / H.W)
    pin = [g.p[int(e[0] / g.dx)] for e in EXITS]
    dp_ex = float(S.hole(g.q / N_EX, D_EX, "round", 0.70))
    return dict(core_C=RISE(t["core_max"]), core_raw_C=t["core_max"], outlet_flux_min_max=[float(fo.min()), float(fo.max())],
                collector_dp_Pa=0.0 if pout is None else float(pout.max()), gap_dp_mean_Pa=float(np.mean(pin)),
                exit_pressure_spread_over_exit_dp=float((max(pin) - min(pin)) / dp_ex), exit_dp_Pa=dp_ex, iterations=it)


def response(d=1.0e-3):
    """R[:, j] = outlet-flow change per Pa of outlet pressure at top column j (independent of the flow rate)."""
    g = H.Gap(EXITS, 1e-6, d)
    f0 = g.flow()[2]
    return np.column_stack([g.flow(pout=np.eye(g.nx)[j])[2] - f0 for j in range(g.nx)])


V_FC_ = 120.0
SEL = dict(layout="chamber", N=5, d=2.0, shape="round", r=1.5)      # the D113 selected inlet


def network(ret_split):
    """Selected design with the row return flow shared by ret_split parallel 20 mm row return headers (each carries
    1/ret_split of the cumulative flow; main headers unchanged): pack dp at 120 L/min (C_d 0.61), deterministic f_wc
    (C_d 0.70) and the 100-trial Monte Carlo p5, as batt_inlet_search."""
    base = M.headers

    def headers(q, A, pitch, kind, kd, kc):
        ps, pr = base(q, A, pitch, kind, kd, kc)
        if pitch == M.PITCH_G and ret_split != 1:      # recompute the row return side at the shared velocity
            n = len(q)
            Vr = np.cumsum(q) / A / ret_split           # Z row: return flows on to node n-1
            pr = np.zeros(n)
            for i in range(1, n):
                pr[i] = pr[i - 1] - kc * 0.5 * M.RHO * (Vr[i] ** 2 - Vr[i - 1] ** 2) - M.fric(Vr[i - 1], A, pitch)
            pr -= pr[-1]
        return ps, pr

    M.headers = headers                                  # process-local patch, restored below
    try:
        out = dict(dp120_Pa=S.solve(SEL, S.V_FC, 0.61)["dp"])
        for V in (S.V_D, S.V_FC):
            out[f"f_wc_{V:g}"] = S.solve(SEL, V, 0.70)["f_wc"]
        out.update(S.monte_carlo(SEL))
    finally:
        M.headers = base
    return out


def y_merge(V_pack, stem, zeta_c, K_b, leg=0.429 / 4):
    """Extra pack dp [Pa] of the symmetric Y at each row end (two 20 x 20 mm legs, Q_row/2 each, into one stem of area
    stem [m2]) relative to network(2), which ends the row return in the 20 x 20 mm row-to-main tee.  Rows are in
    parallel with the same series term (row flows within ~1 %), so it adds to the pack dp:
      Y = (q_stem - q_leg) + zeta_c q_stem + K_b q_leg + leg friction,  return-tee change = k_tee (q_stem - q_20)
    with q = rho V^2 / 2 (Idelchik-type combining zeta_c and bend K_b: 0.40 / 0.25 smooth 45 deg, 1.0 / 1.0 compact T)."""
    Qr = V_pack / 60000 / 4
    q = lambda V: 0.5 * M.RHO * V * V
    Vl, Vs, V20 = Qr / 2 / 0.020 ** 2, Qr / stem, Qr / 0.020 ** 2
    y = (q(Vs) - q(Vl)) + zeta_c * q(Vs) + K_b * q(Vl) + S._FRIC(Vl, 0.020 ** 2, leg)
    return float(y + M.NOM["k_tee"] * (q(Vs) - q(V20)))          # the return tee only (eval_at_flow counts 2 tees)


def drain_mismatch(f, dmis, R, Q=71.3e3):
    """600 s core [C, 204/200] and min outlet flux / mean when the 3W/4 drain sits dmis [Pa] above the W/4 drain
    (Y-leg asymmetry): linear cross-flow ramp between the drains on top of the collector friction (combining term
    left out, -0.01 K)."""
    g = H.Gap(EXITS, f * V_FC_ / 60000 / 204, 1.0e-3)
    fo0 = g.flow()[2]
    xds = np.array((0.25, 0.75)) * H.W
    c = dmis * np.clip((g.x - xds[0]) / (xds[1] - xds[0]), 0, 1)
    P = collector_ops(g.x, 10e-3, xds, None)
    fo = np.linalg.solve(np.eye(g.nx) - R @ P, fo0 + R @ c)
    fl = g.flow(pout=P @ fo + c)
    To, Ts = g.heat(fl, Q / 204, "cell", 600)
    return dict(core_C=RISE(H.temps(g, Q / 204, To, Ts)["core_max"]), outlet_flux_min=float((fl[2] / g.dx / (g.q / H.W)).min()))


def main():
    res = dict(inputs=dict(exits=N_EX, d_exit_mm=D_EX * 1e3, k_c=K_C, cases=CASES, sides_mm=SIDES_MM, drains_xW=DRAINS))
    R = response()
    for c, (Q, V, f, t) in CASES.items():
        res[c] = dict(uniform=run(Q, V, f, t))
        for xd in DRAINS:
            for s in SIDES_MM:
                res[c][f"s{s}_x{'+'.join(map(str, xd))}"] = run(Q, V, f, t, s * 1e-3, xd, R=R)
        print(c, {k: (round(v["core_C"], 2), round(v["collector_dp_Pa"], 1), round(v["exit_pressure_spread_over_exit_dp"], 3)) for k, v in res[c].items()}, flush=True)
    u = res["fc71"]["uniform"]["core_raw_C"]
    assert abs(u - 64.555) < 0.05, f"uniform-outlet baseline {u} vs batt_inlet_search 64.555"   # same model as the D113 search
    res["network"] = {f"return_headers_{k}": network(k) for k in (1, 2)}
    n2 = res["network"]["return_headers_2"]
    res["y_merge"] = {}
    for stem_name, stem in (("20x20", 0.020 ** 2), ("20x35", 0.020 * 0.035)):
        for kind, zc, kb in (("smooth45", 0.40, 0.25), ("compactT", 1.0, 1.0)):
            res["y_merge"][f"{stem_name}_{kind}"] = dict(
                dp120_Pa=n2["dp120_Pa"] + y_merge(120.0, stem, zc, kb),
                dp18_add_Pa=y_merge(18.0, stem, zc, kb))
    print(res["y_merge"], flush=True)
    res["drain_mismatch_fc71"] = {f"f{f}_dp{d}": drain_mismatch(f, d, R) for f in (1.0, 0.944) for d in (0, 5, 10, 20)}
    print(res["drain_mismatch_fc71"], flush=True)
    print(res["network"], flush=True)
    sel = next(r for r in json_load("batt_inlet_search.json")["evaluated"] if all(r.get(k) == v for k, v in SEL.items()))
    for k in ("dp120_Pa", "mc_p5_18", "mc_p5_120"):                        # one header = the D113 search result
        assert abs(res["network"]["return_headers_1"][k] / sel[k] - 1) < 1e-6, (k, sel[k])
    sel2 = dict(fc71=0.9438, fc33=0.9438, drive=0.9160)              # p5 with two return headers (network above)
    res["selected_two_headers"] = {c: run(Q, V, round(sel2[c], 3), t, 10e-3, (0.25, 0.75), R=R)["core_C"]
                                   for c, (Q, V, f, t) in CASES.items()}
    print(res["selected_two_headers"], flush=True)
    res["oil_L"] = dict(collectors_10x10=204 * H.W * 1e-4 * 1e3,
                        second_row_return_headers=4 * 51 * 0.022 * 0.020 ** 2 * 1e3)
    projpaths.dump(res, os.path.join(projpaths.ROOT, "results", "phase1", "battery", "batt_return_collector.json"))


if __name__ == "__main__":
    main()
