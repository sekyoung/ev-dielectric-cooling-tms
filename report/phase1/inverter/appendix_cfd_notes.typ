// CFD working notes (App. C basis) -- the single source since 11-20 (was appendix_cfd_notes.typ).
// Build: .venv/bin/python tools/build_notes.py  (-> appendix_cfd_notes.pdf). The gallery between the gallery markers
// is rewritten by tools/phase1/inverter/make_fig_gallery.py; edit everything else here directly.
#set document(title: "CFD notes (App. C working file)")
#set page(paper: "a4", margin: (x: 1.6cm, y: 1.8cm), numbering: "1 / 1",
  header: context { if counter(page).get().first() > 1 [#text(size: 7.5pt, fill: gray)[CFD working notes -- appendix_cfd_notes]] })
#set text(size: 9.5pt, lang: "en")
#set par(justify: true, leading: 0.55em)
#set heading(numbering: "1.1")
#show heading.where(level: 1, outlined: true): it => { pagebreak(weak: true); set text(size: 15pt); it; v(0.3em) }
#show heading.where(level: 2): set text(size: 12pt)
#show heading.where(level: 3): set text(size: 10.5pt)
#show heading.where(level: 4): set text(size: 9.5pt)
#show table: set text(size: 7pt)
#show table.cell: set align(left)
#show figure.where(kind: table): set block(breakable: true)   // long tables split across pages
#show table.cell.where(y: 0): set text(weight: "bold")
#show table: set par(justify: false, leading: 0.4em)
#set table(inset: (x: 3pt, y: 2.5pt), stroke: 0.3pt + luma(160), fill: (_, y) => if y == 0 { luma(230) })
#show raw: set text(size: 0.92em)
// inline code may break anywhere (long OpenFOAM names otherwise run into the next table cell)
#show raw.where(block: false): it => text(font: "DejaVu Sans Mono", size: 0.92em, it.text.clusters().join(sym.zws))
#show link: set text(fill: rgb("#1a4f8a"))
#align(center)[#text(size: 17pt, weight: "bold")[CFD validation, reproduction and design runs -- working notes (App. C)] \
  #text(size: 9pt, fill: gray)[`report/phase1/inverter/appendix_cfd_notes.typ`, built with `tools/build_notes.py`]]
#v(0.5em)
#outline(depth: 3, indent: auto)

The appendix gets a deep description of how each CFD model is set up (every case family in §3.3--3.4), plus the
model-comparison discussion below. These notes collect the material; the text is written later in `appendix.tex`.
Since 11-20 this is the #strong[single working file] for the CFD notes: case parameters, results and discussion (R1--R7,
written here before they go into `report.tex`), the trial-and-error log, and the paper cross-check sheet (formerly
`cases_osman_moreno.md` and `crosscheck.tex`).

= Per case family: what to describe
<per-case-family-what-to-describe>
For each family give: generator script and arguments, domain and symmetry, geometry source (paper figure/table),
mesh (blockMesh/snappy settings, cell counts, checkMesh), regions and interfaces, material properties with source
and temperature, boundary conditions (every patch, every field), turbulence model and wall treatment, schemes and
solver settings (origin: copied from Phase 1 `cfd/A_cht_m0`), convergence criterion and iterations, function objects
and data reduction (which formula, which patch/plane), and run environment (machine, ranks).

#figure(
  align(center)[#table(
    columns: 5,
    align: (auto,auto,auto,auto,auto,),
    table.header([Family], [Generator], [Cases], [Flow model], [Δp sampled],),
    table.hline(),
    [Kemerli validation (gyroid)], [`tools/phase1/inverter/cfd_case_F.py F1_val / F1_val18o`], [`F1_val_c28`, `F1_val18o_c28`], [laminar], [area-average static p, inlet − outlet patch],
    [Our design (gyroid F-2)], [`tools/phase1/inverter/cfd_case_F.py F2`], [`F2`], [laminar], [same],
    [Gyroid in paper envelopes ③], [`tools/phase1/inverter/cfd_case_F.py G_osman / G_moreno <c> <flow>`], [`G_osman_q*`, `G_moreno_q*`], [laminar], [same],
    [Osman structure ②], [`tools/phase1/inverter/cfd_case_osman.py <case> <flow> [sst/laminar]`], [`osman_q617/925/1380_sst`, `osman_q925_lam`], [SST (+ one laminar)], [static p over domain; + jet dynamic head; jet-hole entry loss K = 0.5 added for the measured comparison],
    [Moreno structure ②], [`tools/phase1/inverter/cfd_case_moreno.py <case> <L/min> [device/unitcell] [ch fin]`], [`moreno_q*_device`, `moreno_q4.1_unitcell`, `moreno_q*_ch1`], [laminar], [static p, inlet − outlet patch],
    [You 2024 (measured)], [`tools/phase1/inverter/cfd_case_you.py <case> <v> [dx] [laminar/sst/keps] [rig/fig5]`], [`you_v0.2` (laminar), `you_v0.{1,2,4}_sst`, trials `you_v0.2_keps`, `_fig5`, `_dx06`, `_keps_dx06`], [laminar → SST (user decision 11-19); k-ε trial], [planes at x = 0 and 96 mm (TPMS section only)],
    [Sung & Mudawar 2008 ② (measured)], [`tools/phase1/inverter/cfd_case_sung.py <case> <Re_jet> <q> <T_in> [laminar/sst/keps] [d_jet_mm] [n_jets]`], [`sung_*`, `sungf_*` (SST), `sungf_*_keps`, 1 mm jets `sungd1_*`, `sungd1n8_*`], [SST → k-ε (T24); laminar checks], [area-average static p, jet-plate top − channel exit],
    [Gyroid in Sung\'s envelope ③], [`tools/phase1/inverter/cfd_case_F.py G_sung0k / G_sung20k 20 <Re_jet>`], [`G_sung0k_q*`, `G_sung20k_q*` (k-ε), `G_sung0_q2320` (laminar)], [k-ε (T25)], [inlet − outlet patch],
    [Lee & Kim 2024 microscale (measured)], [`tools/phase1/inverter/cfd_case_leekim.py <case> <pins/gyroid> <mL/min> [q] [a_um] [dx_um]`], [`leekim_{pins,gyroid}_q{50,150,300}`], [laminar], [inlet conduit top − outlet conduit top],
    [Our module finalists & O-steps], [`tools/phase1/inverter/cfd_case_module.py <par/jet/jetc/pins/sung> <L/min> [cells_per_a]`], [`mod_{par,jet,jetc,pins,sung}_q*`, `*_c24`, `*_jets3`], [laminar], [area-average static p, inlet − outlet patch],
  )]
  , kind: table
  )

= Mesh generation, boundary conditions and solver (user 11-20; basis for App. C)
<mesh-generation-boundary-conditions-and-solver-user-11-20-basis-for-app-c>
All cases are built by Python generators in `tools/` that write every OpenFOAM dictionary (nothing is edited by
hand), and run with #strong[OpenFOAM v2406] (ESI/OpenCFD) in a podman container (`opencfd/openfoam-default:2406`). The
case script `Allrun` runs the same pipeline for every family:

`blockMesh` → (`snappyHexMesh`) → `topoSet` → (`createPatch`) → `splitMeshRegions -cellZonesOnly` → `checkMesh`
(both regions) → `decomposePar` (scotch, 6 or 16 ranks) → `chtMultiRegionSimpleFoam` (parallel).

