"""3-D CFD of one battery gap: mid-gap speed, steady cell-face temperature rise (uniform wall flux, oil conduction
only) and the model-B oil rise on the CFD flow, per case.  Fields from calc/phase1/battery/cfd_batt_spread_post.py.
Writes: report/phase1/battery/gap_spread_cfd.png.  Run: .venv/bin/python tools/phase1/battery/make_gap_spread_cfd_fig.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LogNorm

z = np.load(os.path.join(projpaths.ROOT, "results", "phase1", "battery", "batt_spread_fields.npz"))
ROWS = [("centre_drive_f", "centre slot, 18 L/min, 4.05 kW"), ("centre_fc_ft", "centre slot, 120 L/min, 33.3 kW"),
        ("three_fc_f", "3 slots, 120 L/min, 33.3 kW"), ("end_fc_c", "end slot, 120 L/min, 33.3 kW (coarse mesh)")]
fig, ax = plt.subplots(len(ROWS), 3, figsize=(15, 8), sharex=True, sharey=True, layout="constrained")
for i, (case, label) in enumerate(ROWS):
    f = {k: z[f"batt_spread_{case}/{k}"] for k in ("x", "y", "speed", "face_show", "xB", "yB", "riseB")}
    face = f["face_show"] * (33.3 / 71.3 if "fc" in case else 1.0)
    panels = [(f["x"], f["y"], f["speed"], LogNorm(1e-3, 5), "viridis", "mid-gap speed [m/s]"),
              (f["x"], f["y"], np.maximum(face, 1), LogNorm(1, 1000), "inferno", "steady face rise, oil conduction only [K]"),
              (f["xB"], f["yB"], f["riseB"], None, "inferno", "model-B oil rise on this flow [K]")]
    for j, (x, y, a, norm, cmap, title) in enumerate(panels):
        kw = dict(norm=norm) if norm else dict(vmin=0, vmax=30)
        im = ax[i, j].pcolormesh(x * 1e3, y * 1e3, a, cmap=cmap, shading="auto", rasterized=True, **kw)
        ax[i, j].set_aspect("equal")
        ax[i, j].set_title(f"{label}" + (f", max {a.max():.0f} K" if j else ""), fontsize=9)
        if i == len(ROWS) - 1:
            fig.colorbar(im, ax=ax[:, j], orientation="horizontal", shrink=0.8, label=title, extend="max")
            ax[i, j].set_xlabel("x [mm]")
    ax[i, 0].set_ylabel("y [mm]")
out = os.path.join(projpaths.ROOT, "report", "phase1", "battery", "gap_spread_cfd.png")
fig.savefig(out, dpi=150)
print("wrote", out)
