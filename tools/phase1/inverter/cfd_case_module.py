"""Gyroid optimisation in OUR envelope (user 11-20, top priority): one inverter module of design A + E with a gyroid
lattice, conjugate CFD (OpenFOAM v2406 chtMultiRegionSimpleFoam), so that flow-path and lattice variants can be
compared on the same dies, fluid, flow and mesh rules. Results -> calc/phase1/inverter/cfd_module_post.py, appendix_cfd_notes.typ (O-steps).

Module (calc/phase1/inverter_deprecated/fd_conduction.py, calc/phase1/inverter_deprecated/stack.py, Phase 1): 30 x 34 mm Cu spreader, 3 mm thick (ceramic-free E); six
5 x 5 mm dies at x = 4.5..9.5 and 20.5..25.5 mm, y = 6.96..11.96 / 14.5..19.5 / 22.04..27.04 mm, 113 W each (uniform
flux on the die footprint, die/solder not modelled -> T on the footprint = base temperature under the die);
AC-110 at 65 C (calc/fluids.ac110), 3.33 L/min per module (A's flow) unless the flow argument says otherwise.
Domain: half the module width (y' = y - 17 mm from 0 (symmetry, middle die centre) to 17 mm (side wall)), z from
-3 mm (die side) via 0 (lattice root) to H = 4 mm (cover); lattice F-2: network gyroid a = 2.5 mm, porosity graded
0.5 (root) -> 0.8 (cover), laminar (slot Re ~ 440, AC-110 nu 4.2e-6 m2/s).
Feeds (step O1):
  par  : parallel flow, x = 0..30 mm, inlet = x = 0 face (fluid part), outlet = x = 30 face (the current F-2).
  jet  : E3-type slots: 1 mm slots in the cover over each die (x 6.5..7.5, along the die length in y), outlets = 1 mm
         cover strips at the module ends and middle; symmetry x = 0 and 15 mm -> domain x = 0..15 mm (Q/4).
  jetc : as jet, with the lattice cleared under the slot (column 1 mm wide down to z = 1 mm: the jet reaches the root
         region before it enters the lattice, as Osman's jet on pins without the central pins).
  pins : design A (Phase 1 selection D11, A + E): staggered round Cu pins d 0.75 mm, S_T 1.75 x S_L 1.52 mm, 6 mm tall,
         parallel flow along the module as par (end inlet/outlet, half module).
  sung : the best CFD-backed hybrid at the DOE 1 mm rule (Sung & Mudawar layout, T27): the same 1 mm slots feeding straight
         Cu fins along x with 1 mm channels at 1.83 mm pitch over the whole module (no lattice), outlets as jet.
Step O2+ options as key=value after the positional args: phi_off=<root>,<tip> = porosity away from the dies (the die
footprint + 1 mm keeps 0.5 -> 0.8, blended over the next 1 mm), e.g. phi_off=0.8,0.9 (open bypass lattice outside).
Data reduction: T_max and area-mean T on each die footprint (solid patches heater1..), dp = inlet - outlet area mean
p (static), outlet enthalpy flux for the energy balance.
visc=var (11-26): temperature-dependent AC-110 viscosity (tabulated, 0-427 C from calc/fluids.ac110; extrapolated above
100 C); density, c_p and k stay at their 65 C values, everything else unchanged (suffix _viscvar).
tin=<C>, qdie=<W> (12-03): inlet temperature and heat per die (default 65 C, 113 W), for checks at the loop operating point.
Usage: .venv/bin/python tools/phase1/inverter/cfd_case_module.py <par|jet|jetc|sung|pins> [flow L/min/module=3.33] [cells_per_a=16] [phi_off=r,t] [visc=var] [tin=C] [qdie=W]
       -> cfd/mod_<feed>_q<flow>[_c<cells>]
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import sys

import numpy as np
from scipy import ndimage
from skimage import measure

ROOT = projpaths.ROOT
import sys as _sys; _sys.path.insert(0, os.path.join(projpaths.ROOT, "calc")); from cfdpaths import cfd_case  # noqa: E402,E702  (cfd/<topic>/<case>, 11-25)
sys.path.insert(0, os.path.join(ROOT, "calc"))
import fluids  # noqa: E402
from tpms_check import max_passing_sphere  # noqa: E402

FEED = sys.argv[1]
assert FEED in ("par", "jet", "jetc", "sung", "pins")
END_FED = FEED in ("par", "pins")                # inlet/outlet = the x = 0 / x = 30 mm faces
QLPM = float(sys.argv[2]) if len(sys.argv) > 2 else 10 / 3
CPA = int(sys.argv[3]) if len(sys.argv) > 3 else 16
OPT = dict(kv.split("=", 1) for kv in sys.argv[4:] if "=" in kv)   # step O2+ options, key=value
a, H, T_S, PHI = 2.5e-3, 4e-3, 3e-3, (0.5, 0.8)
if FEED == "pins":                                # design A (D11): pins 6 mm tall
    H = 6e-3
# O2 option phi_off=root,tip: porosity away from the dies (die footprint + 1 mm margin keeps PHI, 1 mm smooth blend)
PHI_OFF = tuple(float(v) for v in OPT["phi_off"].split(",")) if "phi_off" in OPT else None
K_CU, RHO_CU = 383.5, 8960.0                      # as cfd_case_F (Phase 1 Cu)
T_IN = 273.15 + float(OPT.get("tin", 65.0))     # option tin=<C> (12-03, examiner M8): inlet T; rho, c_p, k (and const mu) at T_in
FL = fluids.ac110(T_IN - 273.15)
Q_DIE, A_DIE = float(OPT.get("qdie", 113.0)), 25e-6   # option qdie=<W> (12-03): heat per die
W = 17e-3
SLOT, STRIP = 1e-3, 0.5e-3                        # slot width; half outlet slot at each symmetry end
L = 30e-3 if END_FED else 15e-3
QV = QLPM / 60000 / (2 if END_FED else 4)   # flow through this domain
DIES = [(4.5e-3, 9.5e-3, 0.0, 2.5e-3), (4.5e-3, 9.5e-3, 5.04e-3, 10.04e-3)]   # (x0, x1, y0, y1), y' local
if END_FED:
    DIES += [(20.5e-3, 25.5e-3, 0.0, 2.5e-3), (20.5e-3, 25.5e-3, 5.04e-3, 10.04e-3)]
SLOTS = [(6.5e-3, 7.5e-3, y0, y1) for (_, _, y0, y1) in DIES[:2]] if not END_FED else []
# option jets=N (user 11-21): N slot strips 1 mm wide spread evenly along each die (centres x0 + (i + 1/2) 5 mm / N) instead
# of one central slot; with sung's full-height fins this gives N 1 x 1 mm jet holes per channel per die, as Sung's jet rows
if "jets" in OPT and not END_FED:
    NJ = int(OPT["jets"])
    SLOTS = [(x0 + (i + 0.5) * (x1 - x0) / NJ - SLOT / 2, x0 + (i + 0.5) * (x1 - x0) / NJ + SLOT / 2, y0, y1)
             for (x0, x1, y0, y1) in DIES[:2] for i in range(NJ)]
tag = (f"mod_{FEED}_q{QLPM:.3g}" + ("" if CPA == 16 else f"_c{CPA}")
       + "".join(f"_{k}{v.replace(',', '-')}" for k, v in sorted(OPT.items())))
case = os.path.join(cfd_case(tag))
from cfdpaths import guard_case; guard_case(case)  # committed set-up is what ran: CFD_OVERWRITE=1 to replace
os.makedirs(os.path.join(case, "constant", "triSurface"), exist_ok=True)

# ------------------------------------------------------------------ lattice level set -> closed STL (as cfd_case_F)
x_ = np.linspace(0, 2 * np.pi, 96, endpoint=False)
X_, Y_, Z_ = np.meshgrid(x_, x_, x_, indexing="ij")
F_PERIOD = np.sort((np.sin(X_) * np.cos(Y_) + np.sin(Y_) * np.cos(Z_) + np.sin(Z_) * np.cos(X_)).ravel())
c_of_phi = lambda phi: np.interp(phi, np.linspace(0, 1, F_PERIOD.size), F_PERIOD)
phi_of_z = lambda z: PHI[0] + (PHI[1] - PHI[0]) * np.clip(z / H, 0, 1)
dx = a / CPA
dv = a / 40
e = 4 * dx
z_lo = -T_S
ax = lambda lo, hi: np.arange(lo - e - 2 * dv, hi + e + 2 * dv + dv / 2, dv)
gx, gy, gz = ax(0, L), ax(0, W), ax(z_lo, H)
GX, GY, GZ = np.meshgrid(gx, gy, gz, indexing="ij")
k2 = 2 * np.pi / a
f = np.sin(k2 * GX) * np.cos(k2 * GY) + np.sin(k2 * GY) * np.cos(k2 * GZ) + np.sin(k2 * GZ) * np.cos(k2 * GX)
if PHI_OFF:                                       # die weight 1 over (die + 1 mm), 0 beyond 2 mm, linear between
    dd = np.full(GX.shape, np.inf)
    for (x0, x1, y0, y1) in DIES:
        dx_ = np.maximum(np.maximum(x0 - GX, GX - x1), 0)
        dy_ = np.maximum(np.maximum(y0 - GY, GY - y1), 0) if y0 > 0 else np.maximum(GY - y1, 0)
        dd = np.minimum(dd, np.hypot(dx_, dy_))
    wdie = np.clip((2e-3 - dd) / 1e-3, 0, 1)
    phiz = lambda p_: p_[0] + (p_[1] - p_[0]) * np.clip(GZ / H, 0, 1)
    PHI_FIELD = wdie * phiz(PHI) + (1 - wdie) * phiz(PHI_OFF)
else:
    PHI_FIELD = phi_of_z(GZ)
g = f - c_of_phi(PHI_FIELD)                       # > 0 in the lattice solid
if FEED == "pins":                                # design A (D11, Phase 1 selection) instead of the lattice: round Cu pins
    D_P, ST, SL = 0.75e-3, 1.75e-3, 1.52e-3       # d 0.75 mm, staggered S_T 1.75 (y) x S_L 1.52 mm (x), 1 mm clear gaps,
    dmin = np.full(GX.shape, np.inf)              # full height (tips at the cover); a pin row is centred on y' = 0
    i0 = np.round(GX / SL)
    for k in (-1, 0, 1):
        ii = i0 + k
        off = np.mod(ii, 2) * ST / 2
        yj = np.round((GY - off) / ST) * ST + off
        dmin = np.minimum(dmin, np.hypot(GX - ii * SL, GY - yj))
    g = (D_P / 2 - dmin) / dv
if FEED == "sung":                                # Sung & Mudawar-type hybrid instead of the lattice: straight Cu fins
    W_CH, PITCH = 1.0e-3, 1.83e-3                 # along x, 1 mm channels at Sung's 1.83 mm pitch (2008 Table 1), full height H;
    yy = GY - np.round(GY / PITCH) * PITCH        # channel centred on y' = 0 (middle die centre), so the 1 mm slots over the
    g = (np.abs(yy) - W_CH / 2) / dv              # dies feed the channels from above (slot jets into micro-channels, DOE 1 mm rule)
if FEED == "jetc":                                # clear a 1 mm column under each slot down to z = 1 mm
    for (x0, x1, y0, y1) in SLOTS:
        col = (GX > x0) & (GX < x1) & (GY > y0 - 0.5e-3) & (GY < y1 + 0.5e-3) & (GZ > 1e-3)
        g = np.where(col, np.minimum(g, -1.0), g)
g = np.maximum(g, -GZ / dv)                       # Cu slab below z = 0
box = np.minimum.reduce([GX + e, L + e - GX, GY + e, W + e - GY, GZ - (z_lo - e), H + e - GZ]) / dv
dist = ndimage.distance_transform_edt(g <= 0)
g = np.minimum(g, box)
g[np.abs(g) < 1e-3] = 1e-3
verts, faces, _, _ = measure.marching_cubes(g, level=0.0, spacing=(dv, dv, dv))
verts += np.array([gx[0], gy[0], gz[0]])
_, first, weld = np.unique(np.round(verts / (1e-4 * dv)).astype(np.int64), axis=0, return_index=True, return_inverse=True)
verts, faces = verts[first], weld.ravel()[faces]
faces = faces[(faces[:, 0] != faces[:, 1]) & (faces[:, 1] != faces[:, 2]) & (faces[:, 2] != faces[:, 0])]
tri = verts[faces]
vol = np.einsum("ij,ij->i", tri[:, 0], np.cross(tri[:, 1], tri[:, 2])).sum() / 6
if vol < 0:                                       # outward normals for snappy's inside test
    faces = faces[:, ::-1]
    tri = verts[faces]
nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-30
rec = np.zeros(len(tri), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("attr", "<u2")])
rec["n"], rec["v"] = nrm, tri
with open(os.path.join(case, "constant", "triSurface", "solid.stl"), "wb") as fh:
    fh.write(b"gyroid module lattice (tools/phase1/inverter/cfd_case_module.py)".ljust(80, b" "))   # must not start with "solid"
    fh.write(np.uint32(len(tri)).tobytes())
    fh.write(rec.tobytes())
inside = (GX > 0) & (GX < L) & (GY > 0) & (GY < W) & (GZ > 0) & (GZ < H)
porosity = float((g[inside] <= 0).mean())
cand = (g <= 0) & (GZ > 0.3 * H) & (GZ < 0.7 * H) & (GX > 0.2 * L) & (GX < 0.8 * L) & (GY > 0.2 * W) & (GY < 0.8 * W)
i = np.unravel_index(np.argmax(np.where(cand, dist, -1)), g.shape)
loc = tuple(float(v) for v in (gx[i[0]] + 0.123 * dv, gy[i[1]] + 0.137 * dv, gz[i[2]] + 0.149 * dv))

# ------------------------------------------------------------------ dictionaries
HDR = "FoamFile {{ version 2.0; format ascii; class {cls}; object {obj}; }}\n"


def w(rel, body, cls="dictionary"):
    path = os.path.join(case, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(HDR.format(cls=cls, obj=os.path.basename(rel)) + body)


n = lambda length: max(1, round(length / dx))
nx, ny, nz = n(L), n(W), n(H - z_lo)
xface = "patch" if END_FED else "symmetry"
w("system/blockMeshDict", f"""convertToMeters 1;
vertices ((0 0 {z_lo:.9g}) ({L:.9g} 0 {z_lo:.9g}) ({L:.9g} {W:.9g} {z_lo:.9g}) (0 {W:.9g} {z_lo:.9g})
          (0 0 {H:.9g}) ({L:.9g} 0 {H:.9g}) ({L:.9g} {W:.9g} {H:.9g}) (0 {W:.9g} {H:.9g}));
