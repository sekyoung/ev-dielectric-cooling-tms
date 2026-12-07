"""Per-case CFD figures for report/phase1/inverter/appendix_cfd_notes.typ (user 11-20: mesh, streamlines, temperature).

For each case: cutting planes through the latest written time of both regions (OpenFOAM `postProcess` with a
`surfaces` function object, legacy-ASCII VTK, cell values, no interpolation), then matplotlib:
  panel 1 mesh (fluid blue, solid grey edges), panel 2 temperature in both regions (shared scale, deg C),
  panel 3 in-plane velocity magnitude with streamlines (fluid; streamlines from the in-plane components
  interpolated to a regular grid, so they show the projected flow, not 3-D particle paths).
Planes per family (domain bounds from system/blockMeshDict, offsets of 0.5 % keep them off symmetry planes):
  sung*  : y ~ 0 (x-z through the jet row) and x = first jet centre (y-z cross-section through one jet)
  osman* : y ~ 0 (x-z through the jet axis) and z = 0.3 mm (x-y through the pins just above the base)
  mod_*  : y' = 7.54 mm (x-z through the centre of the full die) and x = 7 mm (y-z through the slot / die centre)
  moreno*: y = channel centre (x-z along a channel under the slot) and z = 2 mm (x-y across the fins)
  G_*    : y = W/2 (x-z along the flow) and x = L/2 (y-z cross-section)
  other  : y mid and x mid (generic)
Field data must still be on disk (decomposed): local cases in cfd/<case>, desktop cases in ~/thermocfd/<case> on
the desktop (use --desktop; the samples are copied back).
(12-05: desktop ~/thermocfd archived to jinjuserver:/data/thermocfd_desktop; rsync the case back first.) Runs reconstructPar -latestTime first (serial, one core).
Output: report/phase1/inverter/figs/cfd_cases/<case>_<plane>.png
Usage: .venv/bin/python tools/phase1/inverter/make_case_figs.py <case> [--desktop] [--zoom a0,a1,b0,b1 (mm, mesh panel)] [--plot-only]
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import glob
import json
import os
import re
import subprocess
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.collections import PolyCollection  # noqa: E402
from scipy.interpolate import griddata  # noqa: E402

ROOT = projpaths.ROOT
import sys as _sys; _sys.path.insert(0, os.path.join(projpaths.ROOT, "calc")); from cfdpaths import cfd_case  # noqa: E402,E702  (cfd/<topic>/<case>, 11-25)
IMG = "docker.io/opencfd/openfoam-default:2406"
DESK = "window_fedora_sek@100.79.172.90"
case = sys.argv[1]
remote = "--desktop" in sys.argv
zoom = None
if "--zoom" in sys.argv:
    zoom = [float(v) * 1e-3 for v in sys.argv[sys.argv.index("--zoom") + 1].split(",")]
cdir = os.path.join(cfd_case(case))
meta = json.load(open(os.path.join(cdir, "case_meta.json")))

# ---------------- planes
v = re.search(r"vertices\s*\((.*?)\);", open(os.path.join(cdir, "system", "blockMeshDict")).read(), re.S).group(1)
P = np.array([float(t) for t in re.findall(r"[-+0-9.eE]+", v)]).reshape(-1, 3)
lo, hi = P.min(0), P.max(0)
ext = hi - lo
if case.startswith("sung"):
    lj = 1.43e-3 if meta.get("n_jets", 14) == 14 else 20e-3 / meta["n_jets"]
    planes = {"jetrow_xz": ((0, lo[1] + 0.005 * ext[1], 0), (0, 1, 0)), "jet_yz": ((lj / 2, 0, 0), (1, 0, 0))}
elif case.startswith("osman"):                          # jet axis at x = y = 0; pins from z = 0 (base top) to 4 mm
    planes = {"jet_xz": ((0, lo[1] + 0.005 * ext[1], 0), (0, 1, 0)), "pins_xy_z0.3": ((0, 0, 0.3e-3), (0, 0, 1))}
elif case.startswith("mod_"):                           # module: full die at y' 5.04..10.04 mm, slot column x = 7 mm
    planes = {"die_xz": ((0, 7.54e-3, 0), (0, 1, 0)), "slot_yz": ((7.0e-3, 0, 0), (1, 0, 0))}
elif case.startswith("moreno"):                         # slot centre at x = 0, fins along x, fin mid-planes at y = 0
    planes = {"channel_xz": ((0, 0.1e-3 + 0.2125e-3, 0), (0, 1, 0)), "fins_xy_mid": ((0, 0, 2e-3), (0, 0, 1))}
elif case.startswith("G_"):
    planes = {"mid_xz": ((0, lo[1] + 0.5 * ext[1], 0), (0, 1, 0)), "mid_yz": ((lo[0] + 0.5 * ext[0], 0, 0), (1, 0, 0))}
else:
    planes = {"mid_xz": ((0, lo[1] + 0.5 * ext[1], 0), (0, 1, 0)), "mid_yz": ((lo[0] + 0.5 * ext[0], 0, 0), (1, 0, 0))}
surf = "".join(f"    {n} {{ type cuttingPlane; planeType pointAndNormal; pointAndNormalDict {{ point ({p[0]:.9g} {p[1]:.9g} {p[2]:.9g}); "
               f"normal ({q[0]} {q[1]} {q[2]}); }} interpolate false; triangulate false; }}\n" for n, (p, q) in planes.items())
for reg in ("fluid", "solid"):                       # one -func dict per region (postProcess -func reads it flat)
    nm = "fig" + reg.capitalize()
    open(os.path.join(cdir, "system", nm), "w").write(
        f"FoamFile {{ version 2.0; format ascii; class dictionary; object {nm}; }}\n"
        f"type surfaces; libs (sampling); region {reg}; writeControl writeTime; surfaceFormat vtk;\n"
        "formatOptions { vtk { format ascii; legacy true; precision 7; } }\n"
        "fields (T U); interpolationScheme cell;\nsurfaces {\n" + surf + "}\n")

# ---------------- sample (in the container, local or on the desktop)
# latest time that holds the full fields (a stopped run can leave a newer time with function-object output only)
lst = ("ls -d {d}/processor0/[0-9]*/solid/T {d}/processor0/[0-9]*/fluid/U 2>/dev/null")
if remote:
    rd0 = f"/home/window_fedora_sek/thermocfd/{case}"
    txt = subprocess.run(["ssh", "-n", DESK, lst.format(d=rd0)], capture_output=True, text=True).stdout
else:
    txt = subprocess.run(["bash", "-c", lst.format(d=cdir)], capture_output=True, text=True).stdout
ts = {}
for ln in txt.split():
    t = ln.split("/processor0/")[1].split("/")[0]
    ts[t] = ts.get(t, 0) + 1
full = sorted((float(t), t) for t, k in ts.items() if k == 2 and float(t) > 0)
TSEL = full[-1][1] if full else None
if TSEL is None and "--plot-only" not in sys.argv:
    sys.exit(f"{case}: no time with full fields on disk")
sh = ("source /usr/lib/openfoam/openfoam2406/etc/bashrc; cd {d}; "
      f"reconstructPar -allRegions -time {TSEL} > log.reconstructFig 2>&1; "
      f"postProcess -region fluid -func figFluid -fields \"(T U)\" -time {TSEL} > log.figPlanes.fluid 2>&1; "
      f"postProcess -region solid -func figSolid -fields \"(T)\" -time {TSEL} > log.figPlanes.solid 2>&1")
if "--plot-only" in sys.argv:
    pass
elif remote:
    rd = f"/home/window_fedora_sek/thermocfd/{case}"
    subprocess.run(["rsync", "-a", os.path.join(cdir, "system", "figFluid"), os.path.join(cdir, "system", "figSolid"), f"{DESK}:{rd}/system/"], check=True)
    subprocess.run(["ssh", "-n", DESK, f"podman run --rm --userns=keep-id --ipc=host -v {rd}:{rd} {IMG} bash -c '{sh.format(d=rd)}'"], check=True)
    subprocess.run(["rsync", "-a", f"{DESK}:{rd}/postProcessing/", os.path.join(cdir, "postProcessing") + "/"], check=True)
else:
    subprocess.run(["podman", "run", "--rm", "--userns=keep-id", "--ipc=host", "-v", f"{cdir}:{cdir}", IMG, "bash", "-c",
                    sh.format(d=cdir)], check=True)


def read_vtk(path):
    """Legacy ASCII VTK polydata from OpenFOAM's surface writer -> (points, polygons, {field: cell data})."""
    tok = open(path).read().split()
    i, pts, polys, data = 0, None, [], {}
    while i < len(tok):
        t = tok[i]
        if t == "POINTS":
            n = int(tok[i + 1]); pts = np.array(tok[i + 3:i + 3 + 3 * n], float).reshape(n, 3); i += 3 + 3 * n
        elif t == "POLYGONS":
            n = int(tok[i + 1]); i += 3
            for _ in range(n):
                k = int(tok[i]); polys.append([int(x) for x in tok[i + 1:i + 1 + k]]); i += 1 + k
        elif t in ("CELL_DATA", "POINT_DATA"):
            i += 2
        elif t == "FIELD":
            nf = int(tok[i + 2]); i += 3
            for _ in range(nf):
                name, nc, nt = tok[i], int(tok[i + 1]), int(tok[i + 2]); i += 4
                data[name] = np.array(tok[i:i + nc * nt], float).reshape(nt, nc); i += nc * nt
        elif t in ("SCALARS", "VECTORS"):
            name = tok[i + 1]; nc = 1 if t == "SCALARS" else 3; i += 3
            if tok[i] == "LOOKUP_TABLE":
                i += 2
            n = len(polys); data[name] = np.array(tok[i:i + nc * n], float).reshape(n, nc); i += nc * n
        else:
            i += 1
    return pts, polys, data