== The programs and their algorithms
<the-programs-and-their-algorithms>
#figure(
  align(center)[#table(
    columns: 3,
    align: (auto,auto,auto,),
    table.header([Program], [What it does (algorithm)], [Our settings / constraints],),
    table.hline(),
    [`blockMesh`], [Structured hexahedral mesh from one or more blocks given by 8 vertices; cells per direction and a grading (expansion ratio) per section, so cell size can grow geometrically away from a wall], [Single block in every family. #strong[Sung and Moreno]: blockMesh only, multi-section grading so that #emph[every] jet, channel, fin and wall edge falls on a grid line (no snapping, all cells orthogonal, non-orthogonality 0). #strong[All other families]: uniform background block (cube cells of size dx) for snappy],
    [`snappyHexMesh`], [Body-fitted hex-dominant mesh from the background mesh and a closed STL surface, in three stages: (1) #emph[castellation]: background cells cut by the surface are split (each level halves the edge length), a buffer of `nCellsBetweenLevels` keeps the size change gradual, cells are marked inside/outside the surface and only the region connected to `locationInMesh` is kept; (2) #emph[snapping]: boundary points are moved onto the surface by an iterative displacement/smoothing solve, and steps that would break mesh quality are relaxed; (3) #emph[layer addition]: prismatic wall layers (not used)], [Surface refinement level 1 (level 2 for You), `nCellsBetweenLevels 3`, `resolveFeatureAngle 30`, snapping `nSmoothPatch 3`, `tolerance 2`, `nSolveIter 60`, `nRelaxIter 5`\; implicit feature snapping for the pins (Osman) and You\'s lattice, none for the smooth gyroid. #strong[The solid is a cellZone] (`cellZoneInside inside`, faceZone on the surface): one conformal mesh for fluid + solid, so the interface faces match 1:1. #strong[No wall layers] (`addLayers false`): layers across an internal zone interface are not robust in snappy; wall resolution comes from the refinement level instead (one reason our gyroid R″ is mesh-sensitive, R6/T20). Quality: `maxNonOrtho 75`\; `minVol` = 1e-3 × the smallest cell volume (the default 1e-13 m³ flagged every cell of the sub-mm meshes as illegal, so snapping failed)],
    [surface (STL) generation], [#strong[Gyroid]: level set f = sin x cos y + sin y cos z + sin z cos x on a voxel grid, solid where f \< c(φ) with c graded from the base to the tip (φ 0.5 → 0.8); marching cubes (scikit-image) → triangulated surface; vertices welded, normals oriented outward (signed-volume check), binary STL with a header that does not start with \"solid\" (otherwise OpenFOAM reads it as ASCII and crashes). #strong[Osman]: elliptic pins as closed prisms (240 facets each) extending past the domain. #strong[Lee & Kim]: pins and gyroid from a voxel level set, same route], [Lessons: an inward-normal STL made snappy keep #emph[no] pins (Lee & Kim T22, R″ ×4.8 too high), caught by the solid cellZone size in the topoSet log; check that zone size and the interface area before trusting a snapped solid],
    [`topoSet`], [Builds cell, face and zone sets from geometric sources (boxes, patches, region connectivity)], [Fluid/solid cellZones (blockMesh families: boxes for channels, jets, fins); `regionToCell` gives fluid pockets sealed inside the lattice to the solid (otherwise a second, disconnected fluid region makes the pressure singular, F1 11-09); face sets for inlet, outlet and heater patches],
    [`createPatch`], [Turns face sets into named boundary patches], [`inlet`, `outlet`, `heater` (blockMesh families: jet tops, channel exit, heated bottom)],
    [`splitMeshRegions -cellZonesOnly`], [Splits the one mesh into a fluid and a solid region along the zone boundary and creates the coupled interface patches (`fluid_to_solid`, `solid_to_fluid`, mapped wall)], [Conformal by construction, so no interpolation error across the interface],
    [`checkMesh`], [Geometric/topological quality report per region], [Logged for every case (`log.checkMesh.*`); see the table below],
  )]
  , kind: table
  )

== Mesh per family (representative cases)
<mesh-per-family-representative-cases>
#figure(
  align(center)[#table(
    columns: 6,
    align: (auto,auto,auto,auto,auto,auto,),
    table.header([Family / case], [Tool], [Base cell size], [Refinement and wall resolution], [Cells fluid / solid], [Max non-ortho],),
    table.hline(),
    [Sung jets, refined (`sungf_q91_re3050_keps`)], [blockMesh], [x: 35 µm in jets, 45 µm between; y: 29 µm in the jet, graded to the side wall], [channel floor: 0.25 mm layer of 25 cells growing ×8 upward, first cell ≈ 3.5 µm (T23); Cu graded to meet it], [343 k / 550 k], [0],
    [Sung 1 mm jets (`sungd1_q50_re2320_keps`)], [blockMesh], [same rules, jet = 0.886 mm equal-area square], [same floor layer], [407 k / 530 k], [0],
    [Gyroid in Sung\'s envelope (`G_sung0k_q2320`)], [blockMesh + snappy], [a/20 = 125 µm], [level 1 at the lattice surface → 62 µm], [203 k / 371 k], [60.6],
    [Osman pins, fine (`osman_q925_keps_dx067`)], [blockMesh + snappy], [67 µm (0.8/12 mm, must divide the 0.8 mm base)], [level 1 at the pins → 33 µm], [826 k / 730 k], [65.0],
    [Gyroid in Osman\'s envelope (`G_osman_q9.25_c28`)], [blockMesh + snappy], [a/28 = 89 µm], [level 1 → 45 µm], [691 k / 628 k], [64.3],
    [Lee & Kim pins (`leekim_pins_q150`)], [blockMesh + snappy], [5 µm], [level 1 → 2.5 µm], [56 k / 38 k], [44.8],
    [Moreno fins (`moreno_q4.1_device`)], [blockMesh], [dy 25 µm: fin 8 cells, channel 17], [none (all edges on grid lines)], [297 k / 233 k], [0],
    [You 2024 (`you_v0.2_keps_dx06`)], [blockMesh + snappy], [0.6 mm], [level 2 at the lattice → 0.15 mm], [1.45 M / 1.84 M], [64.2],
    [Our F-2 (`F2f_c28`)], [blockMesh + snappy], [a/28 = 89 µm], [level 1 → 45 µm], [441 k / 404 k], [64.6],
  )]
  , kind: table
  )

== Boundary conditions (every patch, every field)
<boundary-conditions-every-patch-every-field>
#figure(
  align(center)[#table(
    columns: 6,
    align: (auto,auto,auto,auto,auto,auto,),
    table.header([Patch], [U], [p\_rgh / p], [T], [k, ε (or ω)], [ν\_t, α\_t],),
    table.hline(),
    [inlet], [`flowRateInletVelocity` (the volumetric flow) for the gyroid lattices, Osman, Moreno and You; `fixedValue` uniform velocity for Sung\'s jet tops, Lee & Kim\'s inlet conduit and Kemerli\'s open-face variant (T5)], [`fixedFluxPressure` / calculated], [`fixedValue` T\_in], [`fixedValue`: intensity 5 % (15 % in T13), length scale 0.07 × hydraulic diameter (jet d; 0.4 a for the gyroid)], [calculated],
    [outlet], [`inletOutlet` (zero gradient, no backflow)], [`fixedValue` 1 bar (gauge 0)], [`inletOutlet` T\_in], [`inletOutlet`], [calculated],
    [walls (fluid side, not heated)], [`noSlip`], [`fixedFluxPressure`], [`zeroGradient` (adiabatic)], [`kqRWallFunction`, `epsilonWallFunction` / `omegaWallFunction`], [`nutkWallFunction` (k-ε) or `nutLowReWallFunction` (SST); `compressible::alphatWallFunction` Pr\_t 0.85],
    [fluid--solid interface], [`noSlip`], [`fixedFluxPressure`], [`compressible::turbulentTemperatureCoupledBaffleMixed` (both sides; T and heat flux continuous, κ from each region\'s thermo)], [wall functions], [wall functions],
    [symmetry planes (unit-cell cuts)], [`symmetry`], [`symmetry`], [`symmetry`], [`symmetry`], [`symmetry`],
    [heater (solid bottom / device footprint)], [--], [--], [`externalWallHeatFluxTemperature`, mode flux, q″ uniform], [--], [--],
    [other solid outer faces], [--], [--], [`zeroGradient` (adiabatic)], [--], [--],
    [F-2 root variant (`F2`, R6)], [--], [--], [`fixedValue` root temperature instead of the flux (replaced by `F2f`, T20)], [--], [--],
  )]
  , kind: table
  )

Gravity is off (g = 0; forced convection only). Properties are constant per case (`heRhoThermo`, `rhoConst`,
`const` transport, `hConst`), evaluated at the inlet temperature from the sources in the case-parameter sections.

== Solver and numerics
<solver-and-numerics>
- `chtMultiRegionSimpleFoam`: steady, pressure-based SIMPLE for the fluid with the energy equation in enthalpy
  form; each outer iteration solves the fluid, then the solid conduction, coupled through the interface condition.
- Schemes (copied from the Phase 1 case `cfd/A_cht_m0`): `bounded Gauss linearUpwind` for U and h,
  `limitedLinear 1` for k, ε, ω, upwind for kinetic energy K; gradients `cellLimited Gauss linear 1`\; Laplacian
  `Gauss linear limited corrected 0.5` (non-orthogonal snappy meshes); `wallDist meshWave` for SST.
- Linear solvers: GAMG for p\_rgh (relTol 0.05), smoothSolver for U, k, ε, PBiCGStab for fluid h, PCG for solid h
  to 1e-12. Relaxation: p\_rgh 0.7, U 0.7, k/ε 0.7, h 1. #strong[Speed note (11-20)]: solid h with relTol 0 took
  \~760 PCG iterations per step on the 2.4 M-cell Kemerli mesh (26 s per iteration on the desktop); relTol 0.01
  gave 7--8 iterations and 8 s per iteration with the same steady solution → use relTol 0.01 for large solids.
- Convergence: the monitored outputs (heater temperature, Δp, outlet enthalpy flux) are steady to ±0.05 K /
  ±0.5 % well before the end (150--350 iterations for most cases); reported values are means over the second half
  of each run; the energy balance closes within ±0.5 %.

== Figures per case (mesh, temperature, flow)
<figures-per-case-mesh-temperature-flow>
`tools/phase1/inverter/make_case_figs.py <case> [--desktop]` cuts two planes through the latest written time (OpenFOAM `surfaces`
function object, cell values, legacy VTK) and plots: (top) the mesh close-up coloured by cell size, (middle)
temperature in fluid + solid on one scale, (bottom) in-plane velocity magnitude with projected streamlines (the
streamlines show the in-plane part of the flow, not 3-D particle paths). Output `report/phase1/inverter/figs/cfd_cases/<case>_<plane>.png`.

#strong[Sung jets as published (0.39 mm, k-ε, 91 W/cm², Re\_jet 3050)]: jets bend downstream in the crossflow
that builds toward the exit; the floor stays coldest under the first jets.

#box(image("figs/cfd_cases/sungf_q91_re3050_keps_jetrow_xz.png", width: 49.0%)) #box(image("figs/cfd_cases/sungf_q91_re3050_keps_jet_yz.png", width: 49.0%))

#strong[Sung jets with 1 mm holes (T27, k-ε, 50 W/cm², 2320 flow)]: slower jets are swept further by the crossflow and a
recirculation sits at the closed end (x = 0).

#box(image("figs/cfd_cases/sungd1_q50_re2320_keps_jetrow_xz.png", width: 49.0%)) #box(image("figs/cfd_cases/sungd1_q50_re2320_keps_jet_yz.png", width: 49.0%))

#strong[Gyroid in Sung\'s envelope (k-ε, 50 W/cm², 2320 flow)]: snapped lattice surface on 125/62 µm cells; heat
enters the lattice ligaments from the base and the coolant warms along the 20 mm.

#box(image("figs/cfd_cases/G_sung0k_q2320_mid_xz.png", width: 49.0%)) #box(image("figs/cfd_cases/G_sung0k_q2320_mid_yz.png", width: 49.0%))

#strong[Osman jet on elliptic pins (k-ε, fine mesh, 9.25 cm³/s)]: jet plane and a plane through the pins 0.3 mm above
the base; the hottest pins are those next to the jet axis, where the heater sits.

#box(image("figs/cfd_cases/osman_q925_keps_dx067_jet_xz.png", width: 49.0%)) #box(image("figs/cfd_cases/osman_q925_keps_dx067_pins_xy_z0.3.png", width: 49.0%))

#strong[Lee & Kim manifold microchannel, pins (laminar, 150 mL/min)]: inlet conduit (left) feeds the 75 µm pin layer,
outlet conduit (right) with a large recirculation.

#box(image("figs/cfd_cases/leekim_pins_q150_mid_xz.png", width: 49.0%)) #box(image("figs/cfd_cases/leekim_pins_q150_mid_yz.png", width: 49.0%))

The full gallery of all cases is at the end of these notes (section #emph[Figure gallery]).

New cases get their figures with `tools/phase1/inverter/make_case_figs.py <case> [--desktop]` and enter the gallery with `tools/phase1/inverter/make_fig_gallery.py`. Cases whose fields were deleted or never written (stopped runs that left only function-object output) have no figures; the module-optimisation cases (O-steps) are added as they finish.

= Governing equations solved (user 11-20)

All cases solve the steady conjugate heat-transfer problem with `chtMultiRegionSimpleFoam`: a fluid region (Navier–Stokes
and energy) and a solid region (Fourier conduction), coupled at the shared interface. Properties are constant per case
(evaluated at the inlet temperature); gravity is off, so $p_"rgh" = p$.

== Fluid region (steady, incompressible in practice: $rho$ = const)

Mass:
$ nabla dot (rho bold(u)) = 0 $

Momentum (Reynolds-averaged when a turbulence model is on; laminar cases set $mu_t = 0$):
$ nabla dot (rho bold(u) bold(u)) = - nabla p + nabla dot [ (mu + mu_t) (nabla bold(u) + (nabla bold(u))^T - 2/3 (nabla dot bold(u)) bold(I)) ] $

Energy, in sensible enthalpy $h = c_p (T - T_"ref")$ (viscous heating and pressure work neglected):
$ nabla dot (rho bold(u) h) = nabla dot [ (k / c_p + mu_t / "Pr"_t) nabla h ], quad "Pr"_t = 0.85 $

== Solid region (Fourier's law)

$ bold(q) = - k_s nabla T, quad nabla dot (k_s nabla T) = 0 $

Heated face (die footprint or heater): $- k_s (partial T) / (partial n) = q''$ (uniform flux); all other outer solid faces
adiabatic, $(partial T) / (partial n) = 0$.

== Fluid–solid interface (conjugate coupling)

Temperature and normal heat flux are continuous:
$ T_f = T_s, quad k_"eff" (partial T_f) / (partial n) = k_s (partial T_s) / (partial n), quad k_"eff" = k + c_p mu_t / "Pr"_t $
(`compressible::turbulentTemperatureCoupledBaffleMixed` on both sides; with wall functions $mu_t$ at the wall comes from
the wall function).

== Turbulence closures used

Standard $k$–$epsilon$ (Launder–Spalding; Sung & Mudawar's own model; T24–T26):
$ nabla dot (rho bold(u) k) = nabla dot [ (mu + mu_t / sigma_k) nabla k ] + P_k - rho epsilon $
$ nabla dot (rho bold(u) epsilon) = nabla dot [ (mu + mu_t / sigma_epsilon) nabla epsilon ] + C_1 epsilon / k P_k - C_2 rho epsilon^2 / k $
$ mu_t = rho C_mu k^2 / epsilon, quad C_mu = 0.09, C_1 = 1.44, C_2 = 1.92, sigma_k = 1.0, sigma_epsilon = 1.3 $
with $P_k = mu_t |nabla bold(u) + (nabla bold(u))^T|^2 / 2$ and wall functions (log law
$u^+ = 1/kappa ln(E y^+)$, $kappa = 0.41$, $E = 9.8$; `nutkWallFunction`, `epsilonWallFunction`).

SST $k$–$omega$ (Menter): blends $k$–$omega$ near walls with $k$–$epsilon$ in the free stream,
$mu_t = rho a_1 k / max(a_1 omega, S F_2)$, low-Re wall treatment (`nutLowReWallFunction`); wall distance by
`meshWave`. In our cases SST behaved like laminar flow (R4, R5, R9).

== Inlet turbulence

$ k_"in" = 3/2 (I U)^2, quad epsilon_"in" = C_mu^(3/4) k_"in"^(3/2) / ell, quad omega_"in" = k_"in"^(1/2) / (C_mu^(1/4) ell), quad I = 5 %, quad ell = 0.07 D_h $

== Discretisation and algorithm

Finite volume, second-order upwind (`linearUpwind`) for momentum and enthalpy, `limitedLinear` for $k$, $epsilon$,
$omega$; SIMPLE pressure–velocity coupling, one outer loop per region per iteration, steady state reached when the
monitored outputs change by less than 0.05 K / 0.5 % (details: section *Solver and numerics*).

== Lattice geometry (gyroid level set)

$ f(x, y, z) = sin(k x) cos(k y) + sin(k y) cos(k z) + sin(k z) cos(k x), quad k = 2 pi / a $
solid where $f < c(phi)$, with $c$ chosen so that the local porosity is $phi(z)$ (0.5 at the root → 0.8 at the cover for
F-2), surface by marching cubes on a voxel grid.

== Data reduction

$ R''_"th" = (T_"max or avg" - T_"in") A / Q, quad Delta p = overline(p)_"in" - overline(p)_"out", quad P_"hyd" = Delta p dot.op dot(V) $
$ Q = dot(m) c_p (T_"out" - T_"in") quad ("energy balance, checked to within 2 %") $
$ "Re" = rho U D / mu quad (D = d_"jet", D_h "or" a "as stated per case") $

= Case parameters: paper reproductions (Osman 2024, Moreno 2022) and our module cases
<case-parameters-osman-2024-and-moreno-2022-merged-from-the-former-cases_osman_morenomd-11-20>
Three numbers per paper (agreed 11-19): (1) the paper\'s own result, (2) the paper\'s structure in #strong[our] CFD set-up,
(3) our gyroid in the same envelope. Corrected gyroid = (3) × (1)/(2), separately for h (or R″) and for Δp; raw and
corrected (3) are both reported. #strong[Decisions (user, 11-19):] Osman (2) with SST k-ω at all flows plus one laminar check;
gyroid (3) in #strong[parallel flow] (our concept: full cross-section in at one end, out at the other; no jet, no manifold);
Moreno q″ on the 5 × 5 mm #strong[device] area.

== Reference values (1), re-digitised from the 300 dpi crops (11-19)
<reference-values-1-re-digitised-from-the-300-dpi-crops-11-19>
#figure(
  align(center)[#table(
    columns: 5,
    align: (auto,auto,auto,auto,auto,),
    table.header([], [Flow], [\(1) measured], [Paper\'s own CFD / model], [Δp / pumping power],),
    table.hline(),
    [Osman R″\_b-f \[mm²K/W\]], [6.17 / 9.25 / 13.8 cm³/s], [#strong[13.55 / 11.60 / 10.33]], [12.45 / 10.68 / 9.42 (k\_Cu 383.5)], [0.0089 / 0.0286 / 0.0921 W → #strong[1.45 / 3.09 / 6.68 kPa]\; thesis Fig. 78a inlet→P-port 1.81 / 3.56 / 7.20 kPa],
    [Moreno R″\_c-f \[mm²K/W\]], [1 / 2 / 4.1 L/min], [#strong[31.9 / 25.3 / 20.2]], [27.7 / 22.3 / 18.3], [system 0.0022 / 0.0113 / 0.0911 W (incl. manifolds)],
    [Moreno unit cell (fluid A)], [0.325 m/s slot], [---], [HTC ≈ 17,300 W/m²K, 1.17 × 10⁻⁴ W → Δp ≈ 0.66 kPa], [],
  )]
  , kind: table
  )

- Osman R″\_b-f = (T\_s,avg − T\_f,in)/q″ over the 5 × 5 mm heated area, T\_s = HSUT base temperature (JEP Eq. 2, 7);
  uncertainty 5.3--6.5 %. Thesis Fig. 83: h\_eff ≈ 32,900 W/m²K at 9.18 g/s.
- Osman\'s measured Δp starts upstream of the jet hole → contains the hole entry loss K·½ρv\_j² (K = 0.5 ≈ 1.1 kPa at
  9.25 cm³/s), which our domain (inlet = hole exit) does not: (1) heat-sink-only = measured − entry loss, compared with
  (2)\'s total-pressure drop.
- Moreno R″\_c-f = (T\_case − T\_f)/q″, T\_case at the back of the 2 mm Cu spreader (Eq. 6), so it includes spreading.
  His measured pumping power is for the whole 12-device system incl. manifolds; a unit cell cannot reproduce it → the
  Moreno Δp correction uses his unit-cell CFD only.
- Phase 1 (`calc/phase1/inverter_deprecated/osman_unitcell_check.py`) used 13.1 / 11.2 / 10.3 for Osman: mostly his k\_Cu = 350 CFD points, not
  the test; not changed there.

== Osman et al. 2024 (+ 2021 MS thesis): jet onto elliptic pins, Cu, 50/50 WEG --- case (2)
<osman-et-al-2024--2021-ms-thesis-jet-onto-elliptic-pins-cu-5050-weg--case-2>
#figure(
  align(center)[#table(
    columns: 3,
    align: (auto,auto,auto,),
    table.header([Item], [Value], [Source],),
    table.hline(),
    [Test cell (HSUT) footprint], [7.25 × 17.25 mm (model: quarter, two symmetry planes; X1 8.2, Y1 3.625 mm)], [thesis Fig. 63],
    [Pins], [elliptic, D\_h 1 mm, a/b 3, H\_f 4 mm, S\_L 1.58 mm, S\_D 2.17 mm, no tip gap], [JEP Table 3 case b],
    [Pin layout], [inferred: rows k·S\_L (k = −4…4), staggered offset 1.487 mm → 23 pins, wetted area 527.5 mm² vs thesis Table 14 511.4 (+3 %)], [thesis Fig. 61/62, JEP Fig. 8],
    [Cu base], [0.8 mm], [JEP Fig. 8b],
    [Jet / outlets], [one 2.38 mm round jet over the heater; two 1 mm slots at the cell ends], [JEP §2, thesis Fig. 63],
    [Heat input], [uniform 250 W/cm² on the 5 × 5 mm area under the base (block and solder not modelled)], [JEP §3.2],
    [Fluid], [50/50 WEG at 65 °C: ρ 1048, k 0.42, c\_p 3519, μ 1.2 mPa s], [JEP Table 1],
    [Flow model], [Re\_jet ≈ 2,900--6,500 → SST k-ω (as Osman) + laminar check at 9.25], [decision 1],
  )]
  , kind: table
  )

== Moreno et al. 2022 TPEL: slot jet onto straight Cu fins, ceramic-free, AC-100 --- case (2)
<moreno-et-al-2022-tpel-slot-jet-onto-straight-cu-fins-ceramic-free-ac-100--case-2>
#figure(
  align(center)[#table(
    columns: 3,
    align: (auto,auto,auto,),
    table.header([Item], [Value], [Source],),
    table.hline(),
    [Device / cell], [5 × 5 mm device on a 10 × 10 mm Cu cell, Cu 2 mm thick (model: quarter device, 8 channel pitches of 0.625 mm)], [§III-A],
    [Fins], [0.2 mm thick, 0.425 mm channels, 4 mm tall, 16 per device, straight (fabricated: 14.5 curved, \~8 % higher R)], [§III-A],
    [Slot jet], [1.75 mm wide across the fins at the centre; 0.325 m/s at 4.1 L/min], [§III-A],
    [Flow per device], [1.39 / 2.78 / 5.69 cm³/s (= 1 / 2 / 4.1 L/min ÷ 12)], [],
    [Fluid B (AC-100, 70 °C)], [k 0.13, ρ 761, c\_p 2326, μ 2.5 mPa s], [Table I],
    [Heat input], [uniform flux on the 5 × 5 mm device area under the 2 mm Cu], [decision 3],
    [Flow model], [slot Re ≈ 350 → laminar], [],
  )]
  , kind: table
  )

== Gyroid (3) in the two envelopes
<gyroid-3-in-the-two-envelopes>
Footprint, height, base, heat input, fluid and flow identical to (2); lattice F-2 (a = 2.5 mm, porosity 0.5 → 0.8 over
4 mm); parallel flow. Osman: `G_osman` (L 16.4, W 3.625 mm half cell, wall side, 0.8 mm Cu, heater 5.7--10.7 × 0--2.5 mm).
Moreno: `G_moreno` (half device, 10 mm along the flow × 5 mm, symmetry side, 2 mm Cu, heater 2.5--7.5 × 0--2.5 mm).

Common: chtMultiRegionSimpleFoam (OpenFOAM v2406, podman image), steady SIMPLE, constant properties
(rhoConst, hConst), p\_rgh with g = 0 (no buoyancy), coupled interface `turbulentTemperatureCoupledBaffleMixed`.
SST cases: kOmegaSST, nutLowReWallFunction, compressible::alphatWallFunction (Prt 0.85), inlet 5 % intensity,
`wallDist { method meshWave; }` (missing in the first You SST case → FOAM FATAL at solver start, fixed 11-19).

== Module cases `mod_*`: our module, all finalists (incl. A + E pins) (11-26)
<module-cases-mod>
One inverter module (six dies) with the heat sink exchanged, everything else identical (trial log O1, O1b–O1d; D59).
Generator `tools/phase1/inverter/cfd_case_module.py <par/jet/jetc/sung/pins> [L/min per module] [cells_per_a] [key=value]`; results
in R10 and `results/phase1/inverter/cfd_module.json` (`calc/phase1/inverter/cfd_module_post.py`), figures in the gallery.

#figure(
  align(center)[#table(
    columns: 2,
    align: (auto,auto,),
    table.header([Item], [Value],),
    table.hline(),
    [Package], [30 × 34 mm Cu spreader, 3 mm (ceramic-free E); Cu k 383.5 W/m K, ρ 8960 kg/m³, c#sub[p] 385 J/kg K],
    [Dies], [6 × (5 × 5 mm) at x 4.5–9.5 / 20.5–25.5 mm, y 6.96–11.96 / 14.5–19.5 / 22.04–27.04 mm; 113 W each, uniform flux 4.52 MW/m² on the footprint at z = −3 mm; die and Ag sinter not meshed, T#sub[j] = T#sub[Cu,max] + 3.63 K (die 2.71 + sinter 0.91 K, 1-D, `calc/phase1/total_design_deprecated/phase2_loop.py`)],
    [Fluid], [AC-110 at 65 °C (`calc/fluids.ac110`): ρ 793.7 kg/m³, c#sub[p] 2307 J/kg K, k 0.1345 W/m K, μ 3.358 mPa s, Pr 57.6],
    [Flow], [1.67 / 3.33 / 6.67 L/min per module, inlet 65 °C],
    [Domain], [y′ = y − 17 mm, 0 (symmetry, middle-die centre) to 17 mm (side wall); z −3 mm (die side) → 0 (root) → H (cover)],
    [Mesh], [blockMesh dx = 2.5 mm / c: `c16` 156 µm, `c24` 104 µm; snappy surface level 1 (78 / 52 µm), `nCellsBetweenLevels 3`, no layers; solid = cellZone, split into two regions; sealed pockets → solid],
    [Solver], [`chtMultiRegionSimpleFoam` v2406, steady, laminar, g = 0; schemes/solution from `cfd/A_cht_m0`, solid h PCG relTol 0.01; 500 iterations],
    [BCs], [inlet `flowRateInletVelocity`, 65 °C; outlet p 1 bar, `inletOutlet`; walls no-slip, adiabatic; interface `turbulentTemperatureCoupledBaffleMixed`; heaters `externalWallHeatFluxTemperature` (flux)],
    [Data reduction], [per heater: T#sub[max], area-mean T (die1–4 = upstream middle, upstream side, downstream middle, downstream side); Δp = area-mean static p inlet − outlet; P#sub[hyd] = Δp V̇#sub[module]; energy balance = (outlet − inlet enthalpy flux)/heat in],
  )]
  , caption: [Module cases: common set-up.]
  , kind: table
)

#figure(
  align(center)[#table(
    columns: 4,
    align: (auto,auto,auto,auto,),
    table.header([Feed], [Heat sink], [Inlet / outlet], [Domain],),
    table.hline(),
    [`par`], [F-2 gyroid, a 2.5 mm, φ 0.5 → 0.8, H 4 mm], [end faces x = 0 / 30 mm], [half module],
    [`jet`], [as `par`], [1 mm cover slot over each die (x 6.5–7.5) / 0.5 mm cover strips at ends and middle], [quarter (symmetry x = 0, 15 mm)],
    [`jetc` (selected)], [as `jet`, lattice cleared in a 1 mm column under each slot down to z = 1 mm], [as `jet`], [quarter],
    [`sung`], [straight Cu fins along x, 1 mm channels, 1.83 mm pitch, H 4 mm; `jets=3`: 3 × (1 × 1 mm) jets per channel per die], [as `jet`], [quarter],
    [`pins` (A + E)], [staggered round Cu pins d 0.75 mm, S#sub[T] 1.75 (y) × S#sub[L] 1.52 mm (x), H 6 mm, tips at the cover; centres x = i S#sub[L] (i = 0…19), y′ = j S#sub[T], odd rows + S#sub[T]/2], [end faces x = 0 / 30 mm (no plenum: Δp = core only)], [half module],
  )]
  , caption: [Module cases: feed-specific geometry.]
  , kind: table
)

#figure(
  align(center)[#table(
    columns: 3,
    align: (auto,auto,auto,),
    table.header([Item], [`c16`], [`c24`],),
    table.hline(),
    [Fluid fraction 0 < z < H (analytical 0.834)], [0.829], [0.834],
    [STL triangles (62.5 µm voxel level set)], [2.99 M], [2.86 M],
    [Cells across d / across 1 mm gap], [9.6 / 12.8], [14.4 / 19.2],
    [Background / fluid / solid cells], [1.21 M / 2.67 M / 1.63 M], [4.04 M / 6.43 M / 4.61 M],
    [Max non-orthogonality fluid / solid], [65.1° / 62.5°], [64.9° / 65.0°],
    [Max skewness fluid / solid (faces > 4)], [5.83 (9) / 6.21 (32)], [3.64 (0) / 9.38 (3)],
    [Run (machine, ranks, wall time)], [desktop 16, 2.6 h (3.33); jinjuserver 6, 1.9 h (1.67, 6.67)], [jinjuserver 6, 5.4–5.6 h],
  )]
  , caption: [A + E pins (`mod_pins_q*`): geometry and mesh data.]
  , kind: table
)

Velocities (pins): u#sub[0] = V̇/2/(H W) = 0.136 / 0.272 / 0.545 m/s; gap u#sub[max] = u#sub[0] S#sub[T]/(S#sub[T] − d) =
0.239 / 0.476 / 0.954 m/s; Re#sub[d,max] = 42 / 84 / 169. Pattern artefacts: first row cut in half by the inlet face; at
the side wall the odd rows touch the wall and the even rows leave a 0.875 mm channel (below the 1 mm rule).

Other module meshes at 3.33 L/min (fluid / solid): `jetc` 0.81 / 0.87 M (`c16`), 2.06 / 2.34 M (`c24`); `sung` jets3
0.73 / 0.94 M (`c16`), 1.89 / 2.50 M (`c24`); `par` 1.61 / 1.75 M; `jet` 0.81 / 0.88 M.

= Reproduction CFD: results and discussion (merged from `crosscheck.tex`, 11-20)
<reproduction-cfd-results-and-discussion-merged-from-crosschecktex-11-20>
Working results, written here before they go into `report.tex` (user rule). All values are means over the second half
of each run (the solutions oscillate about a steady mean). #strong[TBD] = run still in the queue. Post-processing:
`calc/phase1/inverter/cfd_repro_post.py` → `results/phase1/inverter/cfd_repro.json`\; `calc/phase1/inverter/cfd_you_post.py` → `results/phase1/inverter/cfd_you.json`\;
`calc/phase1/inverter/cfd_F_post.py` → `results/phase1/inverter/cfd_F.json`. Method (1)(2)(3): see \"Case parameters\" above. All runs:
chtMultiRegionSimpleFoam, steady, energy balance within ±0.6 % (most within ±0.1 %).

== R1. Does our set-up agree with the papers within their error bounds?
<r1-does-our-set-up-agree-with-the-papers-within-their-error-bounds>
Heat transfer (R″ in mm²K/W, h in W/m²K, R\_total in °C/kW); standard meshes unless noted:

#figure(
  align(center)[#table(
    columns: 7,
    align: (auto,auto,auto,auto,auto,auto,auto,),
    table.header([Check], [Reference], [Ref.], [Ours], [Diff.], [Error bound], [Within?],),
    table.hline(),
    [Osman pins, 6.17 cm³/s], [measured R″], [13.55], [12.22], [−9.8 %], [±5.3--6.5 %], [no],
    [Osman pins, 6.17 cm³/s], [his CFD R″], [12.45], [12.22], [−1.8 %], [--], [matches],
    [Osman pins, 9.25 cm³/s], [measured R″], [11.60], [11.21], [−3.4 %], [±5.3--6.5 %], [yes],
    [Osman pins, 13.8 cm³/s], [measured R″], [10.33], [10.54], [+2.0 %], [±5.3--6.5 %], [yes],
    [Moreno fins, 1 / 2 / 4.1 L/min], [measured R″], [31.9 / 25.3 / 20.2], [27.74 / 22.46 / 18.49], [−13.0 / −11.2 / −8.5 %], [±9--10.6 %], [no / no (just) / yes (just)],
    [Moreno fins, 1 / 2 / 4.1 L/min], [his model R″], [27.7 / 22.3 / 18.3], [27.74 / 22.46 / 18.49], [+0.1 / +0.7 / +1.0 %], [--], [matches],
    [Moreno unit cell, 4.1 L/min], [his CFD h], [17,300], [17,380], [+0.5 %], [--], [matches],
    [Kemerli gyroid, 0.4 m/s], [their CFD h], [31,619], [28,775], [−9.0 %], [CFD vs test ≤ 9.1 %], [borderline],
    [You gyroid, 0.1 / 0.2 / 0.4 m/s, SST], [measured R\_total], [87.2 / 67.0 / 52.5], [91.6 / 84.0 / 78.8], [+5 / +25 / +50 %], [≈ ±4 %], [no],
    [You gyroid, 0.2 m/s, laminar, 0.6 mm mesh (T11)], [measured R\_total], [67.0], [76.1], [+13.5 %], [≈ ±4 %], [no],
    [You gyroid, 0.2 m/s, best: k-ε + 0.6 mm mesh (T18)], [measured R\_total], [67.0], [73.3], [+9.4 %], [≈ ±4 %], [no],
    [Osman pins, fine mesh (dx 0.067), SST, 6.17 / 9.25 / 13.8 cm³/s], [measured R″], [13.55 / 11.60 / 10.33], [11.25 / 10.15 / 9.35], [−17 / −12.5 / −9.5 %], [±5.3--6.5 %], [no],
    [Osman pins, fine mesh, k-ε, 9.25 cm³/s (T26)], [measured R″], [11.60], [9.51], [−18 %], [±5.3--6.5 %], [no],
    [Lee & Kim pins, 50 / 150 / 300 mL/min, laminar (R8)], [measured R″\_eff (K cm²/W)], [0.120 / 0.0625 / 0.044], [0.162 / 0.074 / 0.044], [+35 / +19 / +1 %], [≈ 3.6 → 9.1 % (rising with flow; Sec. 2.4.3, check the PDF, the markdown is garbled)], [no / no / yes],
    [Sung jets, k-ε, 50 W/cm², Re\_jet 900 / 2320 / 3610 (R9)], [measured ΔT\_th (K)], [40.0 / 20.5 / 16.0], [33.0 / 21.5 / 18.5], [−17.5 / +4.8 / +16 %], [≈ ±2--3 % (only instrument accuracies given: TC ±0.3 °C, power 0.5 %)], [no / no (near) / no],
    [Sung jets, k-ε, 91 W/cm², Re\_jet 890 / 1980 / 3050 (R9)], [measured ΔT\_th (K)], [77 / 42 / 33], [52.9 / 37.4 / 32.5], [−31 / −11 / −1.6 %], [≈ ±2--3 %], [no / no / yes],
    [Sung jets, SST, 50 W/cm², Re\_jet 900 / 2320 / 3610 (T23)], [measured ΔT\_th (K)], [40.0 / 20.5 / 16.0], [48.9 / 31.4 / 25.8], [+22 / +53 / +61 %], [≈ ±2--3 %], [no],
  )]
  , kind: table
  )

