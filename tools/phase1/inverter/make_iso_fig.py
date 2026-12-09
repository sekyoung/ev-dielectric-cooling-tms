"""Isometric view of a lattice case (user 11-20: 2-D cuts hide the gyroid's 3-D structure): the solid-fluid interface
(patch solid_to_fluid of the solid region) at the latest full-field time, coloured by wall temperature, with simple
Lambert shading; plus the die/heater footprints outlined underneath when the case has them.
Sampling as tools/phase1/inverter/make_case_figs.py (OpenFOAM `surfaces` function object, patch type, legacy ASCII VTK, cell values).
Output: report/phase1/inverter/figs/cfd_cases/<case>_iso.png (picked up by tools/phase1/inverter/make_fig_gallery.py).
Usage: .venv/bin/python tools/phase1/inverter/make_iso_fig.py <case> [--desktop] [--plot-only] [--elev 28] [--azim -58]
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import glob
import os
import subprocess
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from mpl_toolkits.mplot3d.art3d import Poly3DCollection  # noqa: E402

ROOT = projpaths.ROOT
import sys as _sys; _sys.path.insert(0, os.path.join(projpaths.ROOT, "calc")); from cfdpaths import cfd_case  # noqa: E402,E702  (cfd/<topic>/<case>, 11-25)
IMG = "docker.io/opencfd/openfoam-default:2406"
DESK = "window_fedora_sek@100.79.172.90"
case = sys.argv[1]
remote = "--desktop" in sys.argv
arg = lambda k, d: float(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
elev, azim = arg("--elev", 28.0), arg("--azim", -58.0)
cdir = os.path.join(cfd_case(case))
rd = f"/home/window_fedora_sek/thermocfd/{case}"

open(os.path.join(cdir, "system", "figIso"), "w").write(
    "FoamFile { version 2.0; format ascii; class dictionary; object figIso; }\n"
    "type surfaces; libs (sampling); region solid; writeControl writeTime; surfaceFormat vtk;\n"
    "formatOptions { vtk { format ascii; legacy true; precision 6; } }\n"
    "fields (T); interpolationScheme cell;\n"
    "surfaces { wall { type patch; patches (solid_to_fluid); interpolate false; triangulate false; } }\n")
lst = "ls -d {d}/processor0/[0-9]*/solid/T 2>/dev/null"
txt = subprocess.run(["ssh", "-n", DESK, lst.format(d=rd)] if remote else ["bash", "-c", lst.format(d=cdir)],
                     capture_output=True, text=True).stdout
times = sorted((float(p.split("/processor0/")[1].split("/")[0]), p.split("/processor0/")[1].split("/")[0]) for p in txt.split())
times = [t for t in times if t[0] > 0]
TSEL = times[-1][1] if times else None
if "--plot-only" not in sys.argv:
    if TSEL is None:
        sys.exit(f"{case}: no time with fields on disk")
    sh = ("source /usr/lib/openfoam/openfoam2406/etc/bashrc; cd {d}; "
          f"[ -f {TSEL}/solid/T ] || reconstructPar -allRegions -time {TSEL} > log.reconstructFig 2>&1; "
          f"postProcess -region solid -func figIso -fields \\\"(T)\\\" -time {TSEL} > log.figIso 2>&1")
    if remote:
        subprocess.run(["rsync", "-a", os.path.join(cdir, "system", "figIso"), f"{DESK}:{rd}/system/"], check=True)
        subprocess.run(["ssh", "-n", DESK, f"podman run --rm --userns=keep-id --ipc=host -v {rd}:{rd} {IMG} bash -c \"{sh.format(d=rd)}\""], check=True)
        subprocess.run(["rsync", "-a", f"{DESK}:{rd}/postProcessing/figIso/", os.path.join(cdir, "postProcessing", "figIso") + "/"], check=True)
    else:
        subprocess.run(["podman", "run", "--rm", "--userns=keep-id", "--ipc=host", "-v", f"{cdir}:{cdir}", IMG, "bash", "-c",
                        sh.format(d=cdir).replace('\\"', '"')], check=True)
hits = sorted(glob.glob(os.path.join(cdir, "postProcessing", "figIso", "*", "wall.vtk")), key=lambda p: float(p.split(os.sep)[-2]))
if not hits:
    sys.exit(f"{case}: no wall sample")
tok = open(hits[-1]).read().split()
i, pts, polys, T = 0, None, [], None
while i < len(tok):
    t = tok[i]
    if t == "POINTS":
        n = int(tok[i + 1]); pts = np.array(tok[i + 3:i + 3 + 3 * n], float).reshape(n, 3); i += 3 + 3 * n
    elif t == "POLYGONS":
        n = int(tok[i + 1]); i += 3
        for _ in range(n):
            k = int(tok[i]); polys.append([int(x) for x in tok[i + 1:i + 1 + k]]); i += 1 + k
    elif t == "FIELD":
        nf = int(tok[i + 2]); i += 3
        for _ in range(nf):
            name, nc, nt = tok[i], int(tok[i + 1]), int(tok[i + 2]); i += 4
            if name == "T":
                T = np.array(tok[i:i + nc * nt], float)
            i += nc * nt
    elif t == "SCALARS" and tok[i + 1] == "T":
        i += 5 if tok[i + 3] == "LOOKUP_TABLE" else 3
        T = np.array(tok[i:i + len(polys)], float); i += len(polys)
    else:
        i += 1
verts = [pts[p] * 1e3 for p in polys]
Tc = T - 273.15
nrm = np.array([np.cross(v[1] - v[0], v[2] - v[0]) for v in verts])
nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-30
el, az = np.radians(elev), np.radians(azim)
light = np.array([np.cos(el) * np.cos(az + 0.6), np.cos(el) * np.sin(az + 0.6), np.sin(el) + 0.3])
light /= np.linalg.norm(light)
shade = 0.55 + 0.45 * np.abs(nrm @ light)
cmap = plt.get_cmap("inferno")
lo, hi = np.percentile(Tc, 1), np.percentile(Tc, 99.5)
col = cmap(np.clip((Tc - lo) / (hi - lo), 0, 1))
col[:, :3] *= shade[:, None]
fig = plt.figure(figsize=(10.4, 7.6))
ax = fig.add_subplot(projection="3d")
ax.add_collection3d(Poly3DCollection(verts, facecolors=col, edgecolors="none", linewidths=0, antialiased=False))
P = pts * 1e3
ax.set_xlim(P[:, 0].min(), P[:, 0].max()); ax.set_ylim(P[:, 1].min(), P[:, 1].max()); ax.set_zlim(P[:, 2].min(), P[:, 2].max())
ext = np.ptp(P, axis=0)
shown = np.maximum(ext, 0.25 * ext.max())                 # very thin directions are stretched to stay visible
stretched = ["xyz"[k] for k in range(3) if shown[k] > ext[k] * 1.01]
ax.set_box_aspect(shown)
from matplotlib.ticker import MaxNLocator  # noqa: E402
for a_ in (ax.xaxis, ax.yaxis, ax.zaxis):
    a_.set_major_locator(MaxNLocator(5))
ax.view_init(elev=elev, azim=azim)
ax.set_xlabel("x [mm]", fontsize=10.5, labelpad=8)
ax.set_ylabel("y [mm]", fontsize=10.5, labelpad=8)
ax.set_zlabel("z [mm]", fontsize=10.5, labelpad=8)
ax.tick_params(labelsize=9.5)

# Outline die footprints (at z = 0 spreader base) and cleared jet slot (at z = 4 cover) for module cases
if case.startswith("mod_"):
    z0_d, ztop_d = P[:, 2].min(), P[:, 2].max()
    for y0, y1 in ((0.0, 2.5), (5.04, 10.04)):
        xd = [4.5, 9.5, 9.5, 4.5, 4.5]
        yd = [y0, y0, y1, y1, y0]
        ax.plot(xd, yd, [z0_d] * 5, color="#00d2ff", lw=2.0, ls="--", zorder=20)
    if "jetc" in case:
        for y0, y1 in ((0.0, 2.5), (5.04, 10.04)):
            xs = [6.5, 7.5, 7.5, 6.5, 6.5]
            ys = [y0, y0, y1, y1, y0]
            ax.plot(xs, ys, [ztop_d] * 5, color="#1f6fb4", lw=2.2, zorder=20)
            ax.plot(xs, ys, [z0_d] * 5, color="#1f6fb4", lw=1.2, ls=":", zorder=20)     # slot projected onto the die plane
            for xc, yc in ((6.5, y0), (7.5, y0), (6.5, y1), (7.5, y1)):                 # vertical alignment: slot over die centre
                ax.plot([xc, xc], [yc, yc], [z0_d, ztop_d], color="#1f6fb4", lw=1.0, ls=":", zorder=20)
        ax.text2D(0.02, -0.09,
                  "Cyan dashed (z = 0): SiC die footprints (half + full die)\n"
                  "Blue solid (z = 4 mm): cleared jet-slot inlet; blue dotted: its\n"
                  "  vertical projection onto z = 0, centred on each die (x = 7 mm)\n"
                  "White star: peak wetted-wall temperature\n"
                  "Colour scale: wetted solid–fluid wall (Cu die peak is hotter)",
                  transform=ax.transAxes, fontsize=8.8, color="#222",
                  bbox=dict(fc="white", ec="#bbb", alpha=0.9, boxstyle="round,pad=0.3"))

# peak wetted-wall temperature: face with the highest T, marked at its centroid
kmax = int(np.argmax(Tc)); cpk = verts[kmax].mean(axis=0)
ax.scatter(*cpk, marker="*", s=260, c="white", edgecolors="black", linewidths=1.0, zorder=30, depthshade=False)
from mpl_toolkits.mplot3d import proj3d  # noqa: E402
fig.canvas.draw()
x2, y2, _ = proj3d.proj_transform(*cpk, ax.get_proj())
ax.annotate(f"peak wetted wall {Tc[kmax]:.1f} °C\n(x {cpk[0]:.1f}, y {cpk[1]:.1f}, z {cpk[2]:.1f} mm)", xy=(x2, y2), xycoords="data",
            xytext=(-95, 115), textcoords="offset points", fontsize=9.0, color="#111", ha="center", zorder=31,
            bbox=dict(fc="white", ec="#888", alpha=0.95, boxstyle="round,pad=0.25"), arrowprops=dict(arrowstyle="-|>", color="#111", lw=1.0))
print(f"peak wetted wall {Tc[kmax]:.2f} C at {cpk.round(2)} mm")
sm = plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(lo, hi))
cb = fig.colorbar(sm, ax=ax, shrink=0.58, pad=0.14)
cb.set_label("wetted wall temperature [°C] (solid–fluid interface)", fontsize=10.5)
cb.ax.tick_params(labelsize=9.5)
if case == "mod_jetc_q3.33":
    title = ("Jet-fed gyroid (jetc) quarter module — solid–fluid interface (standard c16 mesh)\n"
             "AC-110 65 °C inlet, 3.33 L/min/module (15 × 17 × 4 mm quarter domain)")
elif case.startswith("mod_"):
    title = f"Inverter quarter module ({case.replace('mod_', '')}) — solid–fluid interface"
else:
    title = f"Solid–fluid interface, isometric ({len(polys)} faces)"
if stretched:
    title += f"\n({', '.join(stretched)} stretched for visibility, not to scale)"
ax.set_title(title, fontsize=11.0, fontweight="bold", pad=10)
out = os.path.join(ROOT, "report", "phase1", "inverter", "figs", "cfd_cases", f"{case}_iso.png")
fig.savefig(out, dpi=180, bbox_inches="tight", pad_inches=0.18); plt.close(fig)
print("wrote", os.path.relpath(out, ROOT))
