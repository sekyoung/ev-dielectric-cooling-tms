// Motor working notes -- the single working file of report/phase1/motor/ (user rule 11-20: one Typst file per part folder).
// Build: .venv/bin/python tools/build_notes.py report/phase1/motor/motor_notes.typ  (-> motor_notes.pdf)
#set document(title: "Motor working notes")
#set page(paper: "a4", margin: (x: 1.6cm, y: 1.8cm), numbering: "1 / 1",
  header: context { if counter(page).get().first() > 1 [#text(size: 7.5pt, fill: gray)[Motor working notes -- motor_notes]] })
#set text(size: 10.5pt, lang: "en")
#set par(justify: true, leading: 0.68em, spacing: 1.0em)
#set list(spacing: 0.75em)
#show figure: set block(spacing: 1.3em)
#show figure.caption: set text(size: 9pt)
#set heading(numbering: "1.1")
#show heading.where(level: 1, outlined: true): it => { pagebreak(weak: true); set text(size: 15pt); it; v(0.3em) }
#show heading.where(level: 2): set text(size: 12pt)
#show heading.where(level: 3): set text(size: 10.5pt)
#show heading.where(level: 4): it => block(above: 1.1em, below: 0.5em, text(size: 10.5pt, weight: "bold", fill: rgb("#1a3a5a"), it.body))
#show table: set text(size: 8.5pt)
#show table.cell: set align(left)
#show figure.where(kind: table): set block(breakable: true)
#show table.cell.where(y: 0): set text(weight: "bold")
#show table: set par(justify: false, leading: 0.4em)
#set table(inset: (x: 4pt, y: 3.5pt), stroke: 0.3pt + luma(160), fill: (_, y) => if y == 0 { luma(230) })
#show raw.where(block: false): it => text(font: "DejaVu Sans Mono", size: 0.92em, it.text.clusters().join(sym.zws))
#show link: set text(fill: rgb("#1a4f8a"))
#let note(body) = block(fill: luma(245), inset: 6pt, radius: 2pt, width: 100%, body)
#align(center)[#text(size: 17pt, weight: "bold")[Motor: cooling in the shared AC-110 loop -- working notes] \
  #text(size: 9pt, fill: gray)[`report/phase1/motor/motor_notes.typ`, built with `tools/build_notes.py`. Last change 2026-12-03 (D103: loss fit on the loss, motor heat +0.06 / +0.71 / +1.22 kW, @motor-refit-1203; 12-01: loss model, speed basis, boost-fed branch flow and 42-hole spray ring, D77--D81, @motor-revision-1201; [O20] resolved).]]
#v(0.5em)
#outline(depth: 2, indent: auto)

= Where the motor stands
<motor-status>
#note[*Current state (2026-12-03, Phase 2 design; details in `report/phase2/total_design/total_design_notes.typ`):* motor heat from the conservative HVH250-090
model (D77/D78, refitted on the loss D103): *4.38 / 9.99 / 14.58 kW* at 55 / 100 / 150 kW (150 kW outside both maps, extrapolated; 650--700 V map
requested, B20). Spray ring *42 × 1.2 mm* (D80). Motor branch *8 L/min* (HVH250 rating) fed by the boost pump P2 from the
battery outlet, ≤ 10 L/min (DOE App. B; D80/D81, [O20] resolved); motor outlet 51--91 °C (D92 radiator; 1.0 mm chiller, D98). 150 kW is a peak point at 10 L/min (the 20 L/min turbo
was dropped on 12-03, D99): limited by the HVH250's 60 s rated peak; the cooling side holds 30 min (motor outlet ≤ 96 °C).

The table and P&ID below are the prototype state (11-29).

References in this file to `total_design_deprecated`, `inverter_deprecated` or `phase2_loop.py` point to the prototype records, which are not in the shared set; tables and figures marked *prototype* keep their dated values for traceability.]

Labels [S\#] (assumption) and [O\#] (observation) come from the Phase 2 process record; all of them are listed in `report/phase1/total_design_deprecated/total_design_deprecated_notes.typ` ("Index of assumptions and observations").

This file is the motor part of the report (assembly: `report/final_report/`). So far it holds the Phase 2 decision on how
the motor is cooled in the shared AC-110 loop (spray on the end windings, not a water jacket; D53), converted from the
Phase 2 TeX record on 2026-11-20 (§3), the points from the 2026-11-20 literature that touch the motor (§2), the reference
motor choice (§4, D64) and the revision on the component model (§5: heat load, efficiency model, boost-fed branch).

#figure(
  table(columns: (1fr, 2.2fr),
    [Item], [Phase 2 value],
    [Heat to coolant], [2.75 kW at 55 kW, 5.00 kW at 100 kW, 7.50 kW at 150 kW (`calc/phase1/total_design_deprecated/phase2_loop.py`, `CASES`)],
    [Cooling], [AC-110 spray ring onto the end windings, 25 holes of 1.2 mm ([S15]); a jacket in AC-110 is laminar ($h approx 43$ W/m²K) and fails (`calc/phase1/motor/motor_jacket_check.py`)],
    [Branch], [motor → radiator branch, fraction $x$ of 10 L/min (0.15--0.59 by operating point); turbo mode (150 kW, 20 L/min): $x$ 0.21--0.29 = 4.2--5.8 L/min, outlet 93--98 °C],
    [Turbo duration], [*60 s*: HVH250 "Rated Peak Operating Time 60 sec" at peak power (150 kW is above its 115--140 kW continuous); the cooling loop alone would last ≈ 17 min at 40 °C (D74, `total_design_deprecated_notes.typ` "Allowed turbo time"). Longer needs a motor thermal model of our spray cooling at 4--6 L/min (D60)],
    [Limits], [DOE: inlet ≤ 85 °C, $Delta p$ ≤ 13.8 kPa at its own flow; ours: coolant outlet ≤ 100 °C ([S12])],
    [Open], [spray ring held ≤ 13.8 kPa by capping the split (11-29; uncapped 27 kPa at 55 kW/25 °C, 66 kPa in turbo at 25 °C); spray $h$ not validated; motor thermal model for a turbo beyond 60 s (D60)],
  ),
  caption: [Motor in the loop, *prototype* state (11-29); current values in the box above.],
)

#figure(image("../../../figs/phase2/total_design/fig27_td_loop_pid.png", width: 100%),
  caption: [Current integrated AC-110 loop after the Phase 2 calculation: P&ID at the sizing point (100 kW, 40 °C) and all cases (`tools/phase2/total_design/make_td_pid_fig.py`, `results/phase2/total_design/loop_model.json`). Replaces the prototype P&ID on 12-02.],
) <fig-pid>


