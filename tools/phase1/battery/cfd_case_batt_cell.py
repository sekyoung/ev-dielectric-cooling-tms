"""Conjugate CFD of one immersion gap WITH the cell cores on both sides (2026-11-21, user: rerun the heat-best, pressure-best and
overall-best gap options under the optimised flow splitter, at the same operating point as the cold-plate baseline,
and include the cell core with Zhao's anisotropic conductivity).

Same gap, cans, fins, slice and mesh rules as tools/phase1/battery/cfd_case_batt.py (P2, P4, R4, W4), plus:
  * Cell core on each side, from the can to the cell mid-plane (half thickness 22.5 mm, adiabatic by symmetry), with
    uniform heat generation q''' = 7.34 W / (173 x 125 x 45 mm) = 7 545 W/m3 at 55 kW (replaces the face heat flux).
  * Anisotropic core (Zhao 2026 Table 2: k = 15.7 in-plane, 0.6 W/mK through the thickness) by COORDINATE STRETCHING,
    because OpenFOAM v2406 constAnIso with the coupled BC did not conserve energy (tools/phase1/battery/cfd_case_batt_plate.py note).
    With a = sqrt(k_in / k_th) = 5.115, the through-thickness coordinate is stretched by a (22.5 -> 115.1 mm), the core
    gets the isotropic k_iso = sqrt(k_in k_th) = 3.07 W/mK and the generation q'''/a. Then: in-plane flux
    k_iso * (a x area) = k_in ✓; through-thickness flux k_iso dT/(a dy) = k_th dT/dy ✓ (equal at the can interface);
    total heat (q'''/a)(a V) = q''' V ✓; temperatures are the true ones. Exact for an orthotropic slab whose principal
    axes are the box axes.
  * Flow per gap = FF x (10 L/min / 178): FF = 0.919 = worst gap of the optimised splitter (Monte Carlo median,
    results/phase1/battery/batt_manifold.json), so every case runs at the design-limiting gap flow.
  * Section planes for figures (VTK, cut cells): z = mid-slice (x-y: core, can, gap) and x = 0.9 L (y-z).
Mesh: x 0.5 mm (W4 coarse check of the earlier set: +0.06 K), y 0.1 mm over can + gap + can, the cores graded
(0.1 mm at the can growing to ~3 mm at the mid-plane, stretched coordinates), z 0.1 mm with fins, 0.5 mm without.
Usage: .venv/bin/python tools/phase1/battery/cfd_case_batt_cell.py <case_dir> <P2|P4|R4|W4> [FF=0.919] [dx_mm=0.5]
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
FF = float(sys.argv[3]) if len(sys.argv) > 3 else 0.919
DX = float(sys.argv[4]) * mm if len(sys.argv) > 4 else 0.5 * mm
G = {"P2": 2.0, "P4": 4.0, "R4": 4.0, "W4": 4.0}[KIND] * mm
FINS = KIND in ("R4", "W4")
DY, DZ = 0.1 * mm, (0.1 if FINS else 0.5) * mm
L, ZH, TC, LF, LAM = 125 * mm, 2.5 * mm, 0.5 * mm, 3.0 * mm, 10 * mm
K_IN, K_TH, B_CELL = 15.7, 0.6, 22.5 * mm
A_ST = math.sqrt(K_IN / K_TH)
K_ISO, HS = math.sqrt(K_IN * K_TH), B_CELL * A_ST
QV = FF * (10 / 60000) / 178 * ZH / (173 * mm)
Q3 = 1300.0 / 177 / (0.173 * 0.125 * 0.045)
Q_CORE = Q3 * L * ZH * B_CELL                          # W per core (true volume)
T_IN, K_AL = 303.15, 238.0
p = fluids.props("AC-110", 32.0)
mu, k = p["mu"], p["k"]
Pr = mu * p["cp"] / k
HDR = "FoamFile {{ version 2.0; format ascii; class {cls}; object {obj}; }}\n"
REG = ("fluid", "canA", "canB", "coreA", "coreB")


def w(rel, body, cls="dictionary"):
    path = os.path.join(case, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(HDR.format(cls=cls, obj=os.path.basename(rel)) + body)


def edge(x):
    if KIND == "R4":
        return LF
    s = math.sin(2 * math.pi * (x % LAM) / LAM)
    return LF + (0.2 * mm * s if s >= 0 else 2.0 * mm * s)


n = lambda length, d: max(1, round(length / d))
nx, nz, nmid, nc = n(L, DX), n(ZH, DZ), n(G + 2 * TC, DY), 60
# core grading: first cell at the can 0.1 mm true thickness (0.51 mm stretched), geometric growth to the mid-plane
H0 = A_ST * 0.1 * mm                                   # first cell at the can: 0.1 mm true thickness
lo, hi = 1.0 + 1e-9, 2.0
for _ in range(200):                                   # bisection: geometric series of nc cells sums to HS
    r = 0.5 * (lo + hi)
    lo, hi = (r, hi) if H0 * (r ** nc - 1) / (r - 1) < HS else (lo, r)
exp = r ** (nc - 1)                                    # last / first cell
y0, y1, y2, y3 = -TC - HS, -TC, G + TC, G + TC + HS
w("system/blockMeshDict", f"""convertToMeters 1;
vertices ((0 {y0} 0) ({L} {y0} 0) ({L} {y3} 0) (0 {y3} 0) (0 {y0} {ZH}) ({L} {y0} {ZH}) ({L} {y3} {ZH}) (0 {y3} {ZH}));
blocks (hex (0 1 2 3 4 5 6 7) ({nx} {2 * nc + nmid} {nz})
  simpleGrading (1 (({HS:.9g} {nc} {1 / exp:.9g}) ({G + 2 * TC:.9g} {nmid} 1) ({HS:.9g} {nc} {exp:.9g})) 1));
