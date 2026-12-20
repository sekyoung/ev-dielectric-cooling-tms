"""Generate the OpenFOAM (v2406) validation case for the selected design A (pin-fin channel, AC-110 at 65 C).

Domain: one transverse period (S_T) of the staggered bank, 10 rows (= one 15 mm die cell), full pin height H_f,
2 mm upstream / 4 mm downstream buffers. Symmetry on both sides (half pins on the side planes in even rows).
Physics: steady laminar incompressible (simpleFoam) + passive temperature via the scalarTransport function object
(constant properties at 65 C, Pr = 57.6). Pins and the base under the array are isothermal (T = 1), inlet T = 0,
cover adiabatic -> average h over the wetted area, compared with the Zukauskas/Gaddis-Gnielinski model at the same
velocity with constant properties (Pr/Pr_s = 1, mu_w = mu).

Elliptic option (3rd argument a/b > 1): pins become elliptic cylinders (minor axis d across the flow, major axis a/b*d
along it, written as an STL), with the tightest pitches allowed by the >= 1 mm gap rule (calc/phase1/inverter_deprecated/elliptic_check.py) and as
many rows as fit the same ~15 mm array length.

Usage: .venv/bin/python tools/phase1/inverter_deprecated/cfd_case_A.py <case_dir> [cell_mm] [a/b]
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import math
import os
import sys

case = sys.argv[1]
from cfdpaths import guard_case; guard_case(case)  # committed set-up is what ran: CFD_OVERWRITE=1 to replace
dx = float(sys.argv[2]) * 1e-3 if len(sys.argv) > 2 else 0.0625e-3
sys.path.insert(0, os.path.join(projpaths.ROOT, "calc"))
import fluids  # noqa: E402

d, ST, SL, H = 0.75e-3, 1.75e-3, 1.75e-3 * math.sqrt(3) / 2, 6e-3
NROW, LUP, LDN = 10, 2e-3, 4e-3
AB = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
if AB > 1:
    import elliptic_check  # noqa: E402
    eg = elliptic_check.geometry(d / 2, AB)
    ST, SL = eg["ST"], eg["SL"]
    NROW = max(1, round(10 * 1.75e-3 * math.sqrt(3) / 2 / SL))     # same array length as the circular case
V = (10 / 3 / 60000) / (H * 34e-3)                      # frontal velocity of design A (3.33 L/min/module)
p = fluids.ac110(65.0)
LARR = NROW * SL
L = LUP + LARR + LDN
nu, alpha = p["nu"], p["k"] / (p["rho"] * p["cp"])

pins = []
for i in range(NROW):
    x = LUP + (i + 0.5) * SL
    ys = (0.0, ST) if i % 2 == 0 else (ST / 2,)
    pins += [(x, y) for y in ys]

HDR = """FoamFile {{ version 2.0; format ascii; class {cls}; object {obj}; }}
"""


def w(rel, cls, obj, body):
    path = os.path.join(case, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(HDR.format(cls=cls, obj=obj) + body)


n = lambda length: max(1, round(length / dx))
ny, nz = n(ST), n(H)
nx = (n(LUP), n(LARR), n(LDN))
xs = (0, LUP, LUP + LARR, L)
# 16 shared vertices: x-stations 0..3, each with the 4 corners (y, z) = (0,0) (ST,0) (ST,H) (0,H)
verts = [(x, y, z) for x in xs for (y, z) in ((0, 0), (ST, 0), (ST, H), (0, H))]
vid = lambda i, c: 4 * i + c                     # station i, corner c
blocks = []
for bi in range(3):
    a0, a1 = bi, bi + 1
    hexv = [vid(a0, 0), vid(a1, 0), vid(a1, 1), vid(a0, 1), vid(a0, 3), vid(a1, 3), vid(a1, 2), vid(a0, 2)]
    blocks.append(f"hex ({' '.join(map(str, hexv))}) ({nx[bi]} {ny} {nz}) simpleGrading (1 1 1)")
v = "\n".join(f"({a:.9g} {b:.9g} {c:.9g})" for a, b, c in verts)


def face(bi, which):
    a0, a1 = bi, bi + 1
    return {"xmin": f"({vid(a0, 0)} {vid(a0, 3)} {vid(a0, 2)} {vid(a0, 1)})",
            "xmax": f"({vid(a1, 0)} {vid(a1, 1)} {vid(a1, 2)} {vid(a1, 3)})",
            "ymin": f"({vid(a0, 0)} {vid(a1, 0)} {vid(a1, 3)} {vid(a0, 3)})",
            "ymax": f"({vid(a0, 1)} {vid(a0, 2)} {vid(a1, 2)} {vid(a1, 1)})",
            "zmin": f"({vid(a0, 0)} {vid(a0, 1)} {vid(a1, 1)} {vid(a1, 0)})",
            "zmax": f"({vid(a0, 3)} {vid(a1, 3)} {vid(a1, 2)} {vid(a0, 2)})"}[which]


w("system/blockMeshDict", "dictionary", "blockMeshDict", f"""
convertToMeters 1;
vertices ({v});
blocks ({' '.join(blocks)});
boundary (
  inlet {{ type patch; faces ({face(0, 'xmin')}); }}
  outlet {{ type patch; faces ({face(2, 'xmax')}); }}
  sideLow {{ type symmetry; faces ({' '.join(face(b, 'ymin') for b in range(3))}); }}
  sideHigh {{ type symmetry; faces ({' '.join(face(b, 'ymax') for b in range(3))}); }}
  cover {{ type wall; faces ({' '.join(face(b, 'zmax') for b in range(3))}); }}
  baseUp {{ type wall; faces ({face(0, 'zmin')}); }}
  baseArr {{ type wall; faces ({face(1, 'zmin')}); }}
  baseDn {{ type wall; faces ({face(2, 'zmin')}); }}
);
mergePatchPairs ();
""")

geo = "\n".join(f"  pin{i} {{ type searchableCylinder; point1 ({x:.9g} {y:.9g} {-1e-3}); point2 ({x:.9g} {y:.9g} {H + 1e-3:.9g}); radius {d / 2:.9g}; }}"
                for i, (x, y) in enumerate(pins))
if AB > 1:                                       # closed elliptic cylinders, z = -1 mm .. H + 1 mm, one STL solid "pins"
    a_, b_, N = AB * d / 2, d / 2, 240
    tri = []
    for (x, y) in pins:
        ring = [(x + a_ * math.cos(2 * math.pi * k / N), y + b_ * math.sin(2 * math.pi * k / N)) for k in range(N)]
        z0, z1 = -1e-3, H + 1e-3
        for k in range(N):
            (x1, y1), (x2, y2) = ring[k], ring[(k + 1) % N]
            tri += [((x1, y1, z0), (x2, y2, z0), (x2, y2, z1)), ((x1, y1, z0), (x2, y2, z1), (x1, y1, z1)),
                    ((x, y, z0), (x2, y2, z0), (x1, y1, z0)), ((x, y, z1), (x1, y1, z1), (x2, y2, z1))]
    os.makedirs(os.path.join(case, "constant", "triSurface"), exist_ok=True)
    with open(os.path.join(case, "constant", "triSurface", "pins.stl"), "w") as f:
        f.write("solid pins\n")
        for t in tri:
            f.write("facet normal 0 0 0\n outer loop\n" + "".join(f"  vertex {q[0]:.9g} {q[1]:.9g} {q[2]:.9g}\n" for q in t)
                    + " endloop\nendfacet\n")
        f.write("endsolid pins\n")
    geo = "  pins.stl { type triSurfaceMesh; name pins; }"
w("system/snappyHexMeshDict", "dictionary", "snappyHexMeshDict", f"""
castellatedMesh true; snap true; addLayers true;
geometry {{
{geo}
  nearBase {{ type searchableBox; min ({LUP - 0.5e-3:.9g} -1 -1); max ({LUP + LARR + 0.5e-3:.9g} 1 {0.25e-3:.9g}); }}
}}
castellatedMeshControls {{
  maxLocalCells 8000000; maxGlobalCells 30000000; minRefinementCells 0; maxLoadUnbalance 0.10;
  nCellsBetweenLevels 3; features ();
  refinementSurfaces {{ "pin.*" {{ level (1 1); patchInfo {{ type wall; inGroups (pins); }} }} }}
  resolveFeatureAngle 30;
  refinementRegions {{ nearBase {{ mode inside; levels ((1e15 1)); }} }}
  locationInMesh ({LUP / 2:.9g} {ST * 0.37:.9g} {H / 2:.9g});
  allowFreeStandingZoneFaces true;
}}
snapControls {{ nSmoothPatch 3; tolerance 2.0; nSolveIter 60; nRelaxIter 5; nFeatureSnapIter 10;
  implicitFeatureSnap true; explicitFeatureSnap false; multiRegionFeatureSnap false; }}