= Literature added 2026-11-20: what touches the motor
<motor-lit>
None of the five reviews treats motor cooling itself; they touch the motor only as a heat source and a load.
- *Motor heat as a resource (Esen 2026).* Integrated systems that recover motor and controller heat cut cabin PTC energy
  by 36--69 % and battery PTC energy by 9--18 %, and lower the motor temperature by about 30 °C (He et al., cited by Esen);
  electric-drive heat adds 720 W of heating capacity at −10 °C (Ma et al.). In our loop the motor is the largest heat source
  (5.00 kW at 100 kW); routed to the battery instead of the radiator it is most of the 3.87--7.04 kW that could warm the pack
  at cold start (`report/phase1/battery/battery_notes.typ` §5.5, `report/phase1/total_design_deprecated/total_design_deprecated_notes.typ` §3.2).
- *Oil cooling in production.* Khalaf 2025 lists Hyundai as circulating "water, glycol and thermal oil" through the
  battery pack; this is not a verified source for motor oil cooling and is not used. Spray/oil cooling of motors is
  established practice (the 2015 BMW i3 jacket baseline in the Phase 2 record uses WEG; the spray decision rests on our own
  laminar-jacket calculation, not on the reviews).
- *Cold start.* AC-110 at −20 °C has about 170 cSt (15× its 30 °C value). The spray ring is an orifice, so its pressure drop
  is nearly independent of viscosity, but the spray pattern (break-up, film on the windings) at high viscosity is unknown.
  Open item, qualitative.

