# In-plane flow spread in one battery gap (draft, 2026-12-14, not cross-checked)

Script `calc/phase1/battery/gap_spread_model.py` → `results/phase1/battery/gap_spread_model.json`; figure
`tools/phase1/battery/make_gap_spread_fig.py` → `gap_spread.png`.

## Question

The battery models assume that the flow from the single 1.5 × 1.5 mm slot of each gap spreads uniformly over the 429 mm
width (`03b_battery.tex`, `E_battery_design.tex`). Is that true, and what does it cost in temperature?

## Verdict

**The assumption is false.** With one slot at the centre the outlet flux is 0.47–1.73 × the mean and the hottest core at
drive is about 3–5 K above the uniform-flow value; with the slot at one end it is 15–31 K above. At 4.8 C the single slot
also jets to the top of the gap, outside what this model can predict. Three slots per gap give a nearly uniform outlet.

**Updated by the CFD check at the end (2026-12-15):** the 4.8 C centre-slot and three-slot temperatures below are
optimistic; three slots do not keep the 71.3 kW bound under 65 °C.

## Assumptions

| Item | Value | Source |
|---|---|---|
| Gap | 429 (width) × 126 mm (height) × 2 mm; 204 gaps, equal flow each | `E_battery_design.tex` |
| Slot position along the width | **not fixed** in the geometry script, JSON or report (the CFD is an end-free 2.5 mm slice) → centre and end both run | — |
| Outlet | whole top edge at uniform pressure | assumption |
| Other edges | no flux | assumption |
| Oil | AC-110 at 35 °C, constant properties; inlet 30 °C | `calc/fluids.py` |
| Pack heat / flow | drive 4.05 kW, 18 L/min; 4.8 C 33.3 kW (cell model) and 71.3 kW (bound), 120 L/min | `03b_battery.tex` |
| Film | Nu = 7.54 on D_h = 4 mm (h = 257 W/m²K) | `03b_battery.tex` |
| Cell | two half cells of 10 mm, k_∥ = 21, k_⊥ = 1.15 W/mK; 704.3 kJ/K per pack | `batt_manifold_sb2.py` |

## Method

Hele-Shaw flow (finite volumes, direct solve), then oil temperature with upwind advection. Two heat models:

- **A, uniform flux** (as posed): the cell heat goes uniformly into the local oil; steady. Face and core are then film and
  slab estimates on the local oil temperature. It ignores conduction inside the cell, so dead zones are over-predicted.
- **B, cell coupled**: oil plus the adjacent half cells with in-plane conduction (smears hot spots over a few cm). Steady,
  and transient to 600 s for fast charge. This is the better estimate.
- **B + buoyancy**: B steady with Boussinesq buoyancy in the Darcy law. At drive the buoyancy velocity (about 1.7 mm/s)
  is as large as the mean flow, so it cannot be ignored there.

Checks: mass and energy close within 0.5 %; inlet over the full width gives the 1-D result (7.60 K); the centre-slot
outlet profile matches the analytic strip solution (Σ sech images) to 1e-5. Grids 0.75 and 0.5 mm: drive max oil rise,
model A, 47.9 / 48.2 K (centre), 299.2 / 299.9 K (end); buoyant runs 1.5 and 0.75 mm: 11.25 / 11.25 K, 23.3 / 23.3 K.
The 600 s transient uses 5 s steps (step-size study not done).

## Flow

| Inlet | outlet flux / mean, min–max | area with \|u\| < 10 % of mean | share of flow per tenth of width (from one end to the middle) |
|---|---|---|---|
| centre slot | 0.47–1.73 | 0.8 % | 4.9, 6.3, 9.0, 13.2, 16.6 % |
| end slot | 0.06–3.40 | 21 % | 33, 25, 17, 10, 6, 3.7, 2.2, 1.3, 0.9, 0.7 % (all ten) |
| 3 slots, 1 × 1 mm | 0.98–1.02 | 0 | 10 % each |
| full width 1.5 mm | 1.00 | 0 | 10 % each |

