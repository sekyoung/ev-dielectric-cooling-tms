"""Battery-gap conjugate CFD with Suresh-type rippled walls (2-D), and its flat 2-D reference (PR2 follow-up, 2026-11-17).

Question: Suresh et al. 2024 (refs/Suresh_2024_JPCS_...) use 'wavy fins' whose *surfaces* are corrugated, Y = A sin(pi Y / lambda)
(their Eq. 5; grid-test case A = 0.4 mm, lambda = 1 mm), unlike Zhao 2026 whose fins have a wavy *outline* (tools/phase1/battery/cfd_case_batt.py,
cases R4/W4). Does a rippled cell wall help in our 2 mm gap at Re ~ 1, and does it beat Zhao's fins?
Geometry: the 2 mm gap of the design (P2) with both cell walls rippled IN PHASE, y_wall(x) = A sin(2 pi x / P), so the gap stays 2 mm
(the channel between two corrugated plates). P = 2 lambda = 2 mm (ASSUMED reading of Eq. 5: sin(pi x / lambda) has period 2 lambda),
A = 0.4 mm. The cans (Al, 0.5 mm) follow the ripple with constant thickness. No variation along z -> 2-D: one cell in z between
two symmetry planes. The mesh follows the walls smoothly (three blocks with sine-shaped polyLine edges; no staircase).
Kinds: S2 = rippled, F2 = flat 2-D reference (A = 0, same mesh family; compare with the 3-D P2 case).
Same flow per gap, heat, fluid, solver and data reduction as tools/phase1/battery/cfd_case_batt.py. The heat flux on the rippled outer face is
q''_proj / (arc-length factor), so the heat per projected area (and the total heat) is the same as in the flat cases.
Numerics: the rippled (S2) mesh is sheared (non-orthogonality up to ~51 deg). With linearUpwind on h and full non-orthogonal
correction the first S2 run diverged (fluid T -1 .. 613 K at iteration 400, solidThermo abort). S2 therefore uses bounded limitedLinear
for h, limited-corrected Laplacian/snGrad (0.33), 2 non-orthogonal correctors and h relaxed to 0.9. F2 (orthogonal mesh) keeps the
settings of tools/phase1/battery/cfd_case_batt.py.
Usage: .venv/bin/python tools/phase1/battery/cfd_case_batt_ripple.py <case_dir> <S2|F2> [dx_mm=0.05] [dy_mm=0.05]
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
DX = float(sys.argv[3]) * mm if len(sys.argv) > 3 else 0.05 * mm
DY = float(sys.argv[4]) * mm if len(sys.argv) > 4 else 0.05 * mm
A = {"S2": 0.4, "F2": 0.0}[KIND] * mm
P = 2.0 * mm
G, L, TC, ZH = 2.0 * mm, 125 * mm, 0.5 * mm, 0.1 * mm
QV = (10 / 60000) / 178 * ZH / (173 * mm)
QPROJ = 1300.0 / 177 / (2 * 0.173 * 0.125)
N = 4000
ARC = sum(math.sqrt(1 + (A * 2 * math.pi / P * math.cos(2 * math.pi * (i + 0.5) / N)) ** 2) for i in range(N)) / N
QFLUX = QPROJ / ARC
T_IN, K_AL = 303.15, 238.0
p = fluids.props("AC-110", 32.0)
mu, k = p["mu"], p["k"]
Pr = mu * p["cp"] / k
RIP = A > 0
LAP = "Gauss linear limited corrected 0.33" if RIP else "Gauss linear corrected"
SNG = "limited corrected 0.33" if RIP else "corrected"
DIVH = "bounded Gauss limitedLinear 1" if RIP else "bounded Gauss linearUpwind grad(h)"
NNO = 2 if RIP else 1
RELH = 1
HDR = "FoamFile {{ version 2.0; format ascii; class {cls}; object {obj}; }}\n"


def w(rel, body, cls="dictionary"):
    path = os.path.join(case, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(HDR.format(cls=cls, obj=os.path.basename(rel)) + body)


ys = [-TC, 0.0, G, G + TC]                       # levels at the ripple's zero phase
zs = [0.0, ZH]
v = lambda i, j, kz: kz * 8 + j * 2 + i          # i: x end (0/1), j: y level, kz: z level
verts = [None] * 16
for kz in (0, 1):
    for j in range(4):
        for i in (0, 1):
            verts[v(i, j, kz)] = (i * L, ys[j], zs[kz])          # sin(0) = sin(2 pi L/P) = 0 at both ends
nx = round(L / DX)
nys = [round(TC / DY), round(G / DY), round(TC / DY)]
xs = [L * s / 2500 for s in range(1, 2500)]
edges = []
if A > 0:
    for kz in (0, 1):
        for j in range(4):
            pts = " ".join(f"({x:.9g} {ys[j] + A * math.sin(2 * math.pi * x / P):.9g} {zs[kz]:.9g})" for x in xs)
            edges.append(f"polyLine {v(0, j, kz)} {v(1, j, kz)} ({pts})")
blocks = []
for j, (name, ny) in enumerate(zip(("canA", "fluid", "canB"), nys)):
    hexv = (v(0, j, 0), v(1, j, 0), v(1, j + 1, 0), v(0, j + 1, 0), v(0, j, 1), v(1, j, 1), v(1, j + 1, 1), v(0, j + 1, 1))
    blocks.append(f"hex ({' '.join(map(str, hexv))}) {name} ({nx} {ny} 1) simpleGrading (1 1 1)")
fx = lambda i: " ".join(f"({v(i, j, 0)} {v(i, j + 1, 0)} {v(i, j + 1, 1)} {v(i, j, 1)})" for j in range(3))
fz = lambda kz: " ".join(f"({v(0, j, kz)} {v(1, j, kz)} {v(1, j + 1, kz)} {v(0, j + 1, kz)})" for j in range(3))
w("system/blockMeshDict", f"""convertToMeters 1;
vertices ({' '.join(f'({a:.9g} {b:.9g} {c:.9g})' for a, b, c in verts)});
blocks ({' '.join(blocks)});
edges ({' '.join(edges)});
boundary (
  inlet {{ type patch; faces ({fx(0)}); }}
  outlet {{ type patch; faces ({fx(1)}); }}
  faceA {{ type wall; faces (({v(0, 0, 0)} {v(1, 0, 0)} {v(1, 0, 1)} {v(0, 0, 1)})); }}
  faceB {{ type wall; faces (({v(0, 3, 0)} {v(0, 3, 1)} {v(1, 3, 1)} {v(1, 3, 0)})); }}
  symZ0 {{ type symmetry; faces ({fz(0)}); }}
  symZ1 {{ type symmetry; faces ({fz(1)}); }}
);
mergePatchPairs ();
""")
w("system/topoSetDict", "actions ( );\n")
w("system/decomposeParDict", "numberOfSubdomains 16; method scotch;\n")
for r in ("fluid", "canA", "canB"):
    w(f"system/{r}/decomposeParDict", "numberOfSubdomains 16; method scotch;\n")
w("system/fvSchemes", "ddtSchemes { default steadyState; } gradSchemes { default Gauss linear; } divSchemes { default none; }\n"
  "laplacianSchemes { default Gauss linear corrected; } interpolationSchemes { default linear; } snGradSchemes { default corrected; }\n")
w("system/fvSolution", "solvers { }\n")
w("constant/regionProperties", "regions ( fluid (fluid) solid (canA canB) );\n")
w("constant/fluid/thermophysicalProperties", f"""thermoType {{ type heRhoThermo; mixture pureMixture; transport const; thermo hConst;
  equationOfState rhoConst; specie specie; energy sensibleEnthalpy; }}
