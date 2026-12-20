"""Conjugate CFD of candidate C1 (round jet onto Cu pins) in AC-110, OpenFOAM v2406 chtMultiRegionSimpleFoam (D43, 2026-11-15).

Question: Osman's validated CFD gives jets on pins 1.8-2.4x the h our separate-zone correlations give, in water-glycol at
Re_jet ~4300. Does that hold in AC-110 (Re_jet ~1200, Pr 58)? This case gives h_b of our C1 geometry in the oil, with the same
mesh settings, boundary conditions and data reduction as A's conjugate case (tools/phase1/inverter_deprecated/cfd_case_A_cht.py, cfd/A_cht_m0), so the
ratio h_b(C1)/h_b(A) cancels biases common to both set-ups (as done for the gyroid F).

Domain: a quarter of one die cell. x = 0 (jet centre, symmetry) .. 7.5 mm (cell end, symmetry), y = 0 (symmetry) .. 5.25 mm
(= 3 S_T, symmetry; the model cell is 5.667 mm, 7 % wider: 5.25 keeps the pin lattice symmetric), z = 0 (base) .. H_f = 6 mm.
Pins: Phase 1 C1 geometry, d 0.75, S_T 1.75, S_L 1.5155 mm, staggered rows at x = i S_L, none within r0 + d/2 of the jet axis
(fin-free radius r0 = d_j = 2.5 mm). Inlet: quarter disc r = 1.25 mm on the cover at the origin, uniform v_j downward
(flow per die = 3.33 L/min / 6). Outlet: cover strip x = 7.0..7.5 mm (half of the 1 mm outlet slot).
Thermal: base (z = 0, fluid and pin roots) at T_in + 40 K, cover adiabatic, laminar, constant AC-110 properties at 65 C.
h_b = Q / (A_base dT_lm), A_base = 7.5 x 5.25 mm (calc/phase1/inverter_deprecated/cfd_C1_post.py).
Usage: .venv/bin/python tools/phase1/inverter_deprecated/cfd_case_C1.py <case_dir> [dx_mm=0.09] [fluid=AC-110|WEG]
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import math
import os
import sys

case = sys.argv[1]
from cfdpaths import guard_case; guard_case(case)  # committed set-up is what ran: CFD_OVERWRITE=1 to replace
sys.path.insert(0, os.path.join(projpaths.ROOT, "calc"))
import fluids  # noqa: E402

dx = float(sys.argv[2]) * 1e-3 if len(sys.argv) > 2 else 0.09e-3
FLUID = sys.argv[3] if len(sys.argv) > 3 else "AC-110"
d, ST, SL, H = 0.75e-3, 1.75e-3, 1.75e-3 * math.sqrt(3) / 2, 6e-3
DJ, R0, X1, Y1 = 2.5e-3, 2.5e-3, 7.5e-3, 3 * ST
Q4 = (10 / 3 / 60000) / 6 / 4                      # quarter of the flow of one die
V = Q4 / (math.pi * DJ ** 2 / 16)                    # jet velocity
p = fluids.props(FLUID, 65.0)
T_IN, T_ROOT, K_CU = 338.15, 378.15, 383.5
mu, k = p["mu"], p["k"]
Pr = mu * p["cp"] / k
pins = [(i * SL, y) for i in range(5) for y in ((0.0, ST, 2 * ST, 3 * ST) if i % 2 == 0 else (0.5 * ST, 1.5 * ST, 2.5 * ST))
        if math.hypot(i * SL, y) >= R0 + d / 2]
HDR = "FoamFile {{ version 2.0; format ascii; class {cls}; object {obj}; }}\n"


def w(rel, body, cls="dictionary"):
    path = os.path.join(case, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(HDR.format(cls=cls, obj=os.path.basename(rel)) + body)


# ---------------- background mesh: one block, patches for inlet/outlet carved from the cover by topoSet + createPatch
n = lambda length: max(1, round(length / dx))
nx, ny, nz = n(X1), n(Y1), n(H)
w("system/blockMeshDict", f"""convertToMeters 1;
vertices ((0 0 0) ({X1} 0 0) ({X1} {Y1} 0) (0 {Y1} 0) (0 0 {H}) ({X1} 0 {H}) ({X1} {Y1} {H}) (0 {Y1} {H}));
blocks (hex (0 1 2 3 4 5 6 7) ({nx} {ny} {nz}) simpleGrading (1 1 1));
boundary (
  symX0 {{ type symmetry; faces ((0 4 7 3)); }}
  symX1 {{ type symmetry; faces ((1 2 6 5)); }}
  symY0 {{ type symmetry; faces ((0 1 5 4)); }}
  symY1 {{ type symmetry; faces ((3 7 6 2)); }}
  cover {{ type wall; faces ((4 5 6 7)); }}
  baseArr {{ type wall; faces ((0 3 2 1)); }}
);
mergePatchPairs ();
""")

# ---------------- pins as one closed STL (circles, 240 facets), extending beyond z = 0 .. H
N, tri = 240, []
for (x, y) in pins:
    ring = [(x + d / 2 * math.cos(2 * math.pi * j / N), y + d / 2 * math.sin(2 * math.pi * j / N)) for j in range(N)]
    z0, z1 = -1e-3, H + 1e-3
    for j in range(N):
        (x1, y1), (x2, y2) = ring[j], ring[(j + 1) % N]
        tri += [((x1, y1, z0), (x2, y2, z0), (x2, y2, z1)), ((x1, y1, z0), (x2, y2, z1), (x1, y1, z1)),
                ((x, y, z0), (x2, y2, z0), (x1, y1, z0)), ((x, y, z1), (x1, y1, z1), (x2, y2, z1))]
os.makedirs(os.path.join(case, "constant", "triSurface"), exist_ok=True)
with open(os.path.join(case, "constant", "triSurface", "pins.stl"), "w") as f:
    f.write("solid pins\n")
    for t in tri:
        f.write("facet normal 0 0 0\n outer loop\n" + "".join(f"  vertex {q[0]:.9g} {q[1]:.9g} {q[2]:.9g}\n" for q in t) + " endloop\nendfacet\n")
    f.write("endsolid pins\n")

w("system/snappyHexMeshDict", f"""castellatedMesh true; snap true; addLayers false;
geometry {{
  pins.stl {{ type triSurfaceMesh; name pins; }}
  nearBase {{ type searchableBox; min (-1 -1 -1); max (1 1 {0.25e-3:.9g}); }}
}}
castellatedMeshControls {{
  maxLocalCells 8000000; maxGlobalCells 30000000; minRefinementCells 0; maxLoadUnbalance 0.10;
  nCellsBetweenLevels 3; features ();
  refinementSurfaces {{ pins {{ level (1 1); faceZone pins; cellZone pins; cellZoneInside inside; }} }}
  resolveFeatureAngle 30;
  refinementRegions {{ nearBase {{ mode inside; levels ((1e15 1)); }} }}
  locationInMesh ({0.31e-3:.9g} {0.43e-3:.9g} {H / 2 + 0.017e-3:.9g});
  allowFreeStandingZoneFaces true;
}}
snapControls {{ nSmoothPatch 3; tolerance 2.0; nSolveIter 60; nRelaxIter 5; nFeatureSnapIter 10;
  implicitFeatureSnap true; explicitFeatureSnap false; multiRegionFeatureSnap false; }}