With buoyancy (drive): centre 0.82–1.38, end 0.36–3.01 (upflow in the hot side pulls flow back, but not enough at the end).

## Temperatures

Drive, 4.05 kW, 18 L/min, steady. The 1-D mean rise is 7.6 K. Hottest points are the top corners farthest from the slot.

| Inlet | A: max oil rise [K] | A: max core [°C] | B: max oil rise [K] | B: max core [°C] | B + buoyancy: max core [°C] |
|---|---|---|---|---|---|
| uniform (full width) | 7.6 | 39.1 | 7.6 | 37.9 | 37.9 |
| centre | 48.2 | 79.7 | 12.9 | 42.9 | 41.3 |
| end | 299.9 | (331, not physical) | 38.5 | 68.5 | 53.4 |
| 3 slots | 14.8 | 46.3 | 7.8 | 38.0 | 38.0 |

4.8 C, 120 L/min, maximum cell core [°C] (model B; inertia of the slot jet **not** included):

| Inlet | 33.3 kW, 600 s | 71.3 kW, 600 s | 33.3 kW steady (B / with buoyancy) | 71.3 kW steady (B / with buoyancy) |
|---|---|---|---|---|
| uniform | 45.8 | 63.9 | 49.1 / 49.1 | 70.8 / 70.9 |
| centre | 51.4 | 75.9 | 62.5 / 59.2 | 99.5 / 88.5 |
| end | 56.9 | 87.6 | 149 / 93 | 284 / 139 |
| 3 slots | 46.1 | 64.4 | 49.5 / 49.5 | 71.8 / 71.5 |

