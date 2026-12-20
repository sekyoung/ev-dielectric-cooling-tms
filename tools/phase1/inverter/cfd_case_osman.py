"""Osman et al. 2024 jet-on-elliptic-pin test cell (HSUT) in our OpenFOAM v2406 conjugate set-up: run 2 of the
reproduction plan (report/phase1/inverter/appendix_cfd_notes.typ, 2026-11-19).

Geometry (refs/Osman_2024_JEP_..., refs/Osman_2021_GaTech-MS-thesis_...):
  HSUT 7.25 x 16.4 mm (thesis Fig. 63: 7.25 mm wide; base area 119 mm2, thesis Table 14 -> 16.4 mm long), Cu.
  Elliptic pins D_h 1 mm, a/b 3 (2.13 x 0.71 mm, calc/model.ellip_pin), H_f 4 mm, no tip gap, S_L 1.58, S_D 2.17 mm
  (JEP Table 3 case b). Layout (inferred, checked against the wetted area 511.4 mm2 of thesis Table 14): rows at
  x = k S_L, k = -4..4, centred on the jet; even rows y = 0, +-2.975 mm, odd rows y = +-1.487 mm (offset sqrt(S_D^2-S_L^2)).
  Cu base 0.8 mm (JEP Fig. 8b). One 2.38 mm round jet centred over the heater; two 1 mm outlet slots in the cover at the
  two ends (thesis Fig. 63b). Heat: uniform flux q'' on the 5 x 5 mm area under the base (block and solder not modelled).
Fluid: 50/50 WEG at 65 C, JEP Table 1 (rho 1048, k 0.42, cp 3519, mu 1.2e-3); Cu k 383.5.
Domain: quarter (symmetry x = 0, y = 0): x 0..8.2 mm (flow to the slot), y 0..3.625 mm, z -0.8 (heater side)..4 mm (cover).
Inlet: uniform velocity on the fluid faces of the cover inside r = 1.19 mm (the central pin's top stays solid).
Data reduction (calc/phase1/inverter/cfd_repro_post.py): R''_b-f = (T_heater,avg - T_in) / q'' (JEP Eq. 2 with T_s = HSUT base under the
heater), dp = p_inlet,avg - p_outlet (static, inlet plane to slot exit; compare with thesis Fig. 78 'inlet/P port').
Usage: .venv/bin/python tools/phase1/inverter/cfd_case_osman.py <case_dir> <flow_cm3s: 6.17|9.25|13.8> [sst|laminar|keps] [dx_mm=0.1] [inlet turbulence intensity=0.05]
       (11-19 trial T13: 0.15 for the turbulence the jet hole generates upstream of our inlet)
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import math
import os
import sys

case = sys.argv[1]
from cfdpaths import guard_case; guard_case(case)  # committed set-up is what ran: CFD_OVERWRITE=1 to replace
FLOW = float(sys.argv[2]) * 1e-6                     # unit-cell volumetric flow, JEP Sec. 4.2 (6.17/9.25/13.8 cm3/s)
TURB = (sys.argv[3] if len(sys.argv) > 3 else "sst").lower()
dx = float(sys.argv[4]) * 1e-3 if len(sys.argv) > 4 else 0.1e-3
TI = float(sys.argv[5]) if len(sys.argv) > 5 else 0.05
assert TURB in ("sst", "laminar", "keps")       # keps: standard k-epsilon + wall functions (11-20 trial T26)
RAS = TURB != "laminar"
W2 = "omega" if TURB == "sst" else "epsilon"
sys.path.insert(0, os.path.join(projpaths.ROOT, "calc"))
from model import ellip_pin  # noqa: E402

RHO, K, CP, MU = 1048.0, 0.42, 3519.0, 1.2e-3     # JEP Table 1, WEG 50/50
K_CU, Q2, T_IN = 383.5, 250e4, 338.15              # Cu (JEP Table 1), 250 W/cm2 (JEP Fig. 17 top value), 65 C
PIN = ellip_pin(1e-3, 3.0)
A_, B_ = PIN["a"], PIN["b"]
SL, SD, H, TB = 1.58e-3, 2.17e-3, 4e-3, 0.8e-3
OFF = math.sqrt(SD ** 2 - SL ** 2)
X1, Y1, DJ, SLOT, HEAT = 8.2e-3, 7.25e-3 / 2, 2.38e-3, 1e-3, 2.5e-3
V = (FLOW / 4) / (math.pi * DJ ** 2 / 16)
Pr = MU * CP / K
pins = [(k * SL, y) for k in range(0, 5) for y in ((0.0, 2 * OFF) if k % 2 == 0 else (OFF,))]
HDR = "FoamFile {{ version 2.0; format ascii; class {cls}; object {obj}; }}\n"
BC = '#includeEtc "caseDicts/setConstraintTypes"'


def w(rel, body, cls="dictionary"):
    path = os.path.join(case, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(HDR.format(cls=cls, obj=os.path.basename(rel)) + body)


# ---------------- background mesh; z = 0 (base/fluid interface) falls on a cell face
n = lambda length: max(1, round(length / dx))
nx, ny, nz = n(X1), n(Y1), n(TB + H)
w("system/blockMeshDict", f"""convertToMeters 1;
vertices ((0 0 {-TB}) ({X1} 0 {-TB}) ({X1} {Y1} {-TB}) (0 {Y1} {-TB}) (0 0 {H}) ({X1} 0 {H}) ({X1} {Y1} {H}) (0 {Y1} {H}));
blocks (hex (0 1 2 3 4 5 6 7) ({nx} {ny} {nz}) simpleGrading (1 1 1));
boundary (
  symX0 {{ type symmetry; faces ((0 4 7 3)); }}
  symY0 {{ type symmetry; faces ((0 1 5 4)); }}
  endX {{ type wall; faces ((1 2 6 5)); }}
  sideY {{ type wall; faces ((3 7 6 2)); }}
  cover {{ type wall; faces ((4 5 6 7)); }}
  bottom {{ type wall; faces ((0 3 2 1)); }}
);
mergePatchPairs ();
""")
assert abs((TB + H) / nz * round(TB / ((TB + H) / nz)) - TB) < 1e-9, "z = 0 must be a cell face: choose dx dividing 0.8 mm"

# ---------------- elliptic pins as one closed STL (240 facets each), extending past the domain in z
N, tri = 240, []
for (x, y) in pins:
    ring = [(x + A_ * math.cos(2 * math.pi * j / N), y + B_ * math.sin(2 * math.pi * j / N)) for j in range(N)]
    z0, z1 = -TB - 1e-3, H + 1e-3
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

LOC = (0.79e-3 + 0.013e-3, 1.0e-3 + 0.011e-3, H / 2 + 0.017e-3)    # fluid point between rows 0 and 1
w("system/snappyHexMeshDict", f"""castellatedMesh true; snap true; addLayers false;
geometry {{
  pins.stl {{ type triSurfaceMesh; name pins; }}
  nearBase {{ type searchableBox; min (-1 -1 {-0.2e-3:.9g}); max (1 1 {0.3e-3:.9g}); }}
  nearJet {{ type searchableBox; min (-1 -1 {H - 0.6e-3:.9g}); max ({2.0e-3:.9g} {2.0e-3:.9g} 1); }}
}}
castellatedMeshControls {{
  maxLocalCells 8000000; maxGlobalCells 30000000; minRefinementCells 0; maxLoadUnbalance 0.10;
  nCellsBetweenLevels 3; features ();
  refinementSurfaces {{ pins {{ level (1 1); faceZone pins; cellZone pins; cellZoneInside inside; }} }}
  resolveFeatureAngle 30;
  refinementRegions {{ nearBase {{ mode inside; levels ((1e15 1)); }} nearJet {{ mode inside; levels ((1e15 1)); }} }}
  locationInMesh ({LOC[0]:.9g} {LOC[1]:.9g} {LOC[2]:.9g});
  allowFreeStandingZoneFaces true;
}}
snapControls {{ nSmoothPatch 3; tolerance 2.0; nSolveIter 60; nRelaxIter 5; nFeatureSnapIter 10;
  implicitFeatureSnap true; explicitFeatureSnap false; multiRegionFeatureSnap false; }}
