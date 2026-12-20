"""Lee & Kim 2024 (IJHMT 224:125336) manifold microchannel (MMC) heat sink, microscale, in our OpenFOAM v2406 conjugate
set-up (user 11-20: validate the gyroid at microscale, 1 mm rule set aside). Structure (2) = their micro pin-fins,
(3) = a microscale gyroid in the same manifold unit cell (the gyroid replaces the fins; the manifold flow is kept,
because parallel flow along the 5 mm chip at 75 um height is not a meaningful design at this scale).

Geometry (paper Table 1): 5 x 5 mm chip, five inlet/outlet manifold conduit pairs (period 1 mm); per half period:
inlet conduit half-width L_in/2 = 113 um, manifold wall t_man 167 um, outlet conduit half-width L_out/2 = 220 um
(flow length L_flow 500 um); inlet conduit height H_in 260 um, outlet H_out 500 um; pin-fins D 50 um, pitch S 90 um
(square array), height H_ch 75 um, porosity 0.758; Si substrate 500 - 75 = 425 um; heater on the backside, 5 x 5 mm.
Domain: one half period (x 0 = inlet conduit mid-plane .. 500 um = outlet conduit mid-plane, both symmetry), width
y 0..S/2 for pins (pin row on the symmetry plane y = 0) or one gyroid cell a for the gyroid (symmetry on both sides,
as the G_* presets), z -425 (heater) .. 0 (fin base) .. 75 (fin tips / glass manifold underside) .. 335 (inlet conduit top
= inlet) and .. 575 (outlet conduit top = outlet). Glass manifold walls adiabatic (k_glass ~ 1.1 W/mK).
Solid (fins or gyroid): level set on a voxel grid -> marching cubes STL -> snappyHexMesh cellZone; substrate by box.
Gyroid: network type, solid where f < c(phi) (as tools/phase1/inverter/cfd_case_F.py), uniform porosity phi = 0.75 (pins 0.758), cell a.
Fluid: water at 23 C (CoolProp), laminar; inlet velocity uniform over the inlet conduit top. Si k 148 W/mK.
Flow per unit cell = Q_total / 10 (half periods) x width / 5 mm.  Heat flux q''_eff on the bottom.
Data reduction (paper): R''_th,eff = (T_heater - T_in)/q'' - t_s/k_s; h_avg as the paper (not computed here).
Measured pin-fins at q'' 400 W/cm2 (Fig. 9a): R''_th,eff 0.120 / 0.080 / 0.0625 / 0.052 / 0.047 / 0.044 K cm2/W at
50 / 100 / 150 / 200 / 250 / 300 ml/min.
Usage: .venv/bin/python tools/phase1/inverter/cfd_case_leekim.py <case_dir> <pins|gyroid> <Q ml/min> [q W/cm2=400] [a_um=90] [dx_um=5]
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import math
import os
import sys
import numpy as np
from skimage import measure
from CoolProp.CoolProp import PropsSI

case, KIND, QML = sys.argv[1], sys.argv[2], float(sys.argv[3])
from cfdpaths import guard_case; guard_case(case)  # committed set-up is what ran: CFD_OVERWRITE=1 to replace
assert KIND in ("pins", "gyroid")
QQ = (float(sys.argv[4]) if len(sys.argv) > 4 else 400.0) * 1e4
A_G = (float(sys.argv[5]) if len(sys.argv) > 5 else 90.0) * 1e-6
DX = (float(sys.argv[6]) if len(sys.argv) > 6 else 5.0) * 1e-6
um = 1e-6
XIN, XW, XOUT = 113 * um, 280 * um, 500 * um          # inlet conduit half-width end, manifold wall end, outlet mid
ZS, HCH, HIN, HOUT = -425 * um, 75 * um, 260 * um, 500 * um
D, S, PHI = 50 * um, 90 * um, 0.75
WY = S / 2 if KIND == "pins" else A_G
T_IN = 296.15
FL = {x: PropsSI(k, "T", T_IN, "P", 2e5, "Water") for x, k in (("rho", "D"), ("cp", "C"), ("k", "L"), ("mu", "V"))}
K_SI = 148.0
QCELL = QML / 60e6 / 10 * WY / 5e-3
U_IN = QCELL / (XIN * WY)
Pr = FL["mu"] * FL["cp"] / FL["k"]
HDR = "FoamFile {{ version 2.0; format ascii; class {cls}; object {obj}; }}\n"
BC = '#includeEtc "caseDicts/setConstraintTypes"'


def w(rel, body, cls="dictionary"):
    path = os.path.join(case, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(HDR.format(cls=cls, obj=os.path.basename(rel)) + body)


# ---------------- solid STL: voxel level set (solid where F < 0) -> marching cubes; extends past x, y and into the
# substrate so the caps are outside the fluid; top kept 0.5 um below the glass so the fin tips stay solid cells
vx = 0.5 * um
ext = 3 * DX
xs = np.arange(-ext, XOUT + ext + vx, vx)
ys = np.arange(-ext, WY + ext + vx, vx)
zs = np.arange(-2 * DX, HCH - 0.5 * um + vx / 2, vx)
X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij")
if KIND == "pins":
    px = np.arange(S / 2, XOUT + S, S)
    dist = np.full(X.shape, np.inf)
    for cx in px:
        for cy in (0.0, S):
            dist = np.minimum(dist, np.hypot(X - cx, Y - cy))
    F = dist - D / 2
else:
    k2 = 2 * np.pi / A_G
    f = np.sin(k2 * X) * np.cos(k2 * Y) + np.sin(k2 * Y) * np.cos(k2 * Z) + np.sin(k2 * Z) * np.cos(k2 * X)
    g = np.linspace(0, 2 * np.pi, 64, endpoint=False)
    G1, G2, G3 = np.meshgrid(g, g, g, indexing="ij")
    fp = np.sort((np.sin(G1) * np.cos(G2) + np.sin(G2) * np.cos(G3) + np.sin(G3) * np.cos(G1)).ravel())
    c = np.interp(1 - PHI, np.linspace(0, 1, fp.size), fp)      # solid fraction 1 - phi below c
    F = f - c
F = np.pad(F, 1, constant_values=1.0)                  # close the surface (padding is fluid)
F[np.abs(F) < 1e-3 * vx] = 1e-3 * vx                    # level-set zeros on grid nodes give zero-area triangles
verts, faces, _, _ = measure.marching_cubes(F, 0.0, spacing=(vx, vx, vx))
verts += np.array([xs[0] - vx, ys[0] - vx, zs[0] - vx])
# as tools/phase1/inverter/cfd_case_F.py (11-20 fix: the first STL had inward normals, snappy found no cells inside -> no pins):
_, first, weld = np.unique(np.round(verts / (1e-4 * vx)).astype(np.int64), axis=0, return_index=True, return_inverse=True)
verts, faces = verts[first], weld.ravel()[faces]       # weld coincident points
faces = faces[(faces[:, 0] != faces[:, 1]) & (faces[:, 1] != faces[:, 2]) & (faces[:, 2] != faces[:, 0])]
tri = verts[faces]
vol = np.einsum("ij,ij->i", tri[:, 0], np.cross(tri[:, 1], tri[:, 2])).sum() / 6
if vol < 0:                                           # snappy's inside test needs outward normals
    faces = faces[:, ::-1]
    tri = verts[faces]
    vol = -vol
edges = np.sort(np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]]), axis=1)
_, ecnt = np.unique(edges, axis=0, return_counts=True)
closed = bool(np.all(ecnt == 2))
nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-30
os.makedirs(os.path.join(case, "constant", "triSurface"), exist_ok=True)
rec = np.zeros(len(tri), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
rec["n"], rec["v"] = nrm, tri
with open(os.path.join(case, "constant", "triSurface", "solid.stl"), "wb") as fh:
    fh.write(b"leekim solid (tools/phase1/inverter/cfd_case_leekim.py; a header starting with solid reads as ASCII)".ljust(80, b" ")[:80])
    fh.write(np.uint32(len(tri)).tobytes())
    fh.write(rec.tobytes())
inside = (X >= 0) & (X <= XOUT) & (Y >= 0) & (Y <= WY) & (Z >= 0)
solid_frac_layer = float(np.mean(F[1:-1, 1:-1, 1:-1][inside] < 0))

# ---------------- multi-block background
nn = lambda l, d: max(2, round(l / d))
XB, ZB = [0.0, XIN, XW, XOUT], [ZS, 0.0, HCH]
blocks_def = [(i, 0) for i in range(3)] + [(i, 1) for i in range(3)] + [("in", None), ("out", None)]
vidx, verts_b = {}, []


def vid(x, y, z):
    key = (round(x * 1e9), round(y * 1e9), round(z * 1e9))
    if key not in vidx:
        vidx[key] = len(verts_b)
        verts_b.append((x, y, z))
    return vidx[key]


blocks, cnt, owner = [], {}, {}
SIDE = dict(xmin=(0, 4, 7, 3), xmax=(1, 2, 6, 5), ymin=(0, 1, 5, 4), ymax=(3, 7, 6, 2), zmin=(0, 3, 2, 1), zmax=(4, 5, 6, 7))
ny = nn(WY, DX)
spec = []
for i in range(3):
    spec.append((XB[i], XB[i + 1], ZS, 0.0, nn(XB[i + 1] - XB[i], DX), 17))
    spec.append((XB[i], XB[i + 1], 0.0, HCH, nn(XB[i + 1] - XB[i], DX), nn(HCH, DX)))
spec.append((0.0, XIN, HCH, HCH + HIN, nn(XIN, DX), nn(HIN, 2 * DX)))
spec.append((XW, XOUT, HCH, HCH + HOUT, nn(XOUT - XW, DX), nn(HOUT, 2 * DX)))
for (x0, x1, z0, z1, nx, nz) in spec:
    hv = [vid(x0, 0, z0), vid(x1, 0, z0), vid(x1, WY, z0), vid(x0, WY, z0),
          vid(x0, 0, z1), vid(x1, 0, z1), vid(x1, WY, z1), vid(x0, WY, z1)]
    grade = "(1 1 0.25)" if z0 == ZS else "(1 1 1)"
    blocks.append(f"hex ({' '.join(map(str, hv))}) ({nx} {ny} {nz}) simpleGrading {grade}")
    for side, q in SIDE.items():
        f = tuple(hv[m] for m in q)
        key = tuple(sorted(f))
        cnt[key] = cnt.get(key, 0) + 1
        owner[key] = f
patches = {}
for key, c_ in cnt.items():
    if c_ != 1:
        continue
    f = owner[key]
    cx, cy, cz = (np.mean([verts_b[v][d] for v in f]) for d in range(3))
    if abs(cz - ZS) < 1e-12:
        name = "bottom"
    elif abs(cz - (HCH + HIN)) < 1e-12 and cx < XIN:
        name = "inlet"
    elif abs(cz - (HCH + HOUT)) < 1e-12:
        name = "outlet"
    elif abs(cx) < 1e-12:
        name = "symX0"
    elif abs(cx - XOUT) < 1e-12:
        name = "symX1"
    elif abs(cy) < 1e-12:
        name = "symY0"
    elif abs(cy - WY) < 1e-12:
        name = "symY1"
    else:
        name = "walls"
    patches.setdefault(name, []).append("(" + " ".join(map(str, f)) + ")")
ptype = dict(inlet="patch", outlet="patch", symX0="symmetry", symX1="symmetry", symY0="symmetry", symY1="symmetry")
w("system/blockMeshDict", "convertToMeters 1;\nvertices (\n" + "".join(f"  ({x:.9g} {y:.9g} {z:.9g})\n" for x, y, z in verts_b)
  + ");\nblocks (\n" + "".join(f"  {b}\n" for b in blocks) + ");\nboundary (\n"
  + "".join(f"  {nm} {{ type {ptype.get(nm, 'wall')}; faces ({' '.join(fs)}); }}\n" for nm, fs in patches.items())
  + ");\nmergePatchPairs ();\n")
LOC = (XW + 0.37 * (XOUT - XW), 0.41 * WY, HCH + 0.63 * HOUT)
w("system/snappyHexMeshDict", f"""castellatedMesh true; snap true; addLayers false;
geometry {{ solid.stl {{ type triSurfaceMesh; name lattice; }} }}
castellatedMeshControls {{
  maxLocalCells 8000000; maxGlobalCells 30000000; minRefinementCells 0; maxLoadUnbalance 0.10;
  nCellsBetweenLevels 3; features ();
  refinementSurfaces {{ lattice {{ level (1 1); faceZone lattice; cellZone lattice; cellZoneInside inside; }} }}
  resolveFeatureAngle 30; refinementRegions {{ }}
  locationInMesh ({LOC[0]:.9g} {LOC[1]:.9g} {LOC[2]:.9g});
  allowFreeStandingZoneFaces true;
}}
snapControls {{ nSmoothPatch 3; tolerance 2.0; nSolveIter 60; nRelaxIter 5; nFeatureSnapIter 10;
  implicitFeatureSnap false; explicitFeatureSnap false; multiRegionFeatureSnap false; }}
