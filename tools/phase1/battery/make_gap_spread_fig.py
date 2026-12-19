"""Streamlines + oil temperature rise in one battery gap, slot at centre and at the end, drive and 4.8 C (model
calc/phase1/battery/gap_spread_model.py; cell-coupled heat: drive steady, fast charge at 600 s; no buoyancy).
Writes: report/phase1/battery/gap_spread.png.  Run: .venv/bin/python tools/phase1/battery/make_gap_spread_fig.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import gap_spread_model as M

fig, ax = plt.subplots(2, 2, figsize=(12, 5.2), sharex=True, sharey=True, layout="constrained")
cols = [("drive", None, "Drive 18 L/min, 4.05 kW, steady"), ("fc_model", 600, "4.8 C, 120 L/min, 33.3 kW, t = 600 s")]
for i, inlet in enumerate(("centre", "end")):
    for j, (case, t_end, title) in enumerate(cols):
        g, f, To, _, _ = M.solve(inlet, case, 1.5e-3, model="cell", t_end=t_end)
        a, x, y = ax[i, j], g.x * 1e3, g.y * 1e3
        rise = (To - M.T_IN).reshape(g.ny, g.nx)
        im = a.pcolormesh(x, y, rise, cmap="inferno", vmin=0, vmax=[40, 30][j], shading="auto", rasterized=True)
        ux, uy = g.velocity(f)
        # streamplot needs exactly uniform spacing
        a.streamplot(np.linspace(x[0], x[-1], g.nx), np.linspace(y[0], y[-1], g.ny), ux, uy, color="white",
                     linewidth=0.6, density=(1.6, 0.6), arrowsize=0.7)
        a.set_aspect("equal")
        a.set_title(f"{title}: slot at {inlet}, max {rise.max():.0f} K", fontsize=10)
        if i == 1:
            fig.colorbar(im, ax=ax[:, j], orientation="horizontal", shrink=0.8, extend="max",
                         label="gap-mean oil temperature rise [K]")
            a.set_xlabel("x along the 429 mm width [mm]")
    ax[i, 0].set_ylabel("y, flow height [mm]")
out = os.path.join(projpaths.ROOT, "report", "phase1", "battery", "gap_spread.png")
fig.savefig(out, dpi=170)
print("wrote", out)