addLayersControls {{ relativeSizes true; layers {{ }} expansionRatio 1.3; finalLayerThickness 0.4; minThickness 0.05;
  nGrow 0; featureAngle 180; nRelaxIter 5; nSmoothSurfaceNormals 1; nSmoothNormals 3; nSmoothThickness 10;
  maxFaceThicknessRatio 0.5; maxThicknessToMedialRatio 0.3; minMedialAxisAngle 90; nBufferCellsNoExtrude 0; nLayerIter 50; }}
meshQualityControls {{ #includeEtc "caseDicts/meshQualityDict"
  minVol {1e-3 * (dx / 2) ** 3:.6g}; nSmoothScale 4; errorReduction 0.75; relaxed {{ maxNonOrtho 75; }} }}
mergeTolerance 1e-6;
""")
eps = 0.25 * dx / 2
w("system/topoSetDict", f"""actions (
  {{ name solidCells; type cellSet; action new; source zoneToCell; zones (pins); }}
  {{ name solidCells; type cellSet; action add; source boxToCell; boxes ((-1 -1 -1) (1 1 0)); }}
  {{ name solid; type cellZoneSet; action new; source setToCellZone; set solidCells; }}
  {{ name pins; type cellZoneSet; action remove; }}
  {{ name fluidCells; type cellSet; action new; source cellToCell; set solidCells; }}
  {{ name fluidCells; type cellSet; action invert; }}
  {{ name fluid; type cellZoneSet; action new; source setToCellZone; set fluidCells; }}
  {{ name inletFaces; type faceSet; action new; source patchToFace; patch cover; }}
  {{ name inletFaces; type faceSet; action subset; source cylinderToFace; p1 (0 0 {H - eps:.9g}); p2 (0 0 {H + eps:.9g}); radius {DJ / 2:.9g}; }}
  {{ name inletFaces; type faceSet; action delete; source cellToFace; set solidCells; option all; }}
  {{ name outletFaces; type faceSet; action new; source patchToFace; patch cover; }}
  {{ name outletFaces; type faceSet; action subset; source boxToFace; boxes (({X1 - SLOT:.9g} -1 {H - eps:.9g}) (1 1 {H + eps:.9g})); }}
  {{ name outletFaces; type faceSet; action delete; source cellToFace; set solidCells; option all; }}
  {{ name heaterFaces; type faceSet; action new; source patchToFace; patch bottom; }}
  {{ name heaterFaces; type faceSet; action subset; source boxToFace; boxes ((-1 -1 {-TB - eps:.9g}) ({HEAT:.9g} {HEAT:.9g} {-TB + eps:.9g})); }}
);
""")
w("system/createPatchDict", """pointSync false;
patches (
  { name inlet; patchInfo { type patch; } constructFrom set; set inletFaces; }
  { name outlet; patchInfo { type patch; } constructFrom set; set outletFaces; }
  { name heater; patchInfo { type wall; } constructFrom set; set heaterFaces; }
);
""")
for r in ("", "fluid/", "solid/"):
    w(f"system/{r}decomposeParDict", "numberOfSubdomains 16; method scotch;\n")
w("system/fvSchemes", "ddtSchemes { default steadyState; } gradSchemes { default Gauss linear; } divSchemes { default none; }\n"
  "laplacianSchemes { default Gauss linear corrected; } interpolationSchemes { default linear; } snGradSchemes { default corrected; }\n")
w("system/fvSolution", "solvers { }\n")
w("constant/regionProperties", "regions ( fluid (fluid) solid (solid) );\n")

# ---------------- fluid region
w("constant/fluid/thermophysicalProperties", f"""thermoType {{ type heRhoThermo; mixture pureMixture; transport const; thermo hConst;
  equationOfState rhoConst; specie specie; energy sensibleEnthalpy; }}
