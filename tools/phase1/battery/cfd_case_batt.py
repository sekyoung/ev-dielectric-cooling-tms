"""Conjugate CFD of one battery inter-cell gap with and without Zhao-type fins (Phase 2, PR2 note; 2026-11-16).

Question (PR2 slide 7): Zhao et al. 2026 (refs/Zhao_2026_ATE_...) report that asymmetric corrugated Al fins on prismatic cells
in forced transformer-oil immersion lower T_max by 5.7 % and the cell temperature spread by 33.8 % at Re ~ 280. Does that carry
over to our pack, where AC-110 creeps through the cell gaps at Re ~ 1?

Our gap (calc/phase1/total_design_deprecated/phase2_loop.py): 177 cells 173 x 125 x 45 mm, 178 parallel gaps, 10 L/min total; flow along x (125 mm), the
cell face spans 173 mm across the flow (z). Both faces of a gap are heated cell walls.
Domain: one gap, x = 0..125 mm (flow), y across the gap, z = one half fin pitch (2.5 mm) with symmetry planes at z = 0 and
2.5 mm (the fin pattern repeats every 5 mm; each symmetry plane cuts a fin mid-plane).
  y: can A (Al, 0.5 mm) | fluid gap g | can B (Al, 0.5 mm).  Uniform heat flux q'' on the outer face of each can.
Fins (Zhao Fig. 1 / Table 2): Al, 1 mm thick, 5 mm pitch, protruding L_f = 3 mm. Fins of face A sit at z = 2.0..2.5 (half fin),
fins of face B at z = 0..0.5, i.e. the two faces' fins interleave (Zhao's 4 mm lateral gap cannot hold 3 + 3 mm opposite fins).
  rect : straight edge at L_f.
  wavy : asymmetric corrugated edge, period 10 mm: +0.2 mm convex hump over the first half, 2.0 mm deep trough over the second
         half (Zhao: deepest trough 2 mm at 7.5 mm, small 0.2 mm convex part), sine-shaped halves (ASSUMED shape).
Cases: P2 plain 2 mm gap (our design; check against Nu = 7.54), P4 plain 4 mm, R4 rect fins 4 mm, W4 wavy fins 4 mm.
Flow per domain = (10 L/min / 178 gaps) x 2.5 mm / 173 mm, same in every case (flowRateInletVelocity).
Heat: 55 kW continuous, Q_batt 1.30 kW -> 7.35 W per cell -> q'' = 7.35 / (2 x 0.173 x 0.125) = 170 W/m2 per face.
Constant properties (AC-110 at 32 C, mean bulk), laminar, fins/cans Al k = 238 W/mK (Zhao Table 2).
Default g = 0 (forced convection only; linear problem, rises scale with q'', peak case x 3.3). Kinds ending in 'g' (P2g, W4g)
add buoyancy: cells standing upright, coolant flowing UP the 125 mm cell height (gravity along -x, ASSUMED orientation),
Boussinesq density (rho0 at 32 C, T0 32 C, beta = 6.7e-4 1/K from the TDS); Ri = Gr/Re^2 ~ 16 (2 mm) to 126 (4 mm).
Mesh: blockMesh box, dx 0.25 mm along the flow, 0.1 mm across; solids picked cell by cell (staircase, 0.1 mm across the edge).
P2v (validation): P2 with a 0.1 mm can of k = 1 W/mK, so the wall flux stays uniform (no axial spreading in the can) and the
outlet wall-to-bulk difference is the fully developed q''/h, to compare with Nu = 8.235 (parallel plates, uniform flux both walls).
Usage: .venv/bin/python tools/phase1/battery/cfd_case_batt.py <case_dir> <P2|P4|R4|W4|P2g|W4g|P2v> [dx_mm=0.25] [dyz_mm=0.1]
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import math
import os
import sys

case, KIND = sys.argv[1], sys.argv[2]
from cfdpaths import guard_case; guard_case(case)  # committed set-up is what ran: CFD_OVERWRITE=1 to replace
sys.path.insert(0, os.path.join(projpaths.ROOT, "calc"))
import fluids  # noqa: E402

mm = 1e-3
DX = float(sys.argv[3]) * mm if len(sys.argv) > 3 else 0.25 * mm
DYZ = float(sys.argv[4]) * mm if len(sys.argv) > 4 else 0.1 * mm
GRAV = KIND.endswith("g")
VAL = KIND.endswith("v")              # validation: thin (0.1 mm), poorly conducting (k 1 W/mK) can -> no axial spreading
BASE = KIND[:-1] if (GRAV or VAL) else KIND
G = {"P2": 2.0, "P4": 4.0, "R4": 4.0, "W4": 4.0}[BASE] * mm
FINS = BASE in ("R4", "W4")
L, ZH, TC, LF, LAM = 125 * mm, 2.5 * mm, (0.1 if VAL else 0.5) * mm, 3.0 * mm, 10 * mm
QV = (10 / 60000) / 178 * ZH / (173 * mm)              # m3/s through this slice
QFLUX = 1300.0 / 177 / (2 * 0.173 * 0.125)             # W/m2 per face
T_IN, K_AL = 303.15, (1.0 if VAL else 238.0)
p = fluids.props("AC-110", 32.0)
mu, k = p["mu"], p["k"]
Pr = mu * p["cp"] / k
HDR = "FoamFile {{ version 2.0; format ascii; class {cls}; object {obj}; }}\n"


def w(rel, body, cls="dictionary"):
    path = os.path.join(case, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(HDR.format(cls=cls, obj=os.path.basename(rel)) + body)


def edge(x):
    """Fin protrusion from its can face [m]."""
    if BASE == "R4":
        return LF
    s = math.sin(2 * math.pi * (x % LAM) / LAM)
    return LF + (0.2 * mm * s if s >= 0 else 2.0 * mm * s)


n = lambda length, d: max(1, round(length / d))
nx, ny, nz = n(L, DX), n(G + 2 * TC, DYZ), n(ZH, DYZ)
y0, y1 = -TC, G + TC
w("system/blockMeshDict", f"""convertToMeters 1;
vertices ((0 {y0} 0) ({L} {y0} 0) ({L} {y1} 0) (0 {y1} 0) (0 {y0} {ZH}) ({L} {y0} {ZH}) ({L} {y1} {ZH}) (0 {y1} {ZH}));
blocks (hex (0 1 2 3 4 5 6 7) ({nx} {ny} {nz}) simpleGrading (1 1 1));
boundary (
  inlet {{ type patch; faces ((0 4 7 3)); }}
  outlet {{ type patch; faces ((1 2 6 5)); }}
  faceA {{ type wall; faces ((0 1 5 4)); }}
  faceB {{ type wall; faces ((3 7 6 2)); }}
  symZ0 {{ type symmetry; faces ((0 3 2 1)); }}
  symZ1 {{ type symmetry; faces ((4 5 6 7)); }}
);
mergePatchPairs ();
""")
# solids: cans (whole length) + fins, as cellZones from boxes (cell-centre test)
e = 1e-9
boxA = [f"(-1 -1 -1) (1 {0.0:.9g} 1)"]
boxB = [f"(-1 {G:.9g} -1) (1 1 1)"]
if FINS:
    for i in range(nx):
        xa, xb = i * DX, (i + 1) * DX
        ef = edge(0.5 * (xa + xb))
        boxA.append(f"({xa - e:.9g} -1 {ZH - 0.5 * mm:.9g}) ({xb + e:.9g} {ef:.9g} 1)")
        boxB.append(f"({xa - e:.9g} {G - ef:.9g} -1) ({xb + e:.9g} 1 {0.5 * mm:.9g})")
fmt = lambda bs: " ".join(bs)
w("system/topoSetDict", f"""actions (
  {{ name canA; type cellSet; action new; source boxToCell; boxes ({fmt(boxA)}); }}
  {{ name canB; type cellSet; action new; source boxToCell; boxes ({fmt(boxB)}); }}
  {{ name fluidCells; type cellSet; action new; source cellToCell; sets (canA canB); }}
  {{ name fluidCells; type cellSet; action invert; }}
  {{ name canA; type cellZoneSet; action new; source setToCellZone; set canA; }}
  {{ name canB; type cellZoneSet; action new; source setToCellZone; set canB; }}
  {{ name fluid; type cellZoneSet; action new; source setToCellZone; set fluidCells; }}
);
""")
w("system/decomposeParDict", "numberOfSubdomains 16; method scotch;\n")
for r in ("fluid", "canA", "canB"):
    w(f"system/{r}/decomposeParDict", "numberOfSubdomains 16; method scotch;\n")
w("system/fvSchemes", "ddtSchemes { default steadyState; } gradSchemes { default Gauss linear; } divSchemes { default none; }\n"
  "laplacianSchemes { default Gauss linear corrected; } interpolationSchemes { default linear; } snGradSchemes { default corrected; }\n")
w("system/fvSolution", "solvers { }\n")
w("constant/regionProperties", "regions ( fluid (fluid) solid (canA canB) );\n")
w("constant/fluid/thermophysicalProperties", f"""thermoType {{ type heRhoThermo; mixture pureMixture; transport const; thermo hConst;
  equationOfState {"Boussinesq" if GRAV else "rhoConst"}; specie specie; energy sensibleEnthalpy; }}
