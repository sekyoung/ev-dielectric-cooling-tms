"""Sung & Mudawar 2008 (IJHMT 51:4342, single-phase hybrid micro-channel / micro-jet, HFE-7100) in our OpenFOAM v2406
conjugate set-up: structure (2) of the reproduction plan (report/phase1/inverter/appendix_cfd_notes.typ, user decision 11-20).

Geometry (paper Table 1, Fig. 4): unit cell L 20, W 1.83, W_ch 1.00, wall half-width W_w 0.42, H_ch 3.00, copper below
the channel H_w 7.62, jet plate H_jet 1.65 (OFHC copper), 14 jets d 0.39 mm at pitch L_jet 1.43 mm in one row over the
channel centre; the fluid leaves the channel at both ends. Thermocouples 5.08 mm (H_th) above the heated bottom.
Domain: quarter unit cell: x 0..10 mm (x = 0 midway between jets 7 and 8, symmetry; outlet at the channel end x = 10),
y 0..0.915 mm (y = 0 through the jet row, symmetry; y = 0.915 the wall mid-plane, symmetry), z 0 (heated) .. 7.62
(channel floor) .. 10.62 (jet-plate underside) .. 12.27 (jet-plate top = inlet faces).
Assumption [S]: round jets meshed as squares of equal area (side 0.3456 mm), so the whole mesh is one graded hex block
whose grid lines fall on every jet, channel and wall edge (blockMesh only, no snapping).
Heat input: q''_eff is based on the 1.0 x 2.0 cm top test surface (paper's nomenclature, P/A_t); the five unit cells
cover 5 x 1.83 x 20 mm = 183 mm2, so the flux on the unit-cell bottom is q''_eff x 200/183.
Fluid HFE-7100 at T_in, assumption [S]: cp and k from CoolProp INCOMP::HFE2 (3M 2007 data; matches the 3M datasheet at
25 C: cp 1183, k 0.069), rho and mu anchored to the datasheet at 25 C (1510 kg/m3, 0.38 cSt -> 0.574 mPa s) with the
temperature ratios of INCOMP::HFE2 (HFE2's own 25 C rho/mu are 2 % / 35 % below the datasheet). Cu k 390.
Turbulence: SST k-omega (Re_jet 900-3600; the paper used standard k-epsilon), low-Re wall treatment, 5 % inlet intensity.
Data reduction: R''_th = (T_th - T_in)/q''_eff with T_th from 1-D conduction below the heater-face average,
T_th = T_heater - q_bottom H_th / k_Cu (same formula for the gyroid case (3)); also the solid plane average at z = H_th.
Measured (paper Fig. 9, T_th - T_in): q''_eff 50 W/cm2, T_in 0 C: 40 / 20.5 / 16 K at Re_jet 900 / 2320 / 3610;
q''_eff 91 W/cm2, T_in -20 C: 77 / 42 / 33 K at Re_jet 890 / 1980 / 3050.
Usage: .venv/bin/python tools/phase1/inverter/cfd_case_sung.py <case_dir> <Re_jet> <q_eff W/cm2: 50|91> <T_in C: 0|-20> [laminar|sst|keps] [d_jet_mm=0.39] [n_jets=14]  (keps: standard k-epsilon + wall functions, the paper's model; trial T24)
       d_jet_mm (11-20, trial T27, DOE 1 mm rule): jet diameter; the flow stays that of the paper's design at <Re_jet>
       (Re_jet is then a flow label: Q = 14 x pi d0^2/4 x Re_jet mu/(rho d0), d0 0.39 mm); jets keep count and pitch
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import math
import os
import sys
from CoolProp.CoolProp import PropsSI

case = sys.argv[1]
from cfdpaths import guard_case; guard_case(case)  # committed set-up is what ran: CFD_OVERWRITE=1 to replace
RE = float(sys.argv[2])
QEFF = float(sys.argv[3]) * 1e4
TIN_C = float(sys.argv[4])
TURB = (sys.argv[5] if len(sys.argv) > 5 else "sst").lower()
assert TURB in ("sst", "keps", "laminar")
RAS = TURB != "laminar"
W2 = "omega" if TURB == "sst" else "epsilon"
T_IN = TIN_C + 273.15
D_JET = float(sys.argv[6]) * 1e-3 if len(sys.argv) > 6 else 0.39e-3
N_JET = int(sys.argv[7]) if len(sys.argv) > 7 else 14   # even (symmetry x = 0 between the middle two); pitch L/N
assert N_JET % 2 == 0


def hfe7100(T):
    """HFE-7100 liquid at T [K]: see the module docstring (3M datasheet anchors + INCOMP::HFE2 trends)."""
    p = lambda x, t: PropsSI(x, "T", t, "P", 2e5, "INCOMP::HFE2")
    rho = 1510.0 * p("D", T) / p("D", 298.15)
    mu = 0.38e-6 * 1510.0 * p("V", T) / p("V", 298.15)
    return dict(rho=rho, mu=mu, cp=p("C", T), k=p("L", T))


FL = hfe7100(T_IN)
K_CU = 390.0
L, W, WCH, HCH, HW, HJ, DJ, LJ, HTH = 20e-3, 1.83e-3, 1.0e-3, 3.0e-3, 7.62e-3, 1.65e-3, D_JET, (1.43e-3 if N_JET == 14 else 20e-3 / N_JET), 5.08e-3
D0 = 0.39e-3
Q_BOT = QEFF * 200e-6 / (5 * W * L)
S = DJ * math.sqrt(math.pi) / 2                    # equal-area square jet side
U_JET = RE * FL["mu"] / (FL["rho"] * D0) * (D0 / DJ) ** 2 * 14 / N_JET   # same flow as the paper's 14 jets at Re_jet
XJ = [LJ / 2 + k * LJ for k in range(N_JET // 2)]           # jet centres in the half length (x >= 0)
Pr = FL["mu"] * FL["cp"] / FL["k"]
HDR = "FoamFile {{ version 2.0; format ascii; class {cls}; object {obj}; }}\n"
BC = '#includeEtc "caseDicts/setConstraintTypes"'


def w(rel, body, cls="dictionary"):
    path = os.path.join(case, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(HDR.format(cls=cls, obj=os.path.basename(rel)) + body)


# ---------------- one graded hex block; sections end on every jet / channel / wall edge
def sections(breaks, size):
    out = []
    for a, b in zip(breaks[:-1], breaks[1:]):
        out.append((b - a, max(2, round((b - a) / size))))
    return out


xb = [0.0] + [v for xc in XJ for v in (xc - S / 2, xc + S / 2)] + [L / 2]
sx = [(l, max(8, round(l / 0.035e-3)) if i % 2 == 1 else max(2, round(l / 0.045e-3))) for i, (l, _) in enumerate(sections(xb, 1))]
# 11-20 (T23): the impingement boundary layer (~d/sqrt(Re) ~ 10 um) was under-resolved with uniform 43 um cells at the
# channel floor (first run 2x too hot) -> floor layer 0.25 mm of 25 cells growing upward x8 (first cell ~3.5 um), Cu
# below graded to meet it, channel side-wall section shrinking toward the wall; sections are (length, cells, expansion)
sx = [(l, n, 1) for l, n in sx]
sy = [(S / 2, max(6, round(S / 2 / 0.029e-3)), 1), (WCH / 2 - S / 2, max(4, round(14 * (WCH / 2 - S / 2) / 0.327e-3)), 0.25),
      (W / 2 - WCH / 2, 8, 1)]   # d0: 6 / 14 / 8 cells as before
FL0 = 0.25e-3
sz = [(HW - 0.5e-3, 22, 1), (0.5e-3, 18, 0.08), (FL0, 25, 8), (HCH - FL0, 45, 1), (HJ, 24, 1)]
N = [sum(n for _, n, _ in s) for s in (sx, sy, sz)]
grad = lambda s: "(" + " ".join(f"({l:.9g} {n} {e:g})" for l, n, e in s) + ")"
X1, Y1, Z1 = L / 2, W / 2, HW + HCH + HJ
v = [(0, 0, 0), (X1, 0, 0), (X1, Y1, 0), (0, Y1, 0), (0, 0, Z1), (X1, 0, Z1), (X1, Y1, Z1), (0, Y1, Z1)]
w("system/blockMeshDict", "convertToMeters 1;\nvertices (\n" + "".join(f"  ({a:.9g} {b:.9g} {c:.9g})\n" for a, b, c in v)
  + f");\nblocks (\n  hex (0 1 2 3 4 5 6 7) ({N[0]} {N[1]} {N[2]}) simpleGrading ({grad(sx)} {grad(sy)} {grad(sz)})\n);\n"
  "boundary (\n  symX0 { type symmetry; faces ((0 4 7 3)); }\n  endX { type wall; faces ((1 2 6 5)); }\n"
  "  symY0 { type symmetry; faces ((0 1 5 4)); }\n  symY1 { type symmetry; faces ((3 7 6 2)); }\n"
  "  bottom { type wall; faces ((0 3 2 1)); }\n  top { type wall; faces ((4 5 6 7)); }\n);\nmergePatchPairs ();\n")

e = 1e-7
jets = " ".join(f"({xc - S / 2 - e:.9g} {-e} {HW + HCH - e:.9g}) ({xc + S / 2 + e:.9g} {S / 2 + e:.9g} {Z1 + e:.9g})" for xc in XJ)
chan = f"({-e} {-e} {HW - e:.9g}) ({X1 + e:.9g} {WCH / 2 + e:.9g} {HW + HCH + e:.9g})"
w("system/topoSetDict", f"""actions (
  {{ name fluidCells; type cellSet; action new; source boxToCell; boxes ({chan} {jets}); }}
  {{ name fluid; type cellZoneSet; action new; source setToCellZone; set fluidCells; }}
  {{ name solidCells; type cellSet; action new; source cellToCell; set fluidCells; }}
  {{ name solidCells; type cellSet; action invert; }}
  {{ name solid; type cellZoneSet; action new; source setToCellZone; set solidCells; }}
  {{ name inletFaces; type faceSet; action new; source patchToFace; patch top; }}
  {{ name inletFaces; type faceSet; action subset; source boxToFace; boxes ({jets}); }}
  {{ name outletFaces; type faceSet; action new; source patchToFace; patch endX; }}
  {{ name outletFaces; type faceSet; action subset; source boxToFace; boxes ({chan}); }}
  {{ name heaterFaces; type faceSet; action new; source patchToFace; patch bottom; }}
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
w("constant/fluid/thermophysicalProperties", f"""thermoType {{ type heRhoThermo; mixture pureMixture; transport const; thermo hConst;
  equationOfState rhoConst; specie specie; energy sensibleEnthalpy; }}
mixture {{ specie {{ molWeight 250; }} equationOfState {{ rho {FL['rho']:.6g}; }}
  thermodynamics {{ Cp {FL['cp']:.6g}; Hf 0; }} transport {{ mu {FL['mu']:.6g}; Pr {Pr:.6g}; }} }}
""")
for g in ("constant/fluid/g", "constant/g"):
    w(g, "dimensions [0 1 -2 0 0 0 0]; value (0 0 0);\n", cls="uniformDimensionedVectorField")
turb = ("simulationType RAS;\nRAS { model %s; turbulence on; printCoeffs on; }\n" % ("kOmegaSST" if TURB == "sst" else "kEpsilon")
        if RAS else "simulationType laminar;\n")
for f in ("momentumTransport", "turbulenceProperties"):
    w(f"constant/fluid/{f}", turb)
w("constant/solid/thermophysicalProperties", f"""thermoType {{ type heSolidThermo; mixture pureMixture; transport constIso; thermo hConst;
  equationOfState rhoConst; specie specie; energy sensibleEnthalpy; }}
mixture {{ specie {{ molWeight 63.5; }} transport {{ kappa {K_CU}; }} thermodynamics {{ Hf 0; Cp 385; }}
  equationOfState {{ rho 8960; }} }}
""")
w("0.orig/fluid/U", f"""dimensions [0 1 -1 0 0 0 0]; internalField uniform (0 0 0);
boundaryField {{ ".*" {{ type noSlip; }} {BC}
  inlet {{ type fixedValue; value uniform (0 0 {-U_JET:.6g}); }}
  outlet {{ type inletOutlet; inletValue uniform (0 0 0); value uniform (0 0 0); }} }}
""", cls="volVectorField")
w("0.orig/fluid/p_rgh", """dimensions [1 -1 -2 0 0 0 0]; internalField uniform 1e5;
boundaryField { ".*" { type fixedFluxPressure; value uniform 1e5; } #includeEtc "caseDicts/setConstraintTypes"
  outlet { type fixedValue; value uniform 1e5; } }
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
    kin = 1.5 * (0.05 * U_JET) ** 2
    om = kin ** 0.5 / (0.09 ** 0.25 * 0.07 * DJ)
    eps = 0.09 ** 0.75 * kin ** 1.5 / (0.07 * DJ)
    second = (("omega", "[0 0 -1 0 0 0 0]", om, "omegaWallFunction") if TURB == "sst"
              else ("epsilon", "[0 2 -3 0 0 0 0]", eps, "epsilonWallFunction"))
    for fld, dim, val, wall in (("k", "[0 2 -2 0 0 0 0]", kin, "kqRWallFunction"), second):
        w(f"0.orig/fluid/{fld}", f"""dimensions {dim}; internalField uniform {val:.6g};
boundaryField {{ ".*" {{ type {wall}; value uniform {val:.6g}; }} {BC}
  inlet {{ type fixedValue; value uniform {val:.6g}; }}
  outlet {{ type inletOutlet; inletValue uniform {val:.6g}; value uniform {val:.6g}; }} }}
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
  heater {{ type externalWallHeatFluxTemperature; mode flux; q uniform {Q_BOT:.6g}; kappaMethod solidThermo; value uniform {T_IN + 20}; }}
  solid_to_fluid {{ type compressible::turbulentTemperatureCoupledBaffleMixed; Tnbr T; kappaMethod solidThermo; value uniform {T_IN + 20}; }} }}
