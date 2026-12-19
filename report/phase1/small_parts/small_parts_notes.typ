// Small-parts working notes -- the single working file of report/phase1/small_parts/ (user rule 11-20: one Typst file per part folder).
// Build: .venv/bin/python tools/build_notes.py report/phase1/small_parts/small_parts_notes.typ  (-> small_parts_notes.pdf)
#set document(title: "Small-parts working notes")
#set page(paper: "a4", margin: (x: 1.6cm, y: 1.8cm), numbering: "1 / 1",
  header: context { if counter(page).get().first() > 1 [#text(size: 7.5pt, fill: gray)[Small-parts working notes -- small_parts_notes]] })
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
#align(center)[#text(size: 17pt, weight: "bold")[Small parts: valves, filters, tank, lines, couplings, sensors -- working notes] \
  #text(size: 9pt, fill: gray)[`report/phase1/small_parts/small_parts_notes.typ`, built with `tools/build_notes.py`. Created 2026-11-29 (D69; part folder since 11-29, user). Last change 2026-12-04 (P2 check and P1 isolation valve Δp in the loop, D109, @sp-d109).]]
#v(0.5em)
#outline(depth: 2, indent: auto)

= Where the small parts stand
<sp-status>
#note[*Current state (2026-12-03):* the picks below stand (D69, D70), except the fast-charge parts: with fast charge only
through the charger (D100, @sp-1203) the two V2 valves, V5 (D72) and the strainer F3 leave the design, and the tank shrinks
from 6 to 5 L (D102, @sp-1203). The boost pump added in Phase 2 brings its own
parts (last section, D80--D81). The loop, its P&ID and the current operating points are in `report/phase2/total_design/total_design_notes.typ`; loop numbers quoted
below from `phase2_loop.json` are the prototype values.

References in this file to `total_design_deprecated`, `inverter_deprecated` or `phase2_loop.py` point to the prototype records, which are not in the shared set; tables and figures marked *prototype* keep their dated values for traceability.]

This file holds the balance-of-plant parts of the integrated AC-110 loop (assembly: `report/final_report/`). The loop
itself, its operating points and the P&ID are in `report/phase1/total_design_deprecated/total_design_deprecated_notes.typ`; the radiator and chiller
in `report/phase1/cooling/cooling_notes.typ`; the pumps in `report/phase1/pump/pump_notes.typ`. The requirements come from the
consistency review of 11-29 (findings C3, C5, C7, C8; `total_design_deprecated_notes.typ`, "Consistency review"), the picks
were checked by the user on 11-29 (D69; merged from `consistency_bop_draft.md` §2 and `small_parts_selection_draft.md`).
@fig-sp-layout shows where each part sits.

#figure(image("sp1_layout.png", width: 100%),
  caption: [Where the small parts sit: integrated drive loop (black) and fast-charge loop, Track 1 (grey, used only while charging; V2 normally closed, no check valve V5 since D71).
  Schematic, not to scale; tags as in @tab-sp-picks. `tools/phase1/small_parts/make_small_parts_figs.py`.]) <fig-sp-layout>

Basis: loop numbers from `results/phase1/total_design_deprecated/phase2_loop.json` (rerun 11-29: D65--D67, motor spray capped at the DOE 13.8 kPa).
AC-110 at 30 °C: ρ ≈ 810 kg/m³ (SG 0.82 for Kv), ν 11.3 cSt; at −20 °C ν 170 cSt (`calc/fluids.py`). Pressures are gauge
against a vented tank. Valve sizing: Kv = water flow in m³/h at 1 bar drop, $Delta p ["bar"] = (Q ["m"^3"/h"] \/ K_v)^2 dot "SG"$
(turbulent valve flow; laminar oil at −20 °C will deviate).

= Minimum requirements
<sp-req>
== Valves
#figure(
  table(columns: (0.35fr, 1.1fr, 2.6fr, 1fr),
    [Tag], [Function], [Requirement], [Source],
    [V1], [*Split valve* (3-way, proportional): motor/radiator branch vs chiller bypass], [$x$ = 0.15--0.59 in drive, 0.21--0.29 in turbo (20 L/min), *cold start (D75): chiller branch open with the chiller off, motor flow ≤ 5.8 L/min (spray 13.8 kPa)*; also the balancing restriction (up to 24 kPa). Kv ≥ 3.4 m³/h (≤ 10 kPa at 20 L/min fully open). Electric actuator with position feedback; stroke time not critical ($x$ follows ambient over minutes; the turbo $T_j$ is held by the pump boost alone). 15--100 °C operating, −40 °C soak.], [`phase2_loop.py` $x$ sweep],
    [V2], [*Fast-charge isolation*: opens the FC branch at the battery outlet and inlet], [80--120 L/min; Δp per valve to fit the eP80 budget (HX ≥ 100 kPa allowance, `cooling_notes.typ`, fast-charge budget); drive-mode leakage into the idle FC branch small (a thermal loss, not a safety issue); on/off with end-position switches; *interlock with the charger* (no fast charge unless V2 is confirmed in position)], [D67],
    [V3], [*Radiator bypass* on the motor branch (C7)], [full motor-branch flow ≤ 10 L/min at cold start with ≤ 5 kPa; bypasses the radiator for warm-up (the chiller branch is open but the chiller is off, D75; before 11-30: V1 at $x$ = 1 kept the chiller out of the cold path (at −20 °C the plate chiller would add ≈ 450 kPa at 10 L/min)); *fail-safe = through the radiator* (overheating is worse than slow warm-up)], [C7],
    [V4], [*Pressure relief* on the drive-pump outlet (C3)], [cracking ≤ 170 kPa (DOE inverter inlet ≤ 25 psi = 172 kPa; the cold path already needs 176.9 kPa at 10 L/min, −20 °C, before any filter); full flow 10--20 L/min back to the pump suction / tank; set against the tank pressure], [DOE EDTT 2024 App. A],
    [V5], [*Check valve* against the idle charging pump], [the stopped centrifugal eP80 passes flow backwards → its branch shut by V2 or a check valve (cracking ≤ 5 kPa); the PD drive pump blocks when stopped, so it needs none], [D62],
    [V6], [*Service:* fill/drain and air bleed], [bleed at every local high point (inverter manifold, battery return header, radiator top): air blocks slots and headers], [practice],
  ),
  caption: [Valve requirements. Seals FKM or HNBR (D62 basis); the AC-110 datasheet states "material compatibility: yes" without an elastomer list → AmpCool confirmation or a soak test; no EPDM (WEG standard) without it.],
)

