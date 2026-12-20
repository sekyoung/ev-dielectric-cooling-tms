"""Generate OpenFOAM (v2406) conjugate cases for candidate F (gyroid TPMS lattice, Cu) -- set up only, not run.

Geometry: Kemerli et al. 2025 (refs/Kemerli-Moreno_2025_JHMT_..., ASME J. Heat Mass Transfer 147:111501): network gyroid
sin X cos Y + sin Y cos Z + sin Z cos X = c, solid where f > c, porosity graded linearly 0.5 (z = 0, heated side) -> 0.8
(z = H), H = 4 mm, parallel flow along x, one unit cell wide in y with symmetry planes (as in the paper).
c(phi) is the phi-quantile of f over one period, so the local fluid fraction equals phi.

Presets (positional argument):
  F1_val  Kemerli validation: a = 1.6 mm (abstract "periodic width"; the text gives a 1.8 mm domain; user chose 1.6,
          11-09), L = 10 mm, 0.4 mm Cu slab under the lattice,
          q = 50 W/cm2 on the slab bottom, AC-110 at 70 C with the paper's Table 1 properties, u = 0.4 m/s (parallel
          flow, top point of Table 3: h = q/(T_s - T_in) = 31,619 W/m2K, pumping power 3.4292e-3 W).
  F1      published geometry, a = 1.6 mm (breaks the D9 1 mm rule: passage 0.65 mm at phi 0.5) in A's lane: AC-110 at 65 C
          (calc/fluids.py), A's flow per unit width (3.33 L/min over 34 mm -> 0.4085 m/s over 4 mm), L = 15 mm (one die
          cell, as A's CFD strip), lattice root at fixed T = 105 C like cfd/A_cht_m0 -> h_b = Q/(A_base dT_lm), the same
          definition as calc/phase1/inverter_deprecated/cht_check.py, for the 3-D FD solve.
  F2      as F1 but a = 2.5 mm: smallest cell whose base layer (phi 0.5) passes a 1.0 mm sphere (calc/phase1/inverter_deprecated/tpms_check.py
          gives 1.02 mm), i.e. the published lattice scaled x1.39 to meet the DOE 1 mm particle rule.

Writes cfd/<preset>/ with a binary STL of the solid (marching cubes, scikit-image), blockMesh/snappyHexMesh/topoSet,
two regions (fluid, solid), chtMultiRegionSimpleFoam set-up as cfd/A_cht_m0, function objects for Q, bulk T, root/heated
T and dp, case_meta.json, Allrun and run_podman.sh. Nothing is run here.
Checks printed: STL closed (every edge in exactly two triangles), lattice porosity vs target, passage size at the base,
and a cell-count estimate: background cells within 2 dx of the wall are refined once (x8); this rule gives 0.84 M for
cfd/A_cht_m0 vs 0.77 M actual (+9 %).
  G_osman F-2 in Osman 2024's test-cell envelope (reproduction plan run 3, 2026-11-19, report/phase1/inverter/appendix_cfd_notes.typ):
          parallel flow along the 16.4 mm length, half width 3.625 mm (symmetry y = 0, wall y = W), 0.8 mm Cu base,
          q = 250 W/cm2 on the 5 x 5 mm heater (centred), WEG 50/50 at 65 C (JEP Table 1), flow = half the unit-cell flow.
  G_moreno F-2 in Moreno 2022's device cell: parallel flow along 10 mm, half width 5 mm (symmetry both sides, device
          array), 2 mm Cu base, q = 50 W/cm2 on the 5 x 5 mm device (centred), AmpCool AC-100 at 70 C (TPEL Table I),
          flow = half the flow per device (total / 12).
Usage: .venv/bin/python tools/phase1/inverter/cfd_case_F.py F1_val|F1|F2 [cells_per_a=20]   (other resolutions go to cfd/<preset>_c<cells_per_a>)
       .venv/bin/python tools/phase1/inverter/cfd_case_F.py G_osman|G_moreno <cells_per_a> <flow in the paper's unit: cm3/s unit cell | L/min total>
       -> cfd/<preset>_q<flow>[_c<cells_per_a>]
Optional preset keys (defaults keep F1/F2 unchanged): W (domain width, default a), side ('symmetry'|'wall' at y = W),
inlet_open (fixed velocity u on the open inlet face instead of the flow u H W), end (endTime, default 4000),
heater (x0, x1, y0, y1) flux patch on the bottom (default: the whole bottom), flow_scale (m3/s per paper flow unit),
turb ('laminar' default | 'keps': standard k-epsilon, wall functions, 5 % inlet intensity, length 0.07 x 0.4 a).
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import math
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

PRESETS = {
    "F1_val": dict(a=1.6e-3, L=10e-3, H=4e-3, phi=(0.5, 0.8), bc="flux", t_s=0.4e-3, q=50e4, T_in=343.15, u=0.4,
                   fluid=dict(rho=783.0, cp=2326.0, k=0.134, mu=0.0034), k_s=387.6, rho_s=8978.0),
    # 11-19: Kemerli dp test: the paper's 1.8 mm domain and a Fluent-style velocity inlet (0.4 m/s fixed on the open
    # fluid part of the inlet face, so the flow is below u H W); compare dp with pumping power / actual flow
    "F1_val18o": dict(a=1.8e-3, L=10e-3, H=4e-3, phi=(0.5, 0.8), bc="flux", t_s=0.4e-3, q=50e4, T_in=343.15, u=0.4,
                      fluid=dict(rho=783.0, cp=2326.0, k=0.134, mu=0.0034), k_s=387.6, rho_s=8978.0, inlet_open=True),
    # 11-19: same with the flow-rate inlet (u H W, as F1_val): separates the cell-size effect (1.6 -> 1.8 mm) from the
    # inlet definition; both F1_val18* steady by ~350 iterations -> end 1500
    "F1_val18": dict(a=1.8e-3, L=10e-3, H=4e-3, phi=(0.5, 0.8), bc="flux", t_s=0.4e-3, q=50e4, T_in=343.15, u=0.4,
                     fluid=dict(rho=783.0, cp=2326.0, k=0.134, mu=0.0034), k_s=387.6, rho_s=8978.0, end=1500),
    "F1": dict(a=1.6e-3, L=15e-3, H=4e-3, phi=(0.5, 0.8), bc="rootT", t_s=0.0, T_in=338.15, T_root=378.15,
               feature_snap=False),   # 11-09: implicit feature snap collapsed cells where the lattice meets the base plane
    "F2": dict(a=2.5e-3, L=15e-3, H=4e-3, phi=(0.5, 0.8), bc="rootT", t_s=0.0, T_in=338.15, T_root=378.15),
    # 11-20 trial T20: F-2 lattice and flow on a 0.8 mm Cu base with a uniform flux (no fixed-T root contact), for a
    # mesh-convergence check of the design that does not depend on how the mesh resolves the root contact spots
    "F2f": dict(a=2.5e-3, L=15e-3, H=4e-3, phi=(0.5, 0.8), bc="flux", t_s=0.8e-3, q=50e4, T_in=338.15, end=800),
    # 11-20: F-2 in Sung & Mudawar 2008's unit-cell envelope (tools/phase1/inverter/cfd_case_sung.py): 3 mm tall lattice on a 7.62 mm
    # Cu base, parallel flow along the 20 mm channel length, flux q''_eff x 200/183 on the bottom, HFE-7100 at T_in
    # (properties as tools/cfd_case_sung.hfe7100), one cell wide (W = a, symmetry) with the flow per unit width of the
    # paper's unit cell; flow argument = Re_jet (flow_scale = mu/(rho d) x 14 pi d^2/4 / 1.83 mm x W)
    "G_sung0": dict(a=2.5e-3, L=20e-3, H=3e-3, phi=(0.5, 0.8), bc="flux", t_s=7.62e-3, q=50e4 * 200 / 183, T_in=273.15,
                    W=2.5e-3, side="symmetry", flow_scale=2.904095e-09, end=800,
                    fluid=dict(rho=1567.81, cp=1133.0, k=0.0737, mu=7.77e-4), k_s=390.0, rho_s=8960.0),
    "G_sung20": dict(a=2.5e-3, L=20e-3, H=3e-3, phi=(0.5, 0.8), bc="flux", t_s=7.62e-3, q=91e4 * 200 / 183, T_in=253.15,
                     W=2.5e-3, side="symmetry", flow_scale=3.850030e-09, end=800,
                     fluid=dict(rho=1614.06, cp=1093.0, k=0.0776, mu=1.061e-3), k_s=390.0, rho_s=8960.0),
    "G_osman": dict(a=2.5e-3, L=16.4e-3, H=4e-3, phi=(0.5, 0.8), bc="flux", t_s=0.8e-3, q=250e4, T_in=338.15,
                    W=3.625e-3, side="wall", heater=(5.7e-3, 10.7e-3, 0.0, 2.5e-3), flow_scale=0.5e-6,
                    fluid=dict(rho=1048.0, cp=3519.0, k=0.42, mu=1.2e-3), k_s=383.5, rho_s=8900.0),
    "G_moreno": dict(a=2.5e-3, L=10e-3, H=4e-3, phi=(0.5, 0.8), bc="flux", t_s=2e-3, q=50e4, T_in=343.15,
                     W=5e-3, side="symmetry", heater=(2.5e-3, 7.5e-3, 0.0, 2.5e-3), flow_scale=0.5 / 12 / 60000,
                     fluid=dict(rho=761.0, cp=2326.0, k=0.13, mu=2.5e-3), k_s=390.0, rho_s=8960.0),
}
# 11-20 trial T25: gyroid in the Sung & Mudawar envelope with the same standard k-epsilon + wall functions that brought
# the jets case to +4.8 % (T24); the lattice passage Re (~2800 at Re_jet 2320) is outside the laminar range
for _k in ("G_sung0", "G_sung20", "G_osman"):
    PRESETS[_k + "k"] = dict(PRESETS[_k], turb="keps")
name = sys.argv[1]
P = dict(PRESETS[name])
cells_per_a = int(sys.argv[2]) if len(sys.argv) > 2 else 20          # background cells per unit cell (x2 at the surface)
if "fluid" not in P:
    f65 = fluids.ac110(65.0)
    P.update(fluid=dict(rho=f65["rho"], cp=f65["cp"], k=f65["k"], mu=f65["mu"]), k_s=383.5, rho_s=8960.0,
             u=(10 / 3 / 60000) / (34e-3 * P["H"]))                 # A's flow per unit width
a, L, H, t_s = P["a"], P["L"], P["H"], P["t_s"]
W = P.get("W", a)
FLOW = float(sys.argv[3]) if len(sys.argv) > 3 else None
if "flow_scale" in P:
    assert FLOW is not None, "give the flow in the paper's unit"
    P["u"] = FLOW * P["flow_scale"] / (H * W)        # superficial velocity over the full inlet H x W
fl = P["fluid"]
Pr = fl["mu"] * fl["cp"] / fl["k"]
tag = name + (f"_q{FLOW:g}" if "flow_scale" in P else "")
case = cfd_case(tag if cells_per_a == 20 else f"{tag}_c{cells_per_a}")  # was a bare relative path for _c cases (written to the cwd)
from cfdpaths import guard_case; guard_case(case)  # committed set-up is what ran: CFD_OVERWRITE=1 to replace
os.makedirs(os.path.join(case, "constant", "triSurface"), exist_ok=True)

# ------------------------------------------------------------------ gyroid level set and closed STL of the solid
x_ = np.linspace(0, 2 * np.pi, 96, endpoint=False)
X, Y, Z = np.meshgrid(x_, x_, x_, indexing="ij")
F_PERIOD = np.sort((np.sin(X) * np.cos(Y) + np.sin(Y) * np.cos(Z) + np.sin(Z) * np.cos(X)).ravel())
c_of_phi = lambda phi: np.interp(phi, np.linspace(0, 1, F_PERIOD.size), F_PERIOD)
phi_of_z = lambda z: P["phi"][0] + (P["phi"][1] - P["phi"][0]) * np.clip(z / H, 0, 1)

dv = a / 48                                       # STL voxel
e = 4 * a / cells_per_a                           # solid extends 4 background cells past the domain (caps never snapped)
z_lo = -t_s
ax = lambda lo, hi: np.arange(lo - e - 2 * dv, hi + e + 2 * dv + dv / 2, dv)
gx, gy, gz = ax(0, L), ax(0, W), ax(z_lo, H)
GX, GY, GZ = np.meshgrid(gx, gy, gz, indexing="ij")
k2 = 2 * np.pi / a
f = np.sin(k2 * GX) * np.cos(k2 * GY) + np.sin(k2 * GY) * np.cos(k2 * GZ) + np.sin(k2 * GZ) * np.cos(k2 * GX)
g = f - c_of_phi(phi_of_z(GZ))                    # > 0 in the lattice solid
if t_s > 0:
    g = np.maximum(g, -GZ / dv)                   # Cu slab below z = 0
box = np.minimum.reduce([GX + e, L + e - GX, GY + e, W + e - GY, GZ - (z_lo - e), H + e - GZ]) / dv
dist = ndimage.distance_transform_edt(g <= 0)     # distance to the solid, before closing (padding is not fluid)
dist_s = ndimage.distance_transform_edt(g > 0)    # distance to the fluid, inside the solid
g = np.minimum(g, box)                            # closed surface just outside the domain
g[np.abs(g) < 1e-3] = 1e-3                        # level-set zeros on grid nodes give zero-area triangles (surfaceCheck)
verts, faces, _, _ = measure.marching_cubes(g, level=0.0, spacing=(dv, dv, dv))
verts += np.array([gx[0], gy[0], gz[0]])
_, first, weld = np.unique(np.round(verts / (1e-4 * dv)).astype(np.int64), axis=0, return_index=True,
                           return_inverse=True)
verts, faces = verts[first], weld.ravel()[faces]  # weld coincident points, as OpenFOAM does when reading the STL
faces = faces[(faces[:, 0] != faces[:, 1]) & (faces[:, 1] != faces[:, 2]) & (faces[:, 2] != faces[:, 0])]
tri = verts[faces]
vol = np.einsum("ij,ij->i", tri[:, 0], np.cross(tri[:, 1], tri[:, 2])).sum() / 6
if vol < 0:                                       # snappy's inside test needs outward normals
    faces = faces[:, ::-1]
    tri = verts[faces]
    vol = -vol
edges = np.sort(np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]]), axis=1)
_, cnt = np.unique(edges, axis=0, return_counts=True)
closed = bool(np.all(cnt == 2))
nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-30
rec = np.zeros(len(tri), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("attr", "<u2")])
rec["n"], rec["v"] = nrm, tri
with open(os.path.join(case, "constant", "triSurface", "solid.stl"), "wb") as fh:
    fh.write(b"gyroid solid (tools/phase1/inverter/cfd_case_F.py)".ljust(80, b" "))
    fh.write(np.uint32(len(tri)).tobytes())
    fh.write(rec.tobytes())

inside = (GX > 0) & (GX < L) & (GY > 0) & (GY < W) & (GZ > 0) & (GZ < H)
domain = (GX > 0) & (GX < L) & (GY > 0) & (GY < W) & (GZ > z_lo) & (GZ < H)
porosity = float((g[inside] <= 0).mean())
d_pass, _ = max_passing_sphere(P["phi"][0], a * 1e3)
fluid_vox = ((g <= 0) & (GZ > 0.2 * H) & (GZ < 0.8 * H) & (GX > 0.3 * L) & (GX < 0.7 * L)
             & (GY > 0.15 * W) & (GY < 0.85 * W))
i = np.unravel_index(np.argmax(np.where(fluid_vox, dist, -1)), g.shape)
loc = tuple(float(v) for v in (gx[i[0]] + 0.123 * dv, gy[i[1]] + 0.137 * dv, gz[i[2]] + 0.149 * dv))  # off cell faces
clear_mm = float(dist[i] * dv * 1e3)

# ------------------------------------------------------------------ OpenFOAM dictionaries
HDR = "FoamFile {{ version 2.0; format ascii; class {cls}; object {obj}; }}\n"


def w(rel, body, cls="dictionary"):
    path = os.path.join(case, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(HDR.format(cls=cls, obj=os.path.basename(rel)) + body)


dx = a / cells_per_a
n = lambda length: max(1, round(length / dx))
nx, ny, nz = n(L), n(W), n(H - z_lo)
near = (np.where(g <= 0, dist, dist_s) * dv <= 2 * dx) & domain     # distance to the wall from either side
f_ref = float(near.sum() / domain.sum())
est_cells = nx * ny * nz * ((1 - f_ref) + 8 * f_ref)
bottom = ("bottom" if "heater" in P else "heated") if P["bc"] == "flux" else "base"
side = P.get("side", "symmetry")
fs = P.get("feature_snap", True)
w("system/blockMeshDict", f"""convertToMeters 1;
vertices ((0 0 {z_lo:.9g}) ({L:.9g} 0 {z_lo:.9g}) ({L:.9g} {W:.9g} {z_lo:.9g}) (0 {W:.9g} {z_lo:.9g})
          (0 0 {H:.9g}) ({L:.9g} 0 {H:.9g}) ({L:.9g} {W:.9g} {H:.9g}) (0 {W:.9g} {H:.9g}));