mixture {{ specie {{ molWeight 200; }} equationOfState {{ {f"rho0 {p['rho']:.6g}; T0 305.15; beta 6.7e-4;" if GRAV else f"rho {p['rho']:.6g};"} }}
  thermodynamics {{ Cp {p['cp']:.6g}; Hf 0; }} transport {{ mu {mu:.6g}; Pr {Pr:.6g}; }} }}
""")
for f in ("constant/fluid/g", "constant/g"):
    w(f, f"dimensions [0 1 -2 0 0 0 0]; value ({-9.81 if GRAV else 0} 0 0);\n", cls="uniformDimensionedVectorField")
for f in ("momentumTransport", "turbulenceProperties"):
    w(f"constant/fluid/{f}", "simulationType laminar;\n")
for r in ("canA", "canB"):
    w(f"constant/{r}/thermophysicalProperties", f"""thermoType {{ type heSolidThermo; mixture pureMixture; transport constIso; thermo hConst;
  equationOfState rhoConst; specie specie; energy sensibleEnthalpy; }}
mixture {{ specie {{ molWeight 27; }} transport {{ kappa {K_AL}; }} thermodynamics {{ Hf 0; Cp 900; }}
  equationOfState {{ rho 2700; }} }}
""")
BC = '#includeEtc "caseDicts/setConstraintTypes"'
w("0.orig/fluid/U", f"""dimensions [0 1 -1 0 0 0 0]; internalField uniform (0 0 0);
boundaryField {{ ".*" {{ type noSlip; }} {BC}
  inlet {{ type flowRateInletVelocity; volumetricFlowRate {QV:.6g}; value uniform (0 0 0); }}
  outlet {{ type inletOutlet; inletValue uniform (0 0 0); value uniform (0 0 0); }} }}