mixture {{ specie {{ molWeight 50; }} equationOfState {{ rho {RHO}; }}
  thermodynamics {{ Cp {CP}; Hf 0; }} transport {{ mu {MU}; Pr {Pr:.6g}; }} }}
""")
for g in ("constant/fluid/g", "constant/g"):
    w(g, "dimensions [0 1 -2 0 0 0 0]; value (0 0 0);\n", cls="uniformDimensionedVectorField")
turb = ("simulationType RAS;\nRAS { model %s; turbulence on; printCoeffs on; }\n" % ("kOmegaSST" if TURB == "sst" else "kEpsilon") if RAS
        else "simulationType laminar;\n")
for f in ("momentumTransport", "turbulenceProperties"):
    w(f"constant/fluid/{f}", turb)
w("constant/solid/thermophysicalProperties", f"""thermoType {{ type heSolidThermo; mixture pureMixture; transport constIso; thermo hConst;
  equationOfState rhoConst; specie specie; energy sensibleEnthalpy; }}
mixture {{ specie {{ molWeight 63.5; }} transport {{ kappa {K_CU}; }} thermodynamics {{ Hf 0; Cp 385; }}
  equationOfState {{ rho 8900; }} }}
""")

w("0.orig/fluid/U", f"""dimensions [0 1 -1 0 0 0 0]; internalField uniform (0 0 0);
boundaryField {{ ".*" {{ type noSlip; }} {BC}
  inlet {{ type flowRateInletVelocity; volumetricFlowRate constant {FLOW / 4:.6g}; extrapolateProfile false; value uniform (0 0 {-V:.6g}); }}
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
  fluid_to_solid {{ type compressible::turbulentTemperatureCoupledBaffleMixed; Tnbr T; kappaMethod fluidThermo; value uniform {T_IN}; }} }}