blocks (hex (0 1 2 3 4 5 6 7) ({nx} {ny} {nz}) simpleGrading (1 1 1));
boundary (
  x0 {{ type {xface}; faces ((0 4 7 3)); }}
  x1 {{ type {xface}; faces ((1 2 6 5)); }}
  sym {{ type symmetry; faces ((0 1 5 4)); }}
  sideWall {{ type wall; faces ((3 7 6 2)); }}
  cover {{ type wall; faces ((4 5 6 7)); }}
  bottom {{ type wall; faces ((0 3 2 1)); }}
);
""")
w("system/snappyHexMeshDict", f"""castellatedMesh true; snap true; addLayers false;
geometry {{ solid.stl {{ type triSurfaceMesh; name solid; }} }}
castellatedMeshControls {{
  maxLocalCells 8000000; maxGlobalCells 30000000; minRefinementCells 0; maxLoadUnbalance 0.10;
  nCellsBetweenLevels 3; features ();
  refinementSurfaces {{ solid {{ level (1 1); faceZone solid; cellZone solid; cellZoneInside inside; }} }}
  resolveFeatureAngle 30; refinementRegions {{ }}
  locationInMesh ({loc[0]:.9g} {loc[1]:.9g} {loc[2]:.9g});
  allowFreeStandingZoneFaces true;
}}
snapControls {{ nSmoothPatch 3; tolerance 2.0; nSolveIter 60; nRelaxIter 5; nFeatureSnapIter 10;
  implicitFeatureSnap true; explicitFeatureSnap false; multiRegionFeatureSnap false; }}
