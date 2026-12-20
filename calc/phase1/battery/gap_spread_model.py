"""In-plane flow spread in one immersion gap fed by a 1.5 x 1.5 mm inlet slot (2026-12-14).

Gap plane x = 0..429 mm (width), y = 0..126 mm (flow height), thickness g = 2 mm.  Hele-Shaw (gap-averaged Stokes)
u = -(g^2/12 mu)(grad p - rho_in beta (T - T_in) g_n y_hat), buoyancy term only in the "buoyancy" runs.  Inlet: given
flux over the slot(s) on the bottom edge; outlet: whole top edge at uniform p = 0 (ASSUMED: return header pressure does
not vary over one gap); all other edges no flux.  Finite volumes, upwind advection.
Heat, two models:
  flux : uniform cell heat flux into the oil from both faces (gap-averaged oil temperature only).
  cell : oil coupled to the two adjacent half cells (in-plane k 21 W/mK, cross-plane 1.15, film Nu = 7.54 on D_h = 2g,
         03b_battery.tex), uniform generation; steady, or implicit-Euler transient from 30 C (fast charge, 600 s).
AC-110 at 35 C (calc/fluids.py), inlet 30 C.  Heat: 4.05 kW pack at 18 L/min (drive sizing point), 33.3 kW (cell model)
and 71.3 kW (constant-R bound) at 120 L/min; 204 gaps.
Output: results/phase1/battery/gap_spread_model.json.  Run: .venv/bin/python calc/phase1/battery/gap_spread_model.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import os

import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import splu

import batt_manifold as BM
import fluids

W, L, G, N_GAPS = 0.429, 0.126, 2e-3, 204
T_IN = 30.0
P = fluids.ac110(35.0)
RHO, MU, CP, K_OIL = P["rho"], P["mu"], P["cp"], P["k"]
BETA, G_N = fluids.AC110["beta"], 9.81
K_PAR, K_PERP, T_HALF = 21.0, 1.15, 0.010
C_CELLS_GAP = 704.3e3 / N_GAPS          # J/K, pack cell heat capacity shared over the gaps
H_FILM = 7.54 * K_OIL / (2 * G)
CASES = dict(drive=(4.05e3, 18), fc_model=(33.3e3, 120), fc_bound=(71.3e3, 120))   # pack W, pack L/min

# inlets: (centre x, width along x, hole size across the gap) per slot; flow split equally
INLETS = dict(centre=[(W / 2, 1.5e-3, 1.5e-3)],
              end=[(0.75e-3, 1.5e-3, 1.5e-3)],
              three=[(W * f, 1.0e-3, 1.0e-3) for f in (1 / 6, 1 / 2, 5 / 6)],
              full=[(W / 2, W, 1.5e-3)])


class Gap:
    def __init__(self, inlet, q, d):
        self.q = q
        self.nx, self.ny = round(W / d), round(L / d)
        self.dx, self.dy = W / self.nx, L / self.ny
        self.x = (np.arange(self.nx) + 0.5) * self.dx
        self.y = (np.arange(self.ny) + 0.5) * self.dy
        self.n = self.nx * self.ny
        idx = np.arange(self.n).reshape(self.ny, self.nx)
        self.ex = idx[:, :-1].ravel(), idx[:, 1:].ravel()      # x faces: (west cell, east cell)
        self.ey = idx[:-1, :].ravel(), idx[1:, :].ravel()      # y faces: (south cell, north cell)
        self.top = idx[-1]
        self.qin = np.zeros(self.n)
        for xc, s, _ in inlet:                                 # overlap of the slot with each bottom cell
            ov = np.clip(np.minimum(self.x + self.dx / 2, xc + s / 2) - np.maximum(self.x - self.dx / 2, xc - s / 2), 0, None)
            self.qin[idx[0]] += q / len(inlet) * ov / ov.sum()

    def lap(self, cx, cy):
        """Conductance matrix for face conductances cx (x faces), cy (y faces); adiabatic edges."""
        i = np.concatenate((self.ex[0], self.ey[0]))
        j = np.concatenate((self.ex[1], self.ey[1]))
        c = np.concatenate((np.full(self.ex[0].size, cx), np.full(self.ey[0].size, cy)))
        return sp.csr_matrix((np.r_[c, c, -c, -c], (np.r_[i, j, i, j], np.r_[i, j, j, i])), (self.n, self.n))

    def flow(self, T=None, pout=None):
        """Face fluxes [m3/s] (x faces, y faces, top outlet); T = oil temperature field gives buoyancy;
        pout = outlet pressure along the top edge [Pa, per column] (default 0: uniform)."""
        K = G ** 3 / (12 * MU)
        cx, cy = K * self.dy / self.dx, K * self.dx / self.dy
        b = np.zeros(self.n) if T is None else K * self.dx * RHO * BETA * G_N * (T - T_IN)   # per y face of width dx
        by = 0.5 * (b[self.ey[0]] + b[self.ey[1]])
        ct = np.zeros(self.n)
        ct[self.top] = 2 * cy
        rhs = self.qin.copy()
        np.add.at(rhs, self.ey[0], -by)
        np.add.at(rhs, self.ey[1], by)
        rhs[self.top] -= b[self.top]
        if pout is not None:
            rhs[self.top] += 2 * cy * pout
        p = splu((self.lap(cx, cy) + sp.diags(ct)).tocsc()).solve(rhs)
        self.p = p                                             # kept for the inlet-pressure check
        fx = cx * (p[self.ex[0]] - p[self.ex[1]])
        fy = cy * (p[self.ey[0]] - p[self.ey[1]]) + by
        fo = 2 * cy * (p[self.top] - (0 if pout is None else pout)) + b[self.top]
        return fx, fy, fo

    def velocity(self, f):
        """Cell-centre gap-mean velocity components, shape (ny, nx)."""
        fx, fy, fo = f
        ux = np.zeros((self.ny, self.nx + 1))
        ux[:, 1:-1] = fx.reshape(self.ny, self.nx - 1)
        uy = np.vstack((self.qin[: self.nx], fy.reshape(self.ny - 1, self.nx), fo))
        return 0.5 * (ux[:, :-1] + ux[:, 1:]) / (self.dy * G), 0.5 * (uy[:-1] + uy[1:]) / (self.dx * G)

    def oil_matrix(self, f):
        """Upwind advection + oil in-plane conduction, W/K; inlet heat goes to the RHS."""
        fx, fy, fo = f
        i = np.concatenate((self.ex[0], self.ey[0]))
        j = np.concatenate((self.ex[1], self.ey[1]))
        F = RHO * CP * np.concatenate((fx, fy))
        up, dn = np.where(F > 0, i, j), np.where(F > 0, j, i)
        m = np.abs(F)
        A = sp.csr_matrix((np.r_[m, -m], (np.r_[up, dn], np.r_[up, up])), (self.n, self.n))
        out = np.zeros(self.n)
        out[self.top] = RHO * CP * fo          # backflow at the outlet, if any, re-enters at the cell temperature
        kg = K_OIL * G
        return A + sp.diags(out) + self.lap(kg * self.dy / self.dx, kg * self.dx / self.dy)

    def heat(self, f, Q, model, t_end=None, dt=5.0):
        """Oil (and cell-mean) temperature fields for gap heat Q."""
        cell = self.dx * self.dy
        q_cell = Q * cell / (W * L)
        r_in = RHO * CP * self.qin * T_IN
        A = self.oil_matrix(f)
        if model == "flux":
            return splu(A.tocsc()).solve(r_in + q_cell), None
        U = 2 * cell / (1 / H_FILM + T_HALF / (3 * K_PERP))          # both faces, oil to cell mean, W/K
        kt = K_PAR * 2 * T_HALF
        I = sp.identity(self.n)
        M = sp.bmat([[A + U * I, -U * I], [-U * I, self.lap(kt * self.dy / self.dx, kt * self.dx / self.dy) + U * I]]).tocsc()
        rhs = np.r_[r_in, np.full(self.n, q_cell)]
        if t_end is None:
            s = splu(M).solve(rhs)
        else:
            C = np.r_[np.full(self.n, RHO * CP * G * cell), np.full(self.n, C_CELLS_GAP * cell / (W * L))] / dt
            lu = splu((M + sp.diags(C)).tocsc())
            s = np.full(2 * self.n, T_IN)
            for _ in range(round(t_end / dt)):
                s = lu.solve(rhs + C * s)
        return s[: self.n], s[self.n:]


def temps(g, Q, To, Ts):
    """Max oil / face / core temperature and where the oil maximum sits [mm]."""
    q2 = Q / (2 * W * L)                                              # heat flux per face, generation basis
    if Ts is None:                                                    # film estimate with the local oil temperature
        surf = To + q2 / H_FILM
        core = surf + q2 * T_HALF / (2 * K_PERP)
    else:
        qf = (Ts - To) / (1 / H_FILM + T_HALF / (3 * K_PERP))
        surf = To + qf / H_FILM
        core = Ts + qf * T_HALF / (6 * K_PERP)
    k = int(np.flatnonzero(To >= To.max() - 1e-9 * abs(To.max()))[0])   # first of mirror-symmetric ties (argmax flips on float noise across CPUs)
    return dict(oil_max=float(To.max()), oil_max_rise=float(To.max() - T_IN), oil_mean_rise=float(To.mean() - T_IN),
                oil_max_xy_mm=[round(float(g.x[k % g.nx]) * 1e3, 1), round(float(g.y[k // g.nx]) * 1e3, 1)],
                face_max=float(surf.max()), core_max=float(core.max()))


def flow_metrics(g, f):
    fx, fy, fo = f
    assert abs(fo.sum() / g.q - 1) < 5e-3, "mass balance"
    ux, uy = g.velocity(f)
    u0 = g.q / (W * G)
    share = [float(fo[(g.x >= a * W / 10) & (g.x < (a + 1) * W / 10)].sum() / g.q) for a in range(10)]
    dens = fo / g.dx / (g.q / W)
    return dict(outlet_share_10bins=[round(s, 4) for s in share], outlet_flux_min_over_mean=float(dens.min()),
                outlet_flux_max_over_mean=float(dens.max()),
                area_below_10pct=float(np.mean(np.hypot(ux, uy) < 0.1 * u0)))


def solve(inlet, case, d, model="flux", t_end=None, buoy=False):
    Qp, Vp = CASES[case]
    Q, q = Qp / N_GAPS, Vp / 60000 / N_GAPS
    g = Gap(INLETS[inlet], q, d)
    f = g.flow()
    To, Ts = g.heat(f, Q, model, t_end)
    it = 0
    if buoy:                                                          # under-relaxed Picard on flow <-> temperature
        Tr = To.copy()
        for it in range(1, 201):
            f = g.flow(Tr)
            To, Ts = g.heat(f, Q, model)
            if np.abs(To - Tr).max() < 0.02:
                break
            Tr += 0.3 * (To - Tr)
        else:
            raise RuntimeError(f"buoyancy iteration did not converge: {inlet} {case}")
    if t_end is None:                                                 # steady energy balance
        out = RHO * CP * ((f[2] * To[g.top]).sum() - q * T_IN)
        assert abs(out / Q - 1) < 5e-3, f"energy balance {out / Q}"
    return g, f, To, Ts, it


def run(inlet, case, d, **kw):
    g, f, To, Ts, it = solve(inlet, case, d, **kw)
    return {**flow_metrics(g, f), **temps(g, CASES[case][0] / N_GAPS, To, Ts), **({"buoy_iterations": it} if it else {})}


def jet_penetration(v, s, spread):
    """Length [m] for the slot jet to slow to the gap mean speed: momentum flux M = rho u^2 b g, wall drag
    dM/dx = -(12 nu/g^2) rho u b g, jet width b = s + spread x (0 = no entrainment, upper bound)."""
    nu, u_mean = MU / RHO, v * s * G / (W * G)
    x, M, u, dx = 0.0, v ** 2 * s, v, 1e-5
    while u > u_mean and x < 2.0:
        b = s + spread * x
        M -= 12 * nu / G ** 2 * u * b * dx
        x += dx
        u = np.sqrt(max(M, 0) / (s + spread * x))
    return x


def inertia():
    out = {}
    for name, Vp in (("drive", 18), ("fc", 120)):
        q = Vp / 60000 / N_GAPS
        um, v, nu = q / (W * G), q / (1.5e-3 ** 2), MU / RHO
        out[name] = dict(q_gap_L_min=Vp / N_GAPS, u_mean_mm_s=um * 1e3, Re_gap_reduced=um * G / nu * G / L,
                         v_slot_m_s=v, Re_slot=v * 1.5e-3 / nu,
                         inertia_radius_mm=np.sqrt(q * G / (np.pi * nu)) * 1e3,   # (u_r g/nu)(g/r) = 1 for u_r = q/(pi r g)
                         jet_penetration_mm_no_spread=jet_penetration(v, 1.5e-3, 0.0) * 1e3,
                         jet_penetration_mm_spread0p1=jet_penetration(v, 1.5e-3, 0.1) * 1e3)
        v3 = q / 3 / 1e-6                                              # one of three 1 x 1 mm slots
        out[name]["three_slot_jet_penetration_mm"] = [jet_penetration(v3, 1e-3, sp_) * 1e3 for sp_ in (0.1, 0.0)]
    return out


def slot_dp_120():
    q = 120 / 60000 / N_GAPS
    return {k: float(BM.slot_dp(q / len(v), (v[0][2], v[0][1]))) for k, v in INLETS.items()}


def checks(d):
    """Uniform inlet = 1-D; centre slot = analytic strip solution (images of q/(2L) sech(pi x / 2L))."""
    g, f, To, _, _ = solve("full", "drive", d)
    rise = CASES["drive"][0] / (RHO * CP * CASES["drive"][1] / 60000)
    out_rise = float((f[2] * To[g.top]).sum() / g.q - T_IN)
    assert abs(out_rise / rise - 1) < 5e-3 and abs((To.max() - T_IN) / rise - 1) < 0.01, "uniform-inlet limit"
    g, f, *_ = solve("centre", "drive", d)
    exact = sum(1 / np.cosh(np.pi * (g.x - W / 2 - n * W) / (2 * L)) for n in range(-6, 7)) * W / (2 * L)
    err = float(np.abs(f[2] / g.dx / (g.q / W) - exact).max())
    assert err < 0.02, f"analytic outlet profile {err}"
    return dict(uniform_rise_K=rise, uniform_outlet_rise_K=out_rise, centre_outlet_profile_max_error=err)


def main():
    d_fine = 0.5e-3
    D_BUOY = 1.5e-3      # the Picard iteration is too slow on the fine grid; grid check below
    res = dict(inputs=dict(W=W, L=L, g=G, n_gaps=N_GAPS, T_in=T_IN, mu=MU, rho=RHO, cp=CP, h_film=H_FILM,
                           cases_pack_W_Lmin=CASES), checks=checks(d_fine), inertia=inertia(), slot_dp_120_Pa=slot_dp_120())
    res["grid"] = {f"{d * 1e3:g}mm": {i: run(i, "drive", d) for i in ("centre", "end")} for d in (0.75e-3, d_fine)}
    res["grid_buoyant"] = {f"{d * 1e3:g}mm": {i: run(i, "drive", d, model="cell", buoy=True) for i in ("centre", "end")}
                           for d in (D_BUOY, 0.75e-3)}
    print("grid", res["grid"], res["grid_buoyant"], flush=True)
    res["cases"] = {}
    for inlet in INLETS:
        res["cases"][inlet] = {}
        for case in CASES:
            r = dict(flux=run(inlet, case, d_fine), cell_steady=run(inlet, case, d_fine, model="cell"),
                     buoyant_cell_steady=run(inlet, case, D_BUOY, model="cell", buoy=True))
            if case != "drive":
                r["cell_600s"] = run(inlet, case, d_fine, model="cell", t_end=600)
            res["cases"][inlet][case] = r
            print(inlet, case, {k: (round(v["oil_max_rise"], 1), round(v["core_max"], 1), round(v["area_below_10pct"], 3))
                                for k, v in r.items()}, flush=True)
    projpaths.dump(res, os.path.join(projpaths.ROOT, "results", "phase1", "battery", "gap_spread_model.json"))


if __name__ == "__main__":
    main()