= Phase 2 motor cooling (converted from the Phase 2 TeX record, 2026-11-20)
<motor-phase2>
Converted from `report/phase2/process/q05_dp.tex` (2026-11-17; originals in git history before commit "report: split by
part"). [S\#]/[O\#] keep the old numbering; citation keys resolve in `report/phase1/total_design_deprecated/total_design_deprecated_notes.typ`.

== Motor cooling: why a spray, not a jacket (`calc/phase1/motor/motor_jacket_check.py`)
<motor-cooling-why-a-spray-not-a-jacket-calcmotor_jacket_check.py>
#heading(level: 4, numbering: none, outlined: false)[Question]
The i3 motor is cooled by water--glycol in a spiral aluminium jacket around the stator. Does the same jacket work with AC-110?

#heading(level: 4, numbering: none, outlined: false)[Model]
Channel 25 × 11.5 mm \[nrel17\] ($D_h$ = 15.8 mm); stator OD 242 mm and stack 132 mm (2017 roadmap App. C). Fully developed flow; laminar $"Nu" approx 5$ (2.2:1 duct, one wall heated) and $f "Re"$ = 69 \[shahlondon\]; turbulent Gnielinski with Petukhov $f$ \[incropera\] for $"Re" > 3 thin 000$ (between 2 300 and 3 000 the laminar value is used and Gnielinski is given as an upper bound). Heated area = the stator-side wall. #strong[\[S17\]] Jacket mean diameter 0.26 m and a 5 mm rib between turns: 4.4 turns, 3.59 m long, 0.090 m$""^2$ heated.

#figure(
  align(center)[#table(
    columns: (34.29%, 14.29%, 20.95%, 30.48%),
    align: (left,center,center,center,),
    table.header([], [WEG, 10 L/min], [AC-110, 10 L/min], [AC-110, 3.8 L/min ($x$ = 0.38)],),
    table.hline(),
    [$"Re"$], [7,976], [2,405], [914],
    [$h$ \[W/m$""^2$K\]], [1,957], [43 (upper bound 276)], [43],
    [Stator-to-coolant $Delta T$ \[K\]], [28], [1,306 (202)], [1,306],
  )]
  , caption: [i3-type jacket, motor heat 5 kW.]
  , kind: table
  )

#strong[\[O10\]] With water--glycol the jacket is turbulent and needs a 28 K stator-to-coolant difference for 5 kW. With AC-110 it is laminar or transitional; even the turbulent upper bound gives 202 K. A jacket cannot cool the motor in the oil loop. The dielectric allows what water--glycol does not: spraying the end windings directly (as in oil-cooled production motors). Its thermal resistance needs a spray model and the motor loss map (next step); until then the motor appears in the loop only as a heat load and an orifice pressure drop.

= Reference motor: oil-cooled 650--800 V COTS candidates (D64, 2026-11-29)
<motor-reference>
Merged from the 11-29 draft (`motor_selection_draft.md`) after a check against the local datasheets; corrections are
marked *corrected*. *Status: decided (D64, user 11-29); [O20] resolved 12-01 (@motor-revision-1201).*

*Drive layout (D76, [S35], user 11-30):* rear-wheel drive with this one motor on one inverter; it carries the whole
drive power (55 kW continuous, 100 kW peak, 150 kW turbo), and the loop has a single motor branch. No front motor.

Instead of designing a traction motor, the loop is sized around an existing motor that is natively oil-cooled and runs
on our 650 V bus. This replaces the 2016 BMW i3 reference (WEG jacket, 400 V, 125 kW). Two screening gates: (1) native
oil cooling, since a jacket fails in AC-110 (§3, [O10]); (2) 650--800 V bus (BYD SB 2.0 200S1P, 650 V nominal, 735 V max),
which excludes the 350--400 V WEG-jacketed motors (BMW i3, Nissan EM57, VW APP 310, first-generation Kona).

#figure(
  table(columns: (1fr, 1.4fr, 1.4fr),
    [Requirement], [Target / loop condition], [Note],
    [Power and torque], [150 kW peak (30 s) / 55 kW continuous, ≈ 300 N m], [DOE EDTT 2024 App. B],
    [DC bus], [650 V nominal (525--775 V)], [400 V motors excluded (rewinding, insulation PDIV on a 650 V SiC inverter)],
    [Cooling medium], [AC-110, direct oil / end-winding spray], [D53],
    [Efficiency], [$eta_"mot"$ ≥ 0.95 ([S3]: 2.75 / 5.00 / 7.50 kW to coolant)], [HVH250 map ≈ 0.93--0.958 (read by eye): 0.92 = reference only; 0.93--0.94 needs a second cooler at 100 kW / 40 °C ([O8])],
    [Branch flow], [1.5--5.9 L/min ($x$ × 10 L/min); turbo 4.2--5.8 L/min; 4.0 L/min at the sizing point], [set by the split valve],
    [Temperatures, Δp], [inlet ≤ 85 °C (loop 37--50 °C); outlet ≤ 100 °C ([S12]); Δp ≤ 13.8 kPa], [spray ring ≤ 13.6 kPa (split capped at the DOE limit, 11-29)],
  ),
  caption: [Motor requirements from the loop (`report/phase1/total_design_deprecated/total_design_deprecated_notes.typ`, motor section).],
)