""", cls="volScalarField")
if RAS:
    kin = 1.5 * (TI * V) ** 2                           # inlet intensity TI (default 5 %)
    om = math.sqrt(kin) / (0.09 ** 0.25 * 0.07 * DJ)    # mixing length 0.07 D_j
    if TURB == "keps":
        om = 0.09 ** 0.75 * kin ** 1.5 / (0.07 * DJ)       # epsilon, same mixing length
    w("0.orig/fluid/k", f"""dimensions [0 2 -2 0 0 0 0]; internalField uniform {kin:.6g};
boundaryField {{ ".*" {{ type kqRWallFunction; value uniform {kin:.6g}; }} {BC}
  inlet {{ type fixedValue; value uniform {kin:.6g}; }}
  outlet {{ type inletOutlet; inletValue uniform {kin:.6g}; value uniform {kin:.6g}; }} }}
""", cls="volScalarField")
    w(f"0.orig/fluid/{W2}", f"""dimensions {"[0 0 -1 0 0 0 0]" if TURB == "sst" else "[0 2 -3 0 0 0 0]"}; internalField uniform {om:.6g};
boundaryField {{ ".*" {{ type {W2}WallFunction; value uniform {om:.6g}; }} {BC}
  inlet {{ type fixedValue; value uniform {om:.6g}; }}
  outlet {{ type inletOutlet; inletValue uniform {om:.6g}; value uniform {om:.6g}; }} }}
""", cls="volScalarField")
    w("0.orig/fluid/nut", f"""dimensions [0 2 -1 0 0 0 0]; internalField uniform 0;
boundaryField {{ ".*" {{ type {"nutLowReWallFunction" if TURB == "sst" else "nutkWallFunction"}; value uniform 0; }} {BC}
  inlet {{ type calculated; value uniform 0; }} outlet {{ type calculated; value uniform 0; }} }}
""", cls="volScalarField")
    w("0.orig/fluid/alphat", f"""dimensions [1 -1 -1 0 0 0 0]; internalField uniform 0;
boundaryField {{ ".*" {{ type compressible::alphatWallFunction; Prt 0.85; value uniform 0; }} {BC}
  inlet {{ type calculated; value uniform 0; }} outlet {{ type calculated; value uniform 0; }} }}
""", cls="volScalarField")
w("0.orig/solid/T", f"""dimensions [0 0 0 1 0 0 0]; internalField uniform {T_IN + 20};
boundaryField {{ ".*" {{ type zeroGradient; }} {BC}
  heater {{ type externalWallHeatFluxTemperature; mode flux; q uniform {Q2:.6g}; kappaMethod solidThermo; value uniform {T_IN + 20}; }}
  solid_to_fluid {{ type compressible::turbulentTemperatureCoupledBaffleMixed; Tnbr T; kappaMethod solidThermo; value uniform {T_IN + 20}; }} }}
