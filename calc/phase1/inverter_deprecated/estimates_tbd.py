"""Provisional analytical estimates for the values that wait on CFD (shown as "value (TBD)" until the CFD replaces them).
User 11-09: "isn't there an analytical method ... whether the error rate is high or not".

1. Gyroid lattice F (F1_val, F1, F2): 1-D porous-fin model across the lattice height z (graded porosity 0.5 -> 0.8).
   Solid: effective conductivity k_se = k_Cu (1 - phi)/k_div (k_div = 3: open-cell foam rule (Lemlich); 2 central;
   1.5 upper). Fluid side: local interstitial h from Nu_dh = C Re_dh^m Pr^(1/3) (m = 0.6 as the Wakao & Kaguei packed-bed
   correlation; 0.5 and 0.7 as bounds), d_h = 4 phi / S_v, S_v = s(phi)/a with s(phi) the gyroid surface area per unit
   cell from marching cubes (3.09 at phi = 0.5, the known minimal-gyroid value), superficial velocity distributed over z
   like a Kozeny-Carman permeability phi^3/S_v^2. d/dz(k_se dT/dz) = h S_v T, T(0) = 1, adiabatic top; h_b = base heat
   flux (+ the open base fraction phi h). C is calibrated so that the model gives Kemerli's converted h_b = 34,628 W/m2K
   (calc/phase1/inverter_deprecated/tpms_check.py; cell 1.6 mm as chosen by the user, 4 mm, 0.4 m/s, their AC-110 properties at 70 C). F1 then only
   differs in properties/velocity; F2 (a = 2.5 mm) follows from the scaling. Error: the calibration inherits Kemerli's
   +/-9 % and the cell-size ambiguity (1.6 vs 1.8 mm); the a-scaling depends on m and k_div (range printed).
   Delta p: Ergun split of Kemerli's 1,191 Pa per 10 mm (viscous ~ mu U / a^2, inertial ~ rho U^2 / a), scaled.
   T_j,max on A + ceramic-free Cu 3 mm with the same FD solve and coolant term as calc/phase1/inverter_deprecated/tpms_check.py.
2. E3/E5 die-band flow: 2-D depth-averaged Darcy flow in the pin bank of the half module (x 0-15, y 17-34 mm), uniform
   injection over the slot segments, outlet strips x < 0.5 and > 14.5 mm at p = 0, no flux elsewhere. Pin bank K from
   Happel's cell model for flow across cylinders (solid fraction 0.403); the pin-free 3 mm strip under the slot either as
   an open gap (Hele-Shaw K = H^2/12: flow spreads freely along the strip, lower bound of concentration) or with the pin
   K (the jet's momentum keeps the flow in the band, upper bound). Gives the position of the die-band velocity between
   the two correlation bounds (0 = spread over the lane, 1 = kept over the bands) and the channel-zone CHF margin at
   40 K, as calc/phase1/inverter_deprecated/cfd_E3_post.py does with the CFD flows. Inertia (jet momentum, Forchheimer) is neglected.
Writes results/phase1/inverter_deprecated/estimates_tbd.json. Run: .venv/bin/python calc/phase1/inverter_deprecated/estimates_tbd.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import math
import os
import numpy as np
from scipy.linalg import solve_banded
from scipy.optimize import brentq
from scipy.sparse import lil_matrix
from scipy.sparse.linalg import spsolve
from skimage import measure
import fluids
import fd_conduction as FD
import e2_hybrid_chf as E

ROOT = projpaths.ROOT
J = lambda n: json.load(open(projpaths.res(n + ".json")))
TP, FDJ, E34, E5 = J("tpms_check"), J("phase1_fd"), J("e3_e4_slots"), J("e5_height")
K_CU = 383.5

# ------------------------------------------------------------------ 1. gyroid porous fin
n = 96
x = np.linspace(0, 2 * np.pi, n + 1)
X, Y, Z = np.meshgrid(x, x, x, indexing="ij")
f = np.sin(X) * np.cos(Y) + np.sin(Y) * np.cos(Z) + np.sin(Z) * np.cos(X)
fs = np.sort(f[:-1, :-1, :-1].ravel())
PHI = np.linspace(0.40, 0.90, 11)
S_CELL = []
for ph in PHI:
    v, fc, _, _ = measure.marching_cubes(f, level=np.interp(ph, np.linspace(0, 1, fs.size), fs), spacing=(1 / n,) * 3)
    S_CELL.append(measure.mesh_surface_area(v, fc))
s_of = lambda ph: np.interp(ph, PHI, S_CELL)


def hb_lattice(a, H, U, p, C, m=0.6, kdiv=2.0, phi=(0.5, 0.8), N=400):
    z = np.linspace(0, H, N + 1)
    ph = phi[0] + (phi[1] - phi[0]) * z / H
    Sv = s_of(ph) / a
    dh = 4 * ph / Sv
    Kp = ph ** 3 / Sv ** 2
    Uz = U * Kp / Kp.mean()
    Re = p["rho"] * (Uz / ph) * dh / p["mu"]
    Pr = p["mu"] * p["cp"] / p["k"]
    hw = C * p["k"] / dh * Re ** m * Pr ** (1 / 3)
    hv = hw * Sv
    ks = K_CU * (1 - ph) / kdiv
    dz = H / N
    kf = 0.5 * (ks[1:] + ks[:-1])                       # face conductivities i+1/2
    ab = np.zeros((3, N))                               # unknowns theta_1..theta_N (theta_0 = 1)
    rhs = np.zeros(N)
    for i in range(1, N + 1):
        r = i - 1
        kw = kf[i - 1]
        ke = kf[i] if i < N else 0.0
        if i == N:
            kw *= 2                                     # half cell at the adiabatic top
        ab[1, r] = -(kw + ke) - hv[i] * dz ** 2
        if i < N:
            ab[0, r + 1] = ke
        if i > 1:
            ab[2, r - 1] = kw
        else:
            rhs[r] -= kw * 1.0
    th = np.concatenate([[1.0], solve_banded((1, 1), ab, rhs)])
    q_fin = ks[0] * (3 * th[0] - 4 * th[1] + th[2]) / (2 * dz)
    return q_fin + ph[0] * hw[0]


KEM = dict(rho=783.0, cp=2326.0, k=0.134, mu=0.0034)
p65 = fluids.ac110(65.0)
U_A = (10 / 3 / 60000) / (34e-3 * 4e-3)
target = TP["kemerli"]["hb_equiv"]
fluid_K = FDJ["A"]["fluid_K"]


def tj(hb):
    s = FD.solve(hb, 0.5, 4, layers=FD.ceramic_free_layers(3.0), split_gap=(14.0, 16.0))
    return 65.0 + fluid_K + 113.0 * s["R_fd"] * 1e-6 / 25e-6


gy = {}
for m in (0.5, 0.6, 0.7):
    for kdiv in (3.0, 2.0, 1.5):
        C = brentq(lambda c: hb_lattice(1.6e-3, 4e-3, 0.4, KEM, c, m, kdiv) - target, 1e-4, 1e3)
        hb1 = hb_lattice(1.6e-3, 4e-3, U_A, p65, C, m, kdiv)
        hb2 = hb_lattice(2.5e-3, 4e-3, U_A, p65, C, m, kdiv)
        C18 = brentq(lambda c: hb_lattice(1.8e-3, 4e-3, 0.4, KEM, c, m, kdiv) - target, 1e-4, 1e3)
        val16 = hb_lattice(1.6e-3, 4e-3, 0.4, KEM, C18, m, kdiv) / target   # if the paper's cell was 1.8 mm
        gy[f"m{m}_k{kdiv}"] = dict(C=C, hb_F1=hb1, hb_F2=hb2, F1val_factor_if_paper_1p8=val16)
cen = gy["m0.6_k2.0"]
rng = lambda key: (min(v[key] for v in gy.values()), max(v[key] for v in gy.values()))

# Ergun split of Kemerli's dp (1,191 Pa per 10 mm at 0.4 m/s, mean porosity 0.65)
eps = 0.65
Sv_K = s_of(eps) / 1.6e-3
dp_K = 3.4292e-3 / (0.4 * 4e-3 * 1.8e-3)
d_p = 6 * (1 - eps) / Sv_K
r_in = 1.75 * (KEM["rho"] * 0.4 * d_p / KEM["mu"]) / (150 * (1 - eps))
wv, wi = 1 / (1 + r_in), r_in / (1 + r_in)
dp_of = lambda a, U, p, L: dp_K * L / 10e-3 * (wv * (p["mu"] * U / (KEM["mu"] * 0.4)) * (1.6e-3 / a) ** 2
                                               + wi * (p["rho"] * U ** 2 / (KEM["rho"] * 0.4 ** 2)) * (1.6e-3 / a))
F = dict(
    F1_val=dict(h_K=31619.0, h_K_if_paper_cell_1p8=31619.0 * cen["F1val_factor_if_paper_1p8"], dp=dp_K),
    F1=dict(h_b=cen["hb_F1"], h_b_range=rng("hb_F1"), Tj=tj(cen["hb_F1"]), dp_lane=dp_of(1.6e-3, U_A, p65, 30e-3)),
    F2=dict(h_b=cen["hb_F2"], h_b_range=rng("hb_F2"), Tj=tj(cen["hb_F2"]), Tj_range=(tj(rng("hb_F2")[1]), tj(rng("hb_F2")[0])),
            dp_lane=dp_of(2.5e-3, U_A, p65, 30e-3)),
    ergun_inertial_share=wi, sensitivity=gy)
hbA_cfd, hbA_model = J("cht_check")["real"]["h_b"], J("phase1")["best"]["A"]["hb"]
for k in ("F1", "F2"):
    F[k]["ratio_to_A_cfd"] = F[k]["h_b"] / hbA_cfd
    F[k]["ratio_to_A_model"] = F[k]["h_b"] / hbA_model          # like for like: model estimate vs A's model h_b


# ------------------------------------------------------------------ 2. Darcy spreading in the E3/E5 pin bank
def band_position(H, open_strip, dxm=0.1e-3):
    nx, ny = int(round(15e-3 / dxm)), int(round(17e-3 / dxm))
    xc = (np.arange(nx) + 0.5) * dxm
    yc = 17e-3 + (np.arange(ny) + 0.5) * dxm
    phs = math.pi * 1e-3 ** 2 / (3e-3 * 3e-3 * math.sqrt(3) / 2)          # solid fraction of the M2 pin bank
    K_pin = 1e-6 * (-math.log(phs) - (1 - phs ** 2) / (1 + phs ** 2)) / (8 * phs)
    K = np.full((nx, ny), K_pin)
    if open_strip:
        K[np.abs(xc - 7e-3) < 1.5e-3, :] = H ** 2 / 12
    inb = np.zeros(ny, bool)
    for y0, y1 in ((17e-3, 19.5e-3), (22.04e-3, 27.04e-3)):
        inb |= (yc > y0) & (yc < y1)
    src = np.outer(np.abs(xc - 7e-3) <= 0.5e-3, inb).astype(float)
    src /= src.sum()
    out = (xc < 0.5e-3) | (xc > 14.5e-3)
    idx = lambda i, j: i * ny + j
    A = lil_matrix((nx * ny, nx * ny))
    b = np.zeros(nx * ny)
    for i in range(nx):
        for j in range(ny):
            r = idx(i, j)
            if out[i]:
                A[r, r] = 1.0
                continue
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ii, jj = i + di, j + dj
                if 0 <= ii < nx and 0 <= jj < ny:
                    t = 2 * K[i, j] * K[ii, jj] / (K[i, j] + K[ii, jj])
                    A[r, r] += t
                    A[r, idx(ii, jj)] -= t
            b[r] = src[i, j]
    p = spsolve(A.tocsr(), b).reshape(nx, ny)
    res = {}
    for side, xf in (("R", 9.5e-3), ("L", 4.5e-3)):
        i = int(round(xf / dxm))                                           # face between cells i-1 and i
        t = 2 * K[i - 1] * K[i] / (K[i - 1] + K[i])
        flux = t * (p[i - 1] - p[i]) * (1 if side == "R" else -1)
        full = flux.sum()
        for nm, (y0, y1), w in (("mid", (17e-3, 19.5e-3), 2.5e-3), ("out", (22.04e-3, 27.04e-3), 5e-3)):
            sel = (yc > y0) & (yc < y1)
            res[f"{side}_{nm}"] = (flux[sel].sum() / w) / (full / 17e-3)          # band velocity / lane-average velocity
    ratio = min(res.values())
    pos = (ratio - 1) / (17 / 7.5 - 1)
    return dict(ratio_min=ratio, position=pos, ratios=res)


Qv = 10 / 3 / 60000
dT_bulk = E.Q_MOD / (Qv * E.rf * E.cp)
Ests = {}
for H_mm in (6, 4):
    H = H_mm * 1e-3
    if H_mm == 6:
        q_out, wet = E34["variants"]["E3"]["q_peak_outside"], E.pk["CF3"]["wet"]
    else:
        c = [c for c in E5["cases"] if abs(c["H"] - 4e-3) < 1e-9 and c["t_s"] == 3.0][0]
        q_out, wet = c["q_out"], c["wet"]
        c7 = [c for c in E5["cases"] if abs(c["H"] - 4e-3) < 1e-9 and c["t_s"] == 6.0][0]   # E7: same flow field
        q7 = c7["q_out"]
    U34, U15 = (Qv / 4) / (H * 34e-3), (Qv / 4) / (H * 15e-3)
    D_ch = 2 * H * 34e-3 / (H + 34e-3)
    est = {}
    for case, open_strip in (("open_strip", True), ("pins_to_slot", False)):
        bp = band_position(H, open_strip)
        U = U34 + bp["position"] * (U15 - U34)
        bp["margin40"] = E.chf_ch(U, max(40 - dT_bulk, 0), 7e-3, D_ch) / (q_out * wet)
        if H_mm == 4:
            bp["margin40_E7"] = E.chf_ch(U, max(40 - dT_bulk, 0), 7e-3, D_ch) / (q7 * c7["wet"])
        est[case] = bp
    Ests[f"H{H_mm}"] = est

out = dict(gyroid=F, e3=Ests)
json.dump(out, open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "estimates_tbd.json"), "w"), indent=1)
print(f"gyroid s(phi) per cell at 0.5/0.65/0.8: {s_of(0.5):.3f}/{s_of(0.65):.3f}/{s_of(0.8):.3f}; Ergun inertial share {wi:.2f}")
print(f"F1_val: h_K 31619 (paper, 1.6 mm cell) or {F['F1_val']['h_K_if_paper_cell_1p8']:.0f} if the paper's cell was 1.8 mm; dp {dp_K:.0f} Pa")
for k in ("F1", "F2"):
    v = F[k]
    print(f"{k}: h_b {v['h_b']:.0f} (range {v['h_b_range'][0]:.0f}-{v['h_b_range'][1]:.0f}) W/m2K, x{v['ratio_to_A_model']:.2f} of A's model h_b, "
          f"T_j {v['Tj']:.1f} C, dp lane {v['dp_lane'] / 1e3:.2f} kPa" + (f", T_j range {v['Tj_range'][0]:.1f}-{v['Tj_range'][1]:.1f}" if k == "F2" else ""))
for k, est in Ests.items():
    for case, bp in est.items():
        print(f"{k} {case}: band/lane velocity {bp['ratio_min']:.2f} (bound 2.27), position {bp['position']:.2f}, margin at 40 K {bp['margin40']:.2f}"
              + (f", E7 (t_s 6 mm) {bp['margin40_E7']:.2f}" if "margin40_E7" in bp else ""))