""", cls="volVectorField")
w("0.orig/fluid/p_rgh", """dimensions [1 -1 -2 0 0 0 0]; internalField uniform 1e5;
boundaryField { ".*" { type fixedFluxPressure; value uniform 1e5; } #includeEtc "caseDicts/setConstraintTypes"
  outlet { type fixedValue; value uniform 1e5; } }
""", cls="volScalarField")
w("0.orig/fluid/p", """dimensions [1 -1 -2 0 0 0 0]; internalField uniform 1e5;
boundaryField { ".*" { type calculated; value uniform 1e5; } #includeEtc "caseDicts/setConstraintTypes" }
""", cls="volScalarField")
w("0.orig/fluid/T", f"""dimensions [0 0 0 1 0 0 0]; internalField uniform {T_IN};
boundaryField {{ ".*" {{ type zeroGradient; }} {BC}
  inlet {{ type fixedValue; value uniform {T_IN}; }}
  outlet {{ type inletOutlet; inletValue uniform {T_IN}; value uniform {T_IN}; }}
  "fluid_to_can.*" {{ type compressible::turbulentTemperatureCoupledBaffleMixed; Tnbr T; kappaMethod fluidThermo; value uniform {T_IN}; }} }}
""", cls="volScalarField")
for r, face in (("canA", "faceA"), ("canB", "faceB")):
    w(f"0.orig/{r}/T", f"""dimensions [0 0 0 1 0 0 0]; internalField uniform {T_IN};
boundaryField {{ ".*" {{ type zeroGradient; }} {BC}
  {face} {{ type externalWallHeatFluxTemperature; mode flux; q uniform {QFLUX:.6g}; kappaMethod solidThermo; value uniform {T_IN}; }}
  "{r}_to_fluid" {{ type compressible::turbulentTemperatureCoupledBaffleMixed; Tnbr T; kappaMethod solidThermo; value uniform {T_IN}; }} }}
""", cls="volScalarField")
    w(f"0.orig/{r}/p", """dimensions [1 -1 -2 0 0 0 0]; internalField uniform 1e5;
boundaryField { ".*" { type calculated; value uniform 1e5; } #includeEtc "caseDicts/setConstraintTypes" }
""", cls="volScalarField")
    w(f"system/{r}/fvSchemes", """ddtSchemes { default steadyState; }
gradSchemes { default Gauss linear; }
divSchemes { default none; }
laplacianSchemes { default Gauss linear corrected; }
interpolationSchemes { default linear; }
snGradSchemes { default corrected; }
""")
    w(f"system/{r}/fvSolution", """solvers { h { solver PCG; preconditioner DIC; tolerance 1e-12; relTol 0; maxIter 5000; } }
SIMPLE { nNonOrthogonalCorrectors 0; }
relaxationFactors { equations { h 1; } }
""")
w("system/fluid/fvSchemes", """ddtSchemes { default steadyState; }
gradSchemes { default Gauss linear; }
divSchemes { default none; div(phi,U) bounded Gauss linearUpwind grad(U); div(phi,h) bounded Gauss linearUpwind grad(h);
  div(phi,K) bounded Gauss upwind; div(((rho*nuEff)*dev2(T(grad(U))))) Gauss linear; }
laplacianSchemes { default Gauss linear corrected; }
interpolationSchemes { default linear; }
snGradSchemes { default corrected; }
""")
w("system/fluid/fvSolution", """solvers {
  rho { solver PCG; preconditioner DIC; tolerance 1e-8; relTol 0; }
  p_rgh { solver GAMG; smoother GaussSeidel; tolerance 1e-7; relTol 0.01; maxIter 200; }
  U { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-12; relTol 0.05; }
  h { solver PBiCGStab; preconditioner DILU; tolerance 1e-12; relTol 0; maxIter 2000; }
}
SIMPLE { momentumPredictor yes; nNonOrthogonalCorrectors 0; }
relaxationFactors { fields { rho 1; p_rgh 0.7; } equations { U 0.7; h 1; } }
""")
fo = lambda name, body: f"  {name} {{ {body} writeControl timeStep; writeInterval 50; log true; }}\n"
w("system/controlDict", "application chtMultiRegionSimpleFoam; startFrom latestTime; startTime 0; stopAt endTime; endTime 1000;\n"
  "deltaT 1; writeControl timeStep; writeInterval 1000; purgeWrite 1; writeFormat binary; writePrecision 8; timeFormat general;\n"
  "runTimeModifiable true;\nfunctions {\n"
  + fo("outletT", "type surfaceFieldValue; libs (fieldFunctionObjects); region fluid; regionType patch; name outlet; operation weightedAverage; weightField phi; fields (T); writeFields false;")
  + fo("outletPhi", "type surfaceFieldValue; libs (fieldFunctionObjects); region fluid; regionType patch; name outlet; operation sum; fields (phi); writeFields false;")
  + fo("inletP", "type surfaceFieldValue; libs (fieldFunctionObjects); region fluid; regionType patch; name inlet; operation areaAverage; fields (p); writeFields false;")
  + fo("outletP", "type surfaceFieldValue; libs (fieldFunctionObjects); region fluid; regionType patch; name outlet; operation areaAverage; fields (p); writeFields false;")
  + fo("faceAT", "type surfaceFieldValue; libs (fieldFunctionObjects); region canA; regionType patch; name faceA; operation areaAverage; fields (T); writeFields false;")
  + fo("faceATmax", "type surfaceFieldValue; libs (fieldFunctionObjects); region canA; regionType patch; name faceA; operation max; fields (T); writeFields false;")
  + fo("faceATmin", "type surfaceFieldValue; libs (fieldFunctionObjects); region canA; regionType patch; name faceA; operation min; fields (T); writeFields false;")
  + fo("faceBT", "type surfaceFieldValue; libs (fieldFunctionObjects); region canB; regionType patch; name faceB; operation areaAverage; fields (T); writeFields false;")
  + fo("faceBTmax", "type surfaceFieldValue; libs (fieldFunctionObjects); region canB; regionType patch; name faceB; operation max; fields (T); writeFields false;")
  + fo("faceBTmin", "type surfaceFieldValue; libs (fieldFunctionObjects); region canB; regionType patch; name faceB; operation min; fields (T); writeFields false;")
  + "}\n")
json.dump(dict(kind=KIND, gravity=GRAV, validation=VAL, gap=G, fins=FINS, L=L, zh=ZH, t_can=TC, L_f=LF, lam=LAM, QV=QV, q_flux=QFLUX, T_in=T_IN, k_al=K_AL,
               rho=p["rho"], cp=p["cp"], k=k, mu=mu, Pr=Pr, dx=DX, dyz=DYZ, cells=nx * ny * nz,
               Q_in=2 * QFLUX * L * ZH), open(os.path.join(case, "case_meta.json"), "w"), indent=1)
open(os.path.join(case, "Allrun"), "w").write("""#!/bin/bash
source /usr/lib/openfoam/openfoam2406/etc/bashrc
cd "$(dirname "$0")"
set -e
NP=${NP:-16}
for r in system/decomposeParDict system/*/decomposeParDict; do sed -i "s/numberOfSubdomains [0-9]*/numberOfSubdomains $NP/" $r; done
blockMesh > log.blockMesh 2>&1
topoSet > log.topoSet 2>&1
splitMeshRegions -cellZonesOnly -overwrite > log.splitMeshRegions 2>&1
rm -rf 0 && cp -r 0.orig 0
for r in fluid canA canB; do checkMesh -region $r > log.checkMesh.$r 2>&1 || true; done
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
um = QV / (G * ZH)
print(f"case {case}: {KIND}, gap {G / mm:.0f} mm, fins {FINS}, cells {nx}x{ny}x{nz} = {nx * ny * nz / 1e6:.2f} M, "
      f"u_mean {um * 1e3:.2f} mm/s, Re_Dh {p['rho'] * um * 2 * G / mu:.2f}, q'' {QFLUX:.0f} W/m2, Pr {Pr:.0f}")
