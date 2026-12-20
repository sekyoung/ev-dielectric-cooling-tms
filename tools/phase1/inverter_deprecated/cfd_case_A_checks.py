"""Two flow-regime checks on the coarse mesh of design A's pin bank (cfd/A_pinbank_m0), answering
"is laminar safe when the papers used SST k-omega?":

  A_pinbank_m0_sst : steady simpleFoam with kOmegaSST (as Lee & Kim 2024 / Osman 2024), started from the laminar
                     solution. Inlet I = 5 %, l = 0.07 D_h (Fluent-style defaults; D_h = 10.2 mm of the 6 x 34 mm
                     channel) -> nu_t/nu = 1.5 at the inlet. Scalar T diffuses with nu/Pr + nu_t/Pr_t (Pr_t = 0.85).
  A_pinbank_m0_tr  : transient laminar pimpleFoam from an impulsive start with a 0.02 m/s cross-flow kick, to see
                     whether vortex shedding develops (Lee & Kim's reason for using SST). Probes 1 d behind the
                     centred pins of rows 2, 6, 10 record U.

Mesh is copied from the decomposed m0 case (16 ranks). Run each with its Allrun inside the OpenFOAM container.
Run: .venv/bin/python tools/phase1/inverter_deprecated/cfd_case_A_checks.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import math
import os
import re
import shutil

ROOT = projpaths.ROOT
import sys as _sys; _sys.path.insert(0, os.path.join(projpaths.ROOT, "calc")); from cfdpaths import cfd_case  # noqa: E402,E702  (cfd/<topic>/<case>, 11-25)
SRC = os.path.join(cfd_case("A_pinbank_m0"))
m = json.load(open(os.path.join(SRC, "case_meta.json")))
U, nu, Pr = m["V"], m["nu"], m["Pr"]
HDR = "FoamFile {{ version 2.0; format ascii; class {cls}; object {obj}; }}\n"
WALLS = ("cover", '"base.*"', '"pin.*"')


def copy_case(name, fields_from=None):
    dst = os.path.join(cfd_case(name))
    from cfdpaths import guard_case; guard_case(dst)  # committed set-up is what ran: CFD_OVERWRITE=1 to replace
    if os.path.exists(dst):
        shutil.rmtree(dst)
    shutil.copytree(os.path.join(SRC, "system"), os.path.join(dst, "system"))
    shutil.copytree(os.path.join(SRC, "constant"), os.path.join(dst, "constant"))
    shutil.copytree(os.path.join(SRC, "0.orig"), os.path.join(dst, "0.orig"))
    shutil.copy(os.path.join(SRC, "case_meta.json"), dst)
    for p in sorted(d for d in os.listdir(SRC) if d.startswith("processor")):
        shutil.copytree(os.path.join(SRC, p, "constant"), os.path.join(dst, p, "constant"))
        os.makedirs(os.path.join(dst, p, "0"))
        if fields_from:
            for f in ("U", "p", "T"):
                shutil.copy(os.path.join(SRC, p, fields_from, f), os.path.join(dst, p, "0", f))
    return dst


def write(path, text):
    open(path, "w").write(text)


def field(cls, obj, dims, internal, patches):
    body = " ".join(f"{k} {{ {v} }}" for k, v in patches.items())
    return (HDR.format(cls=cls, obj=obj) + f"dimensions {dims}; internalField uniform {internal};\n"
            f'boundaryField {{ #includeEtc "caseDicts/setConstraintTypes"\n  {body} }}\n')


def allrun(dst, solver):
    write(os.path.join(dst, "Allrun"), f"""#!/bin/bash