addLayersControls {{ relativeSizes true; layers {{ }} expansionRatio 1.3; finalLayerThickness 0.4; minThickness 0.05;
  nGrow 0; featureAngle 180; nRelaxIter 5; nSmoothSurfaceNormals 1; nSmoothNormals 3; nSmoothThickness 10;
  maxFaceThicknessRatio 0.5; maxThicknessToMedialRatio 0.3; minMedialAxisAngle 90; nBufferCellsNoExtrude 0; nLayerIter 50; }}
meshQualityControls {{ #includeEtc "caseDicts/meshQualityDict"
  minVol {1e-3 * (DX / 2) ** 3:.3g}; nSmoothScale 4; errorReduction 0.75; relaxed {{ maxNonOrtho 75; }} }}
mergeTolerance 1e-6;
""")
w("system/topoSetDict", f"""actions (
  {{ name solidCells; type cellSet; action new; source zoneToCell; zones (lattice); }}
  {{ name solidCells; type cellSet; action add; source boxToCell; boxes ((-1 -1 -1) (1 1 0)); }}
  {{ name lattice; type cellZoneSet; action remove; }}
  {{ name allFluid; type cellSet; action new; source cellToCell; set solidCells; }}
  {{ name allFluid; type cellSet; action invert; }}
  {{ name fluidCells; type cellSet; action new; source regionToCell; set allFluid; nErode 0;
    insidePoints (({LOC[0]:.9g} {LOC[1]:.9g} {LOC[2]:.9g})); }}
  {{ name pockets; type cellSet; action new; source cellToCell; sets (allFluid); }}
  {{ name pockets; type cellSet; action subtract; source cellToCell; sets (fluidCells); }}
  {{ name solidCells; type cellSet; action add; source cellToCell; sets (pockets); }}
  {{ name solid; type cellZoneSet; action new; source setToCellZone; set solidCells; }}
  {{ name fluid; type cellZoneSet; action new; source setToCellZone; set fluidCells; }}
  {{ name heaterFaces; type faceSet; action new; source patchToFace; patch bottom; }}
);
""")
w("system/createPatchDict", """pointSync false;
patches ( { name heater; patchInfo { type wall; } constructFrom set; set heaterFaces; } );
""")
for r in ("", "fluid/", "solid/"):
    w(f"system/{r}decomposeParDict", "numberOfSubdomains 16; method scotch;\n")
w("system/fvSchemes", "ddtSchemes { default steadyState; } gradSchemes { default Gauss linear; } divSchemes { default none; }\n"
  "laplacianSchemes { default Gauss linear corrected; } interpolationSchemes { default linear; } snGradSchemes { default corrected; }\n")
w("system/fvSolution", "solvers { }\n")
w("constant/regionProperties", "regions ( fluid (fluid) solid (solid) );\n")
w("constant/fluid/thermophysicalProperties", f"""thermoType {{ type heRhoThermo; mixture pureMixture; transport const; thermo hConst;
  equationOfState rhoConst; specie specie; energy sensibleEnthalpy; }}
