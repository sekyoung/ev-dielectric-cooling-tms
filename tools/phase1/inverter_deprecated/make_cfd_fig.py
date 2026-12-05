"""CFD figure for the report: T and |U| on the mid-height plane and near the base (design A pin bank).
Run: .venv/bin/python tools/phase1/inverter_deprecated/make_cfd_fig.py cfd/A_pinbank_m1
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import glob
import json
import os
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.tri as mtri

case = sys.argv[1]
ROOT = projpaths.ROOT
m = json.load(open(os.path.join(case, "case_meta.json")))


def load(name, field):
    f = sorted(glob.glob(os.path.join(case, "postProcessing", "*", "*", f"{field}_{name}.raw")))[-1]
    a = np.loadtxt(f, comments="#")
    return a


fig, axs = plt.subplots(3, 1, figsize=(10, 6.6), sharex=True)
for ax, (plane, field, title, cmap) in zip(axs, [("midZ", "U", "|U| [m/s], mid-height plane (z = 3 mm)", "Blues"),
                                                  ("midZ", "T", "θ = (T − T_in)/(T_w − T_in), mid-height plane", "inferno"),
                                                  ("nearBase", "T", "θ at z = 0.15 mm above the heated base", "inferno")]):
    a = load(plane, field)
    x, y = a[:, 0] * 1e3, a[:, 1] * 1e3
    v = np.linalg.norm(a[:, 3:6], axis=1) if field == "U" else np.clip(a[:, 3], 0.0, 1.0)
    xs = np.concatenate([x, x]); ys = np.concatenate([y, 2 * m["ST"] * 1e3 - y]); vs = np.concatenate([v, v])  # mirror once
    tri = mtri.Triangulation(xs, ys)
    lev = np.linspace(0, 1, 41) if field == "T" else np.linspace(0, vs.max(), 41)
    t = ax.tricontourf(tri, vs, levels=lev, cmap=cmap)
    ax.set_aspect("equal")
    ax.set_title(title, loc="left", fontsize=9)
    ax.set_ylabel("y [mm]")
    fig.colorbar(t, ax=ax, fraction=0.02, pad=0.01)
axs[-1].set_xlabel("x [mm]  (flow →; pin array from 2.0 to %.1f mm; plotted two transverse periods)" % (2 + m["LARR"] * 1e3))
fig.suptitle("Fig. 7  CFD of design A's pin bank (AC-110, V = 0.272 m/s, Pr = 57.6, laminar)", fontsize=11, weight="bold")
fig.tight_layout()
for ext in ("png", "svg"):
    fig.savefig(os.path.join(ROOT, "figs", "phase1", "inverter_deprecated", f"fig7_cfd_A.{ext}"), dpi=200, bbox_inches="tight")
print("wrote figs/phase1/inverter_deprecated/fig7_cfd_A")