The charge lasts 600 s, so the transient column is the relevant one. The uniform 71.3 kW value equals the 3-D CFD
(63.9 °C); treat that as partly chance (the CFD uses f = 0.955 and the report's own 2-D model reads 2.7 K lower).

## Inertia (limit of the model)

| | drive | 4.8 C |
|---|---|---|
| slot velocity, slot Re | 0.65 m/s, 104 | 4.4 m/s, 690 |
| gap reduced Re (mean flow) | 0.006 | 0.038 |
| radius where local inertia matters | 10 mm | 26 mm |
| jet penetration, with / without spreading (gap height 126 mm) | 32 / 46 mm | 134 / 306 mm |

- Drive: Hele-Shaw is reasonable away from the slot.
- 4.8 C: the jet reaches the top outlet. The 4.8 C single-slot rows above assume an inertia-free spread. A jet leaving
  straight through the outlet would feed the sides even less, so they are probably **optimistic**; this is not shown.
  The penetration figures are a one-line momentum estimate (wall drag, assumed spreading rate 0.1), not a solution.
- Three slots at 4.8 C still jet (98–230 mm), so their uniform result at 4.8 C is not verified either.

## Fixes

| Fix (within the 1 mm passage rule) | slot Δp at 120 L/min | effect |
|---|---|---|
| present: 1.5 × 1.5 mm | 21.2 kPa | reference |
| 3 × (1 × 1 mm) at W/6, W/2, 5W/6 | 12.4 kPa | core within 0.5 K of uniform at drive and at 600 s (model B); needs supply under three positions |
| one 429 × 1.5 mm slot | 0.001 kPa | uniform inside the gap, **but removes the restrictor**: the gap-to-gap split then fails (no-slot manifold, weakest gap 0.45 of mean) |

So the full-width slot is not a usable fix on its own. Three holes are the candidate, but their lower Δp weakens the
gap-to-gap balance and the manifold network has **not** been re-solved; the row header (20 mm square) would also have to
serve three positions along the width.

## What changes in the report (proposal, nothing edited)

1. Replace "not modelled or verified" by this result in `03b_battery.tex` (gap width) and `E_battery_design.tex` (manifold).
2. The drive core temperatures (1.5 K above the oil) and the statement that the film is minor hold only for uniform
   spread: add +3 to +5 K for a centre slot.
3. 4.8 C: the "≤ 65 °C up to about 73 kW" tolerance holds only for uniform spread. Model B gives about 54 kW for a centre
   slot and 43 kW for an end slot (linear scaling of the 600 s values; jet ignored). The 33.3 kW cell-model case stays
   below 65 °C, but with 0.6 K left to 52 °C for a centre slot and above it for an end slot.
4. Open items: fix the slot position (centre, not end); choose the multi-hole inlet and re-solve the manifold; check the
   4.8 C jet with a 3-D or depth-averaged Navier–Stokes case.
5. Side observation: `E_battery_design.tex` says the slot supplies about 24 kPa of the 24.7 kPa at 120 L/min; the slot
   law alone gives 21.2 kPa (the rest would be headers and tees). Please check that sentence.

## CFD check (2026-12-15)

3-D laminar OpenFOAM 2406 on the local server: `tools/phase1/battery/cfd_case_batt_spread.py` (cases
`cfd/battery/batt_spread_*`), `calc/phase1/battery/cfd_batt_spread_post.py` →
`results/phase1/battery/cfd_batt_spread.json`, figure `tools/phase1/battery/make_gap_spread_cfd_fig.py` →
`gap_spread_cfd.png`.

### Verdict

1. Drive: the CFD confirms the Hele-Shaw result (outlet profile RMS difference 0.02 × mean; core 43.2 vs 42.9 °C).
2. 4.8 C, centre slot: the jet goes straight out of the top and the rest of the gap recirculates. The 600 s core is
   57–59 °C at 33.3 kW and 88–93 °C at 71.3 kW (Hele-Shaw: 51.4 and 75.8).
3. 4.8 C, 3 slots: much better but not uniform; 48 °C at 33.3 kW and 68–70 °C at 71.3 kW, **above 65 °C**.

### Set-up

- One half gap (symmetry at mid-thickness), 429 × 126 × 2 mm, all walls no-slip. Each slot is a duct through the 1 mm
  plate fed from a 10 × 6 × 10 mm supply plenum; 8 mm outlet extension at p = 0. AC-110 at 32 °C, constant properties,
  no buoyancy.
- Coarse mesh 1.0 mm (0.375 mm near slots), 10 cells across the gap, 0.37–0.45 M cells. Fine 0.6 mm (0.25 mm), 14
  across, 1.4–1.6 M cells. The end slot was run on the coarse mesh only.
- `simpleFoam` converged for drive, 3 slots and end slot. It did **not** converge for the centre slot at 120 L/min, and
  its snapshot had the wrong jet. That case is from `pimpleFoam` (Co ≤ 2): coarse to 0.5 s, steady after about 0.3 s;
  fine to 0.3 s from the coarse field, with the upper part of the jet still fluctuating (a snapshot, not a time mean).
- Laminar: no turbulence model. The coarse time-accurate run settles to a steady jet (wall-drag time g²/(π²ν) is
  about 40 ms). The fine mesh has not shown this, so unsteadiness at the jet tip is open. No transition model or
  turbulence comparison was run.
- Temperature: (i) CFD scalar transport, uniform wall flux, inlet 30 °C; (ii) core estimate: CFD velocity averaged over
  the gap, made divergence-free on the 1 mm grid of `gap_spread_model.py`, then model B (cells with in-plane
  conduction, film Nu = 7.54) for 600 s. The CFD wall film is not used in (ii), so the jet region is on the
  conservative side.

### Flow (coarse / fine)

| Case | outlet flux / mean, min–max | area < 10 % of mean speed | jet speed falls to 10 % of slot speed at | slot Δp CFD vs slot law |
|---|---|---|---|---|
| centre, 18 L/min | 0.31–1.72 / 0.21–1.73 | 1.0 / 1.1 % | 26 / 26 mm | 436 / 454 vs 536 Pa |
| centre, 120 L/min | −0.05–58 / −0.52–83 | 53 / 6 % | reaches the outlet (126 mm) | 15.4 / 16.1 vs 21.2 kPa |
| 3 slots, 120 L/min | 0.50–1.24 / 0.32–1.36 | 2 / 2 % | 72 / 78 mm | 9.5 / 9.8 vs 12.4 kPa |
| end, 120 L/min | 0.00–44 (88 % of flow in the first tenth) | 72 % | 88 mm; still 1 % of slot speed at the outlet | 16.4 vs 21.2 kPa |

Hele-Shaw outlet flux: centre 0.47–1.73, 3 slots 0.98–1.02, end 0.06–3.40. The low CFD minima at drive are the cells on
the side walls. The stagnant-area fraction of the centre jet depends strongly on the mesh and is not a reliable number.

### Temperatures

Maximum cell core at 600 s [°C] (model B on the CFD flow, coarse / fine; Hele-Shaw and uniform flow for comparison):

| Case | 33.3 kW | Hele-Shaw / uniform | 71.3 kW | Hele-Shaw / uniform | 71.3 kW pack heat allowed at 65 °C |
|---|---|---|---|---|---|
| centre | 56.9 / 59.4 | 51.4 / 45.8 | 87.6 / 93.0 | 75.8 / 63.9 | about 40 kW |
| 3 slots | 47.6 / 48.5 | 46.1 / 45.8 | 67.8 / 69.6 | 64.4 / 63.9 | about 63 kW |
| end (coarse) | 57.0 | 56.9 / 45.8 | 87.8 | 87.6 / 63.9 | about 43 kW |

(Allowed heat by linear scaling of the fine or only value.) Drive steady core: 43.2 / 43.3 °C (Hele-Shaw 42.9).
The centre-slot core rose 5 K from coarse to fine mesh, so that value is not mesh-converged.

Steady face and oil temperatures with oil conduction only (CFD (i)), maximum rise over 30 °C: drive 57 / 58 K; 3 slots
91 / 93 K (33.3 kW) and 195 / 199 K (71.3 kW); centre 656 / 236 K and 1405 / 505 K; end 4176 K and 8941 K. These are
**not physical** in the recirculation zones: without conduction in the cells the heat has no way out. They only show
where the dead zones are.

### What changes against the sections above

- The "3 slots keep the core within 0.5 K of uniform" statement is wrong at 4.8 C: +2.7 K (33.3 kW) and +5.7 K
  (71.3 kW).
- Report proposal 3: about 40 kW (centre), not 54 kW. The 33.3 kW case with a centre slot is above 52 °C (57–59 °C).
- The slot law over-predicts the slot Δp by about 25 % (CFD / law = 0.73–0.85, i.e. C_d above 0.61). The "about
  24 kPa" sentence in `E_battery_design.tex` is high: CFD gives 16 kPa. A weaker restrictor also worsens the gap-to-gap
  split, which was not re-solved.
- Open: a better inlet (more slots or a diffusing foot plenum) if the 71.3 kW bound must be held; buoyancy; conjugate
  CFD with the cells; end slot on the fine mesh.

Run time: about 20 h wall clock on <host> (6 cores), of which about 4 h was lost to a logging mistake in the first
transient run.

## Inlet redesign (2026-12-15, not cross-checked)

Scripts `calc/phase1/battery/batt_manifold_holes.py` (step 1) and `batt_inlet_search.py` (step 2) →
`results/phase1/battery/batt_manifold_holes.json`, `batt_inlet_search.json`; CFD cases
`cfd/battery/batt_spread_{five,chamber,chamberoff,chamberbig}_fc_*` → `cfd_batt_spread.json`; figure
`tools/phase1/battery/make_inlet_redesign_fig.py` → `inlet_redesign.png`.

*Fig. R1.* Search results (top) and CFD of the candidates at 120 L/min (bottom).

![inlet redesign](inlet_redesign.png)

### Recommendation

**Keep the row headers. Feed each gap through one 1.5 × 1.5 mm square restrictor into a 10 × 10 mm chamber under the
gap, and from the chamber through five Ø2.0 mm holes (at W/10, 3W/10, … 9W/10).** The restrictor sits between two
exit holes (0.4 W from one end), never under one.

- It is the only candidate whose CFD core stays below 65 °C at the 71.3 kW bound (values in the CFD table).
- The restrictor is today's slot, so the gap-to-gap balance and the pack Δp stay about where they are.
- Price: manifold oil 8.06 → 16.8 L (+7.1 kg), pack about 11 mm taller, one more drilled plate and the chamber walls.

The margin to 65 °C is small: uniform flow itself gives 63.9 °C. The inlet cannot buy more than that.

### Step 1: three holes per gap in today's manifold

Monte Carlo p5 of the weakest gap's flow fraction (100 trials), hole law C_d = 0.61:

| Design | weakest gap, 18 / 120 L/min | pack Δp at 120 L/min | row / main header velocity |
|---|---|---|---|
| today, 1 × 1.5 mm | 0.922 / 0.939 | 24.7 kPa | 1.25 / 1.63 m/s |
| 3 × 1 mm, one header | 0.886 / 0.904 | 16.0 kPa | 1.25 / 1.63 |
| 3 × 1 mm, one header per hole position | 0.940 / 0.960 | 13.0 kPa | 0.42 / 0.54 |
| 3 × 1.5 mm, one header | 0.733 / 0.754 | — | 1.25 / 1.63 |
| 3 × 1.5 mm, header per position | 0.873 / 0.938 | 3.0 kPa | 0.42 / 0.54 |

More holes lower the restriction, so the gap-to-gap balance gets worse unless the headers are tripled.

**Hole-law calibration.** The gap CFD gives 0.73–0.85 × the law's slot Δp, that is C_d ≈ 0.70 instead of 0.61. At 0.70
today's design has 0.909 / 0.929 and 19.8 kPa. Screens below use C_d 0.61 for Δp (report convention) and require the
p5 of today's design by the same method (0.909 / 0.929, C_d drawn from 0.6–0.8).

### Step 2: search

297 designs: 1–5 holes, 1.0–2.0 mm, square or round, with four layouts (today's; one header per hole position; a plenum
under the plate; restrictor + chamber). Selected rows:

| Design | weakest gap p5, 18 / 120 | Δp 120, C_d 0.61 (0.70) | manifold oil | Hele-Shaw 600 s core, 71.3 / 33.3 kW |
|---|---|---|---|---|
| today | 0.910 / 0.930 | 24.7 (19.8) kPa | 8.1 L | 76.6 / 51.8 °C |
| 5 × Ø1.2, header per position | 0.925 / 0.959 | 3.9 kPa | 40.3 L | 64.3 / 46.0 |
| 3 × 1 mm, header per position | 0.935 / 0.958 | 13.0 kPa | 24.2 L | 64.8 / 46.2, fails the jet screen |
| 5 × Ø1.2, plenum 15 mm | 0.903 / 0.927, fails | 3.9 kPa | 66.9 L | 64.6 / 46.2 |
| restrictor 1.6 + chamber + 5 × Ø1.2 | 0.914 / 0.932 | 23.5 (18.9) kPa | 16.8 L | 64.6 / 46.1 |
| **restrictor 1.51 + chamber + 5 × Ø2.0** | **0.911 / 0.931** | **24.6 (19.7) kPa** | **16.8 L** | **64.6 / 46.1** |

Pareto set on (core, oil, Δp), designs that meet the balance, Δp and jet screens (`pareto` in `batt_inlet_search.json`):
5 × Ø1.2 header per position (64.3 °C, 40 L, 3.9 kPa); chamber 5 × Ø1.2, restrictor 1.6 (64.56 °C, 16.8 L, 23.5 kPa);
chamber 4 × 1.2 square (64.63 °C, 16.8 L); today (76.6 °C, 8.1 L). Ø2.0 / 1.51 is dominated by Ø1.2 / 1.6 by 0.01 K in
the Hele-Shaw metric, which cannot see jets; the CFD (below) shows the Ø1.2 jets cost 1–2 K, so Ø2.0 is recommended.

### Step 3: CFD at 120 L/min

Same set-up as the gap cases above; round exits as equal-area squares. 600 s maximum cell core [°C], coarse / fine;
"weakest gap" is the gap with 0.93 of the mean flow.

| Candidate | flow of the five exits / mean | 71.3 kW | 71.3 kW, weakest gap | 33.3 kW | Δp restrictor + exit |
|---|---|---|---|---|---|
| today (one slot) | — | 87.6 / 93.0 | — | 56.9 / 59.4 | 15.4 / 16.1 kPa |
| 5 × Ø1.2, fed equally (header per position) | equal by construction | 65.1 / 66.0 | 65.7 / 66.6 | 46.4 / 46.8 | 2.9 / 3.0 kPa |
| chamber, restrictor **under** the middle exit | 0.63, 0.63, 2.48, 0.63, 0.63 | 68.7 / — | 69.4 / — | 48.1 / — | 13.2 kPa |
| chamber, restrictor between exits, Ø1.2 | 1.00 ± 0.002 | 65.8 / 66.0 | 66.3 / 66.6 | 46.7 / 46.8 | 14.7 / 16.0 kPa |
| chamber, restrictor between exits, Ø2.0 | 0.99–1.01 | 64.1 / 64.1 | 64.7 / 64.7 | 45.9 / 45.9 | 16.0 / 17.1 kPa |

- Ø1.2 exits jet: the cells stay 1–2 K hotter than the Hele-Shaw estimate. Ø2.0 exits leave slower and match it.
- A restrictor directly under an exit sends 2.5 times the mean through that hole. Its position is a drawing dimension,
  not a detail.

### Margins and limits

- 1 mm passage rule: restrictor 1.5 mm (0.5 mm margin, as today), exits 2.0 mm (1.0 mm). The restrictor stays the
  smallest passage, so the strainer requirement does not change.
- The restrictor tolerance acts on one side length, as in the report's study. Applying it to both would lower every p5
  here, today's included.
- CFD: one gap with its own supply, so cross-flow in the row header into the restrictor is not in it. Only one
  restrictor position and one chamber section (10 × 10 mm) with a good result were run. Core temperatures come from
  model B on the CFD velocity; no buoyancy, no conjugate cells, chamber oil's heat capacity ignored.

### What it changes (proposal, nothing edited)

| Item | today → redesign |
|---|---|
| Manifold oil | 8.06 L / 6.54 kg → 16.8 L / 13.6 kg |
| Pack height | +11 mm (10 mm chamber + 1 mm plate) |
| Pack Δp at 120 L/min (C_d 0.61) | 24.7 → 24.6 kPa |
| Holes | 204 slots → 204 restrictors + 1020 exits |
| Cost, mass (not estimated) | second drilled plate and channel walls; a few kg of plate |

Report sections to revise: the battery manifold selection and footprint/volume/mass lines in `battery_notes.typ`, the
4.8 C temperature and allowed-heat statements, the "spreads uniformly" assumption, and any total-design line that uses
the 8.06 L manifold oil.

## Return side: gap-top collector (2026-12-16, D114, not cross-checked)

Script `calc/phase1/battery/batt_return_collector.py` → `results/phase1/battery/batt_return_collector.json`; Fig. 5
(`tools/phase1/battery/make_sb2_row_geometry_fig.py`) now draws the return side; final report App. E.7.4
(`app:battery-return`), `tab:bat-return`.

**Why.** Every spread model above (Hele-Shaw, 3-D CFD, the D113 search) holds the whole 2 × 429 mm gap top at one
pressure. The only return part the design defined was one 20 mm square row return header. That header runs along the
row and crosses each gap top at one point, so nothing joined the 429 mm gap top to it (found 12-16 from the user's
question on the gap exit).

**Design.** Each gap top opens into a 10 × 10 mm collector along W (the mirror of the inlet chamber). A third 1 mm plate
closes it, with openings at W/4 and 3W/4 into **two** 20 mm row return headers per row. Both headers leave at the
row's far end (Z-type) into the 35 mm main return.

**Model.** The collector pressure is laminar square-duct friction (fRe 56.91) plus the combining loss
k_c ρ(V_d² − V²)/2 with k_c = 2.0. It is coupled to the Hele-Shaw gap with five equal Ø2.0 mm exits. The outlet response
is linear, so the system is solved directly and only the combining term is iterated; plain under-relaxed iteration
diverged for two drains. Thermal: Model B, 600 s at 71.3 / 33.3 kW, plus steady drive, all 204/200-corrected. The
uniform-outlet run reproduces the D113 search core (64.555 °C raw, asserted).

| Gap top (core °C at 71.3 kW / 33.3 kW / drive) | collector Δp at 120 L/min |
|---|---|
| uniform (D113 assumption): 65.25 / 46.46 / 38.79 | 0 |
| s 10 mm, one drain at W/2: 65.64 / 46.65 / 38.92 | 11.3 Pa |
| s 15 mm, one drain at W/2: 65.33 / 46.50 / 38.82 | 2.4 Pa |
| **s 10 mm, drains at W/4 and 3W/4: 65.30 / 46.49 / 38.80** | **3.0 Pa** (gap Δp 52.5 Pa) |
| same, with the second header's p5 (0.944 / 0.916): 65.19 / 46.44 / 38.77 | 3.0 Pa |

**Network** (`batt_manifold_sb2` with the row return branch carried by two headers; same 100-trial Monte Carlo as the
D113 search, and one header reproduces the search exactly): pack Δp at 120 L/min drops from 25.2 to 24.4 kPa, back
inside the 24.7 kPa screen. MC p5 rises from 0.912 / 0.932 to 0.916 / 0.944, and f_wc from 0.908 / 0.927 to
0.915 / 0.937.

**What it changes.** The D113 thermal, balance and Δp values stay as a slightly conservative basis (net −0.06 K).
- **Oil:** +10.55 L, i.e. 8.75 L of collectors plus 1.80 L for the second row return headers (8.56 kg at 32 °C). The
  battery manifold now holds 27.36 L / 22.2 kg.
- **Circuit:** 57.8 L integrated active (58.8 L with reserve, 61.7 L with stubs). The separate baseline is 60.8 L.
- **Tank:** sizing goes to 6.7 L (6.9 L under the 9.7 % law), so the nominal tank goes from 6 L to **7 L**. The separate
  battery tank goes to 6.1 L.
- **Mass, dry / wet:** 10.0 / 57.4 kg integrated against 12.5 / 61.6 kg separate. The deltas are unchanged.
- **Cost:** AC-110 USD 620–1,850, priced sum ≈ 4,100–6,000.
- **Height:** +11 mm, so +22 mm in all with the inlet.

**Open:** 3-D CFD of the collector, plus the mass and cost of the third plate and the collectors. The Phase 2 scripts
still hold the 8.06 L headers (as for D113).

**Correction (12-16, round 13 high review):** the two row return headers must merge in a symmetric Y (equal legs) into **one** tap on the 35 mm main return. If they tap separately, W/2 apart, the main header between the taps puts 110–700 Pa between the drains at 120 L/min, against the 3 Pa collector budget. That drives cross-flow through the end-gap collectors. The plate-3 openings are 10 × 20 mm cut-outs (0.7 Pa), not holes the size of the exits (2.8 kPa). The Y legs hold ≈0.34 L, not added to the inventory. Tank: 7 L leaves almost no headspace (6.92–7.01 L under the exact density law), so 7.5–8 L for hardware.

**Correction 2 (12-16, round 14 high review):** the Y merge has its own loss. Into a 20 × 20 mm stem it takes the pack back to 25.2–25.7 kPa at 120 L/min. The stem is therefore widened to **20 × 35 mm**, giving 24.2–24.4 kPa, and drive Δp 13–19 Pa below the single slot (`y_merge` in the script). The legs must also be symmetric. A drain mismatch of 5 / 10 / 20 Pa costs 0.12–0.13 / 0.24–0.27 / 0.51–0.56 K at 71.3 kW (`drain_mismatch`), so the drains must match within about 4 Pa at 120 L/min, about 3 % of the 158 Pa leg head. This tolerance is not in the Monte Carlo, so it goes to the CFD/test item. The separate-tap figure is now 110–700 Pa.