boundary (
  inlet {{ type patch; faces ((0 4 7 3)); }}
  outlet {{ type patch; faces ((1 2 6 5)); }}
  midA {{ type wall; faces ((0 1 5 4)); }}
  midB {{ type wall; faces ((3 7 6 2)); }}
  symZ0 {{ type symmetry; faces ((0 3 2 1)); }}
  symZ1 {{ type symmetry; faces ((4 5 6 7)); }}
);
mergePatchPairs ();
""")
e = 1e-9
boxA = [f"(-1 {y1:.9g} -1) (1 {0.0:.9g} 1)"]
boxB = [f"(-1 {G:.9g} -1) (1 {y2:.9g} 1)"]
if FINS:
    for i in range(nx):
        xa, xb = i * DX, (i + 1) * DX
        ef = edge(0.5 * (xa + xb))
        boxA.append(f"({xa - e:.9g} -1 {ZH - 0.5 * mm:.9g}) ({xb + e:.9g} {ef:.9g} 1)")
        boxB.append(f"({xa - e:.9g} {G - ef:.9g} -1) ({xb + e:.9g} 1 {0.5 * mm:.9g})")
w("system/topoSetDict", f"""actions (
  {{ name coreA; type cellSet; action new; source boxToCell; boxes ((-1 -1 -1) (1 {y1:.9g} 1)); }}
  {{ name coreB; type cellSet; action new; source boxToCell; boxes ((-1 {y2:.9g} -1) (1 1 1)); }}
  {{ name canA; type cellSet; action new; source boxToCell; boxes ({" ".join(boxA)}); }}
  {{ name canA; type cellSet; action subtract; source cellToCell; sets (coreA coreB); }}
  {{ name canB; type cellSet; action new; source boxToCell; boxes ({" ".join(boxB)}); }}
  {{ name canB; type cellSet; action subtract; source cellToCell; sets (coreA coreB); }}
  {{ name fl; type cellSet; action new; source cellToCell; sets (canA canB coreA coreB); }}
  {{ name fl; type cellSet; action invert; }}
  {{ name fluid; type cellZoneSet; action new; source setToCellZone; set fl; }}
  {{ name canA; type cellZoneSet; action new; source setToCellZone; set canA; }}
  {{ name canB; type cellZoneSet; action new; source setToCellZone; set canB; }}
  {{ name coreA; type cellZoneSet; action new; source setToCellZone; set coreA; }}
  {{ name coreB; type cellZoneSet; action new; source setToCellZone; set coreB; }}
);
""")
for r_ in ("",) + tuple(f"{x}/" for x in REG):
    w(f"system/{r_}decomposeParDict", "numberOfSubdomains 16; method scotch;\n")
w("system/fvSchemes", "ddtSchemes { default steadyState; } gradSchemes { default Gauss linear; } divSchemes { default none; }\n"
  "laplacianSchemes { default Gauss linear corrected; } interpolationSchemes { default linear; } snGradSchemes { default corrected; }\n")
w("system/fvSolution", "solvers { }\n")
w("constant/regionProperties", "regions ( fluid (fluid) solid (canA canB coreA coreB) );\n")
w("constant/fluid/thermophysicalProperties", f"""thermoType {{ type heRhoThermo; mixture pureMixture; transport const; thermo hConst;
  equationOfState rhoConst; specie specie; energy sensibleEnthalpy; }}
