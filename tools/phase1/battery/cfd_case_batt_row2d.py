"""2-D CFD of one battery row manifold, to validate the network method of calc/phase1/battery/batt_manifold.py (2026-11-21, user).

What is validated: the header part of the network (laminar header friction [C2], branch momentum terms [C3], the
interaction of 45 branches) against a resolved laminar solution. The slot law [C4] is imposed in the CFD as a
Darcy-Forchheimer porous zone with the same coefficients, so it is NOT validated here (its C_d uncertainty is in the
Monte Carlo).
Why 2-D: a slice cannot hold the square 3-D headers and the small 3-D slots at once, so the CFD and the model are both
run in a planar version of the chosen row (calc/phase1/battery/batt_manifold.py, PLANAR = True): same 45 gaps (2 mm, 125 mm long,
47 mm pitch), Z type (inlet at the left end of the bottom supply header, outlet at the right end of the top return
header), slot law of the chosen design (b 1.5 mm x s 1.0 mm per gap of 173 mm depth), row flow 10 L/min / 4 rows per
173 mm depth. The planar header height (4.4 mm) is set so that the model predicts the chosen design's worst gap
(f_min 0.943), i.e. the same degree of maldistribution.
x along the row, y up, z one cell (empty). Laminar, isothermal, AC-110 at 32 C, simpleFoam.
Porous zone: lowest 2 mm of each gap, S = -(nu d + |U| f / 2) U with, for the gap velocity u and the 3-D slot area
A_s = b s: f = (g W / (A_s C_d))^2 / L_p, d = 12 t g W / (b^2 A_s L_p)  (= [C4] with q = u g W).
Output: per-gap flow from a line sample at mid-height of the gaps (postProcessing/sample).
Usage: .venv/bin/python tools/phase1/battery/cfd_case_batt_row2d.py <case_dir> [a2_mm=4.4] [slot 1|0]
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import sys

sys.path.insert(0, os.path.join(projpaths.ROOT, "calc"))
import batt_manifold as M  # noqa: E402

case = sys.argv[1]
from cfdpaths import guard_case; guard_case(case)  # committed set-up is what ran: CFD_OVERWRITE=1 to replace
mm = 1e-3
A2 = float(sys.argv[2]) * mm if len(sys.argv) > 2 else 4.4 * mm
SLOT = (len(sys.argv) <= 3) or sys.argv[3] == "1"
N, G, P, LG, W, DZ = 45, M.G0, M.PITCH_G, M.L, M.W, 1 * mm
b, s, cd, t, LP = 1.5 * mm, 1.0 * mm, M.NOM["cd"], M.T_SLOT, 2 * mm
As = b * s
F = (G * W / (As * cd)) ** 2 / LP
D = 12 * t * G * W / (b * b * As * LP)
Q2 = M.Q_TOT / 4 / W * DZ                           # m3/s through the domain depth
NU = M.MU / M.RHO
HDR = "FoamFile {{ version 2.0; format ascii; class {cls}; object {obj}; }}\n"


def w(rel, body, cls="dictionary"):
    path = os.path.join(case, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(HDR.format(cls=cls, obj=os.path.basename(rel)) + body)


# x breakpoints: gap i at [x0_i, x0_i + G]
xs, xcells = [0.0], []
for i in range(N):
    x0 = i * P + (P - G) / 2
    xs += [x0, x0 + G]
    xcells += [round((P - G) / 2 / mm) if i == 0 else round((P - G) / mm), 8]
xs.append(N * P)
xcells.append(round((P - G) / 2 / mm))
ys = [0.0, A2, A2 + 5 * mm, A2 + LG - 5 * mm, A2 + LG, 2 * A2 + LG]
ycells = [round(A2 / (0.2 * mm)), 20, 46, 20, round(A2 / (0.2 * mm))]
nx = len(xs)
vid = lambda i, j, k: (j * nx + i) * 2 + k
verts = [f"({x:.9g} {y:.9g} {z:.9g})" for y in ys for x in xs for z in (0.0, DZ)]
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
w("system/blockMeshDict", "convertToMeters 1;\nvertices (\n" + "\n".join(verts) + "\n);\nblocks (\n" + "\n".join(blocks) +
  "\n);\nboundary (\n"
  f"  inlet {{ type patch; faces ({' '.join(inlet)}); }}\n"
  f"  outlet {{ type patch; faces ({' '.join(outlet)}); }}\n"
  f"  frontBack {{ type empty; faces ({' '.join(front)}); }}\n"
  ");\ndefaultPatch { name walls; type wall; }\nmergePatchPairs ();\n")
boxes = " ".join(f"({i * P + (P - G) / 2 - 1e-6:.9g} {A2:.9g} -1) ({i * P + (P + G) / 2 + 1e-6:.9g} {A2 + LP:.9g} 1)" for i in range(N))
w("system/topoSetDict", f"""actions (
  {{ name slots; type cellSet; action new; source boxToCell; boxes ({boxes}); }}
  {{ name slots; type cellZoneSet; action new; source setToCellZone; set slots; }}
);
""")
w("system/decomposeParDict", "numberOfSubdomains 16; method scotch;\n")
w("system/fvSchemes", """ddtSchemes { default steadyState; }
gradSchemes { default Gauss linear; }
divSchemes { default none; div(phi,U) bounded Gauss linearUpwind grad(U); div((nuEff*dev2(T(grad(U))))) Gauss linear; }
laplacianSchemes { default Gauss linear corrected; }
interpolationSchemes { default linear; }
snGradSchemes { default corrected; }
""")
w("system/fvSolution", """solvers {
  p { solver GAMG; smoother GaussSeidel; tolerance 1e-9; relTol 0.01; }
  U { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-12; relTol 0.05; }
}
SIMPLE { nNonOrthogonalCorrectors 0; consistent yes; residualControl { p 1e-7; U 1e-9; } }
relaxationFactors { equations { U 0.9; ".*" 0.9; } }
""")
w("constant/transportProperties", f"transportModel Newtonian;\nnu {NU:.6g};\n")
for f in ("momentumTransport", "turbulenceProperties"):
    w(f"constant/{f}", "simulationType laminar;\n")
if SLOT:
    w("constant/fvOptions", f"""slotPorosity {{ type explicitPorositySource; explicitPorositySourceCoeffs {{
  selectionMode cellZone; cellZone slots; type DarcyForchheimer;
  DarcyForchheimerCoeffs {{ d ({D:.6g} {D:.6g} {D:.6g}); f ({F:.6g} {F:.6g} {F:.6g});
    coordinateSystem {{ type cartesian; origin (0 0 0); coordinateRotation {{ type axesRotation; e1 (1 0 0); e2 (0 1 0); }} }} }} }} }}