addLayersControls {{ relativeSizes true; layers {{ }} expansionRatio 1.3; finalLayerThickness 0.4; minThickness 0.05;
  nGrow 0; featureAngle 180; nRelaxIter 5; nSmoothSurfaceNormals 1; nSmoothNormals 3; nSmoothThickness 10;
  maxFaceThicknessRatio 0.5; maxThicknessToMedialRatio 0.3; minMedialAxisAngle 90; nBufferCellsNoExtrude 0; nLayerIter 50; }}
meshQualityControls {{ #includeEtc "caseDicts/meshQualityDict"
  minVol {1e-3 * (dx / 2) ** 3:.3g}; nSmoothScale 4; errorReduction 0.75; relaxed {{ maxNonOrtho 75; }} }}
mergeTolerance 1e-6;
""")
ez = 0.25 * dx
box = lambda x0, x1, y0, y1, z: f"({x0:.9g} {y0 - ez:.9g} {z - ez:.9g}) ({x1:.9g} {y1 + ez:.9g} {z + ez:.9g})"
acts, pats = [], []
for k, (x0, x1, y0, y1) in enumerate(DIES, 1):
    acts.append(f"  {{ name h{k}; type faceSet; action new; source patchToFace; patch bottom; }}\n"
                f"  {{ name h{k}; type faceSet; action subset; source boxToFace; boxes ({box(x0, x1, y0, y1, z_lo)}); }}\n")
    pats.append(f"  {{ name heater{k}; patchInfo {{ type wall; }} constructFrom set; set h{k}; }}\n")
if END_FED:
    inl, outl = "x0", "x1"
else:
    inl, outl = "inlet", "outlet"
    acts.append("  { name in; type faceSet; action new; source patchToFace; patch cover; }\n"
                "  { name in; type faceSet; action subset; source boxToFace; boxes ("
                + " ".join(box(x0, x1, y0, y1, H) for (x0, x1, y0, y1) in SLOTS) + "); }\n")
    acts.append("  { name out; type faceSet; action new; source patchToFace; patch cover; }\n"
                "  { name out; type faceSet; action subset; source boxToFace; boxes ("
                + box(-ez, STRIP, 0, W, H) + " " + box(L - STRIP, L + ez, 0, W, H) + "); }\n")
    pats.append("  { name inlet; patchInfo { type patch; } constructFrom set; set in; }\n")
    pats.append("  { name outlet; patchInfo { type patch; } constructFrom set; set out; }\n")
# sung: the full-height fins make every channel a separate fluid region with its own outlet, so all non-solid cells are
# fluid (the sealed-pocket rule below would hand every channel but one to the solid; mesh test 11-20: 69 k fluid cells)
# snappy's zone walk (one seed point) also leaves every channel but the seeded one in the solid zone (mesh test 2), so the
# sung fluid is defined from the channel geometry instead: cell centres inside the channel boxes (z > 0)
if FEED == "sung":
    nch = int(np.ceil(W / 1.83e-3)) + 1
    chb = " ".join(f"({-e:.9g} {k * 1.83e-3 - 0.5e-3:.9g} 0) ({L + e:.9g} {k * 1.83e-3 + 0.5e-3:.9g} {H + e:.9g})" for k in range(nch))
fluid_src = (f"{{ name fluidCells; type cellSet; action new; source boxToCell; boxes ({chb}); }}" if FEED == "sung" else
             f"{{ name fluidCells; type cellSet; action new; source regionToCell; set allFluid; nErode 0;\n"
             f"    insidePoints (({loc[0]:.9g} {loc[1]:.9g} {loc[2]:.9g})); }}")
solid_zone = ("{ name solidCells; type cellSet; action new; source cellToCell; sets (fluidCells); }\n"
              "  { name solidCells; type cellSet; action invert; }\n"
              "  { name solid; type cellZoneSet; action new; source setToCellZone; set solidCells; }" if FEED == "sung" else
              "{ name solid; type cellZoneSet; action add; source setToCellZone; set pockets; }")
w("system/topoSetDict", f"""actions (
  {{ name allFluid; type cellSet; action new; source zoneToCell; zones (solid); }}
  {{ name allFluid; type cellSet; action invert; }}
  {fluid_src}
  {{ name pockets; type cellSet; action new; source cellToCell; sets (allFluid); }}
  {{ name pockets; type cellSet; action subtract; source cellToCell; sets (fluidCells); }}
  {{ name fluid; type cellZoneSet; action new; source setToCellZone; set fluidCells; }}
  {solid_zone}
{"".join(acts)});
""")
w("system/createPatchDict", "pointSync false;\npatches (\n" + "".join(pats) + ");\n")
w("constant/regionProperties", "regions ( fluid (fluid) solid (solid) );\n")
for g_path in ("constant/g", "constant/fluid/g"):
    w(g_path, "dimensions [0 1 -2 0 0 0 0]; value (0 0 0);\n", cls="uniformDimensionedVectorField")
for f_ in ("momentumTransport", "turbulenceProperties"):
    w(f"constant/fluid/{f_}", "simulationType laminar;\n")
Pr = FL["mu"] * FL["cp"] / FL["k"]
if OPT.get("visc") == "var":                      # 11-26: mu(T) of AC-110 as a table (calc/fluids.ac110, Walther fit through the
    TT = np.arange(273.15, 701.0, 2.0)            # datasheet 40/100 C points: EXTRAPOLATED above 100 C); rho, cp, k stay at T_in (65 C default)
    tab = lambda vals: "(" + " ".join(f"({t:.2f} {v:.6g})" for t, v in zip(TT, vals)) + ")"
    const = lambda v: f"((273.15 {v:.6g}) (700.15 {v:.6g}))"
    w("constant/fluid/thermophysicalProperties", f"""thermoType {{ type heRhoThermo; mixture pureMixture; transport tabulated;
  thermo hTabulated; equationOfState icoTabulated; specie specie; energy sensibleEnthalpy; }}