""", cls="volScalarField")
w("0.orig/solid/p", f"""dimensions [1 -1 -2 0 0 0 0]; internalField uniform 1e5;
boundaryField {{ ".*" {{ type calculated; value uniform 1e5; }} {BC} }}
""", cls="volScalarField")
ROOT = projpaths.ROOT
import sys as _sys; _sys.path.insert(0, os.path.join(projpaths.ROOT, "calc")); from cfdpaths import cfd_case  # noqa: E402,E702  (cfd/<topic>/<case>, 11-25)
for f_ in ("fvSchemes", "fvSolution"):                  # numerics as our other conjugate cases (cfd/A_cht_m0)
    for reg, src in (("fluid", "fluid"), ("solid", "pins")):
        txt = open(os.path.join(cfd_case("A_cht_m0"), "system", src, f_)).read()
        txt = txt.split("\n", 1)[1] if txt.startswith("FoamFile") else txt
        if RAS and reg == "fluid":
            txt = (txt.replace("div(phi,K) bounded Gauss upwind;", "div(phi,K) bounded Gauss upwind; div(phi,k) bounded Gauss limitedLinear 1;"
                               f" div(phi,{W2}) bounded Gauss limitedLinear 1;")
                   .replace("  U { solver", f'  "(U|k|{W2})" {{ solver').replace("U 0.7; h 1;", f"U 0.7; h 1; k 0.7; {W2} 0.7;"))
            if f_ == "fvSchemes":
                txt += "wallDist { method meshWave; }\n"
            assert ("div(phi,k)" in txt) if f_ == "fvSchemes" else (f"(U|k|{W2})" in txt and f"{W2} 0.7" in txt)
        w(f"system/{reg}/{f_}", txt)
fo = lambda name, body: f"  {name} {{ {body} writeControl timeStep; writeInterval 50; log true; }}\n"
sfv = "type surfaceFieldValue; libs (fieldFunctionObjects); writeFields false;"
w("system/controlDict", "application chtMultiRegionSimpleFoam; startFrom latestTime; startTime 0; stopAt endTime; endTime 800;\n"
  "deltaT 1; writeControl timeStep; writeInterval 400; purgeWrite 1; writeFormat binary; writePrecision 8; timeFormat general;\n"
  "runTimeModifiable true;\nfunctions {\n"
  + fo("outletFlux", f"{sfv} region fluid; regionType patch; name outlet; operation weightedSum; weightField phi; fields (T);")
  + fo("outletPhi", f"{sfv} region fluid; regionType patch; name outlet; operation sum; fields (phi);")
  + fo("inletP", f"{sfv} region fluid; regionType patch; name inlet; operation areaAverage; fields (p);")
  + fo("outletP", f"{sfv} region fluid; regionType patch; name outlet; operation areaAverage; fields (p);")
  + fo("heaterT", f"{sfv} region solid; regionType patch; name heater; operation areaAverage; fields (T);")
  + fo("heaterA", f"{sfv} region solid; regionType patch; name heater; operation areaIntegrate; fields (T);")
  + fo("tcPlaneT", f"{sfv} region solid; regionType sampledSurface; name tcPlane; operation areaAverage; fields (T); "
       f"sampledSurfaceDict {{ type cuttingPlane; planeType pointAndNormal; pointAndNormalDict {{ point (0 0 {HTH:.9g}); normal (0 0 1); }} interpolate true; }}")
  + "}\n")
json.dump(dict(paper="Sung & Mudawar 2008 IJHMT single-phase", Re_jet=RE, q_eff=QEFF, q_bottom=Q_BOT, T_in=T_IN, turb=TURB, d_jet=DJ, n_jets=N_JET, Re_d=U_JET * FL["rho"] * DJ / FL["mu"],
               fluid=FL, Pr=Pr, U_jet=U_JET, jet_square_side=S, jets_half=len(XJ), k_cu=K_CU, H_th=HTH, H_w=HW, H_ch=HCH,
               W=W, W_ch=WCH, L=L, cells=N[0] * N[1] * N[2], grid=N,
               flow_unit_cell=N_JET * U_JET * math.pi * DJ ** 2 / 4),
          open(os.path.join(case, "case_meta.json"), "w"), indent=1)
open(os.path.join(case, "Allrun"), "w").write("""#!/bin/bash
# mesh + solve inside the OpenFOAM v2406 container (run_podman.sh). ./Allrun mesh = mesh only. NP = ranks (default 16).
source /usr/lib/openfoam/openfoam2406/etc/bashrc
cd "$(dirname "$0")"
set -e
NP=${NP:-16}
sed -i "s/numberOfSubdomains [0-9]*;/numberOfSubdomains $NP;/" system/decomposeParDict system/*/decomposeParDict
blockMesh > log.blockMesh 2>&1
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
print(f"case written: {case}; Re_jet {RE:.0f}, U_jet {U_JET:.3f} m/s, q_eff {QEFF / 1e4:.0f} W/cm2 (bottom {Q_BOT / 1e4:.1f}), "
      f"T_in {TIN_C:.0f} C, HFE-7100 rho {FL['rho']:.0f} mu {FL['mu'] * 1e3:.3f} mPa s cp {FL['cp']:.0f} k {FL['k']:.4f}, "
      f"grid {N[0]}x{N[1]}x{N[2]} = {N[0] * N[1] * N[2] / 1e6:.2f} M cells")