""")
BC = '#includeEtc "caseDicts/setConstraintTypes"'
w("0.orig/U", f"""dimensions [0 1 -1 0 0 0 0]; internalField uniform (0 0 0);
boundaryField {{ walls {{ type noSlip; }} {BC}
  inlet {{ type flowRateInletVelocity; volumetricFlowRate {Q2:.6g}; value uniform (0 0 0); }}
  outlet {{ type inletOutlet; inletValue uniform (0 0 0); value uniform (0 0 0); }} }}
""", cls="volVectorField")
w("0.orig/p", f"""dimensions [0 2 -2 0 0 0 0]; internalField uniform 0;
boundaryField {{ walls {{ type zeroGradient; }} inlet {{ type zeroGradient; }} {BC}
  outlet {{ type fixedValue; value uniform 0; }} }}
""", cls="volScalarField")
ym = A2 + LG / 2
w("system/sample", f"""type sets; libs (sampling); interpolationScheme cell; setFormat raw; fields (U p);
sets ( gapsMid {{ type midPoint; axis x; start (0 {ym:.9g} {DZ / 2:.9g}); end ({N * P:.9g} {ym:.9g} {DZ / 2:.9g}); }}
       supplyMid {{ type midPoint; axis x; start (0 {A2 / 2:.9g} {DZ / 2:.9g}); end ({N * P:.9g} {A2 / 2:.9g} {DZ / 2:.9g}); }}
       returnMid {{ type midPoint; axis x; start (0 {A2 * 1.5 + LG:.9g} {DZ / 2:.9g}); end ({N * P:.9g} {A2 * 1.5 + LG:.9g} {DZ / 2:.9g}); }} );
""")
fo = lambda name, body: f"  {name} {{ {body} writeControl timeStep; writeInterval 100; log true; }}\n"
w("system/controlDict", "application simpleFoam; startFrom latestTime; startTime 0; stopAt endTime; endTime 20000;\n"
  "deltaT 1; writeControl timeStep; writeInterval 5000; purgeWrite 1; writeFormat binary; writePrecision 10; timeFormat general;\n"
  "runTimeModifiable true;\nfunctions {\n"
  + fo("inletP", "type surfaceFieldValue; libs (fieldFunctionObjects); regionType patch; name inlet; operation areaAverage; fields (p); writeFields false;")
  + fo("outletPhi", "type surfaceFieldValue; libs (fieldFunctionObjects); regionType patch; name outlet; operation sum; fields (phi); writeFields false;")
  + "}\n")
cells = sum(int(bk.split("(")[2].split()[0]) * int(bk.split("(")[2].split()[1]) for bk in blocks)
json.dump(dict(a2=A2, slot=SLOT, n=N, gap=G, pitch=P, L=LG, W=W, dz=DZ, Q2=Q2, nu=NU, rho=M.RHO, d=D, f=F, L_p=LP,
               b=b, s=s, cd=cd, y_mid=ym, cells=cells), open(os.path.join(case, "case_meta.json"), "w"), indent=1)
open(os.path.join(case, "Allrun"), "w").write("""#!/bin/bash
source /usr/lib/openfoam/openfoam2406/etc/bashrc
cd "$(dirname "$0")"
set -e
NP=${NP:-16}
sed -i "s/numberOfSubdomains [0-9]*/numberOfSubdomains $NP/" system/decomposeParDict
blockMesh > log.blockMesh 2>&1
topoSet > log.topoSet 2>&1
rm -rf 0 && cp -r 0.orig 0
checkMesh > log.checkMesh 2>&1 || true
decomposePar -force > log.decomposePar 2>&1
mpirun -np $NP --use-hwthread-cpus simpleFoam -parallel > log.cht 2>&1
reconstructPar -latestTime > log.reconstructPar 2>&1
postProcess -func sample -latestTime > log.sample 2>&1
echo DONE
""")
os.chmod(os.path.join(case, "Allrun"), 0o755)
open(os.path.join(case, "run_podman.sh"), "w").write("""#!/bin/bash
CASE="$(cd "$(dirname "$0")" && pwd)"
podman run --rm --userns=keep-id --ipc=host -e NP="${NP:-16}" -v "$CASE":"$CASE" docker.io/opencfd/openfoam-default:2406 bash "$CASE/Allrun" "$@"
""")
os.chmod(os.path.join(case, "run_podman.sh"), 0o755)
print(f"case {case}: planar row, a2 {A2 / mm:.2f} mm, slot {SLOT}, {cells / 1e3:.0f} k cells, d {D:.3g} 1/m2, f {F:.3g} 1/m, "
      f"header Re {Q2 / DZ / A2 * 2 * A2 / NU:.0f}")
