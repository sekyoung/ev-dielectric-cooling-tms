"""Moreno et al. 2022 (TPEL 37(10):12474) slot jet onto straight Cu fins, ceramic-free, in our OpenFOAM v2406 conjugate
set-up: run 2 of the reproduction plan (report/phase1/inverter/appendix_cfd_notes.typ, 2026-11-19).

Geometry (refs/Moreno_2022_TPEL_..., Sec. III-A): 5 x 5 mm device on a 10 x 10 mm Cu cell, Cu 2 mm thick; straight fins
0.2 mm thick, 0.425 mm channels (pitch 0.625 mm, 16 fins per device), 4 mm tall, touching the jet plate; one 1.75 mm slot
jet across the fins at the cell centre with a 1 mm slot channel (as in the paper's unit-cell model); the fluid leaves the
channels at both cell ends (pressure outlet).
Domain: quarter device, x 0..5 mm (slot centre -> cell end, along the channels), y 0..5 mm (= 8 pitches, fin mid-planes
on both symmetry planes), z -2 (heated side) .. 4 mm (fins) .. 5 mm (slot inlet). Hex mesh from blockMesh only: every
fin and channel edge is a grid line (dy 0.025 mm: fin 8 cells, channel 17 cells).
Modes:
  device    fluid B = AmpCool AC-100 at 70 C (Table I: k 0.13, rho 761, cp 2326, mu 2.5e-3), q'' = 50 W/cm2 on the 5 x 5 mm
            device area under the Cu (quarter: 2.5 x 2.5 mm) -> R''_th,c-f = (T_case - T_in)/q'' (Eq. 6), compared with the
            measured Fig. 16 (q'' on the device area, user decision 11-19).
  unitcell  fluid A = Alpha 6 at 70 C (Table I: k 0.14, rho 793, cp 2308, mu 9.1e-3), q'' = 50 W/cm2 on the whole bottom
            -> HTC = q''/(T_fin-base,avg - T_in) (Eq. 5), compared with the paper's own unit-cell CFD (Fig. 7, 1.75 mm slot).
Cu k = 390 (Table I). Laminar (slot Re ~ 350).
Optional channel/fin widths (2026-11-19, 'why do Moreno's fins beat the gyroid' test): [channel_mm=0.425] [fin_mm=0.2];
  5 mm / (channel + fin) must be an integer (e.g. 1.0 / 0.25 -> 4 pitches, 8 fins per device: meets the 1 mm rule).
Usage: .venv/bin/python tools/phase1/inverter/cfd_case_moreno.py <case_dir> <total flow L/min for 12 devices: 1|2|4.1> [device|unitcell] [channel_mm] [fin_mm]
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import sys
import sys as _sys; _sys.path.insert(0, os.path.join(projpaths.ROOT, "calc")); from cfdpaths import cfd_case  # noqa: E402,E702  (cfd/<topic>/<case>, 11-25)

case = sys.argv[1]
from cfdpaths import guard_case; guard_case(case)  # committed set-up is what ran: CFD_OVERWRITE=1 to replace
QTOT = float(sys.argv[2])
MODE = sys.argv[3] if len(sys.argv) > 3 else "device"
FL = {"device": dict(rho=761.0, cp=2326.0, k=0.13, mu=2.5e-3, name="AC-100 (fluid B)"),
      "unitcell": dict(rho=793.0, cp=2308.0, k=0.14, mu=9.1e-3, name="Alpha 6 (fluid A)")}[MODE]
K_CU, Q2, T_IN = 390.0, 50e4, 343.15
Q4 = QTOT / 60000 / 12 / 4                          # quarter of the flow per device
XS, X1, Y1, ZB, HF, HS = 0.875e-3, 5e-3, 5e-3, -2e-3, 4e-3, 5e-3
CH = float(sys.argv[4]) * 1e-3 if len(sys.argv) > 4 else 0.425e-3
FIN = float(sys.argv[5]) * 1e-3 if len(sys.argv) > 5 else 0.2e-3
PITCH = CH + FIN
NP_ = round(Y1 / PITCH)
assert abs(NP_ * PITCH - Y1) < 1e-9, "5 mm must hold an integer number of pitches"
V_SLOT = Q4 / (XS * Y1)
Pr = FL["mu"] * FL["cp"] / FL["k"]
HDR = "FoamFile {{ version 2.0; format ascii; class {cls}; object {obj}; }}\n"
BC = '#includeEtc "caseDicts/setConstraintTypes"'


def w(rel, body, cls="dictionary"):
    path = os.path.join(case, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(HDR.format(cls=cls, obj=os.path.basename(rel)) + body)


# ---------------- blockMesh: x planes (0, slot edge, cell end), z planes (bottom, fin base, fin top, slot top)
X, Z, YN = [0.0, XS, X1], [ZB, 0.0, HF, HS], 200
NX, NZ = [10, 41], [10, 40, 10]
vid = lambda i, j, k: (k * 2 + j) * 3 + i
verts = [(X[i], (0.0, Y1)[j], Z[k]) for k in range(4) for j in range(2) for i in range(3)]
blocks, faces = [], {}
SIDE = dict(xmin=(0, 4, 7, 3), xmax=(1, 2, 6, 5), ymin=(0, 1, 5, 4), ymax=(3, 7, 6, 2), zmin=(0, 3, 2, 1), zmax=(4, 5, 6, 7))
for (i, k) in [(0, 0), (1, 0), (0, 1), (1, 1), (0, 2)]:
    hv = [vid(i, 0, k), vid(i + 1, 0, k), vid(i + 1, 1, k), vid(i, 1, k),
          vid(i, 0, k + 1), vid(i + 1, 0, k + 1), vid(i + 1, 1, k + 1), vid(i, 1, k + 1)]
    blocks.append(f"hex ({' '.join(map(str, hv))}) ({NX[i]} {YN} {NZ[k]}) simpleGrading (1 1 1)")
    pat = dict(xmin="symX0" if i == 0 else None, ymin="symY0", ymax="symY1",
               xmax={0: "baseEnd", 1: "outlet", 2: "slotWall"}[k] if (i == 1 or k == 2) else None,
               zmin="bottom" if k == 0 else None,
               zmax={(1, 1): "cover", (0, 2): "inlet"}.get((i, k)))
    for side, name in pat.items():
        if name:
            faces.setdefault(name, []).append("(" + " ".join(str(hv[q]) for q in SIDE[side]) + ")")
ptype = dict(symX0="symmetry", symY0="symmetry", symY1="symmetry", inlet="patch", outlet="patch")
w("system/blockMeshDict", "convertToMeters 1;\nvertices (\n" + "".join(f"  ({x:.9g} {y:.9g} {z:.9g})\n" for x, y, z in verts)
  + ");\nblocks (\n" + "".join(f"  {b}\n" for b in blocks) + ");\nboundary (\n"
  + "".join(f"  {n} {{ type {ptype.get(n, 'wall')}; faces ({' '.join(f)}); }}\n" for n, f in faces.items())
  + ");\nmergePatchPairs ();\n")

# ---------------- solid = Cu base (z < 0) + fins (half fins on both symmetry planes); heater patch on the bottom
fins = [(0.0, FIN / 2)] + [(FIN / 2 + CH + j * PITCH, FIN / 2 + CH + j * PITCH + FIN) for j in range(NP_ - 1)] \
       + [(Y1 - FIN / 2, Y1)]
eps = 1e-7
boxes = " ".join(f"(-1 {y0 - eps:.9g} 0) (1 {y1 + eps:.9g} {HF + eps:.9g})" for y0, y1 in fins)
hx = 2.5e-3 if MODE == "device" else 1.0
w("system/topoSetDict", f"""actions (
  {{ name solidCells; type cellSet; action new; source boxToCell; boxes ((-1 -1 -1) (1 1 0)); }}
  {{ name solidCells; type cellSet; action add; source boxToCell; boxes ({boxes}); }}
  {{ name solid; type cellZoneSet; action new; source setToCellZone; set solidCells; }}
  {{ name fluidCells; type cellSet; action new; source cellToCell; set solidCells; }}
  {{ name fluidCells; type cellSet; action invert; }}
  {{ name fluid; type cellZoneSet; action new; source setToCellZone; set fluidCells; }}
  {{ name heaterFaces; type faceSet; action new; source patchToFace; patch bottom; }}
  {{ name heaterFaces; type faceSet; action subset; source boxToFace; boxes ((-1 -1 -1) ({hx:.9g} {hx:.9g} {ZB + 1e-6:.9g})); }}
);
""")
w("system/createPatchDict", """pointSync false;
patches ( { name heater; patchInfo { type wall; } constructFrom set; set heaterFaces; } );
""")
for r in ("", "fluid/", "solid/"):
    w(f"system/{r}decomposeParDict", "numberOfSubdomains 16; method scotch;\n")
w("system/fvSchemes", "ddtSchemes { default steadyState; } gradSchemes { default Gauss linear; } divSchemes { default none; }\n"
  "laplacianSchemes { default Gauss linear corrected; } interpolationSchemes { default linear; } snGradSchemes { default corrected; }\n")
w("system/fvSolution", "solvers { }\n")
w("constant/regionProperties", "regions ( fluid (fluid) solid (solid) );\n")
w("constant/fluid/thermophysicalProperties", f"""thermoType {{ type heRhoThermo; mixture pureMixture; transport const; thermo hConst;
  equationOfState rhoConst; specie specie; energy sensibleEnthalpy; }}