mixture {{ specie {{ molWeight 300; }} equationOfState {{ rho {const(FL['rho'])}; }}
  thermodynamics {{ Hf 0; Sf 0; Cp {const(FL['cp'])}; }}
  transport {{ mu {tab([fluids.ac110(t - 273.15)['mu'] for t in TT])}; kappa {const(FL['k'])}; }} }}
""")
else:
    w("constant/fluid/thermophysicalProperties", f"""thermoType {{ type heRhoThermo; mixture pureMixture; transport const; thermo hConst;
  equationOfState rhoConst; specie specie; energy sensibleEnthalpy; }}
mixture {{ specie {{ molWeight 300; }} equationOfState {{ rho {FL['rho']:.6g}; }}
  thermodynamics {{ Cp {FL['cp']:.6g}; Hf 0; }} transport {{ mu {FL['mu']:.6g}; Pr {Pr:.6g}; }} }}
""")
w("constant/solid/thermophysicalProperties", f"""thermoType {{ type heSolidThermo; mixture pureMixture; transport constIso; thermo hConst;
  equationOfState rhoConst; specie specie; energy sensibleEnthalpy; }}
mixture {{ specie {{ molWeight 63.5; }} transport {{ kappa {K_CU}; }} thermodynamics {{ Hf 0; Cp 385; }}
  equationOfState {{ rho {RHO_CU}; }} }}