Pressure drop:

#figure(
  align(center)[#table(
    columns: 6,
    align: (auto,auto,auto,auto,auto,auto,),
    table.header([Check], [Reference], [Ref.], [Ours], [Diff.], [Within?],),
    table.hline(),
    [Moreno unit cell], [his CFD], [658 Pa], [634 Pa], [−3.6 %], [yes],
    [Osman pins, heat-sink part, 9.25 cm³/s], [measured], [1.96 kPa], [2.66 kPa], [+36 %], [no (no bound stated)],
    [Kemerli gyroid], [their pumping power / our flow], [1,191 Pa], [3,615 Pa], [×3.04], [no],
    [You gyroid, 0.2 m/s], [their CFD (= test within ±7.9 %)], [535.5 Pa], [417 (0.8 mm) / 456 (0.6 mm)], [−22 / −15 %], [no],
    [Lee & Kim pins, 50 / 150 / 300 mL/min], [from their pumping power], [≈ 0.34 / 1.16 / 2.6 kPa], [0.85 / 3.85 / 11.8 kPa], [×2.5 / ×3.3 / ×4.5], [no],
    [Sung jets], [-- (no Δp reported for the module)], [--], [1.1--10 kPa], [--], [not checkable],
  )]
  , kind: table
  )

Moreno\'s fabricated part had 14.5 instead of the designed 16 fins (his reason for the test being 8--11 % above his
model); we model the design, so his model is the fair reference. Osman\'s measured Δp includes the jet-hole entry and
slot exit (outside our domain), so the +36 % depends on the assumed entry-loss coefficient K = 0.5.

#strong[Reading (updated 11-20).] Against the #emph[authors\' own models] we agree within 1--2 % (Osman CFD, Moreno model and
unit-cell CFD). Against #emph[measurements], only some points fall inside the stated bounds (Osman standard mesh at the two
higher flows, Moreno at the highest flow, Lee & Kim at 300 mL/min, Sung k-ε at Re\_jet 3050). The misses have a
pattern rather than a common sign:

- with #strong[SST/laminar], the low-flow points are too high in R (Osman, You, Lee & Kim, Sung SST): the flow
  dependence is too weak; with #strong[k-ε] on impinging jets it becomes too strong (Sung Re ≈ 900 too cold);
- #strong[mesh refinement lowers R] by 8--11 % (Osman, You), which moved Osman from inside to outside the bound (−9.5 to
  −17 %): the standard-mesh agreement there was partly compensating error;
- every #strong[gyroid] miss is on the high-resistance side (Kemerli −9 % h, You +9 to +50 % R) → our gyroid design
  numbers are conservative.
  Δp: our values are high in three of four checkable cases (Kemerli ×3, Osman +36 %, Lee & Kim ×2.5--4.5) and low in one
  (You −15 to −22 %); only Moreno\'s unit cell matches (−3.6 %). Our Δp is therefore not better than about ±30 %, and up
  to ×3--4 for lattices and manifolds. This is why every design comparison in R3--R9 is made #strong[relative] (same mesh rules,
  same model, (3) × (1)/(2)), not on absolute numbers.

== R2. Kemerli\'s factor-3 pressure drop (trials T5, T6)
<r2-kemerlis-factor-3-pressure-drop-trials-t5-t6>
Kemerli give only the pumping power (3.43 mW at 0.4 m/s); we had backed out 1,191 Pa assuming the flow 0.4 m/s ×
4 mm × 1.8 mm.

#figure(
  align(center)[#table(
    columns: 5,
    align: (auto,auto,auto,auto,auto,),
    table.header([Our Kemerli case], [Flow / nominal], [Δp vs Kemerli], [Pumping power \[mW\]], [h vs Kemerli],),
    table.hline(),
    [`F1_val_c28`: a 1.6 mm, flow-rate inlet], [1.00], [×3.04], [9.25], [−9.0 %],
    [`F1_val18o_c28`: a 1.8 mm, velocity on the open inlet], [0.60], [−35 %], [2.23], [−38 %],
    [`F1_val18_c28`: a 1.8 mm, flow-rate inlet], [1.00], [×2.37], [8.11], [−22.0 %],
    [`F1_val18_c40`: as above, 40 cells per unit cell (2.3 M cells)], [1.00], [×2.41], [8.25], [−19.1 %],
  )]
  , kind: table
  )

No single flow reproduces both their h and their pumping power, so the factor 3 is not only a matter of the inlet
definition.
- #strong[Nor is it the mesh] (T9, 11-20): refining from 28 to 40 cells per unit cell (1.0 → 2.3 M cells) changed h by
  +3.7 % and Δp by +1.7 %, so the c28 mesh is converged to a few per cent here and the ×2.4 Δp gap stays.
- In Kemerli\'s own 1.8 mm geometry our gyroid gives lower h #strong[and] higher Δp; the −9 % h match at 1.6 mm was
  partly luck.
- The rest must sit in how the lattice is built (porosity definition, grading, mesh), which the paper does not give in
  enough detail. Our model is pessimistic against Kemerli\'s on both counts → conservative for F-2.

== R3. Moreno\'s fins vs the gyroid
<r3-morenos-fins-vs-the-gyroid>
#figure(
  align(center)[#table(
    columns: 6,
    align: (auto,auto,auto,auto,auto,auto,),
    table.header([Flow \[L/min\]], [Fins (2) R″], [Gyroid (3) R″], [Gyroid worse by], [Δp fins / gyroid \[Pa\]], [Gyroid corrected],),
    table.hline(),
    [1.0], [27.74], [45.91], [66 %], [42 / 52], [52.8],
    [2.0], [22.46], [33.06], [47 %], [88 / 131], [37.2],
    [4.1], [18.49], [24.76], [34 %], [206 / 371], [27.1],
  )]
  , kind: table
  )

The 0.425 mm fins win at equal flow, more so at low flow: wetted area 13.5 vs 5.0 mm² per mm² of footprint, D\_h 0.77
vs 2.3 mm in laminar developing flow (thermal entry length ≈ 42 mm ≫ 5 mm). But those channels break the DOE 1 mm
particle rule. With 1 mm channels (0.25 mm fins, 8 per device):

#figure(
  align(center)[#table(
    columns: 5,
    align: (auto,auto,auto,auto,auto,),
    table.header([Geometry], [Flow \[L/min\]], [R″ \[mm²K/W\]], [Δp \[Pa\]], [P per device \[mW\]],),
    table.hline(),
    [Fins, 0.425 mm channels (Moreno)], [4.1], [18.5], [206], [1.17],
    [Fins, 1 mm channels], [2.0 / 4.1 / 21.7], [47.7 / 35.8 / 16.4], [23 / 70 / 1,422], [0.065 / 0.40 / 42.9],
    [Gyroid F-2], [4.1], [24.8], [371], [2.11],
    [Fins, 1 mm, at the gyroid\'s Δp / pumping power], [--], [23.2 / 27.1], [371 / --], [-- / 2.11],
  )]
  , kind: table
  )

Under the 1 mm rule the gyroid is 31 % better at equal flow and 9 % better at equal pumping power (the brief\'s
basis); only at equal Δp do the fins lead, by 6 %, at about 3.5× the flow.

== R4. Osman\'s jets on pins vs the gyroid (fine meshes, trials T12, T15--T17)
<r4-osmans-jets-on-pins-vs-the-gyroid-fine-meshes-trials-t12-t15t17>
Same cell (16.4 × 7.25 mm, 0.8 mm Cu base, 5 × 5 mm heater at 250 W/cm², 50/50 WEG at 65 °C); pins on 0.067 mm cells,
gyroid on 28 cells per unit cell. Corrected = (3) × (1)/(2) with Osman\'s measured (1).

#figure(
  align(center)[#table(
    columns: 7,
    align: (auto,auto,auto,auto,auto,auto,auto,),
    table.header([Flow \[cm³/s\]], [\(1) measured], [\(2) pins], [\(3) gyroid], [Gyroid vs pins], [\(3) corrected], [Δp (3) corrected vs (1) heat sink \[kPa\]],),
    table.hline(),
    [6.17], [13.55], [11.25], [11.04], [−1.8 %], [13.30], [0.81 vs 0.95 (−15 %)],
    [9.25], [11.60], [10.15], [10.14], [0.0 %], [11.59], [1.50 vs 1.96 (−23 %)],
    [13.8], [10.33], [9.35], [9.44], [+0.9 %], [10.43], [2.85 vs 4.16 (−31 %)],
  )]
  , kind: table
  )

#strong[The gyroid matches Osman\'s jets on pins thermally within ±2 % at all three flows, at 15--31 % lower pressure drop.]
On the standard meshes the gyroid looked 2.9--5.6 % better (pins 12.22 / 11.21 / 10.54, gyroid 11.53 / 10.70 / 10.23);
that was a mesh effect: refining lowered the pins by 8--11 % but the gyroid by only 4--8 %. The pressure-drop lead
grows with flow because the jets\' dynamic pressure rises faster than the lattice friction.

Other findings in this cell:

- Laminar check of (2) at 9.25: R″ 11.23 vs SST 11.21, Δp 0.403 vs 0.390 kPa → #strong[our SST behaves laminar] even at
  Re\_jet 4,300. 15 % inlet turbulence (T13) changes R″ by only +0.5 %.
- Our pins respond too weakly to flow (fall over the three flows: 14 % on 0.1 mm, 17 % on 0.067 mm; measured and
  Osman\'s CFD 24 %). On the fine mesh our pins sit 9--17 % below the measurement but match Osman\'s own CFD at 13.8
  (9.35 vs 9.42). Neither mesh is proven converged.
- #strong[Same model for both (T26, 11-20)]: the earlier pairing was laminar gyroid vs SST pins. With k-ε for both at
  9.25 cm³/s: pins 9.51 (SST 10.15), gyroid 9.67 (laminar 10.14) mm²K/W → gyroid +1.7 % (was −0.1 %), Δp 1.98 vs
  0.41 kPa in the unit cell. #strong[The verdict does not depend on the turbulence model]\; k-ε moves our pins further from
  the measurement (−18 %), so for Osman\'s cell k-ε is not the better model (unlike Sung\'s jets). The 6.17 and
  13.8 cm³/s k-ε pairs are queued.

== R5. You 2024: validation against measured gyroid data (trials T2--T4, T11, T14, T18)
<r5-you-2024-validation-against-measured-gyroid-data-trials-t2t4-t11-t14-t18>
#figure(
  align(center)[#table(
    columns: 7,
    align: (auto,auto,auto,auto,auto,auto,auto,),
    table.header([Case], [v\_in \[m/s\]], [R\_total ours], [Measured], [Their CFD], [Ours vs measured], [Δp ours \[Pa\]],),
    table.hline(),
    [`you_v0.2` (laminar, 0.8 mm)], [0.2], [84.1], [67.0], [67.8], [+25.6 %], [417 (theirs 535.5)],
    [`you_v0.1_sst`], [0.1], [91.6], [87.2], [85.1], [+5.0 %], [126],
    [`you_v0.2_sst`], [0.2], [84.0], [67.0], [67.8], [+25.4 %], [407],
    [`you_v0.4_sst`], [0.4], [78.8], [52.5], [53.5], [+50.1 %], [1,399],
    [`you_v0.2_keps` (their k-ε model)], [0.2], [80.1], [67.0], [67.8], [+19.6 %], [384],
    [`you_v0.2_dx06` (laminar, 0.6 mm mesh)], [0.2], [76.1], [67.0], [67.8], [+13.5 %], [456],
    [`you_v0.2_keps_dx06` (k-ε, 0.6 mm mesh)], [0.2], [#strong[73.3]], [67.0], [67.8], [#strong[\+9.4 %]], [428],
    [`you_v0.2_fig5` (no wall shell)], [0.2], [174.6], [67.0], [67.8], [+161 %], [412 (rejected)],
  )]
  , kind: table
  )

- #strong[SST = laminar] (84.0 vs 84.1): the low-Re SST damps turbulence at these pore Reynolds numbers.
- #strong[Weak flow dependence]: measured R\_total falls 23 % from 0.1 to 0.2 m/s, ours (SST) only 8 %. Fitting
  R = R\_c + C·v⁻ⁿ gives a flow-independent part R\_c ≈ 68 °C/kW (ours) vs ≈ 16 (measured, close to the 1-D conduction of
  the 3 mm AlSi10Mg wall, 13.8 °C/kW). At 0.4 m/s our R splits into 53.8 °C/kW heater → mean interface and 24.9
  interface → fluid.
- #strong[Wall shell] (T14): without the wall, 72 % of the heated face lies over fluid → R 175; the paper\'s CFD must include
  the wall (Fig. 4b: 22 mm = 16 + 2 × 3 mm), so the rig model is kept.
- #strong[Turbulence model] (T4): their k-ε closes only about 4 of the 17 °C/kW gap.
- #strong[Mesh] (T11): background 0.6 vs 0.8 mm closes about half the gap (+13.5 %); not converged.
- #strong[Both together] (T18): k-ε on the 0.6 mm mesh gives 73.3 °C/kW (#strong[\+9.4 %], best so far; Δp −20 %); the two effects
  roughly add (−4.0 and −8.0 alone, −10.8 together). A finer mesh does not fit the desktop\'s 11 GB.
- Every result is on the high-resistance side → the gyroid design numbers are conservative.