mixture {{ specie {{ molWeight 18; }} equationOfState {{ rho {FL['rho']:.6g}; }}
  thermodynamics {{ Cp {FL['cp']:.6g}; Hf 0; }} transport {{ mu {FL['mu']:.6g}; Pr {Pr:.6g}; }} }}
""")
for g in ("constant/fluid/g", "constant/g"):
    w(g, "dimensions [0 1 -2 0 0 0 0]; value (0 0 0);\n", cls="uniformDimensionedVectorField")
for f_ in ("momentumTransport", "turbulenceProperties"):
    w(f"constant/fluid/{f_}", "simulationType laminar;\n")
w("constant/solid/thermophysicalProperties", f"""thermoType {{ type heSolidThermo; mixture pureMixture; transport constIso; thermo hConst;
  equationOfState rhoConst; specie specie; energy sensibleEnthalpy; }}
mixture {{ specie {{ molWeight 28; }} transport {{ kappa {K_SI}; }} thermodynamics {{ Hf 0; Cp 705; }}
  equationOfState {{ rho 2329; }} }}
""")
w("0.orig/fluid/U", f"""dimensions [0 1 -1 0 0 0 0]; internalField uniform (0 0 0);
boundaryField {{ ".*" {{ type noSlip; }} {BC}
  inlet {{ type fixedValue; value uniform (0 0 {-U_IN:.6g}); }}
  outlet {{ type inletOutlet; inletValue uniform (0 0 0); value uniform (0 0 0); }} }}