addLayersControls {{ relativeSizes true; layers {{ }} expansionRatio 1.3; finalLayerThickness 0.4; minThickness 0.05;
  nGrow 0; featureAngle 180; nRelaxIter 5; nSmoothSurfaceNormals 1; nSmoothNormals 3; nSmoothThickness 10;
  maxFaceThicknessRatio 0.5; maxThicknessToMedialRatio 0.3; minMedialAxisAngle 90; nBufferCellsNoExtrude 0; nLayerIter 50; }}
meshQualityControls {{ #includeEtc "caseDicts/meshQualityDict"
  nSmoothScale 4; errorReduction 0.75; relaxed {{ maxNonOrtho 75; }} }}
mergeTolerance 1e-6;
""")
eps = 0.25 * dx
w("system/topoSetDict", f"""actions (
  {{ name fluidCells; type cellSet; action new; source zoneToCell; zones (pins); }}
  {{ name fluidCells; type cellSet; action invert; }}
  {{ name fluid; type cellZoneSet; action new; source setToCellZone; set fluidCells; }}
  {{ name inletFaces; type faceSet; action new; source patchToFace; patch cover; }}
  {{ name inletFaces; type faceSet; action subset; source cylinderToFace; p1 (0 0 {H - eps:.9g}); p2 (0 0 {H + eps:.9g}); radius {DJ / 2:.9g}; }}
  {{ name outletFaces; type faceSet; action new; source patchToFace; patch cover; }}
  {{ name outletFaces; type faceSet; action subset; source boxToFace; boxes (({X1 - 0.5e-3:.9g} -1 {H - eps:.9g}) (1 1 {H + eps:.9g})); }}
);
""")
w("system/createPatchDict", """pointSync false;
patches (
  { name inlet; patchInfo { type patch; } constructFrom set; set inletFaces; }
  { name outlet; patchInfo { type patch; } constructFrom set; set outletFaces; }
);
""")
w("system/decomposeParDict", "numberOfSubdomains 16; method scotch;\n")
for r in ("fluid", "pins"):
    w(f"system/{r}/decomposeParDict", "numberOfSubdomains 16; method scotch;\n")
w("system/fvSchemes", "ddtSchemes { default steadyState; } gradSchemes { default Gauss linear; } divSchemes { default none; }\n"
  "laplacianSchemes { default Gauss linear corrected; } interpolationSchemes { default linear; } snGradSchemes { default corrected; }\n")
w("system/fvSolution", "solvers { }\n")                     # top-level dummies needed by the meshing utilities
w("constant/regionProperties", "regions ( fluid (fluid) solid (pins) );\n")

# ---------------- fluid region
w("constant/fluid/thermophysicalProperties", f"""thermoType {{ type heRhoThermo; mixture pureMixture; transport const; thermo hConst;
  equationOfState rhoConst; specie specie; energy sensibleEnthalpy; }}