""")
sc = '#includeEtc "caseDicts/setConstraintTypes"'
A_in = sum((x1 - x0) * (y1 - y0) for (x0, x1, y0, y1) in SLOTS) if SLOTS else H * W
u0 = QV / A_in
vin = f"(0 0 {-u0:.6g})" if not END_FED else f"({u0:.6g} 0 0)"
w("0.orig/fluid/U", f"""dimensions [0 1 -1 0 0 0 0]; internalField uniform (0 0 0);
boundaryField {{ ".*" {{ type noSlip; }} {sc}
  {inl} {{ type flowRateInletVelocity; volumetricFlowRate constant {QV:.6e}; extrapolateProfile false; value uniform {vin}; }}
  {outl} {{ type inletOutlet; inletValue uniform (0 0 0); value uniform (0 0 0); }} }}
""", cls="volVectorField")
w("0.orig/fluid/p_rgh", f"""dimensions [1 -1 -2 0 0 0 0]; internalField uniform 1e5;
boundaryField {{ ".*" {{ type fixedFluxPressure; value uniform 1e5; }} {sc}
  {outl} {{ type fixedValue; value uniform 1e5; }} }}
""", cls="volScalarField")
w("0.orig/fluid/p", f"""dimensions [1 -1 -2 0 0 0 0]; internalField uniform 1e5;
boundaryField {{ ".*" {{ type calculated; value uniform 1e5; }} {sc} }}
""", cls="volScalarField")
cpl = "type compressible::turbulentTemperatureCoupledBaffleMixed; Tnbr T; kappaMethod {m}; value uniform {v};"
w("0.orig/fluid/T", f"""dimensions [0 0 0 1 0 0 0]; internalField uniform {T_IN};
boundaryField {{ ".*" {{ type zeroGradient; }} {sc}
  {inl} {{ type fixedValue; value uniform {T_IN}; }}
  {outl} {{ type inletOutlet; inletValue uniform {T_IN}; value uniform {T_IN}; }}
  fluid_to_solid {{ {cpl.format(m='fluidThermo', v=T_IN)} }} }}
