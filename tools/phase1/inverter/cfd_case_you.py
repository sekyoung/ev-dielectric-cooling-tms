"""Validation of our gyroid conjugate CFD set-up against MEASURED data: You et al. 2024 (refs/You_2024_ICHMT_...,
Int. Commun. Heat Mass Transf. 159:108278), uniform gyroid TPMS channel (2026-11-19, final report §3.3).

Geometry (paper Table 2, Fig. 1, Fig. 5): square channel 16 x 16 mm inside, 96 mm long, wall 3 mm (AlSi10Mg, Table 5:
k 103, rho 2650, cp 920); six gyroid unit cells alpha = 16 mm along the flow, total porosity 75 % (solid 25 %), solid
where phi < C (Eq. 1, 3: cos X sin Y + cos Y sin Z + cos Z sin X); adiabatic fluid extensions of 50 mm at both ends.
Which of the paper's two gyroid orientations (A or B) this formula gives is not stated; measured R_total of A and B
differ by <= 3 % (Fig. 6a).
Boundary conditions (Sec. 3.2, Table 6): water at 25 C inlet (Table 5: rho 998.2, cp 4182, k 0.6; mu not given ->
0.89e-3 Pa s, water at 25 C, assumption), uniform inlet velocity v_in over the 16 x 16 mm duct, outlet p fixed,
q'' = 300 kW/m2 on the top outer face of the test section (working surface 22 x 96 mm: inferred from Fig. 6b, where
T_ws ~ 67 C at v 0.2 m/s is consistent with R_total 67.8 C/kW only for the 22 mm wide face), other walls adiabatic.
Laminar by default (as our gyroid design runs); the paper used k-epsilon over Re 737-5110. Option keps: standard
kEpsilon with wall functions (nutkWallFunction, epsilonWallFunction), as the paper (11-19 trial). Option sst: kOmegaSST,
low-Re wall treatment (nutLowReWallFunction), inlet 5 % intensity, mixing length 0.07 x 16 mm (as tools/phase1/inverter/cfd_case_osman.py).
Data reduction (paper Eq. 23): R_total = (T_ws,avg - T_fluid,avg) / Q, T_fluid,avg ~ (T_in + T_out)/2,
T_out = T_in + Q/(mdot cp); dp over the TPMS section from planes at x = 0 and x = 96 mm (calc/phase1/inverter/cfd_repro_post.py).
Mesh: multi-block blockMesh (fluid duct + 3 mm wall shell only over the test section), snappyHexMesh on the gyroid STL
(marching cubes, clipped at x = 0 / 96 mm, extended 1 mm into the walls), lattice region refined once, lattice surface twice.
Usage: .venv/bin/python tools/phase1/inverter/cfd_case_you.py <case_dir> <v_in m/s: 0.1..0.5> [dx_mm=0.8] [laminar|sst|keps] [rig|fig5]
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import sys
import numpy as np
from skimage import measure

case = sys.argv[1]
from cfdpaths import guard_case; guard_case(case)  # committed set-up is what ran: CFD_OVERWRITE=1 to replace
V_IN = float(sys.argv[2])
dx = float(sys.argv[3]) * 1e-3 if len(sys.argv) > 3 else 0.8e-3
TURB = (sys.argv[4] if len(sys.argv) > 4 else "laminar").lower()
GEOM = (sys.argv[5] if len(sys.argv) > 5 else "rig").lower()   # rig: 3 mm wall, 22 mm heated face (Fig. 4); fig5: no wall,
assert GEOM in ("rig", "fig5")                                  # q'' on the top face of the 16 mm domain (paper Fig. 5)
assert TURB in ("sst", "keps", "laminar")
RAS = TURB != "laminar"
W2 = "omega" if TURB == "sst" else "epsilon"   # second turbulence field
AL, W, L, T_W, EXT, PHI = 16e-3, 16e-3, 96e-3, 3e-3, 50e-3, 0.75
RHO, CP, K, MU = 998.2, 4182.0, 0.6, 0.89e-3
K_S, RHO_S, CP_S = 103.0, 2650.0, 920.0
Q2, T_IN = 3e5, 298.15
Pr = MU * CP / K
HDR = "FoamFile {{ version 2.0; format ascii; class {cls}; object {obj}; }}\n"
BC = '#includeEtc "caseDicts/setConstraintTypes"'


def w(rel, body, cls="dictionary"):
    path = os.path.join(case, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(HDR.format(cls=cls, obj=os.path.basename(rel)) + body)


# ---------------- gyroid STL (solid where phi < C, C = 25 % quantile -> solid fraction 0.25)
dv, e = AL / 48, 1e-3
gx = np.arange(-2 * dv, L + 2 * dv + dv / 2, dv)
gy = np.arange(-e - 2 * dv, W + e + 2 * dv + dv / 2, dv)
GX, GY, GZ = np.meshgrid(gx, gy, gy, indexing="ij")
k2 = 2 * np.pi / AL
phi = np.cos(k2 * GX) * np.sin(k2 * GY) + np.cos(k2 * GY) * np.sin(k2 * GZ) + np.cos(k2 * GZ) * np.sin(k2 * GX)
t = np.linspace(0, 2 * np.pi, 96, endpoint=False)
T1, T2, T3 = np.meshgrid(t, t, t, indexing="ij")
C = np.quantile(np.cos(T1) * np.sin(T2) + np.cos(T2) * np.sin(T3) + np.cos(T3) * np.sin(T1), 1 - PHI)
g = (C - phi) * 48 / (2 * np.pi)                                     # > 0 in the solid, ~voxel units
XI = 0.05e-3                                                         # caps 0.05 mm inside x = 0 / L (off the block faces)
box = np.minimum.reduce([GX - XI, L - XI - GX, GY + e, W + e - GY, GZ + e, W + e - GZ]) / dv
g = np.minimum(g, box)
g[np.abs(g) < 1e-3] = 1e-3
verts, faces, _, _ = measure.marching_cubes(g, level=0.0, spacing=(dv, dv, dv))
verts += np.array([gx[0], gy[0], gy[0]])
_, first, weld = np.unique(np.round(verts / (1e-4 * dv)).astype(np.int64), axis=0, return_index=True, return_inverse=True)
verts, faces = verts[first], weld.ravel()[faces]
faces = faces[(faces[:, 0] != faces[:, 1]) & (faces[:, 1] != faces[:, 2]) & (faces[:, 2] != faces[:, 0])]
tri = verts[faces]
vol = np.einsum("ij,ij->i", tri[:, 0], np.cross(tri[:, 1], tri[:, 2])).sum() / 6
if vol < 0:
    faces, vol = faces[:, ::-1], -vol
    tri = verts[faces]
edges = np.sort(np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]]), axis=1)
closed = bool(np.all(np.unique(edges, axis=0, return_counts=True)[1] == 2))
inside = (GX > 0) & (GX < L) & (GY > 0) & (GY < W) & (GZ > 0) & (GZ < W)
porosity = float((g[inside] <= 0).mean())
nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-30
rec = np.zeros(len(tri), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("attr", "<u2")])
rec["n"], rec["v"] = nrm, tri
os.makedirs(os.path.join(case, "constant", "triSurface"), exist_ok=True)
with open(os.path.join(case, "constant", "triSurface", "lattice.stl"), "wb") as fh:
    fh.write(b"You 2024 gyroid (tools/phase1/inverter/cfd_case_you.py)".ljust(80, b" "))
    fh.write(np.uint32(len(tri)).tobytes())
    fh.write(rec.tobytes())
# fluid point in the inlet extension (no lattice there)
LOC = (-EXT / 2 + 0.0123e-3, W / 2 + 0.0137e-3, W / 2 + 0.0149e-3)

# ---------------- multi-block background: x planes (-EXT, 0, L, L+EXT), y/z planes (-T_W, 0, W, W+T_W)
XP, YP = [-EXT, 0.0, L, L + EXT], [-T_W, 0.0, W, W + T_W]
n = lambda length: max(1, round(length / dx))
NX, NY = [n(EXT), n(L), n(EXT)], [max(2, n(T_W)), n(W), max(2, n(T_W))]
vid = lambda i, j, k: (k * 4 + j) * 4 + i
verts_b = [(XP[i], YP[j], YP[k]) for k in range(4) for j in range(4) for i in range(4)]
blocks, cnt, owner = [], {}, {}
SIDE = dict(xmin=(0, 4, 7, 3), xmax=(1, 2, 6, 5), ymin=(0, 1, 5, 4), ymax=(3, 7, 6, 2), zmin=(0, 3, 2, 1), zmax=(4, 5, 6, 7))
blist = [(0, 1, 1)] + ([(1, j, k) for j in range(3) for k in range(3)] if GEOM == "rig" else [(1, 1, 1)]) + [(2, 1, 1)]
for (i, j, k) in blist:
    hv = [vid(i, j, k), vid(i + 1, j, k), vid(i + 1, j + 1, k), vid(i, j + 1, k),
          vid(i, j, k + 1), vid(i + 1, j, k + 1), vid(i + 1, j + 1, k + 1), vid(i, j + 1, k + 1)]
    blocks.append(f"hex ({' '.join(map(str, hv))}) ({NX[i]} {NY[j]} {NY[k]}) simpleGrading (1 1 1)")
    for side, q in SIDE.items():
        f = tuple(hv[m] for m in q)
        key = tuple(sorted(f))
        cnt[key] = cnt.get(key, 0) + 1
        owner[key] = f
patches = {}
for key, c in cnt.items():
    if c != 1:
        continue
    f = owner[key]
    cx, cy, cz = (np.mean([verts_b[v][d] for v in f]) for d in range(3))
    if abs(cx + EXT) < 1e-9:
        name = "inlet"
    elif abs(cx - L - EXT) < 1e-9:
        name = "outlet"
    elif abs(cz - (W + T_W if GEOM == "rig" else W)) < 1e-9 and 0 < cx < L:
        name = "bottom"                      # working surface (heater patch carved below); named for the topoSet source
    else:
        name = "walls"
    patches.setdefault(name, []).append("(" + " ".join(map(str, f)) + ")")
ptype = dict(inlet="patch", outlet="patch")
w("system/blockMeshDict", "convertToMeters 1;\nvertices (\n" + "".join(f"  ({x:.9g} {y:.9g} {z:.9g})\n" for x, y, z in verts_b)
  + ");\nblocks (\n" + "".join(f"  {b}\n" for b in blocks) + ");\nboundary (\n"
  + "".join(f"  {nm} {{ type {ptype.get(nm, 'wall')}; faces ({' '.join(fs)}); }}\n" for nm, fs in patches.items())
  + ");\nmergePatchPairs ();\n")
w("system/snappyHexMeshDict", f"""castellatedMesh true; snap true; addLayers false;
geometry {{
  lattice.stl {{ type triSurfaceMesh; name lattice; }}
  testSection {{ type searchableBox; min (0 0 0); max ({L:.9g} {W:.9g} {W:.9g}); }}
}}
castellatedMeshControls {{
  maxLocalCells 8000000; maxGlobalCells 30000000; minRefinementCells 0; maxLoadUnbalance 0.10;
  nCellsBetweenLevels 3; features ();
  refinementSurfaces {{ lattice {{ level (2 2); faceZone lattice; cellZone lattice; cellZoneInside inside; }} }}
  resolveFeatureAngle 30;
  refinementRegions {{ testSection {{ mode inside; levels ((1e15 1)); }} }}
  locationInMesh ({LOC[0]:.9g} {LOC[1]:.9g} {LOC[2]:.9g});
  allowFreeStandingZoneFaces true;
}}
snapControls {{ nSmoothPatch 3; tolerance 2.0; nSolveIter 60; nRelaxIter 5; nFeatureSnapIter 10;
  implicitFeatureSnap true; explicitFeatureSnap false; multiRegionFeatureSnap false; }}