== R6. Our design F-2: mesh convergence (trials T19, T20)
<r6-our-design-f-2-mesh-convergence-trials-t19-t20>
#figure(
  align(center)[#table(
    columns: 5,
    align: (auto,auto,auto,auto,auto,),
    table.header([Case], [Cells per unit cell], [h\_b \[W/m²K\]], [T\_j (by ratio to A)], [Note],),
    table.hline(),
    [`F2`], [20], [18,088], [139.3 °C], [fixed T at the lattice root],
    [`F2_c28`], [28], [17,661], [140.2 °C], [−2.4 % vs 20],
    [`F2_c36`], [36], [21,288], [133.7 °C], [+20.5 % vs 28; worse mesh (non-ortho 62°, skew 3.8)],
    [`F2f_c28` (flux on 0.8 mm Cu base)], [28], [R″ 54.74 mm²K/W], [--], [T20, reference for the check],
    [`F2f_c36`], [36], [R″ 51.66 mm²K/W (−5.6 %), Δp +3.3 %], [--], [T20 result],
  )]
  , kind: table
  )

The 28 → 36 jump of the fixed-T root cases is non-monotonic. With a flux on a 0.8 mm Cu base instead (T20) the same
lattice changes by only #strong[−5.6 % in R″ and +3.3 % in Δp] from 28 to 36 cells: the +20 % was mostly an artefact of the
fixed-T root boundary (heat enters only through the snapped contact spots). #strong[The design\'s remaining mesh error is
about 5 %, in the direction of better cooling, so the current F-2 numbers are slightly conservative.]

== R8. Lee & Kim 2024 at microscale: pins vs a 90 µm gyroid in the manifold unit cell (trial T22)
<r8-lee--kim-2024-at-microscale-pins-vs-a-90-µm-gyroid-in-the-manifold-unit-cell-trial-t22>
Water 23 °C, q″ 400 W/cm², half manifold period; R″\_th,eff = (T\_heater − T\_in)/q″ − t\_s/k\_s (K cm²/W); pumping power
for the whole chip from the unit-cell Δp (`calc/phase1/inverter/cfd_leekim_post.py` → `results/phase1/inverter/cfd_leekim.json`).

#figure(
  align(center)[#table(
    columns: 8,
    align: (auto,auto,auto,auto,auto,auto,auto,auto,),
    table.header([Flow \[mL/min\]], [\(1) measured pins], [\(2) our pins], [\(3) our gyroid], [Gyroid vs pins], [\(3) corrected], [Δp pins / gyroid \[kPa\]], [P\_pump pins / gyroid \[mW\]],),
    table.hline(),
    [50], [0.120], [0.162 (+35 %)], [0.127], [−22 %], [0.094], [0.85 / 1.64], [0.71 / 1.37],
    [150], [0.0625], [0.074 (+19 %)], [0.060], [−19 %], [0.051], [3.85 / 7.53], [9.6 / 18.8],
    [300], [0.044], [0.044 (+1 %)], [0.040], [−10 %], [0.040], [11.8 / 22.2], [59 / 111],
  )]
  , kind: table
  )

- #strong[Equal flow]: the microscale gyroid is 10--22 % lower in R″\_eff, at about twice the pressure drop.
- #strong[Equal pumping power] (log--log interpolation of each curve): gyroid −5 / −2 / +4 % vs pins at the pins\' 0.71 /
  9.6 / 59 mW → #strong[about equal at microscale too], as in Osman\'s cell (R4): the trade-off is set by Δp.
- #strong[Validation of our pins model]: +35 / +19 / +1 % against the measurement → the same weak flow dependence as in
  Osman and You: now seen in three papers with different structures, scales and fluids → systematic in our set-up.
- #strong[Δp]: our pins 0.85 / 3.85 / 11.8 kPa vs about 0.34 / 1.16 / 2.6 kPa from their pumping power (×2.5 → ×4.5, growing
  with flow → inertial losses, e.g. our straight rectangular conduits vs their 13° tapered ones); same direction as
  Kemerli and Osman (our Δp high).

== R9. Sung & Mudawar 2008: hybrid jets/micro-channel vs the gyroid (trials T21, T23--T25)
<r9-sung--mudawar-2008-hybrid-jetsmicro-channel-vs-the-gyroid-trials-t21-t23t25>
HFE-7100, quarter unit cell of the paper\'s Table 1; ΔT\_th = T\_th − T\_in with T\_th 5.08 mm above the heater by 1-D
conduction (paper Fig. 4/9); same flow per unit width in (2) and (3) at each Re\_jet; both with standard k-ε + wall
functions on the wall-refined meshes (`calc/phase1/inverter/cfd_sung_post.py` → `results/phase1/inverter/cfd_sung.json`). Equal pumping power: P ∝
Δp × Re\_jet, log--log interpolation of the gyroid curve to each jets point.

#figure(
  align(center)[#table(
    columns: 9,
    align: (auto,auto,auto,auto,auto,auto,auto,auto,auto,),
    table.header([q″\_eff, T\_in], [Re\_jet], [\(1) measured ΔT\_th \[K\]], [\(2) our jets k-ε], [\(3) our gyroid k-ε], [Gyroid vs jets, equal flow], [\(3) corrected], [Δp jets / gyroid \[kPa\]], [Gyroid vs jets, equal P\_pump],),
    table.hline(),
    [50 W/cm², 0 °C], [900], [40.0], [33.0 (−17.5 %)], [56.0], [+70 %], [67.9], [1.14 / 2.78], [+89 %],
    [], [2320], [20.5], [21.5 (+4.8 %)], [40.8], [+90 %], [39.0], [3.86 / 14.9], [+124 %],
    [], [3610], [16.0], [18.5 (+16 %)], [24.8], [+34 %], [21.4], [6.93 / 33.9], [+129 %],
    [91 W/cm², −20 °C], [890], [77.0], [52.9 (−31 %)], [94.2], [+78 %], [137], [2.03 / 4.94], [+94 %],
    [], [1980], [42.0], [37.4 (−11 %)], [76.1], [+104 %], [85.4], [5.69 / 20.2], [+130 %],
    [], [3050], [33.0], [32.5 (−1.6 %)], [48.8], [+50 %], [49.6], [10.0 / 44.7], [+141 %],
  )]
  , kind: table
  )

- #strong[The gyroid loses clearly here]: +34 to +104 % in ΔT\_th at equal flow and +89 to +141 % at equal pumping power,
  with 2.4--4.9× the Δp. Sung\'s hybrid design puts the coolant straight onto the heated floor through jets and
  leaves through 1.83 mm-deep micro-channels, so it is built for a high-flux, small-area spot; the gyroid in parallel
  flow along 20 mm has no impingement and heats the coolant on the way. This is the opposite of Osman (R4), where the
  gyroid matched pins at lower Δp: #strong[the gyroid\'s merit depends on the competitor\'s flow path], and a jet-fed
  design is the strongest one we tested.
- #strong[Validation of our jets model] (k-ε): −17.5 / +4.8 / +16 % at 50 W/cm² and −31 / −11 / −1.6 % at 91 W/cm²: within
  ±16 % at Re\_jet ≥ 1980; too cold at Re ≈ 900 (k-ε\'s known excess stagnation heat transfer at low Re, where the
  jets are near laminar). Here the #strong[flow dependence is too strong], unlike Osman / You / Lee & Kim with SST/laminar.
- #strong[SST vs k-ε] (jets, 50 W/cm²): SST +22 / +53 / +61 %, k-ε −17.5 / +4.8 / +16 % at Re 900 / 2320 / 3610 → the two
  bracket the measurement at Re 900; above it k-ε is right and SST far off. The gyroid is model-sensitive too
  (laminar 53.5 vs k-ε 40.8 K at Re 2320, T25). Mesh step (T23): coarse 39.3 → refined 31.4 K (SST).
- #strong[Corrected values] at Re ≈ 900 carry the large low-Re correction (×1.21 and ×1.46), so they are the least certain;
  the verdict does not depend on them (the raw equal-flow comparison already shows +70--78 %).
- Δp could not be validated: the paper gives no pressure drop for this test module.

== R7. Conclusions of the paper reproductions (R1--R6, R8, R9)
<r7-conclusions-so-far-for-the-cfd-discussion>
#block[
#set enum(numbering: "1.", start: 0)
+ #strong[Systematic: our models respond too weakly to flow] (low-flow points too high in R, high-flow points close) in
  Osman, You and Lee & Kim (SST/laminar); with k-ε on Sung\'s jets the flow dependence is too strong instead (R9);
  Δp tends to be high (Kemerli, Osman, Lee & Kim).
+ #strong[Mesh resolution matters most]: refining changed the results by 8--11 % (Osman pins, You gyroid); no mesh is
  proven converged.
+ #strong[Turbulence model: secondary in channel/pin flow, decisive for impinging jets.] SST = laminar in Osman/You;
  k-ε helps by about 5 % (You); inlet turbulence has no effect. In Sung\'s jets k-ε took the error from +53 % (SST) to
  \+4.8 % and the gyroid there changed by 24 % (R9) → use the reference paper\'s own model where it is known.
+ #strong[All gyroid misses are on the high-resistance side] → the F-2 numbers are conservative.
+ #strong[Comparisons need matched meshes and models]: done that way, the gyroid equals Osman\'s pins thermally at 15--31 %
  lower Δp, equals Lee & Kim\'s pins at equal pumping power, and loses clearly to Sung\'s hybrid jets (+89--141 % at
  equal pumping power).
+ #strong[The gyroid\'s merit depends on how the coolant reaches it.] Fed from above (Osman\'s jet, Lee & Kim\'s manifold)
  it equals or beats pins; in long parallel flow along the base it loses to jets (Sung, R9) and to fins (Moreno, R3).
  Even under the DOE 1 mm rule, Sung\'s jets (1 mm holes, T27) stay ahead: equal to the gyroid at equal flow at the
  lowest flow, 21 % cooler at the 2320 flow, at 7 % of its Δp; at equal pumping power the gyroid is 40--73 % hotter.

  → Our design work on the gyroid starts with the feed (optimisation step O1: parallel vs slot-fed in our module
  envelope), before lattice details (O2: graded density, sheet gyroid; O3: stretched cells, two layers).
+ Open: Kemerli Δp (×2.4 at matched geometry, mesh-independent within 2 % (T9) → ask the authors); F-2 mesh convergence settled (T20: about 5 %, conservative); equal-pumping-power plot for all
  papers; the 8-jet 1 mm variant (T27b) and the Osman k-ε flow sweep (T26) are queued.
]

== R10. Module finalists: mesh refinement check (c16 vs c24)
<r10-module-finalists-mesh-refinement-check-c16-vs-c24>
In the chip-to-coolant stack plots on the standard module mesh (`c16`, 16 cells per 2.5 mm = 156 µm background), most of the temperature drop sits in the first coolant cell adjacent to the wall (for `jetc`, Cu top 137 °C vs first coolant cell 81 °C under the jet), meaning the wall thermal boundary layer is resolved by about one cell. Every finalist point was therefore re-run on a finer mesh (`c24`, 24 cells per 2.5 mm = 104 µm background; `results/phase1/inverter/cfd_module.json`). Values below are the hottest copper point under a die (`T_Cu,max`; `T_j = T_Cu,max + 3.63 K`).

#figure(
  align(center)[#table(
    columns: 4,
    align: (auto,auto,auto,auto,),
    table.header([Case], [Standard mesh (`c16`, 156 µm)], [Fine mesh (`c24`, 104 µm)], [Change in T (Δp)],),
    table.hline(),
    [`jetc` gyroid, 1.67 L/min], [176.1 °C, 0.27 kPa], [171.5 °C, 0.26 kPa], [−4.6 K (−4 % of ΔT)],
    [`jetc` gyroid, 3.33 L/min], [156.4 °C, 0.91 kPa], [148.9 °C, 0.86 kPa], [−7.5 K (−8 %; Δp −5 %)],
    [`jetc` gyroid, 6.67 L/min], [144.3 °C, 3.24 kPa], [135.5 °C, 3.06 kPa], [−8.8 K (−11 %; Δp −6 %)],
    [`A + E` pins, 1.67 L/min], [177.1 °C, 0.47 kPa], [175.4 °C, 0.48 kPa], [−1.7 K (−2 %; Δp +2 %)],
    [`A + E` pins, 3.33 L/min], [159.1 °C, 1.35 kPa], [153.2 °C, 1.38 kPa], [−5.9 K (−6 %; Δp +2 %)],
    [`A + E` pins, 6.67 L/min], [150.7 °C, 4.13 kPa], [141.8 °C, 4.55 kPa], [−8.9 K (−10 %; Δp +10 %)],
    [`Sung-type` (jet rows), 3.33 L/min], [231.3 °C, 6.55 kPa], [222.0 °C, 5.50 kPa], [−9.3 K (−6 %; Δp −16 %)],
    [`Sung-type` (jet rows), 6.67 L/min], [205.3 °C, 25.56 kPa], [186.7 °C, 21.25 kPa], [−18.6 K (−13 %; Δp −17 %)],
  )]
  , caption: [Module finalist mesh check (`c16` vs `c24`, 500 iterations, energy balance +1.0 … +1.9 %). `mod_sung_q6.67_c24_jets3` stopped at iteration 381 when the desktop restarted and was continued from iteration 250; die maximum 186.5 °C at 350 and 186.7 °C at 500.]
  , kind: table
)

#figure(
  align(center)[#table(
    columns: 4,
    align: (auto,auto,auto,auto,),
    table.header([Equal Δp], [`jetc` gyroid (`c24`)], [`A + E` pins (`c24`)], [Gyroid lead (standard `c16`)],),
    table.hline(),
    [1 kPa], [82.2 K], [94.5 K], [12.3 K (8.5 K)],
    [3 kPa], [70.7 K], [80.7 K], [9.9 K (8.0 K)],
    [10 kPa], [60.0 K\*], [70.2 K\*], [10.1 K (9.6 K)],
  )]
  , caption: [Fine-mesh (`c24`) equal-Δp comparison (`ΔT = T_Cu,max − T_in`, log–log across the three-point sweeps; \*extrapolated above both sweeps).]
  , kind: table
)

