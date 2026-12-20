"""Conjugate (fluid + copper pin) check of design A's fin efficiency, OpenFOAM v2406 chtMultiRegionSimpleFoam.

Same strip as cfd/A_pinbank_m0 (one S_T period, 10 rows, H_f = 6 mm, symmetry sides, 0.09 mm base cells, level-1
refinement at the pins), but the pins are a solid Cu region (k = 383.5 W/mK) instead of isothermal walls.
Boundary conditions match the 1-D fin model: pin roots and the exposed base under the array at T_root = T_in + 40 K,
pin tips adiabatic (they touch the adiabatic cover), constant AC-110 properties at 65 C, laminar, g = 0.
Run twice on the same mesh: real Cu, then kappa x 1e4 (isothermal pins). The heat-flow ratio is the CFD overall
surface efficiency, compared with eta_o of the 1-D fin model (calc/phase1/inverter_deprecated/cht_check.py). No prism layers (snappy cannot add
them on a fluid-solid faceZone here), so absolute h is checked against the layered isothermal run separately.

Usage: .venv/bin/python tools/phase1/inverter_deprecated/cfd_case_A_cht.py <case_dir>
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

dx = 0.09e-3
d, ST, SL, H = 0.75e-3, 1.75e-3, 1.75e-3 * math.sqrt(3) / 2, 6e-3
NROW, LUP, LDN = 10, 2e-3, 4e-3
V = (10 / 3 / 60000) / (H * 34e-3)
p = fluids.ac110(65.0)
LARR, L = NROW * SL, LUP + NROW * SL + LDN
T_IN, T_ROOT, K_CU = 338.15, 378.15, 383.5
mu, k = p["nu"] * p["rho"], p["k"]
Pr = mu * p["cp"] / k
pins = [(LUP + (i + 0.5) * SL, y) for i in range(NROW) for y in ((0.0, ST) if i % 2 == 0 else (ST / 2,))]
HDR = "FoamFile {{ version 2.0; format ascii; class {cls}; object {obj}; }}\n"


def w(rel, body, cls="dictionary"):
    path = os.path.join(case, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(HDR.format(cls=cls, obj=os.path.basename(rel)) + body)


# ---------------- background mesh (identical to cfd_case_A.py)
n = lambda length: max(1, round(length / dx))
ny, nz, nx = n(ST), n(H), (n(LUP), n(LARR), n(LDN))
xs = (0, LUP, LUP + LARR, L)
verts = [(x, y, z) for x in xs for (y, z) in ((0, 0), (ST, 0), (ST, H), (0, H))]
vid = lambda i, c: 4 * i + c
blocks = [f"hex ({' '.join(map(str, [vid(b, 0), vid(b + 1, 0), vid(b + 1, 1), vid(b, 1), vid(b, 3), vid(b + 1, 3), vid(b + 1, 2), vid(b, 2)]))})"
          f" ({nx[b]} {ny} {nz}) simpleGrading (1 1 1)" for b in range(3)]


def face(b, which):
    a0, a1 = b, b + 1
    return {"xmin": f"({vid(a0, 0)} {vid(a0, 3)} {vid(a0, 2)} {vid(a0, 1)})", "xmax": f"({vid(a1, 0)} {vid(a1, 1)} {vid(a1, 2)} {vid(a1, 3)})",
            "ymin": f"({vid(a0, 0)} {vid(a1, 0)} {vid(a1, 3)} {vid(a0, 3)})", "ymax": f"({vid(a0, 1)} {vid(a0, 2)} {vid(a1, 2)} {vid(a1, 1)})",
            "zmin": f"({vid(a0, 0)} {vid(a0, 1)} {vid(a1, 1)} {vid(a1, 0)})", "zmax": f"({vid(a0, 3)} {vid(a1, 3)} {vid(a1, 2)} {vid(a0, 2)})"}[which]


w("system/blockMeshDict", f"""convertToMeters 1;
vertices ({' '.join(f'({a:.9g} {b:.9g} {c:.9g})' for a, b, c in verts)});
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
  nearBase {{ type searchableBox; min ({LUP - 0.5e-3:.9g} -1 -1); max ({LUP + LARR + 0.5e-3:.9g} 1 {0.25e-3:.9g}); }}
}}
castellatedMeshControls {{
  maxLocalCells 8000000; maxGlobalCells 30000000; minRefinementCells 0; maxLoadUnbalance 0.10;
  nCellsBetweenLevels 3; features ();
  refinementSurfaces {{ pins {{ level (1 1); faceZone pins; cellZone pins; cellZoneInside inside; }} }}
  resolveFeatureAngle 30;
  refinementRegions {{ nearBase {{ mode inside; levels ((1e15 1)); }} }}
  locationInMesh ({LUP / 2:.9g} {ST * 0.37:.9g} {H / 2:.9g});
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
w("system/topoSetDict", """actions (
  { name fluidCells; type cellSet; action new; source zoneToCell; zones (pins); }
  { name fluidCells; type cellSet; action invert; }
  { name fluid; type cellZoneSet; action new; source setToCellZone; set fluidCells; }
);
""")
w("system/decomposeParDict", "numberOfSubdomains 16; method simple; coeffs { n (16 1 1); }\n")
for r in ("fluid", "pins"):
    w(f"system/{r}/decomposeParDict", "numberOfSubdomains 16; method simple; coeffs { n (16 1 1); }\n")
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
w("0.orig/fluid/U", f"""dimensions [0 1 -1 0 0 0 0]; internalField uniform ({V:.6g} 0 0);
boundaryField {{ ".*" {{ type noSlip; }} {BC}
  inlet {{ type fixedValue; value uniform ({V:.6g} 0 0); }}
  outlet {{ type inletOutlet; inletValue uniform (0 0 0); value uniform ({V:.6g} 0 0); }} }}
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
json.dump(dict(d=d, ST=ST, SL=SL, H=H, NROW=NROW, LARR=LARR, V=V, rho=p["rho"], cp=p["cp"], k=k, mu=mu, Pr=Pr,
               T_in=T_IN, T_root=T_ROOT, k_cu=K_CU, dx=dx, npins=len(pins)), open(os.path.join(case, "case_meta.json"), "w"), indent=1)
open(os.path.join(case, "Allrun"), "w").write("""#!/bin/bash
source /usr/lib/openfoam/openfoam2406/etc/bashrc
cd "$(dirname "$0")"
set -e
blockMesh > log.blockMesh 2>&1
snappyHexMesh -overwrite > log.snappyHexMesh 2>&1
topoSet > log.topoSet 2>&1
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
print(f"case written: {case}; pins {len(pins)}, Pr {Pr:.1f}, base cells {sum(nx)} x {ny} x {nz}")