blocks (hex (0 1 2 3 4 5 6 7) ({nx} {ny} {nz}) simpleGrading (1 1 1));
boundary (
  inlet {{ type patch; faces ((0 4 7 3)); }}
  outlet {{ type patch; faces ((1 2 6 5)); }}
  sideLow {{ type symmetry; faces ((0 1 5 4)); }}
  sideHigh {{ type {side}; faces ((3 7 6 2)); }}
  cover {{ type wall; faces ((4 5 6 7)); }}
  {bottom} {{ type wall; faces ((0 3 2 1)); }}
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
snapControls {{ nSmoothPatch 3; tolerance 2.0; nSolveIter 60; nRelaxIter 5; nFeatureSnapIter {10 if fs else 0};
  implicitFeatureSnap {"true" if fs else "false"}; explicitFeatureSnap false; multiRegionFeatureSnap false; }}
addLayersControls {{ relativeSizes true; layers {{ }} expansionRatio 1.3; finalLayerThickness 0.4; minThickness 0.05;
  nGrow 0; featureAngle 180; nRelaxIter 5; nSmoothSurfaceNormals 1; nSmoothNormals 3; nSmoothThickness 10;
  maxFaceThicknessRatio 0.5; maxThicknessToMedialRatio 0.3; minMedialAxisAngle 90; nBufferCellsNoExtrude 0; nLayerIter 50; }}
meshQualityControls {{ #includeEtc "caseDicts/meshQualityDict"
  // 11-10: the default minVol 1e-13 m3 exceeds the surface cells, so every cell was illegal and snapping could not
  // catch collapsing ones (F1_c28: zero-volume cells); use 1e-3 of the smallest cell volume instead
  minVol {1e-3 * (dx / 2) ** 3:.3g};
  nSmoothScale 4; errorReduction 0.75; relaxed {{ maxNonOrtho 75; }} }}
mergeTolerance 1e-6;
""")
# fluid = only the region connected to locationInMesh; fluid pockets sealed inside the lattice (no inlet/outlet, singular
# pressure: GAMG/PCG diverge at iteration 1, seen 11-10 for a = 1.6 mm) are added to the solid (they carry no flow).
heater_actions = ""
if "heater" in P:
    hx0, hx1, hy0, hy1 = P["heater"]
    ez = 0.25 * dx
    heater_actions = (f"  {{ name heaterFaces; type faceSet; action new; source patchToFace; patch bottom; }}\n"
                      f"  {{ name heaterFaces; type faceSet; action subset; source boxToFace; boxes (({hx0:.9g} {hy0 - ez:.9g} "
                      f"{z_lo - ez:.9g}) ({hx1:.9g} {hy1:.9g} {z_lo + ez:.9g})); }}\n")
w("system/topoSetDict", f"""actions (
  {{ name allFluid; type cellSet; action new; source zoneToCell; zones (solid); }}
  {{ name allFluid; type cellSet; action invert; }}
  {{ name fluidCells; type cellSet; action new; source regionToCell; set allFluid; nErode 0;
    insidePoints (({loc[0]:.9g} {loc[1]:.9g} {loc[2]:.9g})); }}
  {{ name pockets; type cellSet; action new; source cellToCell; sets (allFluid); }}
  {{ name pockets; type cellSet; action subtract; source cellToCell; sets (fluidCells); }}
  {{ name fluid; type cellZoneSet; action new; source setToCellZone; set fluidCells; }}
  {{ name solid; type cellZoneSet; action add; source setToCellZone; set pockets; }}
{heater_actions});
""")
if "heater" in P:
    w("system/createPatchDict", """pointSync false;
patches ( { name heater; patchInfo { type wall; } constructFrom set; set heaterFaces; } );
""")
w("constant/regionProperties", "regions ( fluid (fluid) solid (solid) );\n")
for g_path in ("constant/g", "constant/fluid/g"):         # chtMultiRegionSimpleFoam v2406 reads both
    w(g_path, "dimensions [0 1 -2 0 0 0 0]; value (0 0 0);\n", cls="uniformDimensionedVectorField")
KEPS = P.get("turb", "laminar") == "keps"
for f_ in ("momentumTransport", "turbulenceProperties"):
    w(f"constant/fluid/{f_}", "simulationType RAS;\nRAS { model kEpsilon; turbulence on; printCoeffs on; }\n" if KEPS
      else "simulationType laminar;\n")
w("constant/fluid/thermophysicalProperties", f"""thermoType {{ type heRhoThermo; mixture pureMixture; transport const; thermo hConst;
  equationOfState rhoConst; specie specie; energy sensibleEnthalpy; }}
mixture {{ specie {{ molWeight 200; }} equationOfState {{ rho {fl['rho']:.6g}; }}
  thermodynamics {{ Cp {fl['cp']:.6g}; Hf 0; }} transport {{ mu {fl['mu']:.6g}; Pr {Pr:.6g}; }} }}
""")
w("constant/solid/thermophysicalProperties", f"""thermoType {{ type heSolidThermo; mixture pureMixture; transport constIso; thermo hConst;
  equationOfState rhoConst; specie specie; energy sensibleEnthalpy; }}
mixture {{ specie {{ molWeight 63.5; }} transport {{ kappa {P['k_s']:.6g}; }} thermodynamics {{ Hf 0; Cp 385; }}
  equationOfState {{ rho {P['rho_s']:.6g}; }} }}
""")
T_in, u = P["T_in"], P["u"]
T0 = P.get("T_root", T_in)
cpl = "type compressible::turbulentTemperatureCoupledBaffleMixed; Tnbr T; kappaMethod {m}; value uniform {v};"
fixed_bottom = f"{bottom} {{ type fixedValue; value uniform {T0}; }}" if P["bc"] == "rootT" else ""
inlet_bc = (f"inlet {{ type fixedValue; value uniform ({u:.6g} 0 0); }}" if P.get("inlet_open") else
            f"inlet {{ type flowRateInletVelocity; volumetricFlowRate constant {u * H * W:.6e}; extrapolateProfile false;\n"
            f"          value uniform ({u:.6g} 0 0); }}")
w("0.orig/fluid/U", f"""dimensions [0 1 -1 0 0 0 0]; internalField uniform ({u:.6g} 0 0);
boundaryField {{ ".*" {{ type noSlip; }} #includeEtc "caseDicts/setConstraintTypes"
  {inlet_bc}
  outlet {{ type inletOutlet; inletValue uniform (0 0 0); value uniform ({u:.6g} 0 0); }} }}
""", cls="volVectorField")     # 11-09: superficial velocity u over the full inlet (H x a); a fixed velocity on the open
                               # part of the inlet gave only ~56 % of the intended flow (lattice blocks part of the inlet)
w("0.orig/fluid/p_rgh", """dimensions [1 -1 -2 0 0 0 0]; internalField uniform 1e5;
boundaryField { ".*" { type fixedFluxPressure; value uniform 1e5; } #includeEtc "caseDicts/setConstraintTypes"
  outlet { type fixedValue; value uniform 1e5; } }
""", cls="volScalarField")
w("0.orig/fluid/p", """dimensions [1 -1 -2 0 0 0 0]; internalField uniform 1e5;
boundaryField { ".*" { type calculated; value uniform 1e5; } #includeEtc "caseDicts/setConstraintTypes" }
""", cls="volScalarField")
w("0.orig/fluid/T", f"""dimensions [0 0 0 1 0 0 0]; internalField uniform {T_in};
boundaryField {{ ".*" {{ type zeroGradient; }} #includeEtc "caseDicts/setConstraintTypes"
  inlet {{ type fixedValue; value uniform {T_in}; }}
  outlet {{ type inletOutlet; inletValue uniform {T_in}; value uniform {T_in}; }}
  {fixed_bottom}
  fluid_to_solid {{ {cpl.format(m='fluidThermo', v=T_in)} }} }}
""", cls="volScalarField")
hp = "heater" if "heater" in P else "heated"
heated = (f"{hp} {{ type externalWallHeatFluxTemperature; mode flux; q uniform {P['q']:.6g}; kappaMethod solidThermo; "
          f"value uniform {T_in}; }}") if P["bc"] == "flux" else fixed_bottom
w("0.orig/solid/T", f"""dimensions [0 0 0 1 0 0 0]; internalField uniform {T0};
boundaryField {{ ".*" {{ type zeroGradient; }} #includeEtc "caseDicts/setConstraintTypes"
  {heated}
  solid_to_fluid {{ {cpl.format(m='solidThermo', v=T0)} }} }}
""", cls="volScalarField")
w("0.orig/solid/p", """dimensions [1 -1 -2 0 0 0 0]; internalField uniform 1e5;
boundaryField { ".*" { type calculated; value uniform 1e5; } #includeEtc "caseDicts/setConstraintTypes" }
""", cls="volScalarField")
if KEPS:                                                  # as tools/phase1/inverter/cfd_case_sung.py (T24)
    kin = 1.5 * (0.05 * u) ** 2
    eps = 0.09 ** 0.75 * kin ** 1.5 / (0.07 * 0.4 * a)
    sc = '#includeEtc "caseDicts/setConstraintTypes"'
    for fld, dim, val, wall in (("k", "[0 2 -2 0 0 0 0]", kin, "kqRWallFunction"), ("epsilon", "[0 2 -3 0 0 0 0]", eps, "epsilonWallFunction")):
        w(f"0.orig/fluid/{fld}", f"""dimensions {dim}; internalField uniform {val:.6g};
boundaryField {{ ".*" {{ type {wall}; value uniform {val:.6g}; }} {sc}
  inlet {{ type fixedValue; value uniform {val:.6g}; }}
  outlet {{ type inletOutlet; inletValue uniform {val:.6g}; value uniform {val:.6g}; }} }}
""", cls="volScalarField")
    for fld, dim, wall in (("nut", "[0 2 -1 0 0 0 0]", "nutkWallFunction"), ("alphat", "[1 -1 -1 0 0 0 0]", "compressible::alphatWallFunction; Prt 0.85")):
        w(f"0.orig/fluid/{fld}", f"""dimensions {dim}; internalField uniform 0;
boundaryField {{ ".*" {{ type {wall}; value uniform 0; }} {sc}
  inlet {{ type calculated; value uniform 0; }} outlet {{ type calculated; value uniform 0; }} }}
""", cls="volScalarField")

fo = lambda nm, body: f"  {nm} {{ type surfaceFieldValue; libs (fieldFunctionObjects); writeFields false; log true; " \
                      f"writeControl timeStep; writeInterval 50; {body} }}\n"
funcs = (fo("outletFlux", "region fluid; regionType patch; name outlet; operation weightedSum; weightField phi; fields (T);")
         + fo("inletFlux", "region fluid; regionType patch; name inlet; operation weightedSum; weightField phi; fields (T);")
         + fo("outletPhi", "region fluid; regionType patch; name outlet; operation sum; fields (phi);")
         + fo("inletP", "region fluid; regionType patch; name inlet; operation areaAverage; fields (p);")
         + fo("outletP", "region fluid; regionType patch; name outlet; operation areaAverage; fields (p);")
         + "  wallQ { type wallHeatFlux; libs (fieldFunctionObjects); region fluid; writeControl timeStep; "
           "writeInterval 50; log true; }\n")
if P["bc"] == "flux":
    funcs += fo("heatedT", f"region solid; regionType patch; name {hp}; operation areaAverage; fields (T);")
    funcs += fo("heatedA", f"region solid; regionType patch; name {hp}; operation areaIntegrate; fields (T);")
    funcs += fo("rootT", "region solid; regionType sampledSurface; name rootPlane; operation areaAverage; fields (T); "
                "sampledSurfaceDict { type cuttingPlane; planeType pointAndNormal; "
                f"pointAndNormalDict {{ point (0 0 {-1e-6}); normal (0 0 1); }} interpolate true; }}")
w("system/controlDict", f"""application chtMultiRegionSimpleFoam; startFrom latestTime; startTime 0; stopAt endTime;
endTime {P.get("end", 4000)}; deltaT 1; writeControl timeStep; writeInterval 500; purgeWrite 1; writeFormat binary; writePrecision 8;
timeFormat general; runTimeModifiable true;
functions {{
{funcs}}}
""")
for reg in ("fluid", "solid"):
    w(f"system/{reg}/decomposeParDict", "numberOfSubdomains 16; method scotch;\n")
w("system/decomposeParDict", "numberOfSubdomains 16; method scotch;\n")
for f_ in ("fvSchemes", "fvSolution"):                  # numerics as the validated A CHT case
    for reg, src in (("fluid", "fluid"), ("solid", "pins")):
        txt = open(os.path.join(cfd_case("A_cht_m0"), "system", src, f_)).read()
        if KEPS and reg == "fluid":
            txt = (txt.replace("div(phi,K) bounded Gauss upwind;", "div(phi,K) bounded Gauss upwind; div(phi,k) bounded Gauss limitedLinear 1;"
                               " div(phi,epsilon) bounded Gauss limitedLinear 1;")
                   .replace("  U { solver", '  "(U|k|epsilon)" { solver').replace("U 0.7; h 1;", "U 0.7; h 1; k 0.7; epsilon 0.7;"))
            assert ("div(phi,k)" in txt) if f_ == "fvSchemes" else ("(U|k|epsilon)" in txt and "epsilon 0.7" in txt)
        open(os.path.join(case, "system", reg, f_), "w").write(txt)
    txt = open(os.path.join(cfd_case("A_cht_m0"), "system", f_)).read()
    open(os.path.join(case, "system", f_), "w").write(txt)

open(os.path.join(case, "Allrun"), "w").write("""#!/bin/bash
# mesh + solve inside the OpenFOAM v2406 container (see run_podman.sh). Mesh first with ./Allrun mesh to inspect.
# NP = MPI ranks (default 16; 6 on the local server).
source /usr/lib/openfoam/openfoam2406/etc/bashrc
cd "$(dirname "$0")"
set -e
NP=${NP:-16}
sed -i "s/numberOfSubdomains [0-9]*;/numberOfSubdomains $NP;/" system/decomposeParDict system/*/decomposeParDict
blockMesh > log.blockMesh 2>&1
snappyHexMesh -overwrite > log.snappyHexMesh 2>&1
topoSet > log.topoSet 2>&1
[ -f system/createPatchDict ] && createPatch -overwrite > log.createPatch 2>&1
splitMeshRegions -cellZonesOnly -overwrite > log.splitMeshRegions 2>&1
rm -rf 0 && cp -r 0.orig 0
checkMesh -region fluid > log.checkMesh.fluid 2>&1 || true
checkMesh -region solid > log.checkMesh.solid 2>&1 || true
[ "$1" = "mesh" ] && { echo MESH_DONE; exit 0; }
decomposePar -allRegions -force > log.decomposePar 2>&1
mpirun -np $NP --use-hwthread-cpus chtMultiRegionSimpleFoam -parallel > log.cht 2>&1
echo DONE
""")
open(os.path.join(case, "run_podman.sh"), "w").write("""#!/bin/bash
# usage: [NP=6] ./run_podman.sh [mesh]   (flags as in CLAUDE.md). The image entrypoint cd's to /home/openfoam, so Allrun
# is called by its absolute path; the case path is found at run time, so the case can be copied to another machine.
CASE="$(cd "$(dirname "$0")" && pwd)"
podman run --rm --userns=keep-id --ipc=host -e NP="${NP:-16}" -v "$CASE":"$CASE" \\
  docker.io/opencfd/openfoam-default:2406 bash "$CASE/Allrun" "$@"
""")
for s in ("Allrun", "run_podman.sh"):
    os.chmod(os.path.join(case, s), 0o755)

meta = dict(preset=name, a=a, L=L, H=H, t_s=t_s, phi=P["phi"], bc=P["bc"], u=u, T_in=T_in, T_root=P.get("T_root"),
            q=P.get("q"), W=W, side=side, heater=P.get("heater"), flow_paper_unit=FLOW, rho=fl["rho"], cp=fl["cp"], k=fl["k"], mu=fl["mu"], Pr=Pr, k_s=P["k_s"], A_base=L * W,
            flow_per_width=u * H, dx=dx, background_cells=nx * ny * nz, stl_triangles=len(tri), stl_closed=closed,
            porosity_lattice=porosity, d_pass_base_mm=d_pass, locationInMesh=loc, refined_fraction=f_ref,
            est_cells=est_cells)
json.dump(meta, open(os.path.join(case, "case_meta.json"), "w"), indent=1)
print(f"{name}: a {a * 1e3:.2f} mm, L {L * 1e3:.0f} mm, H {H * 1e3:.0f} mm, u {u:.4f} m/s, Pr {Pr:.1f}, bc {P['bc']}")
print(f"  STL {len(tri)} triangles, closed {closed}; lattice porosity {porosity:.3f} (target {np.mean(P['phi']):.3f}); "
      f"base-layer passage {d_pass:.2f} mm ({'meets' if d_pass >= 1.0 else 'BREAKS'} the 1 mm rule)")
print(f"  background {nx} x {ny} x {nz} = {nx * ny * nz} cells (dx {dx * 1e6:.0f} um, surface level 1 = {dx * 5e5:.0f} um); "
      f"locationInMesh {tuple(round(v * 1e3, 4) for v in loc)} mm, {clear_mm:.2f} mm from the solid; "
      f"solid volume (closed STL) {vol * 1e9:.1f} mm3")
print(f"  refined fraction {f_ref:.2f} -> estimated mesh {est_cells / 1e6:.2f} M cells (fluid + solid)")