source /usr/lib/openfoam/openfoam2406/etc/bashrc
cd "$(dirname "$0")"
for p in processor*; do for f in 0.orig/*; do [ -e $p/0/$(basename $f) ] || cp $f $p/0/; done; done
mpirun -np 16 --use-hwthread-cpus {solver} -parallel > log.{solver} 2>&1
echo DONE
""")
    os.chmod(os.path.join(dst, "Allrun"), 0o755)


# ------------------------------------------------------------------ 1) SST k-omega, steady
dst = copy_case("A_pinbank_m0_sst", fields_from="600")
k_in = 1.5 * (0.05 * U) ** 2
Dh = 2 * 6e-3 * 34e-3 / (6e-3 + 34e-3)
w_in = math.sqrt(k_in) / (0.09 ** 0.25 * 0.07 * Dh)
for f in ("momentumTransport", "turbulenceProperties"):
    write(os.path.join(dst, "constant", f), HDR.format(cls="dictionary", obj=f) +
          "simulationType RAS;\nRAS { model kOmegaSST; turbulence on; printCoeffs on; }\n")
write(os.path.join(dst, "0.orig", "k"), field("volScalarField", "k", "[0 2 -2 0 0 0 0]", f"{k_in:.6g}", {
    "inlet": f"type fixedValue; value uniform {k_in:.6g};",
    "outlet": f"type inletOutlet; inletValue uniform {k_in:.6g}; value uniform {k_in:.6g};",
    **{w: "type fixedValue; value uniform 1e-12;" for w in WALLS}}))
write(os.path.join(dst, "0.orig", "omega"), field("volScalarField", "omega", "[0 0 -1 0 0 0 0]", f"{w_in:.6g}", {
    "inlet": f"type fixedValue; value uniform {w_in:.6g};",
    "outlet": f"type inletOutlet; inletValue uniform {w_in:.6g}; value uniform {w_in:.6g};",
    **{w: f"type omegaWallFunction; value uniform {w_in:.6g};" for w in WALLS}}))
write(os.path.join(dst, "0.orig", "nut"), field("volScalarField", "nut", "[0 2 -1 0 0 0 0]", "0", {
    "inlet": "type calculated; value uniform 0;", "outlet": "type calculated; value uniform 0;",
    **{w: "type nutLowReWallFunction; value uniform 0;" for w in WALLS}}))
cd = open(os.path.join(dst, "system", "controlDict")).read()
cd = re.sub(r"D [0-9.e+-]+;", f"alphaD {1 / Pr:.6g}; alphaDt {1 / 0.85:.6g};", cd)   # D_eff = nu/Pr + nut/Pr_t
cd = cd.replace("writeInterval 4000;", "writeInterval 600;")
cd = cd.rstrip().rstrip("}") + """  nutStats { type fieldMinMax; libs (fieldFunctionObjects); fields (nut); log true; writeControl writeTime; }
  nutMean { type volFieldValue; libs (fieldFunctionObjects); operation volAverage; fields (nut); writeFields false;
       log true; writeControl writeTime; }
  yPlus { type yPlus; libs (fieldFunctionObjects); writeControl writeTime; }
}
"""
write(os.path.join(dst, "system", "controlDict"), cd)
fs = open(os.path.join(dst, "system", "fvSchemes")).read()
fs = fs.replace("div((nuEff", "div(phi,k) bounded Gauss limitedLinear 1; div(phi,omega) bounded Gauss limitedLinear 1;\n"
                "             div((nuEff")
write(os.path.join(dst, "system", "fvSchemes"), fs)
fv = open(os.path.join(dst, "system", "fvSolution")).read()
fv = fv.replace('"(U|T)"', '"(U|T|k|omega)"').replace("T 0.8;", "T 0.8; k 0.7; omega 0.7;")
write(os.path.join(dst, "system", "fvSolution"), fv)
allrun(dst, "simpleFoam")
print(f"SST case: k_in = {k_in:.3g} m2/s2, omega_in = {w_in:.3g} 1/s, nu_t/nu(in) = {k_in / w_in / nu:.2f}")

# ------------------------------------------------------------------ 2) transient laminar, vortex-shedding check
dst = copy_case("A_pinbank_m0_tr")
L = 2e-3 + m["LARR"] + 4e-3
write(os.path.join(dst, "0.orig", "U"), field("volVectorField", "U", "[0 1 -1 0 0 0 0]", f"({U:.6g} 0.02 0)", {
    "inlet": f"type fixedValue; value uniform ({U:.6g} 0 0);",
    "outlet": f"type inletOutlet; inletValue uniform (0 0 0); value uniform ({U:.6g} 0 0);",
    **{w: "type noSlip;" for w in WALLS}}))
probes = [(2e-3 + (i + 0.5) * m["SL"] + m["d"], m["ST"] / 2 + dy, m["H"] / 2) for i in (1, 5, 9) for dy in (0, 0.3e-3)]
plist = " ".join(f"({x:.6g} {y:.6g} {z:.6g})" for x, y, z in probes)
T_END = 0.085
cd = open(os.path.join(SRC, "system", "controlDict")).read()
cd = re.sub(r"application simpleFoam;.*?writeInterval 600; purgeWrite 1;",
            f"application pimpleFoam; startFrom latestTime; startTime 0; stopAt endTime; endTime {T_END}; deltaT 2e-5;\n"
            f"adjustTimeStep yes; maxCo 0.9; writeControl adjustable; writeInterval {T_END}; purgeWrite 1;",
            cd, flags=re.S)
cd = cd.replace("writeInterval 50;", "writeInterval 10;").replace("writeInterval 4000;", "writeInterval 100000;")
cd = cd.rstrip().rstrip("}") + f"""  probes {{ type probes; libs (sampling); fields (U); probeLocations ({plist}); writeControl timeStep; writeInterval 2; }}
}}
"""
write(os.path.join(dst, "system", "controlDict"), cd)
write(os.path.join(dst, "system", "fvSchemes"), HDR.format(cls="dictionary", obj="fvSchemes") + """
ddtSchemes { default backward; }
gradSchemes { default Gauss linear; grad(T) cellLimited Gauss linear 1; }
divSchemes { default none; div(phi,U) Gauss linearUpwind grad(U); div(phi,T) bounded Gauss linearUpwind grad(T);
             div((nuEff*dev2(T(grad(U))))) Gauss linear; }
laplacianSchemes { default Gauss linear limited corrected 0.5; }
interpolationSchemes { default linear; }
snGradSchemes { default limited corrected 0.5; }
""")
write(os.path.join(dst, "system", "fvSolution"), HDR.format(cls="dictionary", obj="fvSolution") + """
solvers {
  p { solver GAMG; smoother GaussSeidel; tolerance 1e-7; relTol 0.01; }
  pFinal { $p; relTol 0; }
  "(U|T)(Final)?" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-9; relTol 0; }
}
PIMPLE { momentumPredictor yes; nOuterCorrectors 1; nCorrectors 2; nNonOrthogonalCorrectors 1; }
""")
allrun(dst, "pimpleFoam")
print(f"transient case: flow-through time {L / U:.3f} s, end time {T_END} s; probes {len(probes)}")