mixture {{ specie {{ molWeight 200; }} equationOfState {{ rho {p['rho']:.6g}; }}
  thermodynamics {{ Cp {p['cp']:.6g}; Hf 0; }} transport {{ mu {mu:.6g}; Pr {Pr:.6g}; }} }}
""")
for f in ("constant/fluid/g", "constant/g"):
    w(f, "dimensions [0 1 -2 0 0 0 0]; value (0 0 0);\n", cls="uniformDimensionedVectorField")
for f in ("momentumTransport", "turbulenceProperties"):
    w(f"constant/fluid/{f}", "simulationType laminar;\n")
for r_ in ("canA", "canB", "coreA", "coreB"):
    kap = K_AL if r_.startswith("can") else K_ISO
    w(f"constant/{r_}/thermophysicalProperties", f"""thermoType {{ type heSolidThermo; mixture pureMixture; transport constIso; thermo hConst;
  equationOfState rhoConst; specie specie; energy sensibleEnthalpy; }}
mixture {{ specie {{ molWeight 50; }} transport {{ kappa {kap:.6g}; }} thermodynamics {{ Hf 0; Cp 1000; }}
  equationOfState {{ rho 2500; }} }}
""")
for r_ in ("coreA", "coreB"):
    w(f"constant/{r_}/fvOptions", f"""coreHeat {{ type scalarSemiImplicitSource; selectionMode all; volumeMode absolute;
  sources {{ h ({Q_CORE:.6g} 0); }} }}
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
for r_ in REG:
    w(f"0.orig/{r_}/p", """dimensions [1 -1 -2 0 0 0 0]; internalField uniform 1e5;
boundaryField { ".*" { type calculated; value uniform 1e5; } #includeEtc "caseDicts/setConstraintTypes" }
""", cls="volScalarField")
    km = "fluidThermo" if r_ == "fluid" else "solidThermo"
    io = (f"inlet {{ type fixedValue; value uniform {T_IN}; }}\n  outlet {{ type inletOutlet; inletValue uniform {T_IN}; value uniform {T_IN}; }}"
          if r_ == "fluid" else "")
    T0 = T_IN + dict(fluid=2.5, canA=3.0, canB=3.0, coreA=5.5, coreB=5.5)[r_]   # rough guesses, speed up the heat-up
    w(f"0.orig/{r_}/T", f"""dimensions [0 0 0 1 0 0 0]; internalField uniform {T0:.6g};
boundaryField {{ ".*" {{ type zeroGradient; }} {BC}
  "{r_}_to_.*" {{ type compressible::turbulentTemperatureCoupledBaffleMixed; Tnbr T; kappaMethod {km}; value uniform {T_IN}; }}
  {io} }}
""", cls="volScalarField")
for r_ in ("canA", "canB", "coreA", "coreB"):
    w(f"system/{r_}/fvSchemes", """ddtSchemes { default steadyState; }
gradSchemes { default Gauss linear; }
divSchemes { default none; }
laplacianSchemes { default Gauss linear corrected; }
interpolationSchemes { default linear; }
snGradSchemes { default corrected; }
""")
    w(f"system/{r_}/fvSolution", """solvers { h { solver PCG; preconditioner DIC; tolerance 1e-12; relTol 0; maxIter 5000; } }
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
pf = lambda reg, patch, op, fld="T": f"type surfaceFieldValue; libs (fieldFunctionObjects); region {reg}; regionType patch; name {patch}; operation {op}; fields ({fld}); writeFields false;"
vf = lambda reg, op: f"type volFieldValue; libs (fieldFunctionObjects); region {reg}; operation {op}; fields (T); writeFields false;"


def planes(reg):
    return (f"  sec_{reg} {{ type surfaces; libs (sampling); region {reg}; writeControl writeTime; surfaceFormat vtk;\n"
            "    formatOptions { vtk { format ascii; legacy true; } } fields (T); interpolationScheme cell;\n"
            f"    surfaces {{ zmid {{ type cuttingPlane; planeType pointAndNormal; pointAndNormalDict {{ point (0 0 {ZH / 2:.9g}); normal (0 0 1); }} interpolate false; }}\n"
            f"               x90 {{ type cuttingPlane; planeType pointAndNormal; pointAndNormalDict {{ point ({0.9 * L + 0.37 * DX:.9g} 0 0); normal (1 0 0); }} interpolate false; }} }} }}\n")


w("system/controlDict", "application chtMultiRegionSimpleFoam; startFrom latestTime; startTime 0; stopAt endTime; endTime 3000;\n"
  "deltaT 1; writeControl timeStep; writeInterval 1500; purgeWrite 1; writeFormat binary; writePrecision 8; timeFormat general;\n"
  "runTimeModifiable true;\nfunctions {\n"
  + fo("outletT", pf("fluid", "outlet", "weightedAverage") + " weightField phi;")
  + fo("outletPhi", pf("fluid", "outlet", "sum", "phi"))
  + fo("inletP", pf("fluid", "inlet", "areaAverage", "p"))
  + fo("outletP", pf("fluid", "outlet", "areaAverage", "p"))
  + fo("faceATmax", pf("canA", "canA_to_coreA", "max"))
  + fo("faceATmin", pf("canA", "canA_to_coreA", "min"))
  + fo("faceAT", pf("canA", "canA_to_coreA", "areaAverage"))
  + fo("faceBTmax", pf("canB", "canB_to_coreB", "max"))
  + fo("coreATmax", vf("coreA", "max"))
  + fo("coreATmin", vf("coreA", "min"))
  + fo("coreATavg", vf("coreA", "volAverage"))
  + fo("coreBTmax", vf("coreB", "max"))
  + "".join(planes(x) for x in REG)
  + "}\n")
json.dump(dict(kind=KIND, gap=G, fins=FINS, FF=FF, L=L, zh=ZH, t_can=TC, k_in=K_IN, k_th=K_TH, a_stretch=A_ST, k_iso=K_ISO,
               core_half_true=B_CELL, core_half_model=HS, q3=Q3, Q_core=Q_CORE, QV=QV, T_in=T_IN, rho=p["rho"], cp=p["cp"],
               k=k, mu=mu, Pr=Pr, dx=DX, dy=DY, dz=DZ, cells=nx * (2 * nc + nmid) * nz, grading_exp=exp),
          open(os.path.join(case, "case_meta.json"), "w"), indent=1)
regs = " ".join(REG)
open(os.path.join(case, "Allrun"), "w").write(f"""#!/bin/bash
source /usr/lib/openfoam/openfoam2406/etc/bashrc
cd "$(dirname "$0")"
set -e
NP=${{NP:-16}}
for r in system/decomposeParDict system/*/decomposeParDict; do sed -i "s/numberOfSubdomains [0-9]*/numberOfSubdomains $NP/" $r; done
blockMesh > log.blockMesh 2>&1
topoSet > log.topoSet 2>&1
splitMeshRegions -cellZonesOnly -overwrite > log.splitMeshRegions 2>&1
rm -rf 0 && cp -r 0.orig 0
for r in {regs}; do checkMesh -region $r > log.checkMesh.$r 2>&1 || true; done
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
print(f"case {case}: {KIND}, FF {FF}, cells {nx}x{2 * nc + nmid}x{nz} = {nx * (2 * nc + nmid) * nz / 1e6:.2f} M, "
      f"core stretch a {A_ST:.3f} (half {HS / mm:.1f} mm model), k_iso {K_ISO:.3f}, Q_core {Q_CORE:.4f} W, grading {exp:.1f}")
