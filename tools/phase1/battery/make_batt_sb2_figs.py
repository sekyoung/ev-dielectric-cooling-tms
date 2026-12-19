"""Generate the BYD Short Blade 2.0 4.8 C fast-charge CFD and manifold figures.

Outputs in report/phase1/battery/figs/:
  1. batt_sb2_final_thermal.png      -- 3-panel decision figure (immersion gap vs cold plate on shared scale + 4x51 pack map)
  2. batt_sb2_sameop_gap_fc.png      -- 4-panel mesh & thermal sections for batt_sb2_gap_fc (own T-T_in scale)
  3. batt_sb2_sameop_plate_fc.png    -- 4-panel mesh & thermal sections for batt_sb2_plate_fc (own T-T_in scale)
  5. batt_sb2_p150_thermal.png      -- the layout of 1 for the 150 kW drive cases batt_sb2_{gap,plate}_p150 at 1800 s
                                       (data: results/phase1/battery/batt_p150.json; `... make_batt_sb2_figs.py p150`)
  4. batt_sb2_row2d.png              -- 2-panel 2-D row validation (CFD vs network) + 600 s T_core(t) vs USABC limits

Reads:  cfd/batt_sb2_{gap,plate,row2d}_fc/ and results/phase1/battery/cfd_batt_sb2.json
Run:    .venv/bin/python tools/phase1/battery/make_batt_sb2_figs.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.collections import PolyCollection  # noqa: E402

ROOT = projpaths.ROOT
import sys as _sys; _sys.path.insert(0, os.path.join(projpaths.ROOT, "calc")); from cfdpaths import cfd_case  # noqa: E402,E702  (cfd/<topic>/<case>, 11-25)
OUT = os.path.join(ROOT, "report", "phase1", "battery", "figs")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import make_batt_cfd_figs as F  # noqa: E402


def _load_case(name):
    d = os.path.join(cfd_case(name))
    meta = json.load(open(os.path.join(d, "case_meta.json")))
    plane = "zch" if "a_stretch" not in meta else "zmid"
    return meta, F.sections(d, plane), F.sections(d, "x90")


def _draw_temp_C(ax, secs, meta, axes, T_in_C, norm, cmap="inferno"):
    allp = []
    pc = None
    for _, pts, polys, T in secs:
        P = pts.copy()
        P[:, 1] = F.unstretch(meta, P[:, 1])
        verts = [P[p][:, axes] * 1e3 for p in polys]
        pc = PolyCollection(verts, array=T - meta["T_in"] + T_in_C, cmap=cmap, norm=norm,
                            edgecolors="face", linewidths=0.05)
        ax.add_collection(pc)
        allp.append(np.vstack(verts))
    P = np.vstack(allp)
    ax.set_xlim(P[:, 0].min(), P[:, 0].max())
    ax.set_ylim(P[:, 1].min(), P[:, 1].max())
    return pc, P


def make_final_thermal(res):
    mG, sG_xy, _ = _load_case("batt_sb2_gap_fc")
    mP, sP_xy, _ = _load_case("batt_sb2_plate_fc")
    gap_sum = res["batt_sb2_gap_fc"]
    plate_sum = res["batt_sb2_plate_fc"]
    pack = res["pack_4x51_nominal_120Lpm"]

    T_in_C = gap_sum["T_in_C"]
    dT_max = max(
        float(np.concatenate([s[3] for s in sG_xy]).max() - mG["T_in"]),
        float(np.concatenate([s[3] for s in sP_xy]).max() - mP["T_in"]),
    )
    norm = matplotlib.colors.Normalize(vmin=T_in_C, vmax=T_in_C + dT_max)

    fig = plt.figure(figsize=(14.5, 9.8))
    gs = fig.add_gridspec(2, 3, width_ratios=[1.25, 1.0, 0.05], height_ratios=[1.15, 1.0],
                          hspace=0.42, wspace=0.28)

    ax = fig.add_subplot(gs[0, 0])
    pc, _ = _draw_temp_C(ax, sG_xy, mG, [0, 1], T_in_C, norm)
    ax.set_title("(a) Immersion: plain 2 mm gap (120 L/min, f = 0.955, t = 600 s)", fontsize=10.5, loc="left")
    ax.set_xlabel("x along the flow [mm]", fontsize=9.5)
    ax.set_ylabel("y across cells [mm] (gap at 0–2 mm)", fontsize=9.5)
    ax.set_aspect("auto")
    ax.annotate("coolant enters\n(30 °C)", (2, 1), (14, -4.8), fontsize=8.2, color="white",
                arrowprops=dict(arrowstyle="->", color="white", lw=0.9))
    ax.text(32, 7.6, "cell core (B)", color="k", fontsize=8.4, ha="center",
            bbox=dict(fc="white", ec="none", alpha=0.80, pad=1.2))
    ax.text(62, -8.2, "cell core (A)", color="k", fontsize=8.4, ha="center",
            bbox=dict(fc="white", ec="none", alpha=0.80, pad=1.2))
    ax.text(106, 1.0, "gap", color="white", fontsize=8.4, va="center", weight="bold")
    ax.text(124, 10.2,
            f"uniform-inlet slice: hottest core {gap_sum['T_core_max_C']:.1f} °C\n(D113 inlet, full width: 64.8 °C; App. E.7)\n"
            f"outlet {gap_sum['T_outlet_C']:.1f} °C | Δp = {gap_sum['dp_Pa']:.1f} Pa",
            fontsize=8.2, ha="right", va="top", color="k",
            bbox=dict(fc="white", ec="none", alpha=0.88, pad=2.2))

    ax = fig.add_subplot(gs[0, 1])
    _draw_temp_C(ax, sP_xy, mP, [0, 1], T_in_C, norm)
    ax.set_title("(b) Bottom cold plate (120 L/min, f = 0.955, t = 600 s)", fontsize=10.5, loc="left")
    ax.set_xlabel("x along channel [mm]", fontsize=9.5)
    ax.set_ylabel("y up cell height [mm] (plate at bottom)", fontsize=9.5)
    ax.set_aspect("auto")
    over_65 = plate_sum["T_core_max_C"] - 65.0
    ax.text(420, 127,
            f"hottest core {plate_sum['T_core_max_C']:.1f} °C (+{over_65:.1f} K over 65 °C)\n"
            f"spread {plate_sum['core_spread_K']:.1f} K | outlet {plate_sum['T_outlet_C']:.1f} °C",
            fontsize=8.2, ha="right", va="top", color="k",
            bbox=dict(fc="white", ec="none", alpha=0.88, pad=2.2))
    ax.annotate("cold plate + TIM\n(30–61 °C)", (85, 6), (120, 26), fontsize=8.2, color="white",
                arrowprops=dict(arrowstyle="->", color="white", lw=0.9))

    cax = fig.add_subplot(gs[0, 2])
    cb = fig.colorbar(pc, cax=cax)
    cb.set_label("temperature [°C] (4.8 C fast charge, 71.3 kW, inlet 30 °C, t = 600 s)", fontsize=9.2)

    # (c) 4 x 51 pack map at 120 L/min @ 30 C nominal Z/U manifold
    ch = pack["chosen"]
    tmat = np.array(pack["T_core_max_30C_matrix"])
    ax = fig.add_subplot(gs[1, :2])
    im = ax.imshow(tmat, cmap="inferno", aspect="auto",
                   vmin=tmat.min() - 0.1, vmax=tmat.max() + 0.1,
                   extent=(0.5, ch["n"] + 0.5, ch["Nr"] + 0.5, 0.5))
    for j in range(ch["Nr"]):
        i = int(np.argmax(tmat[j]))
        ax.plot(i + 1, j + 1, marker="o", mfc="none", mec="cyan", ms=8.5, mew=1.4)
    ax.set_yticks(range(1, ch["Nr"] + 1), [f"row {j + 1}" for j in range(ch["Nr"])])
    ax.set_xlabel("gap position along the row (pre-D113 single-slot network; Z-type row, U-type pack)", fontsize=9.5)
    ax.set_title(f"(c) Pack map: 600 s peak core T per gap, {ch['Nr']} rows × {ch['n']} gaps "
                 f"(120 L/min @ 30 °C nominal; circles = hottest gap/row)", fontsize=10.5, loc="left")
    cb2 = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.015)
    cb2.set_label("core max [°C] (2-D FD, own scale)", fontsize=9.2)
    t30_lo, t30_hi = pack["T_core_range_30C"]
    ax.text(0.99, -0.34,
            f"Nominal 120 L/min @ 30 °C: f in [{pack['f_min']:.3f}, {pack['f_max']:.3f}], "
            f"T_core,max = {t30_lo:.2f}–{t30_hi:.2f} °C (3-D CFD at f = 0.955 gives {gap_sum['T_core_max_C']:.2f} °C)",
            transform=ax.transAxes, ha="right", fontsize=8.6)

    fig.suptitle("BYD Short Blade 2.0 (200S1P, 71.30 kW @ 4.8 C): Immersion vs Cold Plate & 4×51 Pack Map",
                 fontsize=12.0, fontweight="bold", y=0.97)
    out = os.path.join(OUT, "batt_sb2_final_thermal.png")
    fig.savefig(out, dpi=180, bbox_inches="tight")
    plt.close(fig)
    print("wrote", out)


Q_CFD_W = 8.11e3        # pack heat of the stored batt_sb2_{gap,plate}_p150 CFD runs (pre-D117); batt_p150.json holds the D117 value (panel c)


def make_p150_thermal():
    """150 kW drive (full battery discharge heat), t = 1800 s: gap CFD, plate CFD, 4x51 pack map; one scale for all three."""
    d = json.load(open(os.path.join(ROOT, "results", "phase1", "battery", "batt_p150.json")))
    inp, gap, plate, ch = d["inputs"], d["cfd_gap"], d["cfd_plate"], d["chosen"]
    mG, sG, _ = _load_case("batt_sb2_gap_p150")
    mP, sP, _ = _load_case("batt_sb2_plate_p150")
    T_in, V, t_end = inp["T_in_C"], inp["V_Lpm"], inp["t_end_s"]
    tmat = np.array(d["fd"]["core_matrix"])
    top = T_in + max(float(np.concatenate([x[3] for x in sec]).max() - m["T_in"]) for sec, m in ((sG, mG), (sP, mP)))
    # (a)/(b) share one scale from the coldest cell core up (coolant below it saturates), so 5-10 K core spreads stay readable (user 12-04)
    norm = matplotlib.colors.Normalize(vmin=np.floor(min(gap["T_core_min_C"], plate["T_core_min_C"])), vmax=top)
    norm_c = matplotlib.colors.Normalize(vmin=tmat.min() - 0.05, vmax=tmat.max() + 0.05)  # (c) own scale: ~1 K pack spread
    box = dict(fontsize=8.2, ha="right", va="top", color="k", bbox=dict(fc="white", ec="none", alpha=0.85, pad=2))

    fig = plt.figure(figsize=(14.5, 9.8))
    gs = fig.add_gridspec(2, 3, width_ratios=[1.25, 1.0, 0.05], height_ratios=[1.15, 1.0], hspace=0.42, wspace=0.28)
    tail = f"({V:.0f} L/min, f = {inp['FF']:.3f}, t = {t_end:.0f} s)"
    ax = fig.add_subplot(gs[0, 0])
    pc, _ = _draw_temp_C(ax, sG, mG, [0, 1], T_in, norm)
    ax.set_title("(a) Immersion: plain 2 mm gap " + tail, fontsize=10.5, loc="left")
    ax.set_xlabel("x along the flow [mm]", fontsize=9.5)
    ax.set_ylabel("y across cells [mm] (gap at 0–2 mm)", fontsize=9.5)
    ax.set_aspect("auto")
    ax.annotate("coolant enters\n(30 °C)", (2, 1), (14, -4.8), fontsize=8.2, color="white",
                arrowprops=dict(arrowstyle="->", color="white", lw=0.9))
    ax.text(32, 7.6, "cell core (B)", color="k", fontsize=8.4, ha="center",
            bbox=dict(fc="white", ec="none", alpha=0.80, pad=1.2))
    ax.text(62, -8.2, "cell core (A)", color="k", fontsize=8.4, ha="center",
            bbox=dict(fc="white", ec="none", alpha=0.80, pad=1.2))
    ax.text(106, 1.0, "gap", color="white", fontsize=8.4, va="center", weight="bold")
    ax.text(124, 10.2, f"hottest core {gap['T_core_max_C']:.1f} °C (< 52 °C)\n"
                       f"spread {gap['core_spread_K']:.1f} K | outlet {gap['T_outlet_C']:.1f} °C | Δp = {gap['dp_Pa']:.1f} Pa", **box)

    ax = fig.add_subplot(gs[0, 1])
    _draw_temp_C(ax, sP, mP, [0, 1], T_in, norm)
    ax.set_title("(b) Bottom cold plate " + tail, fontsize=10.5, loc="left")
    ax.set_xlabel("x along channel [mm]", fontsize=9.5)
    ax.set_ylabel("y up cell height [mm] (plate at bottom)", fontsize=9.5)
    ax.set_aspect("auto")
    ax.text(420, 127, f"hottest core {plate['T_core_max_C']:.1f} °C\n"
                      f"spread {plate['core_spread_K']:.1f} K | outlet {plate['T_outlet_C']:.1f} °C", **box)
    ax.annotate("cold plate + TIM", (85, 6), (120, 26), fontsize=8.2, color="white",
                arrowprops=dict(arrowstyle="->", color="white", lw=0.9))

    cb = fig.colorbar(pc, cax=fig.add_subplot(gs[0, 2]), extend="min")
    cb.set_label(f"temperature [°C], (a)+(b) one scale (CFD basis {Q_CFD_W / 1e3:.2f} kW)", fontsize=9.0)

    ax = fig.add_subplot(gs[1, :2])
    im = ax.imshow(tmat, cmap="inferno", norm=norm_c, aspect="auto", extent=(0.5, ch["n"] + 0.5, ch["Nr"] + 0.5, 0.5))
    for j in range(ch["Nr"]):
        ax.plot(int(np.argmax(tmat[j])) + 1, j + 1, marker="o", mfc="none", mec="cyan", ms=8.5, mew=1.4)
    ax.set_yticks(range(1, ch["Nr"] + 1), [f"row {j + 1}" for j in range(ch["Nr"])])
    ax.set_xlabel("gap position along the row (pre-D113 single-slot network; Z-type row, U-type pack)", fontsize=9.5)
    ax.set_title(f"(c) Pack map: core T per gap at {t_end:.0f} s (2-D FD), {ch['Nr']} rows × {ch['n']} gaps, nominal manifold "
                 f"({V:.0f} L/min; circles = hottest gap/row)", fontsize=10.5, loc="left")
    fig.colorbar(im, ax=ax, fraction=0.03, pad=0.015).set_label("core max [°C] (own scale)", fontsize=9.2)
    net = d["network"]
    ax.text(0.99, -0.34, f"f in [{net['f_min']:.3f}, {net['f_max']:.3f}], core max = {tmat.min():.2f}–{tmat.max():.2f} °C "
                         f"(3-D CFD at f = {inp['FF']:.3f} gives {gap['T_core_max_C']:.2f} °C)",
            transform=ax.transAxes, ha="right", fontsize=8.6)
    fig.suptitle(f"150 kW drive (T_init = 30 °C; CFD (a),(b) {Q_CFD_W / 1e3:.2f} kW pack, map (c) {inp['Q_pack_W'] / 1e3:.2f} kW), BYD Short Blade 2.0 200S1P:\n"
                 "Immersion vs Cold Plate & 4×51 Pack Map", fontsize=11.8, fontweight="bold", y=0.97)
    out = os.path.join(OUT, "batt_sb2_p150_thermal.png")
    fig.savefig(out, dpi=180, bbox_inches="tight")
    plt.close(fig)
    print("wrote", out)


def make_case_4panel(name, sum_d):
    meta, sxy, syz = _load_case(name)
    plate = "a_stretch" not in meta
    T_in = meta["T_in"]
    allT = np.concatenate([s[3] for s in sxy + syz]) - T_in
    norm = matplotlib.colors.Normalize(vmin=0.0, vmax=float(allT.max()))

    fig = plt.figure(figsize=(11.8, 8.4))
    gs = fig.add_gridspec(2, 3, width_ratios=[1.35, 1.0, 0.055], height_ratios=[1.0, 1.0],
                          hspace=0.40, wspace=0.26, top=0.89, bottom=0.08, left=0.07, right=0.92)
    ax0 = fig.add_subplot(gs[0, 0])
    ax1 = fig.add_subplot(gs[0, 1])
    ax2 = fig.add_subplot(gs[1, 0])
    ax3 = fig.add_subplot(gs[1, 1])
    cax = fig.add_subplot(gs[1, 2])

    # (a) x-y mesh zoom
    F.draw(ax0, sxy, meta, [0, 1], T_in, mesh=True)
    if plate:
        ax0.set_xlim(200, 230)
        ax0.set_ylim(0, 22)
        ax0.set_title("(a) Mesh, x–y zoom (plate, TIM, can, core)", fontsize=11.2, fontweight="bold", loc="left", pad=6)
    else:
        ax0.set_xlim(116, 126)
        ax0.set_ylim(-5, meta["gap"] * 1e3 + 5)
        ax0.set_title("(a) Mesh, x–y outlet zoom (core, can, gap)", fontsize=11.2, fontweight="bold", loc="left", pad=6)
    ax0.set_xlabel("x [mm] (flow)", fontsize=10.5)
    ax0.set_ylabel("y [mm]", fontsize=10.5)
    ax0.set_aspect("equal")
    ax0.tick_params(labelsize=9.8)

    # (b) y-z mesh zoom at x = 0.9 L
    F.draw(ax1, syz, meta, [2, 1], T_in, mesh=True)
    if plate:
        ax1.set_xlim(0, meta["zw"] * 1e3)
        ax1.set_ylim(0, 10)
        ax1.set_title("(b) Mesh, y–z at x = 0.9 L (channels, plate, TIM)", fontsize=11.2, fontweight="bold", loc="left", pad=6)
        ax1.set_aspect("auto")
    else:
        ax1.set_xlim(0, meta["zh"] * 1e3)
        ax1.set_ylim(-1.5, meta["gap"] * 1e3 + 1.5)
        ax1.set_title("(b) Mesh, y–z at x = 0.9 L (2 mm gap, 0.5 mm cans)", fontsize=11.2, fontweight="bold", loc="left", pad=6)
        ax1.set_aspect("equal")
    ax1.set_xlabel("z [mm]", fontsize=10.5)
    ax1.set_ylabel("y [mm]", fontsize=10.5)
    ax1.tick_params(labelsize=9.8)

    # (c) x-y temperature T - T_in [K]
    pc, P = F.draw(ax2, sxy, meta, [0, 1], T_in, norm=norm)
    ax2.set_xlim(P[:, 0].min(), P[:, 0].max())
    ax2.set_ylim(P[:, 1].min(), P[:, 1].max())
    ax2.set_aspect("auto")
    ax2.set_xlabel("x [mm] (flow)", fontsize=10.5)
    ax2.set_ylabel("y [mm]" + (" (up)" if plate else " (across gap & cores)"), fontsize=10.5)
    ax2.set_title("(c) T − T_in, x–y section" + (" (channel)" if plate else " (mid-slice)"), fontsize=11.2, fontweight="bold", loc="left", pad=6)
    ax2.tick_params(labelsize=9.8)

    # (d) y-z temperature T - T_in [K] at x = 0.9 L
    _, P2 = F.draw(ax3, syz, meta, [2, 1], T_in, norm=norm)
    ax3.set_xlim(P2[:, 0].min(), P2[:, 0].max())
    ax3.set_ylim(P2[:, 1].min(), P2[:, 1].max())
    ax3.set_aspect("auto")
    ax3.set_xlabel("z [mm]", fontsize=10.5)
    ax3.set_ylabel("y [mm]", fontsize=10.5)
    ax3.set_title("(d) T − T_in, y–z section at x = 0.9 L", fontsize=11.2, fontweight="bold", loc="left", pad=6)
    ax3.tick_params(labelsize=9.8)

    cb = fig.colorbar(pc, cax=cax)
    cb.set_label("T − T_in [K] (t = 600 s, T_in = 30.0 °C)", fontsize=10.2)
    cb.ax.tick_params(labelsize=9.8)

    kind_str = (
        "Bottom Cold Plate (4.8 C, t = 600 s)"
        if plate
        else "Immersion 2 mm Gap (4.8 C, t = 600 s, forced conv.)"
    )
    fig.suptitle(
        f"{kind_str} — {sum_d['cells']:,} cells, f = {sum_d['FF']:.3f}\n"
        f"T_core,max = {sum_d['T_core_max_C']:.2f} °C (+{sum_d['T_core_max_C'] - sum_d['T_in_C']:.2f} K), "
        f"T_out = {sum_d['T_outlet_C']:.2f} °C, Δp = {sum_d['dp_Pa']:.1f} Pa",
        fontsize=12.0, fontweight="bold", y=0.975,
    )
    tag = "plate_fc" if plate else "gap_fc"
    out = os.path.join(OUT, f"batt_sb2_sameop_{tag}.png")
    fig.savefig(out, dpi=180, bbox_inches="tight")
    plt.close(fig)
    print("wrote", out)


def make_row2d_and_transient(res):
    r2 = res["batt_sb2_row2d_fc"]
    gap = res["batt_sb2_gap_fc"]
    plate = res["batt_sb2_plate_fc"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.8, 4.8), gridspec_kw=dict(wspace=0.26))

    # (a) 2-D Row Manifold per-gap flow fraction
    gaps = np.arange(1, r2["n_gaps"] + 1)
    f_cfd = np.array(r2["f_cfd"])
    f_mod = np.array(r2["f_model"])
    lo = np.array(r2["f_model_lo"])
    hi = np.array(r2["f_model_hi"])

    ax1.fill_between(gaps, lo, hi, color="#4C78A8", alpha=0.22, label="model (k_d/k_c band)")
    ax1.plot(gaps, f_mod, color="#4C78A8", lw=1.8, label=f"network model (f_min = {r2['fmin_model']:.3f})")
    ax1.plot(gaps, f_cfd, "o", ms=4.2, color="#D95F02", label=f"2-D CFD it {r2['sample_iter']} (f_min = {r2['fmin_cfd']:.3f})")
    ax1.axhline(1.0, color="0.5", ls=":", lw=1.0)
    ax1.axhline(0.900, color="#B23A48", ls="--", lw=1.0, label="4.8 C target f_min ≥ 0.900")
    ax1.set_xlim(0.5, r2["n_gaps"] + 0.5)
    ax1.set_ylim(0.88, 1.05)
    ax1.set_xlabel("gap index along Z-type row (inlet at gap 1, outlet at gap 51)")
    ax1.set_ylabel("per-gap flow fraction f_i = q_i / mean")
    ax1.set_title(f"(a) 2-D row validation, 51 gaps\n(pre-D113 1.5 × 1.5 mm slots, 120 L/min, Re_2D = {r2['Re_2D']:.0f})",
                  fontsize=9.8, loc="left")
    ax1.legend(fontsize=8, loc="lower left", frameon=True, framealpha=0.9)
    ax1.spines[["top", "right"]].set_visible(False)
    ax1.text(0.98, 0.96,
             f"max |Δf| = {r2['max_abs_diff']:.4f}\n"
             f"Δp_CFD = {r2['dp_cfd_Pa']/1e3:.2f} kPa vs {r2['dp_model_Pa']/1e3:.2f} kPa ({r2['dp_rel_diff']:+.1%})\n"
             f"mass closure = {r2['flow_closure']:+.1e}",
             transform=ax1.transAxes, ha="right", va="top", fontsize=8.2,
             bbox=dict(fc="white", ec="0.8", alpha=0.9, pad=3))

    # (b) 600 s Fast-Charge Transient History
    tp = np.array(plate["series"]["t_s"])
    tg = np.array(gap["series"]["t_s"])
    ax2.plot(tp, plate["series"]["T_core_max_C"], color="#B23A48", lw=2.2,
             label=f"Cold plate core max ({plate['T_core_max_C']:.1f} °C)")
    ax2.plot(tp, plate["series"]["T_core_avg_C"], color="#E07A5F", lw=1.5, ls="-.",
             label=f"Cold plate core avg ({plate['T_core_avg_C']:.1f} °C)")
    ax2.plot(tg, gap["series"]["T_core_max_C"], color="#1F77B4", lw=2.2,
             label=f"Immersion core max ({gap['T_core_max_C']:.1f} °C)")
    ax2.plot(tg, gap["series"]["T_face_max_C"], color="#2CA02C", lw=1.5, ls="--",
             label=f"Immersion can max ({gap['T_face_max_C']:.1f} °C)")
    ax2.plot(tg, gap["series"]["T_outlet_C"], color="#6BAED6", lw=1.4, ls=":",
             label=f"Immersion outlet ({gap['T_outlet_C']:.1f} °C)")
    ax2.axhline(65.0, color="k", ls="--", lw=1.1)
    ax2.text(10, 66.0, "USABC 2025 limit (65 °C)", fontsize=8, color="k")
    ax2.axhline(52.0, color="0.4", ls=":", lw=1.0)
    ax2.text(10, 53.0, "USABC 2020 limit (52 °C)", fontsize=8, color="0.4")
    ax2.set_xlim(0, 600)
    ax2.set_ylim(28, 92)
    ax2.set_xlabel("fast-charge time t [s] (4.8 C constant heat, 71.30 kW pack)")
    ax2.set_ylabel("temperature [°C] (T_in = 30.0 °C)")
    ax2.set_title("(b) 10-min transient CHT history (f = 0.955, forced convection)", fontsize=9.8, loc="left")
    ax2.legend(fontsize=7.8, loc="upper left", frameon=True, framealpha=0.9)
    ax2.spines[["top", "right"]].set_visible(False)

    out = os.path.join(OUT, "batt_sb2_row2d.png")
    fig.savefig(out, dpi=170, bbox_inches="tight")
    plt.close(fig)
    print("wrote", out)


def main():
    os.makedirs(OUT, exist_ok=True)
    if not _load_case("batt_sb2_gap_fc")[1]:           # the CFD fields are not in the public release
        print("CFD field output of batt_sb2_gap_fc not found: keeping the stored figures (needs a finished CFD run)")
        return
    if sys.argv[1:] == ["p150"]:
        return make_p150_thermal()
    res = json.load(open(os.path.join(ROOT, "results", "phase1", "battery", "cfd_batt_sb2.json")))
    make_final_thermal(res)
    make_case_4panel("batt_sb2_gap_fc", res["batt_sb2_gap_fc"])
    make_case_4panel("batt_sb2_plate_fc", res["batt_sb2_plate_fc"])
    make_row2d_and_transient(res)
    make_p150_thermal()


if __name__ == "__main__":
    main()
