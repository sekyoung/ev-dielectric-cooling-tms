"""Mesh and temperature sections of the battery same-operating-point CFD set (2026-11-21, user: plot mesh and thermal
distribution of the runs to cross-check).

Cases: plate baseline (tools/phase1/battery/cfd_case_batt_plate.py, batt_CPA_f919) and immersion gaps with anisotropic cell cores
(tools/phase1/battery/cfd_case_batt_cell.py: batt_cP2, batt_cP4, batt_cR4). Reads the VTK cut-cell sections written at the last time
(postProcessing/sec_<region>/<time>/<plane>.vtk), colours each cut cell by its own T (no interpolation) and draws
the cell edges for the mesh panels. Immersion cores were solved in a stretched through-thickness coordinate
(factor a, case_meta.json); the plots map them back to true coordinates.
Output: report/phase1/battery/figs/batt_sameop_<case>.png (per case: mesh zoom, x-y section, y-z section) and
report/phase1/battery/figs/batt_sameop_compare.png (rises above inlet for all cases, from results/phase1/battery/cfd_batt_sameop.json).
Run: .venv/bin/python tools/phase1/battery/make_batt_cfd_figs.py [case_dirs...]
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import glob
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
OUT = os.environ.get('FIG_OUT') or os.path.join(ROOT, "report", "phase1", "battery", "figs")
LABEL = {"batt_CPA_f919": "Bottom cold plate (baseline), AC-110", "batt_cP2": "Immersion P2: plain 2 mm gap (overall best)",
         "batt_cP4": "Immersion P4: plain 4 mm gap (pressure best)", "batt_cR4": "Immersion R4: straight fins, 4 mm gap (heat best)"}


def read_vtk(path):
    tok = open(path).read().split()
    i = tok.index("POINTS")
    npnt = int(tok[i + 1])
    pts = np.array(tok[i + 3:i + 3 + 3 * npnt], float).reshape(-1, 3)
    j = tok.index("POLYGONS")
    npol, k = int(tok[j + 1]), j + 3
    polys = []
    for _ in range(npol):
        m = int(tok[k])
        polys.append([int(v) for v in tok[k + 1:k + 1 + m]])
        k += 1 + m
    c = tok.index("CELL_DATA")
    t = tok.index("T", c)
    T = np.array(tok[t + 4:t + 4 + npol], float)
    return pts, polys, T


def sections(case, plane):
    out = []
    for d in sorted(glob.glob(os.path.join(case, "postProcessing", "sec_*"))):
        reg = os.path.basename(d)[4:]
        times = sorted(os.listdir(d), key=float)
        f = os.path.join(d, times[-1], plane + ".vtk")
        if os.path.exists(f):
            out.append((reg,) + read_vtk(f))
    return out


def unstretch(meta, y):
    if "a_stretch" not in meta:
        return y
    a, lo, hi = meta["a_stretch"], -meta["t_can"], meta["gap"] + meta["t_can"]
    return np.where(y < lo, lo + (y - lo) / a, np.where(y > hi, hi + (y - hi) / a, y))


def draw(ax, secs, meta, axes, T_in, norm=None, mesh=False, cmap="inferno"):
    allp = []
    for reg, pts, polys, T in secs:
        P = pts.copy()
        P[:, 1] = unstretch(meta, P[:, 1])
        verts = [P[p][:, axes] * 1e3 for p in polys]
        if mesh:
            fc = {"fluid": "#cfe3f5", "core": "#f3d9c6", "coreA": "#f3d9c6", "coreB": "#f3d9c6", "tim": "#e0e0a0",
                  "plate": "#c8c8c8", "can": "#a8a8a8", "canA": "#a8a8a8", "canB": "#a8a8a8"}.get(reg, "white")
            pc = PolyCollection(verts, facecolors=fc, edgecolors="k", linewidths=0.15)
        else:
            pc = PolyCollection(verts, array=T - T_in, cmap=cmap, norm=norm, edgecolors="face", linewidths=0.05)
        ax.add_collection(pc)
        allp.append(np.vstack(verts))
    allp = np.vstack(allp)
    return pc, allp


def case_fig(case):
    meta = json.load(open(os.path.join(case, "case_meta.json")))
    name = os.path.basename(case)
    plate = "a_stretch" not in meta
    xy, yz = ("zch", "x90") if plate else ("zmid", "x90")
    sxy, syz = sections(case, xy), sections(case, yz)
    if not sxy:
        print("no sections in", case)
        return
    T_in = meta["T_in"]
    allT = np.concatenate([s[3] for s in sxy + syz]) - T_in
    norm = matplotlib.colors.Normalize(vmin=0, vmax=float(allT.max()))
    fig, axs = plt.subplots(1, 4, figsize=(19, 5.2), gridspec_kw=dict(width_ratios=[1, 0.8, 1.6, 0.9], wspace=0.35))
    # (a) mesh zoom
    _, P = draw(axs[0], sxy, meta, [0, 1], T_in, mesh=True)
    if plate:
        axs[0].set_xlim(150, 173); axs[0].set_ylim(0, 20)
        axs[0].set_title("(a) mesh, x-y section through a channel\n(zoom: plate, TIM, can bottom, core)", fontsize=9)
    else:
        axs[0].set_xlim(115, 125); axs[0].set_ylim(-6, meta["gap"] * 1e3 + 6)
        axs[0].set_title("(a) mesh, x-y section (zoom at the outlet:\ncore, can, gap, can, core; true coordinates"
                         + ("; cut between the fins" if meta.get("fins") else "") + ")", fontsize=9)
    axs[0].set_xlabel("x [mm] (flow)"); axs[0].set_ylabel("y [mm]"); axs[0].set_aspect("equal")
    # (b) mesh zoom on the y-z section at x = 0.9 L: shows the fins (cut lengthwise they are invisible in (a))
    draw(axs[1], syz, meta, [2, 1], T_in, mesh=True)
    if plate:
        axs[1].set_xlim(0, meta["zw"] * 1e3); axs[1].set_ylim(0, 8)
        axs[1].set_title("(b) mesh, y-z section at x = 0.9 L\n(zoom: channels, plate, TIM, can)", fontsize=9)
    else:
        axs[1].set_xlim(0, meta["zh"] * 1e3); axs[1].set_ylim(-1.5, meta["gap"] * 1e3 + 1.5)
        axs[1].set_title("(b) mesh, y-z section at x = 0.9 L\n(zoom on the gap" + ("; Al fins grey)" if meta.get("fins") else ")"),
                         fontsize=9)
    axs[1].set_xlabel("z [mm]"); axs[1].set_ylabel("y [mm]"); axs[1].set_aspect("auto" if plate else "equal")
    # (c) x-y temperature
    pc, P = draw(axs[2], sxy, meta, [0, 1], T_in, norm=norm)
    axs[2].set_xlim(P[:, 0].min(), P[:, 0].max()); axs[2].set_ylim(P[:, 1].min(), P[:, 1].max())
    axs[2].set_aspect("equal" if plate else "auto")
    axs[2].set_xlabel("x [mm] (flow)"); axs[2].set_ylabel("y [mm]" + (" (up)" if plate else " (across the gap; core to mid-plane)"))
    axs[2].set_title("(c) T − T_in, x-y section" + (" through the first channel" if plate else " (mid-slice)"), fontsize=9)
    # (d) y-z temperature at x = 0.9 L
    pc2, P = draw(axs[3], syz, meta, [2, 1], T_in, norm=norm)
    axs[3].set_xlim(P[:, 0].min(), P[:, 0].max()); axs[3].set_ylim(P[:, 1].min(), P[:, 1].max())
    axs[3].set_aspect("auto")
    axs[3].set_xlabel("z [mm]"); axs[3].set_ylabel("y [mm]")
    axs[3].set_title("(d) T − T_in, y-z section at x = 0.9 L", fontsize=9)
    cb = fig.colorbar(pc, ax=axs[2:], shrink=0.85, pad=0.06)
    cb.set_label("T − T_in [K] (55 kW, AC-110 at 30 °C)")
    fig.suptitle(LABEL.get(name, name) + f" — per-cell flow {meta.get('FF', 1.0):.3f} × mean", fontsize=11)
    os.makedirs(OUT, exist_ok=True)
    f = os.path.join(OUT, f"batt_sameop_{name}.png")
    fig.savefig(f, dpi=170, bbox_inches="tight")
    plt.close(fig)
    print("wrote", f)


def compare_fig():
    p = os.path.join(ROOT, "results", "phase1", "battery", "cfd_batt_sameop.json")
    if not os.path.exists(p):
        return
    r = json.load(open(p))
    keys = [k for k in ("batt_CPA_f919", "batt_cP2", "batt_cP4", "batt_cR4") if k in r]
    fig, ax = plt.subplots(figsize=(8.5, 4))
    xs = np.arange(len(keys))
    for i, (q, lab, col) in enumerate((("bulk_rise", "coolant rise", "#4C78A8"), ("surface_max", "hottest cell surface", "#F58518"),
                                       ("core_max", "hottest cell core", "#B23A48"))):
        v = [r[k][q] for k in keys]
        ax.bar(xs + (i - 1) * 0.26, v, 0.26, label=lab, color=col)
        for x, y in zip(xs + (i - 1) * 0.26, v):
            ax.text(x, y + 0.1, f"{y:.2f}", ha="center", fontsize=7)
    ax.set_xticks(xs, [LABEL[k].split(":")[0].replace("Bottom cold plate (baseline), AC-110", "Cold plate\n(baseline)") for k in keys])
    ax.set_ylabel("rise above inlet [K]")
    ax.set_title("Same operating point: 55 kW, AC-110 30 °C, per-cell flow 0.919 × mean (worst gap of the splitter)", fontsize=9)
    ax.legend(fontsize=8, frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    f = os.path.join(OUT, "batt_sameop_compare.png")
    fig.savefig(f, dpi=170, bbox_inches="tight")
    plt.close(fig)
    print("wrote", f)


if __name__ == "__main__":
    cases = sys.argv[1:] or [os.path.join(cfd_case(c)) for c in LABEL]
    for c in cases:
        if os.path.isdir(os.path.join(c, "postProcessing")):
            case_fig(c)
    compare_fig()