== Filters and strainers
#figure(
  table(columns: (0.9fr, 2.2fr, 1.5fr),
    [Item], [Requirement], [Reason],
    [F1 drive-pump suction strainer], [coarse mesh (pump-maker value), Δp ≤ 5 kPa at 10 L/min *and −20 °C*, so the pump inlet stays ≥ −0.3 bar with ≤ 0.5 m of 20 mm line], [Concentric inlet limit (`pump_notes.typ` §3)],
    [F2 drive pressure-side filter], [*≤ 20 µm*, full drive flow 10--20 L/min, clean Δp small at 30 °C (≈ ×15 at −20 °C), own bypass, clogging indicator; downstream of the relief V4 so the 170 kPa limit holds whatever the filter does], [gear pump (EMP ≤ 20 µm, D62); battery slots: a 0.033 mm deposit already uses the 0.5 K budget (`batt_manifold_ageing.py`)],
    [F3 fast-charge strainer], [coarse strainer before the charging pump, Δp ≤ 5 kPa at 120 L/min], [the battery is shared, so F2 cleans the whole 39 L in drive mode (turnover ≈ 4 min at 10 L/min)],
    [DOE 1 mm rule (D9)], [no loop passage narrower than 1 mm (filters excluded); the filters may stop smaller particles], [D9],
  ),
  caption: [Filter and strainer requirements.],
)

== Expansion tank, lines, sensors
- *Tank (C8; 6 L since 11-30, T1):* gross ≥ 6 L = thermal expansion 4.4 L of 47.1 L (drive inventory 39.3 L + FC Track 1 branch 7.8 L: HX 4.9, 32 mm lines 2.4, pump/strainer 0.5; −40 → 100 °C, 9.4 %; AC-110 datasheet
  6.7 × 10#super[−4] /K, `fluids.py` agrees) + ≈ 1 L minimum level (pump suction covered on grades and in cornering;
  assumed).

  Placement and build: above the drive-pump inlet; vented through a desiccant breather, no pressure cap (T3, 11-30: the pack enclosure then stays near atmospheric pressure; moisture: the dielectric strength,
  > 60 kV/2 mm, is the basis of package E; the effect of moisture on AC-110 is not quantified); swirl or baffle deaeration
  in the common battery return so both modes deaerate; low-level switch; PA66-GF or Al, FKM gasket. The D54 basis
  (0.6 kg + 1 L) cannot hold the expansion.
- *Lines (C5):*

#figure(
  table(columns: (0.8fr, 1.5fr, 1.7fr),
    [Section], [Requirement], [Number],
    [Drive loop], [16 mm ID ([S14] placeholder); $"Re"$ 1 490--2 040 (laminar) at 10 L/min, ≈ 3 000 at 20 L/min], [6 m: 6--7 kPa (drive), 27--29 kPa (turbo)],
    [Drive-pump suction], [*20 mm ID, ≤ 0.5 m*], [inlet ≥ −0.3 bar at −20 °C],
    [Fast-charge lines], [*≥ 32 mm ID*], [3 m + 10 velocity heads at 80 / 120 L/min: 16 mm 286 / 620 kPa; 25 mm 43 / 94; *32 mm 15 / 33*; 38 mm 7 / 16 kPa],
    [Pressure rating], [≥ 2 × relief (≥ 3.5 bar) drive loop; ≥ 2 × eP80 shut-off head (≥ 4 bar) FC loop (factor 2 assumed)], [V4, D62],
    [Temperature], [−40 to 110 °C], [motor outlet ≤ 100 °C ([S12])],
  ),
  caption: [Line requirements.],
)
- *Sensors (minimum set for the control):* temperature at battery in/out, inverter in, motor out, radiator out, chiller
  out (V1 on the 30 °C battery-inlet target and motor outlet ≤ 100 °C; chiller EXV on outlet ≥ 15 °C); pressure at the
  drive-pump outlet; filter clogging; flow only in the fast-charge loop (the PD drive pump gives its flow from speed);
  dielectric/moisture sensor optional.