""", cls="volVectorField")
w("0.orig/fluid/p_rgh", """dimensions [1 -1 -2 0 0 0 0]; internalField uniform 1e5;
boundaryField { ".*" { type fixedFluxPressure; value uniform 1e5; } #includeEtc "caseDicts/setConstraintTypes"
  outlet { type fixedValue; value uniform 1e5; } }
""", cls="volScalarField")
w("0.orig/fluid/p", f"""dimensions [1 -1 -2 0 0 0 0]; internalField uniform 1e5;
boundaryField {{ ".*" {{ type calculated; value uniform 1e5; }} {BC} }}
""", cls="volScalarField")
w("0.orig/fluid/T", f"""dimensions [0 0 0 1 0 0 0]; internalField uniform {T_IN};
boundaryField {{ ".*" {{ type zeroGradient; }} {BC}
  inlet {{ type fixedValue; value uniform {T_IN}; }}
  outlet {{ type inletOutlet; inletValue uniform {T_IN}; value uniform {T_IN}; }}
  fluid_to_solid {{ type compressible::turbulentTemperatureCoupledBaffleMixed; Tnbr T; kappaMethod fluidThermo; value uniform {T_IN}; }} }}
""", cls="volScalarField")
w("0.orig/solid/T", f"""dimensions [0 0 0 1 0 0 0]; internalField uniform {T_IN + 30};
boundaryField {{ ".*" {{ type zeroGradient; }} {BC}
  heater {{ type externalWallHeatFluxTemperature; mode flux; q uniform {QQ:.6g}; kappaMethod solidThermo; value uniform {T_IN + 30}; }}
  solid_to_fluid {{ type compressible::turbulentTemperatureCoupledBaffleMixed; Tnbr T; kappaMethod solidThermo; value uniform {T_IN + 30}; }} }}
