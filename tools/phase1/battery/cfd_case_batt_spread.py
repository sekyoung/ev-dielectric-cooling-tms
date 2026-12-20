"""3-D CFD of one immersion gap fed by its inlet slot(s): check of the Hele-Shaw gap-spread model (2026-12-14).

Domain (half gap, symmetry at z = 1 mm): 429 x 126 x 2 mm gap (z = 0 cell wall), each inlet slot a duct through the
1 mm distributing plate below, fed from a 10 x 6 x 10 mm supply plenum (so the sharp-edged entry and jet are resolved),
and an 8 mm outlet extension of the gap at fixed p = 0.  All walls no-slip.  AC-110 at 32 C (as the other battery cases).
Stage 1 simpleFoam (laminar, steady); stage 2 scalarTransportFoam on the frozen flux: uniform wall heat flux on the cell
face for the 71.3 kW bound, inlet 30 C (the field is linear in Q, the 33.3 kW case is a scaling).
"t" cases: pimpleFoam from the steady field: does the laminar jet stay steady?  simpleFoam did NOT converge for the
centre slot at 120 L/min (batt_spread_centre_fc_c), so that case is taken from centre_fc_ct / _ft.
Fine ("f") cases start from the coarse solution (mapFields); Allrun = blockMesh + flow, then Allsolve (temperature).

Cases: batt_spread_<centre|three|end>_<drive|fc>_<c|f>[t]  (c = 1.0 mm, f = 0.6 mm in-plane; 0.375 / 0.25 near slots).
Usage: .venv/bin/python tools/phase1/battery/cfd_case_batt_spread.py <case> [...]
Run:   NP=6 cfd/battery/<case>/run_podman.sh
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import shutil
import sys
from pathlib import Path

import numpy as np

import fluids
from cfdpaths import cfd_case
from cfd_case_batt_sb2 import write_allrun, write_foam

MM = 1e-3
W, L, ZH, N_GAPS = 429.0, 126.0, 1.0, 204          # mm; ZH = half gap
L_EXT, T_PLATE, H_PLEN, W_PLEN, Z_PLEN = 8.0, 1.0, 6.0, 10.0, -4.0
T_IN, Q_BOUND = 303.15, 71.3e3
PR = fluids.ac110(32.0)
NU, ALPHA = PR["mu"] / PR["rho"], PR["k"] / (PR["rho"] * PR["cp"])
QFLUX = Q_BOUND / N_GAPS / (2 * W * L * 1e-6)      # W/m2 per face
SLOTS = dict(centre=([W / 2], 1.5), end=([0.75], 1.5), three=([W / 6, W / 2, 5 * W / 6], 1.0),   # centres, side [mm]
             # inlet redesign: five dia 1.2 holes as equal-area squares, fed equally (five) or through a restrictor and
             # a 10 x 10 mm chamber along the gap's bottom edge (chamber)
             five=([W * (2 * i + 1) / 10 for i in range(5)], 1.063), chamber=([W * (2 * i + 1) / 10 for i in range(5)], 1.063),
             chamberoff=([W * (2 * i + 1) / 10 for i in range(5)], 1.063),   # restrictor between two exits
             chamberbig=([W * (2 * i + 1) / 10 for i in range(5)], 1.772))   # the same with dia 2.0 exits
R_X = dict(chamber=W / 2, chamberoff=0.4 * W, chamberbig=0.4 * W)     # restrictor position along the width
R_SIDES, CH_H = dict(chamber=1.6, chamberoff=1.6, chamberbig=1.5), 10.0                           # restrictor side and chamber height [mm]
FLOW = dict(drive=18.0, fc=120.0)                  # pack L/min
MESH = dict(c=(1.0, 0.375, 1, 4), f=(0.6, 0.25, 2, 5))   # h, h near slot, z cells below / across the slot half-width
BCK = '#includeEtc "caseDicts/setConstraintTypes"'


def intervals(breaks, size):
    """breaks: sorted coordinates; size(mid) -> target cell size. Returns [(a, b, n)]."""
    pts = sorted(set(round(float(v), 6) for v in breaks))
    return [(a, b, max(1, round((b - a) / size((a + b) / 2)))) for a, b in zip(pts[:-1], pts[1:])]


def mesh(inlet, mc):
    h, hn, nz0, nz1 = MESH[mc]
    xs, s = SLOTS[inlet]
    lo = lambda x: max(0.0, x - s / 2)
    hi = lambda x: min(W, x + s / 2)
    xb = [0, W]
    for x in xs:
        xb += [lo(x), hi(x), max(0, x - W_PLEN / 2), min(W, x + W_PLEN / 2), max(0, x - 10), min(W, x + 10)]
    ch = inlet in R_X
    x_r = R_X.get(inlet, 0)
    R_SIDE = R_SIDES.get(inlet, 0)
    feeds = xs + [x_r] if ch else xs
    if ch:
        xb += [x_r + a for a in (-10, -W_PLEN / 2, -R_SIDE / 2, R_SIDE / 2, W_PLEN / 2, 10)]
    xi = intervals(xb, lambda m: hn if min(abs(m - x) for x in feeds) < 10 else h)
    y_ch = -T_PLATE - CH_H                         # chamber floor
    yb = [y_ch - T_PLATE - H_PLEN, y_ch - T_PLATE, y_ch, -T_PLATE] if ch else [-T_PLATE - H_PLEN, -T_PLATE]
    yi = intervals(yb + [0, 20, L, L + L_EXT], lambda m: 0.5 if m < 0 else (hn if m < 20 else h))
    z_s, z_r = ZH - s / 2, ZH - R_SIDE / 2
    zi = [(Z_PLEN, 0.0, 6), (0.0, z_s, nz0), (z_s, ZH, nz1)]
    if ch:
        za, zb = sorted((z_r, z_s))               # exits may be wider than the restrictor
        zi = [(Z_PLEN, 0.0, 8), (0.0, za, 1), (za, zb, nz0), (zb, ZH, nz1)]

    def fluid(i, j, k):
        xm = 0.5 * (xi[i][0] + xi[i][1])
        ym = 0.5 * (yi[j][0] + yi[j][1])
        zm = 0.5 * (zi[k][0] + zi[k][1])
        if ym > 0:
            return zm > 0
        if ch and ym < -T_PLATE:
            if ym > y_ch:                          # chamber, 10 mm wide
                return True
            if ym > y_ch - T_PLATE:                # restrictor
                return zm > z_r and abs(xm - x_r) < R_SIDE / 2
            return abs(xm - x_r) < W_PLEN / 2
        if ym > -T_PLATE:
            return zm > z_s and any(lo(x) < xm < hi(x) for x in xs)
        return any(abs(xm - x) < W_PLEN / 2 for x in xs)

    return xi, yi, zi, fluid


def block_mesh(inlet, mc):
    xi, yi, zi, fluid = mesh(inlet, mc)
    xs = SLOTS[inlet][0]
    X = [a for a, _, _ in xi] + [xi[-1][1]]
    Y = [a for a, _, _ in yi] + [yi[-1][1]]
    Z = [a for a, _, _ in zi] + [zi[-1][1]]
    used, blocks, cells = {}, [], 0

    def v(i, j, k):
        return used.setdefault((i, j, k), len(used))

    patches = {}
    have = {(i, j, k) for i in range(len(xi)) for j in range(len(yi)) for k in range(len(zi)) if fluid(i, j, k)}
    for i, j, k in sorted(have):
        c = [v(i, j, k), v(i + 1, j, k), v(i + 1, j + 1, k), v(i, j + 1, k),
             v(i, j, k + 1), v(i + 1, j, k + 1), v(i + 1, j + 1, k + 1), v(i, j + 1, k + 1)]
        n = (xi[i][2], yi[j][2], zi[k][2])
        cells += n[0] * n[1] * n[2]
        blocks.append(f"hex ({' '.join(map(str, c))}) ({n[0]} {n[1]} {n[2]}) simpleGrading (1 1 1)")
        faces = {(-1, 0, 0): (0, 4, 7, 3), (1, 0, 0): (1, 2, 6, 5), (0, -1, 0): (0, 1, 5, 4),
                 (0, 1, 0): (3, 7, 6, 2), (0, 0, -1): (0, 3, 2, 1), (0, 0, 1): (4, 5, 6, 7)}
        for (di, dj, dk), f in faces.items():
            if (i + di, j + dj, k + dk) in have:
                continue
            ym = 0.5 * (Y[j] + Y[j + 1])
            if dk == 1:
                p = "symZ"
            elif dj == -1 and j == 0:
                p = "inlet%d" % (0 if inlet in R_X else
                                 min(range(len(xs)), key=lambda a: abs(xs[a] - 0.5 * (X[i] + X[i + 1]))))
            elif dj == 1 and Y[j + 1] == L + L_EXT:
                p = "outlet"
            elif dk == -1 and 0 < ym < L:
                p = "cellwall"
            else:
                p = "walls"
            patches.setdefault(p, []).append("(" + " ".join(str(c[a]) for a in f) + ")")
    verts = [f"({X[i]} {Y[j]} {Z[k]})" for i, j, k in used]
    kind = lambda p: "symmetryPlane" if p == "symZ" else ("patch" if p[0] in "io" else "wall")
    txt = ("convertToMeters 0.001;\nvertices (\n" + "\n".join(verts) + "\n);\nblocks (\n" + "\n".join(blocks) +
           "\n);\nboundary (\n" +
           "".join(f"  {p} {{ type {kind(p)}; faces ({' '.join(f)}); }}\n" for p, f in sorted(patches.items())) +
           ");\nmergePatchPairs ();\n")
    return txt, cells


def build(name):
    _, _, inlet, flow, mc = name.split("_")
    trans = mc.endswith("t")
    mc = mc[0]
    case = Path(cfd_case(name))
    from cfdpaths import guard_case; guard_case(case)  # committed set-up is what ran: CFD_OVERWRITE=1 to replace
    xs, s = SLOTS[inlet]
    q_gap = FLOW[flow] / 60000 / N_GAPS
    n_in = 1 if inlet in R_X else len(xs)
    q_half = q_gap / n_in / 2
    txt, cells = block_mesh(inlet, mc)
    write_foam(case, "system/blockMeshDict", txt)
    inl = [f"inlet{a}" for a in range(n_in)]

    def field(cls, rel, dim, internal, bcs):
        write_foam(case, rel, f"dimensions {dim}; internalField uniform {internal};\nboundaryField {{ {BCK}\n" +
                   "".join(f"  {p} {{ {b} }}\n" for p, b in bcs.items()) + "}\n", cls=cls)

    sym = dict(symZ="type symmetryPlane;")
    field("volVectorField", "0.orig/U", "[0 1 -1 0 0 0 0]", "(0 0 0)", {
        **{p: f"type flowRateInletVelocity; volumetricFlowRate {q_half:.6g}; value uniform (0 0 0);" for p in inl},
        "outlet": "type pressureInletOutletVelocity; value uniform (0 0 0);",
        "walls": "type noSlip;", "cellwall": "type noSlip;", **sym})
    field("volScalarField", "0.orig/p", "[0 2 -2 0 0 0 0]", "0", {
        **{p: "type zeroGradient;" for p in inl}, "outlet": "type fixedValue; value uniform 0;",
        "walls": "type zeroGradient;", "cellwall": "type zeroGradient;", **sym})
    field("volScalarField", "0.orig/T", "[0 0 0 1 0 0 0]", T_IN, {
        **{p: f"type fixedValue; value uniform {T_IN};" for p in inl},
        "outlet": f"type inletOutlet; inletValue uniform {T_IN}; value uniform {T_IN};",
        "walls": "type zeroGradient;",
        "cellwall": f"type fixedGradient; gradient uniform {QFLUX / PR['k']:.6g};", **sym})

    write_foam(case, "constant/transportProperties",
               f"transportModel Newtonian;\nnu [0 2 -1 0 0 0 0] {NU:.6g};\nDT [0 2 -1 0 0 0 0] {ALPHA:.6g};\n")
    write_foam(case, "constant/turbulenceProperties", "simulationType laminar;\n")
    write_foam(case, "system/decomposeParDict", "numberOfSubdomains 6; method scotch;\n")

    def mon(n, body, every=10):
        return f"  {n} {{ {body} writeControl timeStep; writeInterval {every}; log false; }}\n"

    probes = " ".join(f"({x * MM:.6g} {y * MM:.6g} {0.0009:.6g})" for x in (xs[0], min(W - 1, xs[0] + 60))
                      for y in (10, 63, 122))
    funcs = "functions {\n" + "".join(mon(
        f"p_{p}", f"type surfaceFieldValue; libs (fieldFunctionObjects); regionType patch; name {p}; "
        "operation areaAverage; fields (p); writeFields false;") for p in inl) + mon(
        "probes", f"type probes; libs (sampling); fields (U p); probeLocations ({probes});") + "}\n"
    ctl = lambda app, end, dt, wi, extra="": (
        f"application {app}; startFrom latestTime; startTime 0; stopAt endTime; endTime {end}; deltaT {dt};\n"
        f"writeControl {'adjustableRunTime' if app == 'pimpleFoam' else 'timeStep'}; writeInterval {wi}; purgeWrite 2;\n"
        f"writeFormat ascii; writePrecision 8; timeFormat general; runTimeModifiable true;\n{extra}")
    solv = ("solvers {\n  p { solver GAMG; smoother GaussSeidel; tolerance 1e-8; relTol 0.05; }\n"
            "  pFinal { $p; relTol 0; }\n  Phi { $p; }\n"
            "  \"(U|UFinal)\" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-10; relTol 0.1; }\n"
            "  \"(T|TFinal)\" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-10; relTol 0.1; }\n}\n"
            "SIMPLE { nNonOrthogonalCorrectors 0; consistent yes; }\n"
            "PIMPLE { nOuterCorrectors 2; nCorrectors 2; nNonOrthogonalCorrectors 0; }\n"
            "potentialFlow { nNonOrthogonalCorrectors 0; }\n")
    relax = lambda u: f"relaxationFactors {{ equations {{ U {u}; T 0.9; }} }}\n"

    def schemes(ddt, divU):
        return (f"ddtSchemes {{ default {ddt}; }}\ngradSchemes {{ default Gauss linear; limited cellLimited Gauss linear 1; }}\n"
                f"divSchemes {{ default none; div(phi,U) {divU}; div(phi,T) bounded Gauss linearUpwind limited;\n"
                "  div((nuEff*dev2(T(grad(U))))) Gauss linear; }\nlaplacianSchemes { default Gauss linear corrected; }\n"
                "interpolationSchemes { default linear; }\nsnGradSchemes { default corrected; }\n")

    write_foam(case, "system/fvSolution", solv + relax(0.7))
    iters = 2500 if mc == "c" else 1500
    write_foam(case, "system/controlDict.T", ctl("scalarTransportFoam", iters + 3000, 1, 500))
    write_foam(case, "system/fvSchemes.T", schemes("steadyState", "bounded Gauss linearUpwind limited"))
    head = ("#!/bin/bash\nsource /usr/lib/openfoam/openfoam2406/etc/bashrc\ncd \"$(dirname \"$0\")\"\nset -e\n"
            "NP=${NP:-6}\n")
    # stage 2 (temperature on the frozen flow of the last time, renamed to <iters>) + post-processing fields
    allsolve = (head +
                "LT=$(ls processor0 | grep -E '^[0-9.]+$' | sort -g | tail -1)\n"
                f"for p in processor*; do [ $LT = {iters} ] || mv $p/$LT $p/{iters}; rm -rf $p/{iters}/uniform; "
                f"cp $p/0/T $p/{iters}/; done\n"
                "cp system/controlDict system/controlDict.flow && cp system/controlDict.T system/controlDict\n"
                "cp system/fvSchemes system/fvSchemes.flow && cp system/fvSchemes.T system/fvSchemes\n"
                "mpirun -np $NP --use-hwthread-cpus scalarTransportFoam -parallel > log.T 2>&1\n"
                "mv system/controlDict.flow system/controlDict && mv system/fvSchemes.flow system/fvSchemes\n"
                "reconstructPar -latestTime > log.reconstructPar 2>&1\nrm -rf processor*\n"
                "postProcess -func writeCellCentres -latestTime > log.C 2>&1\n"
                "postProcess -func writeCellVolumes -latestTime > log.V 2>&1\necho DONE\n")
    # initial U: fine meshes start from the coarse solution (copied into coarse/), coarse transient from restart_U
    src = Path(cfd_case(name.rsplit("_", 1)[0] + "_c"))
    mapped = mc == "f"
    init = ("blockMesh > log.blockMesh 2>&1\nrm -rf 0 processor* && cp -r 0.orig 0\n" +
            ("mapFields coarse -consistent -sourceTime latestTime > log.mapFields 2>&1\n" if mapped else
             "cp restart_U 0/U\n" if trans else "checkMesh > log.checkMesh 2>&1 || true\n") +
            "decomposePar -force > log.decomposePar 2>&1\n")
    par = "mpirun -np $NP --use-hwthread-cpus {} -parallel > {} 2>&1\n"
    if trans:     # second-order time from the (unconverged) steady field: does the laminar jet stay steady?
        end = 0.5 if mc == "c" else 0.3
        write_foam(case, "system/controlDict", ctl(
            "pimpleFoam", end, 5e-5, 0.05, "adjustTimeStep yes; maxCo 2.0; maxDeltaT 5e-4;\n" + funcs))
        write_foam(case, "system/fvSchemes", schemes("backward", "Gauss linearUpwind limited"))
        flowcmd = par.format("pimpleFoam", "log.flow")
    else:
        write_foam(case, "system/controlDict", ctl("simpleFoam", iters, 1, 500, funcs))
        write_foam(case, "system/fvSchemes", schemes("steadyState", "bounded Gauss linearUpwind limited"))
        flowcmd = ("" if mapped else par.format("potentialFoam -initialiseUBCs", "log.potential")) + \
            par.format("simpleFoam", "log.flow")
    write_allrun(case, head + init + flowcmd + "bash ./Allsolve\n")
    (case / "Allsolve").write_text(allsolve)
    if mapped:
        csrc = src.with_name(src.name + ("t" if trans else ""))
        last = max((d for d in os.listdir(csrc) if d.replace(".", "").isdigit()), key=float)
        dst = case / "coarse"
        shutil.rmtree(dst, ignore_errors=True)
        shutil.copytree(csrc / "constant", dst / "constant")
        shutil.copytree(csrc / "system", dst / "system")
        (dst / last).mkdir()
        shutil.copy(csrc / last / "U", dst / last / "U")
    elif trans:
        last = max((d for d in os.listdir(src) if d.isdigit()), key=int)
        shutil.copy(src / last / "U", case / "restart_U")
    json.dump(dict(kind="SPREAD", inlet=inlet, flow=flow, mesh=mc, transient=trans, slot_centres_mm=xs, slot_side_mm=s,
                   q_gap_m3s=q_gap, r_side_mm=R_SIDES.get(inlet), q_face_W_m2=QFLUX, T_in_K=T_IN, nu=NU, rho=PR["rho"], cp=PR["cp"], k=PR["k"],
                   cells=cells), (case / "case_meta.json").open("w"), indent=1)
    print(f"{name}: {cells / 1e3:.0f}k cells, q_half/slot {q_half:.3e} m3/s")


if __name__ == "__main__":
    for n in sys.argv[1:]:
        build(n)