= Selection (D69, 2026-11-29)
<sp-sel>
#figure(
  table(columns: (0.3fr, 0.9fr, 1.6fr, 1.8fr, 1fr),
    [Tag], [Function], [Pick (reference model)], [Check against the requirement], [Open],
    [V1], [split valve], [*Rheinmetall (Pierburg) proportional coolant valve* (passenger cars): ≤ 60 L/min, < 350 mbar at 60 L/min, coolant −40 to +90 °C, no holding current, OBD II diagnosis [W1]], [Kv ≈ 6.1 m³/h → 1.1 / 4.6 kPa per port at 10 / 20 L/min (AC-110, Fv 0.83); balancing (≤ 25 kPa) by partial closing; at the inverter outlet (≤ 50.4 °C) inside its 90 °C limit; $x$ 0.15--1.0 ✓], [rated for WEG; AC-110 seals; mass],
    [V2], [FC isolation, 2 × 2-way], [*Rheinmetall (Pierburg) 2-way ultra-high-flow inline coolant poppet valve, normally closed* [W2] (type corrected 11-29, @sp-check; NC decided 11-30, D71)], [140 mbar at 85 L/min, ≤ 150 L/min, 2 bar closed, leak < 0.1 L/min → 22.7 kPa each at 120 L/min; FC HX allowance 91.7 kPa, the 2-pass B427-type pack needs 78.9 kPa ✓ (`cooling_notes.typ`, D71); two closed valves in series = two drive-mode barriers, no power while driving ✓; FC Track 2 (D73) needs no V2], [charger interlock (FC flow meter + end-position switches); seals],
    [V3], [radiator bypass], [*Rheinmetall (Pierburg) 3-way switching valve with position feedback, High Flow CSV*, fail-safe position "through the radiator" (D70, @sp-v3; replaced the AMOT model E wax valve [W3])], [Kv 3.35 → 0.46 kPa warm, 6.5 kPa at 10 L/min and −20 °C ✓; media −40 to +140 °C ✓ (motor outlet ≤ 99.7 °C); switched by the motor-outlet NTC, energised only during warm-up ✓], [mass (≈ 0.5 kg assumed); AC-110 seals; part number with the fail-safe position],
    [V4], [relief at the pump outlet], [*direct-acting relief cartridge, low-pressure spring, set 1.7 bar*, discharge to pump suction / tank; first check whether the Concentric 200 e-OP has one built in], [pump outlet ≤ 170 kPa; at −20 °C the PD pump then delivers what the loop + filter pass at 170 kPa (≈ 9 L/min without the filter, less with it) ✓], [model; *upstream of the filter*],
    [V5], [FC check valve], [*not fitted* (D71): normally-closed V2 already give two barriers; alternative if V2 were normally open: Circle Seal 264A1-10PP (D72, @sp-v5)], [--], [--],
    [V6], [fill/drain, bleed], [manual bleed screws at the inverter manifold, battery return header, radiator top; drain at the battery's lowest point], [--], [positions after the layout],
    [F1], [suction strainer], [*in-line or in-tank mesh strainer*, mesh per Concentric (not in its datasheet)], [≤ 5 kPa at 10 L/min, −20 °C], [mesh size],
    [F2], [pressure-side filter], [*HYDAC LF 30 in-line filter, element 0030 D 010 BN (Betamicron, 10 µm), bypass B3 (3 bar), FKM seals (V), clogging indicator* [W4]], [assembly Δp = housing + element (datasheet sizing): 13.1 kPa at 10 L/min and 34.8 kPa at 20 L/min (30 °C; housing 8.5 / 25.6 kPa), 62.3 kPa at 10 L/min and −20 °C; rated 30 L/min, −30 to +100 °C, 0.82 kg; the 3 bar bypass never opens below the 1.7 bar relief ✓], [--],
    [F3], [FC strainer], [*DN32 basket / Y-strainer, ≈ 0.5 mm mesh* (generic)], [≤ 5 kPa at 120 L/min ✓], [--],
    [T], [expansion tank], [*custom 5 L tank (D102; 6 L until 12-03), PA66-GF30 or Al* (T1, 11-30), swirl deaeration, vented through a desiccant breather (no cap, T3), low-level switch, in the common battery return], [4.4 L expansion (incl. FC Track 1) + ≈ 1 L reserve; above the drive pump ✓], [--],
    [P1], [drive lines], [*16 mm ID oil hose, PTFE-lined or FKM/ACM inner tube (SAE J30 R7 fuel-and-oil class)*; Al tube for long rigid runs], [−40 to 110 °C ✓], [lengths after the layout],
    [P2], [pump suction], [*20 mm ID, ≤ 0.5 m*, same hose class], [✓], [--],
    [P3], [FC lines], [*32 mm ID* Al tube + short hoses], [15 / 33 kPa at 80 / 120 L/min ✓], [--],
    [C], [station-coolant coupling (D67)], [*flat-face dry-break quick couplings, ISO 16028 type, DN25 class*, on the station-coolant side of the FC HX], [no spill, no air ingress; the AC-110 side never opens ✓], [no standard vehicle--charger interface (request.md B15)],
    [S], [sensors], [6 in-line NTC (battery in/out, inverter in, motor out, radiator out, chiller out); 1 pressure sensor at the pump outlet; F2 clogging indicator; tank level switch; 1 flow meter in the FC loop], [the set of @sp-req ✓], [moisture sensor optional],
  ),
  caption: [Small parts: picks (D69, user 11-29). Seals FKM or HNBR everywhere.],
) <tab-sp-picks>

How these parts are set in each mode (valve states, set points, transitions, fail-safes) and their sizes, masses and
public prices: `report/phase1/total_design_deprecated/total_design_deprecated_notes.typ`, tables "Component states per operating mode",
"Control variables, transitions and fail-safes" and "Dimensions, mass and cost of each component" (11-30).

== Datasheet check (11-29)
<sp-check>
Datasheets saved to `refs/datasheets/` (HYDAC LF, AMOT model E, Rheinmetall coolant-valve page and two brochures) and
coded in `calc/phase1/small_parts/small_parts.py`. Three findings:

+ *V2 type corrected.* The "≈ 80 mbar at 85 L/min, 4.0 bar" used for D69 belongs to Rheinmetall's *2-way ultra-high-flow
  inline poppet valve*, not to a 3-way valve: the 3-way poppet and switching valves are rated ≤ 25 or ≤ 50 L/min. So the
  fast-charge isolation is two 2-way valves in the FC branch. A 3-way function at the tees is not needed: in fast charge
  the stopped PD drive pump blocks the drive loop (D62), and in drive the check valve V5 (cracking ≤ 5 kPa vs a battery
  Δp of 0.3--0.9 kPa) holds the FC branch shut.

  Normally-open valves keep the D67 budget (2 × 13.0 kPa → HX allowance
  111.1 kPa; 100.7 kPa once V5's own 10.5 kPa is counted, 11-30) but must be powered closed while driving if V5 alone is
  not accepted; normally-closed valves need no power in drive but take 2 × 22.7 kPa (allowance 91.7 kPa, 81.2 with V5).
  Decided 11-30 (D71, `cooling_notes.typ`): the HX sizing finds the same HX for both, so normally closed, without V5.
+ *V1 data replaced.* The proportional valve's own data (Rheinmetall product information, via search; the product page
  returned 404): ≤ 60 L/min, < 350 mbar at 60 L/min, −40 to +90 °C. Kv ≈ 6.1 instead of the ≈ 18 taken from the 2-way valve;
  still small (≤ 4.6 kPa per port in turbo).