mixture {{ specie {{ molWeight 200; }} equationOfState {{ rho {FL['rho']}; }}
  thermodynamics {{ Cp {FL['cp']}; Hf 0; }} transport {{ mu {FL['mu']}; Pr {Pr:.6g}; }} }}
""")
for g in ("constant/fluid/g", "constant/g"):
    w(g, "dimensions [0 1 -2 0 0 0 0]; value (0 0 0);\n", cls="uniformDimensionedVectorField")
for f in ("momentumTransport", "turbulenceProperties"):
    w(f"constant/fluid/{f}", "simulationType laminar;\n")
w("constant/solid/thermophysicalProperties", f"""thermoType {{ type heSolidThermo; mixture pureMixture; transport constIso; thermo hConst;
  equationOfState rhoConst; specie specie; energy sensibleEnthalpy; }}
mixture {{ specie {{ molWeight 63.5; }} transport {{ kappa {K_CU}; }} thermodynamics {{ Hf 0; Cp 385; }}
  equationOfState {{ rho 8960; }} }}
""")
w("0.orig/fluid/U", f"""dimensions [0 1 -1 0 0 0 0]; internalField uniform (0 0 0);
boundaryField {{ ".*" {{ type noSlip; }} {BC}
  inlet {{ type flowRateInletVelocity; volumetricFlowRate constant {Q4:.6g}; extrapolateProfile false; value uniform (0 0 {-V_SLOT:.6g}); }}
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
w("0.orig/solid/T", f"""dimensions [0 0 0 1 0 0 0]; internalField uniform {T_IN + 10};
boundaryField {{ ".*" {{ type zeroGradient; }} {BC}
  heater {{ type externalWallHeatFluxTemperature; mode flux; q uniform {Q2:.6g}; kappaMethod solidThermo; value uniform {T_IN + 10}; }}
  solid_to_fluid {{ type compressible::turbulentTemperatureCoupledBaffleMixed; Tnbr T; kappaMethod solidThermo; value uniform {T_IN + 10}; }} }}
""", cls="volScalarField")
w("0.orig/solid/p", f"""dimensions [1 -1 -2 0 0 0 0]; internalField uniform 1e5;
boundaryField {{ ".*" {{ type calculated; value uniform 1e5; }} {BC} }}
""", cls="volScalarField")
for f_ in ("fvSchemes", "fvSolution"):                  # numerics as our other conjugate cases (cfd/A_cht_m0)
    for reg, src in (("fluid", "fluid"), ("solid", "pins")):
        txt = open(os.path.join(cfd_case("A_cht_m0"), "system", src, f_)).read()
        w(f"system/{reg}/{f_}", txt.split("\n", 1)[1] if txt.startswith("FoamFile") else txt)
fo = lambda name, body: f"  {name} {{ {body} writeControl timeStep; writeInterval 50; log true; }}\n"
sfv = "type surfaceFieldValue; libs (fieldFunctionObjects); writeFields false;"
w("system/controlDict", "application chtMultiRegionSimpleFoam; startFrom latestTime; startTime 0; stopAt endTime; endTime 3000;\n"
  "deltaT 1; writeControl timeStep; writeInterval 500; purgeWrite 1; writeFormat binary; writePrecision 8; timeFormat general;\n"
  "runTimeModifiable true;\nfunctions {\n"
  + fo("outletFlux", f"{sfv} region fluid; regionType patch; name outlet; operation weightedSum; weightField phi; fields (T);")
  + fo("outletPhi", f"{sfv} region fluid; regionType patch; name outlet; operation sum; fields (phi);")
  + fo("inletP", f"{sfv} region fluid; regionType patch; name inlet; operation areaAverage; fields (p);")
  + fo("outletP", f"{sfv} region fluid; regionType patch; name outlet; operation areaAverage; fields (p);")
  + fo("heaterT", f"{sfv} region solid; regionType patch; name heater; operation areaAverage; fields (T);")
  + fo("heaterA", f"{sfv} region solid; regionType patch; name heater; operation areaIntegrate; fields (T);")
  + fo("finBaseT", f"{sfv} region solid; regionType sampledSurface; name finBase; operation areaAverage; fields (T); "
       "sampledSurfaceDict { type cuttingPlane; planeType pointAndNormal; pointAndNormalDict { point (0 0 -1e-6); normal (0 0 1); } interpolate true; }")
  + "}\n")
json.dump(dict(paper="Moreno 2022 TPEL", mode=MODE, fluid=FL, flow_total_lpm=QTOT, Q_quarter=Q4, v_slot=V_SLOT,
               Re_slot=FL["rho"] * V_SLOT * 2 * XS * 2 / FL["mu"], Pr=Pr, q=Q2, T_in=T_IN, k_cu=K_CU, fin=FIN, channel=CH, pitch=PITCH, fins_per_device=2 * NP_,
               slot_half=XS, X1=X1, Y1=Y1, t_base=-ZB, H_fin=HF, heater_quarter=hx if MODE == "device" else None,
               cells=sum(NX[i] * YN * NZ[k] for (i, k) in [(0, 0), (1, 0), (0, 1), (1, 1), (0, 2)])),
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
print(f"case written: {case}; {MODE} {FL['name']}, {QTOT} L/min total -> slot {V_SLOT:.3f} m/s, Pr {Pr:.1f}, "
      f"{json.load(open(os.path.join(case, 'case_meta.json')))['cells'] / 1e6:.2f} M cells")
