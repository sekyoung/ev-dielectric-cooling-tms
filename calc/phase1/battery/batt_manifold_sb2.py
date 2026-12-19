"""Dual-mode battery manifold optimization, Monte Carlo, and 2-D transient fast-charge check
for BYD Short Blade 2.0 (200S1P conservative 3.25 V LFP-base tier, 71.30 kW @ 4.8C).

Reuses calc/fluids.py and calc/phase1/battery/batt_manifold.py branch/network helpers with two extensions:
  1. Smooth logistic blend in header friction across Re = 2300 (avoids the +85% step discontinuity
     that stalls scipy.optimize.root during 120 L/min fast-charge headers).
  2. Dual-mode constraints: 10 L/min drive (f_wc >= F_REQ_55 = 0.868, dp <= 1 kPa) AND
     120 L/min fast charge (f_wc >= 0.900), plus 80 L/min @ 20 C chilled bypass check.

Reads:  calc/fluids.py, calc/phase1/battery/batt_manifold.py
Writes: results/phase1/battery/batt_manifold_sb2.json
Run:    .venv/bin/python calc/phase1/battery/batt_manifold_sb2.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)

import itertools
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import brentq, root

ROOT = Path(projpaths.ROOT)
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fluids  # noqa: E402
import batt_manifold as M  # noqa: E402

OUT_JSON = ROOT / "results" / "phase1" / "battery" / "batt_manifold_sb2.json"

# AC-110 @ 32 C
P_AC = fluids.ac110(32.0)
RHO, MU, CP_F, K_F, PR = P_AC["rho"], P_AC["mu"], P_AC["cp"], P_AC["k"], P_AC["Pr"]
BETA_F = fluids.AC110["beta"]

# BYD Short Blade 2.0 (200S1P conservative LFP-base tier)
N_CELLS = 200
W, L, T_CELL, G0 = 0.429, 0.126, 0.020, 2e-3
M_CELL, CP_C, K_PAR, K_PERP = 2.48, 1420.0, 21.0, 1.15
DCIR_BOL = 0.65e-3
V_NOM_PACK = 200 * 3.25
PITCH_G = T_CELL + G0          # 0.022 m
PITCH_R = W + 0.027            # 0.456 m (cell length + walls/headers allowance, same +27 mm as SDI)

# Heat loads
I_55 = 55e3 / (0.98 * V_NOM_PACK)
Q_55_CELL = I_55 ** 2 * DCIR_BOL
Q_55_PACK = N_CELLS * Q_55_CELL
I_150 = 150e3 / (0.98 * V_NOM_PACK)
Q_150_PACK = N_CELLS * (I_150 ** 2 * DCIR_BOL)
I_FC = 4.8 * 138.0
Q_FC_CELL = I_FC ** 2 * (1.25 * DCIR_BOL)
Q_FC_PACK = N_CELLS * Q_FC_CELL
C_PACK = N_CELLS * M_CELL * CP_C

MCP_10LPM = RHO * (10.0 / 60000.0) * CP_F
RISE_55 = Q_55_PACK / MCP_10LPM
F_REQ_55 = RISE_55 / (RISE_55 + 0.5)   # worst-case face <= +0.5 K above even split
F_REQ_FC = 0.900


def fric_smooth(V, A, pitch):
    """Smooth laminar-to-turbulent header friction across Re = 2300."""
    Dh, fRe = (2 * A, 96.0) if M.PLANAR else (A ** 0.5, 56.91)
    Re = M.RHO * abs(V) * Dh / M.MU
    if Re < 1e-9:
        return 0.0
    f_lam = fRe / Re
    f_turb = 0.316 * max(Re, 100.0) ** -0.25
    w = 1.0 / (1.0 + math.exp(-max(-40.0, min(40.0, (Re - 2300.0) / 250.0))))
    f = (1.0 - w) * f_lam + w * f_turb
    return f * pitch / Dh * 0.5 * M.RHO * V * abs(V)


def manifold_fast(Qt, n, branch_dp, A, pitch, kind, kd, kc, scale):
    """Bounded-fev wrapper around batt_manifold headers residual."""
    qm = Qt / n

    def res(x):
        q, p_in = x[:n] * qm, x[n] * scale
        ps, pr = M.headers(q, A, pitch, kind, kd, kc)
        return np.concatenate(((p_in + ps - pr - branch_dp(q)) / scale, [q.sum() / Qt - 1]))

    guess = np.concatenate((np.ones(n), [branch_dp(np.full(n, qm)).mean() / scale]))
    s = root(res, guess, method="hybr", options=dict(xtol=1e-9, maxfev=2500))
    if not (s.success and np.abs(res(s.x)).max() < 1e-5):
        raise ValueError(s.message)
    return s.x[:n] * qm, s.x[n] * scale


# Patch batt_manifold module constants & friction cleanly in-memory
M.W, M.L, M.G0, M.PITCH_G, M.PITCH_R = W, L, G0, PITCH_G, PITCH_R
M.fric = fric_smooth
M.manifold = manifold_fast


def eval_at_flow(Vlpm, Nr, n, a_mm, A_mm, rk, pk, sl, curve=None, co=M.NOM, g=None, b=None):
    """Solve pack at total flow Vlpm [L/min]; fast path when g is None and b is None."""
    M.Q_TOT = Vlpm / 60000.0
    s = None if sl is None else (sl[0] * 1e-3, sl[1] * 1e-3)
    a, A = a_mm * 1e-3, A_mm * 1e-3
    Q0 = M.Q_TOT / Nr
    if g is None and b is None:
        if curve is None:
            curve = M.row_curve(n, a, rk, s, Q0, co=co)[0]
        tee = lambda Q: 2 * co["k_tee"] * 0.5 * M.RHO * (Q / (a * a)) ** 2
        bdp = lambda Q: np.array([np.polyval(curve, Q[j] / Q0) for j in range(Nr)]) + tee(Q)
        Qr, dp = M.manifold(M.Q_TOT, Nr, bdp, A * A, PITCH_R, pk, co["k_d"], co["k_c"],
                            scale=np.polyval(curve, 1.0) + 1.0)
        qm = M.Q_TOT / (Nr * n)
        q_lo = M.row(Qr.min(), n, a, rk, s, co=co)[0]
        q_hi = q_lo if abs(Qr.max() - Qr.min()) < 1e-12 else M.row(Qr.max(), n, a, rk, s, co=co)[0]
        f_min = float(q_lo.min() / qm)
        f_max = float(q_hi.max() / qm)
        fw = M.worst_case(Nr, n, s, np.array([[f_min]]))
        return dict(
            f_min=f_min, f_max=f_max, f_wc=float(fw), dp=float(dp),
            row_f_min=float(Qr.min() / Q0), row_f_max=float(Qr.max() / Q0),
            pump_W=float(dp * M.Q_TOT / 0.5),
            Re_row=float(RHO * (Q0 / (a * a)) * a / MU),
            Re_main=float(RHO * (M.Q_TOT / (A * A)) * A / MU),
        )
    Qr, dp, f = M.pack(Nr, n, a, A, rk, pk, s, co=co, g=g, b=b)
    return dict(
        f_min=float(f.min()), f_max=float(f.max()), dp=float(dp),
        row_f_min=float(Qr.min() / Q0), row_f_max=float(Qr.max() / Q0),
        pump_W=float(dp * M.Q_TOT / 0.5),
    )


def transient_2d_gap(Vlpm, T_in=30.0, g_mm=2.0, FF=0.93, N_gaps=204, t_end=600.0, q_cell=Q_FC_CELL):
    """2-D (thickness x, flow z) transient FD with k_par & k_perp; t_end [s] and q_cell [W] default to the 4.8 C case.
    Cells start at 30 C."""
    g_m = g_mm * 1e-3
    Dh = 2 * g_m
    Qt = Vlpm / 60000.0
    qg = FF * (Qt / N_gaps)
    u = qg / (W * g_m)
    Re = RHO * u * Dh / MU
    Gz_inv = L / (Dh * Re * PR)
    Nu = (8.235 ** 3 + (1.490 * Gz_inv ** (-1.0 / 3.0)) ** 3) ** (1.0 / 3.0)
    h = Nu * K_F / Dh

    Nz, Nx = 14, 10
    dz, dx = L / Nz, (T_CELL / 2.0) / Nx
    rho_c = M_CELL / (W * L * T_CELL)
    alpha_x = K_PERP / (rho_c * CP_C)
    alpha_z = K_PAR / (rho_c * CP_C)
    # Explicit stability limit: alpha_x*dt/dx^2 + alpha_z*dt/dz^2 <= 0.4
    dt_max = 0.40 / (alpha_x / dx ** 2 + alpha_z / dz ** 2)
    n_steps = max(600, math.ceil(t_end / dt_max))
    dt = t_end / n_steps

    qvol = q_cell / (W * L * T_CELL)
    src = qvol / (rho_c * CP_C)
    mcp_half = RHO * (qg / 2.0) * CP_F   # coolant per half-cell face (2 half-gaps per cell)
    T = np.full((Nz, Nx), 30.0)

    for _ in range(n_steps):
        Tf = np.empty(Nz)
        Tf_in = T_in
        NTU = h * W * dz / mcp_half
        e_ntu = math.exp(-NTU)
        for j in range(Nz):
            Ts = T[j, -1]
            Tf_out = Ts - (Ts - Tf_in) * e_ntu
            Tf[j] = 0.5 * (Tf_in + Tf_out)
            Tf_in = Tf_out

        # Diffusion in x (through-thickness) and z (along-flow)
        d2x = np.empty_like(T)
        d2x[:, 1:-1] = (T[:, 2:] - 2.0 * T[:, 1:-1] + T[:, :-2]) / dx ** 2
        d2x[:, 0] = 2.0 * (T[:, 1] - T[:, 0]) / dx ** 2     # adiabatic mid-plane
        # Convective BC at surface node (half control volume dx/2, or surface flux balance)
        q_conv = h * (T[:, -1] - Tf)
        d2x[:, -1] = 2.0 * ((T[:, -2] - T[:, -1]) / dx - q_conv / K_PERP) / dx

        d2z = np.empty_like(T)
        d2z[1:-1, :] = (T[2:, :] - 2.0 * T[1:-1, :] + T[:-2, :]) / dz ** 2
        d2z[0, :] = 2.0 * (T[1, :] - T[0, :]) / dz ** 2     # insulated top/bottom header end
        d2z[-1, :] = 2.0 * (T[-2, :] - T[-1, :]) / dz ** 2

        T = T + dt * (alpha_x * d2x + alpha_z * d2z + src)

    q_cool_end_kw = mcp_half * (Tf_in - T_in) * 2.0 * N_CELLS / 1e3
    dp_gap = 12.0 * MU * L * u / g_m ** 2
    dT_wf_est = (q_cell / (2.0 * W * L)) / h
    # Buoyancy check: Gr_Dh = g_grav * beta * dT_wf * Dh^3 / nu^2
    nu = MU / RHO
    Gr = 9.81 * BETA_F * dT_wf_est * (Dh ** 3) / (nu ** 2)
    Ri = Gr / (Re ** 2)
    return dict(
        Vlpm=Vlpm, T_in_C=T_in, g_mm=g_mm, FF=FF,
        Re_gap=round(Re, 2), Gz_inv=round(Gz_inv, 4), Nu=round(Nu, 2), h_Wm2K=round(h, 1),
        dp_gap_Pa=round(dp_gap, 1), Ri_buoy=round(Ri, 3),
        T_bulk_C=round(float(T.mean()), 1),
        T_face_max_C=round(float(T[:, -1].max()), 1),
        T_core_max_C=round(float(T[:, 0].max()), 1),
        T_cool_out_C=round(float(Tf_in), 1),
        Q_cool_end_kW=round(float(q_cool_end_kw), 1),
        pass_65C=bool(T[:, 0].max() <= 65.0),
        pass_52C=bool(T[:, 0].max() <= 52.0),
    )


def transient_1d_coldplate(T_in=30.0, h_eff=500.0, t_end=600.0, q_cell=Q_FC_CELL):
    """1-D transient along cell height L=126 mm for bottom cold plate at 4.8C (Q_cell=356.5 W)."""
    Nz = 25
    dz = L / Nz
    rho_c = M_CELL / (W * L * T_CELL)
    alpha_z = K_PAR / (rho_c * CP_C)
    dt_max = 0.40 * dz ** 2 / alpha_z
    n_steps = max(600, math.ceil(t_end / dt_max))
    dt = t_end / n_steps
    qvol = q_cell / (W * L * T_CELL)
    src = qvol / (rho_c * CP_C)
    T = np.full(Nz, 30.0)
    for _ in range(n_steps):
        d2z = np.empty(Nz)
        d2z[1:-1] = (T[2:] - 2.0 * T[1:-1] + T[:-2]) / dz ** 2
        d2z[-1] = 2.0 * (T[-2] - T[-1]) / dz ** 2         # adiabatic top
        q_bot = h_eff * (T[0] - T_in)
        d2z[0] = 2.0 * ((T[1] - T[0]) / dz - q_bot / K_PAR) / dz
        T = T + dt * (alpha_z * d2z + src)
    return dict(
        T_in_C=T_in, h_eff_Wm2K=h_eff,
        T_bot_C=round(float(T[0]), 1), T_top_C=round(float(T[-1]), 1), T_bulk_C=round(float(T.mean()), 1),
        dT_steady_1D_K=round(qvol * L ** 2 / (2.0 * K_PAR), 1),
    )


def main():
    t0 = time.time()
    print(f"SB2 200S1P: Q55={Q_55_PACK:.0f} W (rise {RISE_55:.2f} K, F_REQ_55={F_REQ_55:.3f}), "
          f"Q150={Q_150_PACK/1e3:.2f} kW, Q_FC={Q_FC_PACK/1e3:.2f} kW")

    ROWS = {3: 68, 4: 51, 5: 41, 6: 34}
    A_ROW = (15, 20, 25, 30)
    A_MAIN = (25, 30, 35, 40, 45, 50)
    SLOTS = (None, (1.5, 1.0), (1.0, 2.0), (1.5, 1.5), (1.5, 2.0), (1.5, 2.5),
             (1.5, 3.0), (2.0, 1.5), (2.0, 2.0), (2.0, 2.5), (2.0, 3.0), (2.0, 4.0))

    # Cache row curves at 10 L/min and 120 L/min
    cache10, cache120 = {}, {}
    for (Nr, n), rk, a_mm, sl in itertools.product(ROWS.items(), "UZ", A_ROW, SLOTS):
        s = None if sl is None else (sl[0] * 1e-3, sl[1] * 1e-3)
        for Vlpm, cache in ((10.0, cache10), (120.0, cache120)):
            M.Q_TOT = Vlpm / 60000.0
            try:
                cache[(Nr, rk, a_mm, sl)] = M.row_curve(n, a_mm * 1e-3, rk, s, M.Q_TOT / Nr)
            except Exception:
                cache[(Nr, rk, a_mm, sl)] = None
    print(f"Row curves cached in {time.time() - t0:.1f}s "
          f"(ok10={sum(v is not None for v in cache10.values())}/{len(cache10)}, "
          f"ok120={sum(v is not None for v in cache120.values())}/{len(cache120)})")

    designs = []
    for (Nr, n), rk, pk, a_mm, A_mm, sl in itertools.product(ROWS.items(), "UZ", "UZ", A_ROW, A_MAIN, SLOTS):
        if A_mm < a_mm:
            continue
        c10, c120 = cache10[(Nr, rk, a_mm, sl)], cache120[(Nr, rk, a_mm, sl)]
        if c10 is None or c120 is None:
            continue
        try:
            r10 = eval_at_flow(10.0, Nr, n, a_mm, A_mm, rk, pk, sl, curve=c10[0])
            r120 = eval_at_flow(120.0, Nr, n, a_mm, A_mm, rk, pk, sl, curve=c120[0])
        except Exception:
            continue
        vol_L = (2 * Nr * n * PITCH_G * (a_mm * 1e-3) ** 2 + 2 * Nr * PITCH_R * (A_mm * 1e-3) ** 2) * 1e3
        row_len = round(n * PITCH_G, 2)
        pack_w = round(Nr * PITCH_R, 2)
        designs.append(dict(
            Nr=Nr, n=n, layout=f"{Nr}x{n}", footprint_m=f"{row_len:.2f}x{pack_w:.2f}",
            area_m2=round(row_len * pack_w, 2), row=rk, pack=pk, a_mm=a_mm, A_mm=A_mm,
            slot_mm=list(sl) if sl else None, header_L=round(vol_L, 2),
            f10=round(r10["f_min"], 4), fw10=round(r10["f_wc"], 4), dp10=round(r10["dp"], 1),
            f120=round(r120["f_min"], 4), fw120=round(r120["f_wc"], 4), dp120=round(r120["dp"], 0),
            Wp120=round(r120["pump_W"], 1), Re_r120=round(r120["Re_row"], 0), Re_m120=round(r120["Re_main"], 0),
        ))

    feas = [d for d in designs if d["fw10"] >= F_REQ_55 and d["dp10"] <= 1000.0 and d["fw120"] >= F_REQ_FC]
    pareto, best_dp = [], 1e9
    for d in sorted(feas, key=lambda x: (x["header_L"], x["dp120"])):
        if d["dp120"] < best_dp - 1:
            pareto.append(d)
            best_dp = d["dp120"]

    # Reference designs for comparison:
    min_vol_design = pareto[0] if pareto else None
    sdi_slot_ref = next((d for d in designs if d["Nr"] == 4 and d["row"] == "Z" and d["pack"] == "U"
                         and d["a_mm"] == 15 and d["A_mm"] == 30 and d["slot_mm"] == [1.5, 1.0]), None)
    no_slot_best = max([d for d in designs if d["slot_mm"] is None], key=lambda x: min(x["fw10"], x["fw120"]))

    # Chosen design: exact 200-cell symmetric layout (4x51 or 5x41), U pack (ports one end),
    # margin rule fw10 >= F_REQ_55 + 0.01 and fw120 >= 0.91, Wp120 <= 100 W (dp120 <= 25 kPa), min header_L
    pool = [d for d in feas if d["Nr"] in (4, 5) and d["pack"] == "U"
            and d["fw10"] >= F_REQ_55 + 0.01 and d["fw120"] >= 0.91 and d["Wp120"] <= 100.0]
    chosen = min(pool, key=lambda x: (x["header_L"], x["dp120"]))
    # Also evaluate 80 L/min at chosen
    r80 = eval_at_flow(80.0, chosen["Nr"], chosen["n"], chosen["a_mm"], chosen["A_mm"],
                       chosen["row"], chosen["pack"], tuple(chosen["slot_mm"]))
    chosen["dp80"] = round(r80["dp"], 0)
    chosen["Wp80"] = round(r80["pump_W"], 1)
    chosen["fw80"] = round(r80["f_wc"], 4)

    print(f"\nSolved {len(designs)} grid points, {len(feas)} dual-mode feasible, {len(pareto)} Pareto in {time.time() - t0:.1f}s")
    print("Chosen:", chosen)

    # Monte Carlo (200 trials) on chosen design at 10 L/min and 120 L/min (+-0.03 mm and +-0.05 mm slot tol)
    def run_mc(tol_mm, n_trials=200):
        rng = np.random.default_rng(2026)
        Nr, n = chosen["Nr"], chosen["n"]
        sl = tuple(chosen["slot_mm"])
        b0 = sl[0] * 1e-3
        res10, res120 = [], []
        for _ in range(n_trials):
            co = dict(k_d=rng.uniform(0.5, 1.0), k_c=rng.uniform(1.0, 2.6),
                      cd=rng.uniform(0.5, 0.7), k_tee=rng.uniform(0.5, 1.5))
            g = G0 + rng.uniform(-0.2e-3, 0.2e-3, (Nr, n))
            b = b0 + rng.uniform(-tol_mm * 1e-3, tol_mm * 1e-3, (Nr, n))
            try:
                m10 = eval_at_flow(10.0, Nr, n, chosen["a_mm"], chosen["A_mm"],
                                   chosen["row"], chosen["pack"], sl, co=co, g=g, b=b)
                m120 = eval_at_flow(120.0, Nr, n, chosen["a_mm"], chosen["A_mm"],
                                    chosen["row"], chosen["pack"], sl, co=co, g=g, b=b)
                res10.append(m10)
                res120.append(m120)
            except Exception:
                continue
        arr10 = lambda k: np.array([x[k] for x in res10])
        arr120 = lambda k: np.array([x[k] for x in res120])
        return dict(
            tol_mm=tol_mm, trials=len(res10),
            yield_10_pct=round(100.0 * float(np.mean(arr10("f_min") >= F_REQ_55)), 1),
            yield_120_pct=round(100.0 * float(np.mean(arr120("f_min") >= F_REQ_FC)), 1),
            fmin10_p5_p50_p95=[round(float(np.percentile(arr10("f_min"), q)), 3) for q in (5, 50, 95)],
            dp10_p5_p50_p95=[round(float(np.percentile(arr10("dp"), q)), 0) for q in (5, 50, 95)],
            fmin120_p5_p50_p95=[round(float(np.percentile(arr120("f_min"), q)), 3) for q in (5, 50, 95)],
            dp120_p5_p50_p95=[round(float(np.percentile(arr120("dp"), q)), 0) for q in (5, 50, 95)],
        )

    mc_03 = run_mc(0.03, 200)
    mc_05 = run_mc(0.05, 200)
    print("MC +-0.03 mm:", mc_03)
    print("MC +-0.05 mm:", mc_05)

    # 2-D transient fast-charge sweeps at worst-gap MC p50 flow fraction
    ff_fc = mc_03["fmin120_p50_p95"][1] if "fmin120_p50_p95" in mc_03 else mc_03["fmin120_p5_p50_p95"][1]
    n_gaps_ch = chosen["Nr"] * chosen["n"]
    transient_cases = [
        transient_2d_gap(120, 30.0, 2.0, ff_fc, n_gaps_ch),
        transient_2d_gap(120, 30.0, 1.5, ff_fc, n_gaps_ch),
        transient_2d_gap(120, 30.0, 1.0, ff_fc, n_gaps_ch),
        transient_2d_gap(80,  20.0, 2.0, ff_fc, n_gaps_ch),
        transient_2d_gap(120, 20.0, 2.0, ff_fc, n_gaps_ch),
        transient_2d_gap(160, 20.0, 2.0, ff_fc, n_gaps_ch),
    ]
    coldplate_ref = transient_1d_coldplate(30.0, 500.0)
    print("Cold plate 4.8C 10-min:", coldplate_ref)
    for tc in transient_cases:
        print("2D FD:", tc)

    # 55 kW drive gap check for CFD-worthiness table
    qg_55 = (10.0 / 60000.0) / n_gaps_ch
    u_55 = qg_55 / (W * G0)
    Re_55 = RHO * u_55 * (2 * G0) / MU
    h_55 = 8.235 * K_F / (2 * G0)
    dT_wf_55 = (Q_55_CELL / (2 * W * L)) / h_55
    drive_gap = dict(
        Re_gap=round(Re_55, 2), u_mms=round(u_55 * 1e3, 2), dp_gap_Pa=round(12 * MU * L * u_55 / G0 ** 2, 2),
        h_Wm2K=round(h_55, 1), dT_wf_K=round(dT_wf_55, 2), dT_core_1D_K=round((Q_55_CELL / (W * L * T_CELL)) * T_CELL ** 2 / (8 * K_PERP), 3),
    )

    out = dict(
        cell_pack=dict(
            cell="BYD Short Blade 2.0 (LFP-base 200S1P conservative)",
            Q_55_pack_W=round(Q_55_PACK, 1), RISE_55_K=round(RISE_55, 2), F_REQ_55=round(F_REQ_55, 4),
            Q_150_pack_kW=round(Q_150_PACK / 1e3, 2), Q_FC_pack_kW=round(Q_FC_PACK / 1e3, 2),
            Q_FC_cell_W=round(Q_FC_CELL, 1), C_pack_kJK=round(C_PACK / 1e3, 1), F_REQ_FC=F_REQ_FC,
        ),
        grid_counts=dict(total_solved=len(designs), dual_feasible=len(feas), pareto=len(pareto)),
        pareto_front=pareto,
        chosen=chosen,
        references=dict(min_vol_pareto=min_vol_design, sdi_slot_ref=sdi_slot_ref, no_slot_best=no_slot_best),
        monte_carlo=dict(tol_0p03mm=mc_03, tol_0p05mm=mc_05),
        drive_gap_physics=drive_gap,
        transient_2d_fastcharge=transient_cases,
        coldplate_4p8C_ref=coldplate_ref,
    )
    with OUT_JSON.open("w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print(f"Wrote {OUT_JSON} in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