mixture {{ specie {{ molWeight 200; }} equationOfState {{ rho {p['rho']:.6g}; }}
  thermodynamics {{ Cp {p['cp']:.6g}; Hf 0; }} transport {{ mu {mu:.6g}; Pr {Pr:.6g}; }} }}
""")
w("constant/fluid/g", "dimensions [0 1 -2 0 0 0 0]; value (0 0 0);\n", cls="uniformDimensionedVectorField")
w("constant/g", "dimensions [0 1 -2 0 0 0 0]; value (0 0 0);\n", cls="uniformDimensionedVectorField")
for f in ("momentumTransport", "turbulenceProperties"):
    w(f"constant/fluid/{f}", "simulationType laminar;\n")
w("constant/pins/thermophysicalProperties", f"""thermoType {{ type heSolidThermo; mixture pureMixture; transport constIso; thermo hConst;
  equationOfState rhoConst; specie specie; energy sensibleEnthalpy; }}
mixture {{ specie {{ molWeight 63.5; }} transport {{ kappa {K_CU}; }} thermodynamics {{ Hf 0; Cp 385; }}
  equationOfState {{ rho 8960; }} }}
""")

BC = '#includeEtc "caseDicts/setConstraintTypes"'
w("0.orig/fluid/U", f"""dimensions [0 1 -1 0 0 0 0]; internalField uniform (0 0 0);
boundaryField {{ ".*" {{ type noSlip; }} {BC}
  inlet {{ type fixedValue; value uniform (0 0 {-V:.6g}); }}
  outlet {{ type inletOutlet; inletValue uniform (0 0 0); value uniform (0 0 0); }} }}
