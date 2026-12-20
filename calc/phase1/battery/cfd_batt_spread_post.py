"""Post-process the batt_spread_* CFD cases (tools/phase1/battery/cfd_case_batt_spread.py) against the Hele-Shaw model.

Per case: gap-averaged velocity (z-integrated over the half gap, on a 1 mm grid), outlet flux profile at y = 126 mm,
jet penetration on the slot centreline, stagnant area, oil and cell-face temperature (uniform wall flux), slot
pressure drop (supply plenum to outlet) and the slot law.  Core estimate: the CFD gap-averaged flux field is made
divergence-free on the grid of gap_spread_model.py (same slot inflow) and drives its model B (oil + two half cells,
in-plane conduction, film h = 7.54 k / 2g) for 600 s from 30 C.  The CFD wall film is therefore NOT used in the core.
Output: results/phase1/battery/cfd_batt_spread.json and batt_spread_fields.npz (for the figure).
Run: .venv/bin/python calc/phase1/battery/cfd_batt_spread_post.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import re
from pathlib import Path

import numpy as np
import scipy.sparse as sp
from scipy.interpolate import RegularGridInterpolator
from scipy.sparse.linalg import splu

import gap_spread_model as H
from batt_manifold import slot_dp
from cfdpaths import cfd_glob

D = 1.0e-3          # model grid
F_WEAK = 0.93       # weakest-gap flow fraction of the redesigned manifolds (batt_inlet_search.py: 0.928-0.959)


def internal(path, n):
    """internalField of an ascii OpenFOAM field, shape (n,) or (n, 3)."""
    t = Path(path).read_text()
    i = t.index("internalField")
    head = t[i:i + 200]
    if "nonuniform" not in head:
        v = np.array(re.findall(r"[-+\d.eE]+", head.split("uniform", 1)[1].split(";")[0]), float)
        return np.tile(v, (n, 1)) if v.size == 3 else np.full(n, v[0])
    vec = "List<vector>" in head
    i = t.index("(", i)
    body = t[i + 1:t.index("\n)", i)]
    a = np.array(body.replace("(", " ").replace(")", " ").split(), float)
    return a.reshape(-1, 3) if vec else a


def load(case):
    times = sorted((int(d) for d in os.listdir(case) if d.isdigit() and d != "0"))
    t = Path(case) / str(times[-1])
    C = internal(t / "C", 0) * 1e3      # mm
    n = len(C)
    T = internal(t / "T", n)
    Uf = Path(case) / str(times[-1])
    U = internal(Uf / "U", n)
    return times[-1], C, U, T


def plane(C, val):
    """Values on the tensor (x, y, z) cell-centre set of the gap (0 < y < 126 mm): x, y, z, array [ny, nx, nz]."""
    m = (C[:, 1] > 0) & (C[:, 1] < H.L * 1e3) & (C[:, 2] > 0)
    x, ix = np.unique(np.round(C[m, 0], 3), return_inverse=True)
    y, iy = np.unique(np.round(C[m, 1], 3), return_inverse=True)
    z, iz = np.unique(np.round(C[m, 2], 6), return_inverse=True)
    out = np.full((len(y), len(x), len(z)), np.nan)
    out[iy, ix, iz] = val[m]
    assert not np.isnan(out).any(), "gap cells are not a tensor grid"
    return x * 1e-3, y * 1e-3, z * 1e-3, out


def dz_of(z):
    """Cell heights from cell centres of the half gap (first face at 0, last at 1 mm)."""
    f = [0.0]
    for c in z:
        f.append(2 * c - f[-1])
    assert abs(f[-1] - 1e-3) < 5e-6, f
    return np.diff(f)


def heat_model(g, x, y, ux, uy, Q, t_end):
    """Model B on the CFD flux field: interpolate, project to divergence-free, march to t_end."""
    def interp(a):
        return RegularGridInterpolator((y, x), a, bounds_error=False, fill_value=None)

    def at(f, yy, xx):
        P = np.stack(np.broadcast_arrays(np.clip(yy, y[0], y[-1]), np.clip(xx, x[0], x[-1])), -1)
        return f(P).ravel()

    iu, iv = interp(ux), interp(uy)
    xf = np.arange(1, g.nx) * g.dx
    yf = np.arange(1, g.ny) * g.dy
    fx = at(iu, g.y[:, None], xf[None, :]) * H.G * g.dy
    fy = at(iv, yf[:, None], g.x[None, :]) * H.G * g.dx
    fo = at(iv, np.array([[H.L]]), g.x[None, :]) * H.G * g.dx
    fo *= g.q / fo.sum()
    div = g.qin.copy()                        # inflow - outflow per cell
    np.add.at(div, g.ex[0], -fx)
    np.add.at(div, g.ex[1], fx)
    np.add.at(div, g.ey[0], -fy)
    np.add.at(div, g.ey[1], fy)
    div[g.top] -= fo
    cx, cy = g.dy / g.dx, g.dx / g.dy
    A = (g.lap(cx, cy) + sp.csr_matrix(([1e-12], ([0], [0])), (g.n, g.n))).tocsc()   # pinned potential
    assert abs(div.sum()) < 1e-6 * g.q
    phi = splu(A).solve(div)
    fx = fx + cx * (phi[g.ex[0]] - phi[g.ex[1]])
    fy = fy + cy * (phi[g.ey[0]] - phi[g.ey[1]])
    f = (fx, fy, fo)
    To, Ts = g.heat(f, Q, "cell", t_end)
    return H.temps(g, Q, To, Ts), To


def one(case):
    meta = json.loads((Path(case) / "case_meta.json").read_text())
    name = Path(case).name
    it, C, U, T = load(case)
    vol = internal(Path(case) / str(it) / "V", len(C))
    x, y, z, u = plane(C, U[:, 0])
    v = plane(C, U[:, 1])[3]
    To = plane(C, T)[3]
    dz = dz_of(z)
    ubar, vbar = (a @ dz / dz.sum() for a in (u, v))          # gap average (symmetry)
    q = meta["q_gap_m3s"]
    um = q / (H.W * H.G)
    dx = np.gradient(x)
    dy = np.gradient(y)
    area = np.outer(dy, dx)
    # outlet profile at y = 126 mm (last cell row) as flux density / mean
    dens = vbar[-1] / um
    share = []
    edges = np.concatenate(([0], 0.5 * (x[1:] + x[:-1]), [H.W]))
    w = np.diff(edges) * vbar[-1]
    for a in range(10):
        m = (x >= a * H.W / 10) & (x < (a + 1) * H.W / 10)
        share.append(float(w[m].sum() / w.sum()))
    out = dict(mesh=meta["mesh"], inlet=meta["inlet"], flow=meta["flow"], cells=meta["cells"], iterations=it,
               mass_balance=float(2 * H.G / 2 * w.sum() / q), outlet_share_10bins=[round(s, 4) for s in share],
               outlet_flux_min_over_mean=float(dens.min()), outlet_flux_max_over_mean=float(dens.max()),
               area_below_10pct=float(area[np.hypot(ubar, vbar) < 0.1 * um].sum() / area.sum()))
    # jet on the first slot's centreline, mid gap
    xs = meta["slot_centres_mm"][0] * 1e-3
    vc = np.array([np.interp(xs, x, v[j, :, -1]) for j in range(len(y))])
    v_slot = q / len(meta["slot_centres_mm"]) / (meta["slot_side_mm"] * 1e-3) ** 2
    for frac in (0.1, 0.01):
        below = np.nonzero((vc < frac * v_slot) & (y > 1.5e-3))[0]
        out[f"jet_height_mm_v_{int(frac * 100)}pct"] = float(y[below[0]] * 1e3) if below.size else H.L * 1e3
    out["centreline_v_over_mean"] = {f"{h}mm": float(np.interp(h * 1e-3, y, vc) / um) for h in (10, 30, 63, 100, 125)}
    # temperatures, 71.3 kW uniform flux; linear in Q
    dT = To - (meta["T_in_K"])
    face = dT[:, :, 0] + meta["q_face_W_m2"] * z[0] / meta["k"]
    scale = {"71.3kW": 1.0, "33.3kW": 33.3 / 71.3} if meta["flow"] == "fc" else {"4.05kW": 4.05 / 71.3}
    out["steady_uniform_flux_rise_K"] = {k: dict(oil_cell_max=float(dT.max() * s), oil_gapmean_max=float((dT @ dz / dz.sum()).max() * s),
                                                 face_max=float(face.max() * s),
                                                 face_area_mean=float((face * area).sum() / area.sum() * s))
                                         for k, s in scale.items()}
    oil_out = float((dT[-1] * v[-1]) @ dz @ np.diff(edges) / (v[-1] @ dz @ np.diff(edges)))
    Q_gap = 71.3e3 / H.N_GAPS
    out["energy_balance"] = oil_out / (Q_gap / (meta["rho"] * meta["cp"] * q))
    # slot pressure drop: supply plenum (p/rho at the inlet patch) to the outlet (p = 0)
    fn = [f for f in Path(case, "postProcessing").glob("p_inlet*/*/surfaceFieldValue.dat")]
    pin = [np.loadtxt(f)[-200:, 1] for f in fn]
    out["slot_dp_cfd_Pa"] = float(np.mean([a.mean() for a in pin]) * meta["rho"])
    out["slot_dp_cfd_swing"] = float(max(np.ptp(a) / abs(a.mean()) for a in pin))
    s = meta["slot_side_mm"] * 1e-3
    out["slot_dp_law_Pa"] = float(slot_dp(q / len(meta["slot_centres_mm"]), (s, s)))
    if meta["inlet"].startswith("chamber"):
        out["slot_dp_law_Pa"] += float(slot_dp(q, ((meta.get("r_side_mm") or 1.6) * 1e-3,) * 2))
    # 600 s core with model B on this flow field
    cases = dict(fc_bound=71.3e3, fc_model=33.3e3) if meta["flow"] == "fc" else {}
    slots = [(c * 1e-3, meta["slot_side_mm"] * 1e-3, meta["slot_side_mm"] * 1e-3) for c in meta["slot_centres_mm"]]
    g = H.Gap(slots, q, D)
    if meta["inlet"].startswith("chamber"):          # measured flow of each exit (from the velocity in its 1 mm duct)
        ex = []
        for xc, s_, _ in slots:
            m = (np.abs(C[:, 0] - xc * 1e3) < s_ * 5e2) & (C[:, 1] > -1) & (C[:, 1] < 0)
            ex.append(float(np.average(U[m, 1], weights=vol[m]) * s_ * s_))
        ex = np.array(ex)
        assert abs(ex.sum() / q - 1) < 0.12, ex.sum() / q      # cell-centre velocities in a coarse 1 mm duct: fractions only
        out["exit_flow_over_mean"] = (ex / ex.mean()).round(3).tolist()
        for (xc, s_, _), e in zip(slots, ex):          # redistribute the model's inflow accordingly
            g.qin[: g.nx][np.abs(g.x - xc) < s_] *= e / ex.mean()
        g.qin *= q / g.qin.sum()
    b = {k: heat_model(g, x, y, ubar, vbar, Qp / H.N_GAPS, 600) for k, Qp in cases.items()}
    out["core_600s"] = {k: t[0]["core_max"] for k, t in b.items()}
    if meta["flow"] == "drive":
        b["drive"] = heat_model(g, x, y, ubar, vbar, 4.05e3 / H.N_GAPS, None)
        out["core_steady_drive"] = b["drive"][0]["core_max"]
    if meta["inlet"] in ("five", "chamber", "chamberoff", "chamberbig"):    # weakest gap of the pack (network MC p5 at 120 L/min)
        gw = H.Gap(slots, F_WEAK * q, D)
        gw.qin = F_WEAK * g.qin
        out["core_600s_weakest_gap"] = {k: heat_model(gw, x, y, F_WEAK * ubar, F_WEAK * vbar, Qp / H.N_GAPS, 600)[0]["core_max"]
                                        for k, Qp in cases.items()}
    To_B = b["fc_model" if meta["flow"] == "fc" else "drive"][1].reshape(g.ny, g.nx) - H.T_IN
    # Hele-Shaw on the same grid
    f = g.flow()
    hs_dens = f[2] / g.dx / (g.q / H.W)
    hs = np.interp(x, g.x, hs_dens)
    out["outlet_profile_rms_vs_HeleShaw"] = float(np.sqrt(np.average((dens - hs) ** 2, weights=np.diff(edges))))
    out["hele_shaw"] = dict(min=float(hs_dens.min()), max=float(hs_dens.max()), **{
        f"core_600s_{k}": H.temps(g, Qp / H.N_GAPS, *g.heat(f, Qp / H.N_GAPS, "cell", 600))["core_max"] for k, Qp in cases.items()})
    mid = dict(x=x, y=y, speed=np.hypot(u[:, :, -1], v[:, :, -1]), face=face, dens=dens, hs=hs, um=um, xB=g.x, yB=g.y, riseB=To_B,
               face_show=face * (1.0 if meta["flow"] == "fc" else 4.05 / 71.3))
    return name, out, mid


def used_cases(verbose=False):
    out = []
    for case in cfd_glob("batt_spread_*"):
        if not Path(case, "run.out").is_file() or not Path(case, "run.out").read_text().rstrip().endswith("DONE"):
            if verbose:
                print("skip (not finished)", Path(case).name)
            continue
        if Path(case).name == "batt_spread_centre_fc_c":      # steady solver did not converge; use ..._ct
            continue
        out.append(case)
    return out


def main():
    res, fields = {}, {}
    for case in used_cases(verbose=True):
        name, out, mid = one(case)
        res[name] = out
        fields.update({f"{name}/{k}": v for k, v in mid.items()})
        print(name, json.dumps(out), flush=True)
    projpaths.dump(res, os.path.join(projpaths.ROOT, "results", "phase1", "battery", "cfd_batt_spread.json"))
    np.savez_compressed(os.path.join(projpaths.ROOT, "results", "phase1", "battery", "batt_spread_fields.npz"), **fields)


if __name__ == "__main__":
    import cfdpaths; cfdpaths.need_solver_output("results/phase1/battery/cfd_batt_spread.json", "battery")   # public release: no solver output, keep the stored result
    def last_time(c):                                       # the folder load() reads C, T, U from
        t = [int(d) for d in os.listdir(c) if d.isdigit() and d != "0"]
        return Path(c, str(max(t))) if t else None
    no_fields = [Path(c).name for c in used_cases()
                 if not (last_time(c) and all((last_time(c) / f).is_file() for f in ("C", "T", "U")))]
    if no_fields:
        cfdpaths.keep_stored("results/phase1/battery/cfd_batt_spread.json and batt_spread_fields.npz",
                             f"field data (<time>/C, T, U) in {len(no_fields)} batt_spread_* cases ({', '.join(no_fields[:3])}, ...)",
                             "rerun the cases with OpenFOAM (tools/phase1/battery/cfd_case_batt_spread.py, then Allrun); the fields are not in git or the release")
    main()