""", cls="volScalarField")
w("0.orig/solid/p", f"""dimensions [1 -1 -2 0 0 0 0]; internalField uniform 1e5;
boundaryField {{ ".*" {{ type calculated; value uniform 1e5; }} {BC} }}
""", cls="volScalarField")
ROOT = projpaths.ROOT
import sys as _sys; _sys.path.insert(0, os.path.join(projpaths.ROOT, "calc")); from cfdpaths import cfd_case  # noqa: E402,E702  (cfd/<topic>/<case>, 11-25)
for f_ in ("fvSchemes", "fvSolution"):                  # numerics as our other conjugate cases (cfd/A_cht_m0)
    for reg, src in (("fluid", "fluid"), ("solid", "pins")):
        txt = open(os.path.join(cfd_case("A_cht_m0"), "system", src, f_)).read()
        w(f"system/{reg}/{f_}", txt.split("\n", 1)[1] if txt.startswith("FoamFile") else txt)
fo = lambda name, body: f"  {name} {{ {body} writeControl timeStep; writeInterval 50; log true; }}\n"
sfv = "type surfaceFieldValue; libs (fieldFunctionObjects); writeFields false;"
w("system/controlDict", "application chtMultiRegionSimpleFoam; startFrom latestTime; startTime 0; stopAt endTime; endTime 1500;\n"
  "deltaT 1; writeControl timeStep; writeInterval 500; purgeWrite 1; writeFormat binary; writePrecision 8; timeFormat general;\n"
  "runTimeModifiable true;\nfunctions {\n"
  + fo("outletFlux", f"{sfv} region fluid; regionType patch; name outlet; operation weightedSum; weightField phi; fields (T);")
  + fo("outletPhi", f"{sfv} region fluid; regionType patch; name outlet; operation sum; fields (phi);")
  + fo("inletP", f"{sfv} region fluid; regionType patch; name inlet; operation areaAverage; fields (p);")
  + fo("outletP", f"{sfv} region fluid; regionType patch; name outlet; operation areaAverage; fields (p);")
  + fo("heaterT", f"{sfv} region solid; regionType patch; name heater; operation areaAverage; fields (T);")
  + fo("heaterA", f"{sfv} region solid; regionType patch; name heater; operation areaIntegrate; fields (T);")
  + "}\n")
json.dump(dict(paper="Lee & Kim 2024 IJHMT MMC", kind=KIND, Q_ml_min=QML, Q_cell=QCELL, U_in=U_IN, q=QQ, T_in=T_IN,
               fluid=FL, Pr=Pr, k_si=K_SI, t_s=-ZS, WY=WY, a_gyroid=A_G if KIND == "gyroid" else None, phi=PHI,
               solid_fraction_fin_layer=solid_frac_layer, stl_closed=closed, stl_volume_um3=vol * 1e18, dx=DX, stl_triangles=int(len(tri))),
          open(os.path.join(case, "case_meta.json"), "w"), indent=1)
open(os.path.join(case, "Allrun"), "w").write("""#!/bin/bash
# mesh + solve inside the OpenFOAM v2406 container (run_podman.sh). ./Allrun mesh = mesh only. NP = ranks (default 16).
source /usr/lib/openfoam/openfoam2406/etc/bashrc
cd "$(dirname "$0")"
set -e
NP=${NP:-16}
sed -i "s/numberOfSubdomains [0-9]*;/numberOfSubdomains $NP;/" system/decomposeParDict system/*/decomposeParDict
blockMesh > log.blockMesh 2>&1
snappyHexMesh -overwrite > log.snappyHexMesh 2>&1
topoSet > log.topoSet 2>&1
createPatch -overwrite > log.createPatch 2>&1
splitMeshRegions -cellZonesOnly -overwrite > log.splitMeshRegions 2>&1
rm -rf 0 && cp -r 0.orig 0
checkMesh -region fluid > log.checkMesh.fluid 2>&1 || true
checkMesh -region solid > log.checkMesh.solid 2>&1 || true
[ "$1" = "mesh" ] && { echo MESH_DONE; exit 0; }
decomposePar -allRegions -force > log.decomposePar 2>&1
for p in processor*; do cp constant/g $p/constant/; done
mpirun -np $NP --use-hwthread-cpus chtMultiRegionSimpleFoam -parallel > log.cht 2>&1
echo DONE
""")
os.chmod(os.path.join(case, "Allrun"), 0o755)
open(os.path.join(case, "run_podman.sh"), "w").write("""#!/bin/bash
CASE="$(cd "$(dirname "$0")" && pwd)"
podman run --rm --userns=keep-id --ipc=host -e NP="${NP:-16}" -v "$CASE":"$CASE" docker.io/opencfd/openfoam-default:2406 bash "$CASE/Allrun" "$@"
""")
os.chmod(os.path.join(case, "run_podman.sh"), 0o755)
print(f"case written: {case}; {KIND}, {QML:g} ml/min -> cell flow {QCELL:.3e} m3/s, U_in {U_IN:.3f} m/s, "
      f"q {QQ / 1e4:.0f} W/cm2, solid fraction in the fin layer {solid_frac_layer:.3f}, STL {len(tri)} tri, closed {closed}, "
      f"volume {vol * 1e18:.3g} um3")