addLayersControls {{ relativeSizes true; layers {{ }} expansionRatio 1.3; finalLayerThickness 0.4; minThickness 0.05;
  nGrow 0; featureAngle 180; nRelaxIter 5; nSmoothSurfaceNormals 1; nSmoothNormals 3; nSmoothThickness 10;
  maxFaceThicknessRatio 0.5; maxThicknessToMedialRatio 0.3; minMedialAxisAngle 90; nBufferCellsNoExtrude 0; nLayerIter 50; }}
meshQualityControls {{ #includeEtc "caseDicts/meshQualityDict"
  minVol {1e-3 * (dx / 4) ** 3:.3g}; nSmoothScale 4; errorReduction 0.75; relaxed {{ maxNonOrtho 75; }} }}
mergeTolerance 1e-6;
""")
ez = 0.25 * dx
shell = " ".join(f"({a})" for a in [
    f"{-ez} {-T_W - ez} {-T_W - ez}) ({L + ez} 0 {W + T_W + ez}", f"{-ez} {W} {-T_W - ez}) ({L + ez} {W + T_W + ez} {W + T_W + ez}",
    f"{-ez} {-T_W - ez} {-T_W - ez}) ({L + ez} {W + T_W + ez} 0", f"{-ez} {-T_W - ez} {W}) ({L + ez} {W + T_W + ez} {W + T_W + ez}"])
shell_line = (f"  {{ name solidCells; type cellSet; action add; source boxToCell; boxes ({shell}); }}\n"
              if GEOM == "rig" else "")
w("system/topoSetDict", f"""actions (
  {{ name solidCells; type cellSet; action new; source zoneToCell; zones (lattice); }}
{shell_line}  {{ name lattice; type cellZoneSet; action remove; }}
  {{ name allFluid; type cellSet; action new; source cellToCell; set solidCells; }}
  {{ name allFluid; type cellSet; action invert; }}
  {{ name fluidCells; type cellSet; action new; source regionToCell; set allFluid; nErode 0;
    insidePoints (({LOC[0]:.9g} {LOC[1]:.9g} {LOC[2]:.9g})); }}
  {{ name pockets; type cellSet; action new; source cellToCell; sets (allFluid); }}
  {{ name pockets; type cellSet; action subtract; source cellToCell; sets (fluidCells); }}
  {{ name solidCells; type cellSet; action add; source cellToCell; sets (pockets); }}
  {{ name solid; type cellZoneSet; action new; source setToCellZone; set solidCells; }}
  {{ name fluid; type cellZoneSet; action new; source setToCellZone; set fluidCells; }}
  {{ name heaterFaces; type faceSet; action new; source patchToFace; patch bottom; }}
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
mixture {{ specie {{ molWeight 18; }} equationOfState {{ rho {RHO}; }}
  thermodynamics {{ Cp {CP}; Hf 0; }} transport {{ mu {MU}; Pr {Pr:.6g}; }} }}
""")
for gp in ("constant/fluid/g", "constant/g"):
    w(gp, "dimensions [0 1 -2 0 0 0 0]; value (0 0 0);\n", cls="uniformDimensionedVectorField")
turb = ("simulationType RAS;\nRAS { model %s; turbulence on; printCoeffs on; }\n" % ("kOmegaSST" if TURB == "sst" else "kEpsilon") if RAS
        else "simulationType laminar;\n")
for f in ("momentumTransport", "turbulenceProperties"):
    w(f"constant/fluid/{f}", turb)
w("constant/solid/thermophysicalProperties", f"""thermoType {{ type heSolidThermo; mixture pureMixture; transport constIso; thermo hConst;
  equationOfState rhoConst; specie specie; energy sensibleEnthalpy; }}
mixture {{ specie {{ molWeight 27; }} transport {{ kappa {K_S}; }} thermodynamics {{ Hf 0; Cp {CP_S}; }}
  equationOfState {{ rho {RHO_S}; }} }}
""")
QV = V_IN * W * W
w("0.orig/fluid/U", f"""dimensions [0 1 -1 0 0 0 0]; internalField uniform ({V_IN} 0 0);
boundaryField {{ ".*" {{ type noSlip; }} {BC}
  inlet {{ type flowRateInletVelocity; volumetricFlowRate constant {QV:.6e}; extrapolateProfile false; value uniform ({V_IN} 0 0); }}
  outlet {{ type inletOutlet; inletValue uniform (0 0 0); value uniform ({V_IN} 0 0); }} }}
""", cls="volVectorField")
w("0.orig/fluid/p_rgh", f"""dimensions [1 -1 -2 0 0 0 0]; internalField uniform 1e5;
boundaryField {{ ".*" {{ type fixedFluxPressure; value uniform 1e5; }} {BC}
  outlet {{ type fixedValue; value uniform 1e5; }} }}
""", cls="volScalarField")
w("0.orig/fluid/p", f"""dimensions [1 -1 -2 0 0 0 0]; internalField uniform 1e5;
boundaryField {{ ".*" {{ type calculated; value uniform 1e5; }} {BC} }}
""", cls="volScalarField")
fluid_heater = ("" if GEOM == "rig" else
                f"  heater {{ type externalWallHeatFluxTemperature; mode flux; q uniform {Q2:.6g}; kappaMethod fluidThermo; value uniform {T_IN}; }}\n")
w("0.orig/fluid/T", f"""dimensions [0 0 0 1 0 0 0]; internalField uniform {T_IN};
boundaryField {{ ".*" {{ type zeroGradient; }} {BC}
{fluid_heater}  inlet {{ type fixedValue; value uniform {T_IN}; }}
  outlet {{ type inletOutlet; inletValue uniform {T_IN}; value uniform {T_IN}; }}
  fluid_to_solid {{ type compressible::turbulentTemperatureCoupledBaffleMixed; Tnbr T; kappaMethod fluidThermo; value uniform {T_IN}; }} }}
""", cls="volScalarField")
if RAS:
    kin = 1.5 * (0.05 * V_IN) ** 2                      # 5 % intensity
    om = kin ** 0.5 / (0.09 ** 0.25 * 0.07 * W)         # mixing length 0.07 x duct width
    eps = 0.09 ** 0.75 * kin ** 1.5 / (0.07 * W)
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
  heater {{ type externalWallHeatFluxTemperature; mode flux; q uniform {Q2:.6g}; kappaMethod solidThermo; value uniform {T_IN + 20}; }}
  solid_to_fluid {{ type compressible::turbulentTemperatureCoupledBaffleMixed; Tnbr T; kappaMethod solidThermo; value uniform {T_IN + 20}; }} }}
""", cls="volScalarField")
w("0.orig/solid/p", f"""dimensions [1 -1 -2 0 0 0 0]; internalField uniform 1e5;
boundaryField {{ ".*" {{ type calculated; value uniform 1e5; }} {BC} }}
""", cls="volScalarField")
ROOT = projpaths.ROOT
import sys as _sys; _sys.path.insert(0, os.path.join(projpaths.ROOT, "calc")); from cfdpaths import cfd_case  # noqa: E402,E702  (cfd/<topic>/<case>, 11-25)
for f_ in ("fvSchemes", "fvSolution"):
    for reg, src in (("fluid", "fluid"), ("solid", "pins")):
        txt = open(os.path.join(cfd_case("A_cht_m0"), "system", src, f_)).read()
        txt = txt.split("\n", 1)[1] if txt.startswith("FoamFile") else txt
        if RAS and reg == "fluid":
            txt = (txt.replace("div(phi,K) bounded Gauss upwind;", "div(phi,K) bounded Gauss upwind; div(phi,k) bounded Gauss limitedLinear 1;"
                               f" div(phi,{W2}) bounded Gauss limitedLinear 1;")
                   .replace("  U { solver", f'  "(U|k|{W2})" {{ solver').replace("U 0.7; h 1;", f"U 0.7; h 1; k 0.7; {W2} 0.7;"))
            if f_ == "fvSchemes":
                txt += "wallDist { method meshWave; }\n"          # SST needs the wall distance (as tools/phase1/inverter/cfd_case_osman.py)
            assert ("div(phi,k)" in txt) if f_ == "fvSchemes" else (f"(U|k|{W2})" in txt and f"{W2} 0.7" in txt)
        w(f"system/{reg}/{f_}", txt)
