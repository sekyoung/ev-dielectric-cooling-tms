"""Final battery design: thermal distribution figure for the 'Final decisions' section (2026-11-22).

(a) chosen design: x-y temperature section of the plain 2 mm gap with the cell cores on both sides (case batt_cP2,
    55 kW, AC-110 30 C, worst-gap flow 0.919 x mean, anisotropic core), true coordinates;
(b) conventional bottom cold plate at the same operating point (batt_CPA_f919), same colour scale;
(c) pack map: hottest cell-face temperature of every gap, 4 rows x 45 gaps, from the nominal manifold solution of the
    chosen design (calc/phase1/battery/batt_manifold.py: face = 30 C + 0.20 K + 4.41 K / f, f = gap flow / mean; no tolerances).
Output: report/phase1/battery/figs/batt_final_thermal.png.  Run: .venv/bin/python tools/phase1/battery/make_batt_final_fig.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = projpaths.ROOT
import sys as _sys; _sys.path.insert(0, os.path.join(projpaths.ROOT, "calc")); from cfdpaths import cfd_case  # noqa: E402,E702  (cfd/<topic>/<case>, 11-25)
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "calc"))
import make_batt_cfd_figs as F  # noqa: E402
import batt_manifold as M  # noqa: E402

OUT = os.path.join(ROOT, "report", "phase1", "battery", "figs", "batt_final_thermal.png")
T_IN = 30.0


def case(name):
    d = os.path.join(cfd_case(name))
    meta = json.load(open(os.path.join(d, "case_meta.json")))
    plane = "zch" if "a_stretch" not in meta else "zmid"
    return meta, F.sections(d, plane)


fig = plt.figure(figsize=(14, 9.6))
gs = fig.add_gridspec(2, 3, width_ratios=[1.25, 1.0, 0.05], height_ratios=[1.15, 1.0], hspace=0.42, wspace=0.28)
mP, sP = case("batt_cP2")
mC, sC = case("batt_CPA_f919")
tmax = max(np.concatenate([s[3] for s in sP + sC]).max() - mP["T_in"], 0.1)
norm = matplotlib.colors.Normalize(vmin=T_IN, vmax=T_IN + tmax)


def field(ax, meta, secs, title):
    pcs = []
    for reg, pts, polys, T in secs:
        P = pts.copy()
        P[:, 1] = F.unstretch(meta, P[:, 1])
        verts = [P[p][:, [0, 1]] * 1e3 for p in polys]
        pc = matplotlib.collections.PolyCollection(verts, array=T - meta["T_in"] + T_IN, cmap="inferno", norm=norm,
                                                   edgecolors="face", linewidths=0.05)
        ax.add_collection(pc)
        pcs.append(np.vstack(verts))
    P = np.vstack(pcs)
    ax.set_xlim(P[:, 0].min(), P[:, 0].max()); ax.set_ylim(P[:, 1].min(), P[:, 1].max())
    ax.set_title(title, fontsize=10, loc="left")
    ax.set_xlabel("x along the flow [mm]")
    return pc


ax = fig.add_subplot(gs[0, 0])
pc = field(ax, mP, sP, "(a) Chosen: immersion, plain 2 mm gap (worst-gap flow)")
ax.set_ylabel("y across the cells [mm] (gap at 0–2 mm)")
ax.annotate("coolant enters\n(30 °C)", (2, 1), (18, 12), fontsize=8, color="white",
            arrowprops=dict(arrowstyle="->", color="white", lw=0.8))
ax.text(62, 17, "cell core (cell B)", color="k", fontsize=8, ha="center")
ax.text(62, -21, "cell core (cell A)", color="k", fontsize=8, ha="center")
ax.text(100, 2.8, "gap", color="white", fontsize=8)
ax.text(123, 24, f"hottest core {T_IN + 7.26:.1f} °C (cell mid-plane, outlet end)", fontsize=8.5, ha="right", va="top", color="k",
        bbox=dict(fc="white", ec="none", alpha=0.8, pad=1))

ax = fig.add_subplot(gs[0, 1])
field(ax, mC, sC, "(b) Rejected: bottom cold plate (same flow, AC-110)")
ax.set_ylabel("y up the cell [mm] (plate at the bottom)")
ax.set_aspect("auto")
ax.text(168, 126, f"hottest core {T_IN + 9.38:.1f} °C", fontsize=8.5, ha="right", va="top", color="k",
        bbox=dict(fc="white", ec="none", alpha=0.8, pad=1))
cax = fig.add_subplot(gs[0, 2])
cb = fig.colorbar(pc, cax=cax)
cb.set_label("temperature [°C] (55 kW, inlet 30 °C)")

# (c) pack map from the nominal manifold solution of the chosen design
ch = json.load(open(os.path.join(ROOT, "results", "phase1", "battery", "batt_manifold.json")))["chosen"]
Qr, dp, f = M.pack(ch["Nr"], ch["n"], ch["a_mm"] * 1e-3, ch["A_mm"] * 1e-3, ch["row"], ch["pack"],
                   tuple(x * 1e-3 for x in ch["slot_mm"]))
face = T_IN + M.WALL + M.RISE / f
ax = fig.add_subplot(gs[1, :2])
im = ax.imshow(face, cmap="inferno", aspect="auto", vmin=face.min() - 0.05, vmax=face.max() + 0.05,
               extent=(0.5, ch["n"] + 0.5, ch["Nr"] + 0.5, 0.5))
for j in range(ch["Nr"]):
    i = int(np.argmax(face[j]))
    ax.plot(i + 1, j + 1, marker="o", mfc="none", mec="cyan", ms=9)
ax.set_yticks(range(1, ch["Nr"] + 1), [f"row {j + 1}" for j in range(ch["Nr"])])
ax.set_xlabel("gap position along the row (row inlet at the left, outlet at the right: Z-type row)")
ax.set_title(f"(c) Pack map: hottest cell-face temperature of every gap, {ch['Nr']} rows × {ch['n']} gaps "
             f"(nominal manifold; circles = hottest gap of each row)", fontsize=10, loc="left")
cb2 = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.01)
cb2.set_label("face max [°C]")
ax.text(0.99, -0.32, f"spread over the pack {face.min():.2f}–{face.max():.2f} °C (even split would give "
        f"{T_IN + M.WALL + M.RISE:.2f} °C everywhere); with build tolerances the worst gap reaches ≈ {T_IN + 5.14:.1f} °C "
        f"(Monte Carlo median)", transform=ax.transAxes, ha="right", fontsize=8.5)
fig.savefig(OUT, dpi=160, bbox_inches="tight")
print("wrote", OUT, f"face {face.min():.2f}-{face.max():.2f} C")