#figure(
  align(center)[#table(
    columns: 9,
    align: (auto,auto,auto,auto,auto,auto,auto,auto,auto,),
    table.header([Mesh], [Flow \[L/min\]], [T#sub[Cu,max] \[°C\]], [T#sub[j] \[°C\]], [R#sub[th,j-f] \[K/W\]], [Die spread \[K\]], [Δp \[kPa\]], [P#sub[hyd] \[W\]], [Energy bal.],),
    table.hline(),
    [`c16`], [1.67], [177.1], [180.7], [1.024], [13.2], [0.47], [0.013], [+1.8 %],
    [`c16`], [3.33], [159.1], [162.7], [0.865], [9.4], [1.35], [0.075], [+1.9 %],
    [`c16`], [6.67], [150.7], [154.3], [0.791], [7.8], [4.13], [0.459], [+1.9 %],
    [`c24`], [1.67], [175.4], [179.0], [1.009], [14.5], [0.48], [0.013], [+1.4 %],
    [`c24`], [3.33], [153.2], [156.9], [0.813], [10.1], [1.38], [0.077], [+1.5 %],
    [`c24`], [6.67], [141.8], [145.5], [0.712], [8.0], [4.55], [0.506], [+1.9 %],
  )]
  , caption: [A + E pins, full data (`results/phase1/inverter/cfd_module.json`; R#sub[th,j-f] = (T#sub[j] − T#sub[in])/Q#sub[die]; die spread = max − min of the four die-mean T; hottest die always die3, downstream middle). Set-up: @module-cases-mod.]
  , kind: table
)

#strong[A + E convergence.] Final initial residuals U, p\_rgh ≤ 8 × 10⁻⁷ (`q6.67` `c16` ≤ 3.4 × 10⁻⁵), h ≤ 4 × 10⁻⁴;
T#sub[Cu,max] changes < 0.01 K over iterations 400–500.

#strong[Except `mod_pins_q6.67_c24`]: U, p\_rgh residuals stall
at 2.2–2.3 × 10⁻² from iteration 250 to 500 while T#sub[Cu,max] (141.7–141.9 °C) and Δp (4.55 ± 0.01 kPa) are steady →
integral values usable, local fields not a converged steady state (likely pin-wake unsteadiness at Re#sub[d] ≈ 170; not
checked).

#strong[Not reconciled]: Phase 1 A + E T#sub[j] 144.8 °C (model) / 147.2 °C (CHT-corrected basis, D31) vs
162.7 / 156.9 °C here at the same 3.33 L/min; do not mix the two in one table.

Recomputing the 3 kPa weighted matrix on the fine-mesh (`c24`) sweeps (`T_j` gyroid 139.4 °C vs `A + E` 149.4 °C; die spread 4.3 vs 8.7 K) gives total scores *`A + E` 3.38 vs `jetc` gyroid 3.19* (standard mesh 3.27 / 3.02); feasible-only Dirichlet win share shifts from 73 / 27 % to *66 / 34 %*, while thermal-only Dirichlet stays *100 % `jetc` gyroid*. The gap covered by the qualitative scores shrinks from 0.25 to 0.19: on the fine mesh the gyroid wins at manufacturing/cost `3 / 3` (`3.44` vs `3.38`) and loses narrowly at `3 / 2` (`3.32`).

#strong[Reading.]
- Absolute temperatures are not yet mesh-converged (moving 2–13 % of ΔT, larger at higher flow; `A + E` at 1.67 L/min shifts by only 1.7 K), but every design moves in the same direction and the ranking holds.
- The gyroid's lead over `A + E` *grows* on the fine mesh (from 2.7 to 4.4 K in `T_j` at 3.33 L/min at 38 % lower Δp; 8 → 10 K at 3 kPa, 8.5 → 12.3 K at 1 kPa), and `A + E` Δp rises (+10 % at 6.67 L/min) while the gyroid's falls.
- The Sung-type remains thermally infeasible on the fine mesh (`T_j` 225.6 °C at 3.33 L/min and 190.3 °C at 6.67 L/min, 21.3 kPa > DOE 13.8 kPa; 3 kPa ΔT = 176 K, `T_j ≈ 245 °C` vs 71 K for the gyroid).

Finalist figures at 3.33 L/min (`mod_jetc_q3.33`, `mod_pins_q3.33`, `mod_sung_q3.33_jets3`: `die_xz`, `slot_yz`, `iso`, `stack`) are in the Figure Gallery below.

== R11. Module finalists: temperature-dependent viscosity check (11-26)
<r11-module-finalists-viscosity-check>
The module runs use AC-110 properties fixed at 65 °C. Next to the hot copper the real viscosity is about three times lower (3.36 mPa s at 65 °C, about 1.0 mPa s at 140 °C). The two finalists at the design point (3.33 L/min, standard `c16` mesh) were therefore re-run with tabulated μ(T) (`tools/phase1/inverter/cfd_case_module.py … visc=var`, from `calc/fluids.ac110`; *extrapolated above 100 °C*); ρ, c#sub[p] and k stay at 65 °C, everything else is identical (`mod_{pins,jetc}_q3.33_viscvar`, `results/phase1/inverter/cfd_module.json`).

#figure(
  align(center)[#table(
    columns: 5,
    align: (auto,auto,auto,auto,auto,),
    table.header([Case (3.33 L/min, `c16`)], [Constant μ: T#sub[Cu,max] (T#sub[j]), Δp], [μ(T): T#sub[Cu,max] (T#sub[j]), Δp], [Change in T], [Change in Δp],),
    table.hline(),
    [`jetc` gyroid], [156.4 (160.0) °C, 0.91 kPa], [151.2 (154.8) °C, 0.80 kPa], [−5.2 K (−5.7 % of ΔT)], [−12 %],
    [`A + E` pins], [159.1 (162.7) °C, 1.35 kPa], [157.4 (161.1) °C, 0.99 kPa], [−1.6 K (−1.8 % of ΔT)], [−27 %],
    [`jetc` lead], [2.7 K, 33 % lower Δp], [6.3 K, 19 % lower Δp], [lead +3.6 K], [],
  )]
  , caption: [Viscosity check (500 iterations; every die T#sub[Cu,max] changes < 0.05 K over iterations 250–500; energy balance +1.9 % in both, as in the constant-μ runs).]
  , kind: table
)

#strong[Reading.] Both designs become cooler and need less pressure, as §3 of the inverter report expected (conservative constant-μ results).
- The gyroid gains more in temperature (−5.2 vs −1.6 K; the pin-bank correlation estimate was about −3 K): its jets strike the hottest wall directly, where μ falls most, while in the pin bank the heat leaves through the pin sides into fluid nearer the bulk temperature.
- The pin bank gains more in Δp (−27 vs −12 %), but `jetc` still runs at lower Δp.
- At equal flow the `jetc` lead grows from 2.7 to 6.3 K, and `jetc` is both cooler and at lower Δp, so it stays ahead at any equal Δp too.

*The viscosity simplification does not change the selection*; it slightly favours `A + E` in the constant-μ tables. Only the design point was checked (no flow sweep, no `c24` combination), so the equal-Δp tables above stay on constant μ.

== R12. `jetc` at the loop operating points: check of the $T_j$ law (12-03)
<r12-jetc-loop-point>
The loop scales $T_j$ from the 65 °C / 113 W `c24` point with $T_j = 65 + 87.5 (Q_"die"\/113.4)^0.968 + 1.053 (T_"in" - 65)$. Two runs check it where the loop operates (`loop_model.json` `best`, 40 °C ambient): the `mod_jetc_q3.33` set-up with heat per die, inlet temperature, μ(T) and properties at the inlet changed (`cfd_case_module.py jetc 3.33 24 visc=var tin=37.6 qdie=47.32`, and `jetc 3.33 16 visc=var tin=32.7 qdie=88.81` for 150 kW). The die stays a uniform flux on its footprint (treated as conservative by the team).

#figure(
  align(center)[#table(
    columns: 6,
    table.header([Case], [T#sub[Cu,max] [°C]], [T#sub[j] CFD (law) [°C]], [CFD − law], [R#sub[th,j-f] CFD / law [K/W]], [Δp [kPa]],),
    table.hline(),
    [`mod_jetc_q3.33_c24_qdie47.32_tin37.6_viscvar` (100 kW)], [73.87], [75.39 (73.71)], [+1.68 K], [0.799 / 0.763], [0.96],
    [`mod_jetc_q3.33_qdie88.81_tin32.7_viscvar` (150 kW, `c16`)], [104.17], [107.03 (100.07)], [+6.95 K], [0.837 / 0.759], [0.96],
    [same, `c24`-scaled (ΔT × 0.918, 65 °C pair)], [98.3], [101.2 (100.07)], [+1.1 K], [0.771 / 0.759], [],
  )]
  , caption: [Loop-point check (500 iterations; hottest die changes < 0.001 K over 250–500; energy balance +1.5 % `c24`, +1.9 % `c16`). T#sub[j] = T#sub[Cu,max] + 3.63 K × Q#sub[die]/113 W.]
  , kind: table
)

#strong[Reading.] The law is 1.7 K optimistic at the sizing point: colder, more viscous oil raises R#sub[th,j-f] from 0.772 K/W at the anchor to 0.799 K/W, while the law's inlet slope > 1 lowers it to 0.763 K/W. At 150 kW the raw `c16` gap of 7 K is mostly mesh (the law is anchored on `c24`); scaled to `c24` it is about 1 K. Core Δp rises by 0.10 kPa (11 %). The law is kept; an inlet slope of 1.0 would fit both points within 0.6 K (not applied).

= Discussion: did the papers use a different pressure model? (11-19)
<discussion-did-the-papers-use-a-different-pressure-model-11-19>
No. All four papers solve the steady incompressible momentum equation with the pressure-gradient term in ANSYS
Fluent, like our solver. The differences are the turbulence model and how Δp is defined, measured, or where the
flow rate is imposed.

#figure(
  align(center)[#table(
    columns: 5,
    align: (auto,auto,auto,auto,auto,),
    table.header([Paper], [Their flow model], [Their Δp], [Ours], [Likely cause of the difference],),
    table.hline(),
    [Moreno 2022 (unit cell)], [laminar, incompressible, no buoyancy], [inlet − outlet, unit-cell CFD], [laminar, static], [none: same physics and definition → −3.6 %],
    [You 2024], [k-ε (Re 737--5110)], [measured across the channel (their CFD within ±7.9 % of it)], [laminar], [first suspected turbulence model; tested (R5): SST = laminar, k-ε closes only \~4 of 17 °C/kW, a finer mesh about half → mostly mesh resolution],
    [Osman 2024], [SST k-ω, uniform velocity inlet / constant-pressure outlet], [measured between inlet port and a port near the 1 mm slot (includes jet-hole entry and slot exit)], [SST, domain starts after the hole], [definition: our +36 % depends on the assumed entry-loss coefficient (K = 0.5)],
    [Kemerli 2025], [laminar, velocity inlet / pressure outlet], [#strong[not given]\; only pumping power 3.43 mW → we backed out 1,191 Pa assuming flow = 0.4 m/s × 4 mm × 1.8 mm], [laminar, superficial flow over the full inlet, a = 1.6 mm], [definition + geometry (hypothesis): a Fluent velocity inlet fixes 0.4 m/s on the open part only (\~56 % of the nominal flow in our test) → their Δp ≈ 2,100 Pa, our ratio ≈ ×1.7 instead of ×3; a 1.6 vs 1.8 mm cell → ≈ ×1.27 more (laminar Δp ∝ 1/a²). Tested (R2): not only the definition; in their 1.8 mm geometry our gyroid gives lower h and Δp ×2.4.],
  )]
  , kind: table
  )

Error bounds stated by the papers (for the validation summary table, see `overview.md` open issues):
Osman R″ ±5.3--6.5 %; Moreno R″ ±9--10.6 % (95 %), pumping power ±8--35 %; You heat flux ±3.5 %, thermocouples
±0.2 °C, their CFD vs test: surface T ±0.9 %, Δp ±7.9 %, R\_total ±4.5 %; Kemerli CFD vs channel test: max 9.1 %,
mean 7.2 %.

= Run-history items worth a sentence
<run-history-items-worth-a-sentence>
- Desktop WSL restarted twice on 11-19 (\~08:50, \~09:02 UTC); `you_v0.2` stopped at iteration 1,684 and was reduced
  from the 250--1,684 average (quantities steady from \~250: heater T ±0.2 K std).
- Laminar `you_v0.2` never reaches a steady residual (pseudo-steady oscillation) --- consistent with an unsteady/
  turbulent flow at Re\_duct 3,589.

= Trial-and-error log (for the CFD discussion; user, 11-19)
<trial-and-error-log-for-the-cfd-discussion-user-11-19>
Every trial run, why it was tried, what came out, and what was difficult. Newest last. The user\'s rule (11-19):
improvement trials are queued without asking; each one is logged here so the discussion can show how the CFD error
was reduced.

#figure(
  align(center)[#table(
    columns: 6,
    align: (auto,auto,auto,auto,auto,auto,),
    table.header([\#], [Date], [Trial], [Why], [Result], [Difficulty / lesson],),
    table.hline(),
    [T1], [11-19], [Moreno unit cell (`moreno_q4.1_unitcell`)], [check our Δp in a geometry where definitions match], [HTC +0.5 %, Δp −3.6 % vs his CFD], [none; shows the set-up is fine when definitions match],
    [T2], [11-19], [You 2024, laminar (`you_v0.2`)], [first validation against measured gyroid data], [R\_total +26 %, Δp −22 %], [laminar solution never reaches a steady residual (pseudo-steady oscillation); desktop WSL restarted twice and stopped the run at iteration 1,684 → averaged 250--1,684],
    [T3], [11-19], [You 2024, SST (`you_v0.{1,2,4}_sst`)], [paper used k-ε; turbulence suspected], [0.1 m/s: +5.0 %; 0.2 m/s: R 84.0 (+25.4 %), Δp 407 Pa (−24 %) = laminar (84.1, 417)], [first SST case crashed at solver start: SST needs `wallDist { method meshWave; }` (Osman generator had it, You generator not); SST at 0.2 m/s ≈ laminar → low-Re SST damps turbulence at pore Re; measured R falls 23 % from 0.1→0.2 m/s, ours only 8.5 %],
    [T4], [11-19], [You 2024, standard k-ε + wall functions (`you_v0.2_keps`)], [reproduce the paper\'s own model: is their match a k-ε artefact or real mixing?], [#strong[R\_total 80.1 (+19.6 %) vs SST 84.0 / laminar 84.1; Δp 384 Pa (−28 %)]], [the turbulence model explains only \~4 of the \~17 °C/kW gap; Δp moves further away; the rest (mostly conduction, see obs.) stays open → T11 (mesh)],
    [T5], [11-19], [Kemerli, a 1.8 mm, velocity on the open inlet (`F1_val18o_c28`)], [was the ×3 Δp a definition issue (their inlet/flow)?], [flow 60 %, Δp −35 %, h −38 % vs Kemerli], [no single flow matches both their h and pumping power → not only a definition issue; run stopped at 1,500 (steady from \~350)],
    [T6], [11-19], [Kemerli, a 1.8 mm, flow-rate inlet (`F1_val18_c28`)], [separate the cell-size effect from the inlet effect], [final (it 850, steady from \~350): Δp ×2.37, pumping power 8.11 vs 3.43 mW, h −22.0 % (a 1.6 mm: ×3.04, −9 %)], [the −9 % h match at a 1.6 mm was partly luck; our gyroid gives lower h #strong[and] higher Δp than Kemerli\'s → lattice geometry/porosity definition suspected],
    [T9], [11-19], [Kemerli, a 1.8 mm, mesh 40 cells per unit cell (`F1_val18_c40`, 2.33 M cells) vs 28], [Kemerli\'s lattice is the same network gyroid (their Eq. 1, solid inside c), so the remaining gap is mesh or undocumented geometry; F-2\'s grid check (20→28) moved h only −2.4 % but Δp was never checked], [#strong[c28 → c40: h +3.7 % (vs Kemerli −22.0 → −19.1 %), Δp +1.7 % (×2.37 → ×2.41)]\; steady by \~350; 26 s/iteration on the desktop until the solid h solver got relTol 0.01 (8 s/iteration, same solution)], [mesh is not the cause → the gap is in the undocumented geometry (porosity definition/grading) or their pressure evaluation; next step would be to ask the authors],
    [T7], [11-19], [two cases per machine], [use the idle hyperthreads], [0.70 (jinjuserver) / 0.83 (desktop) of one-case throughput], [CFD is memory-bandwidth bound; one case per machine],
    [T8], [11-19], [stopping rule 1,500 iterations (SST, Kemerli)], [save machine time], [all monitored quantities steady by 250--350; You RAS cases (pseudo-steady: heater T ±0.3 K, Δp ±20 Pa) cut further to 1,000 iterations (mean of 250--1,000 within \~0.5 % of R)], [restarted runs write `surfaceFieldValue_0.dat` next to the stale file → post-processing must merge them (`calc/phase1/inverter/cfd_you_post.py` does)],
    [T10], [11-19], [post-processing: mean of the 2nd half instead of the last sample (`calc/phase1/inverter/cfd_repro_post.py`)], [Osman SST inlet p oscillates ±7 % between samples; the last sample is a random phase], [Osman pins 9.25: Δp 0.408 → 0.390 kPa, R″ 11.19 → 11.21; gyroid values ±0.03; Moreno unchanged], [any single-sample reading of a pseudo-steady solution carries the oscillation amplitude as error; Osman (2) runs cut to 1,500 iterations],
    [T11], [11-19], [You 2024, 0.2 m/s, laminar on a finer mesh (`you_v0.2_dx06`, background 0.6 vs 0.8 mm, about 2.4× cells)], [SST = laminar at 0.2 m/s; our R falls only 8 % from 0.1→0.2 m/s vs 23 % measured: is h under-resolved?], [final (400 iterations, averaged 250--400): #strong[R\_total 76.1 (+13.5 %) vs 84.1 on 0.8 mm; Δp 456 Pa (−15 %) vs 417]\; energy +0.58 %], [laminar chosen because SST ≈ laminar and is cheaper; 2 it/min → stopped at 400; mesh accounts for about half the gap, more than the turbulence model (T4: −4.8 %); not converged],
    [obs.], [11-19], [Osman pins at 6.17/9.25/13.8 cm³/s (`osman_q617/925/1380_sst`)], [three-flow comparison], [vs measured −9.8 / −3.4 / +2.0 %], [#strong[our models respond too weakly to flow] in both Osman (pins, SST) and You (gyroid, laminar/SST): a common weakness of the set-up → key item for the CFD discussion; T4/T11 test turbulence model and mesh],
    [T12], [11-19], [Osman pins, 6.17 cm³/s, 0.067 mm cells (`osman_q617_sst_dx067`, background 0.48 M vs 0.14 M)], [largest Osman miss (−9.8 %) and the common weak flow dependence: mesh?], [#strong[R″ 12.22 → 11.25 (−8 %), Δp +9 %] (826 k vs 290 k fluid cells, steady from \~200, stopped at 600): the 0.1 mm pins mesh is #strong[not converged], and refining moves R″ further from the measurement (−9.8 → −17 %)], [the generator needs dx dividing the 0.8 mm base (0.075 rejected → 0.8/12); the gyroid-vs-pins comparison at 6.17 is now open → T15, T16],
    [obs.], [11-19], [Osman pins 9.25 cm³/s laminar (`osman_q925_lam`)], [user decision: one laminar check], [R″ 11.23 vs SST 11.21, Δp 0.403 vs 0.390 kPa], [SST ≈ laminar even at Re\_jet 4,300 (same as You at 0.2 m/s)],
    [T13], [11-19], [Osman pins 6.17 cm³/s, inlet turbulence intensity 15 % vs 5 % (`osman_q617_sst_ti15`)], [Osman\'s own SST (domain incl. jet hole + manifold) falls 24 % over the flows, ours 14 %: our inlet after the hole lacks the turbulence the hole generates], [#strong[no effect]: R″ 12.28 vs 12.22 (+0.5 %), Δp +5 % (stopped at 600, steady from \~200) → inlet turbulence decays or does not matter before the jet hits the pins; not the cause of the weak flow dependence], [generator option \[intensity\]; default output unchanged (verified)],
    [obs.], [11-19], [You 2024 SST at 0.1/0.2/0.4 m/s], [velocity trend], [R 91.6/84.0/78.8 vs 87.2/67.0/52.5 (+5/+25/+50 %); fit R = R\_c + C v^-n: R\_c 68 (ours) vs 16 (measured); split at 0.4 m/s: heater → interface 53.8, interface → fluid 24.9 °C/kW], [#strong[the miss is conduction, not turbulence]: our rig-style domain (3 mm wall, 22 mm heated face) differs from the paper\'s CFD domain (Fig. 5: no wall, q″ on the 16 mm top face)],
    [T14], [11-19], [You 2024, paper\'s Fig. 5 domain (`you_v0.2_fig5`: no wall shell, q″ on the top face shared by lattice and fluid)], [the fixed extra resistance (\~50 °C/kW) points at the heated-face / wall model], [#strong[rejected]: R\_total 174.6 °C/kW at 0.2 m/s (stopped at \~290, steady): without a wall 72 % of the heated face lies over fluid and the heat enters the boundary layer directly → the paper\'s CFD must include the conducting wall (grey block in Fig. 5 = solid channel; Fig. 4b 22 mm = 16 + 2×3 mm); the rig model is kept, the R\_c gap stays open], [generator option \[rig],
    [T15], [11-19], [gyroid in Osman\'s cell at 6.17 cm³/s, 28 cells per unit cell (`G_osman_q6.17_c28`, 1.34 M cells) vs 20], [fair comparison after T12: fine-mesh pins 11.25 \< gyroid 11.53 (standard mesh)], [#strong[R″ 11.04 (−4.2 % vs 20 cells), Δp +10 %] (stopped at 600): on fine meshes the gyroid is 1.8 % below the pins (was 5.6 %), corrected Δp about −15 % vs the measured heat sink (was −22 %)], [the gyroid is less mesh-sensitive than the pins (−4 vs −8 %); its thermal lead at 6.17 is within the mesh uncertainty → \'matches the pins at lower Δp\'],
    [T16], [11-19], [Osman pins at 13.8 cm³/s on 0.067 mm (`osman_q1380_sst_dx067`)], [the flow slope on the fine mesh], [#strong[R″ 9.35 (−11 % vs 0.1 mm)]: measured 10.33 (−9.5 %), Osman\'s CFD 9.42 (−0.8 %); fine-mesh slope 6.17→13.8: −17 % (0.1 mm: −14 %, measured/his CFD: −24 %)], [refinement lowers R″ by 8--11 % at both flows (not converged); the slope steepens only a little; on fine meshes our pins sit below the measurement but match Osman\'s own CFD at 13.8],
    [T17], [11-19], [fine-mesh set for the Osman comparison: `G_osman_q13.8_c28`, `osman_q925_sst_dx067`, `G_osman_q9.25_c28` (600 iterations each)], [T12/T15 showed the comparison shifts with mesh (pins −8 %, gyroid −4 %); the gyroid-vs-pins result must be re-stated on fine meshes at all three flows], [13.8 cm³/s: gyroid 9.44 (−7.8 % vs 20 cells) vs fine pins 9.35 → +0.9 %, corrected Δp −31 %; 9.25 fine: pins 10.15, gyroid 10.14 (0.0 %), corrected Δp −23 %; #strong[complete: gyroid vs pins −1.8 / 0.0 / +0.9 % at 6.17 / 9.25 / 13.8, Δp −15 / −23 / −31 %]], [fine meshes: gyroid = pins within ±2 % thermally, 15--31 % lower Δp],
    [T18], [11-19], [You 2024, k-ε on the 0.6 mm mesh (`you_v0.2_keps_dx06`, 400 iterations)], [T4 (k-ε) and T11 (mesh) each close part of the gap: do they add up?], [#strong[R\_total 73.3 °C/kW (+9.4 %), Δp 428 Pa (−20 %)]: roughly additive (−4.0, −8.0 → −10.8)], [best You result; desktop memory \~5.3 of 11 GB; the next mesh step would not fit],
    [T19], [11-19], [our design F-2 on 36 cells per unit cell (`F2_c36`, 1.34 M cells vs 0.74 M at 28; 800 iterations)], [every validation trial showed the mesh matters most (8--11 %); F-2 had only the 20→28 check (h\_b −2.4 %)], [#strong[h\_b 21,288 vs 17,661 W/m²K at 28 cells (+20.5 %)]\; Q 30.3 vs 25.4 W, level by 800 (+0.15 % per 60 it); T\_j by ratio 133.7 vs 140.2 °C], [non-monotonic (20→28: −2.4 %, 28→36: +20.5 %) and worse mesh quality (non-ortho 62°, skew 3.8 vs 45°, 2.2) → suspected artefact of the fixed-T root BC: heat enters only through the snapped root contact spots (c36 contact area 1.87e-5 m² = 49.9 % of the base; the c28 mesh was not kept, so not compared) → T20],
    [T20], [11-20], [F-2 lattice and flow on a 0.8 mm Cu base with uniform flux (`F2f_c28`, `F2f_c36`\; preset F2f, 800 iterations)], [mesh convergence of the design without the root-contact sensitivity of the fixed-T BC], [#strong[R″ 54.74 → 51.66 mm²K/W (−5.6 %), Δp 3.38 → 3.49 kPa (+3.3 %)]\; c28 steady from \~200 (±0.05 K), c36 stopped at 500], [the F2\_c36 +20 % was mostly the fixed-T root BC; design mesh error \~5 %, conservative],
    [T21], [11-20], [Sung & Mudawar 2008 reproduction (user 11-20): pins/jets (2) `sung_q{50,91}_re*` and gyroid (3) `G_sung{0,20}_q*` at the six Fig. 9 points (50 W/cm² at 0 °C: Re\_jet 900/2320/3610; 91 W/cm² at −20 °C: 890/1980/3050)], [show the gyroid against a hybrid jet/micro-channel design], [#strong[done → R9] (final set k-ε, 500 iterations; steady from \~150)], [new generator `tools/phase1/inverter/cfd_case_sung.py` (one graded hex block; quarter unit cell); assumptions: square jets of equal area; q on the unit-cell bottom = q″\_eff × 200/183; HFE-7100 rho/mu anchored to the 3M datasheet at 25 °C with INCOMP::HFE2 temperature trends (INCOMP::HFE has k 0.97, wrong; HFE2\'s own rho/mu are 2 %/35 % off the datasheet); T\_th by 1-D conduction 5.08 mm above the heater for both (2) and (3); gyroid one cell wide at the same flow per unit width (presets G\_sung0/G\_sung20)],
    [T22], [11-20], [Lee & Kim 2024 at microscale (user 11-20, 1 mm rule set aside): their pins (2) `leekim_pins_q{50,150,300}` and a microscale gyroid (3) `leekim_gyroid_q*` (a 90 µm, uniform φ 0.75) in the same manifold unit cell], [validate the gyroid at microscale against measured data (R″\_th,eff 0.120 / 0.0625 / 0.044 K cm²/W at 50 / 150 / 300 mL/min, 400 W/cm²)], [#strong[results (R8)]: pins vs measured +35/+19/+1 % at 50/150/300 mL/min; gyroid vs pins −22/−19/−10 % at equal flow, ≈ equal (±5 %) at equal pumping power, Δp ×1.9; our Δp 2.5--4.5× theirs. #strong[First pins run invalid]: R″\_eff 0.299 vs 0.0625 K cm²/W (×4.8); the solid--fluid interface was only the footprint (2.28e-8 vs \~5.2e-8 m²) → topoSet found 0 cells in the `lattice` zone: the pins STL had inward normals, so snappy made no pins. Fixed (signed-volume orientation, vertex weld, zero nudge, as cfd\_case\_F; and the STL header must not start with \"solid\", or OpenFOAM reads it as ASCII and crashes); pins zone 19,435 cells; re-queued. The gyroid STL happened to be outward (zone 49,261 cells), so `leekim_gyroid_q150` stayed valid], [lesson: check the solid cellZone size (topoSet log) and the interface area before trusting a snapped solid; new generator `tools/phase1/inverter/cfd_case_leekim.py`: half manifold period (x 0--500 µm), solid from a voxel level set → marching cubes → snappy cellZone; gyroid keeps the manifold flow (fin replacement), because parallel flow along 5 mm at 75 µm height is not a meaningful design; glass manifold adiabatic; water 23 °C laminar; Si k 148; meshes checked (gyroid: 66 illegal faces after snapping, checkMesh OK)],
    [T23], [11-20], [Sung jets on a wall-refined mesh (`sungf_*`: channel floor 0.25 mm layer of 25 cells, first cell \~3.5 µm; Cu graded to meet it; side walls refined; 0.89 M cells)], [the first jets run (`sung_q50_re2320`, uniform 43 µm cells at the floor) read ΔT\_th 39.3 vs 20.5 K measured (×1.9, steady by \~100): the impingement boundary layer (\~d/√Re ≈ 10 µm) was under-resolved; mass flow exactly as intended], [#strong[ΔT\_th 31.4 K (+53 %; coarse +92 %)], Δp 3.92 kPa, steady by \~150], [lesson: for impinging jets, grade the mesh to the target wall, not just the jet holes],
    [T24], [11-20], [Sung jets with the paper\'s standard k-ε + wall functions on the refined mesh (`sungf_q50_re2320_keps`)], [the refined SST run (early, it 150) still reads ΔT\_th 31.7 vs 20.5 K (+55 %; coarse +92 %); the paper\'s own k-ε CFD matched its tests; our SST behaves laminar in every case so far], [#strong[ΔT\_th 21.5 K vs 20.5 K measured (+4.8 %)]\; k-ε at 91 W/cm², −20 °C, Re 1980: 37.4 vs 42.0 K (−11 %), Δp 5.69 kPa; 50 W/cm², Re 900: 33.0 vs 40.0 K (−17.5 %; SST +22 %) → k-ε now over-predicts the cooling at low Re (stagnation-point excess), the truth lies between SST and k-ε there; 91 W/cm², Re 890: 52.9 vs 77.0 K (−31 %), Δp 2.03 kPa (k-ε error trend with Re: −31/−17.5 at Re ≈ 900, −11/+5 at 2000--2300); 91 W/cm², Re 3050: 32.5 vs 33.0 K (−1.6 %), Δp 10.0 kPa; Δp 3.86 kPa (SST 3.92). k-ε closes the gap SST left (+53 %); with the mesh step (T23) the error went 92 → 53 → 5 %], [generator option \[keps\]; SST output unchanged (verified). Caveat: standard k-ε is known to over-predict stagnation-point heat transfer, so part of the match may be compensating error; but it is the paper\'s own model, so (2) now reproduces (1). Decision: remaining jets cases run with k-ε (`sungf_*_keps`); the SST q91 cases were dropped (SST at Re 900 / 3610 kept as model-trend points; SST Re 900: ΔT\_th 48.9 vs 40.0 K, +22 %, Δp 1.14 kPa; SST Re 3610: 25.8 vs 16.0 K, +61 %, Δp 7.05 kPa → SST error grows with Re\_jet, 22 → 53 → 61 %: SST again under-predicts the flow dependence)],
    [T25], [11-20], [Gyroid in the Sung envelope with the same k-ε (`G_sung0k_q2320`\; preset G\_sung0k, new `turb` key in `tools/phase1/inverter/cfd_case_F.py`: kEpsilon, wall functions, 5 % inlet intensity, length 0.07 × 0.4 a)], [the comparison (3)×(1)/(2) needs the same turbulence model for (2) and (3); passage Re in the lattice ≈ 2,800 at Re\_jet 2320, outside the laminar range; laminar gyroid read 53.5 K], [#strong[ΔT\_th 40.8 K vs laminar 53.5 K (−24 %); vs k-ε jets 21.5 K: +90 %, corrected (×20.5/21.5) 39.0 K; Δp 14.9 kPa (3.9× jets)]. Same-model verdict as before: the gyroid loses clearly to the hybrid jets in Sung\'s envelope. 91 W/cm², −20 °C, Re 1980 (`G_sung20k_q1980`): 76.1 K, +104 % vs k-ε jets (37.4 K), corrected 85.4 K vs measured jets 42.0 K, Δp 20.2 kPa (3.5×); 50 W/cm², Re 900 (`G_sung0k_q900`): 56.0 K, +70 % vs k-ε jets (33.0 K), corrected 67.9 K vs measured 40.0 K, Δp 2.78 kPa (2.5×); 91 W/cm², Re 890 (`G_sung20k_q890`): 94.2 K, +78 % vs k-ε jets (52.9 K), corrected 137 K vs measured 77 K (the low-Re correction ×1.46 is large because k-ε jets are −31 % there), Δp 4.94 kPa (2.4×); 91 W/cm², Re 3050 (`G_sung20k_q3050`): 48.8 K, +50 % vs k-ε jets (32.5 K), corrected 49.6 K vs measured 33 K, Δp 44.7 kPa (4.5×)], [the gyroid is sensitive to the turbulence model (unlike Osman\'s, where laminar = SST); decision: remaining gyroid cases run with k-ε (`G_sung0k_q{900,3610}`, `G_sung20k_q{1980,890,3050}`), laminar ones dropped; queue paired jets/gyroid per point],
    [T26], [11-20], [Osman with k-ε at 9.25 cm³/s: pins on the fine mesh (`osman_q925_keps_dx067`, 800 it.) and the gyroid (`G_osmank_q9.25_c28`, preset G\_osmank, 600 it.)], [k-ε fixed the Sung jets (T24) and the gyroid there is model-sensitive (T25); in Osman our SST/laminar fine-mesh R″ is −17/−12.5/−9.5 % vs measured at 6.17/9.25/13.8 cm³/s, with too weak a flow dependence; also the earlier gyroid-vs-pins pairing was laminar gyroid vs SST pins], [#strong[gyroid: R″ 9.67 vs laminar 10.14 mm²K/W (−4.6 %), Δp 1.98 vs 2.07 kPa]\; pins: 9.51 vs SST 10.15 (−6.3 %), Δp 0.407 vs 0.422 kPa, so gyroid/pins +1.7 % (was −0.1 %): the R4 verdict is model-independent; measured pins 11.60 → k-ε moves (2) further from (1) (−18 %)], [generator option keps in `tools/phase1/inverter/cfd_case_osman.py` (SST output unchanged, diffed); expectation: k-ε lowers R″ further at the mid flow (more stagnation heat transfer), so the test is whether the gyroid/pins ratio holds under one model],
    [T27], [11-20], [Sung jets with 1 mm holes (`sungd1_q50_re{900,2320,3610,9000}_keps`, `_lam` at 900/2320; generator arg d\_jet\_mm), same 14 jets and 1.43 mm pitch, same flows as the paper\'s points (Re\_jet = flow label), 50 W/cm², 0 °C], [user 11-20: is the DOE 1 mm rule still valid, and how does Sung\'s design do when it obeys it? Rule re-checked: max particle size 1 mm for liquid cooling in both the 2017 EETT (App. A) and the 2024 EDTT roadmaps → still valid; by D9 it binds the flow-critical passages: Sung\'s channels (1.0 mm) pass, the 0.39 mm jet holes do not], [#strong[2320 flow: ΔT\_th 32.4 K (+51 % vs 0.39 mm jets 21.5 K), Δp 1.08 kPa (−72 %); vs gyroid 40.8 K / 14.9 kPa at the same flow: −21 % ΔT\_th at 1/14 the Δp; equal pumping power: gyroid +73 %] → the jets keep their lead when they obey the rule, losing about a third of their thermal margin. 900 flow: 55.5 K (+68 % vs 0.39 mm), Δp 0.19 kPa; vs gyroid 56.0 K: equal at equal flow, at 7 % of its Δp; equal pumping power: gyroid +40 %. 3610 flow: 25.3 K (+36 % vs 0.39 mm), Δp 2.49 kPa; vs gyroid 24.8 K: +2 % at equal flow, at 7 % of its Δp; equal pumping power: gyroid +90 %. Summary: at equal flow the 1 mm jets match the gyroid at the lowest and highest flow and beat it by 21 % in between, always at \~7 % of its Δp → at equal pumping power the gyroid is 40--90 % hotter], [at equal flow the 1 mm jets are 6.6× slower (U 0.45 vs 2.95 m/s at the 2320 point, Re\_d 905); Re\_d 351--3510 → laminar runs added at the two lowest flows (k-ε was −17.5/−31 % at Re ≈ 900); the 9000 point (Re\_d 3510) extends the Δp range for an equal-pumping-power comparison with the gyroid; d0 output of the generator unchanged (diffed)],
    [T27b], [11-20], [1 mm holes, 8 jets at 2.5 mm pitch (`sungd1n8_q50_re{2320,3610,9000}_keps`\; generator arg n\_jets), same flows], [T27 keeps 14 jets, so at equal flow its 1 mm jets are slow; a designer would use fewer, faster jets. 7 jets suggested; 8 used because the quarter cell needs an even count for the x = 0 symmetry plane. Jets 1.75× faster than T27 (0.78 m/s at the 2320 flow)], [#strong[queued] (user 11-20)], [generator default (14 jets, 1.43 mm) unchanged (diffed; pitch L/N only when N ≠ 14)],
    [O1], [11-20], [#strong[Gyroid optimisation, step 1 (user: top priority): flow feed in our module envelope.] `tools/phase1/inverter/cfd_case_module.py <par/jet/jetc> <L/min>`: F-2 gyroid (a 2.5 mm, φ 0.5→0.8, 4 mm tall) on the 3 mm Cu spreader of design A + E, six 5 × 5 mm dies at 113 W, AC-110 65 °C, laminar; feeds: par (end inlet, today\'s F-2, half module), jet (1 mm slots over the dies, E3 layout, quarter module), jetc (jet + lattice cleared under the slot down to z = 1 mm); flows 1.67 / 3.33 / 6.67 L/min per module → equal-flow and equal-Δp comparison (`calc/phase1/inverter/cfd_module_post.py` → `results/phase1/inverter/cfd_module.json`)], [our results say the gyroid loses whenever coolant runs a long way along the base (Sung R9, Moreno R3) and is competitive when fed from above (Osman R4, Lee & Kim R8) → flow path first, lattice later (O2 grading / sheet gyroid, O3 stretched cells / two layers)], [#strong[3.33 L/min: jet 154.7 °C (ΔT 89.7 K, R″ 19.8 mm²K/W, Δp 2.19 kPa); jetc 156.4 °C (+1.7 K) at Δp 0.91 kPa (−58 %)] → the lattice under the slot costs pressure for little cooling. 6.67 L/min: jet 143.4 °C (ΔT 78.4 K, R″ 17.3) at Δp 8.07 kPa. par 3.33 L/min (final, 350 it): 147.3 °C (ΔT 82.3 K, R″ 18.2) at 5.65 kPa; jet interpolated to 5.65 kPa ≈ 81.3 K vs par 82.3 K → slot feeding alone barely changes the F-2 gyroid at equal Δp (it trades flow for pressure). jetc 6.67 L/min (final): 144.3 °C (ΔT 79.3 K, R″ 17.6) at 3.24 kPa; equal-Δp curves: at 1 / 3 / 10 kPa jetc 90.4 / 80.0 / 70.0 K vs par 95.8 / 87.0 / 78.3 K (par 6.67 L/min final: 139.5 °C at 17.45 kPa, above the DOE 13.8 kPa) and jet 97.2 / 86.8 / 76.7 K → #strong[at equal Δp jetc is ≈ 7.5 K (9 %) below par (≈ 74.8 vs 82.3 K at 5.65 kPa) and ≈ 6.5 K below jet: step-1 winner (confirmed) = slot feed with the lattice cleared under the slot]; 1.67 L/min points and par 6.67 running], [mesh test `mod_jet_q3.33`: 807 k fluid + 876 k solid cells, heater/inlet/outlet patches correct, 3 skewed faces (as other snapped meshes); serial snappy took 21 min next to a running case; solid h relTol 0.01 from the start],
    [O2a], [11-20], [Step 2a on the jetc base: open lattice away from the dies (`phi_off=0.8,0.9` at 3.33 and 6.67 L/min; `phi_off=0.9,0.95` at 6.67), die + 1 mm keeps the F-2 grading 0.5 → 0.8, 1 mm blend; option `phi_off` in `tools/phase1/inverter/cfd_case_module.py`], [figures of O1: the lattice beyond the dies carries little flow and little heat but costs Δp; an open lattice there should let the coolant leave cheaply while the dense lattice over the dies does the work; denser than φ 0.5 is not allowed (1 mm passage limit)], [#strong[done (3.33 L/min `mod_jetc_q3.33_phi_off0.8-0.9`)]: `T_Cu,max` 165.6 °C at 0.62 kPa, worse than `jetc` at equal Δp (coolant bypasses the dies) → #strong[rejected]], [lattice porosity 0.64 → 0.77 (0.8–0.9 off-die)],
    [O1b], [11-20], [Decisive comparison in our module: Sung-type hybrid with the DOE 1 mm rule (`mod_sung_q{3.33,6.67,1.67}`: the same 1 mm slots over the dies feeding straight Cu fins along x, 1 mm channels at 1.83 mm pitch, 4 mm tall, no lattice) vs the jet-fed gyroid jetc, identical dies, Cu, AC-110, mesh rules and Δp definition], [user 11-20: decide the iteration on CFD only (the A + E row rests on correlations with too large an error bound); across all like-for-like CFD the best 1 mm-compliant design so far is Sung's jets into channels (T27: gyroid +40–90 % at equal pumping power, in Sung's envelope), never run in our conditions], [#strong[3.33 L/min (1-jet): 228.8 °C (ΔT 164 K) at 6.21 kPa; 6.67: 193.8 °C at 24.5 kPa → far behind the gyroid (jetc 156 / 144 °C at 0.9 / 3.2 kPa)]: in AC-110 at DOE flows the slot jets enter only the channels under the slots, then run 7 mm laminar along a 1 × 4 mm channel (Re ≈ 440); Sung's advantage needs low-viscosity HFE and high jet Re (consistent with Phase 1 D21: straight 1 mm channels h_b 7,350 vs A's pins 18,430)], [mesh test: snappy's zone walk from one seed point left every channel but one in the solid zone (fins are full height, channels are disconnected) → fluid defined by channel boxes for this feed: 727 k fluid / 936 k solid cells, checkMesh OK],
    [O1c], [11-20 / 21], [Finalist module sweeps (`1.67 / 3.33 / 6.67 L/min`): `mod_jetc_q*`, `mod_pins_q*` (A + E pins in the same module model), `mod_sung_q*_jets3` (Sung's jet rows: three 1 × 1 mm jets per channel per die, correcting the 1-jet `mod_sung_q*`), and `mod_jetc_q{3.33,6.67}_jets3` (3-jet gyroid variant)], [place all three finalists in the identical module CFD (`results/phase1/inverter/cfd_module.json`, `results/phase1/inverter/cfd_finalists.json`) and test whether Sung's 3-jet row or multi-jet gyroid improves cooling], [#strong[3.33 L/min `T_j` / Δp]: `jetc` 160.0 °C / 0.91 kPa, `A + E` 162.7 °C / 1.35 kPa, `Sung-type` (3-jet) 234.9 °C / 6.55 kPa (infeasible at all flows: 209–289 °C); 3-jet `jetc` 169.0 °C / 0.98 kPa → rejected], [3-jet Sung changed `T_j` by +2.5 K vs 1-jet: AC-110 viscosity (Re_jet ≈ 250) and 4–6 mm closed channel length cause the failure, not the slot layout],
    [O1d], [11-21], [Mesh refinement check (`c24`, 24 cells per 2.5 mm = 104 µm background) on all 8 finalist points (`mod_{jetc,pins}_q{1.67,3.33,6.67}_c24`, `mod_sung_q{3.33,6.67}_c24_jets3`)], [`c16` stack plots showed the wall thermal layer resolved by ~1 cell], [#strong[done → R10]: all move 2–13 % of ΔT cooler; `jetc` lead over `A + E` grows (4.4 K at 3.33 L/min, 38 % lower Δp; 9.9 K at 3 kPa); Sung stays infeasible (225.6 / 190.3 °C)], [`mod_sung_q6.67_c24_jets3` restarted from it 250 after desktop reboot (smooth join 186.5 → 186.7 °C at it 500)],
    [O1e], [11-26], [Temperature-dependent AC-110 viscosity at the design point (`mod_{pins,jetc}_q3.33_viscvar`, `c16`; D61 pilot pair, the other 15 `_viscvar` cases removed from the pool by the user)], [constant μ at 65 °C overstates μ about 3× at the hot wall; check that this cannot change the ranking], [#strong[done → R11]: `jetc` 151.2 °C / 0.80 kPa (−5.2 K, −12 %), `A + E` 157.4 °C / 0.99 kPa (−1.6 K, −27 %); `jetc` lead at equal flow 2.7 → 6.3 K], [run one after the other on jinjuserver (desktop offline), 115 + 37 min],
    [O3], [12-03], [`jetc` at the loop operating points (examiner M8): `mod_jetc_q3.33_c24_qdie47.32_tin37.6_viscvar` (100 kW / 40 °C) and `mod_jetc_q3.33_qdie88.81_tin32.7_viscvar` (150 kW, `c16`); generator options `tin=`, `qdie=`; ρ, c#sub[p], k at T#sub[in], μ(T)], [the loop's $T_j$ law is anchored at 113 W / 65 °C and used at 41 % of the heat and 27 K colder inlet; its error was unknown], [#strong[done → R12]: law 1.7 K optimistic at 100 kW (T#sub[j] 75.4 vs 73.7 °C), ≈ 1 K at 150 kW on `c24` basis; kept], [run one after the other on jinjuserver (desktop offline), 86 + 30 min; 150 kW on `c16` to keep it cheap, compared via the 65 °C mesh ratio],
  )]
  , kind: table
  )

Other difficulties met along the way:

- `G_osman_q9.25` ran on the desktop before the shared queue existed and its results were never copied back (found
  and fetched 11-19). Lesson: every remote run copies back `postProcessing/`, `log.*`, `case_meta.json`.
- Osman measured Δp includes the jet-hole entry and slot exit, outside our domain: comparison depends on an assumed
  loss coefficient (K = 0.5).
- Kemerli give only pumping power, not Δp: any Δp comparison needs an assumption about their flow.

= Paper cross-check sheet (merged from `crosscheck.tex`, 11-20)
<paper-cross-check-sheet-merged-from-crosschecktex-11-20>
Published inverter/chip coolers screened for a like-for-like gyroid run (report §3.4). Figures are cropped from
`refs/*.pdf` by `tools/crop_paper_figs.py` → `report/phase1/inverter/figs/crosscheck/` (third-party figures, internal review only; reuse in the
report needs a credit line and, unless open access, permission).

#strong[Can each case be reproduced?] ○ given / usable · △ partly given or assumed · ✗ missing / not usable.
Last column: the final CFD decision.

#figure(
  align(center)[#table(
    columns: 9,
    align: (auto,center,center,center,center,center,center,center,center,),
    table.header([Case], [Unit-cell data], [Scale (DOE 1 mm rule)], [Fluid properties], [Heat flux & area], [Flow], [Measured R″ / h], [Δp], [#strong[CFD run]],),
    table.hline(),
    [Kemerli 2025], [○], [○ mm], [○], [○], [○], [○ (their CFD)], [△ pumping power only], [#strong[○] validation (R2)],
    [Osman 2024], [○], [○ mm], [○], [○], [○], [○], [○], [#strong[○] (R4)],
    [Moreno 2022 TPEL], [○], [○ mm], [○], [○], [○], [○], [△ whole system], [#strong[○] (R3)],
    [You 2024], [○], [○ mm], [○], [○], [○], [○], [○], [#strong[○] validation (R5)],
    [Sung & Mudawar 2008], [○], [○ mm], [○], [○], [△ as Re], [○], [△ to check], [#strong[○] (queued 11-20)],
    [Lee & Kim 2024], [○], [✗ micro (50--75 µm)], [○], [○ (5 × 5 mm)], [○], [○], [○], [#strong[○] microscale check (user 11-20, 1 mm rule set aside)],
    [Jung 2019], [△ 3-D manifold], [✗ micro (75--150 µm)], [○], [○], [○], [○], [○], [#strong[✗]],
    [Waye 2014], [✗ no unit cell], [○ mm], [○], [✗ no per-device flux], [○], [✗ only ΔT reductions], [△], [#strong[✗]],
  )]
  , kind: table
  )

Why the ✗ cases were not reproduced:

- #strong[Lee & Kim 2024, Jung 2019]: data mostly complete, but microscale structures (50--150 µm). A gyroid at that scale
  breaks the 1 mm particle rule and needs a µm-scale mesh, so they serve only as physics comparisons, not as design
  references.
- #strong[Waye 2014]: no per-device heat flux, no unit cell; results are only temperature reductions against a baseline
  (user decision 11-19).
- Sung & Mudawar 2008 was reproducible but first skipped (HFE-7100 at 0 to −20 °C is far from our AC-110/WEG
  conditions); user decision 11-20: run it, to show the gyroid against a hybrid jet/micro-channel design.

+ #strong[Kemerli et al. 2025], gyroid lattice in AC-110: 70 °C, 50 W/cm², Cu gyroid 10 × 10 × 4 mm, porosity 0.5 → 0.8,
  0.4 mm Cu spreader; wide slot / narrow slot / parallel flow. ASME J. Heat Mass Transfer 147:111501, Figs. 3, 4, 7, 8:

+ #strong[Lee & Kim 2024], manifold microchannel with micro pin-fins: Si pins d 50 µm, H 75 µm, porosity 0.75; 50--300 mL/min
  (0.28--33 mW); q″\_eff 400--1,200 W/cm². IJHMT 224:125336, Figs. 1, 9, 10:

+ #strong[Osman et al. 2024], jets on an embedded pin-fin heat sink: 50/50 WEG, 65 °C, unit-cell flows 6.12/9.18/13.76 g/s,
  module 2.2/3.33/5 L/min. JEP 146(2):021007, Figs. 1, 17, 18, 22:

+ #strong[Moreno et al. 2022], slot jets on a finned Cu spreader, ceramic-free: fluids A Alpha 6, B AC-100, C ATF;
  1--4.1 L/min; 30/70 °C; 5 × 5 mm devices on 10 × 10 mm Cu. IEEE TPEL 37(10):12474--12485, Figs. 4, 15, 16:

+ #strong[Sung & Mudawar 2008], hybrid micro-channel / micro-jet (HFE-7100): L 20 mm, W 1.83 mm, W\_ch 1 mm, H\_ch 3 mm,
  d\_jet 0.39 mm; 50--91 W/cm². IJHMT 51:4342--4352, Figs. 4, 9:

+ #strong[Waye et al. 2014], jets on microfinned surfaces, full inverter: 40--100 kW, 70 °C WEG, 2--8 L/min; only ΔT
  reductions. NREL/CP-5400-61060, Figs. 1, 13:

+ #strong[Jung et al. 2019], embedded Si microchannels with a 3-D manifold: 75 × 150 µm channels, 5 × 5 mm, 0.03--0.1 L/min,
  60--250 W/cm², Δp ≤ 2.36 kPa. IJHMT 130:1108--1119, Figs. 1, 6, 7:

= Inverter layout views (geometry reference)
<app-inv-views>
For readers new to the design: where the coolant enters and leaves, and how the module sits in the inverter.
- @fig-jetc-views follows the three views of Osman et al. 2024 (JEP 146, 021007), Fig. 2: isometric view of the
  manifold, top view, section through the fluid bath. The module (Cu 30 × 34 × 3 mm, six 5 × 5 mm dies, F-2 gyroid 4 mm,
  1 mm slots, outlet strips) is the CFD geometry of `tools/phase1/inverter/cfd_case_module.py` (`jetc`); section (c) is
  the same gyroid level set at y = 17 mm.
- Manifold body, headers, risers and module pitch are a concept only (not designed; Δp budget: 3.8 kPa reserve at
  10 L/min, ≤ 10.7 kPa at 20 L/min in turbo).
- @fig-pkgE-basis is the basis of our package (it replaces the Phase 1 Osman/DBC basis figure): the inverter in the
  integrated loop, the module top view, the ceramic-free Cu stack (package E) and the per-die resistance chain at the
  design point (19.36 mm²K/W → T#sub[j] 152.5 °C, fine-mesh CFD at 3.33 L/min per module, 65 °C).

#figure(image("../../../figs/phase1/inverter/fig23_jetc_views.png", width: 100%),
  caption: [Selected design `jetc` (F-2 + E) after Osman et al. 2024, Fig. 2: (a) isometric view of three modules fed in
  parallel, (b) top view of one module layer, (c) section A--A through the middle dies. `tools/phase1/inverter/make_jetc_views_fig.py`.],
) <fig-jetc-views>

#figure(image("../../../figs/phase1/inverter/fig24_pkgE_basis.png", width: 100%),
  caption: [Basis of the selected package: (a) inverter boundary in the integrated AC-110 loop and design limits, (b) module
  top view with slots and outlet strips, (c) ceramic-free Cu stack (package E) with the F-2 gyroid, (d) per-die resistance
  chain (die and sinter 1-D, rest from the module CFD `mod_jetc_q3.33_c24`). `tools/phase1/inverter/make_pkgE_basis_fig.py`.],
) <fig-pkgE-basis>

= Figure gallery: mesh, temperature and flow of every case with field data

// gallery:start

Auto-generated by `tools/phase1/inverter/make_fig_gallery.py` from `report/phase1/inverter/figs/cfd_cases/`.

== Sung & Mudawar jets as published (0.39 mm) (10 cases)

`sung_q50_re2320`

#box(image("figs/cfd_cases/sung_q50_re2320_jet_yz.png", width: 49%)) #box(image("figs/cfd_cases/sung_q50_re2320_jetrow_xz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/sung_q50_re2320_iso.png", width: 70%)]

`sungf_q50_re2320`

#box(image("figs/cfd_cases/sungf_q50_re2320_jet_yz.png", width: 49%)) #box(image("figs/cfd_cases/sungf_q50_re2320_jetrow_xz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/sungf_q50_re2320_iso.png", width: 70%)]

`sungf_q50_re2320_keps`

#box(image("figs/cfd_cases/sungf_q50_re2320_keps_jet_yz.png", width: 49%)) #box(image("figs/cfd_cases/sungf_q50_re2320_keps_jetrow_xz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/sungf_q50_re2320_keps_iso.png", width: 70%)]

`sungf_q50_re3610`



#align(center)[#image("figs/cfd_cases/sungf_q50_re3610_iso.png", width: 70%)]

`sungf_q50_re3610_keps`

#box(image("figs/cfd_cases/sungf_q50_re3610_keps_jet_yz.png", width: 49%)) #box(image("figs/cfd_cases/sungf_q50_re3610_keps_jetrow_xz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/sungf_q50_re3610_keps_iso.png", width: 70%)]

`sungf_q50_re900`

#box(image("figs/cfd_cases/sungf_q50_re900_jet_yz.png", width: 49%)) #box(image("figs/cfd_cases/sungf_q50_re900_jetrow_xz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/sungf_q50_re900_iso.png", width: 70%)]

`sungf_q50_re900_keps`

#box(image("figs/cfd_cases/sungf_q50_re900_keps_jet_yz.png", width: 49%)) #box(image("figs/cfd_cases/sungf_q50_re900_keps_jetrow_xz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/sungf_q50_re900_keps_iso.png", width: 70%)]

`sungf_q91_re1980_keps`

#box(image("figs/cfd_cases/sungf_q91_re1980_keps_jet_yz.png", width: 49%)) #box(image("figs/cfd_cases/sungf_q91_re1980_keps_jetrow_xz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/sungf_q91_re1980_keps_iso.png", width: 70%)]

`sungf_q91_re3050_keps`

#box(image("figs/cfd_cases/sungf_q91_re3050_keps_jet_yz.png", width: 49%)) #box(image("figs/cfd_cases/sungf_q91_re3050_keps_jetrow_xz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/sungf_q91_re3050_keps_iso.png", width: 70%)]

`sungf_q91_re890_keps`

#box(image("figs/cfd_cases/sungf_q91_re890_keps_jet_yz.png", width: 49%)) #box(image("figs/cfd_cases/sungf_q91_re890_keps_jetrow_xz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/sungf_q91_re890_keps_iso.png", width: 70%)]

== Sung jets with 1 mm holes (T27, T27b) (3 cases)

`sungd1_q50_re2320_keps`

#box(image("figs/cfd_cases/sungd1_q50_re2320_keps_jet_yz.png", width: 49%)) #box(image("figs/cfd_cases/sungd1_q50_re2320_keps_jetrow_xz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/sungd1_q50_re2320_keps_iso.png", width: 70%)]

`sungd1_q50_re3610_keps`



#align(center)[#image("figs/cfd_cases/sungd1_q50_re3610_keps_iso.png", width: 70%)]

`sungd1_q50_re900_keps`

#box(image("figs/cfd_cases/sungd1_q50_re900_keps_jet_yz.png", width: 49%)) #box(image("figs/cfd_cases/sungd1_q50_re900_keps_jetrow_xz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/sungd1_q50_re900_keps_iso.png", width: 70%)]

== Gyroid in Sung's envelope (7 cases)

`G_sung0_q2320`

#box(image("figs/cfd_cases/G_sung0_q2320_mid_xz.png", width: 49%)) #box(image("figs/cfd_cases/G_sung0_q2320_mid_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/G_sung0_q2320_iso.png", width: 70%)]

`G_sung0k_q2320`

#box(image("figs/cfd_cases/G_sung0k_q2320_mid_xz.png", width: 49%)) #box(image("figs/cfd_cases/G_sung0k_q2320_mid_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/G_sung0k_q2320_iso.png", width: 70%)]

`G_sung0k_q3610`

#box(image("figs/cfd_cases/G_sung0k_q3610_mid_xz.png", width: 49%)) #box(image("figs/cfd_cases/G_sung0k_q3610_mid_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/G_sung0k_q3610_iso.png", width: 70%)]

`G_sung0k_q900`

#box(image("figs/cfd_cases/G_sung0k_q900_mid_xz.png", width: 49%)) #box(image("figs/cfd_cases/G_sung0k_q900_mid_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/G_sung0k_q900_iso.png", width: 70%)]

`G_sung20k_q1980`

#box(image("figs/cfd_cases/G_sung20k_q1980_mid_xz.png", width: 49%)) #box(image("figs/cfd_cases/G_sung20k_q1980_mid_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/G_sung20k_q1980_iso.png", width: 70%)]

`G_sung20k_q3050`

#box(image("figs/cfd_cases/G_sung20k_q3050_mid_xz.png", width: 49%)) #box(image("figs/cfd_cases/G_sung20k_q3050_mid_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/G_sung20k_q3050_iso.png", width: 70%)]

`G_sung20k_q890`

#box(image("figs/cfd_cases/G_sung20k_q890_mid_xz.png", width: 49%)) #box(image("figs/cfd_cases/G_sung20k_q890_mid_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/G_sung20k_q890_iso.png", width: 70%)]

== Osman jet on elliptic pins (9 cases)

`osman_q1380_sst`

#box(image("figs/cfd_cases/osman_q1380_sst_jet_xz.png", width: 49%)) #box(image("figs/cfd_cases/osman_q1380_sst_pins_xy_z0.3.png", width: 49%))

#align(center)[#image("figs/cfd_cases/osman_q1380_sst_iso.png", width: 70%)]

`osman_q1380_sst_dx067`

#box(image("figs/cfd_cases/osman_q1380_sst_dx067_jet_xz.png", width: 49%)) #box(image("figs/cfd_cases/osman_q1380_sst_dx067_pins_xy_z0.3.png", width: 49%))

#align(center)[#image("figs/cfd_cases/osman_q1380_sst_dx067_iso.png", width: 70%)]

`osman_q617_sst`

#box(image("figs/cfd_cases/osman_q617_sst_jet_xz.png", width: 49%)) #box(image("figs/cfd_cases/osman_q617_sst_pins_xy_z0.3.png", width: 49%))

#align(center)[#image("figs/cfd_cases/osman_q617_sst_iso.png", width: 70%)]

`osman_q617_sst_dx067`

#box(image("figs/cfd_cases/osman_q617_sst_dx067_jet_xz.png", width: 49%)) #box(image("figs/cfd_cases/osman_q617_sst_dx067_pins_xy_z0.3.png", width: 49%))

#align(center)[#image("figs/cfd_cases/osman_q617_sst_dx067_iso.png", width: 70%)]

`osman_q617_sst_ti15`

#box(image("figs/cfd_cases/osman_q617_sst_ti15_jet_xz.png", width: 49%)) #box(image("figs/cfd_cases/osman_q617_sst_ti15_pins_xy_z0.3.png", width: 49%))

#align(center)[#image("figs/cfd_cases/osman_q617_sst_ti15_iso.png", width: 70%)]

`osman_q925_keps_dx067`

#box(image("figs/cfd_cases/osman_q925_keps_dx067_jet_xz.png", width: 49%)) #box(image("figs/cfd_cases/osman_q925_keps_dx067_mid_xz.png", width: 49%)) #box(image("figs/cfd_cases/osman_q925_keps_dx067_mid_yz.png", width: 49%)) #box(image("figs/cfd_cases/osman_q925_keps_dx067_pins_xy_z0.3.png", width: 49%))

#align(center)[#image("figs/cfd_cases/osman_q925_keps_dx067_iso.png", width: 70%)]

`osman_q925_lam`

#box(image("figs/cfd_cases/osman_q925_lam_jet_xz.png", width: 49%)) #box(image("figs/cfd_cases/osman_q925_lam_pins_xy_z0.3.png", width: 49%))

#align(center)[#image("figs/cfd_cases/osman_q925_lam_iso.png", width: 70%)]

`osman_q925_sst`

#box(image("figs/cfd_cases/osman_q925_sst_jet_xz.png", width: 49%)) #box(image("figs/cfd_cases/osman_q925_sst_pins_xy_z0.3.png", width: 49%))

#align(center)[#image("figs/cfd_cases/osman_q925_sst_iso.png", width: 70%)]

`osman_q925_sst_dx067`

#box(image("figs/cfd_cases/osman_q925_sst_dx067_jet_xz.png", width: 49%)) #box(image("figs/cfd_cases/osman_q925_sst_dx067_pins_xy_z0.3.png", width: 49%))

#align(center)[#image("figs/cfd_cases/osman_q925_sst_dx067_iso.png", width: 70%)]

== Gyroid in Osman's envelope (7 cases)

`G_osman_q13.8`

#box(image("figs/cfd_cases/G_osman_q13.8_mid_xz.png", width: 49%)) #box(image("figs/cfd_cases/G_osman_q13.8_mid_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/G_osman_q13.8_iso.png", width: 70%)]

`G_osman_q13.8_c28`

#box(image("figs/cfd_cases/G_osman_q13.8_c28_mid_xz.png", width: 49%)) #box(image("figs/cfd_cases/G_osman_q13.8_c28_mid_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/G_osman_q13.8_c28_iso.png", width: 70%)]

`G_osman_q6.17`

#box(image("figs/cfd_cases/G_osman_q6.17_mid_xz.png", width: 49%)) #box(image("figs/cfd_cases/G_osman_q6.17_mid_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/G_osman_q6.17_iso.png", width: 70%)]

`G_osman_q6.17_c28`

#box(image("figs/cfd_cases/G_osman_q6.17_c28_mid_xz.png", width: 49%)) #box(image("figs/cfd_cases/G_osman_q6.17_c28_mid_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/G_osman_q6.17_c28_iso.png", width: 70%)]

`G_osman_q9.25`



#align(center)[#image("figs/cfd_cases/G_osman_q9.25_iso.png", width: 70%)]

`G_osman_q9.25_c28`

#box(image("figs/cfd_cases/G_osman_q9.25_c28_mid_xz.png", width: 49%)) #box(image("figs/cfd_cases/G_osman_q9.25_c28_mid_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/G_osman_q9.25_c28_iso.png", width: 70%)]

`G_osmank_q9.25_c28`

#box(image("figs/cfd_cases/G_osmank_q9.25_c28_mid_xz.png", width: 49%)) #box(image("figs/cfd_cases/G_osmank_q9.25_c28_mid_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/G_osmank_q9.25_c28_iso.png", width: 70%)]

== Moreno slot jet on fins (7 cases)

`moreno_q1_device`

#box(image("figs/cfd_cases/moreno_q1_device_channel_xz.png", width: 49%)) #box(image("figs/cfd_cases/moreno_q1_device_fins_xy_mid.png", width: 49%))

#align(center)[#image("figs/cfd_cases/moreno_q1_device_iso.png", width: 70%)]

`moreno_q21.7_ch1`

#box(image("figs/cfd_cases/moreno_q21.7_ch1_channel_xz.png", width: 49%)) #box(image("figs/cfd_cases/moreno_q21.7_ch1_fins_xy_mid.png", width: 49%))

#align(center)[#image("figs/cfd_cases/moreno_q21.7_ch1_iso.png", width: 70%)]

`moreno_q2_ch1`

#box(image("figs/cfd_cases/moreno_q2_ch1_channel_xz.png", width: 49%)) #box(image("figs/cfd_cases/moreno_q2_ch1_fins_xy_mid.png", width: 49%))

#align(center)[#image("figs/cfd_cases/moreno_q2_ch1_iso.png", width: 70%)]

`moreno_q2_device`

#box(image("figs/cfd_cases/moreno_q2_device_channel_xz.png", width: 49%)) #box(image("figs/cfd_cases/moreno_q2_device_fins_xy_mid.png", width: 49%))

#align(center)[#image("figs/cfd_cases/moreno_q2_device_iso.png", width: 70%)]

`moreno_q4.1_ch1`

#box(image("figs/cfd_cases/moreno_q4.1_ch1_channel_xz.png", width: 49%)) #box(image("figs/cfd_cases/moreno_q4.1_ch1_fins_xy_mid.png", width: 49%))

#align(center)[#image("figs/cfd_cases/moreno_q4.1_ch1_iso.png", width: 70%)]

`moreno_q4.1_device`

#box(image("figs/cfd_cases/moreno_q4.1_device_channel_xz.png", width: 49%)) #box(image("figs/cfd_cases/moreno_q4.1_device_fins_xy_mid.png", width: 49%))

#align(center)[#image("figs/cfd_cases/moreno_q4.1_device_iso.png", width: 70%)]

`moreno_q4.1_unitcell`

#box(image("figs/cfd_cases/moreno_q4.1_unitcell_channel_xz.png", width: 49%)) #box(image("figs/cfd_cases/moreno_q4.1_unitcell_fins_xy_mid.png", width: 49%))

#align(center)[#image("figs/cfd_cases/moreno_q4.1_unitcell_iso.png", width: 70%)]

== Gyroid in Moreno's envelope (3 cases)

`G_moreno_q1`

#box(image("figs/cfd_cases/G_moreno_q1_mid_xz.png", width: 49%)) #box(image("figs/cfd_cases/G_moreno_q1_mid_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/G_moreno_q1_iso.png", width: 70%)]

`G_moreno_q2`

#box(image("figs/cfd_cases/G_moreno_q2_mid_xz.png", width: 49%)) #box(image("figs/cfd_cases/G_moreno_q2_mid_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/G_moreno_q2_iso.png", width: 70%)]

`G_moreno_q4.1`

#box(image("figs/cfd_cases/G_moreno_q4.1_mid_xz.png", width: 49%)) #box(image("figs/cfd_cases/G_moreno_q4.1_mid_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/G_moreno_q4.1_iso.png", width: 70%)]

== Lee & Kim manifold microchannel (pins / 90 µm gyroid) (6 cases)

`leekim_gyroid_q150`

#box(image("figs/cfd_cases/leekim_gyroid_q150_mid_xz.png", width: 49%)) #box(image("figs/cfd_cases/leekim_gyroid_q150_mid_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/leekim_gyroid_q150_iso.png", width: 70%)]

`leekim_gyroid_q300`

#box(image("figs/cfd_cases/leekim_gyroid_q300_mid_xz.png", width: 49%)) #box(image("figs/cfd_cases/leekim_gyroid_q300_mid_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/leekim_gyroid_q300_iso.png", width: 70%)]

`leekim_gyroid_q50`

#box(image("figs/cfd_cases/leekim_gyroid_q50_mid_xz.png", width: 49%)) #box(image("figs/cfd_cases/leekim_gyroid_q50_mid_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/leekim_gyroid_q50_iso.png", width: 70%)]

`leekim_pins_q150`

#box(image("figs/cfd_cases/leekim_pins_q150_mid_xz.png", width: 49%)) #box(image("figs/cfd_cases/leekim_pins_q150_mid_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/leekim_pins_q150_iso.png", width: 70%)]

`leekim_pins_q300`

#box(image("figs/cfd_cases/leekim_pins_q300_mid_xz.png", width: 49%)) #box(image("figs/cfd_cases/leekim_pins_q300_mid_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/leekim_pins_q300_iso.png", width: 70%)]

`leekim_pins_q50`

#box(image("figs/cfd_cases/leekim_pins_q50_mid_xz.png", width: 49%)) #box(image("figs/cfd_cases/leekim_pins_q50_mid_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/leekim_pins_q50_iso.png", width: 70%)]

== You 2024 gyroid (measured reference) (5 cases)

`you_v0.1_sst`

#box(image("figs/cfd_cases/you_v0.1_sst_mid_xz.png", width: 49%)) #box(image("figs/cfd_cases/you_v0.1_sst_mid_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/you_v0.1_sst_iso.png", width: 70%)]

`you_v0.2`

#box(image("figs/cfd_cases/you_v0.2_mid_xz.png", width: 49%)) #box(image("figs/cfd_cases/you_v0.2_mid_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/you_v0.2_iso.png", width: 70%)]

`you_v0.2_keps`

#box(image("figs/cfd_cases/you_v0.2_keps_mid_xz.png", width: 49%)) #box(image("figs/cfd_cases/you_v0.2_keps_mid_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/you_v0.2_keps_iso.png", width: 70%)]

`you_v0.2_sst`

#box(image("figs/cfd_cases/you_v0.2_sst_mid_xz.png", width: 49%)) #box(image("figs/cfd_cases/you_v0.2_sst_mid_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/you_v0.2_sst_iso.png", width: 70%)]

`you_v0.4_sst`

#box(image("figs/cfd_cases/you_v0.4_sst_mid_xz.png", width: 49%)) #box(image("figs/cfd_cases/you_v0.4_sst_mid_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/you_v0.4_sst_iso.png", width: 70%)]

== Kemerli validation gyroid (F-1) and our F-2 (6 cases)

`F1_val18_c28`

#box(image("figs/cfd_cases/F1_val18_c28_mid_xz.png", width: 49%)) #box(image("figs/cfd_cases/F1_val18_c28_mid_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/F1_val18_c28_iso.png", width: 70%)]

`F1_val18_c40`



#align(center)[#image("figs/cfd_cases/F1_val18_c40_iso.png", width: 70%)]

`F1_val18o_c28`

#box(image("figs/cfd_cases/F1_val18o_c28_mid_xz.png", width: 49%)) #box(image("figs/cfd_cases/F1_val18o_c28_mid_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/F1_val18o_c28_iso.png", width: 70%)]

`F2_c36`

#box(image("figs/cfd_cases/F2_c36_mid_xz.png", width: 49%)) #box(image("figs/cfd_cases/F2_c36_mid_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/F2_c36_iso.png", width: 70%)]

`F2f_c28`

#box(image("figs/cfd_cases/F2f_c28_mid_xz.png", width: 49%)) #box(image("figs/cfd_cases/F2f_c28_mid_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/F2f_c28_iso.png", width: 70%)]

`F2f_c36`

#box(image("figs/cfd_cases/F2f_c36_mid_xz.png", width: 49%)) #box(image("figs/cfd_cases/F2f_c36_mid_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/F2f_c36_iso.png", width: 70%)]

== Module cases: finalists (jetc gyroid, A + E pins `mod_pins`, Sung-type) and O-steps (14 cases)

`mod_jet_q3.33`

c16, 3.33 L/min: T#sub[Cu,max] 154.7 °C, T#sub[j] 158.3 °C, Δp 2.19 kPa, P#sub[hyd] 0.121 W, energy balance +1.9 %.

#box(image("figs/cfd_cases/mod_jet_q3.33_die_xz.png", width: 49%)) #box(image("figs/cfd_cases/mod_jet_q3.33_slot_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/mod_jet_q3.33_iso.png", width: 70%)]

`mod_jet_q6.67`

c16, 6.67 L/min: T#sub[Cu,max] 143.4 °C, T#sub[j] 147.0 °C, Δp 8.07 kPa, P#sub[hyd] 0.897 W, energy balance +2.0 %.

#box(image("figs/cfd_cases/mod_jet_q6.67_die_xz.png", width: 49%)) #box(image("figs/cfd_cases/mod_jet_q6.67_slot_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/mod_jet_q6.67_iso.png", width: 70%)]

`mod_jetc_q3.33`

c16, 3.33 L/min: T#sub[Cu,max] 156.4 °C, T#sub[j] 160.0 °C, Δp 0.91 kPa, P#sub[hyd] 0.051 W, energy balance +1.9 %. Stack at the hottest point (x 7.0 mm, y′ 0.1 mm): die 2.7 + sinter 0.9 + Cu 19.6 + Cu top → inlet 71.8 K (first fluid cell 81.3 °C).

#box(image("figs/cfd_cases/mod_jetc_q3.33_die_xz.png", width: 49%)) #box(image("figs/cfd_cases/mod_jetc_q3.33_slot_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/mod_jetc_q3.33_iso.png", width: 70%)]
#align(center)[#image("figs/cfd_cases/mod_jetc_q3.33_stack.png", width: 90%)]

`mod_jetc_q6.67`

c16, 6.67 L/min: T#sub[Cu,max] 144.3 °C, T#sub[j] 148.0 °C, Δp 3.24 kPa, P#sub[hyd] 0.361 W, energy balance +1.9 %.

#box(image("figs/cfd_cases/mod_jetc_q6.67_die_xz.png", width: 49%)) #box(image("figs/cfd_cases/mod_jetc_q6.67_slot_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/mod_jetc_q6.67_iso.png", width: 70%)]

`mod_par_q3.33`

c16, 3.33 L/min: T#sub[Cu,max] 147.3 °C, T#sub[j] 150.9 °C, Δp 5.65 kPa, P#sub[hyd] 0.314 W, energy balance +1.8 %.

#box(image("figs/cfd_cases/mod_par_q3.33_die_xz.png", width: 49%)) #box(image("figs/cfd_cases/mod_par_q3.33_slot_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/mod_par_q3.33_iso.png", width: 70%)]

`mod_par_q6.67`

c16, 6.67 L/min: T#sub[Cu,max] 139.5 °C, T#sub[j] 143.2 °C, Δp 17.45 kPa, P#sub[hyd] 1.940 W, energy balance +1.1 %.

#box(image("figs/cfd_cases/mod_par_q6.67_die_xz.png", width: 49%)) #box(image("figs/cfd_cases/mod_par_q6.67_slot_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/mod_par_q6.67_iso.png", width: 70%)]

`mod_pins_q1.67`

c16, 1.67 L/min: T#sub[Cu,max] 177.1 °C, T#sub[j] 180.7 °C, Δp 0.47 kPa, P#sub[hyd] 0.013 W, energy balance +1.8 %. Stack at the hottest point (x 23.2 mm, y′ 0.1 mm): die 2.7 + sinter 0.9 + Cu 18.4 + Cu top → inlet 93.7 K (first fluid cell 133.9 °C).

#box(image("figs/cfd_cases/mod_pins_q1.67_die_xz.png", width: 49%)) #box(image("figs/cfd_cases/mod_pins_q1.67_slot_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/mod_pins_q1.67_iso.png", width: 70%)]
#align(center)[#image("figs/cfd_cases/mod_pins_q1.67_stack.png", width: 90%)]

`mod_pins_q1.67_c24`

c24, 1.67 L/min: T#sub[Cu,max] 175.4 °C, T#sub[j] 179.0 °C, Δp 0.48 kPa, P#sub[hyd] 0.013 W, energy balance +1.4 %. Stack at the hottest point (x 23.3 mm, y′ 0.1 mm): die 2.7 + sinter 0.9 + Cu 18.4 + Cu top → inlet 92.0 K (first fluid cell 141.0 °C).

#box(image("figs/cfd_cases/mod_pins_q1.67_c24_die_xz.png", width: 49%)) #box(image("figs/cfd_cases/mod_pins_q1.67_c24_slot_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/mod_pins_q1.67_c24_iso.png", width: 70%)]
#align(center)[#image("figs/cfd_cases/mod_pins_q1.67_c24_stack.png", width: 90%)]

`mod_pins_q3.33`

c16, 3.33 L/min: T#sub[Cu,max] 159.1 °C, T#sub[j] 162.7 °C, Δp 1.35 kPa, P#sub[hyd] 0.075 W, energy balance +1.9 %. Stack at the hottest point (x 23.2 mm, y′ 0.1 mm): die 2.7 + sinter 0.9 + Cu 18.6 + Cu top → inlet 75.5 K (first fluid cell 84.4 °C).

#box(image("figs/cfd_cases/mod_pins_q3.33_die_xz.png", width: 49%)) #box(image("figs/cfd_cases/mod_pins_q3.33_slot_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/mod_pins_q3.33_iso.png", width: 70%)]
#align(center)[#image("figs/cfd_cases/mod_pins_q3.33_stack.png", width: 90%)]

`mod_pins_q3.33_c24`

c24, 3.33 L/min: T#sub[Cu,max] 153.2 °C, T#sub[j] 156.9 °C, Δp 1.38 kPa, P#sub[hyd] 0.077 W, energy balance +1.5 %. Stack at the hottest point (x 23.2 mm, y′ 0.1 mm): die 2.7 + sinter 0.9 + Cu 18.7 + Cu top → inlet 69.6 K (first fluid cell 94.8 °C).

#box(image("figs/cfd_cases/mod_pins_q3.33_c24_die_xz.png", width: 49%)) #box(image("figs/cfd_cases/mod_pins_q3.33_c24_slot_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/mod_pins_q3.33_c24_iso.png", width: 70%)]
#align(center)[#image("figs/cfd_cases/mod_pins_q3.33_c24_stack.png", width: 90%)]

`mod_pins_q6.67`

c16, 6.67 L/min: T#sub[Cu,max] 150.7 °C, T#sub[j] 154.3 °C, Δp 4.13 kPa, P#sub[hyd] 0.459 W, energy balance +1.9 %. Stack at the hottest point (x 23.0 mm, y′ 0.1 mm): die 2.7 + sinter 0.9 + Cu 18.8 + Cu top → inlet 66.9 K (first fluid cell 72.1 °C).

#box(image("figs/cfd_cases/mod_pins_q6.67_die_xz.png", width: 49%)) #box(image("figs/cfd_cases/mod_pins_q6.67_slot_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/mod_pins_q6.67_iso.png", width: 70%)]
#align(center)[#image("figs/cfd_cases/mod_pins_q6.67_stack.png", width: 90%)]

`mod_pins_q6.67_c24`

c24, 6.67 L/min: T#sub[Cu,max] 141.8 °C, T#sub[j] 145.5 °C, Δp 4.55 kPa, P#sub[hyd] 0.506 W, energy balance +1.9 %. Stack at the hottest point (x 23.2 mm, y′ 0.1 mm): die 2.7 + sinter 0.9 + Cu 18.8 + Cu top → inlet 58.1 K (first fluid cell 73.3 °C).

#box(image("figs/cfd_cases/mod_pins_q6.67_c24_die_xz.png", width: 49%)) #box(image("figs/cfd_cases/mod_pins_q6.67_c24_slot_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/mod_pins_q6.67_c24_iso.png", width: 70%)]
#align(center)[#image("figs/cfd_cases/mod_pins_q6.67_c24_stack.png", width: 90%)]

`mod_sung_q3.33`

c16, 3.33 L/min: T#sub[Cu,max] 228.8 °C, T#sub[j] 232.4 °C, Δp 6.21 kPa, P#sub[hyd] 0.345 W, energy balance +1.7 %.

#box(image("figs/cfd_cases/mod_sung_q3.33_die_xz.png", width: 49%)) #box(image("figs/cfd_cases/mod_sung_q3.33_slot_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/mod_sung_q3.33_iso.png", width: 70%)]

`mod_sung_q3.33_jets3`

c16, 3.33 L/min: T#sub[Cu,max] 231.3 °C, T#sub[j] 234.9 °C, Δp 6.55 kPa, P#sub[hyd] 0.364 W, energy balance +1.7 %. Stack at the hottest point (x 7.0 mm, y′ 7.6 mm): die 2.7 + sinter 0.9 + Cu 21.4 + Cu top → inlet 144.9 K (first fluid cell 68.2 °C).

#box(image("figs/cfd_cases/mod_sung_q3.33_jets3_die_xz.png", width: 49%)) #box(image("figs/cfd_cases/mod_sung_q3.33_jets3_slot_yz.png", width: 49%))

#align(center)[#image("figs/cfd_cases/mod_sung_q3.33_jets3_iso.png", width: 70%)]
#align(center)[#image("figs/cfd_cases/mod_sung_q3.33_jets3_stack.png", width: 90%)]

// gallery:end