fo = lambda name, body: f"  {name} {{ {body} writeControl timeStep; writeInterval 50; log true; }}\n"
sfv = "type surfaceFieldValue; libs (fieldFunctionObjects); writeFields false;"
plane = lambda x0: ("regionType sampledSurface; name p%d; operation areaAverage; fields (p); sampledSurfaceDict { type cuttingPlane; "
                    "planeType pointAndNormal; pointAndNormalDict { point (%.9g 0 0); normal (1 0 0); } interpolate true; }" % (round(x0 * 1e3), x0))
# SST: steady by 1500 iterations (user, 11-19); laminar 3000
w("system/controlDict", "application chtMultiRegionSimpleFoam; startFrom latestTime; startTime 0; stopAt endTime; "
  f"endTime {1500 if RAS else 3000};\n"
  "deltaT 1; writeControl timeStep; writeInterval 500; purgeWrite 1; writeFormat binary; writePrecision 8; timeFormat general;\n"
  "runTimeModifiable true;\nfunctions {\n"
  + fo("outletFlux", f"{sfv} region fluid; regionType patch; name outlet; operation weightedSum; weightField phi; fields (T);")
  + fo("outletPhi", f"{sfv} region fluid; regionType patch; name outlet; operation sum; fields (phi);")
  + fo("inletP", f"{sfv} region fluid; regionType patch; name inlet; operation areaAverage; fields (p);")
  + fo("outletP", f"{sfv} region fluid; regionType patch; name outlet; operation areaAverage; fields (p);")
  + fo("planeP0", f"{sfv} region fluid; {plane(1e-4)}")
  + fo("planeP96", f"{sfv} region fluid; {plane(L - 1e-4)}")
  + fo("heaterT", f"{sfv} region solid; regionType patch; name heater; operation areaAverage; fields (T);")
  + fo("heaterA", f"{sfv} region solid; regionType patch; name heater; operation areaIntegrate; fields (T);")
  + ("" if GEOM == "rig" else
     fo("heaterTf", f"{sfv} region fluid; regionType patch; name heater; operation areaAverage; fields (T);")
     + fo("heaterAf", f"{sfv} region fluid; regionType patch; name heater; operation areaIntegrate; fields (T);"))
  + "}\n")