addLayersControls {{
  relativeSizes true;
  layers {{ "pin.*" {{ nSurfaceLayers 3; }} baseArr {{ nSurfaceLayers 3; }} }}
  expansionRatio 1.3; finalLayerThickness 0.4; minThickness 0.05; nGrow 0; featureAngle 180;
  slipFeatureAngle 30; nRelaxIter 5; nSmoothSurfaceNormals 1; nSmoothNormals 3; nSmoothThickness 10;
  maxFaceThicknessRatio 0.5; maxThicknessToMedialRatio 0.3; minMedialAxisAngle 90; nBufferCellsNoExtrude 0;
  nLayerIter 50;
}}
meshQualityControls {{ #includeEtc "caseDicts/meshQualityDict"
  nSmoothScale 4; errorReduction 0.75; relaxed {{ maxNonOrtho 75; }} }}
mergeTolerance 1e-6;
""")

w("system/controlDict", "dictionary", "controlDict", f"""
application simpleFoam; startFrom latestTime; startTime 0; stopAt endTime; endTime 4000; deltaT 1;
writeControl timeStep; writeInterval 4000; purgeWrite 1; writeFormat binary; writePrecision 8;
timeFormat general; runTimeModifiable true;
functions {{
  T {{ type scalarTransport; libs (solverFunctionObjects); field T; D {alpha:.6e}; nCorr 1;
       bounded01 false; resetOnStartUp false; writeControl writeTime; }}
  outletFlux {{ type surfaceFieldValue; libs (fieldFunctionObjects); regionType patch; name outlet;
       operation weightedSum; weightField phi; fields (T); writeFields false; log true; writeControl timeStep; writeInterval 50; }}
  outletPhi {{ type surfaceFieldValue; libs (fieldFunctionObjects); regionType patch; name outlet;
       operation sum; fields (phi); writeFields false; log true; writeControl timeStep; writeInterval 50; }}
  inletP {{ type surfaceFieldValue; libs (fieldFunctionObjects); regionType patch; name inlet;
       operation areaAverage; fields (p); writeFields false; log true; writeControl timeStep; writeInterval 50; }}
  wetArea {{ type surfaceFieldValue; libs (fieldFunctionObjects); regionType patch; names ("pin.*" baseArr);
       operation areaIntegrate; fields (T); writeFields false; log true; writeControl timeStep; writeInterval 4000; }}
}}
""")
w("system/fvSchemes", "dictionary", "fvSchemes", """
ddtSchemes { default steadyState; }
gradSchemes { default Gauss linear; grad(U) cellLimited Gauss linear 1; grad(T) cellLimited Gauss linear 1; }
divSchemes { default none; div(phi,U) bounded Gauss linearUpwind grad(U); div(phi,T) bounded Gauss linearUpwind grad(T);
             div((nuEff*dev2(T(grad(U))))) Gauss linear; }
