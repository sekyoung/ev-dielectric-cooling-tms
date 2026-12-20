"""Conventional baseline for the battery: one prismatic cell on a bottom cold plate (conjugate CFD; 2026-11-21, user).

Question: our pack uses forced AC-110 immersion through 178 parallel 2 mm gaps (tools/phase1/battery/cfd_case_batt.py). How does it compare
with the conventional indirect cooling of prismatic cells, a liquid cold plate under the module?

Domain: half a cell (symmetry at the cell mid-plane z = 0 and at the cell side z = 22.5 mm, where the identical neighbour
sits), x = 0..173 mm (cell length, channel flow direction), y up.
  y   0  - 1   plate bottom wall, Al 238 W/mK
  y   1  - 3   coolant channels (2 per half cell, z 1.5-9.5 and 12.5-20.5 mm, 8 x 2 mm; ribs 3 mm)  ASSUMED plate
  y   3  - 4   plate top wall, Al
  y   4  - 5   TIM (gap pad), k 3 W/mK, 1 mm                                                          ASSUMED
  y   5  - 5.5 can bottom, Al 238 W/mK
  y 5.5 - 130  cell core (jelly roll), k = 15.7 W/mK (in-plane value, Zhao 2026 Table 2), uniform heat generation; top,
               ends and the cell side (z = 22.5 mm) adiabatic.
Why isotropic and no can side wall: the real core has k = 15.7 / 15.7 / 0.6 W/mK (x / y / z, through-thickness 0.6), but
OpenFOAM v2406 constAnIso with the coupled baffle BC (kappaMethod solidThermo) did not conserve energy in a coarse test
(5.99 W leaving the core for 3.67 W generated; isotropic test: 3.79 W). Without the can side wall the heat leaves the core
only through its bottom and flows along y, the in-plane direction, so k_z hardly matters. Leaving out the side wall is
conservative: in the real cell it is reached only through 22 mm of 0.6 W/mK (est. < 1 K effect).
Heat: 55 kW continuous, Q_batt 1.30 kW -> 7.34 W per cell (3.67 W per half cell), same as the immersion cases.
Flow: each cell's plate segment gets 1/177 of 10 L/min (parallel channels under every cell, fed by plate headers), so the
coolant rise equals the immersion pack's for the same fluid. Laminar, steady, constant properties.
Kinds: CPW = 50/50 water-glycol (fluids.WEG: Osman 2024 constants at ~65 C; at 30 C mu is ~2x higher, so dp is low by ~2x,
       laminar h unchanged); CPA = AC-110 at 32 C (same fluid as our loop).
Flow factor FF (argv 4, default 1.0): per-cell flow = FF x 10 L/min / 177. FF = 0.919 puts the plate at the same
operating point as the immersion cases of tools/phase1/battery/cfd_case_batt_cell.py (the worst gap of the optimised splitter).
Section planes for figures (VTK, cut cells, added 11-21): z = 5.25 mm (x-y, through the first channel; a cell centre, not a face) and x = 0.9 L (y-z).
Usage: .venv/bin/python tools/phase1/battery/cfd_case_batt_plate.py <case_dir> <CPW|CPA> [dx_mm=2.0] [FF=1.0]
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import sys

case, KIND = sys.argv[1], sys.argv[2]
from cfdpaths import guard_case; guard_case(case)  # committed set-up is what ran: CFD_OVERWRITE=1 to replace
sys.path.insert(0, os.path.join(projpaths.ROOT, "calc"))
import fluids  # noqa: E402

mm = 1e-3
DX = float(sys.argv[3]) * mm if len(sys.argv) > 3 else 2.0 * mm
FLUID = {"CPW": "WEG", "CPA": "AC-110"}[KIND]
p = fluids.props(FLUID, 32.0)
mu, k = p["mu"], p["k"]
Pr = mu * p["cp"] / k
L, ZW, YT = 173 * mm, 22.5 * mm, 130 * mm
CH = [(1.5 * mm, 9.5 * mm), (12.5 * mm, 20.5 * mm)]
FF = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
QV = FF * (10 / 60000) / 177 / 2                  # m3/s through the channels of this half cell
QH = 1300.0 / 177 / 2                             # W generated in this half cell's core
T_IN = 303.15
K_CORE, K_TIM, K_AL = 15.7, 3.0, 238.0
HDR = "FoamFile {{ version 2.0; format ascii; class {cls}; object {obj}; }}\n"
SOLIDS = ("plate", "tim", "can", "core")


def w(rel, body, cls="dictionary"):
    path = os.path.join(case, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(HDR.format(cls=cls, obj=os.path.basename(rel)) + body)


nx, nz = round(L / DX), round(ZW / (0.5 * mm))
ny1, ny2 = 22, 50                                 # 0.25 mm up to y = 5.5 mm, ~2.5 mm in the core
w("system/blockMeshDict", f"""convertToMeters 1;
vertices ((0 0 0) ({L} 0 0) ({L} {YT} 0) (0 {YT} 0) (0 0 {ZW}) ({L} 0 {ZW}) ({L} {YT} {ZW}) (0 {YT} {ZW}));
blocks (hex (0 1 2 3 4 5 6 7) ({nx} {ny1 + ny2} {nz}) simpleGrading (1 ((5.5 {ny1} 1) (124.5 {ny2} 1)) 1));
boundary (
  inlet {{ type patch; faces ((0 4 7 3)); }}
  outlet {{ type patch; faces ((1 2 6 5)); }}
  bottom {{ type wall; faces ((0 1 5 4)); }}
  top {{ type wall; faces ((3 7 6 2)); }}
  symZ0 {{ type symmetry; faces ((0 3 2 1)); }}
  symZ1 {{ type symmetry; faces ((4 5 6 7)); }}
);
mergePatchPairs ();
""")
ch = " ".join(f"(-1 {1 * mm:.9g} {a:.9g}) (1 {3 * mm:.9g} {b:.9g})" for a, b in CH)
w("system/topoSetDict", f"""actions (
  {{ name fl; type cellSet; action new; source boxToCell; boxes ({ch}); }}
  {{ name pl; type cellSet; action new; source boxToCell; boxes ((-1 -1 -1) (1 {4 * mm:.9g} 1)); }}
  {{ name pl; type cellSet; action subtract; source cellToCell; sets (fl); }}
  {{ name ti; type cellSet; action new; source boxToCell; boxes ((-1 {4 * mm:.9g} -1) (1 {5 * mm:.9g} 1)); }}
  {{ name ca; type cellSet; action new; source boxToCell; boxes ((-1 {5 * mm:.9g} -1) (1 {5.5 * mm:.9g} 1)); }}
  {{ name co; type cellSet; action new; source cellToCell; sets (fl pl ti ca); }}
  {{ name co; type cellSet; action invert; }}
  {{ name fluid; type cellZoneSet; action new; source setToCellZone; set fl; }}
  {{ name plate; type cellZoneSet; action new; source setToCellZone; set pl; }}
  {{ name tim; type cellZoneSet; action new; source setToCellZone; set ti; }}
  {{ name can; type cellZoneSet; action new; source setToCellZone; set ca; }}
  {{ name core; type cellZoneSet; action new; source setToCellZone; set co; }}
);
""")
for r in ("",) + tuple(f"{s}/" for s in ("fluid",) + SOLIDS):
    w(f"system/{r}decomposeParDict", "numberOfSubdomains 16; method scotch;\n")
w("system/fvSchemes", "ddtSchemes { default steadyState; } gradSchemes { default Gauss linear; } divSchemes { default none; }\n"
  "laplacianSchemes { default Gauss linear corrected; } interpolationSchemes { default linear; } snGradSchemes { default corrected; }\n")
w("system/fvSolution", "solvers { }\n")
w("constant/regionProperties", f"regions ( fluid (fluid) solid ({' '.join(SOLIDS)}) );\n")
w("constant/fluid/thermophysicalProperties", f"""thermoType {{ type heRhoThermo; mixture pureMixture; transport const; thermo hConst;
  equationOfState rhoConst; specie specie; energy sensibleEnthalpy; }}