+ *V3 element does not fit.* The motor outlet runs 53.6--99.7 °C over the warm points (`results/phase1/total_design_deprecated/phase2_loop.json`). The
  AMOT element table has none that is fully open at ≤ 53 °C *and* rated ≥ 100 °C continuous: code 110 (crack 38 °C, full
  47 °C) is limited to 82 °C, code 150 (60/71 °C) reaches 104 °C but would bypass the radiator at 55 kW / 25 °C. The
  1/2" body also weighs 7.5 kg (industrial, marine/generator class).

  Options: (a) AMOT code 150 and accept a partly
  bypassed radiator at mild points (changes the 25 °C results); (b) an *electric 3-way valve* on the motor branch, e.g.
  the Rheinmetall 3-way switching valve with position feedback (≤ 25 L/min, < 300 mbar at 25 L/min, −40 to +140 °C,
  fail-safe position selectable → "through the radiator"), switched by the motor-outlet sensor that already exists.
  *Recommended: (b)*, lighter and without the element-range conflict; to be decided (@fig-sp-v3).

#figure(image("sp4_v3_elements.png", width: 100%),
  caption: [AMOT model E elements (datasheet p. 9) against the motor-outlet band of the warm operating points
  (`results/phase1/total_design_deprecated/phase2_loop.json`). A radiator bypass must be fully open (all flow to the radiator) over the whole band and
  rated for its top; every element misses one of the two.]) <fig-sp-v3>

Effect on the loop (D69 terms in `calc/phase1/total_design_deprecated/phase2_loop.py`, `calc/phase1/total_design_deprecated/power_chain.py`, rerun 11-29): drive pump head
25.3--37.6 → 39.1--51.3 kPa (14.5--19.0 W), turbo 88.8--95.5 → 123.6--133.1 kPa (92--99 W, pump outlet ≤ 132 kPa < 170 kPa
relief); temperatures and duties unchanged.

Cold start: 251 kPa at 10 L/min with the filter → relief-limited to
7.24 L/min (2.41 L/min per inverter module), pump 46.5 W; warm-up 45--85 min unchanged. D54 re-run: integrated 15 parts /
45.9 kg vs separate 19 / 52.7 kg (difference basis; 8 common parts not weighed), aux power at 40 °C +0.57 to +1.76 kW.

(After D70/D71, 11-30: cold start 7.20 L/min, 46.3 W (6.20 L/min, 33.0 W with the cold-start rule D75); drive head 39.4--51.3 kPa; D54 14 / 38.9 kg vs 18 / 45.7 kg (39.0 kg with the 6 L tank, T1), 7 common parts.)
@fig-sp-dp shows the part curves behind these numbers, @fig-sp-head where the pump head goes: the filter F2 is the
largest small-parts term in every mode, and at −20 °C it is what pushes the cold path onto the relief.

#figure(image("sp2_dp_curves.png", width: 100%),
  caption: [Δp of the small parts vs flow, AC-110 warm (left) and cold (right), from `calc/phase1/small_parts/small_parts.py`. The filter
  element scales with viscosity (≈ ×15 from 30 to −20 °C); the valves are turbulent and barely change.]) <fig-sp-dp>

#figure(image("sp3_head.png", width: 100%),
  caption: [Pump head by part: drive and turbo at 40 °C (`results/phase1/total_design_deprecated/phase2_loop.json`) and the cold start at −20 °C at the
  relief-limited 7.20 L/min (`calc/phase1/total_design_deprecated/power_chain.py` terms; D70 bypass valve since 11-30; with the D75 cold-start rule the pump runs at 6.20 L/min and 143.5 kPa, motor spray 13.8 kPa). The parallel branch counts once (the larger side; V1 balances
  the other). Cold start under the D75 rule: motor spray held at 13.8 kPa, pump outlet 140 kPa (below the 170 kPa relief).]) <fig-sp-head>

== Sources (web, 11-29)
- [W1] Rheinmetall, Proportional coolant valves (passenger cars), #link("https://rheinmetall.com/en/products/thermal-management/water/proportional-coolant-valves-passenger-cars") (404 on 11-29; data from the search result)
- [W2] Rheinmetall, Coolant valves, #link("https://www.rheinmetall.com/en/products/thermal-management/valves/coolant-valves") (saved: `refs/datasheets/Rheinmetall_CoolantValves_page.html`; brochures `Rheinmetall_F0001_CoolantValves_2-3way.pdf`, `Rheinmetall_F0054b_2WayInlineCSV.pdf`)
- [W3] AMOT, Model E thermostatic control valve datasheet 0820rev16 (saved: `refs/datasheets/AMOT_ModelE_ThermostaticValve_0820rev16.pdf`), #link("https://www.amot.com/pub/media/product_spec_sheets/download//d/a/datasheet_e_thermostatic_control_valve.pdf")
- [W4] HYDAC, LF in-line filter, #link("https://www.hydac.com/media/local_resources_usa/downloads/catalog/filters/pdfs/lf.pdf") (PN\#02081318 / 04.26, pp. E12--E15; saved: `refs/datasheets/HYDAC_LF_InlineFilter_E12-E15.pdf`)

Read in full on 11-29 (@sp-check); only V1 still rests on a search result.

= V3 radiator bypass: three candidates and the decision (D70, 2026-11-30)
<sp-v3>
Checked by the user 11-30 (merged from `v3_selection_draft.md`).

== Why V3 is reopened

V3 sits at the motor outlet. It sends the motor-branch flow either through the radiator or around it (see `sp1_layout.png`). The datasheet check (11-29) found that the AMOT wax valve picked for D69 has no element that fits:

- The motor outlet runs 53.6–99.7 °C over the six warm operating points (`results/phase1/total_design_deprecated/phase2_loop.json`).
- An element that is fully open by 53.6 °C is rated only to 82 °C.
- An element rated to 100 °C opens fully only at 71 °C.

So V3 is chosen again, from three candidates of different kinds: passive (wax), electric on/off, and electric proportional. Each has its own strength.

== Requirements → gates

A candidate must pass all three gates. A candidate that fails one is still scored, but it is marked infeasible, in the same way as the Sung-type inverter (T\_j > 175 °C).