json.dump(dict(paper="You 2024 ICHMT gyroid channel", v_in=V_IN, turb=TURB, flow=QV, alpha=AL, W=W, L=L, t_wall=T_W, ext=EXT,
               porosity_target=PHI, porosity_lattice=porosity, stl_closed=closed, stl_triangles=len(tri),
               rho=RHO, cp=CP, k=K, mu=MU, Pr=Pr, k_s=K_S, q=Q2, T_in=T_IN, geom=GEOM, A_heater_nominal=((W + 2 * T_W) if GEOM == "rig" else W) * L, dx=dx,
               Re_duct=RHO * V_IN * W / MU, background_cells=sum(NX[i] * NY[j] * NY[k] for (i, j, k) in blist)),
          open(os.path.join(case, "case_meta.json"), "w"), indent=1)
open(os.path.join(case, "Allrun"), "w").write("""#!/bin/bash
# mesh + solve inside the OpenFOAM v2406 container (run_podman.sh). ./Allrun mesh = mesh only. NP = ranks (default 16).
source /usr/lib/openfoam/openfoam2406/etc/bashrc
cd "$(dirname "$0")"
set -e
NP=${NP:-16}
sed -i "s/numberOfSubdomains [0-9]*;/numberOfSubdomains $NP;/" system/decomposeParDict system/*/decomposeParDict
blockMesh > log.blockMesh 2>&1
snappyHexMesh -overwrite > log.snappyHexMesh 2>&1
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
print(f"case written: {case}; v_in {V_IN} m/s (Re_duct {RHO * V_IN * W / MU:.0f}), STL {len(tri)} tri closed {closed}, "
      f"lattice porosity {porosity:.3f} (target {PHI}), solid volume {vol * 1e9:.0f} mm3, "
      f"background {json.load(open(os.path.join(case, 'case_meta.json')))['background_cells']} cells")