mixture {{ specie {{ molWeight 200; }} equationOfState {{ rho {p['rho']:.6g}; }}
  thermodynamics {{ Cp {p['cp']:.6g}; Hf 0; }} transport {{ mu {mu:.6g}; Pr {Pr:.6g}; }} }}
""")
for f in ("constant/fluid/g", "constant/g"):
    w(f, "dimensions [0 1 -2 0 0 0 0]; value (0 0 0);\n", cls="uniformDimensionedVectorField")
for f in ("momentumTransport", "turbulenceProperties"):
    w(f"constant/fluid/{f}", "simulationType laminar;\n")
BC = '#includeEtc "caseDicts/setConstraintTypes"'
for r, face in (("canA", "faceA"), ("canB", "faceB")):
    w(f"constant/{r}/thermophysicalProperties", f"""thermoType {{ type heSolidThermo; mixture pureMixture; transport constIso; thermo hConst;
  equationOfState rhoConst; specie specie; energy sensibleEnthalpy; }}
mixture {{ specie {{ molWeight 27; }} transport {{ kappa {K_AL}; }} thermodynamics {{ Hf 0; Cp 900; }}
  equationOfState {{ rho 2700; }} }}
""")
    w(f"0.orig/{r}/T", f"""dimensions [0 0 0 1 0 0 0]; internalField uniform {T_IN};