""", cls="volVectorField")
w("0.orig/fluid/p_rgh", f"""dimensions [1 -1 -2 0 0 0 0]; internalField uniform 1e5;
boundaryField {{ ".*" {{ type fixedFluxPressure; value uniform 1e5; }} {BC}
  outlet {{ type fixedValue; value uniform 1e5; }} }}
""", cls="volScalarField")
w("0.orig/fluid/p", f"""dimensions [1 -1 -2 0 0 0 0]; internalField uniform 1e5;
boundaryField {{ ".*" {{ type calculated; value uniform 1e5; }} {BC} }}
""", cls="volScalarField")
w("0.orig/fluid/T", f"""dimensions [0 0 0 1 0 0 0]; internalField uniform {T_IN};
boundaryField {{ ".*" {{ type zeroGradient; }} {BC}
  inlet {{ type fixedValue; value uniform {T_IN}; }}
  outlet {{ type inletOutlet; inletValue uniform {T_IN}; value uniform {T_IN}; }}
  baseArr {{ type fixedValue; value uniform {T_ROOT}; }}
  fluid_to_pins {{ type compressible::turbulentTemperatureCoupledBaffleMixed; Tnbr T; kappaMethod fluidThermo; value uniform {T_IN}; }} }}
""", cls="volScalarField")
w("0.orig/pins/T", f"""dimensions [0 0 0 1 0 0 0]; internalField uniform {T_ROOT};
boundaryField {{ ".*" {{ type zeroGradient; }} {BC}
  baseArr {{ type fixedValue; value uniform {T_ROOT}; }}
  pins_to_fluid {{ type compressible::turbulentTemperatureCoupledBaffleMixed; Tnbr T; kappaMethod solidThermo; value uniform {T_ROOT}; }} }}
""", cls="volScalarField")
w("0.orig/pins/p", f"""dimensions [1 -1 -2 0 0 0 0]; internalField uniform 1e5;
boundaryField {{ ".*" {{ type calculated; value uniform 1e5; }} {BC} }}
""", cls="volScalarField")

w("system/fluid/fvSchemes", """ddtSchemes { default steadyState; }
gradSchemes { default Gauss linear; grad(U) cellLimited Gauss linear 1; grad(h) cellLimited Gauss linear 1; }
divSchemes { default none; div(phi,U) bounded Gauss linearUpwind grad(U); div(phi,h) bounded Gauss linearUpwind grad(h);
  div(phi,K) bounded Gauss upwind; div(((rho*nuEff)*dev2(T(grad(U))))) Gauss linear; }
