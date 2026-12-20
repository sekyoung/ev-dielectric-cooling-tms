"""Generate the OpenFOAM (v2406) liquid-side case for E3 (calc/phase1/inverter_deprecated/e3_e4_slots.py, D25) -- set up only.

Question it answers: the CHF of E3 is limited by the channel-flow zone around the die; the correlation margin is 1.04 if
the slot flow spreads over the whole 34 mm lane and 1.33 if it stays over the 5 mm die bands. The CFD gives the actual
flow through the die band at the die edges.

Domain: one die cell along the flow, x = 0..15 mm (slot column at x = 7 mm, outlet strips at x = 0 and 15 mm, as M2),
half the module width y = 17..34 mm (the module is symmetric about the middle die centre y = 17 mm), z = 0..H (pins
from base to cover). Pins d = 2 mm, S_T = 3 mm, S_L = 2.598 mm (M2), rows at x = 7 -/+ (2.5 + k S_L); no pins within
1.5 mm of the slot centre (impingement strip), pin edges >= 1 mm from the side wall (D9). Inlets: 1 mm slot segments on
the cover over the dies (x 6.5..7.5; y 17..19.5 and 22.04..27.04 in this half). Outlets: cover strips x < 0.5 and
x > 14.5 (half of each 1 mm outlet slot). x = 0, x = 15, y = 17: symmetry; y = 34: side wall.
Flow: Q/4 of 3.33 L/min/module through this half cell -> slot velocity 1.85 m/s. Liquid R-1336mzz(Z) at 33.8 C
(30 K subcooling at the DOE pressure), rho by CoolProp at p_sat(63.8 C), mu from phase15_r1336.transport_Z.
Steady, incompressible, isothermal, kOmegaSST (slot Re ~ 14,000), wall functions (nutUSpalding). Outputs: inlet/outlet
flux, mean inlet p, raw sampling planes x = 4.5 and 9.5 mm (die edges) and z = H/2, and (system/postFlux, run after the
solve) the volume flow through each die band and the full width at both die edges, for calc/phase1/inverter_deprecated/cfd_E3_post.py.
Usage: .venv/bin/python tools/phase1/inverter_deprecated/cfd_case_E3.py [H_mm=6] [dx_mm=0.15]   -> cfd/E3_liq_H<H>
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import math
import os
import sys

ROOT = projpaths.ROOT
import sys as _sys; _sys.path.insert(0, os.path.join(projpaths.ROOT, "calc")); from cfdpaths import cfd_case  # noqa: E402,E702  (cfd/<topic>/<case>, 11-25)
sys.path.insert(0, os.path.join(ROOT, "calc"))
import CoolProp.CoolProp as CP  # noqa: E402
import phase15_r1336 as R  # noqa: E402

H = float(sys.argv[1]) * 1e-3 if len(sys.argv) > 1 else 6e-3
dx = float(sys.argv[2]) * 1e-3 if len(sys.argv) > 2 else 0.15e-3
case = os.path.join(cfd_case(f"E3_liq_H{H * 1e3:.0f}"))
from cfdpaths import guard_case; guard_case(case)  # committed set-up is what ran: CFD_OVERWRITE=1 to replace
Z, TSAT, DT_SUB = "R1336mzz(Z)", 63.8, 30.0
T_in = TSAT - DT_SUB
p_sat = CP.PropsSI("P", "T", TSAT + 273.15, "Q", 0, Z)
rho = CP.PropsSI("D", "T", T_in + 273.15, "P", p_sat, Z)
mu = R.transport_Z(T_in)["mu_l"]
nu = mu / rho
Q_half = (10 / 3 / 60000) / 4
X0, X1, Y0, Y1 = 0.0, 15e-3, 17e-3, 34e-3
XS, W_SLOT = 7e-3, 1e-3
INLETS = [(Y0, 19.5e-3), (22.04e-3, 27.04e-3)]
A_in = sum((b - a) * W_SLOT for a, b in INLETS)
U_slot = Q_half / A_in
d, ST, SL = 2e-3, 3e-3, 3e-3 * math.sqrt(3) / 2

pins = []
for side in (-1, 1):
    k = 0
    while True:
        x = XS + side * (2.5e-3 + k * SL)
        if not (X0 + d / 2 <= x <= X1 - d / 2 - 0.5e-3 and x >= X0 + 0.5e-3 + d / 2):
            break
        off = 0.0 if k % 2 == 0 else ST / 2
        y = Y0 + off - ST                                   # pattern symmetric about y = 17 mm
        while y <= Y1:
            if y >= Y0 - d / 2 and y + d / 2 <= Y1 - 1e-3:  # >= 1 mm gap to the side wall
                pins.append((x, y))
            y += ST
        k += 1

HDR = "FoamFile {{ version 2.0; format ascii; class {cls}; object {obj}; }}\n"


def w(rel, body, cls="dictionary"):
    path = os.path.join(case, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(HDR.format(cls=cls, obj=os.path.basename(rel)) + body)


n = lambda length: max(1, round(length / dx))
nx, ny, nz = n(X1 - X0), n(Y1 - Y0), n(H)
w("system/blockMeshDict", f"""convertToMeters 1;
vertices (({X0} {Y0} 0) ({X1} {Y0} 0) ({X1} {Y1} 0) ({X0} {Y1} 0) ({X0} {Y0} {H}) ({X1} {Y0} {H}) ({X1} {Y1} {H}) ({X0} {Y1} {H}));
blocks (hex (0 1 2 3 4 5 6 7) ({nx} {ny} {nz}) simpleGrading (1 1 1));
boundary (
  symX0 {{ type symmetry; faces ((0 4 7 3)); }}
  symX1 {{ type symmetry; faces ((1 2 6 5)); }}
  symY {{ type symmetry; faces ((0 1 5 4)); }}
  sideWall {{ type wall; faces ((3 7 6 2)); }}
  cover {{ type wall; faces ((4 5 6 7)); }}
  base {{ type wall; faces ((0 3 2 1)); }}
);
""")
geo = "\n".join(f"  pin{i} {{ type searchableCylinder; point1 ({x:.9g} {y:.9g} {-1e-3}); point2 ({x:.9g} {y:.9g} {H + 1e-3:.9g}); "
                f"radius {d / 2:.9g}; }}" for i, (x, y) in enumerate(pins))
w("system/snappyHexMeshDict", f"""castellatedMesh true; snap true; addLayers false;
geometry {{
{geo}
  jetZone {{ type searchableBox; min ({XS - 1.5e-3:.9g} {Y0 - 1e-3} -1); max ({XS + 1.5e-3:.9g} {Y1 + 1e-3} 1); }}
}}
castellatedMeshControls {{
  maxLocalCells 8000000; maxGlobalCells 30000000; minRefinementCells 0; maxLoadUnbalance 0.10;
  nCellsBetweenLevels 3; features ();
  refinementSurfaces {{ "pin.*" {{ level (1 1); patchInfo {{ type wall; inGroups (pins); }} }} }}
  resolveFeatureAngle 30;
  refinementRegions {{ jetZone {{ mode inside; levels ((1e15 1)); }} }}
  locationInMesh ({XS + 0.0123e-3:.9g} {(INLETS[0][0] + INLETS[0][1]) / 2 + 0.0137e-3:.9g} {H / 2 + 0.0149e-3:.9g});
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
inbox = " ".join(f"({XS - W_SLOT / 2:.9g} {a:.9g} {H - eps:.9g}) ({XS + W_SLOT / 2:.9g} {b:.9g} {H + eps:.9g})" for a, b in INLETS)
w("system/topoSetDict", f"""actions (
  {{ name inletFaces; type faceSet; action new; source patchToFace; patch cover; }}
  {{ name inletFaces; type faceSet; action subset; source boxToFace; boxes ({inbox}); }}
  {{ name outletFaces; type faceSet; action new; source patchToFace; patch cover; }}
  {{ name outletFaces; type faceSet; action subset; source boxToFace;
     boxes (({X0 - 1e-3} {Y0 - 1e-3} {H - eps:.9g}) ({X0 + 0.5e-3:.9g} {Y1 + 1e-3} {H + eps:.9g})
            ({X1 - 0.5e-3:.9g} {Y0 - 1e-3} {H - eps:.9g}) ({X1 + 1e-3} {Y1 + 1e-3} {H + eps:.9g})); }}
);
""")
w("system/createPatchDict", """pointSync false;
patches (
  { name inlet; patchInfo { type patch; } constructFrom set; set inletFaces; }
  { name outlet; patchInfo { type patch; } constructFrom set; set outletFaces; }
);
""")
I, l_t = 0.05, 0.07 * 2 * W_SLOT
k_in = 1.5 * (I * U_slot) ** 2
w_in = math.sqrt(k_in) / (0.09 ** 0.25 * l_t)
walls = '"(cover|base|sideWall|pin.*)"'
w("0.orig/U", f"""dimensions [0 1 -1 0 0 0 0]; internalField uniform (0 0 0);
boundaryField {{ #includeEtc "caseDicts/setConstraintTypes"
  inlet {{ type fixedValue; value uniform (0 0 {-U_slot:.6g}); }}
  outlet {{ type inletOutlet; inletValue uniform (0 0 0); value uniform (0 0 0); }}
  {walls} {{ type noSlip; }} }}
""", cls="volVectorField")
w("0.orig/p", f"""dimensions [0 2 -2 0 0 0 0]; internalField uniform 0;
boundaryField {{ #includeEtc "caseDicts/setConstraintTypes"
  inlet {{ type zeroGradient; }} outlet {{ type fixedValue; value uniform 0; }} {walls} {{ type zeroGradient; }} }}
""", cls="volScalarField")
for f_, val, wall in (("k", k_in, f"type kqRWallFunction; value uniform {k_in:.6g};"),
                      ("omega", w_in, f"type omegaWallFunction; value uniform {w_in:.6g};")):
    dims = "[0 2 -2 0 0 0 0]" if f_ == "k" else "[0 0 -1 0 0 0 0]"
    w(f"0.orig/{f_}", f"""dimensions {dims}; internalField uniform {val:.6g};
boundaryField {{ #includeEtc "caseDicts/setConstraintTypes"
  inlet {{ type fixedValue; value uniform {val:.6g}; }}
  outlet {{ type inletOutlet; inletValue uniform {val:.6g}; value uniform {val:.6g}; }}
  {walls} {{ {wall} }} }}
""", cls="volScalarField")
w("0.orig/nut", f"""dimensions [0 2 -1 0 0 0 0]; internalField uniform 0;
boundaryField {{ #includeEtc "caseDicts/setConstraintTypes"
  inlet {{ type calculated; value uniform 0; }} outlet {{ type calculated; value uniform 0; }}
  {walls} {{ type nutUSpaldingWallFunction; value uniform 0; }} }}
""", cls="volScalarField")
w("constant/transportProperties", f"transportModel Newtonian; nu {nu:.6e};\n")
for f_ in ("momentumTransport", "turbulenceProperties"):
    w(f"constant/{f_}", "simulationType RAS;\nRAS { model kOmegaSST; turbulence on; printCoeffs on; }\n")
plane = lambda nm, pt, nrm: (f"    {nm} {{ type cuttingPlane; planeType pointAndNormal; "
                             f"pointAndNormalDict {{ point ({pt}); normal ({nrm}); }} interpolate false; }}\n")
w("system/controlDict", f"""application simpleFoam; startFrom latestTime; startTime 0; stopAt endTime; endTime 3000;
deltaT 1; writeControl timeStep; writeInterval 500; purgeWrite 1; writeFormat binary; writePrecision 8;
timeFormat general; runTimeModifiable true;
functions {{
  inletPhi {{ type surfaceFieldValue; libs (fieldFunctionObjects); regionType patch; name inlet; operation sum;
       fields (phi); writeFields false; log true; writeControl timeStep; writeInterval 50; }}
  outletPhi {{ type surfaceFieldValue; libs (fieldFunctionObjects); regionType patch; name outlet; operation sum;
       fields (phi); writeFields false; log true; writeControl timeStep; writeInterval 50; }}
  inletP {{ type surfaceFieldValue; libs (fieldFunctionObjects); regionType patch; name inlet; operation areaAverage;
       fields (p); writeFields false; log true; writeControl timeStep; writeInterval 50; }}
  planes {{ type surfaces; libs (sampling); surfaceFormat raw; fields (U); writeControl writeTime;
    surfaces {{
{plane('xDieL', f'{4.5e-3} 0 0', '1 0 0')}{plane('xDieR', f'{9.5e-3} 0 0', '1 0 0')}{plane('zMid', f'0 0 {H / 2:.9g}', '0 0 1')}    }} }}
  yPlus {{ type yPlus; libs (fieldFunctionObjects); writeControl writeTime; }}
}}
""")
bands = dict(mid=(Y0, 19.5e-3), out=(22.04e-3, 27.04e-3), full=(Y0, Y1))
flux = "".join(f"""  q{side}_{nm} {{ type surfaceFieldValue; libs (fieldFunctionObjects); regionType sampledSurface; name q{side}_{nm};
    sampledSurfaceDict {{ type cuttingPlane; planeType pointAndNormal;
      pointAndNormalDict {{ point ({xp} 0 0); normal (1 0 0); }} bounds ({xp - 1e-4} {y0} -1) ({xp + 1e-4} {y1} 1); interpolate false; }}
    operation areaNormalIntegrate; fields (U); writeFields false; log true; }}
""" for side, xp in (("L", 4.5e-3), ("R", 9.5e-3)) for nm, (y0, y1) in bands.items())
w("system/postFlux", "functions {\n" + flux + "}\n")     # run after the solve: postProcess -latestTime -dict system/postFlux -fields "(U)"
w("system/fvSchemes", """ddtSchemes { default steadyState; }
gradSchemes { default Gauss linear; grad(U) cellLimited Gauss linear 1; }
divSchemes { default none; div(phi,U) bounded Gauss linearUpwind grad(U); div(phi,k) bounded Gauss limitedLinear 1;
  div(phi,omega) bounded Gauss limitedLinear 1; div((nuEff*dev2(T(grad(U))))) Gauss linear; }
laplacianSchemes { default Gauss linear limited corrected 0.5; }
interpolationSchemes { default linear; }
snGradSchemes { default limited corrected 0.5; }
wallDist { method meshWave; }
""")
w("system/fvSolution", """solvers {
  p { solver GAMG; smoother GaussSeidel; tolerance 1e-8; relTol 0.05; }
  "(U|k|omega)" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-10; relTol 0.05; }
}
SIMPLE { nNonOrthogonalCorrectors 1; consistent yes; residualControl { p 1e-5; U 1e-6; "(k|omega)" 1e-6; } }
relaxationFactors { fields { p 0.7; } equations { U 0.7; k 0.6; omega 0.6; } }
""")
w("system/decomposeParDict", "numberOfSubdomains 16; method scotch;\n")
open(os.path.join(case, "Allrun"), "w").write("""#!/bin/bash
# mesh + solve inside the OpenFOAM v2406 container (see run_podman.sh). NP = MPI ranks (default 16; 6 on the local server).
source /usr/lib/openfoam/openfoam2406/etc/bashrc
cd "$(dirname "$0")"
set -e
NP=${NP:-16}
sed -i "s/numberOfSubdomains [0-9]*;/numberOfSubdomains $NP;/" system/decomposeParDict
blockMesh > log.blockMesh 2>&1
snappyHexMesh -overwrite > log.snappyHexMesh 2>&1
topoSet > log.topoSet 2>&1
createPatch -overwrite > log.createPatch 2>&1
rm -rf 0 && cp -r 0.orig 0
checkMesh > log.checkMesh 2>&1 || true
[ "$1" = "mesh" ] && { echo MESH_DONE; exit 0; }
decomposePar -force > log.decomposePar 2>&1
mpirun -np $NP --use-hwthread-cpus simpleFoam -parallel > log.simpleFoam 2>&1
reconstructPar -latestTime > log.reconstructPar 2>&1 || true
postProcess -latestTime -dict system/postFlux -fields "(U)" > log.postFlux 2>&1 || true
echo DONE
""")
open(os.path.join(case, "run_podman.sh"), "w").write("""#!/bin/bash
# usage: [NP=6] ./run_podman.sh [mesh]. The image entrypoint cd's to /home/openfoam, so Allrun is called by its path.
CASE="$(cd "$(dirname "$0")" && pwd)"
podman run --rm --userns=keep-id --ipc=host -e NP="${NP:-16}" -v "$CASE":"$CASE" \\
  docker.io/opencfd/openfoam-default:2406 bash "$CASE/Allrun" "$@"
""")
for s_ in ("Allrun", "run_podman.sh"):
    os.chmod(os.path.join(case, s_), 0o755)
meta = dict(H=H, dx=dx, T_in=T_in, rho=rho, mu=mu, nu=nu, Q_half=Q_half, A_in=A_in, U_slot=U_slot,
            Re_slot=U_slot * 2 * W_SLOT / nu, k_in=k_in, omega_in=w_in, npins=len(pins), pins=pins,
            die_band_y=(Y0, 19.5e-3, 22.04e-3, 27.04e-3), background_cells=nx * ny * nz)
json.dump(meta, open(os.path.join(case, "case_meta.json"), "w"), indent=1)
print(f"{case}: H {H * 1e3:.0f} mm, U_slot {U_slot:.3f} m/s (Re {meta['Re_slot']:.0f}), nu {nu:.3e}, rho {rho:.0f}, "
      f"pins {len(pins)} (rows at x = {sorted(set(round(p[0] * 1e3, 2) for p in pins))} mm), background {nx}x{ny}x{nz} = {nx * ny * nz}")