def find(region, plane):
    if TSEL is not None:
        p = os.path.join(cdir, "postProcessing", "fig" + region.capitalize(), TSEL, f"{plane}.vtk")
        if os.path.exists(p):
            return p
    hits = sorted(glob.glob(os.path.join(cdir, "postProcessing", "fig" + region.capitalize(), "*", f"{plane}.vtk")),
                  key=lambda p: float(p.split(os.sep)[-2]))
    return hits[-1] if hits else None


os.makedirs(os.path.join(ROOT, "report", "phase1", "inverter", "figs", "cfd_cases"), exist_ok=True)


def bbox(arrs):
    a = np.concatenate(arrs)
    return [a[:, 0].min(), a[:, 0].max(), a[:, 1].min(), a[:, 1].max()]


for plane, (_, nrm) in planes.items():
    ax_ = [k for k in range(3) if nrm[k] == 0]            # in-plane axes
    lab = "xyz"
    R = {}
    for reg in ("fluid", "solid"):
        f = find(reg, plane)
        if f:
            R[reg] = read_vtk(f)
    if "fluid" not in R:
        print(f"{plane}: no fluid sample found"); continue
    V = {r: [R[r][0][p][:, ax_] * 1e3 for p in R[r][1]] for r in R}       # polygons in mm
    full = bbox([R[r][0][:, ax_] * 1e3 for r in R])
    fl = bbox([R["fluid"][0][:, ax_] * 1e3])
    # windows: T = whole plane, or the fluid plus 1 mm of solid when the plane is tall and narrow; U = fluid;
    # mesh = fluid window, limited to 3 mm (or 30 %) along the first axis so the cells are visible
    medsz = np.median([np.sqrt(abs(0.5 * np.sum(v[:, 0] * np.roll(v[:, 1], 1) - v[:, 1] * np.roll(v[:, 0], 1))))
                       for r in R for v in V[r][::max(1, len(V[r]) // 3000)]])        # mm
    narrow = (full[1] - full[0]) / (full[3] - full[2]) < 0.6
    wT = [full[0], full[1], max(full[2], fl[2] - 1.0), full[3]] if narrow else full
    span = min(max(1.5, 25 * medsz), 0.3 * (fl[1] - fl[0])) if not narrow else fl[1] - fl[0]   # ~25 cells wide
    x0m = max(fl[0], bbox([R['solid'][0][:, ax_] * 1e3])[0]) if 'solid' in R else fl[0]   # start at the solid (lattice)
    wM = [x0m, x0m + span, max(full[2], fl[2] - 0.5), min(fl[3], fl[2] + max(1.5, 2 * span))]
    if zoom:
        wM = [v * 1e3 for v in zoom]
    wins = [wM, wT, fl]
    asp = [(w[3] - w[2]) / (w[1] - w[0]) for w in wins]
    plt.rcParams.update({"font.size": 12.0, "axes.labelsize": 12.5, "xtick.labelsize": 11.0, "ytick.labelsize": 11.0})
    if narrow:
        fig, axs = plt.subplots(1, 3, figsize=(11, 6.5), constrained_layout=True)
    else:
        fig, axs = plt.subplots(3, 1, figsize=(6.8, min(11.5, 2.4 + 6.4 * sum(asp) / 3 * 1.35)), constrained_layout=True,
                                gridspec_kw=dict(height_ratios=[max(a, 0.22) for a in asp]))
    Tall = np.concatenate([R[r][2]["T"].ravel() for r in R]) - 273.15
    sz = {r: np.array([np.sqrt(abs(0.5 * np.sum(v[:, 0] * np.roll(v[:, 1], 1) - v[:, 1] * np.roll(v[:, 0], 1))))
                       for v in V[r]]) * 1e3 for r in R}     # face size sqrt(area) in um
    allsz = np.concatenate([sz[r] for r in R])
    smin, smax = np.percentile(allsz, 5), np.percentile(allsz, 99.5)    # cut faces at the surface are slivers
    for reg in R:
        pm = PolyCollection(V[reg], array=sz[reg], cmap="YlGnBu", norm=matplotlib.colors.LogNorm(smin, smax),
                            edgecolors="#1a4f8a" if reg == "fluid" else "#555", linewidths=0.2)
        axs[0].add_collection(pm)
        pc = PolyCollection(V[reg], array=R[reg][2]["T"].ravel() - 273.15, cmap="inferno", edgecolors="none", antialiased=False)
        pc.set_clim(Tall.min(), Tall.max()); axs[1].add_collection(pc)
    cb0 = fig.colorbar(pm, ax=axs[0], shrink=0.88, pad=0.02); cb0.set_label("cell √A [µm]", fontsize=11.5); cb0.ax.tick_params(labelsize=10.5)
    cb1 = fig.colorbar(pc, ax=axs[1], shrink=0.88, pad=0.02); cb1.set_label("T [°C]", fontsize=11.5); cb1.ax.tick_params(labelsize=10.5)
    pts, polys, d = R["fluid"]
    cen = np.array([pts[p].mean(0) for p in polys])
    U = d["U"]
    um = np.linalg.norm(U[:, ax_], axis=1)
    pu = PolyCollection(V["fluid"], array=um, cmap="viridis", edgecolors="none", antialiased=False); axs[2].add_collection(pu)
    cb2 = fig.colorbar(pu, ax=axs[2], shrink=0.88, pad=0.02); cb2.set_label("|U| [m/s]", fontsize=11.5); cb2.ax.tick_params(labelsize=10.5)
    a0, a1 = cen[:, ax_[0]] * 1e3, cen[:, ax_[1]] * 1e3
    nx = 300 if not narrow else 80
    gx, gy = np.meshgrid(np.linspace(fl[0], fl[1], nx), np.linspace(fl[2], fl[3], max(40, int(nx * asp[2]))))
    gu = griddata((a0, a1), U[:, ax_[0]], (gx, gy), method="linear")
    gv = griddata((a0, a1), U[:, ax_[1]], (gx, gy), method="linear")
    axs[2].streamplot(gx, gy, np.nan_to_num(gu), np.nan_to_num(gv), color="w", density=1.3, linewidth=0.7, arrowsize=0.75)
    for a, w in zip(axs, wins):
        a.set_xlim(w[0], w[1]); a.set_ylim(w[2], w[3]); a.set_aspect("equal")
        a.set_xlabel(f"{lab[ax_[0]]} [mm]", fontsize=12.0); a.set_ylabel(f"{lab[ax_[1]]} [mm]", fontsize=12.0)
        a.tick_params(labelsize=10.5)
    nf = sum(len(R[r][1]) for r in R)
    axs[0].set_title(f"Mesh close-up ({nf:,} faces)\nfill = cell √A; edges: fluid blue, solid grey", fontsize=11.0, fontweight="bold")
    axs[1].set_title("Temperature (fluid + solid)", fontsize=12.0, fontweight="bold")
    axs[2].set_title("In-plane |U| and streamlines (fluid)", fontsize=12.0, fontweight="bold")
    pretty_case = {
        "mod_jetc_q3.33": "Jet-fed gyroid (jetc), 3.33 L/min/mod",
        "mod_pins_q3.33": "Pin-fin channel (A + E), 3.33 L/min/mod",
    }.get(case, case)
    pretty_plane = {"die_xz": "die-centre x–z plane", "slot_yz": "slot y–z plane"}.get(plane, f"plane {plane}")
    fig.suptitle(f"{pretty_case} — {pretty_plane}", fontsize=13.0, fontweight="bold")
    out = os.path.join(ROOT, "report", "phase1", "inverter", "figs", "cfd_cases", f"{case}_{plane}.png")
    fig.savefig(out, dpi=180); plt.close(fig)
    print("wrote", os.path.relpath(out, ROOT))