laplacianSchemes { default Gauss linear limited corrected 0.5; }
interpolationSchemes { default linear; }
snGradSchemes { default limited corrected 0.5; }
""")
w("system/fluid/fvSolution", """solvers {
  rho { solver PCG; preconditioner DIC; tolerance 1e-8; relTol 0; }
  p_rgh { solver GAMG; smoother GaussSeidel; tolerance 1e-8; relTol 0.05; }
  U { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-10; relTol 0.05; }
  h { solver PBiCGStab; preconditioner DILU; tolerance 1e-12; relTol 0; maxIter 2000; }
}
SIMPLE { momentumPredictor yes; nNonOrthogonalCorrectors 1; }
relaxationFactors { fields { rho 1; p_rgh 0.7; } equations { U 0.7; h 1; } }
""")
w("system/pins/fvSchemes", """ddtSchemes { default steadyState; }
gradSchemes { default Gauss linear; }
divSchemes { default none; }
laplacianSchemes { default Gauss linear limited corrected 0.5; }
interpolationSchemes { default linear; }
snGradSchemes { default limited corrected 0.5; }
""")
w("system/pins/fvSolution", """solvers { h { solver PCG; preconditioner DIC; tolerance 1e-12; relTol 0; maxIter 5000; } }
SIMPLE { nNonOrthogonalCorrectors 1; }
relaxationFactors { equations { h 1; } }
""")   # full solid solve each step: diffusion up 6 mm pins
fo = lambda name, body: f"  {name} {{ {body} writeControl timeStep; writeInterval 50; log true; }}\n"
w("system/controlDict", "application chtMultiRegionSimpleFoam; startFrom latestTime; startTime 0; stopAt endTime; endTime 3000;\n"
  "deltaT 1; writeControl timeStep; writeInterval 500; purgeWrite 1; writeFormat binary; writePrecision 8; timeFormat general;\n"
  "runTimeModifiable true;\nfunctions {\n"
  + fo("outletFlux", "type surfaceFieldValue; libs (fieldFunctionObjects); region fluid; regionType patch; name outlet; operation weightedSum; weightField phi; fields (T); writeFields false;")
  + fo("outletPhi", "type surfaceFieldValue; libs (fieldFunctionObjects); region fluid; regionType patch; name outlet; operation sum; fields (phi); writeFields false;")
  + fo("inletP", "type surfaceFieldValue; libs (fieldFunctionObjects); region fluid; regionType patch; name inlet; operation areaAverage; fields (p); writeFields false;")
  + fo("wetArea", "type surfaceFieldValue; libs (fieldFunctionObjects); region fluid; regionType patch; names (baseArr fluid_to_pins); operation areaIntegrate; fields (T); writeFields false;")
  + "  wallQ { type wallHeatFlux; libs (fieldFunctionObjects); region fluid; patches (baseArr fluid_to_pins); writeControl writeTime; log true; }\n"
  + "}\n")
json.dump(dict(d=d, ST=ST, SL=SL, H=H, DJ=DJ, R0=R0, X1=X1, Y1=Y1, A_base=X1 * Y1, Q4=Q4, V=V, fluid=FLUID, rho=p["rho"], cp=p["cp"], k=k, mu=mu, Pr=Pr,
               T_in=T_IN, T_root=T_ROOT, k_cu=K_CU, dx=dx, npins=len(pins)), open(os.path.join(case, "case_meta.json"), "w"), indent=1)
open(os.path.join(case, "Allrun"), "w").write("""#!/bin/bash
source /usr/lib/openfoam/openfoam2406/etc/bashrc
cd "$(dirname "$0")"
set -e
blockMesh > log.blockMesh 2>&1
snappyHexMesh -overwrite > log.snappyHexMesh 2>&1
topoSet > log.topoSet 2>&1
createPatch -overwrite > log.createPatch 2>&1
splitMeshRegions -cellZonesOnly -overwrite > log.splitMeshRegions 2>&1
rm -rf 0 && cp -r 0.orig 0
checkMesh -region fluid > log.checkMesh.fluid 2>&1 || true
checkMesh -region pins > log.checkMesh.pins 2>&1 || true
decomposePar -allRegions -force > log.decomposePar 2>&1
for p in processor*; do cp constant/g $p/constant/; done
mpirun -np 16 --use-hwthread-cpus chtMultiRegionSimpleFoam -parallel > log.cht_real 2>&1
echo DONE_REAL
""")
os.chmod(os.path.join(case, "Allrun"), 0o755)
open(os.path.join(case, "run_podman.sh"), "w").write("""#!/bin/bash
CASE="$(cd "$(dirname "$0")" && pwd)"
podman run --rm --userns=keep-id --ipc=host -v "$CASE":"$CASE" docker.io/opencfd/openfoam-default:2406 bash "$CASE/Allrun" "$@"
""")
os.chmod(os.path.join(case, "run_podman.sh"), 0o755)
print(f"case written: {case}; {FLUID}, pins {len(pins)} (incl. cut ones), v_jet {V:.3f} m/s, Re_jet {p['rho'] * V * DJ / mu:.0f}, "
      f"Pr {Pr:.1f}, base cells {nx} x {ny} x {nz} = {nx * ny * nz / 1e6:.2f} M")
