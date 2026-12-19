"""Could the gyroid TPMS lattice of Kemerli et al. 2025 replace A's pin bank on the ceramic-free Cu track? (user Q, 2026-11-09)

Paper: refs/Kemerli-Moreno_2025_JHMT_TPMS-gyroid-lattice-AC110-dielectric-cooling.pdf
    (ASME J. Heat Mass Transfer 147:111501, doi:10.1115/1.4069386). Cu gyroid, 10 x 10 x 4 mm per device, unit cell
    1.8 mm (abstract: periodic width 1.6 mm), porosity graded 0.5 (base) -> 0.8 (top); AC-110 at 70 C (Table 1:
    rho 783, cp 2326, k 0.134); 0.4 mm Cu spreader; q = 50 W/cm2; laminar CFD (Fluent), validated against Deng et al.
    (features ~500 um, max dev 9.1 %). h = q / (T_s - T_in) (Eq. 7, base area, inlet-referenced).
    Table 3, parallel flow at 0.4 m/s (selected mesh): h 31,619 W/m2K, pumping power 3.4292e-3 W per 1.8 mm x 10 mm cell.

Checks:
1. Passage size vs the D9 rule (>= 1 mm, DOE particle size): largest sphere that can pass through the uniform gyroid
   (level-set sin X cos Y + sin Y cos Z + sin Z cos X, solid on the high side), at porosity 0.5 and 0.8, for 1.6 and
   1.8 mm cells. Method: Euclidean distance transform of the fluid on a 3x3x3 periodic tile; bisection on the radius r
   for which {distance >= r} still percolates through the tile in x.
2. Same flow per unit width: Kemerli's 0.4 m/s x 4 mm vs A's 3.33 L/min over 34 mm. Convert their inlet-referenced h to
   a base-of-lattice h vs local bulk (remove the 0.4 mm spreader and half the coolant rise over 10 mm).
3. What-if for track A: T_j,max of A + ceramic-free 3 mm Cu with that h_b, same FD solver and coolant-heating term as
   calc/phase1/inverter_deprecated/pr1_qa_checks.py (FD.solve, phase1_fd.json fluid_K). Not a design: lattice conduction, 30 mm lane length and the
   die heat flux (453 vs 50 W/cm2) are not modelled.
Writes results/phase1/inverter_deprecated/tpms_check.json. Run: .venv/bin/python calc/phase1/inverter_deprecated/tpms_check.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import numpy as np
from scipy import ndimage
import fd_conduction as FD

ROOT = projpaths.ROOT
FDJ = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase1_fd.json")))
hb_A = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase1.json")))["best"]["A"]["hb"]
Q, A, T_IN = 113.0, 25e-6, 65.0


def max_passing_sphere(porosity, cell_mm, n=40, tiles=3):
    """Diameter [mm] of the largest sphere that can travel through a uniform gyroid in x (periodic)."""
    x = np.linspace(0, 2 * np.pi * tiles, n * tiles, endpoint=False)
    X, Y, Z = np.meshgrid(x, x, x, indexing="ij")
    f = np.sin(X) * np.cos(Y) + np.sin(Y) * np.cos(Z) + np.sin(Z) * np.cos(X)
    c = np.quantile(f, porosity)                  # fluid where f <= c, so fluid fraction = porosity
    fluid = f <= c
    dist = ndimage.distance_transform_edt(fluid) * cell_mm / n     # mm to the nearest solid
    lo, hi = 0.0, dist.max()
    for _ in range(25):
        r = 0.5 * (lo + hi)
        lab, _ = ndimage.label(dist >= r)
        spans = np.intersect1d(lab[0][lab[0] > 0], lab[-1][lab[-1] > 0]).size > 0
        lo, hi = (r, hi) if spans else (lo, r)
    return 2 * lo, 2 * dist.max()


if __name__ == "__main__":
    passage = {}
    for por in (0.5, 0.8):
        for cell in (1.6, 1.8):
            d_pass, d_max = max_passing_sphere(por, cell)
            passage[f"phi={por},a={cell}mm"] = dict(d_pass_mm=d_pass, d_inscribed_max_mm=d_max)

    # 2. Kemerli parallel flow at 0.4 m/s, converted to h_b vs local bulk
    q, hK, L, H, W = 50e4, 31619.0, 10e-3, 4e-3, 1.8e-3
    rho, cp, k_cu, t_sp = 783.0, 2326.0, 387.6, 0.4e-3
    flow_per_width_K = 0.4 * H                       # m2/s
    flow_per_width_A = (10 / 3 / 60e3) / 34e-3
    dT_s = q / hK
    dT_bulk_mean = 0.5 * q * L / (rho * cp * flow_per_width_K)
    dT_sp = q * t_sp / k_cu
    hb_K = q / (dT_s - dT_bulk_mean - dT_sp)
    dp_K = 3.4292e-3 / (0.4 * H * W)                  # Pa over 10 mm

    # 3. what-if T_j for A + ceramic-free 3 mm with h_b from Kemerli (and two derated values)
    fluid_K = FDJ["A"]["fluid_K"]
    whatif = {}
    for label, hb in (("A pins (baseline)", hb_A), ("gyroid, Kemerli-level", hb_K), ("gyroid -25 %", 0.75 * hb_K)):
        s = FD.solve(hb, 0.5, 4, layers=FD.ceramic_free_layers(3.0), split_gap=(14.0, 16.0))
        whatif[label] = dict(hb=hb, Tj_fd=T_IN + fluid_K + Q * s["R_fd"] * 1e-6 / A)

    out = dict(passage=passage, kemerli=dict(flow_per_width_K=flow_per_width_K, flow_per_width_A=flow_per_width_A,
               dT_s=dT_s, dT_bulk_mean=dT_bulk_mean, dT_spreader=dT_sp, hb_equiv=hb_K, hb_ratio_to_A=hb_K / hb_A,
               dp_Pa_per_10mm=dp_K), whatif_A_CF3=whatif)
    json.dump(out, open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "tpms_check.json"), "w"), indent=1)

    for key, d in passage.items():
        print(f"gyroid {key}: largest passing sphere {d['d_pass_mm']:.2f} mm (largest inscribed {d['d_inscribed_max_mm']:.2f} mm)")
    print(f"flow per width: Kemerli {flow_per_width_K * 1e3:.3f} vs A {flow_per_width_A * 1e3:.3f} L/(s m)")
    print(f"Kemerli h {hK:.0f} -> h_b vs local bulk {hb_K:.0f} W/m2K (x{hb_K / hb_A:.2f} of A {hb_A:.0f}); "
          f"dT_s {dT_s:.2f}, bulk {dT_bulk_mean:.2f}, spreader {dT_sp:.2f} K; dp {dp_K:.0f} Pa per 10 mm")
    for label, d in whatif.items():
        print(f"A + CF 3 mm, {label}: h_b {d['hb']:.0f} -> T_j,max {d['Tj_fd']:.1f} C")