laplacianSchemes { default Gauss linear limited corrected 0.5; }
interpolationSchemes { default linear; }
snGradSchemes { default limited corrected 0.5; }
wallDist { method meshWave; }
""")
w("system/fvSolution", "dictionary", "fvSolution", """
solvers {
  p { solver GAMG; smoother GaussSeidel; tolerance 1e-8; relTol 0.05; }
  "(U|T)" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-10; relTol 0.05; }
}
SIMPLE { nNonOrthogonalCorrectors 1; consistent yes; residualControl { p 1e-6; U 1e-7; } }
relaxationFactors { fields { p 0.7; } equations { U 0.7; T 0.8; } }
""")
w("system/decomposeParDict", "dictionary", "decomposeParDict", """
numberOfSubdomains 16; method simple; coeffs { n (16 1 1); }
""")
w("constant/transportProperties", "dictionary", "transportProperties", f"transportModel Newtonian; nu {nu:.6e};\n")
w("constant/momentumTransport", "dictionary", "momentumTransport", "simulationType laminar;\n")
w("constant/turbulenceProperties", "dictionary", "turbulenceProperties", "simulationType laminar;\n")
walls = "cover { type noSlip; } \"base.*\" { type noSlip; } \"pin.*\" { type noSlip; }"
w("0.orig/U", "volVectorField", "U", f"""dimensions [0 1 -1 0 0 0 0]; internalField uniform ({V:.6g} 0 0);
boundaryField {{ #includeEtc "caseDicts/setConstraintTypes"
  inlet {{ type fixedValue; value uniform ({V:.6g} 0 0); }}
  outlet {{ type inletOutlet; inletValue uniform (0 0 0); value uniform ({V:.6g} 0 0); }}
  "side.*" {{ type symmetry; }} {walls} }}