#table(columns: 3,
  [Gate], [Requirement], [Why], [G1 temperature], [rated media temperature ≥ 99.7 °C (the highest warm motor outlet, 55 kW continuous at 40 °C)], [the valve sees the motor outlet directly], [G2 radiator use], [all motor-branch flow goes to the radiator at every warm point (53.6–99.7 °C)], [any bypassed radiator duty goes to the chiller and the compressor], [G3 fail-safe], [with power lost or an element failed, the flow goes *through the radiator*], [overheating the motor and inverter is worse than a slow warm-up (requirement V3, `small_parts_notes.typ` §2)],
)

== The three candidates

#figure(image("sp5_v3_candidates.png", width: 100%),
  caption: [The three V3 candidates with their key data and gate results.],
)

#table(columns: 4,
  [], [A. AMOT model E, 1/2" EF, element 150], [B. Rheinmetall 3-way switching valve with position feedback (High Flow CSV)], [C. Rheinmetall proportional coolant valve], [Principle], [wax element, self-acting], [solenoid poppet, on/off], [electric actuator, proportional], [Rating], [element 150: crack 60 °C, full open 71 °C, 104 °C continuous], [media −40…+140 °C, ≤ 50 L/min, 1.8 bar closed], [coolant −40…+90 °C, ≤ 60 L/min], [Δp (data)], [Kv 4.0], [< 200 mbar at 25 L/min → Kv 3.35], [< 350 mbar at 60 L/min → Kv 6.1], [Δp in AC-110], [0.32 kPa warm (4 L/min, 92 °C); 4.6 kPa at 10 L/min, −20 °C], [0.46 kPa warm; 6.5 kPa cold], [0.14 kPa warm; 2.0 kPa cold], [Cold-start flow (relief-limited)], [7.24 L/min], [7.20 L/min], [7.29 L/min], [Electrics], [none], [12/24 V; SENT/analog position feedback; fail-safe position selectable], [< 1 A; no holding current; OBD II diagnosis], [Mass], [7.5 kg (datasheet)], [≈ 0.5 kg (assumed; "lowest weight", not published)], [≈ 0.5 kg (assumed)], [Body, seals], [bronze/cast iron; Viton seals listed (code 03)], [plastic; seal material not stated], [plastic; no seals between actuator and valve; seal material not stated], [*Strength*], [*passive*: no power, no wiring, no software; Viton seals documented; industrial service life], [*meets every requirement*: 140 °C rating, radiator fail-safe, light; power drawn only during warm-up], [*finest control* (could split radiator and bypass flow); lowest Δp; *same part as V1* (one spare, one driver)], [*Weakness*], [fixed set point: at 55 kW / 25 °C (motor outlet 53.6 °C, below the 60 °C crack) it bypasses the whole radiator → chiller 1.49 → 5.09 kW, *compressor +1.03 kW*; 7.5 kg; a failed element sits in the bypass position (assumed)], [on/off only; mass and AC-110 seal compatibility not published], [*90 °C limit*: the motor outlet is above it at 4 of 6 warm points (91.9, 99.7, 90.9, 99.0 °C); stays in its last position on power loss], [Gates G1 / G2 / G3], [✓ / ✗ / ✗], [✓ / ✓ / ✓], [✗ / ✓ / ✗],
)

== Decision method

This is the same method as the inverter finalists (`inverter_report.typ`, "Decision").

1. *Gates* (§2). A candidate that fails one is scored but marked infeasible.
2. *Weighted matrix.*
   - Measured criteria use linear clipped 1–5 scales: radiator use (extra compressor power at the warm points: 0 → 5,
     1 kW → 1), temperature margin (rating − 99.7 °C: +30 K → 5, −10 K → 1), mass (0 → 5, 8 kg → 1), cold Δp (at
     10 L/min and −20 °C: 0 → 5, 10 kPa → 1).
   - Fail-safe, control and AC-110 compatibility get qualitative 1–5 scores, with the reasons in the table below.
3. *Robustness.* 5,000 random weight sets (Dirichlet(1)), counting how often each candidate wins: among all three, and among the feasible ones only.

#table(columns: 6,
  [Criterion], [Weight], [A], [B], [C], [Reason for the qualitative scores], [Radiator use], [0.25], [1.00], [5.00], [5.00], [A: +1.03 kW compressor at 55 kW / 25 °C], [Temperature margin], [0.15], [2.43], [5.00], [1.03], [+4.3 / +40.3 / −9.7 K], [Mass], [0.15], [1.25], [4.75], [4.75], [7.5 / 0.5 / 0.5 kg], [Δp (cold)], [0.10], [3.17], [2.40], [4.21], [4.6 / 6.5 / 2.0 kPa], [Fail-safe], [0.15], [2], [5], [2], [A: no electrics, but a failed element sits in the bypass position; B: fail-safe position selectable → "through the radiator"; C: stays in its last position on power loss], [Control], [0.10], [1], [3], [5], [A: fixed set point; B: on/off with position feedback; C: proportional with OBD II], [AC-110 compatibility], [0.10], [4], [2], [2], [A: metal body, Viton listed; B, C: plastic, seals not stated], [*Total*], [1.00], [*1.92* (infeasible)], [*4.20*], [*3.54* (infeasible)], [],
)

The weights favour what V3 is for: radiator use, which keeps the compressor power down, gets the largest weight (0.25). Temperature margin, mass and fail-safe come next (0.15 each). Cold Δp, control and compatibility get 0.10 each: the cold Δp hardly matters, since the cold-start flow changes by less than 0.1 L/min across the three.

#figure(image("sp6_v3_scores.png", width: 100%),
  caption: [Weighted score per candidate, split by criterion (`results/phase1/small_parts/v3_selection.json`).],
)

*Robustness:* B wins 70 % of the random weight sets among all three, C 29 % and A 1 %. Among the feasible candidates, B wins every draw, since it is the only one that passes all gates. C's wins come from weight sets dominated by control and Δp. A wins only when compatibility carries almost all the weight.

