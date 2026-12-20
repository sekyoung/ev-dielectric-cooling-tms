"""Generate the three BYD Short Blade 2.0 (200S1P) 4.8 C fast-charge CFD cases:

  1. gap_fc   : 1-gap immersion conjugate transient (600 s, chtMultiRegionFoam, Boussinesq buoyancy,
                120 L/min @ 30 C, FF = 0.955, 356.5 W/cell, anisotropic stretched core)
  2. plate_fc : bottom cold-plate conjugate transient (Stage 1 steady flow -> Stage 2 600 s frozenFlow
                chtMultiRegionFoam, 120 L/min @ 30 C, FF = 0.955, 178.25 W half-cell)
  3. row2d_fc : 2-D planar row manifold (51 gaps, 1.5 x 1.5 mm slot porous zone, a2 = 5.0 mm,
                120 L/min fast-charge flow, simpleFoam)

  4. gap_fc_T20 : gap_fc with a 20 C inlet (AC-110 properties at 22 C instead of 32 C; case batt_sb2_gap_fc_T20;
                fast-charge Track 2 check, D73 draft, 11-30)

  5. p150     : gap_fc and plate_fc meshes at the 150 kW drive point (cases batt_sb2_gap_p150, batt_sb2_plate_p150):
                heat, flow, flow fraction and end time read from results/phase1/battery/batt_p150.json
                (calc/phase1/battery/batt_p150.py), AC-110 at the 30 C inlet, 1800 s (12-04). Not part of "all".

  All transient cases use 20 PIMPLE outer correctors (3 until 12-04: 7 % of the fast-charge gap heat unaccounted).

Usage:
  .venv/bin/python tools/phase1/battery/cfd_case_batt_sb2.py <gap_fc|plate_fc|row2d_fc|gap_fc_T20|p150|all>
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)

import json
import math
import os
import sys
from pathlib import Path

ROOT = Path(projpaths.ROOT)
import sys as _sys; _sys.path.insert(0, os.path.join(projpaths.ROOT, "calc")); from cfdpaths import cfd_case  # noqa: E402,E702  (cfd/<topic>/<case>, 11-25)
sys.path.insert(0, str(ROOT / "calc"))
import fluids  # noqa: E402
import batt_manifold as M  # noqa: E402

MM = 1e-3
HDR = "FoamFile {{ version 2.0; format ascii; class {cls}; object {obj}; }}\n"
BC = '#includeEtc "caseDicts/setConstraintTypes"'

# BYD Short Blade 2.0 (200S1P conservative) constants
N_CELLS = 200
N_GAPS = 204           # 4 x 51 layout
W = 429.0 * MM
L = 126.0 * MM
T_CELL = 20.0 * MM
G = 2.0 * MM
PITCH_G = 22.0 * MM
M_CELL = 2.48
CP_CELL = 1420.0
RHO_CELL = M_CELL / (W * L * T_CELL)  # 2293.96 kg/m3
K_PAR = 21.0
K_PERP = 1.15
K_AL = 238.0
K_TIM = 3.0
Q_CELL_FC = (4.8 * 138.0) ** 2 * (1.25 * 0.65e-3)  # 356.49 W/cell
V_FC = 120.0 / 60000.0
FF_FC = 0.955          # MC p50 from results/phase1/battery/batt_manifold_sb2.json
T_IN = 303.15          # 30 C
T_END = 600            # transient end time [s]
N_OUTER = 20           # PIMPLE outer correctors per time step (solid-fluid coupling); 3 lost 3-12 % of the heat (12-04)

P_AC = fluids.ac110(32.0)
RHO_F, CP_F, K_F, MU_F, PR_F = P_AC["rho"], P_AC["cp"], P_AC["k"], P_AC["mu"], P_AC["Pr"]
NU_F = MU_F / RHO_F
BETA_F = fluids.AC110["beta"]


def write_foam(case: Path, rel: str, body: str, cls: str = "dictionary"):
    path = case / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(HDR.format(cls=cls, obj=path.name) + body, encoding="utf-8")


def write_allrun(case: Path, script: str):
    p = case / "Allrun"
    p.write_text(script, encoding="utf-8")
    p.chmod(0o755)
    rp = case / "run_podman.sh"
    rp.write_text(
        '#!/bin/bash\n'
        'CASE="$(cd "$(dirname "$0")" && pwd)"\n'
        'podman run --rm --userns=keep-id --ipc=host -e NP="${NP:-16}" '
        '-v "$CASE":"$CASE" docker.io/opencfd/openfoam-default:2406 bash "$CASE/Allrun" "$@"\n',
        encoding="utf-8",
    )
    rp.chmod(0o755)


def build_gap_fc(case: Path):
    """Case 1: 1-gap immersion transient CHT (600 s, buoyancy-on Boussinesq)."""
    from cfdpaths import guard_case; guard_case(case)  # committed set-up is what ran: CFD_OVERWRITE=1 to replace
    dx, dy, dz = 1.0 * MM, 0.1 * MM, 0.5 * MM
    zh, tc, b_cell = 2.5 * MM, 0.5 * MM, T_CELL / 2.0
    a_st = math.sqrt(K_PAR / K_PERP)
    k_iso = math.sqrt(K_PAR * K_PERP)
    hs = b_cell * a_st
    rho_core_model = RHO_CELL / a_st
    qv = FF_FC * (V_FC / N_GAPS) * (zh / W)
    q3 = Q_CELL_FC / (W * L * T_CELL)
    q_core = q3 * L * zh * b_cell

    n = lambda length, d: max(1, round(length / d))
    nx, nz, nmid, nc = n(L, dx), n(zh, dz), n(G + 2 * tc, dy), 40
    h0 = a_st * 0.1 * MM
    lo, hi = 1.0 + 1e-9, 2.0
    for _ in range(200):
        r = 0.5 * (lo + hi)
        lo, hi = (r, hi) if h0 * (r ** nc - 1) / (r - 1) < hs else (lo, r)
    exp = r ** (nc - 1)
    y0, y1, y2, y3 = -tc - hs, -tc, G + tc, G + tc + hs

    reg = ("fluid", "canA", "canB", "coreA", "coreB")
    write_foam(
        case, "system/blockMeshDict",
        f"convertToMeters 1;\n"
        f"vertices ((0 {y0} 0) ({L} {y0} 0) ({L} {y3} 0) (0 {y3} 0) "
        f"(0 {y0} {zh}) ({L} {y0} {zh}) ({L} {y3} {zh}) (0 {y3} {zh}));\n"
        f"blocks (hex (0 1 2 3 4 5 6 7) ({nx} {2 * nc + nmid} {nz})\n"
        f"  simpleGrading (1 (({hs:.9g} {nc} {1 / exp:.9g}) ({G + 2 * tc:.9g} {nmid} 1) ({hs:.9g} {nc} {exp:.9g})) 1));\n"
        "boundary (\n"
        "  inlet { type patch; faces ((0 4 7 3)); }\n"
        "  outlet { type patch; faces ((1 2 6 5)); }\n"
        "  midA { type wall; faces ((0 1 5 4)); }\n"
        "  midB { type wall; faces ((3 7 6 2)); }\n"
        "  symZ0 { type symmetry; faces ((0 3 2 1)); }\n"
        "  symZ1 { type symmetry; faces ((4 5 6 7)); }\n"
        ");\nmergePatchPairs ();\n",
    )
    write_foam(
        case, "system/topoSetDict",
        f"actions (\n"
        f"  {{ name coreA; type cellSet; action new; source boxToCell; boxes ((-1 -1 -1) (1 {y1:.9g} 1)); }}\n"
        f"  {{ name coreB; type cellSet; action new; source boxToCell; boxes ((-1 {y2:.9g} -1) (1 1 1)); }}\n"
        f"  {{ name canA; type cellSet; action new; source boxToCell; boxes ((-1 {y1:.9g} -1) (1 0.0 1)); }}\n"
        f"  {{ name canA; type cellSet; action subtract; source cellToCell; sets (coreA coreB); }}\n"
        f"  {{ name canB; type cellSet; action new; source boxToCell; boxes ((-1 {G:.9g} -1) (1 {y2:.9g} 1)); }}\n"
        f"  {{ name canB; type cellSet; action subtract; source cellToCell; sets (coreA coreB); }}\n"
        f"  {{ name fl; type cellSet; action new; source cellToCell; sets (canA canB coreA coreB); }}\n"
        f"  {{ name fl; type cellSet; action invert; }}\n"
        f"  {{ name fluid; type cellZoneSet; action new; source setToCellZone; set fl; }}\n"
        f"  {{ name canA; type cellZoneSet; action new; source setToCellZone; set canA; }}\n"
        f"  {{ name canB; type cellZoneSet; action new; source setToCellZone; set canB; }}\n"
        f"  {{ name coreA; type cellZoneSet; action new; source setToCellZone; set coreA; }}\n"
        f"  {{ name coreB; type cellZoneSet; action new; source setToCellZone; set coreB; }}\n"
        ");\n",
    )
    for r_ in ("",) + tuple(f"{x}/" for x in reg):
        write_foam(case, f"system/{r_}decomposeParDict", "numberOfSubdomains 16; method scotch;\n")

    write_foam(
        case, "system/fvSchemes",
        "ddtSchemes { default Euler; } gradSchemes { default Gauss linear; } divSchemes { default none; }\n"
        "laplacianSchemes { default Gauss linear corrected; } interpolationSchemes { default linear; } snGradSchemes { default corrected; }\n",
    )
    write_foam(case, "system/fvSolution", f"PIMPLE {{ nOuterCorrectors {N_OUTER}; }}\n")
    write_foam(
        case, "system_s1/fvSchemes",
        "ddtSchemes { default steadyState; } gradSchemes { default Gauss linear; } divSchemes { default none; }\n"
        "laplacianSchemes { default Gauss linear corrected; } interpolationSchemes { default linear; } snGradSchemes { default corrected; }\n",
    )
    write_foam(case, "system_s1/fvSolution", "SIMPLE { }\n")
    write_foam(
        case, "system_s1/controlDict",
        "application chtMultiRegionSimpleFoam; startFrom latestTime; startTime 0; stopAt endTime; endTime 200;\n"
        "deltaT 1; writeControl timeStep; writeInterval 200; purgeWrite 1; writeFormat ascii; writePrecision 8;\n",
    )
    write_foam(case, "constant/regionProperties", "regions ( fluid (fluid) solid (canA canB coreA coreB) );\n")
    write_foam(
        case, "constant/fluid/thermophysicalProperties",
        "thermoType { type heRhoThermo; mixture pureMixture; transport const; thermo hConst;\n"
        "  equationOfState rhoConst; specie specie; energy sensibleEnthalpy; }\n"
        f"mixture {{ specie {{ molWeight 200; }} equationOfState {{ rho {RHO_F:.6g}; }}\n"
        f"  thermodynamics {{ Cp {CP_F:.6g}; Hf 0; }} transport {{ mu {MU_F:.6g}; Pr {PR_F:.6g}; }} }}\n",
    )
    for gpath in ("constant/fluid/g", "constant/g"):
        write_foam(case, gpath, "dimensions [0 1 -2 0 0 0 0]; value (0 0 0);\n", cls="uniformDimensionedVectorField")
    for fn in ("momentumTransport", "turbulenceProperties"):
        write_foam(case, f"constant/fluid/{fn}", "simulationType laminar;\n")

    for r_ in ("canA", "canB", "coreA", "coreB"):
        is_can = r_.startswith("can")
        kap = K_AL if is_can else k_iso
        cp_s = 900.0 if is_can else CP_CELL
        rho_s = 2700.0 if is_can else rho_core_model
        write_foam(
            case, f"constant/{r_}/thermophysicalProperties",
            "thermoType { type heSolidThermo; mixture pureMixture; transport constIso; thermo hConst;\n"
            "  equationOfState rhoConst; specie specie; energy sensibleEnthalpy; }\n"
            f"mixture {{ specie {{ molWeight 50; }} transport {{ kappa {kap:.6g}; }} thermodynamics {{ Hf 0; Cp {cp_s:.6g}; }}\n"
            f"  equationOfState {{ rho {rho_s:.6g}; }} }}\n",
        )
    for r_ in ("coreA", "coreB"):
        write_foam(
            case, f"constant/{r_}/fvOptions",
            f"coreHeat {{ type scalarSemiImplicitSource; selectionMode all; volumeMode absolute;\n"
            f"  sources {{ h ({q_core:.6g} 0); }} }}\n",
        )

    write_foam(
        case, "0.orig/fluid/U",
        f"dimensions [0 1 -1 0 0 0 0]; internalField uniform (0 0 0);\n"
        f"boundaryField {{ \".*\" {{ type noSlip; }} {BC}\n"
        f"  inlet {{ type flowRateInletVelocity; volumetricFlowRate {qv:.6g}; value uniform (0 0 0); }}\n"
        f"  outlet {{ type inletOutlet; inletValue uniform (0 0 0); value uniform (0 0 0); }} }}\n",
        cls="volVectorField",
    )
    write_foam(
        case, "0.orig/fluid/p_rgh",
        "dimensions [1 -1 -2 0 0 0 0]; internalField uniform 1e5;\n"
        f"boundaryField {{ \".*\" {{ type fixedFluxPressure; value uniform 1e5; }} {BC}\n"
        "  outlet { type fixedValue; value uniform 1e5; } }\n",
        cls="volScalarField",
    )
    for r_ in reg:
        write_foam(
            case, f"0.orig/{r_}/p",
            "dimensions [1 -1 -2 0 0 0 0]; internalField uniform 1e5;\n"
            f"boundaryField {{ \".*\" {{ type calculated; value uniform 1e5; }} {BC} }}\n",
            cls="volScalarField",
        )
        km = "fluidThermo" if r_ == "fluid" else "solidThermo"
        io = (f"inlet {{ type fixedValue; value uniform {T_IN}; }}\n  outlet {{ type inletOutlet; inletValue uniform {T_IN}; value uniform {T_IN}; }}"
              if r_ == "fluid" else "")
        write_foam(
            case, f"0.orig/{r_}/T",
            f"dimensions [0 0 0 1 0 0 0]; internalField uniform {T_IN};\n"
            f"boundaryField {{ \".*\" {{ type zeroGradient; }} {BC}\n"
            f"  \"{r_}_to_.*\" {{ type compressible::turbulentTemperatureCoupledBaffleMixed; Tnbr T; kappaMethod {km}; value uniform {T_IN}; }}\n"
            f"  {io} }}\n",
            cls="volScalarField",
        )

    for r_ in ("canA", "canB", "coreA", "coreB"):
        write_foam(
            case, f"system/{r_}/fvSchemes",
            "ddtSchemes { default Euler; }\ngradSchemes { default Gauss linear; }\ndivSchemes { default none; }\n"
            "laplacianSchemes { default Gauss linear corrected; }\ninterpolationSchemes { default linear; }\nsnGradSchemes { default corrected; }\n",
        )
        write_foam(
            case, f"system/{r_}/fvSolution",
            "solvers { \"h.*\" { solver PCG; preconditioner DIC; tolerance 1e-12; relTol 0; maxIter 5000; } }\n"
            "PIMPLE { nNonOrthogonalCorrectors 0; }\nSIMPLE { nNonOrthogonalCorrectors 0; }\n",
        )
        write_foam(
            case, f"system_s1/{r_}/fvSchemes",
            "ddtSchemes { default steadyState; }\ngradSchemes { default Gauss linear; }\ndivSchemes { default none; }\n"
            "laplacianSchemes { default Gauss linear corrected; }\ninterpolationSchemes { default linear; }\nsnGradSchemes { default corrected; }\n",
        )
        write_foam(
            case, f"system_s1/{r_}/fvSolution",
            "solvers { \"h.*\" { solver PCG; preconditioner DIC; tolerance 1e-12; relTol 0; maxIter 5000; } }\n"
            "SIMPLE { nNonOrthogonalCorrectors 0; }\n",
        )
    write_foam(
        case, "system/fluid/fvSchemes",
        "ddtSchemes { default Euler; }\ngradSchemes { default Gauss linear; }\n"
        "divSchemes { default none; div(phi,U) Gauss upwind; div(phi,h) Gauss upwind;\n"
        "  div(phi,K) Gauss upwind; div(((rho*nuEff)*dev2(T(grad(U))))) Gauss linear; }\n"
        "laplacianSchemes { default Gauss linear corrected; }\ninterpolationSchemes { default linear; }\nsnGradSchemes { default corrected; }\n",
    )
    write_foam(
        case, "system/fluid/fvSolution",
        "solvers {\n"
        "  \"rho.*\" { solver PCG; preconditioner DIC; tolerance 1e-8; relTol 0; }\n"
        "  \"p_rgh.*\" { solver GAMG; smoother GaussSeidel; tolerance 1e-8; relTol 0; maxIter 200; }\n"
        "  \"U.*\" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-10; relTol 0; }\n"
        "  \"h.*\" { solver PBiCGStab; preconditioner DILU; tolerance 1e-12; relTol 0; maxIter 2000; }\n"
        "}\n"
        "PIMPLE { frozenFlow true; momentumPredictor yes; nCorrectors 1; nNonOrthogonalCorrectors 0; }\n"
        "relaxationFactors { equations { U 0.7; h 1; } fields { p_rgh 0.7; } }\n",
    )
    write_foam(
        case, "system_s1/fluid/fvSchemes",
        "ddtSchemes { default steadyState; }\ngradSchemes { default Gauss linear; }\n"
        "divSchemes { default none; div(phi,U) bounded Gauss linearUpwind grad(U); div(phi,h) bounded Gauss upwind;\n"
        "  div(phi,K) bounded Gauss upwind; div(((rho*nuEff)*dev2(T(grad(U))))) Gauss linear; }\n"
        "laplacianSchemes { default Gauss linear corrected; }\ninterpolationSchemes { default linear; }\nsnGradSchemes { default corrected; }\n",
    )
    write_foam(
        case, "system_s1/fluid/fvSolution",
        "solvers {\n"
        "  rho { solver PCG; preconditioner DIC; tolerance 1e-8; relTol 0; }\n"
        "  p_rgh { solver GAMG; smoother GaussSeidel; tolerance 1e-7; relTol 0.01; maxIter 200; }\n"
        "  U { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-12; relTol 0.05; }\n"
        "  h { solver PBiCGStab; preconditioner DILU; tolerance 1e-12; relTol 0; maxIter 2000; }\n"
        "}\n"
        "SIMPLE { momentumPredictor yes; nNonOrthogonalCorrectors 0; }\n"
        "relaxationFactors { fields { rho 1; p_rgh 0.7; } equations { U 0.7; h 0.0; } }\n",
    )
    for fn in ("blockMeshDict", "topoSetDict", "decomposeParDict"):
        write_foam(case, f"system_s1/{fn}", (case / f"system/{fn}").read_text(encoding="utf-8").split("\n", 1)[1])
    for r_ in reg:
        write_foam(case, f"system_s1/{r_}/decomposeParDict", "numberOfSubdomains 16; method scotch;\n")

    fo = lambda name, body: f"  {name} {{ {body} writeControl timeStep; writeInterval 10; log true; }}\n"
    pf = lambda reg_, patch, op, fld="T": f"type surfaceFieldValue; libs (fieldFunctionObjects); region {reg_}; regionType patch; name {patch}; operation {op}; fields ({fld}); writeFields false;"
    vf = lambda reg_, op: f"type volFieldValue; libs (fieldFunctionObjects); region {reg_}; operation {op}; fields (T); writeFields false;"
    planes = "".join(
        f"  sec_{r_} {{ type surfaces; libs (sampling); region {r_}; writeControl writeTime; surfaceFormat vtk;\n"
        "    formatOptions { vtk { format ascii; legacy true; } } fields (T); interpolationScheme cell;\n"
        f"    surfaces {{ zmid {{ type cuttingPlane; planeType pointAndNormal; pointAndNormalDict {{ point (0 0 {zh / 2:.9g}); normal (0 0 1); }} interpolate false; }}\n"
        f"               x90 {{ type cuttingPlane; planeType pointAndNormal; pointAndNormalDict {{ point ({0.9 * L + 0.37 * dx:.9g} 0 0); normal (1 0 0); }} interpolate false; }} }} }}\n"
        for r_ in reg
    )
    write_foam(
        case, "system/controlDict",
        "application chtMultiRegionFoam; startFrom latestTime; startTime 0; stopAt endTime; endTime " f"{T_END};\n"
        "deltaT 1.0; adjustTimeStep no; writeControl runTime; writeInterval " f"{T_END}; purgeWrite 1;\n"
        "writeFormat binary; writePrecision 8; timeFormat general; runTimeModifiable true;\nfunctions {\n"
        + fo("outletT", pf("fluid", "outlet", "weightedAverage") + " weightField phi;")
        + fo("outletPhi", pf("fluid", "outlet", "sum", "phi"))
        + fo("inletP", pf("fluid", "inlet", "areaAverage", "p"))
        + fo("outletP", pf("fluid", "outlet", "areaAverage", "p"))
        + fo("faceATmax", pf("canA", "canA_to_coreA", "max"))
        + fo("faceAT", pf("canA", "canA_to_coreA", "areaAverage"))
        + fo("coreATmax", vf("coreA", "max"))
        + fo("coreATmin", vf("coreA", "min"))
        + fo("coreATavg", vf("coreA", "volAverage"))
        + planes + "}\n",
    )
    json.dump(
        dict(kind="SB2_P2_FC", transient=True, t_end=float(T_END), gap=G, fins=False, FF=FF_FC,
             W=W, L=L, zh=zh, t_can=tc, k_in=K_PAR, k_th=K_PERP, a_stretch=a_st, k_iso=k_iso,
             core_half_true=b_cell, core_half_model=hs, rho_core_true=RHO_CELL, rho_core_model=rho_core_model,
             cp_core=CP_CELL, q3=q3, Q_core=q_core, QV=qv, T_in=T_IN, rho=RHO_F, cp=CP_F, k=K_F,
             mu=MU_F, Pr=PR_F, dx=dx, dy=dy, dz=dz, cells=nx * (2 * nc + nmid) * nz, grading_exp=exp),
        (case / "case_meta.json").open("w"), indent=1,
    )
    write_allrun(
        case,
        "#!/bin/bash\nsource /usr/lib/openfoam/openfoam2406/etc/bashrc\ncd \"$(dirname \"$0\")\"\nset -e\n"
        "NP=${NP:-16}\n"
        "mv system system_s2 && cp -r system_s1 system\n"
        "mv constant/coreA/fvOptions constant/coreA/fvOptions.off && mv constant/coreB/fvOptions constant/coreB/fvOptions.off\n"
        "for r in system/decomposeParDict system/*/decomposeParDict; do sed -i \"s/numberOfSubdomains [0-9]*/numberOfSubdomains $NP/\" $r; done\n"
        "blockMesh > log.blockMesh 2>&1\n"
        "topoSet > log.topoSet 2>&1\n"
        "splitMeshRegions -cellZonesOnly -overwrite > log.splitMeshRegions 2>&1\n"
        "rm -rf 0 && cp -r 0.orig 0\n"
        "for r in " + " ".join(reg) + "; do checkMesh -region $r > log.checkMesh.$r 2>&1 || true; done\n"
        "decomposePar -allRegions -force > log.decomposePar.s1 2>&1\n"
        "for p in processor*; do cp constant/g $p/constant/; done\n"
        "mpirun -np $NP --use-hwthread-cpus chtMultiRegionSimpleFoam -parallel > log.cht.s1 2>&1\n"
        "reconstructPar -allRegions -time 200 > log.reconstructPar 2>&1\n"
        "rm -rf processor* 0 && cp -r 0.orig 0\n"
        "cp 200/fluid/U 200/fluid/phi 200/fluid/p 200/fluid/p_rgh 0/fluid/\n"
        "rm -rf 200 system && mv system_s2 system\n"
        "mv constant/coreA/fvOptions.off constant/coreA/fvOptions && mv constant/coreB/fvOptions.off constant/coreB/fvOptions\n"
        "for r in system/decomposeParDict system/*/decomposeParDict; do sed -i \"s/numberOfSubdomains [0-9]*/numberOfSubdomains $NP/\" $r; done\n"
        "decomposePar -allRegions -force > log.decomposePar 2>&1\n"
        "for p in processor*; do cp constant/g $p/constant/; done\n"
        "mpirun -np $NP --use-hwthread-cpus chtMultiRegionFoam -parallel > log.cht 2>&1\n"
        "echo DONE\n",
    )
    print(f"Built {case}: {nx}x{2*nc+nmid}x{nz} = {nx*(2*nc+nmid)*nz/1e3:.1f}k cells, Q_core={q_core:.4f} W")


def build_plate_fc(case: Path):
    """Case 2: 4.8 C bottom cold plate (Stage 1 steady flow -> Stage 2 600 s frozenFlow transient CHT)."""
    from cfdpaths import guard_case; guard_case(case)  # committed set-up is what ran: CFD_OVERWRITE=1 to replace
    dx, zw, yt = 3.0 * MM, T_CELL / 2.0, 5.5 * MM + L  # 10 mm half-thickness, 131.5 mm height
    ch = [(1.0 * MM, 4.0 * MM), (6.0 * MM, 9.0 * MM)]  # two 3x2 mm channels per half cell
    qv = FF_FC * (V_FC / N_CELLS) / 2.0
    qh = Q_CELL_FC / 2.0
    nx, nz = round(L / (1.0 * MM)) if False else round(W / dx), round(zw / (0.5 * MM))  # L_plate = W = 429 mm
    ny1, ny2 = 22, 50
    solids = ("plate", "tim", "can", "core")
    reg = ("fluid",) + solids

    write_foam(
        case, "system/blockMeshDict",
        f"convertToMeters 1;\n"
        f"vertices ((0 0 0) ({W} 0 0) ({W} {yt} 0) (0 {yt} 0) (0 0 {zw}) ({W} 0 {zw}) ({W} {yt} {zw}) (0 {yt} {zw}));\n"
        f"blocks (hex (0 1 2 3 4 5 6 7) ({nx} {ny1 + ny2} {nz}) simpleGrading (1 ((5.5 {ny1} 1) ({L * 1e3:.9g} {ny2} 1)) 1));\n"
        "boundary (\n"
        "  inlet { type patch; faces ((0 4 7 3)); }\n"
        "  outlet { type patch; faces ((1 2 6 5)); }\n"
        "  bottom { type wall; faces ((0 1 5 4)); }\n"
        "  top { type wall; faces ((3 7 6 2)); }\n"
        "  symZ0 { type symmetry; faces ((0 3 2 1)); }\n"
        "  symZ1 { type symmetry; faces ((4 5 6 7)); }\n"
        ");\nmergePatchPairs ();\n",
    )
    ch_boxes = " ".join(f"(-1 {1*MM:.9g} {a:.9g}) (1 {3*MM:.9g} {b:.9g})" for a, b in ch)
    write_foam(
        case, "system/topoSetDict",
        f"actions (\n"
        f"  {{ name fl; type cellSet; action new; source boxToCell; boxes ({ch_boxes}); }}\n"
        f"  {{ name pl; type cellSet; action new; source boxToCell; boxes ((-1 -1 -1) (1 {4*MM:.9g} 1)); }}\n"
        "  { name pl; type cellSet; action subtract; source cellToCell; sets (fl); }\n"
        f"  {{ name ti; type cellSet; action new; source boxToCell; boxes ((-1 {4*MM:.9g} -1) (1 {5*MM:.9g} 1)); }}\n"
        f"  {{ name ca; type cellSet; action new; source boxToCell; boxes ((-1 {5*MM:.9g} -1) (1 {5.5*MM:.9g} 1)); }}\n"
        "  { name co; type cellSet; action new; source cellToCell; sets (fl pl ti ca); }\n"
        "  { name co; type cellSet; action invert; }\n"
        "  { name fluid; type cellZoneSet; action new; source setToCellZone; set fl; }\n"
        "  { name plate; type cellZoneSet; action new; source setToCellZone; set pl; }\n"
        "  { name tim; type cellZoneSet; action new; source setToCellZone; set ti; }\n"
        "  { name can; type cellZoneSet; action new; source setToCellZone; set ca; }\n"
        "  { name core; type cellZoneSet; action new; source setToCellZone; set co; }\n"
        ");\n",
    )
    for r_ in ("",) + tuple(f"{x}/" for x in reg):
        write_foam(case, f"system/{r_}decomposeParDict", "numberOfSubdomains 16; method scotch;\n")

    write_foam(case, "constant/regionProperties", f"regions ( fluid (fluid) solid ({' '.join(solids)}) );\n")
    write_foam(
        case, "constant/fluid/thermophysicalProperties",
        "thermoType { type heRhoThermo; mixture pureMixture; transport const; thermo hConst;\n"
        "  equationOfState rhoConst; specie specie; energy sensibleEnthalpy; }\n"
        f"mixture {{ specie {{ molWeight 100; }} equationOfState {{ rho {RHO_F:.6g}; }}\n"
        f"  thermodynamics {{ Cp {CP_F:.6g}; Hf 0; }} transport {{ mu {MU_F:.6g}; Pr {PR_F:.6g}; }} }}\n",
    )
    for gpath in ("constant/fluid/g", "constant/g"):
        write_foam(case, gpath, "dimensions [0 1 -2 0 0 0 0]; value (0 0 0);\n", cls="uniformDimensionedVectorField")
    for fn in ("momentumTransport", "turbulenceProperties"):
        write_foam(case, f"constant/fluid/{fn}", "simulationType laminar;\n")
    for r_, kap, rho_s, cp_s in (("plate", K_AL, 2700.0, 900.0), ("tim", K_TIM, 2500.0, 1000.0),
                                 ("can", K_AL, 2700.0, 900.0), ("core", K_PAR, RHO_CELL, CP_CELL)):
        write_foam(
            case, f"constant/{r_}/thermophysicalProperties",
            "thermoType { type heSolidThermo; mixture pureMixture; transport constIso; thermo hConst;\n"
            "  equationOfState rhoConst; specie specie; energy sensibleEnthalpy; }\n"
            f"mixture {{ specie {{ molWeight 50; }} transport {{ kappa {kap:.6g}; }} thermodynamics {{ Hf 0; Cp {cp_s:.6g}; }}\n"
            f"  equationOfState {{ rho {rho_s:.6g}; }} }}\n",
        )
    write_foam(
        case, "constant/core/fvOptions",
        f"coreHeat {{ type scalarSemiImplicitSource; selectionMode all; volumeMode absolute;\n"
        f"  sources {{ h ({qh:.6g} 0); }} }}\n",
    )

    write_foam(
        case, "0.orig/fluid/U",
        f"dimensions [0 1 -1 0 0 0 0]; internalField uniform (0 0 0);\n"
        f"boundaryField {{ \".*\" {{ type noSlip; }} {BC}\n"
        f"  inlet {{ type flowRateInletVelocity; volumetricFlowRate {qv:.6g}; value uniform (0 0 0); }}\n"
        f"  outlet {{ type inletOutlet; inletValue uniform (0 0 0); value uniform (0 0 0); }} }}\n",
        cls="volVectorField",
    )
    write_foam(
        case, "0.orig/fluid/p_rgh",
        "dimensions [1 -1 -2 0 0 0 0]; internalField uniform 1e5;\n"
        f"boundaryField {{ \".*\" {{ type fixedFluxPressure; value uniform 1e5; }} {BC}\n"
        "  outlet { type fixedValue; value uniform 1e5; } }\n",
        cls="volScalarField",
    )
    for r_ in reg:
        write_foam(
            case, f"0.orig/{r_}/p",
            "dimensions [1 -1 -2 0 0 0 0]; internalField uniform 1e5;\n"
            f"boundaryField {{ \".*\" {{ type calculated; value uniform 1e5; }} {BC} }}\n",
            cls="volScalarField",
        )
        km = "fluidThermo" if r_ == "fluid" else "solidThermo"
        io = (f"inlet {{ type fixedValue; value uniform {T_IN}; }}\n  outlet {{ type inletOutlet; inletValue uniform {T_IN}; value uniform {T_IN}; }}"
              if r_ == "fluid" else "")
        write_foam(
            case, f"0.orig/{r_}/T",
            f"dimensions [0 0 0 1 0 0 0]; internalField uniform {T_IN};\n"
            f"boundaryField {{ \".*\" {{ type zeroGradient; }} {BC}\n"
            f"  \"{r_}_to_.*\" {{ type compressible::turbulentTemperatureCoupledBaffleMixed; Tnbr T; kappaMethod {km}; value uniform {T_IN}; }}\n"
            f"  {io} }}\n",
            cls="volScalarField",
        )

    # Stage 1 (steady hydrodynamics) vs Stage 2 (600 s frozenFlow transient) system directories
    for stage, ddt, frozen in (("system_s1", "steadyState", "false"), ("system", "Euler", "true")):
        write_foam(
            case, f"{stage}/fvSchemes",
            f"ddtSchemes {{ default {ddt}; }} gradSchemes {{ default Gauss linear; }} divSchemes {{ default none; }}\n"
            "laplacianSchemes { default Gauss linear corrected; } interpolationSchemes { default linear; } snGradSchemes { default corrected; }\n",
        )
        write_foam(case, f"{stage}/fvSolution", f"PIMPLE {{ nOuterCorrectors {N_OUTER}; }}\n")
        for r_ in solids:
            write_foam(
                case, f"{stage}/{r_}/fvSchemes",
                f"ddtSchemes {{ default {ddt}; }}\ngradSchemes {{ default Gauss linear; }}\ndivSchemes {{ default none; }}\n"
                "laplacianSchemes { default Gauss linear corrected; }\ninterpolationSchemes { default linear; }\nsnGradSchemes { default corrected; }\n",
            )
            write_foam(
                case, f"{stage}/{r_}/fvSolution",
                "solvers { \"h.*\" { solver PCG; preconditioner DIC; tolerance 1e-12; relTol 0; maxIter 5000; } }\n"
                "SIMPLE { nNonOrthogonalCorrectors 0; }\nPIMPLE { nNonOrthogonalCorrectors 0; }\n",
            )
        div_prefix = "bounded " if ddt == "steadyState" else ""
        write_foam(
            case, f"{stage}/fluid/fvSchemes",
            f"ddtSchemes {{ default {ddt}; }}\ngradSchemes {{ default Gauss linear; }}\n"
            f"divSchemes {{ default none; div(phi,U) {div_prefix}Gauss linearUpwind grad(U); div(phi,h) {div_prefix}Gauss linearUpwind grad(h);\n"
            f"  div(phi,K) {div_prefix}Gauss upwind; div(((rho*nuEff)*dev2(T(grad(U))))) Gauss linear; }}\n"
            "laplacianSchemes { default Gauss linear corrected; }\ninterpolationSchemes { default linear; }\nsnGradSchemes { default corrected; }\n",
        )
        write_foam(
            case, f"{stage}/fluid/fvSolution",
            "solvers {\n"
            "  \"rho.*\" { solver PCG; preconditioner DIC; tolerance 1e-8; relTol 0; }\n"
            "  \"p_rgh.*\" { solver GAMG; smoother GaussSeidel; tolerance 1e-7; relTol 0.01; maxIter 200; }\n"
            "  \"U.*\" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-10; relTol 0.01; }\n"
            "  \"h.*\" { solver PBiCGStab; preconditioner DILU; tolerance 1e-12; relTol 0; maxIter 2000; }\n"
            "}\n"
            "SIMPLE { momentumPredictor yes; nNonOrthogonalCorrectors 0; }\n"
            "relaxationFactors { fields { rho 1; p_rgh 0.7; } equations { U 0.7; h 1; } }\n"
            f"PIMPLE {{ frozenFlow {frozen}; momentumPredictor yes; nCorrectors 1; nNonOrthogonalCorrectors 0; }}\n",
        )

    # Copy blockMeshDict, topoSetDict, decomposeParDict into system_s1 as well
    for fn in ("blockMeshDict", "topoSetDict", "decomposeParDict"):
        write_foam(case, f"system_s1/{fn}", (case / f"system/{fn}").read_text(encoding="utf-8").split("\n", 1)[1])
    for r_ in reg:
        write_foam(case, f"system_s1/{r_}/decomposeParDict", "numberOfSubdomains 16; method scotch;\n")

    write_foam(
        case, "system_s1/controlDict",
        "application chtMultiRegionSimpleFoam; startFrom latestTime; startTime 0; stopAt endTime; endTime 400;\n"
        "deltaT 1; writeControl timeStep; writeInterval 400; purgeWrite 1; writeFormat ascii; writePrecision 8;\n"
        "functions {\n"
        "  inletP { type surfaceFieldValue; libs (fieldFunctionObjects); region fluid; regionType patch; name inlet; operation areaAverage; fields (p); writeFields false; writeControl timeStep; writeInterval 100; log true; }\n"
        "  outletP { type surfaceFieldValue; libs (fieldFunctionObjects); region fluid; regionType patch; name outlet; operation areaAverage; fields (p); writeFields false; writeControl timeStep; writeInterval 100; log true; }\n"
        "}\n",
    )

    fo = lambda name, body: f"  {name} {{ {body} writeControl timeStep; writeInterval 10; log true; }}\n"
    pf = lambda reg_, patch, op, fld="T": f"type surfaceFieldValue; libs (fieldFunctionObjects); region {reg_}; regionType patch; name {patch}; operation {op}; fields ({fld}); writeFields false;"
    vf = lambda reg_, op: f"type volFieldValue; libs (fieldFunctionObjects); region {reg_}; operation {op}; fields (T); writeFields false;"
    planes = "".join(
        f"  sec_{r_} {{ type surfaces; libs (sampling); region {r_}; writeControl writeTime; surfaceFormat vtk;\n"
        "    formatOptions { vtk { format ascii; legacy true; } } fields (T); interpolationScheme cell;\n"
        f"    surfaces {{ zch {{ type cuttingPlane; planeType pointAndNormal; pointAndNormalDict {{ point (0 0 {2.5 * MM:.9g}); normal (0 0 1); }} interpolate false; }}\n"
        f"               x90 {{ type cuttingPlane; planeType pointAndNormal; pointAndNormalDict {{ point ({0.9 * W + 0.37 * dx:.9g} 0 0); normal (1 0 0); }} interpolate false; }} }} }}\n"
        for r_ in reg
    )
    write_foam(
        case, "system/controlDict",
        "application chtMultiRegionFoam; startFrom latestTime; startTime 0; stopAt endTime; endTime " f"{T_END};\n"
        "deltaT 1.0; adjustTimeStep no; writeControl runTime; writeInterval " f"{T_END}; purgeWrite 1;\n"
        "writeFormat binary; writePrecision 8; timeFormat general; runTimeModifiable true;\nfunctions {\n"
        + fo("outletT", pf("fluid", "outlet", "weightedAverage") + " weightField phi;")
        + fo("outletPhi", pf("fluid", "outlet", "sum", "phi"))
        + fo("inletP", pf("fluid", "inlet", "areaAverage", "p"))
        + fo("outletP", pf("fluid", "outlet", "areaAverage", "p"))
        + fo("coreTmax", vf("core", "max"))
        + fo("coreTmin", vf("core", "min"))
        + fo("coreTavg", vf("core", "volAverage"))
        + fo("canTmax", vf("can", "max"))
        + fo("timTmax", vf("tim", "max"))
        + planes + "}\n",
    )
    json.dump(
        dict(kind="SB2_CPA_FC", transient=True, t_end=float(T_END), fluid="AC-110", FF=FF_FC,
             L=W, zw=zw, yt=yt, channels=ch, QV=qv, Q_half=qh, T_in=T_IN,
             k_core=K_PAR, k_tim=K_TIM, rho=RHO_F, cp=CP_F, k=K_F, mu=MU_F, Pr=PR_F,
             dx=dx, cells=nx * (ny1 + ny2) * nz),
        (case / "case_meta.json").open("w"), indent=1,
    )
    write_allrun(
        case,
        "#!/bin/bash\nsource /usr/lib/openfoam/openfoam2406/etc/bashrc\ncd \"$(dirname \"$0\")\"\nset -e\n"
        "NP=${NP:-16}\n"
        "mv system system_s2 && cp -r system_s1 system\n"
        "for r in system/decomposeParDict system/*/decomposeParDict; do sed -i \"s/numberOfSubdomains [0-9]*/numberOfSubdomains $NP/\" $r; done\n"
        "blockMesh > log.blockMesh 2>&1\n"
        "topoSet > log.topoSet 2>&1\n"
        "splitMeshRegions -cellZonesOnly -overwrite > log.splitMeshRegions 2>&1\n"
        "rm -rf 0 && cp -r 0.orig 0\n"
        "for r in " + " ".join(reg) + "; do checkMesh -region $r > log.checkMesh.$r 2>&1 || true; done\n"
        "decomposePar -allRegions -force > log.decomposePar.s1 2>&1\n"
        "mpirun -np $NP --use-hwthread-cpus chtMultiRegionSimpleFoam -parallel > log.cht.s1 2>&1\n"
        "reconstructPar -allRegions -time 400 > log.reconstructPar 2>&1\n"
        "rm -rf processor* 0 && cp -r 0.orig 0\n"
        "cp 400/fluid/U 400/fluid/phi 400/fluid/p 400/fluid/p_rgh 0/fluid/\n"
        "rm -rf 400 system && mv system_s2 system\n"
        "for r in system/decomposeParDict system/*/decomposeParDict; do sed -i \"s/numberOfSubdomains [0-9]*/numberOfSubdomains $NP/\" $r; done\n"
        "decomposePar -allRegions -force > log.decomposePar 2>&1\n"
        "for p in processor*; do cp constant/g $p/constant/; done\n"
        "mpirun -np $NP --use-hwthread-cpus chtMultiRegionFoam -parallel > log.cht 2>&1\n"
        "echo DONE\n",
    )
    print(f"Built {case}: {nx}x{ny1+ny2}x{nz} = {nx*(ny1+ny2)*nz/1e3:.1f}k cells, QV={qv:.3e}, Q_half={qh:.2f} W")


def build_row2d_fc(case: Path):
    """Case 3: 2-D planar row manifold for chosen 4x51 design (1.5x1.5 mm slots, 120 L/min)."""
    from cfdpaths import guard_case; guard_case(case)  # committed set-up is what ran: CFD_OVERWRITE=1 to replace
    n_gaps = 51
    a2 = 5.0 * MM
    dz = 1.0 * MM
    b_sl, s_sl, cd, t_sl, lp = 1.5 * MM, 1.5 * MM, M.NOM["cd"], M.T_SLOT, 2.0 * MM
    a_s = b_sl * s_sl
    fre = float(M.fre_rect(min(b_sl, s_sl) / max(b_sl, s_sl)))  # 56.91 for 1:1 square slot
    f_por = (G * W / (a_s * cd)) ** 2 / lp
    d_por = (fre / 2.0) * t_sl * G * W / ((2 * b_sl * s_sl / (b_sl + s_sl)) ** 2 * a_s * lp)
    q2 = (V_FC / 4.0) / W * dz

    xs, xcells = [0.0], []
    for i in range(n_gaps):
        x0 = i * PITCH_G + (PITCH_G - G) / 2.0
        xs += [x0, x0 + G]
        xcells += [round((PITCH_G - G) / 2.0 / MM) if i == 0 else round((PITCH_G - G) / MM), 8]
    xs.append(n_gaps * PITCH_G)
    xcells.append(round((PITCH_G - G) / 2.0 / MM))
    ys = [0.0, a2, a2 + 5 * MM, a2 + L - 5 * MM, a2 + L, 2 * a2 + L]
    ycells = [round(a2 / (0.2 * MM)), 20, 46, 20, round(a2 / (0.2 * MM))]
    nx = len(xs)
    vid = lambda i, j, k: (j * nx + i) * 2 + k
    verts = [f"({x:.9g} {y:.9g} {z:.9g})" for y in ys for x in xs for z in (0.0, dz)]
    blocks, front, inlet, outlet = [], [], [], []
    for j in range(len(ys) - 1):
        for i in range(nx - 1):
            is_gap = i % 2 == 1
            if j in (1, 2, 3) and not is_gap:
                continue
            v = [vid(i, j, 0), vid(i + 1, j, 0), vid(i + 1, j + 1, 0), vid(i, j + 1, 0),
                 vid(i, j, 1), vid(i + 1, j, 1), vid(i + 1, j + 1, 1), vid(i, j + 1, 1)]
            blocks.append(f"hex ({' '.join(map(str, v))}) ({xcells[i]} {ycells[j]} 1) simpleGrading (1 1 1)")
            front.append(f"({v[0]} {v[3]} {v[2]} {v[1]})")
            front.append(f"({v[4]} {v[5]} {v[6]} {v[7]})")
            if i == 0 and j == 0:
                inlet.append(f"({v[0]} {v[4]} {v[7]} {v[3]})")
            if i == nx - 2 and j == len(ys) - 2:
                outlet.append(f"({v[1]} {v[2]} {v[6]} {v[5]})")

    write_foam(
        case, "system/blockMeshDict",
        "convertToMeters 1;\nvertices (\n" + "\n".join(verts) + "\n);\nblocks (\n" + "\n".join(blocks)
        + "\n);\nboundary (\n"
        f"  inlet {{ type patch; faces ({' '.join(inlet)}); }}\n"
        f"  outlet {{ type patch; faces ({' '.join(outlet)}); }}\n"
        f"  frontBack {{ type empty; faces ({' '.join(front)}); }}\n"
        ");\ndefaultPatch { name walls; type wall; }\nmergePatchPairs ();\n",
    )
    boxes = " ".join(
        f"({i * PITCH_G + (PITCH_G - G) / 2.0 - 1e-6:.9g} {a2:.9g} -1) "
        f"({i * PITCH_G + (PITCH_G + G) / 2.0 + 1e-6:.9g} {a2 + lp:.9g} 1)"
        for i in range(n_gaps)
    )
    write_foam(
        case, "system/topoSetDict",
        f"actions (\n  {{ name slots; type cellSet; action new; source boxToCell; boxes ({boxes}); }}\n"
        "  { name slots; type cellZoneSet; action new; source setToCellZone; set slots; }\n);\n",
    )
    write_foam(case, "system/decomposeParDict", "numberOfSubdomains 16; method scotch;\n")
    write_foam(
        case, "system/fvSchemes",
        "ddtSchemes { default steadyState; }\ngradSchemes { default Gauss linear; }\n"
        "divSchemes { default none; div(phi,U) bounded Gauss linearUpwind grad(U); div((nuEff*dev2(T(grad(U))))) Gauss linear; }\n"
        "laplacianSchemes { default Gauss linear corrected; }\ninterpolationSchemes { default linear; }\nsnGradSchemes { default corrected; }\n",
    )
    write_foam(
        case, "system/fvSolution",
        "solvers {\n  p { solver GAMG; smoother GaussSeidel; tolerance 1e-9; relTol 0.01; }\n"
        "  U { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-12; relTol 0.05; }\n}\n"
        "SIMPLE { nNonOrthogonalCorrectors 0; consistent yes; residualControl { p 1e-7; U 1e-9; } }\n"
        "relaxationFactors { equations { U 0.9; \".*\" 0.9; } }\n",
    )
    write_foam(case, "constant/transportProperties", f"transportModel Newtonian;\nnu {NU_F:.6g};\n")
    for fn in ("momentumTransport", "turbulenceProperties"):
        write_foam(case, f"constant/{fn}", "simulationType laminar;\n")
    write_foam(
        case, "constant/fvOptions",
        f"slotPorosity {{ type explicitPorositySource; explicitPorositySourceCoeffs {{\n"
        f"  selectionMode cellZone; cellZone slots; type DarcyForchheimer;\n"
        f"  DarcyForchheimerCoeffs {{ d ({d_por:.6g} {d_por:.6g} {d_por:.6g}); f ({f_por:.6g} {f_por:.6g} {f_por:.6g});\n"
        "    coordinateSystem { type cartesian; origin (0 0 0); coordinateRotation { type axesRotation; e1 (1 0 0); e2 (0 1 0); } } } } }\n",
    )
    write_foam(
        case, "0.orig/U",
        "dimensions [0 1 -1 0 0 0 0]; internalField uniform (0 0 0);\n"
        f"boundaryField {{ walls {{ type noSlip; }} {BC}\n"
        f"  inlet {{ type flowRateInletVelocity; volumetricFlowRate {q2:.6g}; value uniform (0 0 0); }}\n"
        "  outlet { type inletOutlet; inletValue uniform (0 0 0); value uniform (0 0 0); } }\n",
        cls="volVectorField",
    )
    write_foam(
        case, "0.orig/p",
        "dimensions [0 2 -2 0 0 0 0]; internalField uniform 0;\n"
        f"boundaryField {{ walls {{ type zeroGradient; }} inlet {{ type zeroGradient; }} {BC}\n"
        "  outlet { type fixedValue; value uniform 0; } }\n",
        cls="volScalarField",
    )
    ym = a2 + L / 2.0
    write_foam(
        case, "system/sample",
        "type sets; libs (sampling); interpolationScheme cell; setFormat raw; fields (U p);\n"
        f"sets ( gapsMid {{ type midPoint; axis x; start (0 {ym:.9g} {dz/2:.9g}); end ({n_gaps*PITCH_G:.9g} {ym:.9g} {dz/2:.9g}); }}\n"
        f"       supplyMid {{ type midPoint; axis x; start (0 {a2/2:.9g} {dz/2:.9g}); end ({n_gaps*PITCH_G:.9g} {a2/2:.9g} {dz/2:.9g}); }}\n"
        f"       returnMid {{ type midPoint; axis x; start (0 {a2*1.5+L:.9g} {dz/2:.9g}); end ({n_gaps*PITCH_G:.9g} {a2*1.5+L:.9g} {dz/2:.9g}); }} );\n",
    )
    fo = lambda name, body: f"  {name} {{ {body} writeControl timeStep; writeInterval 100; log true; }}\n"
    write_foam(
        case, "system/controlDict",
        "application simpleFoam; startFrom latestTime; startTime 0; stopAt endTime; endTime 20000;\n"
        "deltaT 1; writeControl timeStep; writeInterval 5000; purgeWrite 1; writeFormat binary; writePrecision 10;\n"
        "runTimeModifiable true;\nfunctions {\n"
        + fo("inletP", "type surfaceFieldValue; libs (fieldFunctionObjects); regionType patch; name inlet; operation areaAverage; fields (p); writeFields false;")
        + fo("outletPhi", "type surfaceFieldValue; libs (fieldFunctionObjects); regionType patch; name outlet; operation sum; fields (phi); writeFields false;")
        + "}\n",
    )
    cells = sum(int(bk.split("(")[2].split()[0]) * int(bk.split("(")[2].split()[1]) for bk in blocks)
    json.dump(
        dict(kind="SB2_ROW2D_FC", a2=a2, slot=True, n=n_gaps, gap=G, pitch=PITCH_G, L=L, W=W, dz=dz,
             Q2=q2, V_tot_Lpm=120.0, nu=NU_F, rho=RHO_F, d=d_por, f=f_por, L_p=lp, b=b_sl, s=s_sl,
             cd=cd, y_mid=ym, cells=cells),
        (case / "case_meta.json").open("w"), indent=1,
    )
    write_allrun(
        case,
        "#!/bin/bash\nsource /usr/lib/openfoam/openfoam2406/etc/bashrc\ncd \"$(dirname \"$0\")\"\nset -e\n"
        "NP=${NP:-16}\n"
        "sed -i \"s/numberOfSubdomains [0-9]*/numberOfSubdomains $NP/\" system/decomposeParDict\n"
        "blockMesh > log.blockMesh 2>&1\n"
        "topoSet > log.topoSet 2>&1\n"
        "rm -rf 0 && cp -r 0.orig 0\n"
        "checkMesh > log.checkMesh 2>&1 || true\n"
        "decomposePar -force > log.decomposePar 2>&1\n"
        "mpirun -np $NP --use-hwthread-cpus simpleFoam -parallel > log.cht 2>&1\n"
        "reconstructPar -latestTime > log.reconstructPar 2>&1\n"
        "postProcess -func sample -latestTime > log.sample 2>&1\n"
        "echo DONE\n",
    )
    print(f"Built {case}: {n_gaps} gaps, a2={a2/MM:.1f} mm, {cells/1e3:.1f}k cells, Re_2D={q2/dz/a2*2*a2/NU_F:.0f}")


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else "all"
    if arg in ("gap_fc", "all"):
        build_gap_fc(Path(cfd_case("batt_sb2_gap_fc")))
    if arg in ("plate_fc", "all"):
        build_plate_fc(Path(cfd_case("batt_sb2_plate_fc")))
    if arg in ("row2d_fc", "all"):
        build_row2d_fc(Path(cfd_case("batt_sb2_row2d_fc")))
    if arg == "gap_fc_T20":   # same case, 20 C inlet; properties at inlet + 2 K as for the 30 C case (32 C)
        T_IN = 293.15
        P_AC = fluids.ac110(22.0)
        RHO_F, CP_F, K_F, MU_F, PR_F = P_AC["rho"], P_AC["cp"], P_AC["k"], P_AC["mu"], P_AC["Pr"]
        NU_F = MU_F / RHO_F
        build_gap_fc(Path(cfd_case("batt_sb2_gap_fc_T20")))
    if arg == "p150":         # 150 kW drive (full battery discharge heat), same meshes as gap_fc / plate_fc
        d = json.load(open(ROOT / "results" / "phase1" / "battery" / "batt_p150.json"))["inputs"]
        Q_CELL_FC, V_FC, FF_FC, T_END = d["Q_cell_W"], d["V_Lpm"] / 60000.0, d["FF"], d["t_end_s"]
        P_AC = fluids.ac110(30.0)
        RHO_F, CP_F, K_F, MU_F, PR_F = P_AC["rho"], P_AC["cp"], P_AC["k"], P_AC["mu"], P_AC["Pr"]
        NU_F = MU_F / RHO_F
        build_gap_fc(Path(cfd_case("batt_sb2_gap_p150")))
        build_plate_fc(Path(cfd_case("batt_sb2_plate_p150")))
