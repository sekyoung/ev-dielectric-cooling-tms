"""Post-processing for the BYD Short Blade 2.0 4.8 C fast-charge CFD suite.

Reads the 3 converged OpenFOAM cases in cfd/:
  1. batt_sb2_gap_fc   -- 1-gap immersion CHT (600 s frozenFlow transient, FF = 0.955, 120 L/min @ 30 C)
  2. batt_sb2_plate_fc -- bottom cold-plate CHT (600 s frozenFlow transient, FF = 0.955, 120 L/min @ 30 C)
  3. batt_sb2_row2d_fc -- 2-D row manifold (51 gaps, 1.5x1.5 mm slots, a2 = 5 mm, 120 L/min, simpleFoam)

Also evaluates the 4x51 Z/U pack map at 120 L/min using calc/phase1/battery/batt_manifold_sb2.py for comparison
with the 2-D row CFD and for the final pack thermal figure.
Writes results/phase1/battery/cfd_batt_sb2.json.
Run: .venv/bin/python calc/phase1/battery/cfd_batt_sb2_post.py
Check case (manual.md §3): .venv/bin/python calc/phase1/battery/cfd_batt_sb2_post.py --check-case /tmp/batt_sb2_gap_fc
  post-processes a copy of batt_sb2_gap_fc run elsewhere and compares it with the stored entry; writes nothing.
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import glob
import json
import os
import subprocess
import sys

import numpy as np

ROOT = projpaths.ROOT
import sys as _sys; _sys.path.insert(0, os.path.join(projpaths.ROOT, "calc")); from cfdpaths import cfd_case  # noqa: E402,E702  (cfd/<topic>/<case>, 11-25)
sys.path.insert(0, os.path.join(ROOT, "calc"))
import batt_manifold as M  # noqa: E402
import batt_manifold_sb2 as SB2  # noqa: E402

OUT_JSON = os.path.join(ROOT, "results", "phase1", "battery", "cfd_batt_sb2.json")


def _read_dat_series(case_dir, rel_glob):
    """Read time-series .dat files; prefer *_0.dat if Stage 1 left a companion .dat in the same folder."""
    files = sorted(glob.glob(os.path.join(case_dir, "postProcessing", rel_glob)))
    if not files:
        raise FileNotFoundError(f"No files matching {rel_glob} in {case_dir}")
    # Group by parent dir; if *_0.dat exists (Stage 2 run in same dir), use that file.
    by_dir = {}
    for f in files:
        by_dir.setdefault(os.path.dirname(f), []).append(f)
    chosen = []
    for d, flist in sorted(by_dir.items()):
        zero = [f for f in flist if f.endswith("_0.dat")]
        chosen.extend(zero if zero else flist)
    rows = {}
    for fn in chosen:
        with open(fn) as fh:
            for ln in fh:
                s = ln.strip()
                if s and not s.startswith("#"):
                    parts = s.split()
                    rows[float(parts[0])] = float(parts[1])
    ts = sorted(rows)
    return ts, [rows[t] for t in ts]


def post_gap_fc(case_dir, name="batt_sb2_gap_fc"):
    m = json.load(open(os.path.join(case_dir, "case_meta.json")))
    Ti = m["T_in"]
    t_core, core_max = _read_dat_series(case_dir, "coreA/coreATmax/*/volFieldValue*.dat")
    _, core_avg = _read_dat_series(case_dir, "coreA/coreATavg/*/volFieldValue*.dat")
    _, core_min = _read_dat_series(case_dir, "coreA/coreATmin/*/volFieldValue*.dat")
    _, face_max = _read_dat_series(case_dir, "canA/faceATmax/*/surfaceFieldValue*.dat")
    _, face_avg = _read_dat_series(case_dir, "canA/faceAT/*/surfaceFieldValue*.dat")
    _, out_t = _read_dat_series(case_dir, "fluid/outletT/*/surfaceFieldValue*.dat")
    _, out_phi = _read_dat_series(case_dir, "fluid/outletPhi/*/surfaceFieldValue*.dat")
    _, in_p = _read_dat_series(case_dir, "fluid/inletP/*/surfaceFieldValue*.dat")
    _, out_p = _read_dat_series(case_dir, "fluid/outletP/*/surfaceFieldValue*.dat")

    q_gen_slice = 2.0 * m["Q_core"]
    q_cool_slice = [phi * m["cp"] * (to - Ti) for phi, to in zip(out_phi, out_t)]
    scale_to_pack = SB2.Q_FC_PACK / q_gen_slice
    dp = in_p[-1] - out_p[-1]
    rise = out_t[-1] - Ti
    h_eff = (m["Q_core"] / (m["W"] * m["L"] * (m["zh"] / m["W"]))) / (
        (face_avg[-1] - Ti) - 0.5 * rise
    )
    return dict(
        case=name,
        cells=m["cells"],
        FF=m["FF"],
        T_in_C=Ti - 273.15,
        t_end_s=t_core[-1],
        dp_Pa=dp,
        T_outlet_C=out_t[-1] - 273.15,
        bulk_rise_K=rise,
        T_face_max_C=face_max[-1] - 273.15,
        T_face_avg_C=face_avg[-1] - 273.15,
        T_core_min_C=core_min[-1] - 273.15,
        T_core_avg_C=core_avg[-1] - 273.15,
        T_core_max_C=core_max[-1] - 273.15,
        core_spread_K=core_max[-1] - core_min[-1],
        h_eff_W_m2K=h_eff,
        Q_gen_slice_W=q_gen_slice,
        Q_cool_end_slice_W=q_cool_slice[-1],
        coolant_capture_frac=q_cool_slice[-1] / q_gen_slice,
        Q_cool_end_pack_kW=q_cool_slice[-1] * scale_to_pack / 1e3,
        Q_stored_end_pack_kW=(q_gen_slice - q_cool_slice[-1]) * scale_to_pack / 1e3,
        series=dict(
            t_s=t_core,
            T_core_max_C=[v - 273.15 for v in core_max],
            T_core_avg_C=[v - 273.15 for v in core_avg],
            T_core_min_C=[v - 273.15 for v in core_min],
            T_face_max_C=[v - 273.15 for v in face_max],
            T_outlet_C=[v - 273.15 for v in out_t],
            Q_cool_pack_kW=[q * scale_to_pack / 1e3 for q in q_cool_slice],
        ),
    )


def post_plate_fc(case_dir):
    m = json.load(open(os.path.join(case_dir, "case_meta.json")))
    Ti = m["T_in"]
    t_core, core_max = _read_dat_series(case_dir, "core/coreTmax/*/volFieldValue*.dat")
    _, core_avg = _read_dat_series(case_dir, "core/coreTavg/*/volFieldValue*.dat")
    _, core_min = _read_dat_series(case_dir, "core/coreTmin/*/volFieldValue*.dat")
    _, can_max = _read_dat_series(case_dir, "can/canTmax/*/volFieldValue*.dat")
    _, tim_max = _read_dat_series(case_dir, "tim/timTmax/*/volFieldValue*.dat")
    _, out_t = _read_dat_series(case_dir, "fluid/outletT/*/surfaceFieldValue*.dat")
    _, out_phi = _read_dat_series(case_dir, "fluid/outletPhi/*/surfaceFieldValue*.dat")
    _, in_p = _read_dat_series(case_dir, "fluid/inletP/*/surfaceFieldValue*.dat")
    _, out_p = _read_dat_series(case_dir, "fluid/outletP/*/surfaceFieldValue*.dat")

    q_gen_slice = m["Q_half"]
    q_cool_slice = [phi * m["cp"] * (to - Ti) for phi, to in zip(out_phi, out_t)]
    scale_to_pack = SB2.Q_FC_PACK / q_gen_slice
    dp = in_p[-1] - out_p[-1]
    rise = out_t[-1] - Ti
    return dict(
        case="batt_sb2_plate_fc",
        cells=m["cells"],
        FF=m["FF"],
        T_in_C=Ti - 273.15,
        t_end_s=t_core[-1],
        dp_Pa=dp,
        T_outlet_C=out_t[-1] - 273.15,
        bulk_rise_K=rise,
        T_tim_max_C=tim_max[-1] - 273.15,
        T_can_max_C=can_max[-1] - 273.15,
        T_core_min_C=core_min[-1] - 273.15,
        T_core_avg_C=core_avg[-1] - 273.15,
        T_core_max_C=core_max[-1] - 273.15,
        core_spread_K=core_max[-1] - core_min[-1],
        Q_gen_slice_W=q_gen_slice,
        Q_cool_end_slice_W=q_cool_slice[-1],
        coolant_capture_frac=q_cool_slice[-1] / q_gen_slice,
        Q_cool_end_pack_kW=q_cool_slice[-1] * scale_to_pack / 1e3,
        Q_stored_end_pack_kW=(q_gen_slice - q_cool_slice[-1]) * scale_to_pack / 1e3,
        series=dict(
            t_s=t_core,
            T_core_max_C=[v - 273.15 for v in core_max],
            T_core_avg_C=[v - 273.15 for v in core_avg],
            T_core_min_C=[v - 273.15 for v in core_min],
            T_can_max_C=[v - 273.15 for v in can_max],
            T_tim_max_C=[v - 273.15 for v in tim_max],
            T_outlet_C=[v - 273.15 for v in out_t],
            Q_cool_pack_kW=[q * scale_to_pack / 1e3 for q in q_cool_slice],
        ),
    )


def energy_audit(r, m, q_pack, gap):
    """Cumulative audit on the slice: generated = carried out by the oil + stored (solids from logged means).
    Initial state uniform at the inlet temperature.  Plate cases: core storage only."""
    T_in = m["T_in"] - 273.15
    s, q_gen, scale = r["series"], r["Q_gen_slice_W"], r["Q_gen_slice_W"] / q_pack
    t = np.array([0.0] + s["t_s"])
    q_out = np.array([0.0] + s["Q_cool_pack_kW"]) * 1e3 * scale
    e_out = float(np.sum(0.5 * (q_out[1:] + q_out[:-1]) * np.diff(t)))
    if gap:
        c_core = 2 * m["rho_core_model"] * m["cp_core"] * m["core_half_model"] * m["L"] * m["zh"]
        c_can = 2 * 2700 * 900 * m["t_can"] * m["L"] * m["zh"]
        e_st = c_core * (r["T_core_avg_C"] - T_in) + c_can * (r["T_face_avg_C"] - T_in) \
            + m["rho"] * m["cp"] * m["gap"] * m["L"] * m["zh"] * 0.5 * r["bulk_rise_K"]
    else:
        c_core = (SB2.M_CELL / (SB2.W * SB2.L * SB2.T_CELL)) * SB2.CP_C * (m["yt"] - 5.5e-3) * m["L"] * m["zw"]
        e_st = c_core * (r["T_core_avg_C"] - T_in)          # plate, pad, can and oil storage not logged
    return dict(E_gen_J=q_gen * r["t_end_s"], E_oil_J=e_out, E_stored_J=e_st,
                closure=(e_out + e_st) / (q_gen * r["t_end_s"]) - 1)


# last commit whose cfd_batt_sb2.json holds the superseded runs with nOuterCorrectors 3 (rerun with 20 in 1712aa2)
OC3_COMMIT = "1712aa2~1"


def superseded_oc3(new):
    old = json.loads(subprocess.check_output(["git", "-C", ROOT, "show", f"{OC3_COMMIT}:results/phase1/battery/cfd_batt_sb2.json"]))
    res = dict(commit=OC3_COMMIT, nOuterCorrectors=3)
    for k, r in new.items():
        m = json.load(open(os.path.join(cfd_case(k), "case_meta.json")))
        res[k] = dict(T_core_max_C=old[k]["T_core_max_C"], dT_core_max_20_minus_3_K=r["T_core_max_C"] - old[k]["T_core_max_C"],
                      energy=energy_audit(old[k], m, SB2.Q_FC_PACK, "gap" in k))
    return res


def post_row2d_fc(case_dir):
    m = json.load(open(os.path.join(case_dir, "case_meta.json")))
    n, P, G, W, L = m["n"], m["pitch"], m["gap"], m["W"], m["L"]
    rho, nu = m["rho"], m["nu"]
    mu = nu * rho
    Qr = m["Q2"] / m["dz"]  # m^2/s per unit depth

    # Ensure M uses SB2 CFD exact fluid/geometry parameters in PLANAR mode
    M.PLANAR = True
    M.W, M.L, M.G0, M.PITCH_G = W, L, G, P
    M.RHO, M.MU = rho, mu
    Rg = 12.0 * mu * L / G ** 3
    slot = (m["b"], m["s"]) if m["slot"] else None

    def slot_cfd(q3):
        if slot is None:
            return 0.0 * q3
        dh_s = 2.0 * slot[0] * slot[1] / (slot[0] + slot[1])
        fre_s = float(M.fre_rect(min(slot) / max(slot)))
        v = q3 / (slot[0] * slot[1])
        return 0.5 * rho * (v / m["cd"]) ** 2 * np.sign(v) + (fre_s / 2.0) * M.T_SLOT * mu * v / dh_s ** 2

    def model(kd, kc):
        bdp = lambda q: Rg * q + slot_cfd(q * W)
        q, dp = M.manifold(Qr, n, bdp, m["a2"], P, "Z", kd, kc, scale=Rg * Qr / n + 1.0)
        return q / (Qr / n), float(dp)

    f_nom, dp_nom = model(1.0, 2.0)
    band = [model(kd, kc)[0] for kd in (0.5, 1.0) for kc in (1.0, 2.6)]
    lo, hi = np.min(band, axis=0), np.max(band, axis=0)

    sample_dirs = sorted(
        glob.glob(os.path.join(case_dir, "postProcessing", "sample", "*")),
        key=lambda p: float(os.path.basename(p)),
    )
    last_s = sample_dirs[-1]
    it_sample = int(float(os.path.basename(last_s)))
    d_gap = np.loadtxt(os.path.join(last_s, "gapsMid_p_U.xy"))
    x, Uy = d_gap[:, 0], d_gap[:, 3]
    idx = np.floor(x / P).astype(int)
    # Integrate each gap via mean(Uy) * G so duplicate midPoint samples on cell boundaries don't double-count.
    q_cfd = np.array([Uy[idx == i].mean() * G for i in range(n)])
    f_cfd = q_cfd / q_cfd.mean()

    d_sup = np.loadtxt(os.path.join(last_s, "supplyMid_p_U.xy"))
    d_ret = np.loadtxt(os.path.join(last_s, "returnMid_p_U.xy"))

    pin_rows = [
        ln.split()
        for ln in open(sorted(glob.glob(os.path.join(case_dir, "postProcessing", "inletP", "*", "*.dat")))[-1])
        if ln.strip() and not ln.startswith("#")
    ]
    dp_inlet_300 = float(pin_rows[-1][-1]) * rho
    dp_sup0 = float(d_sup[0, 1]) * rho  # kinematic p near x=0 in supply header
    dp_cfd = dp_inlet_300

    # Also reset M.PLANAR = False before leaving
    M.PLANAR = False
    M.RHO, M.MU = SB2.RHO, SB2.MU

    return dict(
        case="batt_sb2_row2d_fc",
        cells=m["cells"],
        n_gaps=n,
        a2_mm=m["a2"] * 1e3,
        slot_mm=[m["b"] * 1e3, m["s"] * 1e3],
        V_tot_Lpm=m["V_tot_Lpm"],
        Re_2D=float((m["Q2"] / m["dz"]) / m["a2"] * 2.0 * m["a2"] / nu),
        sample_iter=it_sample,
        inletP_last_iter=int(float(pin_rows[-1][0])),
        flow_closure=float(q_cfd.sum() / Qr - 1.0),
        f_cfd=f_cfd.tolist(),
        f_model=f_nom.tolist(),
        f_model_lo=lo.tolist(),
        f_model_hi=hi.tolist(),
        fmin_cfd=float(f_cfd.min()),
        fmin_model=float(f_nom.min()),
        fmax_cfd=float(f_cfd.max()),
        fmax_model=float(f_nom.max()),
        max_abs_diff=float(np.abs(f_nom - f_cfd).max()),
        rms_diff=float(np.sqrt(np.mean((f_nom - f_cfd) ** 2))),
        cfd_inside_band=float(np.mean((f_cfd >= lo - 1e-3) & (f_cfd <= hi + 1e-3))),
        dp_cfd_Pa=dp_cfd,
        dp_supply_x0_Pa=dp_sup0,
        dp_model_Pa=dp_nom,
        dp_rel_diff=float(dp_nom / dp_cfd - 1.0),
        supply_x_m=d_sup[:, 0].tolist(),
        supply_p_Pa=(d_sup[:, 1] * rho).tolist(),
        return_x_m=d_ret[:, 0].tolist(),
        return_p_Pa=(d_ret[:, 1] * rho).tolist(),
    )


def chosen_pack_3d_map():
    """Nominal 4x51 Z/U distribution at 120 L/min (for batt_sb2_final_thermal.png pack map)."""
    sb2_res = json.load(open(os.path.join(ROOT, "results", "phase1", "battery", "batt_manifold_sb2.json")))
    ch = sb2_res["chosen"]
    M.PLANAR = False
    M.W, M.L, M.G0, M.PITCH_G, M.PITCH_R = SB2.W, SB2.L, SB2.G0, SB2.PITCH_G, SB2.PITCH_R
    M.RHO, M.MU = SB2.RHO, SB2.MU
    M.Q_TOT = 120.0 / 60000.0
    Qr, dp_pack, f_mat = M.pack(
        ch["Nr"], ch["n"], ch["a_mm"] * 1e-3, ch["A_mm"] * 1e-3, ch["row"], ch["pack"],
        tuple(x * 1e-3 for x in ch["slot_mm"]),
    )
    # Build smooth 2-D FD lookup T_core_max(f) at 120 L/min @ 30 C and @ 20 C for every f_ij in the pack
    fs = np.linspace(float(f_mat.min()) - 0.02, float(f_mat.max()) + 0.02, 7)
    tc30 = [SB2.transient_2d_gap(120.0, 30.0, 2.0, float(ff), ch["Nr"] * ch["n"])["T_core_max_C"] for ff in fs]
    tc20 = [SB2.transient_2d_gap(120.0, 20.0, 2.0, float(ff), ch["Nr"] * ch["n"])["T_core_max_C"] for ff in fs]
    tcore_30 = np.interp(f_mat, fs, tc30)
    tcore_20 = np.interp(f_mat, fs, tc20)
    return dict(
        chosen=ch,
        dp_pack_120_Pa=float(dp_pack),
        f_matrix=f_mat.tolist(),
        f_min=float(f_mat.min()),
        f_max=float(f_mat.max()),
        T_core_max_30C_matrix=tcore_30.tolist(),
        T_core_max_20C_matrix=tcore_20.tolist(),
        T_core_range_30C=[float(tcore_30.min()), float(tcore_30.max())],
        T_core_range_20C=[float(tcore_20.min()), float(tcore_20.max())],
    )


def main():
    gap = post_gap_fc(os.path.join(cfd_case("batt_sb2_gap_fc")))
    plate = post_plate_fc(os.path.join(cfd_case("batt_sb2_plate_fc")))
    row2d = post_row2d_fc(os.path.join(cfd_case("batt_sb2_row2d_fc")))
    pack3d = chosen_pack_3d_map()

    t20 = cfd_case("batt_sb2_gap_fc_T20")
    gap20 = post_gap_fc(t20, "batt_sb2_gap_fc_T20") if os.path.isdir(os.path.join(t20, "postProcessing")) else None
    fc = {r["case"]: r for r in (gap, gap20, plate) if r}
    for k, r in fc.items():
        r["energy"] = energy_audit(r, json.load(open(os.path.join(cfd_case(k), "case_meta.json"))), SB2.Q_FC_PACK, "gap" in k)
    out = dict(
        superseded_3_correctors=superseded_oc3(fc),
        batt_sb2_gap_fc=gap,
        batt_sb2_gap_fc_T20=gap20,
        batt_sb2_plate_fc=plate,
        batt_sb2_row2d_fc=row2d,
        pack_4x51_nominal_120Lpm=pack3d,
    )
    with open(OUT_JSON, "w") as fh:
        json.dump(out, fh, indent=1)

    print("=== BYD Short Blade 2.0 @ 4.8 C Fast-Charge CFD Summary (t = 600 s, T_in = 30.0 C, FF = 0.955) ===")
    print(f"Immersion 1-gap : {gap['cells']/1e3:.1f}k cells | dp = {gap['dp_Pa']:.2f} Pa | "
          f"T_out = {gap['T_outlet_C']:.2f} C (+{gap['bulk_rise_K']:.2f} K) | "
          f"T_face,max = {gap['T_face_max_C']:.2f} C | "
          f"T_core min/avg/max = {gap['T_core_min_C']:.2f} / {gap['T_core_avg_C']:.2f} / {gap['T_core_max_C']:.2f} C | "
          f"Q_cool = {gap['Q_cool_end_pack_kW']:.2f} / 71.30 kW ({gap['coolant_capture_frac']:.1%})")
    if gap20:
        print(f"Immersion 1-gap, 20 C inlet: T_out = {gap20['T_outlet_C']:.2f} C (+{gap20['bulk_rise_K']:.2f} K) | "
              f"T_core min/avg/max = {gap20['T_core_min_C']:.2f} / {gap20['T_core_avg_C']:.2f} / {gap20['T_core_max_C']:.2f} C | "
              f"core-to-inlet rise {gap20['T_core_max_C'] - gap20['T_in_C']:.2f} K vs {gap['T_core_max_C'] - gap['T_in_C']:.2f} K at 30 C")
    print(f"Bottom cold plate: {plate['cells']/1e3:.1f}k cells | dp = {plate['dp_Pa']:.1f} Pa | "
          f"T_out = {plate['T_outlet_C']:.2f} C (+{plate['bulk_rise_K']:.2f} K) | "
          f"T_can,max = {plate['T_can_max_C']:.2f} C | "
          f"T_core min/avg/max = {plate['T_core_min_C']:.2f} / {plate['T_core_avg_C']:.2f} / {plate['T_core_max_C']:.2f} C | "
          f"Q_cool = {plate['Q_cool_end_pack_kW']:.2f} / 71.30 kW ({plate['coolant_capture_frac']:.1%})")
    print(f"Plate vs Immersion T_core,max penalty: +{plate['T_core_max_C'] - gap['T_core_max_C']:.2f} K "
          f"(spread {plate['core_spread_K']:.2f} K vs {gap['core_spread_K']:.2f} K)")
    print(f"2-D Row Manifold (it {row2d['sample_iter']}, Re_2D = {row2d['Re_2D']:.0f}): closure = {row2d['flow_closure']:+.2e} | "
          f"f_min CFD {row2d['fmin_cfd']:.4f} vs model {row2d['fmin_model']:.4f} | "
          f"f_max CFD {row2d['fmax_cfd']:.4f} vs model {row2d['fmax_model']:.4f} | "
          f"max|df| = {row2d['max_abs_diff']:.4f} | inside band {row2d['cfd_inside_band']:.0%} | "
          f"dp CFD {row2d['dp_cfd_Pa']:.1f} Pa vs model {row2d['dp_model_Pa']:.1f} Pa ({row2d['dp_rel_diff']:+.1%})")
    print(f"4x51 Z/U pack map @ 120 L/min: f in [{pack3d['f_min']:.4f}, {pack3d['f_max']:.4f}], "
          f"T_core,max(30C) in {pack3d['T_core_range_30C'][0]:.2f}-{pack3d['T_core_range_30C'][1]:.2f} C, "
          f"T_core,max(20C) in {pack3d['T_core_range_20C'][0]:.2f}-{pack3d['T_core_range_20C'][1]:.2f} C")
    print(f"Wrote {OUT_JSON}")


def check_case(case_dir, tol=1e-5):
    """post_gap_fc + the energy audit main() adds, compared with the stored batt_sb2_gap_fc entry (exit 1 beyond tol)."""
    from compare_results import diff
    new = post_gap_fc(case_dir)
    new["energy"] = energy_audit(new, json.load(open(os.path.join(case_dir, "case_meta.json"))), SB2.Q_FC_PACK, True)
    num, struct = [], []
    diff(json.load(open(OUT_JSON))["batt_sb2_gap_fc"], new, "", num, struct)
    worst = max(num, default=(0.0, "-"))
    print(f"{case_dir} vs stored batt_sb2_gap_fc: {len(num)} numbers differ, max rel. difference {worst[0]:.1e} at {worst[1]}; "
          f"missing or changed entries: {struct or 'none'}")
    ok = not struct and worst[0] <= tol
    print("check case reproduced" if ok else f"check case NOT reproduced (tolerance {tol:g})")
    return ok


if __name__ == "__main__":
    if sys.argv[1:2] == ["--check-case"]:
        sys.exit(0 if check_case(sys.argv[2]) else 1)
    import cfdpaths; cfdpaths.need_solver_output("results/phase1/battery/cfd_batt_sb2.json", "battery")   # public release: no solver output, keep the stored result
    try:                                                    # superseded_oc3 needs the commit before 1712aa2 (not in the public history)
        has_oc3 = subprocess.run(["git", "-C", ROOT, "cat-file", "-e", f"{OC3_COMMIT}:results/phase1/battery/cfd_batt_sb2.json"],
                                 capture_output=True).returncode == 0
    except FileNotFoundError:                               # no git installed
        has_oc3 = False
    if not has_oc3:
        cfdpaths.keep_stored("results/phase1/battery/cfd_batt_sb2.json", f"git commit {OC3_COMMIT} (the superseded nOuterCorrectors 3 runs)",
                             "use the full project history; to check the batt_sb2_gap_fc case alone, call post_gap_fc() (manual.md §3)")
    main()