#figure(
  table(columns: (0.9fr, 1.4fr, 1.3fr, 1.1fr),
    [Parameter], [*1. BorgWarner (Remy) HVH250-090, oil-cooled (selected)*], [2. YASA P400 R (axial flux)], [3. Hyundai/Kia E-GMP rear 168 kW],
    [Topology], [IPM, hairpin (HVH) stator; series or dual-path winding], [axial flux, yokeless segmented armature], [PMSM, hairpin],
    [Cooling], [oil-cooled; standard medium Dexron VI], [direct stator oil cooling], [direct oil spray (vehicle data)],
    [Peak], [≈ 310 N m; ≈ 150--180 kW at 600--700 V (series stator, read from the curves; *corrected*, draft 140--160 kW); rated peak time 60 s (BorgWarner) / ≥ 30 s (Remy)], [160 kW at 700 V, 370 N m], [168 kW, 350 N m],
    [Continuous], [≈ 210 N m; ≈ 115--140 kW at 600--700 V at high speed (*corrected*, draft 60--80 kW)], [up to 60 kW, 200 N m (P400X: up to 100 kW)], [56 kW (EU 30-min rating)],
    [DC bus], [up to 700 V], [700 V (peak rating)], [800 V class],
    [Peak efficiency], [95.8 % (BorgWarner test map)], [> 96 % (not in the local sheet)], [≈ 95--97 % (not sourced here)],
    [Mass], [48.3 kg housed (BorgWarner); ≈ 35 kg cartridge / ≈ 50 kg housed (Remy) (*corrected*, draft 33.5 kg)], [28.2 kg, Ø305 × 106.7 mm (P400X cartridge 24 kg, 80.4 mm)], [≈ 70--95 kg with reducer and PE (not sourced here)],
    [Oil flow / inlet], [typical 5--30 L/min (BorgWarner); *rating condition: minimum 8 L/min* (Remy, *corrected*); inlet ≤ 90 °C], [rated at 20 L/min; inlet < 50 °C continuous, 60 °C peak data], [not stated],
    [Data], [`refs/datasheets/BorgWarner_HVH250_ProductSheet.pdf`, `Remy_HVH250_090_115_Specs_2010.pdf` (Remy 2010, preliminary)], [`refs/datasheets/YASA_P400R_Datasheet_Rev14.pdf`], [vehicle-level only],
  ),
  caption: [Oil-cooled reference motor candidates.],
)

- *Why HVH250-090 first.* It meets the DOE targets with margin (peak above 150 kW at 600--700 V, continuous well above
  55 kW), runs up to 700 V, is cooled by oil as standard, has a published efficiency map (95.8 % peak, backing
  $eta_"mot"$ = 0.95 in [S3]) and the fullest public data; BorgWarner states more than 100 000 HVH motors in service.
  YASA P400 R is the power-density option (28.2 kg); E-GMP is the mass-production benchmark without standalone data.
- *Dropped from the draft:* "242 mm stator OD, same envelope as the i3": not found in either local sheet.
- *[O20] Low branch flow: resolved 12-01 by the motor-branch boost pump (D80/D81, @motor-revision-1201); original note:* The Remy sheet rates the motor at a minimum 8 L/min; the loop sends
  4.0 L/min at the sizing point (100 kW / 40 °C), 1.5 L/min at 55 kW / 40 °C and 4.2--5.2 L/min in turbo at 40 °C. Every 40 °C
  point is below the rating, which may cut spray coverage and local $h$ even though the bulk outlet stays ≤ 100 °C.

  To check: a minimum split $x_min$ in `calc/phase1/total_design_deprecated/phase2_loop.py` (conflicts with the 40 °C optimum $x$ = 0.15--0.40), a
  motor-internal recirculation, or a motor thermal model at 2.75--5.00 kW; and the spray ring redesign so Δp ≤ 13.8 kPa
  at large $x$.

= Motor revision from the component model and loop rebuild (D77--D81, 2026-12-01)
<motor-revision-1201>
*Design changes (user 12-01).*
+ *Loss model instead of $eta$ = 0.95* (`calc/phase2/component_remodel/component_models.py`, D77/D78): $P_"loss" = c_0 + k_c T^2 + k_"Fe" T omega^2$
  fitted to two colour-digitised maps (Remy HVH250-090-SOM, ≈ 400 V envelope; BorgWarner series map), ≈ 1 %-pt rms each.
  Default "conservative, not too much" = BW loss × 1.32 (geometric midpoint; Remy/BW in-map ratio 1.75). Crop of the Remy
  map: `photos/remy_hvh250_090_map.png`.
+ *Speed basis* (D79): BorgWarner eGearDrive 31-03 ratio 9.07 and a 0.355 m tyre (Ioniq 5 RWD class) → 67.8 rpm per km/h;
  55 kW at 90 km/h (6100 rpm), 100 / 150 kW at 120 km/h (8130 rpm).