mixture {{ specie {{ molWeight 100; }} equationOfState {{ rho {p['rho']:.6g}; }}
  thermodynamics {{ Cp {p['cp']:.6g}; Hf 0; }} transport {{ mu {mu:.6g}; Pr {Pr:.6g}; }} }}
""")
for f in ("constant/fluid/g", "constant/g"):
    w(f, "dimensions [0 1 -2 0 0 0 0]; value (0 0 0);\n", cls="uniformDimensionedVectorField")
for f in ("momentumTransport", "turbulenceProperties"):
    w(f"constant/fluid/{f}", "simulationType laminar;\n")
for r, kap, rho, cp in (("plate", K_AL, 2700, 900), ("tim", K_TIM, 2500, 1000), ("can", K_AL, 2700, 900), ("core", K_CORE, 2500, 1000)):
    aniso = isinstance(kap, tuple)
    kap_s = f"({' '.join(str(v) for v in kap)})" if aniso else str(kap)
    cs = "coordinateSystem { type cartesian; origin (0 0 0); rotation { type none; } }\n" if aniso else ""
    w(f"constant/{r}/thermophysicalProperties", f"""thermoType {{ type heSolidThermo; mixture pureMixture; transport {"constAnIso" if aniso else "constIso"}; thermo hConst;
  equationOfState rhoConst; specie specie; energy sensibleEnthalpy; }}
{cs}mixture {{ specie {{ molWeight 50; }} transport {{ kappa {kap_s}; }} thermodynamics {{ Hf 0; Cp {cp}; }}
  equationOfState {{ rho {rho}; }} }}