== Final decision: Rheinmetall 3-way switching valve with position feedback (High Flow CSV)

#figure(image("sp7_v3_final.png", width: 100%),
  caption: [The selected V3. Photo: Rheinmetall product page (3-way CSV family; the High Flow version with position feedback may differ in detail). Port assignment: de-energised = through the radiator (the fail-safe state, ordered as the fail-safe position); energised = bypass, used only during warm-up.],
)

*Selected (D70, user 11-30): B, the Rheinmetall (Pierburg) 3-way switching valve with position feedback, High Flow CSV, with its fail-safe position ordered as "through the radiator".*

1. It is the only candidate that passes all three gates. Its 140 °C rating leaves 40 K above the hottest warm motor outlet.
2. It uses the full radiator at every warm point. The wax valve would hand 3.6 kW to the chiller at 55 kW / 25 °C, costing about 1 kW of compressor power.
3. It weighs about 7 kg less than the AMOT valve (assumed 0.5 kg against 7.5 kg).
4. Control is simple. The existing motor-outlet NTC switches it, with about 50 °C as the switch point and some hysteresis. The valve is energised only during warm-up (45–85 min from −20 °C), so it draws no power in normal driving. The position feedback confirms the valve state to the controller.
5. On/off is enough for this valve. The radiator/chiller split is already set proportionally by V1, so V3 only chooses radiator or bypass.

*Why not the others, and what they keep:*

- A remains the passive fallback if wiring at the motor must be avoided. It would need an element that crosses the gap, which AMOT does not list.
- C remains the choice if a version with a coolant rating of at least 100 °C exists. It would then be the same part as V1, with proportional control.

*What it changes (applied 11-30)* (`calc/phase1/small_parts/small_parts.py`: `KV_V3` 4.0 → 3.35, `M_V3` 7.5 → 0.5; then rerun the loop, power chain and D54):

- *Cold start:* 7.24 → 7.20 L/min (2.40 per module), pump 46.5 → 46.3 W; warm-up unchanged.
- *Warm pump head:* 39.1--51.3 → 39.4--51.3 kPa (+0.3 kPa at most), 14.6--19.0 W; turbo unchanged (133.1 kPa).
- *D54 mass:* −7.0 kg in both designs, since each has one V3: integrated 38.9 kg, separate 45.7 kg; the difference stays
  6.8 kg (`results/phase1/total_design_deprecated/separate_baseline.json`; 39.0 kg / 6.7 kg after the 6 L tank, T1).

*Open (supplier, request.md B17):*
- Mass of the High Flow CSV with position feedback.
- Seal and body material compatibility with AC-110 (FKM/HNBR basis).
- Δp curve in oil.
- The exact part number with the fail-safe position set to "through the radiator".

*Also checked while doing this:* V1's data is now confirmed on Rheinmetall's own product page. The German page lists ≤ 60 L/min, < 350 mbar at 60 L/min, −40…+90 °C and < 1 A. It is saved as `refs/datasheets/Rheinmetall_ProportionalCoolantValve_page_de.html`, so V1 no longer rests on a search result. V1 sits at the inverter outlet (≤ 50.4 °C), inside its 90 °C limit.

== Sources

- AMOT, Model E thermostatic control valve datasheet 0820rev16, `refs/datasheets/AMOT_ModelE_ThermostaticValve_0820rev16.pdf` (pp. 1, 7–9, 12).
- Rheinmetall, Coolant valves (3-way family, technical data), https://www.rheinmetall.com/en/products/thermal-management/valves/coolant-valves (saved `refs/datasheets/Rheinmetall_CoolantValves_page.html`); product photo `Rheinmetall-3-Wege-CSV.png` from that page.
- Rheinmetall, Proportional-Kühlmittelventile, https://www.rheinmetall.com/de/produkte/thermal-management/pumpen/proportionalkuehlmittelventile (saved `refs/datasheets/Rheinmetall_ProportionalCoolantValve_page_de.html`); photo `Rheinmetall-PCV.png` from that page.
- Looked at but not used (no flow, Δp or temperature data published): Hutchinson 2/3-way rotary cooling valve (ID 16 mm BEV, 4 bar, LIN), https://automotive.hutchinson.com/en/solutions/23-way-valve; VOSS electrically actuated thermal management valves (−40…+140 °C, 3.5 bar, plastic), https://www.voss.net/es/products/product/electrically-actuated-thermal-management-valves; Rheinmetall electrically controlled thermostat (≈ 550 L/min, fuel cell class, too large).

= V5 check valve: three candidates and the decision (D72, 2026-11-30)
<sp-v5>
Checked by the user 11-30 (merged from `v5_selection_draft.md`).

#note[*Read with D71* (`cooling_notes.typ`, "Fast-charge HX sizing and V2 (D71)"). If V2 becomes normally closed, as D71 recommends, the two > closed V2 valves already form two drive-mode barriers in series, and *V5 can be deleted*. This selection applies > if V2 stays normally open; then V5 is the only drive-mode barrier.]

== What V5 does and what it must meet

V5 sits after the charging pump (eP80), in the fast-charge branch:

- *Charging:* it passes 120 L/min of AC-110 forward. Its Δp comes out of the HX allowance.
- *Driving:* the drive pump makes the battery inlet 0.3–0.9 kPa higher than the outlet. Flow through the idle branch could only run backwards, and V5 must block it.

*Gates:*

#table(columns: 3,
  [Gate], [Requirement], [Why], [G1 seat], [soft (elastomer) seat with a stated tight shut-off], [it must seal against only 0.3–0.9 kPa of reverse Δp], [G2 Δp], [≤ 11.1 kPa at 120 L/min, AC-110 at 30 °C], [leaves the fast-charge HX ≥ 100 kPa with normally-open V2 (111.1 kPa without V5)], [G3 cold], [rated to −40 °C], [soak requirement for the loop (lines −40 to 110 °C, `small_parts_notes.typ` §2)],
)

== The three candidates

#figure(image("sp8_v5_candidates.png", width: 100%),
  caption: [The three V5 candidates. Photos: Zoro product page (Bonomi), Circle Seal catalog p. 3 (200 series), Spirax Sarco TI-P134-04 p. 1 (drawing).],
)