""")
w("0.orig/p", "volScalarField", "p", """dimensions [0 2 -2 0 0 0 0]; internalField uniform 0;
boundaryField { #includeEtc "caseDicts/setConstraintTypes"
  inlet { type zeroGradient; } outlet { type fixedValue; value uniform 0; } "side.*" { type symmetry; }
  cover { type zeroGradient; } "base.*" { type zeroGradient; } "pin.*" { type zeroGradient; } }
""")
w("0.orig/T", "volScalarField", "T", """dimensions [0 0 0 0 0 0 0]; internalField uniform 0;
boundaryField { #includeEtc "caseDicts/setConstraintTypes"
  inlet { type fixedValue; value uniform 0; } outlet { type inletOutlet; inletValue uniform 0; value uniform 0; }
  "side.*" { type symmetry; } cover { type zeroGradient; } baseUp { type zeroGradient; } baseDn { type zeroGradient; }
  baseArr { type fixedValue; value uniform 1; } "pin.*" { type fixedValue; value uniform 1; } }
""")
meta = dict(d=d, ST=ST, SL=SL, H=H, NROW=NROW, LARR=LARR, V=V, nu=nu, alpha=alpha, rho=p["rho"], cp=p["cp"], k=p["k"],
            Pr=nu / alpha, dx=dx, npins=len(pins), ab=AB)
with open(os.path.join(case, "case_meta.json"), "w") as f:
    import json
    json.dump(meta, f, indent=1)
w("Allrun", "dictionary", "Allrun", "")
with open(os.path.join(case, "Allrun"), "w") as f:
    f.write("""#!/bin/bash
source /usr/lib/openfoam/openfoam2406/etc/bashrc
cd "$(dirname "$0")"
set -e
blockMesh > log.blockMesh 2>&1
decomposePar -force > log.decomposePar 2>&1
mpirun -np 16 --use-hwthread-cpus snappyHexMesh -parallel -overwrite > log.snappyHexMesh 2>&1
mpirun -np 16 --use-hwthread-cpus checkMesh -parallel > log.checkMesh 2>&1 || true
for p in processor*; do rm -rf $p/0; cp -r 0.orig $p/0; done
mpirun -np 16 --use-hwthread-cpus simpleFoam -parallel > log.simpleFoam 2>&1
echo DONE
""")
os.chmod(os.path.join(case, "Allrun"), 0o755)
print(f"case written: {case}; V = {V:.4f} m/s, Pr = {nu / alpha:.1f}, base cells {sum(nx)} x {ny} x {nz}, pins {len(pins)}")
