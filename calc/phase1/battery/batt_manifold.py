"""Flow split over the battery gaps: two-level manifold network, design optimisation and Monte Carlo (2026-11-21, user).

Why: the cell temperature is set by each gap's coolant rise Q/(m_dot c_p), so the split of 10 L/min over the 178 gaps
matters more than any surface feature (battery_review_answers_draft.md §3.2). The gaps are a very weak resistance
(8.6 Pa at the mean flow), so header pressure changes of a few Pa skew the split.

Pack (calc/phase1/total_design_deprecated/phase2_loop.py [S5]): 177 cells 173 x 125 x 45 mm, 2 mm gaps, AC-110 rising along the 125 mm height.
Layout (ASSUMED): N_r rows of n gaps side by side (N_r * n ~ 178); each row has a supply header along its bottom and a
return header along its top, both square ducts of side a, running along the row (gap pitch 47 mm). A main supply and a
main return header (square, side A) run across the rows at one end of the pack (row pitch 0.20 m = 173 mm cell length
+ 27 mm for walls and headers) and connect to each row header through a tee.
Level 1 (row): branch i = gap i with its inlet slot.  Level 2 (pack): branch j = tee in + row j + tee out.
Both levels: U type (outlet at the inlet end) or Z type (outlet at the far end).

Correlations (all single-phase, laminar unless stated; AC-110 at 32 C from calc/fluids.py):
  [C1] Gap, parallel plates, fully developed laminar (exact Poiseuille): dp = 12 mu L u / g^2, i.e. R = 12 mu L/(w g^3).
       Re_gap ~ 1, entry length < 1 mm, so fully developed holds.
  [C2] Header friction, square duct, laminar: Darcy f Re = 56.91 (Shah & London 1978); Re > 2300: Blasius
       f = 0.316 Re^-0.25. Developing-flow entry ignored (L_entry ~ 0.05 Re D_h ~ 5 D_h << header length).
  [C3] Header momentum at each branch (Bajura & Jones 1976 form): dividing header recovers pressure,
       p_{i+1} - p_i = +k_d rho/2 (V_i^2 - V_{i+1}^2), k_d = 1.0; combining header loses,
       p_{i+1} - p_i = -k_c rho/2 (V_{i+1}^2 - V_i^2), k_c = 2.0.  ASSUMED (Monte Carlo k_d 0.5-1.0, k_c 1.0-2.6).
  [C4] Inlet slot per gap (b across the gap x s along the cell length, smaller side >= 1 mm = the particle rule, plate
       t = 1 mm): sharp-edged orifice plus laminar friction through the plate, dp = rho/2 (v/C_d)^2 + (f Re) mu t v / (2 D_h^2),
       f Re = Darcy value of a rectangular duct of aspect alpha = min(b,s)/max(b,s) (Shah & London 1978:
       96 (1 - 1.3553 a + 1.9467 a^2 - 1.7012 a^3 + 0.9564 a^4 - 0.2537 a^5)), D_h = 2 b s / (b + s). For s >> b this is
       12 mu t v / b^2 (parallel plates). Rev. 11-21: the first version used 12 mu t v / b^2 for every slot, wrong for
       s < b (chosen 1.5 x 1.0 mm slot: 28 instead of 109 Pa). The slot flow is still developing (entry ~4 mm > t);
       that extra loss is left inside the C_d range. C_d = 0.61 (high-Re sharp edge; at the slot
       Re ~ 50-100 C_d is lower and uncertain: Monte Carlo 0.5-0.7).
  [C5] Tees between the main and row headers (Idelchik 1986, order of magnitude for small branch-to-main flow ratios):
       dividing K = 1.0, combining K = 1.0 on the row-header velocity.  ASSUMED (Monte Carlo 0.5-1.5).
  [T]  Gap temperature: coolant rise 4.41 K / f at 55 kW (P2 CFD bulk rise; f = gap flow / mean gap flow) plus the
       0.20 K wall-to-outlet difference of P2 (results/phase1/battery/cfd_batt.json); conservative (no conduction between
       neighbouring cells). Steady 100 kW bound x 3.31; cell core +3.2 K over the face (k_z 0.6 W/mK, draft §3.7).
Solution: for given branch characteristics, unknowns = branch flows + inlet pressure; equations = branch dp equals
header pressure difference at each node, flows sum to the total. scipy root (hybr). Row characteristics for level 2
are fitted (cubic in Q) from 5 row solutions at 0.6-1.4 x the nominal row flow (fit error printed).
Optimisation: full grid over N_r, row type, pack type, a, A, slot width b and length s; constraint: worst gap
f >= 4.41/(4.41 + 0.5) = 0.898 (face at most 0.5 K above the even split, i.e. below the best surface-feature gain) in a
deterministic worst case (nominal network + a -0.2 mm gap at the weakest position + slot width -0.05 mm) and battery
dp <= 1 kPa; objective: minimum header coolant volume (inventory, mass, cost), tie-break battery dp. Then Monte Carlo
of the chosen design with all tolerances and model coefficients random.
Output: results/phase1/battery/batt_manifold.json.  Run: .venv/bin/python calc/phase1/battery/batt_manifold.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import itertools
import json
import os
import time

import numpy as np
from scipy.optimize import brentq, root

import fluids

P = fluids.ac110(32.0)
RHO, MU = P["rho"], P["mu"]
Q_TOT, N_GAPS, W, L, G0, PITCH_G, PITCH_R = 10 / 60000, 178, 0.173, 0.125, 2e-3, 0.047, 0.20
RISE, WALL, PEAK, CORE = 4.41, 0.20, 3.31, 3.2
NOM = dict(k_d=1.0, k_c=2.0, cd=0.61, k_tee=1.0)
B_SLOT, T_SLOT = 1e-3, 1e-3


PLANAR = False      # True: 2-D validation mode, headers are planar channels (A = height per unit depth), f Re = 96


def fric(V, A, pitch):
    """[C2] friction dp over one header segment: square duct of area A (f Re 56.91, D_h = side) or, in PLANAR mode,
    parallel plates of height A per unit depth (f Re 96, D_h = 2 A; Shah & London 1978)."""
    Dh, fRe = (2 * A, 96.0) if PLANAR else (A ** 0.5, 56.91)
    Re = RHO * abs(V) * Dh / MU
    if Re < 1e-9:
        return 0.0
    f = fRe / Re if Re < 2300 else 0.316 * Re ** -0.25
    return f * pitch / Dh * 0.5 * RHO * V * abs(V)


def headers(q, A, pitch, kind, kd, kc):
    """[C3]+[C2] supply and return node pressures (supply node 0 = 0, outlet node = 0) for branch flows q."""
    n, Qt, a = len(q), q.sum(), A
    Vs = (Qt - np.concatenate(([0.0], np.cumsum(q)[:-1]))) / A        # supply velocity arriving at node i
    ps, pr = np.zeros(n), np.zeros(n)
    for i in range(1, n):
        ps[i] = ps[i - 1] + kd * 0.5 * RHO * (Vs[i - 1] ** 2 - Vs[i] ** 2) - fric(Vs[i], a, pitch)
    if kind == "U":                                                    # return flows back to node 0
        Vr = np.cumsum(q[::-1])[::-1] / A                              # velocity leaving node i towards i-1
        for i in range(n - 2, -1, -1):
            pr[i] = pr[i + 1] - kc * 0.5 * RHO * (Vr[i] ** 2 - Vr[i + 1] ** 2) - fric(Vr[i + 1], a, pitch)
        pr -= pr[0]
    else:                                                              # Z: return flows on to node n-1
        Vr = np.cumsum(q) / A                                          # velocity leaving node i towards i+1
        for i in range(1, n):
            pr[i] = pr[i - 1] - kc * 0.5 * RHO * (Vr[i] ** 2 - Vr[i - 1] ** 2) - fric(Vr[i - 1], a, pitch)
        pr -= pr[-1]
    return ps, pr


def manifold(Qt, n, branch_dp, A, pitch, kind, kd, kc, scale):
    """Branch flows and inlet-to-outlet dp of one manifold level; branch_dp(q) vectorised over the n branches."""
    qm = Qt / n

    def res(x):
        q, p_in = x[:n] * qm, x[n] * scale
        ps, pr = headers(q, A, pitch, kind, kd, kc)
        return np.concatenate(((p_in + ps - pr - branch_dp(q)) / scale, [q.sum() / Qt - 1]))

    s = root(res, np.concatenate((np.ones(n), [branch_dp(np.full(n, qm)).mean() / scale])), method="hybr",
             options=dict(xtol=1e-11))
    if not (s.success and np.abs(res(s.x)).max() < 1e-6):
        raise ValueError(s.message)
    return s.x[:n] * qm, s.x[n] * scale


def fre_rect(alpha):
    """Darcy f Re of fully developed laminar flow in a rectangular duct, aspect alpha = short/long side (Shah & London 1978)."""
    return 96 * (1 - 1.3553 * alpha + 1.9467 * alpha ** 2 - 1.7012 * alpha ** 3 + 0.9564 * alpha ** 4 - 0.2537 * alpha ** 5)


def slot_dp(q, slot, b=None, cd=NOM["cd"]):
    """[C4] slot restrictor; slot = (b_nominal, s_len) or None (no slot); b overrides the width (tolerance)."""
    if slot is None:
        return 0.0 * q
    b = slot[0] if b is None else b
    s = slot[1]
    v = q / (b * s)
    alpha = np.minimum(b, s) / np.maximum(b, s)
    Dh = 2 * b * s / (b + s)
    return 0.5 * RHO * (v / cd) ** 2 * np.sign(v) + fre_rect(alpha) * MU * T_SLOT * v / (2 * Dh ** 2)


def row(Qr, n, a, kind, s_len, g=None, b=None, co=NOM):
    """Gap flows in one row for row flow Qr; returns (q, dp_row)."""
    g = np.full(n, G0) if g is None else g
    b = np.full(n, s_len[0] if s_len else B_SLOT) if b is None else b
    Rg = 12 * MU * L / (W * g ** 3)
    bdp = lambda q: Rg * q + slot_dp(q, s_len, b, co["cd"])
    return manifold(Qr, n, bdp, a * a, PITCH_G, kind, co["k_d"], co["k_c"], scale=Rg.mean() * Qr / n + 1.0)


def row_curve(n, a, kind, s_len, Q0, **kw):
    """Cubic fit dp_row(Q) over 0.6-1.4 Q0 (for the pack level) and its max relative error at 0.8 and 1.2 Q0."""
    Qs = Q0 * np.linspace(0.6, 1.4, 5)
    dps = np.array([row(Q, n, a, kind, s_len, **kw)[1] for Q in Qs])
    c = np.polyfit(Qs / Q0, dps, 3)
    Qc = Q0 * np.array([0.8, 1.2])
    chk = np.array([row(Q, n, a, kind, s_len, **kw)[1] for Q in Qc])
    return c, float(np.max(np.abs(np.polyval(c, Qc / Q0) / chk - 1)))


def pack(Nr, n, a, A, rkind, pkind, s_len, curves=None, co=NOM, g=None, b=None):
    """Row flows, pack dp and per-gap flow fractions f (gap flow / mean gap flow), shape (Nr, n)."""
    Q0 = Q_TOT / Nr
    sel = lambda arr, j: None if arr is None else arr[j]
    if curves is None:
        curves = [row_curve(n, a, rkind, s_len, Q0, co=co, g=sel(g, j), b=sel(b, j))[0] for j in range(Nr)]
    tee = lambda Q: 2 * co["k_tee"] * 0.5 * RHO * (Q / (a * a)) ** 2           # [C5] tee in + tee out
    bdp = lambda Q: np.array([np.polyval(curves[j], Q[j] / Q0) for j in range(Nr)]) + tee(Q)
    Qr, dp = manifold(Q_TOT, Nr, bdp, A * A, PITCH_R, pkind, co["k_d"], co["k_c"], scale=np.polyval(curves[0], 1.0) + 1.0)
    qm = Q_TOT / (Nr * n)
    f = np.array([row(Qr[j], n, a, rkind, s_len, g=sel(g, j), b=sel(b, j), co=co)[0] / qm for j in range(Nr)])
    return Qr, dp, f


def temps(f, heat=None):
    """[T] hottest face (55 kW, K above inlet), steady 100 kW bound for the face and the cell core (deg C)."""
    heat = np.ones_like(f) if heat is None else heat
    face = WALL + RISE * heat / np.maximum(f, 1e-3)
    return dict(face_max_55=float(face.max()), face_100=float(30 + PEAK * face.max()),
                core_100=float(30 + PEAK * (face.max() + CORE)))


def worst_case(Nr, n, s_len, f):
    """Deterministic tolerance check: the weakest nominal gap gets g - 0.2 mm and b - 0.05 mm at its local dp."""
    qm = Q_TOT / (Nr * n)
    if f.min() <= 0.01:                             # stalled or reversed gap already in the nominal network
        return float(f.min())
    q_nom = f.min() * qm
    dp_loc = 12 * MU * L / (W * G0 ** 3) * q_nom + slot_dp(q_nom, s_len)
    g, b = G0 - 0.2e-3, (s_len[0] if s_len else B_SLOT) - 0.05e-3
    h = lambda q: 12 * MU * L / (W * g ** 3) * q + slot_dp(q, s_len, b) - dp_loc
    return brentq(h, 1e-6 * qm, 5 * qm) / qm


if __name__ == "__main__":
    t0 = time.time()
    print(f"AC-110 32 C: rho {RHO:.0f} kg/m3, mu {MU * 1e3:.2f} mPa s; gap dp at the mean flow "
          f"{12 * MU * L / (W * G0 ** 3) * Q_TOT / N_GAPS:.2f} Pa")
    ROWS = {4: 45, 6: 30, 8: 22, 12: 15}            # N_r: gaps per row (N_r * n = 180, 180, 176, 180 ~ 178)
    A_ROW, A_MAIN = (15, 20, 25, 30), (20, 25, 30, 40)
    SLOTS = (None,) + tuple((bw * 1e-3, sl * 1e-3) for bw, sl in ((1.0, 6), (1.0, 4), (1.0, 3), (1.0, 2), (1.0, 1.5),
                                                                   (1.5, 4), (1.5, 2), (1.5, 1.3), (1.5, 1.0)))
    designs, cache = [], {}
    for (Nr, n), rk, a_mm, s in itertools.product(ROWS.items(), "UZ", A_ROW, SLOTS):
        try:
            cache[(Nr, rk, a_mm, s)] = row_curve(n, a_mm * 1e-3, rk, s, Q_TOT / Nr)
        except ValueError:
            cache[(Nr, rk, a_mm, s)] = None
    fit_err = max(v[1] for v in cache.values() if v)
    print(f"row curves: {len(cache)} ({sum(v is None for v in cache.values())} without a solution), "
          f"max cubic fit error {fit_err:.2e}, {time.time() - t0:.0f} s")
    for (Nr, n), rk, pk, a_mm, A_mm, s in itertools.product(ROWS.items(), "UZ", "UZ", A_ROW, A_MAIN, SLOTS):
        cv = cache[(Nr, rk, a_mm, s)]
        if cv is None:
            continue
        try:
            Qr, dp, f = pack(Nr, n, a_mm * 1e-3, A_mm * 1e-3, rk, pk, s, curves=[cv[0]] * Nr)
        except ValueError:
            continue
        fw = worst_case(Nr, n, s, f)
        vol = (2 * Nr * n * PITCH_G * (a_mm * 1e-3) ** 2 + 2 * Nr * PITCH_R * (A_mm * 1e-3) ** 2) * 1e3   # L
        designs.append(dict(Nr=Nr, n=n, row=rk, pack=pk, a_mm=a_mm, A_mm=A_mm, slot_mm=None if s is None else [s[0] * 1e3, s[1] * 1e3],
                            slot_dp=float(slot_dp(Q_TOT / (Nr * n), s)),
                            f_min=float(f.min()), f_max=float(f.max()), row_f_min=float(Qr.min() / (Q_TOT / Nr)),
                            row_f_max=float(Qr.max() / (Q_TOT / Nr)), f_worst_tol=float(fw), dp=float(dp),
                            pump_W=float(dp * Q_TOT / 0.5), header_L=vol, **temps(np.array([fw]))))
    print(f"{len(designs)} designs solved, {time.time() - t0:.0f} s")
    F_REQ = RISE / (RISE + 0.5)                     # worst-case face at most 0.5 K above the even split -> f >= 0.898
    feas = [d for d in designs if d["f_worst_tol"] >= F_REQ and d["dp"] <= 1000]
    pareto, best_dp = [], 1e9
    for d in sorted(feas, key=lambda d: (d["header_L"], d["dp"])):
        if d["dp"] < best_dp - 1e-6:
            pareto.append(d)
            best_dp = d["dp"]
    print(f"\nFeasible (worst-case f >= {F_REQ:.3f}, dp <= 1 kPa):", len(feas), "of", len(designs), "; Pareto front (volume vs dp):")
    print("| N_r x n | row/pack | a [mm] | A [mm] | slot [mm] | f_min nom | row f min-max | f worst-case | dp [Pa] | headers [L] |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for d in pareto:
        print(f"| {d['Nr']} x {d['n']} | {d['row']}/{d['pack']} | {d['a_mm']} | {d['A_mm']} | {d['slot_mm']} | {d['f_min']:.3f} | "
              f"{d['row_f_min']:.3f}-{d['row_f_max']:.3f} | {d['f_worst_tol']:.3f} | {d['dp']:.0f} | {d['header_L']:.2f} |")
    no_slot = [d for d in designs if d["slot_mm"] is None]
    bns = max(no_slot, key=lambda d: d["f_worst_tol"])
    print(f"best design without slots: {bns['Nr']} x {bns['n']} {bns['row']}/{bns['pack']} a {bns['a_mm']} A {bns['A_mm']}: "
          f"f_min {bns['f_min']:.3f}, worst-case {bns['f_worst_tol']:.3f}, dp {bns['dp']:.0f} Pa, {bns['header_L']:.2f} L")
    # Chosen = minimum header volume among the Pareto designs whose worst case clears the constraint by >= 0.01
    # (rev. 11-21, after the slot-law correction: the bare minimum-volume point, 4 x 45 Z/Z A 25 mm, clears it by only
    # 0.002 and is worse in the Monte Carlo; the margin rule keeps 4 x 45 Z/U A 30 mm; confirmed by the ageing
    # comparison, calc/phase1/battery/batt_manifold_ageing.py: as good or better under coolant ageing, slot fouling and cell swelling).
    ch = next(d for d in pareto if d["f_worst_tol"] >= F_REQ + 0.01)
    print("\nchosen:", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in ch.items()})
    rng = np.random.default_rng(2026)
    Nr, n, a, A = ch["Nr"], ch["n"], ch["a_mm"] * 1e-3, ch["A_mm"] * 1e-3
    s = None if ch["slot_mm"] is None else (ch["slot_mm"][0] * 1e-3, ch["slot_mm"][1] * 1e-3)
    mc, NTR = [], 300
    for t in range(NTR):
        co = dict(k_d=rng.uniform(0.5, 1.0), k_c=rng.uniform(1.0, 2.6), cd=rng.uniform(0.5, 0.7), k_tee=rng.uniform(0.5, 1.5))
        g = G0 + rng.uniform(-0.2e-3, 0.2e-3, (Nr, n))
        b = (s[0] if s else B_SLOT) + rng.uniform(-0.05e-3, 0.05e-3, (Nr, n))
        heat = rng.uniform(0.95, 1.05, (Nr, n))           # cell-to-cell heat spread (internal resistance), ASSUMED +-5 %
        try:
            Qr, dp, f = pack(Nr, n, a, A, ch["row"], ch["pack"], s, co=co, g=g, b=b)
        except ValueError:
            continue
        mc.append(dict(f_min=float(f.min()), f_max=float(f.max()), row_f_min=float(Qr.min() / (Q_TOT / Nr)), dp=float(dp),
                       **temps(f, heat)))
    arr = lambda k: np.array([m[k] for m in mc])
    summ = {k: dict(p5=float(np.percentile(arr(k), 5)), p50=float(np.percentile(arr(k), 50)), p95=float(np.percentile(arr(k), 95)))
            for k in ("f_min", "f_max", "row_f_min", "dp", "face_max_55", "face_100", "core_100")}
    print(f"\nMonte Carlo ({len(mc)} of {NTR} trials solved):")
    for k, v in summ.items():
        print(f"  {k}: p5 {v['p5']:.3f}  p50 {v['p50']:.3f}  p95 {v['p95']:.3f}")
    print(f"total {time.time() - t0:.0f} s")
    json.dump(dict(props=dict(rho=RHO, mu=MU), nominal_coeffs=NOM, grid=dict(rows=ROWS, a_row_mm=A_ROW, a_main_mm=A_MAIN,
                   slots_mm=[None if x is None else [x[0] * 1e3, x[1] * 1e3] for x in SLOTS], f_req=F_REQ), row_fit_err=fit_err, designs=designs,
                   pareto=pareto, best_no_slot=bns, chosen=ch, monte_carlo=dict(trials=len(mc), summary=summ, samples=mc)),
              open(os.path.join(projpaths.ROOT, "results", "phase1", "battery", "batt_manifold.json"), "w"), indent=1)