boundaryField {{ ".*" {{ type zeroGradient; }} {BC}
  {face} {{ type externalWallHeatFluxTemperature; mode flux; q uniform {QFLUX:.6g}; kappaMethod solidThermo; value uniform {T_IN}; }}
  "{r}_to_fluid" {{ type compressible::turbulentTemperatureCoupledBaffleMixed; Tnbr T; kappaMethod solidThermo; value uniform {T_IN}; }} }}
""", cls="volScalarField")
    w(f"0.orig/{r}/p", """dimensions [1 -1 -2 0 0 0 0]; internalField uniform 1e5;
boundaryField { ".*" { type calculated; value uniform 1e5; } #includeEtc "caseDicts/setConstraintTypes" }
""", cls="volScalarField")
    w(f"system/{r}/fvSchemes", f"""ddtSchemes {{ default steadyState; }}
gradSchemes {{ default Gauss linear; }}
divSchemes {{ default none; }}
laplacianSchemes {{ default {LAP}; }}
interpolationSchemes {{ default linear; }}
snGradSchemes {{ default {SNG}; }}
""")
    w(f"system/{r}/fvSolution", f"""solvers {{ h {{ solver PCG; preconditioner DIC; tolerance 1e-12; relTol 0; maxIter 5000; }} }}
SIMPLE {{ nNonOrthogonalCorrectors {NNO}; }}
relaxationFactors {{ equations {{ h {RELH}; }} }}
""")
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
w("system/fluid/fvSchemes", f"""ddtSchemes {{ default steadyState; }}
gradSchemes {{ default Gauss linear; }}
divSchemes {{ default none; div(phi,U) bounded Gauss linearUpwind grad(U); div(phi,h) {DIVH};
  div(phi,K) bounded Gauss upwind; div(((rho*nuEff)*dev2(T(grad(U))))) Gauss linear; }}
laplacianSchemes {{ default {LAP}; }}
interpolationSchemes {{ default linear; }}
snGradSchemes {{ default {SNG}; }}
""")
w("system/fluid/fvSolution", """solvers {
  rho { solver PCG; preconditioner DIC; tolerance 1e-8; relTol 0; }
  p_rgh { solver GAMG; smoother GaussSeidel; tolerance 1e-7; relTol 0.01; maxIter 200; }
  U { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-12; relTol 0.05; }
  h { solver PBiCGStab; preconditioner DILU; tolerance 1e-12; relTol 0; maxIter 2000; }
}
SIMPLE { momentumPredictor yes; nNonOrthogonalCorrectors NNO_; }
relaxationFactors { fields { rho 1; p_rgh 0.7; } equations { U 0.7; h RELH_; } }
""".replace("NNO_", str(NNO)).replace("RELH_", str(RELH)))
fo = lambda name, body: f"  {name} {{ {body} writeControl timeStep; writeInterval 50; log true; }}\n"
w("system/controlDict", "application chtMultiRegionSimpleFoam; startFrom latestTime; startTime 0; stopAt endTime; endTime 2500;\n"
  "deltaT 1; writeControl timeStep; writeInterval 500; purgeWrite 1; writeFormat binary; writePrecision 8; timeFormat general;\n"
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
json.dump(dict(kind=KIND, gravity=False, gap=G, fins=False, ripple_A=A, ripple_P=P, arc_factor=ARC, L=L, zh=ZH, t_can=TC,
               QV=QV, q_flux=QPROJ, q_flux_applied=QFLUX, T_in=T_IN, k_al=K_AL, rho=p["rho"], cp=p["cp"], k=k, mu=mu, Pr=Pr,
               dx=DX, dyz=DY, cells=nx * sum(nys), Q_in=2 * QPROJ * L * ZH), open(os.path.join(case, "case_meta.json"), "w"), indent=1)
open(os.path.join(case, "Allrun"), "w").write("""#!/bin/bash
source /usr/lib/openfoam/openfoam2406/etc/bashrc
cd "$(dirname "$0")"
set -e
NP=${NP:-16}
for r in system/decomposeParDict system/*/decomposeParDict; do sed -i "s/numberOfSubdomains [0-9]*/numberOfSubdomains $NP/" $r; done
blockMesh > log.blockMesh 2>&1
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
print(f"case {case}: {KIND}, A {A / mm:.1f} mm, P {P / mm:.1f} mm, arc factor {ARC:.3f}, cells {nx}x{sum(nys)}x1 = {nx * sum(nys) / 1e6:.2f} M, "
      f"q applied {QFLUX:.1f} W/m2 (proj {QPROJ:.1f})")