""", cls="volScalarField")
heat = "".join(f"  heater{k} {{ type externalWallHeatFluxTemperature; mode flux; q uniform {Q_DIE / A_DIE:.6g}; "
               f"kappaMethod solidThermo; value uniform {T_IN + 30}; }}\n" for k in range(1, len(DIES) + 1))
w("0.orig/solid/T", f"""dimensions [0 0 0 1 0 0 0]; internalField uniform {T_IN + 30};
boundaryField {{ ".*" {{ type zeroGradient; }} {sc}
{heat}  solid_to_fluid {{ {cpl.format(m='solidThermo', v=T_IN + 30)} }} }}
""", cls="volScalarField")
w("0.orig/solid/p", f"""dimensions [1 -1 -2 0 0 0 0]; internalField uniform 1e5;
boundaryField {{ ".*" {{ type calculated; value uniform 1e5; }} {sc} }}
""", cls="volScalarField")
fo = lambda nm, body: (f"  {nm} {{ type surfaceFieldValue; libs (fieldFunctionObjects); writeFields false; log true; "
                       f"writeControl timeStep; writeInterval 50; {body} }}\n")
funcs = (fo("outletFlux", f"region fluid; regionType patch; name {outl}; operation weightedSum; weightField phi; fields (T);")
         + fo("inletFlux", f"region fluid; regionType patch; name {inl}; operation weightedSum; weightField phi; fields (T);")
         + fo("inletP", f"region fluid; regionType patch; name {inl}; operation areaAverage; fields (p);")
         + fo("outletP", f"region fluid; regionType patch; name {outl}; operation areaAverage; fields (p);"))
for k in range(1, len(DIES) + 1):
    funcs += fo(f"die{k}Tmax", f"region solid; regionType patch; name heater{k}; operation max; fields (T);")
    funcs += fo(f"die{k}Tavg", f"region solid; regionType patch; name heater{k}; operation areaAverage; fields (T);")
w("system/controlDict", f"""application chtMultiRegionSimpleFoam; startFrom latestTime; startTime 0; stopAt endTime;
endTime 500; deltaT 1; writeControl timeStep; writeInterval 250; purgeWrite 1; writeFormat binary; writePrecision 8;
timeFormat general; runTimeModifiable true;
functions {{
{funcs}}}
""")
for reg in ("", "fluid/", "solid/"):
    w(f"system/{reg}decomposeParDict", "numberOfSubdomains 16; method scotch;\n")
for f_ in ("fvSchemes", "fvSolution"):                  # numerics as the validated A CHT case (cfd/A_cht_m0)
    for reg, src in (("fluid", "fluid"), ("solid", "pins")):
        txt = open(os.path.join(cfd_case("A_cht_m0"), "system", src, f_)).read()
        if reg == "solid" and f_ == "fvSolution":       # 11-20: relTol 0 cost ~760 PCG iterations per step on 2 M cells
            txt = txt.replace("relTol 0;", "relTol 0.01;")
        open(os.path.join(case, "system", reg, f_), "w").write(txt)
    open(os.path.join(case, "system", f_), "w").write(open(os.path.join(cfd_case("A_cht_m0"), "system", f_)).read())
open(os.path.join(case, "Allrun"), "w").write("""#!/bin/bash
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
mpirun -np $NP --use-hwthread-cpus chtMultiRegionSimpleFoam -parallel > log.cht 2>&1
echo DONE
""")
os.chmod(os.path.join(case, "Allrun"), 0o755)
open(os.path.join(case, "run_podman.sh"), "w").write(open(os.path.join(cfd_case("sungf_q50_re2320_keps"), "run_podman.sh")).read())
os.chmod(os.path.join(case, "run_podman.sh"), 0o755)
d_pass, _ = max_passing_sphere(PHI[0], a * 1e3)
json.dump(dict(generator="tools/phase1/inverter/cfd_case_module.py", feed=FEED, Q_lpm_module=QLPM, Q_domain=QV, L=L, W=W, H=H, t_s=T_S,
               a=a, phi=PHI, cells_per_a=CPA, dx=dx, options=OPT, dies=DIES, slots=SLOTS, Q_die=Q_DIE, A_die=A_DIE, T_in=T_IN,
               fluid=FL, k_s=K_CU, u_inlet=u0, porosity_lattice=porosity, d_pass_base_mm=d_pass,
               background_cells=nx * ny * nz, locationInMesh=loc, stl_triangles=len(tri)),
          open(os.path.join(case, "case_meta.json"), "w"), indent=1)
print(f"case written: {case}; feed {FEED}, {QLPM:.3g} L/min/module (domain {QV * 6e4:.3g} L/min), inlet u {u0:.3f} m/s, "
      f"background {nx}x{ny}x{nz} = {nx * ny * nz / 1e6:.2f} M, porosity {porosity:.3f}, d_pass {d_pass:.2f} mm")