""", cls="volScalarField")
w("0.orig/solid/p", f"""dimensions [1 -1 -2 0 0 0 0]; internalField uniform 1e5;
boundaryField {{ ".*" {{ type calculated; value uniform 1e5; }} {BC} }}
""", cls="volScalarField")

turbdiv = f"  div(phi,k) bounded Gauss limitedLinear 1; div(phi,{W2}) bounded Gauss limitedLinear 1;\n" if RAS else ""
w("system/fluid/fvSchemes", f"""ddtSchemes {{ default steadyState; }}
gradSchemes {{ default Gauss linear; grad(U) cellLimited Gauss linear 1; grad(h) cellLimited Gauss linear 1; }}
divSchemes {{ default none; div(phi,U) bounded Gauss linearUpwind grad(U); div(phi,h) bounded Gauss linearUpwind grad(h);
  div(phi,K) bounded Gauss upwind; div(((rho*nuEff)*dev2(T(grad(U))))) Gauss linear;
{turbdiv}}}
laplacianSchemes {{ default Gauss linear limited corrected 0.5; }}
interpolationSchemes {{ default linear; }}
snGradSchemes {{ default limited corrected 0.5; }}
wallDist {{ method meshWave; }}
""")
w("system/fluid/fvSolution", ("""solvers {
  rho { solver PCG; preconditioner DIC; tolerance 1e-8; relTol 0; }
  p_rgh { solver GAMG; smoother GaussSeidel; tolerance 1e-8; relTol 0.05; }
  "(U|k|omega)" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-10; relTol 0.05; }
  h { solver PBiCGStab; preconditioner DILU; tolerance 1e-12; relTol 0; maxIter 2000; }
}
SIMPLE { momentumPredictor yes; nNonOrthogonalCorrectors 1; }
relaxationFactors { fields { rho 1; p_rgh 0.7; } equations { U 0.7; h 1; k 0.7; omega 0.7; } }
""").replace("omega", W2))
w("system/solid/fvSchemes", """ddtSchemes { default steadyState; }
gradSchemes { default Gauss linear; }
divSchemes { default none; }
laplacianSchemes { default Gauss linear limited corrected 0.5; }
interpolationSchemes { default linear; }
snGradSchemes { default limited corrected 0.5; }
""")
w("system/solid/fvSolution", """solvers { h { solver PCG; preconditioner DIC; tolerance 1e-12; relTol 0; maxIter 5000; } }
SIMPLE { nNonOrthogonalCorrectors 1; }
relaxationFactors { equations { h 1; } }
""")
fo = lambda name, body: f"  {name} {{ {body} writeControl timeStep; writeInterval 50; log true; }}\n"
sfv = "type surfaceFieldValue; libs (fieldFunctionObjects); regionType patch; writeFields false;"
w("system/controlDict", "application chtMultiRegionSimpleFoam; startFrom latestTime; startTime 0; stopAt endTime; endTime 3000;\n"
  "deltaT 1; writeControl timeStep; writeInterval 500; purgeWrite 1; writeFormat binary; writePrecision 8; timeFormat general;\n"
  "runTimeModifiable true;\nfunctions {\n"
  + fo("outletFlux", f"{sfv} region fluid; name outlet; operation weightedSum; weightField phi; fields (T);")
  + fo("outletPhi", f"{sfv} region fluid; name outlet; operation sum; fields (phi);")
  + fo("inletP", f"{sfv} region fluid; name inlet; operation areaAverage; fields (p p_rgh);")
  + fo("outletP", f"{sfv} region fluid; name outlet; operation areaAverage; fields (p);")
  + fo("heaterT", f"{sfv} region solid; name heater; operation areaAverage; fields (T);")
  + fo("heaterA", f"{sfv} region solid; name heater; operation areaIntegrate; fields (T);")
  + "}\n")
json.dump(dict(paper="Osman 2024 HSUT case b", flow_cm3s=FLOW * 1e6, turb=TURB, TI=TI, a=A_, b=B_, SL=SL, SD=SD, H=H, t_base=TB,
               X1=X1, Y1=Y1, DJ=DJ, slot=SLOT, heater_quarter=HEAT, q=Q2, V_jet=V, Re_jet=RHO * V * DJ / MU,
               rho=RHO, k=K, cp=CP, mu=MU, Pr=Pr, T_in=T_IN, k_cu=K_CU, dx=dx, npins_quarter=len(pins)),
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
full =[(sx * x, sy * y) for (x, y) in pins for sx in ((1, -1) if x > 0 else (1,)) for sy in ((1, -1) if y > 0 else (1,))]
A_wet = (2 * X1) * (2 * Y1) - len(full) * PIN["Ac"] + len(full) * PIN["P"] * H
print(f"case written: {case}; {TURB}, flow {FLOW * 1e6:.2f} cm3/s, v_jet {V:.3f} m/s, Re_jet {RHO * V * DJ / MU:.0f}, "
      f"pins full cell {len(full)} -> wetted area {A_wet * 1e6:.1f} mm2 (thesis Table 14: 511.4), "
      f"background {nx} x {ny} x {nz} = {nx * ny * nz / 1e6:.2f} M")
