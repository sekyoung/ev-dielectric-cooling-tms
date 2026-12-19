"""3-D finite-difference conduction check of the stack/spreading model (validation of calc/phase1/inverter_deprecated/stack.py + plate efficiency).

Domain: the whole Osman DBC (30 x 34 mm) with all six 5x5 mm dies at their real positions (2.54 mm / 11 mm gaps),
layers SiC 0.18 / Ag sinter 0.05 (die areas only) on Cu 0.8 / Si3N4 0.32 / Cu 0.8 (full area; top Cu assumed continuous).
Top: 113 W uniform flux into each die; elsewhere adiabatic. Bottom: Robin BC with the candidate's effective base heat
transfer coefficient h_b to a uniform fluid temperature (isolates conduction + spreading from coolant heating).
Output: R''_j-f(FD) = (T_die,max - T_f) * A_die / Q_die, compared with the lumped model R''_cond + R''_conv.

Run: .venv/bin/python calc/phase1/inverter_deprecated/fd_conduction.py [h_b]
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import sys
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

DIES_X = ((4.5, 9.5), (20.5, 25.5))
DIES_Y = ((6.96, 11.96), (14.5, 19.5), (22.04, 27.04))
LAYERS = [("Cu base", 0.80, 383.5, "all"), ("Si3N4", 0.32, 58.0, "all"), ("Cu top", 0.80, 383.5, "all"),
          ("Ag sinter", 0.05, 247.0, "die"), ("SiC", 0.18, 300.0, "die")]   # bottom -> top, mm and W/mK
K_VOID = 0.03                                                                # air above the Cu outside the dies


def solve(h_b, dxy=0.25, nz_per_mm=6, Q_die=113.0, Lx=30.0, Ly=34.0, layers=None, split_gap=None):
    """layers: bottom->top list of (name, t_mm, k, 'all'|'die'|'split'); 'split' = full area except the x-gap
    split_gap=(x0, x1) mm (used for the ceramic-free variant: high-/low-side Cu spreaders are separate conductors)."""
    layers = layers or LAYERS
    nx, ny = int(round(Lx / dxy)), int(round(Ly / dxy))
    xc = (np.arange(nx) + 0.5) * dxy
    yc = (np.arange(ny) + 0.5) * dxy
    in_die = np.zeros((nx, ny), bool)
    for x0, x1 in DIES_X:
        for y0, y1 in DIES_Y:
            in_die |= np.outer((xc > x0) & (xc < x1), (yc > y0) & (yc < y1))
    dz, kz = [], []
    for name, t, k, where in layers:
        n = max(2, int(round(t * nz_per_mm)))
        for _ in range(n):
            dz.append(t / n)
            kz.append((k, where))
    nz = len(dz)
    dz = np.array(dz) * 1e-3
    d = dxy * 1e-3
    K = np.empty((nx, ny, nz))
    for kk, (k, where) in enumerate(kz):
        if where == "all":
            K[:, :, kk] = k
        elif where == "die":
            K[:, :, kk] = np.where(in_die, k, K_VOID)
        else:
            gap = (xc > split_gap[0]) & (xc < split_gap[1])
            K[:, :, kk] = np.where(gap[:, None], K_VOID, k)
    idx = np.arange(nx * ny * nz).reshape(nx, ny, nz)
    rows, cols, vals = [], [], []
    diag = np.zeros(nx * ny * nz)
    b = np.zeros(nx * ny * nz)

    def couple(i1, i2, G):
        rows.extend([i1.ravel(), i2.ravel()])
        cols.extend([i2.ravel(), i1.ravel()])
        vals.extend([-G.ravel(), -G.ravel()])
        np.add.at(diag, i1.ravel(), G.ravel())
        np.add.at(diag, i2.ravel(), G.ravel())

    A_xy = d * d
    # x and y neighbours (same layer): harmonic mean conductance
    Gx = 2 * K[:-1] * K[1:] / (K[:-1] + K[1:]) * (d * dz[None, None, :]) / d
    couple(idx[:-1], idx[1:], Gx)
    Gy = 2 * K[:, :-1] * K[:, 1:] / (K[:, :-1] + K[:, 1:]) * (d * dz[None, None, :]) / d
    couple(idx[:, :-1], idx[:, 1:], Gy)
    # z neighbours: series resistance of two half cells
    Rz = dz[None, None, :-1] / (2 * K[:, :, :-1] * A_xy) + dz[None, None, 1:] / (2 * K[:, :, 1:] * A_xy)
    couple(idx[:, :, :-1], idx[:, :, 1:], 1 / Rz)
    # bottom Robin (fluid at 0): conductance h in series with half cell
    Gb = 1 / (1 / (h_b * A_xy) + dz[0] / (2 * K[:, :, 0] * A_xy))
    np.add.at(diag, idx[:, :, 0].ravel(), Gb.ravel())
    # top flux into dies
    q = Q_die / 25e-6
    b[idx[:, :, -1][in_die]] = q * A_xy
    A = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(b.size,) * 2)
    A = A + sp.diags(diag)
    A = A.tocsr()
    if b.size < 400_000:
        T = spla.spsolve(A.tocsc(), b)
    else:                                     # large grids: Jacobi-preconditioned CG (SPD matrix)
        Minv = sp.diags(1 / A.diagonal())
        T, info = spla.cg(A, b, M=Minv, rtol=1e-10, maxiter=20000)
        assert info == 0, f"CG did not converge ({info})"
    T = T.reshape(nx, ny, nz)
    top = T[:, :, -1]
    dies = []
    for x0, x1 in DIES_X:
        for y0, y1 in DIES_Y:
            m = np.outer((xc > x0) & (xc < x1), (yc > y0) & (yc < y1))
            dies.append(top[m].max())
    Qtot = 6 * Q_die
    Qbot = float((Gb * T[:, :, 0]).sum())
    return dict(Tmax_dies=dies, R_fd=max(dies) * 25e-6 / Q_die * 1e6, R_fd_min=min(dies) * 25e-6 / Q_die * 1e6,
                energy_err=(Qbot - Qtot) / Qtot, n=b.size,
                q_base=Gb * T[:, :, 0] / A_xy, xc_mm=xc, yc_mm=yc)      # heat flux into the coolant per base area [W/m^2]


if __name__ == "__main__":
    sys.path.insert(0, __file__.rsplit("/", 1)[0])
    import model as M
    h_b = float(sys.argv[1]) if len(sys.argv) > 1 else None
    if h_b is None:
        import json, os
        r = json.load(open(os.path.join(projpaths.ROOT, "results", "phase1", "inverter_deprecated", "phase1.json")))
        h_b = r["best"]["A"]["hb"]
        R_model = r["best"]["A"]["Rcond"] + r["best"]["A"]["Rconv"]
    else:
        Rc, A_fp = M.conduction(M.stack.DBC_STACK)
        R_model = Rc + M.A_DIE / (h_b * M.plate_eff_area(h_b, A_fp, 0.8e-3)) * 1e6
    print(f"h_b = {h_b:.0f} W/m2K; lumped model R''(cond+conv) = {R_model:.2f} mm2K/W")
    for dxy, nz in ((0.5, 4), (0.25, 6), (0.125, 10)):
        s = solve(h_b, dxy, nz)
        print(f"FD dxy={dxy} mm ({s['n']} cells): R''_j-f max die = {s['R_fd']:.2f}, min die = {s['R_fd_min']:.2f} "
              f"mm2K/W; energy balance err {100 * s['energy_err']:+.3f}%; model/FD = {R_model / s['R_fd']:.3f}")


def ceramic_free_layers(t_s_mm):
    """Moreno-style: dies sintered on a Cu spreader (no ceramic); high-/low-side spreaders split by a 2 mm gap."""
    return [("Cu spreader", t_s_mm, 383.5, "split"), ("Ag sinter", 0.05, 247.0, "die"), ("SiC", 0.18, 300.0, "die")]