+ *Branch flow ≥ 8 L/min from a boost pump* (D80/D81): a second Concentric 200 feeds battery-outlet oil into the motor
  branch (`report/phase1/pump/pump_notes.typ`, "Motor-branch boost pump"); the DOE App. B cap (10 L/min, 2 psi, 85 °C inlet) applies to the motor
  as a component. *[O20] is resolved:* the motor runs at its 8 L/min rating condition in every case.
+ *Spray ring 42 holes of 1.2 mm* (was 25, D53/[S15]) so that 10 L/min stays at 13.8 kPa; at 8 L/min it takes 8.8--8.9 kPa.

#figure(
  table(columns: (1fr, 0.8fr, 0.8fr, 0.9fr, 0.9fr, 1fr, 1fr),
    [Case], [Speed [rpm]], [$eta$ [%]], [Heat [kW] (old)], [Flow [L/min]], [Inlet → outlet [°C]], [Note],
    [55 kW], [6100], [92.1], [4.32 (2.75)], [8.0], [33--34 → 51--52], [in map],
    [100 kW], [8130], [90.7], [9.29 (5.00)], [8.0], [37.6 → 76.7], [in map],
    [150 kW / turbo], [8130], [91.1], [13.36 (7.50)], [8.0], [33--34 → 89--90], [outside both maps (extrapolated)],
    [Long turbo], [8130], [91.1], [13.36], [8.0], [42.8 → 98.7], [time-limited (60 s, D74)],
  ),
  caption: [Motor in the rebuilt loop (`results/phase2/total_design/loop_model.json`, conservative loss model, 90 °C winding/rotor reference).],
)

- The motor heat is 1.6--1.9 × the old $eta$ = 0.95 value; with the boost the outlet stays ≤ 99 °C in every case, so the
  100 °C limit ([S12]) holds without raising it.
- Fed by the boost, the motor inlet is the battery outlet (33--43 °C), well under the DOE 85 °C and the HVH250's 90 °C.
- Open: 150 kW points lie outside both efficiency maps; a -090 map at 650--700 V from BorgWarner would remove the
  extrapolation and the conservative factor. Spray $h$ and coverage at 8 L/min are still not validated.

= Loss fit on the loss (D103, 2026-12-03)
<motor-refit-1203>
*Change.* The HVH250-090 loss model is now fitted to the digitised maps on the loss itself, $P_"mech"(1\/eta - 1)$, not on
$1\/eta - 1$ (`calc/phase2/component_remodel/component_models.py`, `fit_motor`).
*Reason* (user 12-03: "tighten the motor loss scatter"). The old residual weights each point by $1\/P$; at ≥ 5000 rpm and
≥ 40 kW, where the loop runs, that fit was 0.24--0.79 kW *below* the maps. Now it is unbiased there (+0.01 / +0.05 kW) and
its rms falls 1.19 → 0.70 kW (Remy) and 1.21 → 1.08 kW (BW). Details and the options tested:
`report/phase2/component_remodel/component_remodel_notes.typ` (Refit on the loss).

#figure(
  table(columns: (1fr, 0.8fr, 1fr, 1fr, 1.2fr),
    [Case], [Speed [rpm]], [$eta$ [%]], [Heat [kW] (12-01)], [Inlet → outlet [°C]],
    [55 kW], [6100], [92.0], [4.38 (4.32)], [32.7--36.1 → 51.2--54.6],
    [100 kW], [8130], [90.0], [9.99 (9.29)], [37.6--39.7 → 79.7--81.7],
    [150 kW], [8130], [90.3], [14.58 (13.36)], [32.7--33.5 → 94.4--95.2],
  ),
  caption: [Motor in the loop after D103 (`results/phase2/total_design/loop_model.json`, default model BW × 1.344).],
)
*What it changes elsewhere.* Default factor 1.324 → 1.344 (Remy/BW ratio 1.75 → 1.81); the motor outlet stays ≤ 95 °C
(limit 100 °C, [S12]); chiller margin at the sizing point 17 → 14 %; with every model pessimistic, 150 kW no longer holds a
steady state at 25 °C (motor outlet reaches 100 °C at a 33 °C battery inlet) and is covered as a time-limited event only.
*Open / limits.* The 650--700 V map (B20, C6) is still the only way to close the 1.8 × gap between the two maps and the
150 kW extrapolation; the low-power efficiency is fitted worse than before (not used by any design case); a motor thermal
model is needed for any 150 kW event beyond the 60 s rating.