#table(columns: 4,
  [], [A. Bonomi S250-1-1/4″], [B. Circle Seal 264A1-10PP], [C. Spirax Sarco DCV4 DN40], [Type], [inline spring disc check], [inline poppet check (200 series)], [wafer disc check (no DN32 in the range)], [Body, seal], [AISI 316; FKM seat, "bubble tight"], [6061-T6 Al; fluorosilicone O-ring, "zero leakage"], [CF3M; Viton soft seat (option), EN 12266-1 rate A "providing a differential pressure exists"], [Cracking], [0.5 psi (3.4 kPa)], [0.5–1 psig (3.4–6.9 kPa), defined at 5 cc/min], [20–28 mbar (2.0–2.8 kPa), standard spring], [Flow data], [Cv 35.84 → Kv 31.0], [Cv 23.2 → Kv 20.1], [Kv 26], [*Δp at 120 L/min, AC-110 30 °C*], [*4.4 kPa*], [*10.5 kPa*], [*6.2 kPa*], [Temperature], [−20…+150 °C], [−62…+177 °C (O-ring; PED limits Al to 93 °C)], [−25…+205 °C (Viton seat)], [Mass], [0.28 kg], [0.73 kg], [1.15 kg + two DN40 flanges (≈ 1.2 kg, assumed)], [Ends], [1-1/4″ female NPT, any orientation], [1-1/4″ female NPT], [between ASME flanges], [*Strength*], [lightest, lowest Δp, simple, cheap], [tightest seal; the only one rated for the −40 °C soak; aerospace-grade cracking definition], [lowest cracking pressure; a full Kv and leak-class datasheet], [*Weakness*], [standard FKM only to −20 °C], [highest Δp (uses almost all of G2)], [flanges, one size up, heaviest; rate A only "with Δp"], [G1 / G2 / G3], [✓ / ✓ / ✗], [✓ / ✓ / ✓], [✓ / ✓ / ✗],
)

== Decision method

This is the same method as V3 and the inverter: gates, a weighted matrix, then robustness over 5,000 random (Dirichlet(1)) weight sets.

#table(columns: 6,
  [Criterion], [Weight], [Scale / reason], [A], [B], [C], [Δp at 120 L/min], [0.25], [0 → 5, 15 kPa → 1], [3.83], [2.21], [3.34], [Seat tightness], [0.25], [B: zero leakage, cracking defined at 5 cc/min; A: bubble tight; C: rate A only with Δp], [4], [5], [4], [Cold rating], [0.15], [−40 °C → 5, −10 °C → 1], [2.33], [5.00], [3.00], [Mass], [0.20], [0 → 5, 3 kg → 1], [4.63], [4.03], [1.87], [Integration], [0.15], [NPT inline 4; wafer between flanges 2], [4], [4], [2], [*Total*], [1.00], [], [*3.83* (fails G3)], [*3.96*], [*2.96* (fails G3)],
)

Δp and tightness carry the most weight (0.25 each). Δp comes straight out of the HX allowance, and tightness is V5's job while driving.

#figure(image("sp9_v5_scores.png", width: 100%),
  caption: [Weighted score per candidate, split by criterion (`results/phase1/small_parts/v5_selection.json`).],
)

*Robustness:* B wins 67 % of the random weight sets among all three and A wins 33 %. A's wins come from sets dominated by Δp and mass. B is the only feasible candidate, so it wins all draws among the feasible.

== Final decision: Circle Seal 264A1-10PP (if V2 stays normally open)

#figure(image("sp10_v5_final.png", width: 100%),
  caption: [The selected V5. Photo: Circle Seal catalog p. 3 (200 series; the −10PP size differs in detail).],
)

*Selected (D72, user 11-30), for the case that V2 is normally open: Circle Seal 264A1-10PP.* D71/D73 chose normally-closed V2 without V5 (Track 1) and no on-board FC valves (Track 2), so V5 is not fitted; this pick is the documented alternative. That is the 200 series inline poppet check, 1-1/4″ female NPT, 6061-T6 aluminium body, fluorosilicone O-ring, cracking 0.5–1 psig.

1. It is the only candidate that passes all gates. The fluorosilicone O-ring covers the −40 °C soak; the FKM seats of A and C stop at −20 and −25 °C. Fluorosilicone is a fuel- and oil-resistant elastomer; its AC-110 compatibility still has to be confirmed by AmpCool, like every seal in the loop.
2. It has the tightest seal specification ("zero leakage", cracking defined at 5 cc/min). That matters most when V5 is the only drive-mode barrier.
3. Its 10.5 kPa leaves the HX 100.7 kPa (normally-open V2), still inside the 100 kPa spec. The 2-pass B427 HX of D71 uses 78.9 kPa.

*Fallback:* A (Bonomi S250) is lighter and takes only 4.4 kPa. It is fine if the −40 °C soak is relaxed to −20 °C, or if Bonomi can supply a low-temperature FKM seat.

*What it changes (applied 11-30):*
- Fast-charge budget: V5's 10.5 kPa enters only the normally-open alternative in `calc/phase1/total_design_deprecated/phase2_loop.py`
  (`fastcharge_external.dp_check`; HX 100.7 kPa); the decided Track 1 budget has no V5 (`hx_allowance_track1`, 91.7 kPa).
- Mass: none in the decided design (V5 removed from the D54 common parts, 8 → 7).

*Open:*
- AC-110 compatibility of fluorosilicone (AmpCool).
- Leak rate at 0.3–0.9 kPa of reverse Δp. "Zero leakage" is stated without a test pressure.
- Adapters from 1-1/4″ NPT to the 32 mm tube.

== Sources

