"""Chip-to-coolant temperature view of a module case (user 11-21, final three finalists): where the junction-to-inlet
temperature difference goes, layer by layer.

The CFD (tools/phase1/inverter/cfd_case_module.py) models the 3 mm Cu spreader, the fins/pins/lattice and the coolant, with a uniform
heat flux q'' = 113 W / 25 mm2 on each die footprint (z = -3 mm). The SiC die (0.18 mm, k 300 W/mK, assumed) and the Ag
sinter (50 um, k 247 W/mK, Osman T1) are added here by 1-D conduction at the same uniform q'' (calc/phase1/inverter_deprecated/stack.py values):
  T_sinter-top = T_Cu(x, y) + q'' t_Ag / k_Ag (0.92 K),   T_j = T_sinter-top + q'' t_SiC / k_SiC (2.71 K)
(error: lateral spreading in a 0.18 mm die over a 5 mm footprint is negligible; the uniform-flux assumption is the one
the CFD already makes).
Step 1: sample T on the die footprints (solid patches heater1..N) -> junction map, hottest point (x*, y*).
Step 2: sample a vertical line through (x*, y*) and an x-z plane at y* in the solid and the fluid.
Figure: (a) junction map on the footprints, (b) x-z section at y* with the die/sinter layers drawn below the Cu (layer
thickness exaggerated x4, labelled), (c) temperature along the vertical line: junction -> sinter -> Cu -> wall -> coolant,
with the drop across each layer. Output report/phase1/inverter/figs/cfd_cases/<case>_stack.png and <case>_stack.json.
Usage: .venv/bin/python tools/phase1/inverter/make_stack_fig.py <case> [--desktop] [--plot-only]
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import glob
import json
import os
import subprocess
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.collections import PolyCollection  # noqa: E402

ROOT = projpaths.ROOT
import sys as _sys; _sys.path.insert(0, os.path.join(projpaths.ROOT, "calc")); from cfdpaths import cfd_case  # noqa: E402,E702  (cfd/<topic>/<case>, 11-25)
IMG = "docker.io/opencfd/openfoam-default:2406"
DESK = "window_fedora_sek@100.79.172.90"
case = sys.argv[1]
remote = "--desktop" in sys.argv
cdir = os.path.join(cfd_case(case))
rd = f"/home/window_fedora_sek/thermocfd/{case}"
M = json.load(open(os.path.join(cdir, "case_meta.json")))
QF = M["Q_die"] / M["A_die"]
LAYERS = [("Ag sinter", 50e-6, 247.0), ("SiC die", 0.18e-3, 300.0)]   # calc/phase1/inverter_deprecated/stack.py (die thickness/k assumed there)
dT_ag, dT_sic = (QF * t / k for _, t, k in LAYERS)
ZB, ZT = -M["t_s"], M["H"]
ND = len(M["dies"])
FH = "FoamFile { version 2.0; format ascii; class dictionary; object %s; }\n"


def run_pp(func_files, region_funcs):
    """write the function dicts, run postProcess (local or desktop) at the latest field time, fetch postProcessing."""
    lst = "ls -d {d}/processor0/[0-9]*/solid/T 2>/dev/null"
    txt = subprocess.run(["ssh", "-n", DESK, lst.format(d=rd)] if remote else ["bash", "-c", lst.format(d=cdir)],
                         capture_output=True, text=True).stdout
    times = sorted((float(p.split("/processor0/")[1].split("/")[0]), p.split("/processor0/")[1].split("/")[0]) for p in txt.split())
    times = [t for t in times if t[0] > 0]
    if not times:
        sys.exit(f"{case}: no field time on disk")
    ts = times[-1][1]
    for name, body in func_files.items():
        open(os.path.join(cdir, "system", name), "w").write(FH % name + body)
    cmd = (f"source /usr/lib/openfoam/openfoam2406/etc/bashrc; cd {{d}}; [ -f {ts}/solid/T ] || "
           f"reconstructPar -allRegions -time {ts} > log.reconstructFig 2>&1; "
           + "; ".join(f"postProcess -region {r} -func {f} -fields '(T)' -time {ts} > log.{f} 2>&1" for r, f in region_funcs))
    if remote:
        subprocess.run(["rsync", "-a"] + [os.path.join(cdir, "system", n) for n in func_files] + [f"{DESK}:{rd}/system/"], check=True)
        subprocess.run(["ssh", "-n", DESK, f"podman run --rm --userns=keep-id --ipc=host -v {rd}:{rd} {IMG} bash -c \"{cmd.format(d=rd)}\""], check=True)
        for _, f in region_funcs:
            subprocess.run(["rsync", "-a", f"{DESK}:{rd}/postProcessing/{f}/", os.path.join(cdir, "postProcessing", f) + "/"], check=True)
    else:
        subprocess.run(["podman", "run", "--rm", "--userns=keep-id", "--ipc=host", "-v", f"{cdir}:{cdir}", IMG, "bash", "-c",
                        cmd.format(d=cdir)], check=True)
    return ts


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



surf = ("type surfaces; libs (sampling); region {r}; writeControl writeTime; surfaceFormat vtk;\n"
        "formatOptions {{ vtk {{ format ascii; legacy true; precision 7; }} }}\nfields (T); interpolationScheme cell;\n"
        "surfaces {{ {s} }}\n")
if "--plot-only" not in sys.argv:
    pats = " ".join(f"heater{k}" for k in range(1, ND + 1))
    run_pp({"stackHeat": surf.format(r="solid", s=f"heat {{ type patch; patches ({pats}); interpolate false; triangulate false; }}")},
           [("solid", "stackHeat")])
last = lambda f, n: sorted(glob.glob(os.path.join(cdir, "postProcessing", f, "*", n)) + glob.glob(os.path.join(cdir, "postProcessing", f, "*", "*", n)), key=lambda p: float(p.split(os.sep)[-2]))[-1]
P, polys, D = read_vtk(last("stackHeat", "heat.vtk"))
Tcu = D["T"].ravel() - 273.15
cent = np.array([P[p].mean(axis=0) for p in polys])
i = int(np.argmax(Tcu))
xs, ys = cent[i, 0], cent[i, 1]
Tj = Tcu + dT_ag + dT_sic
if "--plot-only" not in sys.argv:
    line = ("type sets; libs (sampling); region {r}; writeControl writeTime; setFormat raw; fields (T);\n"
            "interpolationScheme cell;\nsets {{ prof {{ type uniform; axis z; start ({x:.7g} {y:.7g} {z0:.7g}); "
            "end ({x:.7g} {y:.7g} {z1:.7g}); nPoints 1400; }} }}\n")
    plane = f"sec {{ type cuttingPlane; point (0 {ys:.7g} 0); normal (0 1 0); interpolate false; }}"
    run_pp({"stackLineS": line.format(r="solid", x=xs, y=ys, z0=ZB + 1e-7, z1=ZT - 1e-7),
            "stackLineF": line.format(r="fluid", x=xs, y=ys, z0=ZB + 1e-7, z1=ZT - 1e-7),
            "stackSecS": surf.format(r="solid", s=plane), "stackSecF": surf.format(r="fluid", s=plane)},
           [("solid", "stackLineS"), ("fluid", "stackLineF"), ("solid", "stackSecS"), ("fluid", "stackSecF")])


def xy(f):
    a = np.loadtxt(last(f, "prof_T.xy"))
    return (a[:, 0], a[:, -1] - 273.15) if a.ndim == 2 and len(a) else (np.array([]), np.array([]))


zs, Ts = xy("stackLineS")
zf, Tf = xy("stackLineF")
T_cu_bot = Tcu[i]
T_base_top = float(Ts[zs <= 0][np.argmax(zs[zs <= 0])]) if len(zs) and (zs <= 0).any() else np.nan   # top Cu cell (z < 0)
# first fluid point above the hottest spot (the wall the line meets), coolant minimum along the line
wall = None
if len(zf):
    k0 = int(np.argmin(zf))
    wall = (zf[k0], Tf[k0])
res = dict(case=case, x_mm=xs * 1e3, y_mm=ys * 1e3, T_in_C=M["T_in"] - 273.15, T_j_max_C=float(Tj[i]),
           dT_die_K=dT_sic, dT_sinter_K=dT_ag, T_Cu_bottom_C=float(T_cu_bot), T_Cu_z0_C=T_base_top,
           dT_Cu_K=float(T_cu_bot - T_base_top), dT_Cutop_to_inlet_K=float(T_base_top - M['T_in'] + 273.15),
           first_fluid_on_line=None if wall is None else dict(z_mm=wall[0] * 1e3, T_C=float(wall[1])),
           T_fluid_min_on_line_C=float(Tf.min()) if len(Tf) else None)
json.dump(res, open(os.path.join(ROOT, "report", "phase1", "inverter", "figs", "cfd_cases", f"{case}_stack.json"), "w"), indent=1)

# ------------------------------------------------------------------ figure
EX = 4.0                                          # die/sinter drawn 4x thicker for visibility
t_ag, t_sic = LAYERS[0][1] * EX, LAYERS[1][1] * EX
fig = plt.figure(figsize=(13, 9.5), constrained_layout=True)
gs = fig.add_gridspec(2, 2, width_ratios=[1.25, 1], height_ratios=[1, 1.15])
cmap = plt.get_cmap("inferno")
lo, hi = M["T_in"] - 273.15, float(Tj.max())
norm = plt.Normalize(lo, hi)
# (a) junction map
ax = fig.add_subplot(gs[0, 0])
pc = PolyCollection([P[p][:, :2] * 1e3 for p in polys], array=Tj, cmap=cmap, norm=norm, edgecolors="none")
ax.add_collection(pc); ax.autoscale(); ax.set_aspect("equal")
ax.plot(xs * 1e3, ys * 1e3, "c+", ms=14, mew=2)
ax.set_title(f"(a) junction temperature on the die footprints (Cu CFD + {dT_ag + dT_sic:.2f} K die/sinter)\n"
             f"hottest junction {Tj[i]:.1f} °C at x {xs * 1e3:.2f}, y' {ys * 1e3:.2f} mm (+)", fontsize=9.5)
ax.set_xlabel("x [mm]"); ax.set_ylabel("y' [mm]")
fig.colorbar(pc, ax=ax, label="T_j [°C]", shrink=0.85)
# (b) section at y*, zoom on the hottest die
ax = fig.add_subplot(gs[1, 0])
die = min(M["dies"], key=lambda d: abs((d[0] + d[1]) / 2 - xs) + abs((d[2] + d[3]) / 2 - ys))
x0, x1 = max(die[0] - 3e-3, 0), min(die[1] + 3e-3, M["L"])
for f in ("stackSecS", "stackSecF"):
    p_, pl_, d_ = read_vtk(last(f, "sec.vtk"))
    V = [p_[q][:, [0, 2]] * 1e3 for q in pl_]
    ax.add_collection(PolyCollection(V, array=d_["T"].ravel() - 273.15, cmap=cmap, norm=norm, edgecolors="none", antialiased=False))
# die + sinter strip below z = -t_s, 1-D from the Cu bottom temperature along x at y*
sel = np.abs(cent[:, 1] - ys) < 0.15e-3
xx, tt = cent[sel, 0], Tcu[sel]
o = np.argsort(xx); xx, tt = xx[o], tt[o]
zb = ZB * 1e3
for (name, t, k), z_lo, z_hi, add in ((LAYERS[0], zb - t_ag * 1e3, zb, dT_ag / 2), (LAYERS[1], zb - (t_ag + t_sic) * 1e3, zb - t_ag * 1e3, dT_ag + dT_sic / 2)):
    for a_, b_, T_ in zip(xx[:-1], xx[1:], tt[:-1]):
        ax.add_patch(plt.Rectangle((a_ * 1e3, z_lo), (b_ - a_) * 1e3, z_hi - z_lo, color=cmap(norm(T_ + add)), lw=0))
    ax.text(die[1] * 1e3 + 0.15, (z_lo + z_hi) / 2, f"{name} {t * 1e6:.0f} µm (drawn ×{EX:.0f}): +{(dT_ag if 'Ag' in name else dT_sic):.2f} K",
            fontsize=7.5, va="center")
ax.axvline(xs * 1e3, color="c", lw=0.8, ls="--")
ax.set_xlim(x0 * 1e3, x1 * 1e3); ax.set_ylim(zb - (t_ag + t_sic) * 1e3 - 0.1, ZT * 1e3)
ax.set_xlabel("x [mm]"); ax.set_ylabel("z [mm]")
ax.set_title(f"(b) section at y' = {ys * 1e3:.2f} mm through the hottest point (dashed: line of panel c)", fontsize=9.5)
fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=cmap), ax=ax, label="T [°C]", shrink=0.85)
# (c) vertical profile
ax = fig.add_subplot(gs[:, 1])
zj = zb - (LAYERS[0][1] + LAYERS[1][1]) * 1e3
zz = [zj, zb - LAYERS[0][1] * 1e3, zb]
TT = [Tj[i], Tj[i] - dT_sic, T_cu_bot]
ax.plot(TT, zz, "-", color="#7a1f9a", lw=2.2, label="die + sinter (1-D)")
ax.plot(Ts, zs * 1e3, ".", color="#b5651d", ms=2.5, label="Cu (CFD, solid region)")
if len(zf):
    ax.plot(Tf, zf * 1e3, ".", color="#1f77b4", ms=2.5, label="coolant (CFD, fluid region)")
ax.axvline(lo, color="grey", lw=0.8, ls=":")
ax.text(lo + 0.5, ZT * 1e3 * 0.97, f"T_in {lo:.0f} °C", fontsize=8, color="grey", va="top")
ax.axhspan(zj, zb, color="#e8d6f0", alpha=0.6, lw=0)
ax.axhspan(zb, 0, color="#f3e0c8", alpha=0.5, lw=0)
ann = [(f"junction {Tj[i]:.1f} °C", Tj[i], zj), (f"die −{dT_sic:.2f} K", Tj[i] - dT_sic, zb - LAYERS[0][1] * 1e3),
       (f"sinter −{dT_ag:.2f} K → Cu bottom {T_cu_bot:.1f} °C", T_cu_bot, zb)]
if np.isfinite(T_base_top):
    ann.append((f"Cu 3 mm −{T_cu_bot - T_base_top:.1f} K → Cu top {T_base_top:.1f} °C", T_base_top, 0.0))
if wall is not None:
    ann.append((f"first coolant on this line: {wall[1]:.1f} °C at z {wall[0] * 1e3:.2f} mm", wall[1], wall[0] * 1e3))
for s_, T_, z_ in ann:                            # key points marked; their values are in the box
    ax.plot(T_, z_, "o", ms=4, mfc="white", mec="k", mew=0.8)
conv = T_base_top - lo
ax.text(0.03, 0.80, "junction − inlet, layer by layer:\n"
        f"  SiC die (1-D)        {dT_sic:5.2f} K\n  Ag sinter (1-D)      {dT_ag:5.2f} K\n"
        f"  Cu 3 mm (CFD)        {T_cu_bot - T_base_top:5.1f} K\n  Cu top → inlet (CFD) {conv:5.1f} K\n"
        f"  total                {Tj[i] - lo:5.1f} K\n(cell-centre values: the wall temperature lies\nbetween the last Cu and the first coolant point)",
        transform=ax.transAxes, fontsize=8, family="monospace", va="top", bbox=dict(fc="white", ec="0.6"))
ax.set_xlabel("T [°C]"); ax.set_ylabel("z [mm]  (dies at the bottom, coolant above z = 0)")
ax.set_title(f"(c) temperature along the vertical line through the hottest junction\n"
             f"junction − inlet = {Tj[i] - lo:.1f} K", fontsize=9.5)
ax.legend(fontsize=8, loc="upper right")
ax.grid(alpha=0.3)
fig.suptitle(f"{case}: chip-to-coolant temperature (absolute °C; AC-110 inlet {lo:.0f} °C, {M['Q_die']:.0f} W per die)", fontsize=11)
out = os.path.join(ROOT, "report", "phase1", "inverter", "figs", "cfd_cases", f"{case}_stack.png")
fig.savefig(out, dpi=150); plt.close(fig)
print("wrote", os.path.relpath(out, ROOT), json.dumps({k: v for k, v in res.items() if not isinstance(v, (list, dict))}))