""")
w("constant/core/fvOptions", f"""coreHeat {{ type scalarSemiImplicitSource; selectionMode all; volumeMode absolute;
  sources {{ h ({QH:.6g} 0); }} }}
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
for r in ("fluid",) + SOLIDS:
    w(f"0.orig/{r}/p", """dimensions [1 -1 -2 0 0 0 0]; internalField uniform 1e5;
boundaryField { ".*" { type calculated; value uniform 1e5; } #includeEtc "caseDicts/setConstraintTypes" }
""", cls="volScalarField")
    km = "fluidThermo" if r == "fluid" else "solidThermo"
    io = (f"inlet {{ type fixedValue; value uniform {T_IN}; }}\n  outlet {{ type inletOutlet; inletValue uniform {T_IN}; value uniform {T_IN}; }}"
          if r == "fluid" else "")
    T0 = T_IN + dict(fluid=1.0, plate=1.3, tim=1.8, can=2.3, core=4.5)[r]   # rough guesses (hand estimate), K above inlet
    w(f"0.orig/{r}/T", f"""dimensions [0 0 0 1 0 0 0]; internalField uniform {T0:.6g};
boundaryField {{ ".*" {{ type zeroGradient; }} {BC}
  "{r}_to_.*" {{ type compressible::turbulentTemperatureCoupledBaffleMixed; Tnbr T; kappaMethod {km}; value uniform {T_IN}; }}
  {io} }}
""", cls="volScalarField")
for r in SOLIDS:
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
pf = lambda reg, patch, op, fld="T": f"type surfaceFieldValue; libs (fieldFunctionObjects); region {reg}; regionType patch; name {patch}; operation {op}; fields ({fld}); writeFields false;"
vf = lambda reg, op: f"type volFieldValue; libs (fieldFunctionObjects); region {reg}; operation {op}; fields (T); writeFields false;"
w("system/controlDict", "application chtMultiRegionSimpleFoam; startFrom latestTime; startTime 0; stopAt endTime; endTime 3000;\n"
  "deltaT 1; writeControl timeStep; writeInterval 1000; purgeWrite 1; writeFormat binary; writePrecision 8; timeFormat general;\n"
  "runTimeModifiable true;\nfunctions {\n"
  + fo("outletT", pf("fluid", "outlet", "weightedAverage") + " weightField phi;")
  + fo("outletPhi", pf("fluid", "outlet", "sum", "phi"))
  + fo("inletP", pf("fluid", "inlet", "areaAverage", "p"))
  + fo("outletP", pf("fluid", "outlet", "areaAverage", "p"))
  + fo("coreTmax", vf("core", "max"))
  + fo("coreTmin", vf("core", "min"))
  + fo("coreTavg", vf("core", "volAverage"))
  + fo("canTmax", vf("can", "max"))
  + fo("canTmin", vf("can", "min"))
  + fo("timTmax", vf("tim", "max"))
  + "".join(f"  sec_{r} {{ type surfaces; libs (sampling); region {r}; writeControl writeTime; surfaceFormat vtk;\n"
            "    formatOptions { vtk { format ascii; legacy true; } } fields (T); interpolationScheme cell;\n"
            f"    surfaces {{ zch {{ type cuttingPlane; planeType pointAndNormal; pointAndNormalDict {{ point (0 0 {5.25 * mm:.9g}); normal (0 0 1); }} interpolate false; }}\n"
            f"               x90 {{ type cuttingPlane; planeType pointAndNormal; pointAndNormalDict {{ point ({0.9 * L + 0.37 * DX:.9g} 0 0); normal (1 0 0); }} interpolate false; }} }} }}\n"
            for r in ("fluid",) + SOLIDS)
  + "}\n")
json.dump(dict(kind=KIND, fluid=FLUID, FF=FF, L=L, zw=ZW, yt=YT, channels=CH, QV=QV, Q_half=QH, T_in=T_IN, k_core=K_CORE, k_tim=K_TIM,
               rho=p["rho"], cp=p["cp"], k=k, mu=mu, Pr=Pr, dx=DX, cells=nx * (ny1 + ny2) * nz), open(os.path.join(case, "case_meta.json"), "w"), indent=1)
regs = " ".join(("fluid",) + SOLIDS)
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
um = QV / (len(CH) * 8 * mm * 2 * mm)
dh = 2 * 8 * 2 / (8 + 2) * mm
print(f"case {case}: {KIND} ({FLUID}), cells {nx}x{ny1 + ny2}x{nz} = {nx * (ny1 + ny2) * nz / 1e6:.2f} M, u {um * 1e3:.1f} mm/s, "
      f"Re_Dh {p['rho'] * um * dh / mu:.1f}, Q {QH:.2f} W per half cell, Pr {Pr:.0f}")