- Bonomi North America, S250 spec sheet, `refs/datasheets/Bonomi_S250_InlineSpringCheck.pdf`; Zoro product page https://www.zoro.com/bonomi-1-14-npt-stainless-steel-spring-check-valve-s250-114/i/G6041371 (photo).
- Circle Seal Controls (CIRCOR), Check valves catalog (200 series pp. 3–8), `refs/datasheets/CircleSeal_CheckValves_Catalog.pdf`, https://www.circor.com/sites/default/files/imported-files/Circle-Seal-Check-Valves\_Catalog.pdf.
- Spirax Sarco, DCV4 disc check valve TI-P134-04 issue 16, `refs/datasheets/SpiraxSarco_DCV4_DiscCheck_TI-P134-04.pdf`, https://www.spiraxsarco.com/-/media/spiraxsarco/international/documents/en/ti/DCV4-TI-P134-04-EN.
- Looked at but not used: Genebre 2415 DN32 wafer check (Kv 20.7, 0.38 kg, metal seat only, −20 °C); Dixon CV125 and Kepner (pages not readable).

= Parts added by the motor-branch boost (D80--D81, 2026-12-01)
<sp-boost>
The motor-branch boost pump (`report/phase1/pump/pump_notes.typ`, "Motor-branch boost pump") adds one branch: a tee on the suction header after
strainer F1 → boost pump (second Concentric 200) → tee into the motor branch downstream of split valve V1. *No check valve:* a
stopped positive-displacement pump blocks its branch. The spray ring grows to 42 holes of 1.2 mm (motor notes). F1 now
passes 14--23 L/min (battery + return flow; was 10--20), so its suction-side Δp at −20 °C must be rechecked against the
Concentric inlet limit (≥ −0.3 bar gauge).

= Fast-charge parts removed (D100, 2026-12-03)
<sp-1203>
*Design change (user 12-03).* Fast charge only through the charger (Track 2 of D73); the on-board fast-charge HX path
(Track 1) is dropped. Reason: 18.6 kg carried on every drive for ten minutes of use, about 1 % of the driving energy
(`report/phase1/cooling/cooling_notes.typ`, D98--D100 section).
- *Removed:* 2 × V2 normally closed (D71), V5 (D72, already deleted with a normally closed V2), strainer F3, flow meter.
- *On board for Track 2:* two DN32 dry-break couplings, inlet filter 10 µm (120 L/min), relief to the tank, dielectric /
  moisture sensor (1.8 kg in total, masses assumed, D73).
- *Tank resized 6 → 5 L (D102, user 12-03).* Same rule as D75 (gross = 9.4 % thermal expansion, −40 → 100 °C, of the
  on-board inventory + ≈ 1 L minimum level): drive loop 38.5 L (`calc/phase2/total_design/separate_model.py`) + the
  fast-charge stubs that stay filled when unplugged, 32 mm lines 2.4 L (D75 count) and inlet-filter housing ≈ 0.5 L
  (ASSUMED) = 41.4 L → 3.9 L expansion + 1 L = *4.9 L, specified as 5 L* (was 6 L with the 7.8 L Track 1 branch).
  Mass −0.15 kg. The charger returns at tank pressure (D75 T3) and must give back the volume it takes; the 1 L
  reserve is the only margin for a mismatch (interface requirement, B15).

= P2 check valve and P1 isolation valve in the pressure budget (D107 / D109, 2026-12-04)
<sp-d109>
D107 added a check valve to the boost branch (a stopped gerotor leaks under back-pressure; this supersedes "No check valve"
in @sp-boost) and a normally-open isolation valve on the P1 line. D109 adds their Δp to `loop_model.py`
(`small_parts.dp_check_p2`, `KV_ISO_P1`): check valve (Circle Seal 200-series `-4PP`, 3.45 kPa cracking + $K_v$ 5.71 m³/h)
*4.24 kPa* at 8 L/min and 37.6 °C; isolation valve (Rheinmetall 776.65.8, $K_v$ 5.67 m³/h) *1.26 kPa* at 10 L/min and
37.6 °C, 1.65 kPa at 8.6 L/min and −20 °C. Pump heads at the sizing point: P1 56.4 → 57.7 kPa, P2 39.4 → 43.6 kPa
(pump notes). Masses and part counts unchanged (D107). Open: valve data in AC-110 (water $K_v$ with the viscosity factor).

= Sensors cut to the control minimum (D112, 2026-12-06)
<sp-d112>
User rule: small parts as few as possible. Each loop sensor now has one control task, and nothing already measures the same
quantity. This supersedes the 6-NTC set of the sensor row above. Kept: *T1* battery inlet NTC (30 °C target, compressor
and V1); *PT* one pressure--temperature sensor at the P1 outlet (P1 speed against the 170 kPa relief, leak/blockage;
the temperature is battery outlet + 0.1--0.2 K = inverter inlet, gives the viscosity for speed-to-flow, checks the 65 °C
inverter-inlet limit); *T2* motor outlet NTC (100 °C limit [S12], V3 switch at about 50 °C); F2 clogging indicator; tank
level switch. Moisture: one dielectric/moisture sensor at the charger interface only (in the 1.8 kg set, D73); none in
the tank. Dropped: inverter outlet (module NTC, Infineon datasheet), battery outlet (= PT, BMS cell sensors), radiator
outlet (V1 from the radiator model with ambient and T2; T1 closes the loop), chiller outlet (EXV on refrigerant
superheat). Separate baseline on the same rule: P/T at each pump outlet (battery loop has its own 170 kPa relief; chairman 4 M3, 12-06), motor outlet, 2 level, 2 clogging.
Counts: sensors 9 → 5 (separate 9 → 7); parts with sensors and controller 20 → 16 against 21 → 19. Masses unchanged
(sensors were never in the mass sum). Figures: fig27 and td_separate regenerated. Final report: sec:comp-sensors.

= Open items
<sp-open>
- V2 decided normally closed without V5 (D71) and V3 decided (D70); FC Track 2 (D73) has no on-board FC valves.
- Masses and AC-110 seal compatibility of the Rheinmetall valves (V1, V2, V3; part number of V3 with the fail-safe position "through the radiator"); AC-110 elastomer list (FKM/HNBR) from AmpCool or a soak test.
- Whether the Concentric 200 e-OP has a built-in relief (then V4 is not a separate part).
- Valve, bleed and tank positions after the layout.
