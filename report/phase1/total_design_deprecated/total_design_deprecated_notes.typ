// Total design, DEPRECATED (prototype record): the Phase 2 loop with fixed component values (component decisions §4, loop §5 on, separate baseline App. A). Moved here 2026-12-01 (user; was report/phase2/total_design/ until D78, then report/phase2/component_remodel/). Superseded by report/phase2/total_design/total_design_notes.typ (loop on the component models); component models: report/phase2/component_remodel/component_remodel_notes.typ.
// Build: .venv/bin/python tools/build_notes.py report/phase1/total_design_deprecated/total_design_deprecated_notes.typ
// Restructured 2026-11-25 (user): 1-3 status/literature/comparison, 4 final decision per component (assembly view),
// 5 integrated loop, 6 cold start (user 11-25), 7 records; App. A separate-loop baseline (moved out of 3 and 5, user 11-25); inverter views moved into §4 Inverter (user 11-30).
// Cross-references use heading labels (@total-...), not hard-coded numbers. Citations: total_design_deprecated_refs.yml (Hayagriva, IEEE).
#set document(title: "Total design working notes")
#set page(paper: "a4", margin: (x: 1.6cm, y: 1.8cm), numbering: "1 / 1",
  header: context { if counter(page).get().first() > 1 [#text(size: 7.5pt, fill: gray)[Total design working notes -- total_design_deprecated_notes]] })
#set text(size: 10.5pt, lang: "en")
#set par(justify: true, leading: 0.68em, spacing: 1.0em)
#set list(spacing: 0.75em)
#show figure: set block(spacing: 1.3em)
#show figure.caption: set text(size: 9pt)
#set heading(numbering: "1.1", supplement: [§])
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
#show raw.where(block: true): set text(size: 6.5pt)
#show link: set text(fill: rgb("#1a4f8a"))
#let note(body) = block(fill: luma(245), inset: 6pt, radius: 2pt, width: 100%, body)
#let tbd(body) = block(fill: rgb("#fff4e0"), stroke: 0.5pt + rgb("#d08a00"), inset: 6pt, radius: 2pt, width: 100%,
  [#text(weight: "bold", fill: rgb("#a06000"))[TBD -- not yet designed.] #body])
#let done(body) = block(fill: rgb("#e8f4ea"), stroke: 0.5pt + rgb("#2e7d32"), inset: 6pt, radius: 2pt, width: 100%,
  [#text(weight: "bold", fill: rgb("#1b5e20"))[Decided.] #body])
#align(center)[#text(size: 17pt, weight: "bold")[Total design (DEPRECATED prototype record): one AC-110 loop for battery, inverter and motor] \
  #text(size: 9pt, fill: gray)[`report/phase1/total_design_deprecated/total_design_deprecated_notes.typ`, built with `tools/build_notes.py`. Last change 2026-11-29 (chiller D68 and small parts D69 decided; consistency review recorded). 11-29: pumps D62, radiator D63, motor reference D64; D65 battery DCIR basis, D66 radiator $U A$ vs flow, D67 fast charge by an external cooler: loop rerun.]]
#v(0.5em)
#outline(depth: 2, indent: auto)

= Where the total design stands
<total-status>
This file is the system-level part of the report: the shared loop, the parts that go into it, and the comparison with a
separate-loop baseline. Read it like a CAD assembly:

- @total-components = the parts list (one block per component: decided or TBD).
- @total-loop = how the parts are connected and sized (heat balance, Δp, pump, fast-charge and turbo modes).
- @total-cold = cold start (−20 °C), treated on its own: heating instead of cooling, viscous coolant.
- @app-separate = the separate-loop baseline the brief asks for (integrated vs separate).
- #ref(<total-lit>)--#ref(<total-compare>) = the literature check of the architecture.

Each part has its own detailed file (`report/{inverter,battery,motor,pump,cooling}/`). The assembly TeX is
`report/final_report/`.

#figure(
  table(columns: (1fr, 2.2fr),
    [Item], [Current design (D58 battery, D59 inverter)],
    [Loop (drive mode)], [battery → pump → inverter → split: motor (spray) → radiator / bypass → chiller → merge → battery; AC-110, 10 L/min (@fig-pid)],
    [Loop (fast-charge mode)], [battery → fast-charge HX → battery, 80--120 L/min, vehicle stationary; drive loop valved off (@total-sb2). *Two tracks (D73):* Track 1 = on-board HX (B427-type plates, light frame) cooled by station water-glycol, charging pump eP80, 2 × V2 normally closed; Track 2 = HX, pump and fluid conditioning at the charger, the vehicle's AC-110 loops out (`report/phase1/cooling/cooling_notes.typ`)],
    [Loop (turbo mode)], [150 kW drive, whole drive loop at 20 L/min (DOE flow cap lifted, Δp limit kept); *60 s*, the motor's rated peak time (cooling side alone ≈ 17 min at 40 °C, @total-turbo-time)],
    [Inverter], [jet-fed gyroid `jetc` on Cu package E (@total-inv)],
    [Battery], [BYD Short Blade 2.0, 200S1P, `4 × 51` Z/U immersion manifold (@total-batt)],
    [Heat loads (inv / motor / battery)], [1.12 / 2.75 / 1.21 kW at 55 kW; 2.04 / 5.00 / 4.00 kW at 100 kW; 3.06 / 7.50 / 1.21 kW at 150 kW (battery at 1.25 × the begin-of-life DCIR, D65)],
    [Sizing point (100 kW, 40 °C)], [radiator 4.83 kW, chiller 6.29 kW (43 % less than without the split), split $x$ = 0.40; radiator $U A$ 179 W/K at its 4.0 L/min (D66)],
    [Pump (drive)], [variable speed: 10 L/min at 39.4--51.3 kPa, 14.6--19.0 W; turbo 20 L/min at 123.6--133.1 kPa, 92--99 W (filter and valves included, D69); cold start 6.2 L/min at 140 kPa outlet, motor spray held at 13.8 kPa, chiller branch open with the chiller off (D75)],
    [Inverter $T_(j,"max")$], [129.9 °C (100 kW); 162.0 °C at 150 kW and 10 L/min: the DOE 150 kW / 30 s peak is met at the DOE flow cap within the 175 °C absolute limit (the inverter is steady within ≈ 2 s, [O17]), above our 150 °C target (@total-split) → 140.1 °C with the turbo flow of 20 L/min, our extension beyond DOE (@total-turbo)],
    [Power chain (100 kW, 40 °C)], [battery $P_"elec"$ 104.9 kW (106.4 kW with cabin A/C) → shaft $P_"mech"$ 95.0 kW: 0.906 (0.893) (@total-power)],
    [Integrated vs separate (D54, @app-separate)], [integrated: 4 parts fewer, 6.7 kg lighter (D69/D70 part list, 6 L tank), inverter 10.8--28.2 K cooler on a 40 °C day; auxiliary power +0.57 to +1.76 kW on a 40 °C day, +0.05 / +0.06 kW at 25 °C (55 / 100 kW; minor)],
  ),
  caption: [The loop as it stands (`results/phase1/total_design_deprecated/phase2_loop.json`, `results/phase1/total_design_deprecated/separate_baseline.json`, rerun 11-29 with D65/D66).],
)
#figure(image("../../../figs/phase1/total_design_deprecated/fig20_loop_pid_bypass.png", width: 100%),
  caption: [Integrated AC-110 loop (P&ID). Solid: drive mode at the sizing point (100 kW treated as steady, 40 °C ambient), with the small parts (orange: tank T, strainer F1, filter F2, relief V4, split valve V1, radiator bypass V3; D69/D70). Dashed blue: stationary 4.8 C fast charge, Track 1 (80--120 L/min): own fast-charge HX cooled by station water-glycol, two normally-closed V2 (D67, D71, D73); Track 2 (HX at the charger) is described in the text. The drive chiller is not in the fast-charge path. Rendered by `tools/make_tikz_figs.py` from `results/phase1/total_design_deprecated/phase2_loop.json`.],
) <fig-pid>

== Key assumptions and open items
<total-key>
The numbers in this file rest on the assumptions below. *Bold* = the ones that move a sizing result; the full index with
status is @total-so-index.

#figure(
  table(columns: (1.1fr, 1.6fr, 1.7fr, 1fr),
    [Assumption [label]], [Value used], [What it moves], [How it gets closed],
    [*Radiator $U A$* [S9]], [*300 W/K at 10 L/min* (HYDAC catalogue), ∝ $dot(V)^(0.565)$ below (extrapolated, D66)], [*chiller size*: $U A_10$ 250 → 6.67 kW, 500 → 5.26 kW (6.29 kW basis)], [bench test with AC-110 (request B14)],
    [*Motor efficiency* [S3]], [*0.95*], [*sizing point*: 0.93--0.94 needs a second cooler ([O8])], [motor loss map],
    [*Drive layout* [S35]], [*rear-wheel drive*: one motor + one inverter take the whole drive power], [*motor branch*: an AWD layout would split it into two parallel branches at ≈ half the flow each (worse [O20]) and add a second inverter], [vehicle choice],
    [*Battery heat* (D65)], [*1.25 × begin-of-life DCIR* (0.65 mΩ) in every mode], [chiller +0.57 kW against BOL], [SB 2.0 aged-cell data],
    [*Chiller* [S11, S13, S15]], [*COP 2.5 / 3.5* (40 / 25 °C), outlet ≥ 15 °C, *AC-110 Δp 30 kPa at 10 L/min* (60 at 20)], [compressor power (aux); the Δp is the *largest turbo-head term* (≈ 47 of 133 kPa at the 15.8 L/min chiller-branch flow, 40 °C)], [Valeo AC-110 rating (B16); refrigerant cycle model],
    [*Cold battery resistance* [S28]], [*×4.33* the 25 °C DCIR (Wu 2021, other cell)], [warm-up 45 min (×1: 85 min)], [SB 2.0 cold pulse data],
    [Cabin loads [S26, S27]], [A/C 1.5 kW at 40 °C; heating 3.7 kW at −20 °C], [power chain, cold start], [--],
    [Pump efficiency [S16]], [0.45], [pump power (< 1--2 % of the compressor)], [pump curve (D62)],
    [Pipes [S14]], [6 m of 16 mm ID], [Δp 6--29 kPa], [layout],
    [*Fast-charge station coolant*], [*water-glycol ≤ 20 °C, 100 L/min* (Track 1); Track 2 supplies AC-110 at 20 °C], [*Track 1 HX size*: 25 plates at 100 L/min, ≈ 65 at 60 L/min (D71)], [no standard (B15)],
    [*Track 1 HX frame*], [*light frame 2.5 kg* on the B427-type plate pack (≈ 17 kg; industrial B427 45 kg)], [on-board mass, driving penalty (D73)], [SWEP / automotive BPHE (B18)],
    [Driving penalty per kg], [2.6--4.2 W/kg (C#sub[rr] 0.010, WLTC PKE 0.35 m/s², regen 60 % / none)], [V2 and fast-charge track choice (D71, D73)], [vehicle mass and road load],
    [Part masses [S22]], [Rheinmetall valves 0.5 kg each (not published); others from datasheets], [D54 mass (both designs alike)], [B17],
    [*Seal compatibility*], [*FKM / HNBR* (and fluorosilicone for V5) assumed compatible with AC-110 (datasheet "yes", no list)], [every valve, filter and coupling], [AmpCool list or soak test],
  ),
  caption: [Assumptions that the results depend on.],
) <tab-key-assumptions>

#figure(
  table(columns: (1.3fr, 1.8fr, 1fr),
    [Open item], [What it blocks], [Source / owner],
    [*Chiller AC-110 capacity and Δp* (6--16 L/min, 15--50 °C)], [chiller rating ≥ 6.5 kW in oil; turbo pump head], [Valeo (B16)],
    [*Radiator $U A$ with AC-110* at 1.5--10 L/min], [sizing point, split $x$], [bench (B14)],
    [*Motor loss map and thermal limit*; branch flow below the 8 L/min rating ([O8], [O20])], [motor efficiency, *turbo duration* (D60)], [motor maker / team],
    [*Fast-charge Track 1 HX*: light frame, SWEP selection for AC-110; *eP80 curve at 120 L/min*], [on-board mass; the 200 kPa budget], [SWEP, MAHLE (B18)],
    [*Fast-charge Track 2*: AC-110 moisture / particle / conductivity limits; charger interface], [whether the dielectric may leave the vehicle], [AmpCool; no standard (B15)],
    [Valve masses, AC-110 seals, V3 part number with fail-safe "through the radiator"], [D54 mass; seal choice], [Rheinmetall (B17)],
    [*Cold start*: LFP power limit at −20 °C; inverter $T_j$ at 2.07 L/min per module in 170 cSt oil], [the 55 kW cold point], [cell data; module CFD],
    [Inverter `jetc` inlet-temperature slope ([O6])], [$T_j$ at off-design inlets], [CFD (ours)],
    [Hot-day strategy ([O14])], [aux-power gap to the separate loops on hot days], [ours],
    [Charging/drive pump confirmation (D62 provisional; Concentric 200 at 20 L/min, 133 kPa)], [turbo mode], [Concentric],
    [*Brief: reliability and single point of failure* (FMEA of pump, leak, valve, clogging, fluid degradation; the integrated loop's one pump and one fluid serve all three components)], [brief "신뢰성" criterion; integrated vs separate], [ours (@total-review2)],
    [*Brief: fluid compatibility and fault isolation* (cells, motor windings/insulation, inverter package and seals; leakage, moisture, contamination, degradation)], [brief item 4], [ours + AmpCool],
    [#strike[Brief: mode / control table] done 11-30 (@tab-modes, @tab-control); still open: the *separate-baseline schematic* at the detail of @fig-pid and the [P] points of @tab-control], [brief item 1], [ours],
    [*Brief: cost and volume*, and *temperature uniformity*, integrated vs separate (part sizes, masses and public prices collected 11-30, @tab-dims; the comparison itself is open)], [brief item 5], [ours; supplier quotes],
    [Serviceability], [the Das evaluation frame], [--],
    [Professor: may the 30 s peak be treated as a transient?], [the 100 kW sizing point], [professor],
  ),
  caption: [Open items, most consequential first (details in @total-next, @total-cold-open).],
) <tab-key-open>

== Terms used in this file
<total-terms>
Our own labels, for readers who do not have `steps.md`:

#figure(
  table(columns: (0.9fr, 3fr),
    [Term], [Meaning],
    [D#sub[n] (e.g. D54)], [Decision number _n_ in the project decision table (`steps.md`). The ones used here: *D44--D46* Phase 2 prototype loop (architecture, battery first, inverter F-2); *D51/D52* radiator $U A$ = 300 W/K taken from a real catalogue; *D53* motor spray cooling, Δp model, 150 kW case; *D54* separate-loop baseline (the same parts in two loops) compared against the integrated loop; *D57* five review papers read, no numbers carried over; *D58* battery = BYD Short Blade 2.0 + fast-charge bypass; *D59* inverter = jet-fed gyroid `jetc`; *D65* battery heat at 1.25 × the begin-of-life DCIR in every mode; *D66* radiator $U A$ scaled with its branch flow (catalogue trend); *D67* fast-charge heat to an external cooler at the charger.],
    [[S#sub[n]] / [O#sub[n]]], [Assumption / observation number _n_ of the Phase 2 process record. Full list with status in @total-so-index.],
    [AC-110], [AmpCool AC-110 #cite(<ampcool>), the dielectric (electrically insulating) coolant used in the whole loop.],
    [WEG], [Water--ethylene glycol 50/50, the conventional coolant (comparison only).],
    [F-2], [Gyroid lattice heat sink (a triply periodic minimal surface) with a 2.5 mm unit cell, so passages meet the DOE 1 mm particle rule #cite(<doe2017>). "F-1" = the published 1.6 mm cell #cite(<kemerli2025>), which breaks the rule.],
    [`jetc`, `par`], [Feeds of the F-2 lattice. `jetc` = jet-fed: a 1 mm slot in the cover over each die jets coolant into the lattice, and the lattice under the slot is cleared ("c"). `par` = parallel-fed: coolant enters at one end and flows along the module (the Phase 1 F-2). `jet` = slot without clearing.],
    [Cold start], [−20 °C start with the radiator bypassed (V3) and the chiller branch open but the chiller off (D75); drive and battery heat warm the pack (@total-cold).],
    [Turbo mode], [Our scenario (user 11-25): 150 kW drive for longer than the DOE 30 s peak (60 s, the motor's rated peak time, D74); only the DOE coolant-flow cap of 10 L/min is lifted (20 L/min), the 13.8 kPa Δp limit is kept.],
    [Flow-capped / Δp-capped], [Which limit sets the operating point when heat sinks are compared: a fixed flow (DOE 10 L/min) or a fixed pressure drop / pump power. The best inverter feed depends on it (@total-turbo).],
    [E (package E)], [Ceramic-free package: SiC dies sintered on a 3 mm Cu spreader that the coolant touches directly. Only possible with a dielectric coolant.],
    [A + E], [Design A (staggered circular pin fins) on package E; the conventional-manufacturing fallback for the inverter.],
    [c16 / c24], [CFD mesh levels: 16 or 24 cells per 2.5 mm gyroid cell (standard / fine).],
    [SB 2.0, 200S1P], [BYD Short Blade 2.0 LFP cell; 200 cells in series, 1 in parallel.],
    [Z/U manifold, $a$, $A$], [Battery coolant distribution: Z-type rows (inlet and outlet at opposite ends) in a U-type pack (pack inlet and outlet on the same side). $a$ = row header size, $A$ = main header size.],
    [$x$ (split ratio)], [Fraction of the 10 L/min loop flow sent through motor + radiator; the rest $(1 - x)$ bypasses to the chiller.],
    [Cases `peak` / `cont` / `p150`], [100 kW drive treated as steady (DOE 2017 peak #cite(<doe2017>)) / 55 kW continuous / 150 kW drive (DOE 2024 peak #cite(<doe2024>)) with the battery at its continuous heat.],
    [Sizing point], [`peak` at 40 °C ambient: the point that sets the chiller size.],
    [Aux. power], [Auxiliary power = compressor + pump(s) + radiator fan (0.3 kW); in @total-power pump and fan include the DC/DC loss.],
    [$P_"elec"$, $P_"mech"$, $P_"cab"$], [Battery terminal power for drive + thermal aux; motor shaft power; cabin A/C electrical power (@total-power).],
    [FC, 4.8 C], [Fast charge; 4.8 C = the charge rate of the USABC target: 80 % of usable energy in 10 min at 30 °C #cite(<usabc2025>).],
    [PR1/PR2/PR3], [Progress-review talks (11-10, 11-16, 11-24).],
  ),
  caption: [Own terminology.],
)

= Literature added 2026-11-20: two system-level reviews
<total-lit>
#figure(
  table(columns: (1.4fr, 0.6fr, 2fr, 0.8fr),
    [Paper], [Type], [Scope], [Weight for us],
    [Esen & Shabaneh 2026 #cite(<esen2026>), open access], [system-level review, 65 studies 2015--2025],
      [air/liquid/hybrid/PCM BTMS, refrigerant-based and heat-pump architectures, low-GWP refrigerants, PTC and cold-climate preheating, waste-heat recovery, MPC; tables of COP, range gain, PTC share and test conditions], [high (context, architecture, cold climate)],
    [Das, Rawat & Saini 2026 #cite(<das2026>), open access], [narrative review (small EVs)],
      [BTMS metrics (ΔT_max, specific cooling power, energy-consumption ratio), typical $h$ and PCM data, a weighted decision matrix with "integration penalties", certification standards], [medium (evaluation frame, standards)],
  ),
  caption: [The two system-level reviews. The three battery reviews are read in `report/phase1/battery/battery_notes.typ`. Abbreviations: BTMS battery thermal management system; ITMS integrated thermal management system; PCM phase-change material; PTC positive-temperature-coefficient electric heater; WHR waste-heat recovery; MPC model-predictive control; MT/LT moderate/low-temperature coolant loops.],
)

#note[*How much to trust them.*
- Both are reviews. Esen's numbers are harmonised from other papers (vehicle tests, simulations and rigs mixed).
- Most of Esen's ITMS gains are for _heating_ (cabin + battery) in cold weather: outside the brief (cabin) and outside our
  operating points (25/40 °C).
- Das' decision matrix and penalty sheet sit in its supplementary spreadsheet, not in the paper.
- Use: architecture, evaluation frame, open items. Not design numbers.]

== Ideas the reviews raise
<total-ideas>
#figure(
  table(columns: (0.8fr, 2fr, 1.2fr),
    [Idea], [What the reviews say (their numbers)], [Caveat],
    [Four battery-cooling architectures (Esen Fig. 12)], [(a) cabin air, (b) secondary-loop liquid with a chiller, (c) radiator liquid loop, (d) direct refrigerant two-phase plate; plus PCM, heat pipe and TEC as passive or add-on means], [classification only],
    [Secondary-loop pre-cooling (Esen, Chang)], [refrigerant loop (compressor, condenser, chiller) + coolant loop (pump, cold plate) joined by a three-way valve; up to 4 kW; pre-cool on grid power before driving], [battery only],
    [MT/LT multi-loop ITMS (Esen Fig. 26)], [moderate- and low-temperature coolant circuits with the HVAC, for display unit, power system, battery and power electronics], [schematic],
    [Integrated vs separate systems (Esen, Zhou)], [one optimised cabin + battery system: 30 % better energy efficiency, 25 % lower peak power than separate systems (transient driving)], [includes cabin; control-optimised],
    [Waste-heat recovery (WHR)], [motor/power-electronics heat to battery or cabin: heating capacity +28 %, energy −14.7 to −22.5 %; motor-and-controller WHR cuts cabin PTC energy 36--69 %, battery PTC 9--18 % (He); +720 W heat, COP +14 % at −10 °C (Ma)], [cold weather],
    [PTC share and range], [PTC heaters up to 40 % of integrated-system energy at −10 °C (Ma); range +4--33 % with a heat pump, +15--18 % at −10 °C (Chowdhury), +17 % with preheating (Titov)], [vehicle level],
    [Low-GWP refrigerants (Esen Table 6)], [R1234yf (GWP < 1, ≈ 10 % less cooling capacity than R134a), R290 (GWP 3, flammable, 15 % lower $Delta p$ than R1234yf in a plate HX), R744 (25 % more heating capacity and COP in cold climates), R152a (flammable)], [see `report/phase1/cooling/cooling_notes.typ`],
    [Cold-climate fluid behaviour (Das)], [viscosity of glycol and dielectric coolants rises sharply below zero: more pump power, worse flow uniformity, local freezing at cold inlets; low-viscosity dielectrics or preheating as remedies], [qualitative],
    [Evaluation metrics (Das)], [cell spread ΔT_max (< 5 K), specific cooling power (W/kg), energy-consumption ratio (% of system energy used for cooling)], [definitions loose],
    [Decision matrix with integration penalties (Das)], [normalised scores for forced air, liquid, direct refrigerant, immersion, PCM hybrid against cost, climate zone, energy density; penalties for mass, volume, parasitic power, complexity, serviceability; editable weights], [in supplementary data],
    [Certification (Das Table 2)], [UNECE R100 (propagation delayed > 5 min), GB 38031-2020 (no propagation), ISO 6469-3 (dielectric strength, isolation of coolant/BTMS), UL 2580 / SAE J2929], [battery-centred],
    [Control (both)], [MPC and learned controllers reduce preheating time 40--55 % and auxiliary energy 15--30 % (Esen abstract)], [control, not sizing],
  ),
  caption: [Ideas in Esen 2026 #cite(<esen2026>) and Das 2026 #cite(<das2026>) that bear on the total design. Names in brackets (Chang, Zhou, He, Ma, Chowdhury, Titov) are the studies Esen reviews; not read by us.],
)

= How our loop compares
<total-compare>
== Architecture
<total-arch>
- Our loop = Esen's #cite(<esen2026>) (b) secondary coolant loop with a chiller and three-way valve + (c) radiator branch, in *one
  dielectric fluid that also cools the inverter and motor*.
- The refrigerant stays in its own loop (brief requirement; Esen's Figs. 18--21 show the same separation).
- The split valve (hot motor stream → radiator, the rest → chiller) gives two temperature levels in one fluid: close to
  Esen's MT/LT idea, without a second coolant circuit.
- No review uses one dielectric fluid for battery immersion _and_ the drive unit. That step is our own.

== Integrated vs separate
<total-integrated-short>
The separate-loop baseline (D54) and why its verdict differs from the reviews are in @app-separate. In short: the
integrated loop keeps the inverter 10.8--28.2 K cooler and saves 4 parts and 6.7 kg, but needs 0.57--1.76 kW more
auxiliary power on a 40 °C day, because the chiller then pumps drive heat as well as battery heat. The reviews' 30 %
gain #cite(<esen2026>) comes from using drive heat in cold weather, which our warm operating points do not contain.

== What changes
<total-changes>
- *Design: nothing yet.* The architecture is the reviews' secondary-loop architecture with one fluid for all three parts.
- *Report text:* state the integrated-vs-separate result per ambient temperature, including the 150 kW / 25 °C penalty;
  explain that the literature gain comes from heat use in cold weather.
- *New open items:* volume and serviceability in D54; a weighted Phase 2 matrix. The cold operating point raised by the
  reviews is now computed in @total-cold.
- *Citations:* Esen 2026 #cite(<esen2026>) for architecture classes, WHR and cold climate; Das 2026 #cite(<das2026>) for evaluation metrics and certification.
  No numeric gains carried over.

= Final decision for each component
<total-components>
One block per part of the assembly. *Decided* parts give the final figure and the spec. *TBD* parts give the minimum
requirement the loop puts on them (from @total-loop) and a reference model to size around.

#figure(
  table(columns: (0.9fr, 0.6fr, 1.8fr, 1.6fr),
    [Component], [Status], [Decision / reference model], [Key requirement or spec],
    [Inverter heat sink], [*decided* (D59)], [jet-fed gyroid `jetc` on package E; fallback A + E], [$T_j$ 152.5 °C at 65 °C inlet; 4.66 kPa at 10 L/min; core 3.06 kPa at 20 L/min (turbo)],
    [Battery pack + manifold], [*decided* (D58)], [BYD SB 2.0 200S1P, `4 × 51` Z/U immersion], [89.70 kWh; 0.27 kPa at 10 L/min; 24.7 kPa at 120 L/min],
    [Motor cooling], [*reference decided* (D64); low flow open ([O20])], [BorgWarner HVH250-090 oil-cooled; alternatives YASA P400 R, Hyundai E-GMP 168 kW; AC-110 end-winding spray (D53)], [2.75/5.00/7.50 kW; inlet ≤ 85 °C (motor ≤ 90 °C); Δp ≤ 13.8 kPa; motor rated at ≥ 8 L/min, branch gives 1.5--5.9 L/min (drive), 4.2--5.8 L/min (turbo)],
    [Drive pump], [*decided* (D62)], [Concentric 200 Series e-OP (1.5 kg, wet rotor, −30 to +120 °C); backup EMP OP80], [10 L/min at ≤ 51.3 kPa; 20 L/min at ≤ 133.1 kPa (turbo, variant to confirm); −20 °C warm-up: 6.2 L/min at 140 kPa outlet (speed-limited for the motor spray, D75)],
    [Charging pump], [provisional (D62)], [MAHLE eP80 (1.3--1.6 kg, immersion-oil rated); backup Concentric 600W], [80--120 L/min; Track 1 (D71/D73): 108.3 kPa without the fast-charge HX at 120 L/min (battery, 32 mm lines, 2 × V2 normally closed, strainer) → HX ≤ 91.7 kPa (2-pass B427-type pack needs 78.9). Track 2 (HX at the charger): no charging pump on board],
    [Radiator], [*decided baseline* (D63)], [HYDAC OK-ELD 4.5 (oil-native bar-and-plate, 22 kg, 0.30 kW fan); production upgrade: automotive bar-and-plate oil core (≈ 5--8 kg)], [$U A$ 300 W/K at 10 L/min, ∝ $dot(V)^(0.565)$ (D66: 103--223 W/K at 1.5--5.9 L/min); 2.39--8.55 kW; Δp ≤ 5 kPa at 10 L/min],
    [Chiller (drive)], [*decided* (D68)], [*Valeo battery chiller*, R-1234yf, plug-type e-valve, ≈ 8--10 kW glycol class (family 4--20 kW); AC-110 rating from Valeo; rejected: eBTM 2.0 (own compressor)], [≥ 6.5 kW (6.29 kW at the sizing point, 6.27 kW in a short turbo); outlet ≥ 15 °C],
    [Fast-charge cooling], [*decided, two tracks* (D67, D71, D73)], [*Track 1* (baseline): on-board AC-110 / station water-glycol brazed-plate HX, SWEP B427-type plate pack (2-pass, 25 plates) in a light frame ≈ 17 kg, + dry-break couplings; *Track 2* (advanced): HX, pump and fluid conditioning at the charger, the vehicle's AC-110 loops out (`report/phase1/cooling/cooling_notes.typ`, D73)], [30--45 kW mean, 56--61 kW end of charge; core 62.6 °C (Track 1, 30 °C inlet) / 52.7 °C (Track 2, 20 °C inlet, CFD) ≤ 65 °C],
    [Valves, tank, filter, pipes], [*decided* (D69, D70, D71)], [Rheinmetall proportional coolant valve (split); FC isolation (Track 1): 2 × Rheinmetall 2-way ultra-high-flow poppet valves, normally closed, no check valve V5 (D71); radiator bypass: Rheinmetall 3-way switching valve with position feedback, fail-safe through the radiator (D70); relief 1.7 bar; HYDAC LF 30 filter, 10 µm; 6 L vented tank (D75); `report/phase1/small_parts/small_parts_notes.typ`], [split valve $x$ 0.15--0.59 (drive), 0.21--0.29 (turbo); FC isolation valves; filter 12--13 kPa at 10 L/min, 34 kPa at 20 L/min; short 20 mm suction line (pump inlet ≥ −0.3 bar at −20 °C); relief ≤ 170 kPa (DOE inlet ≤ 25 psi); FC lines 32 mm],
  ),
  caption: [Parts list of the integrated loop.],
) <tab-parts>

#heading(level: 4, numbering: none, outlined: false)[Dimensions, mass and cost (11-30)]
Labels: [DS] datasheet in `refs/datasheets/`; [N] our notes/results; [C] computed here; [A] assumed (D54 model,
`calc/phase1/total_design_deprecated/separate_baseline.py`); [E] estimated here, *TBD* until a supplier figure or a design replaces it; [W] web price
(retail or distributor list, single unit, USD, read 2026-11-30; not an OEM volume price). The cost column is the first
step towards the cost comparison of brief item 5; the integrated-vs-separate cost estimate is the next step.

#figure(
  table(columns: (0.95fr, 1.05fr, 1.55fr, 1.15fr, 0.95fr, 1.2fr),
    [Component], [Model], [Dimensions [mm]], [Mass [kg]], [Cost (single unit)], [Source / note],
    [Inverter heat sink (× 3 modules)], [`jetc` on Cu package E], [per module: Cu spreader 30 × 34 × 3, gyroid 4 high → core 30 × 34 × 7], [Cu ≈ 0.040 per module, ≈ 0.12 for three [C]], [*TBD*], [[N] geometry; [C] spreader 27.4 g + lattice 4.08 cm³ × mean solid fraction 0.35 × 8.96 g/cm³ = 12.8 g],
    [Inverter cover + manifold], [Al cover, one 1 mm slot per die; manifold feeding 3 modules (concept)], [cover 30 × 34 × 2 per module; manifold ≈ 120 × 60 × 25 envelope [E, *TBD*]], [cover 0.006 each; manifold ≈ 0.29 [E, *TBD*] → inverter cooling ≈ 0.43 [E, *TBD*]], [*TBD*], [[E] Al 2.70 g/cm³; manifold with 40 % internal passages (assumed)],
    [Battery cells], [BYD Short Blade 2.0, 200S1P], [cell 429 × 126 × 20; 4 rows × 50 cells], [cell 2.48; *cells 496.0*], [*TBD*], [[N] @total-batt],
    [Battery enclosure + manifold], [Al tray, lid and side walls; headers inside], [outer ≈ 1 130 × 1 830 × 175 (cells 126 + row headers 2 × 20 + slot plate 1 + walls) [E, *TBD*]], [enclosure ≈ 46 [E, *TBD*]; manifold oil 8.06 L = 6.54 [N]], [*TBD*], [[E] Al floor 3 mm (16.5 kg) + lid 2 mm (11.0) + side walls 3 mm (8.1) = 35.6 kg × 1.3 for frame, stiffeners, header tubes; walls need only ≈ 30 kPa (T3)],
    [Motor], [BorgWarner (Remy) HVH250-090, oil-cooled, housed], [*310.3 high (incl. connector box) × 276.5 long (incl. 39.4 shaft)*; body 206.0; pilot Ø 180; bolt circle Ø 215], [*48.3 housed* (BorgWarner); 49 assembly / 34 cartridge (Remy)], [≈ 2 199 [W] for an AM Racing AMR 250-90 (built on the Remy 250-90 cartridge); HVH250 by quote], [[DS] `Remy_HVH250-090-SOM_DataSheet.pdf` p. 1 drawing; `BorgWarner_HVH250_ProductSheet.pdf`],
    [Drive pump], [Concentric 200 Series e-OP], [127 (only dimension on the drawing; envelope *TBD*)], [*1.5*], [quote → *TBD*], [[DS]],
    [Charging pump (Track 1)], [MAHLE eP80], [not published → *TBD*], [*1.3--1.6*], [quote → *TBD*], [[DS] product page],
    [Radiator + fan], [HYDAC OK-ELD 4.5], [*454 × 227 × 602* (A × B × C)], [*22.0* dry; 5.2 L oil], [≈ 2 137 [W] list (ELD4.5 24 V variant, motion.com; code not identical)], [[DS] catalogue E 5.805 p. 8],
    [Drive chiller], [Valeo battery chiller, R-1234yf, 8--10 kW glycol class], [*plate 132.8 × 62* (Valeo); stack height ≈ 70--110 [E, *TBD*]#super[1]], [≈ 2.0--3.2 [E, *TBD*]#super[1]], [≈ 542 [W] production battery plate chiller (Mopar BTMS, Fiat 500e; class reference) → *TBD*#super[1]], [[DS] Valeo page; team survey of 8--15 kW plate chillers (11-16)],
    [Fast-charge HX (Track 1)], [SWEP B427-type, 2-pass, 25 plates], [industrial B427 694 × 304; plate-pack depth 36 + 2.29 × 25 = *93*], [industrial frame 30.52 + 0.59 × 25 = *45.3*; light frame *≈ 17* (plates 14.8 + frame 2.5 [A])], [quote → *TBD*], [[DS] SWEP datasheet; [N] D73],
    [V1 split valve], [Rheinmetall proportional], [not published → *TBD*], [0.5 [A]], [quote → *TBD*], [request B17],
    [V2 (× 2), NC], [Rheinmetall 2-way ultra-high-flow poppet], [ports up to Ø 30; body *TBD*], [*TBD* (common part)], [quote → *TBD*], [[DS] product page],
    [V3 radiator bypass], [Rheinmetall 3-way switching, High Flow CSV], [not published → *TBD*], [0.5 [A]], [quote → *TBD*], [D70],
    [V4 relief / F1 strainer], [cartridge 1.7 bar / per Concentric], [--], [0.2 / 0.2 [A]], [*TBD*], [D54 model],
    [F2 filter], [HYDAC LF 30, 10 µm], [envelope ≈ 69 × 123 × 156 (largest values in the LF 30 row; columns to confirm on the drawing)], [*0.82* with element], [≈ 342--408 [W] (LF 30 inline assemblies, motion.com; list 393--490)], [[DS] p. E13],
    [F3 FC strainer, couplings], [DN32 basket ≈ 0.5 mm; ISO 16028-type DN25], [models not selected → *TBD*], [*TBD*], [*TBD*], [--],
    [Tank], [custom 6 L, vented], [shape free (6 L)], [1.2 [A]], [*TBD*], [D54 model; T1],
    [Lines], [drive 16 mm ID hose 6 m; suction 20 mm ≤ 0.5 m; FC 32 mm Al ≈ 3 m], [as listed], [drive hose 2.4 [A]], [*TBD*], [[S14], T1],
    [Coolant AC-110], [--], [drive loop 39.3 L; + FC Track 1 branch 7.8 L = 47.1 L], [*31.7* (drive loop)], [*TBD* (price per litre)], [[N] `results/phase1/total_design_deprecated/separate_baseline.json`],
  ),
  caption: [Dimensions, mass and cost of each component. #super[1] The chiller's height, mass and cost are typical plate-chiller class values (Valeo publishes only the plate size): *TBD* until Valeo rates the unit for AC-110 (request B16).],
) <tab-dims>

- *Check:* own loop parts in D54: pump 1.5 + V1 0.5 + V3 0.5 + V4 0.2 + F1 0.2 + F2 0.82 + tank 1.2 + hose 2.4 = 7.32 kg; plus
  coolant 31.7 kg = 39.0 kg = the D54 integrated total ✓ (@app-separate). The new estimates (pack enclosure, inverter
  manifold) are not in D54, because both designs carry them alike.
- *Motor drawing:* 276.5 overall, 206.0 body, 39.4 and 4.0 at the shaft end; how the remaining 27.1 mm splits could not
  be read, so only the overall length is used. The drawing gives no overall width.
- *Mass, largest first:* cells 496 (not a cooling part) ≫ motor 48 ≈ battery enclosure ≈ 46 (est.) > coolant 32 >
  radiator 22 > fast-charge HX 17 (Track 1 only) > valves, pumps, filter, tank, hoses ≈ 7 > chiller ≈ 2--3 > inverter
  cooling ≈ 0.4 (est.).
- *Prices* (2026-11-30): HYDAC ELD4.5 and LF 30 on motion.com; Mopar BTMS plate chiller on finditparts.com; AM Racing
  AMR 250-90 on ebay.com (item 127029504060). Concentric, MAHLE, SWEP, Rheinmetall and BorgWarner parts are sold by quote only.

== Inverter: jet-fed gyroid (`jetc`) on package E
<total-inv>
#done[D59 (user, 11-24). Details: `report/phase1/inverter/inverter_report.typ` §4--§5 and its CFD appendix. Layout views (Osman-style isometric, top view, section): @total-inv-views.]

#figure(image("../inverter/figs/cfd_cases/mod_jetc_q3.33_iso.png", width: 62%),
  caption: [Jet-fed gyroid lattice at the design flow (3.33 L/min per module, 65 °C inlet), coloured by wall temperature; height stretched for visibility. Die cuts and slot views: `report/phase1/inverter/inverter_report.typ` §4. Module CFD, `results/phase1/inverter/cfd_module.json`.],
) <fig-inv>

#figure(
  table(columns: (1.2fr, 2fr),
    [Item], [Spec],
    [Lattice], [gyroid F-2, unit cell $a$ = 2.5 mm, porosity graded 0.5 → 0.8, height 4 mm; additively manufactured Cu],
    [Feed], [one 1 mm slot per die in the cover; lattice cleared under the slot to 1 mm above the base; outlets at the module ends],
    [Package], [E: 3 mm Cu spreader, SiC dies sintered (Ag, 50 µm), no ceramic layer],
    [Module], [six 5 × 5 mm SiC dies; 113 W each at 100 kW (170 W at 150 kW)],
    [Inverter], [3 modules in parallel, 3.33 L/min each = 10 L/min (DOE limit)],
    [$T_(j,"max")$ at 65 °C inlet, 100 kW], [152.5 °C (fine mesh c24); 160.0 °C (standard c16)],
    [$T_(j,"max")$ in the loop], [81.5 °C (55 kW), 129.9 °C (100 kW), 162.0 °C (150 kW at 10 L/min, above the 150 °C target); 140.1 °C at 150 kW with the turbo flow 20 L/min (`mod_jetc_q6.67_c24`)],
    [Δp], [core 0.86 kPa + 3.8 kPa manifold reserve = 4.66 kPa at 10 L/min (DOE ≤ 13.8 kPa); core 3.06 kPa at 20 L/min],
    [Why `jetc`, not `par`], [at the fixed 10 L/min `par` is ≈ 9 K cooler (c16); `jetc` wins whenever Δp or pump power is the limit, i.e. in turbo mode (@total-turbo)],
    [Fallback], [A + E (staggered pins, conventional machining), 162.7 °C / 1.35 kPa at 3.33 L/min (c16)],
  ),
  caption: [Inverter spec (`calc/phase1/total_design_deprecated/phase2_loop.py` constants `DP_INV_CORE`, `TJ_F2_65`).],
)

=== Layout views and package basis (geometry reference)
<total-inv-views>
For readers new to the design: where the coolant enters and leaves, and how the module sits in the inverter. @fig-td-jetc-views
follows the three views of Osman et al. 2024 #cite(<osman2024>), Fig. 2: isometric view of the manifold, top view, section through the
fluid bath. The module (Cu 30 × 34 × 3 mm, six 5 × 5 mm dies, F-2 gyroid 4 mm, 1 mm slots, outlet strips) is the CFD
geometry of `tools/phase1/inverter/cfd_case_module.py` (`jetc`); section (c) is the same gyroid level set at y = 17 mm. Manifold
body, headers, risers and module pitch are a concept only (not designed; Δp budget: 3.8 kPa reserve at 10 L/min, ≤ 10.7 kPa
at 20 L/min in turbo). @fig-td-pkgE-basis is the basis of our package (it replaces the Phase 1 Osman/DBC basis figure):
the inverter in the integrated loop, the module top view, the ceramic-free Cu stack (package E) and the per-die resistance
chain at the design point (19.36 mm²K/W → T#sub[j] 152.5 °C, fine-mesh CFD at 3.33 L/min per module, 65 °C).

#figure(image("../../../figs/phase1/inverter/fig23_jetc_views.png", width: 100%),
  caption: [Selected design `jetc` (F-2 + E) after Osman et al. 2024, Fig. 2: (a) isometric view of three modules fed in
  parallel, (b) top view of one module layer, (c) section A--A through the middle dies. `tools/phase1/inverter/make_jetc_views_fig.py`.],
) <fig-td-jetc-views>

#figure(image("../../../figs/phase1/inverter/fig24_pkgE_basis.png", width: 100%),
  caption: [Basis of the selected package: (a) inverter boundary in the integrated AC-110 loop and design limits, (b) module
  top view with slots and outlet strips, (c) ceramic-free Cu stack (package E) with the F-2 gyroid, (d) per-die resistance
  chain (die and sinter 1-D, rest from the module CFD `mod_jetc_q3.33_c24`). `tools/phase1/inverter/make_pkgE_basis_fig.py`.],
) <fig-td-pkgE-basis>

== Battery: BYD Short Blade 2.0, 200S1P, `4 × 51` Z/U immersion manifold
<total-batt>
#done[D58 (user, 11-23). Details: `report/phase1/battery/battery_notes.typ` §1--§2.]

#figure(image("../battery/figs/sb2_row_geometry.png", width: 78%),
  caption: [One pack row (schematic, `tools/phase1/battery/make_sb2_row_geometry_fig.py`): cells stand in a row with 2 mm gaps; each gap is fed by one 1.5 × 1.5 mm slot from the row supply header below and drains to the row return header above. Four such rows share the main headers.],
) <fig-batt-row>

#figure(
  table(columns: (1.2fr, 2fr),
    [Item], [Spec],
    [Cell], [BYD Short Blade 2.0 (LFP) #cite(<byd2026>) #cite(<batemo_blade2>), 429 × 126 × 20 mm, 3.25 V (conservative data tier), DCIR 0.65 mΩ (begin of life; 1.25× used)],
    [Pack], [200S1P, 650 V nominal, 89.70 kWh, 496 kg, 704.3 kJ/K],
    [Layout], [4 rows × 50 cells, 204 gaps of 2 mm; floor footprint 1.12 × 1.82 m],
    [Manifold], [Z rows / U pack; row headers $a$ = 20 mm, main headers $A$ = 35 mm (8.06 L AC-110); slots 1.5 × 1.5 mm in a 1 mm plate],
    [Drive mode (10 L/min)], [heat 1.21 / 4.00 / 9.01 kW (55 / 100 / 150 kW; 1.25 × BOL DCIR, D65); Δp 0.27 kPa],
    [Fast charge (4.8 C, 10 min)], [heat 71.3 kW; Δp 11.2 kPa (80 L/min) / 24.7 kPa (120 L/min); peak core 62.6 °C at 120 L/min, 30 °C inlet (limit 65 °C)],
    [Tolerance], [100 % Monte Carlo yield at ±0.05 mm slot tolerance],
  ),
  caption: [Battery spec (`results/phase1/battery/batt_manifold_sb2.json`, `results/phase1/battery/fastcharge_cells.json`, `results/phase1/battery/cfd_batt_sb2.json`).],
)

== Motor cooling
<total-motor>
#done[D64 (user, 11-29): reference motor BorgWarner HVH250-090, oil-cooled. Cooling method D53: AC-110 sprayed on the end windings (a water-type jacket fails with AC-110: laminar, $h approx$ 43 vs 1 957 W/m²K with WEG). Details and the three-candidate table: `report/phase1/motor/motor_notes.typ` §4. *Still open, to be discussed:* branch flow below the motor's 8 L/min rating ([O20]).]

#figure(
  table(columns: (1.2fr, 2fr),
    [Minimum requirement], [Value (source)],
    [Power], [150 kW peak / 55 kW continuous, 300 N m, 75 kW/L (DOE EDTT 2024 App. B #cite(<doe2024>))],
    [Bus voltage], [650 V nominal (pack 200S1P, max 735 V): 350--400 V motors excluded],
    [Heat to coolant], [2.75 / 5.00 / 7.50 kW at 55 / 100 / 150 kW ($eta_"mot"$ = 0.95 assumed, [S3]; the HVH250 map #cite(<bw_hvh250_sheet>), read by eye, gives ≈ 0.93--0.958 over our operating region, so 0.92 is kept only as a reference case)],
    [Coolant flow], [$x$ × 10 L/min = 1.5--5.9 L/min (set by the split valve); turbo 0.21--0.29 × 20 L/min = 4.2--5.8 L/min],
    [Turbo duration], [*60 s*: the HVH250 rated peak operating time at 150 kW (above its 115--140 kW continuous); the cooling loop alone lasts ≈ 17 min at 40 °C (@total-turbo-time, D74). Longer needs a motor thermal model for our spray cooling (D60)],
    [Temperatures], [inlet ≤ 85 °C (DOE; loop gives 37--48 °C); coolant outlet ≤ 100 °C ([S12])],
    [Δp], [≤ 13.8 kPa at its own flow (DOE). Present 25-hole × 1.2 mm ring: since 11-29 the split is capped so that the ring stays ≤ 13.8 kPa (0.9--13.6 kPa; turbo 6.9--13.0 kPa). Without the cap it reached 27 kPa (55 kW / 25 °C) and 66 kPa (turbo, 25 °C), only at 25 °C, where radiator capacity is spare; at 40 °C the ring is ≤ 10.5 kPa → not a sizing issue. At cold start the pump speed is limited to keep 13.8 kPa (D75)],
    [Reference model (D64)], [*BorgWarner (Remy) HVH250-090 oil-cooled* #cite(<bw_hvh250_sheet>) #cite(<remy_hvh250_specs>): IPM hairpin, up to 700 V DC, peak ≈ 310 N m, ≈ 150--180 kW peak and ≈ 115--140 kW continuous at 600--700 V (series stator, read from the curves), peak efficiency 95.8 %, 48.3 kg housed (≈ 35 kg cartridge), Dexron VI, inlet ≤ 90 °C, typical flow 5--30 L/min, *rating condition ≥ 8 L/min*. Earlier envelope reference: 2016 BMW i3 (125 kW, WEG jacket, 400 V; #cite(<doe2017>)).],
  ),
  caption: [Motor: what the loop needs.],
)

#figure(grid(columns: (1fr, 1fr), gutter: 8pt, align: horizon,
    image("../motor/photos/hvh250.png", width: 100%), image("../motor/photos/hvh250_map.png", width: 92%)),
  caption: [Reference motor BorgWarner HVH250 (D64): unit (left) and its efficiency map (right; read by eye: ≈ 0.93--0.958 over
  the drive points, [S3] uses 0.95). Images: `refs/datasheets/BorgWarner_HVH250_ProductSheet.pdf` pp. 1--2. The spray ring and
  the branch flow are ours (`report/phase1/motor/motor_notes.typ`).]) <fig-comp-motor>

- *Alternatives:* YASA P400 R #cite(<yasa_p400r>) (axial flux, direct stator oil cooling, 160 kW at 700 V, 370 N m, up
  to 60 kW / 200 N m continuous, 28.2 kg; rated at 20 L/min, inlet < 50 °C continuous) for power density; Hyundai E-GMP
  168 kW rear motor (800 V class, oil spray; vehicle-level data only) as a mass-production benchmark.
- *[O20] Low branch flow (open, to be discussed; user 11-29).* The Remy rating sheet gives a *minimum* coolant flow of
  8 L/min; the BorgWarner sheet "typical 5--30 L/min". Our split sends 4.0 L/min at the sizing point (100 kW, 40 °C),
  1.5 L/min at 55 kW / 40 °C and 4.2--5.2 L/min in turbo at 40 °C: below the rating at every 40 °C point. Options to check: a
  minimum split $x_min$ (conflicts with the 40 °C optimum $x$ = 0.15--0.40), a motor-internal recirculation, or a motor
  thermal model showing that the low flow is enough at 2.75--5.00 kW.

== Pumps
<total-pump>
#done[D62 (user, 11-29); cold-condition basis re-checked 11-29. Details, three-candidate tables and the cold-condition check: `report/phase1/pump/pump_notes.typ` §3. Datasheets: `refs/datasheets/pump_cooling_datasheets.bib`.]

#figure(
  table(columns: (1.2fr, 2fr),
    [Item], [Spec / selection],
    [Duties], [Normal: 10 L/min at ≤ 51.3 kPa (55 kW / 40 °C), 14.6--19.0 W electrical at $eta$ = 0.45 ([S16]); filter F2 and valve ports included (D69). Turbo: 20 L/min at 123.6--133.1 kPa, 92--99 W (@total-turbo). Cold start: 6.2 L/min at 140 kPa outlet, −20 °C, pump speed limited so the motor spray stays at 13.8 kPa (@total-cold-pump, D75). Fast charge: 80--120 L/min, separate charging pump],
    [Drive pump (selected)], [*Concentric 200 Series e-OP* #cite(<concentric_200eop>): wet-rotor BLDC positive-displacement oil pump (no dynamic shaft seal), 9--32 V DC, CAN J1939, IP6K9K, 1.5 kg, *−30 to +120 °C*, spec point 10 L/min at 2 bar (Shell Spirax S6), 250--3 500 rpm, inlet ≥ −0.3 bar. Family page: up to 21 L/min / 8 bar → the 20 L/min turbo variant is to be confirmed],
    [Why not the OP80 (cold condition)], [*EMP OP80* #cite(<emp_op80>) (30.3 L/min, 550 kPa, 4.3 kg) covers turbo with datasheet margin but is rated for oil *≥ 0 °C* ("sub-zero application dependent"): outside the −20 °C design case without a reservoir heater. Kept as backup and filtration/rollback reference. Sanhua EOP (0.82 kg, 18--25 L/min, 500 kPa): OEM mass floor],
    [Charging pump (provisional)], [*MAHLE eP80* #cite(<mahle_ep80>) (1.3--1.6 kg, 12--48 V, CAN/LIN/PWM, −40 to +125 °C): only candidate natively qualified for immersion oil; platform 50--235 L/min, ≤ 2 bar (exact 120 L/min AC-110 point to confirm). Track 1: loop without the HX 108.3 kPa at 120 L/min → HX ≤ 91.7 kPa (needs 78.9; D71), outlet ≈ 187 kPa],
    [Charging pump (backups)], [Concentric 600W #cite(<concentric_600w>) (100 L/min at 240 kPa, 18--32 V / HV option, WEG-only datasheet); Pierburg CWA 400 #cite(<pierburg_cwa400>) (150 L/min at 85 kPa, 12 V, LIN 2.2). EMP WP150 rejected (7.0--7.25 kg, 50 mm ports, bus/truck class)],
    [Filtration and seals (D9)], [gear/trochoid pumps cannot pass 1 mm debris → coarse suction strainer + ≤ 20 µm pressure-side filter (permitted under D9; Δp in `calc/phase1/total_design_deprecated/phase2_loop.py` since D69, filter F2 12--13 kPa in drive); FKM/HNBR static seals for AC-110],
  ),
  caption: [Pumps: selection (D62).],
)

#figure(image("../pump/photos/concentric_200_eop.png", width: 42%),
  caption: [Drive pump: Concentric 200 series e-OP gear (positive-displacement) oil pump (D62, provisional): 10 L/min at
  39.4--51.3 kPa in drive, 20 L/min at 133.1 kPa in turbo, 6.20 L/min at 140 kPa at −20 °C (cold-start rule, D75). Image:
  `refs/datasheets/Concentric_200Series_eOP_Datasheet.pdf` p. 1.]) <fig-comp-pump>

== Radiator
<total-rad>
#done[D63 (user, 11-29): HYDAC OK-ELD 4.5 confirmed as the conservative, catalogue-verified baseline; Porsche Taycan and other WEG EV radiators excluded from the baseline. Details: `report/phase1/cooling/cooling_notes.typ` §3.]

#figure(
  table(columns: (1.2fr, 2fr),
    [Item], [Spec / selection],
    [Baseline (selected)], [*HYDAC OK-ELD 4.5* mobile oil cooler #cite(<hydac>) (E 5.805.3/08.16): brazed Al bar-and-plate with internal oil turbulators, 12/24 V DC fan 0.30 kW, 22.0 kg dry (5.2 L oil), $U A$ = 300--360 W/K at 10--12 L/min (D51/D52), used as $U A = 300 (dot(V)_b \/ 10 "L/min")^(0.565)$ W/K with the catalogue's own flow trend (D66; extrapolated below 10 L/min), Δp ≤ 5 kPa at 10 L/min AC-110],
    [Duty and flow], [4.83 kW at the sizing point (100 kW / 40 °C, $x$ = 0.40 → 4.0 L/min, $U A$ 179 W/K); 2.39--7.78 kW over the drive points; 5.52--8.55 kW in turbo],
    [Why not Taycan / EV WEG cores], [Porsche Taycan (325--347 W/K estimated) and other production EV radiators (E-GMP, BYD ATTO 3, BMW i3, LEAF, Tesla 1077082-00-C at 120--150 W/K) excluded as baseline: (1) internal channel geometry and area not verified (D35/D39 evidence rule), (2) built for WEG (smooth flat tubes without oil turbulators, EPDM gaskets, ≈ 1.5--2 bar plastic tanks), (3) conservative mass/fan bound. ASA TT 11 (≈ 75--91 W/K at 3.2 L/min) and AKG D-series did not beat HYDAC],
    [Upgrade and bench check], [production path: automotive Al bar-and-plate oil core in a Taycan/E-GMP front-end envelope (≈ 5--8 kg) or an AM Al gyroid HX. Priority test: bench-verify HYDAC $U A$ with AC-110 at 1.5--10 L/min ([S9]): below 10 L/min it is extrapolated (D66); $U A_10$ 250 instead of 300 W/K → chiller +0.38 kW],
  ),
  caption: [Radiator: selection (D63).],
)

#figure(grid(columns: (1fr, 1.1fr), gutter: 8pt, align: horizon,
    image("../cooling/photos/hydac_ok_eld_photo.png", width: 100%), image("../cooling/photos/hydac_ok_eld_exploded.png", width: 100%)),
  caption: [Radiator: HYDAC OK-ELD air/oil cooler, single-fan version (D63; size 4.5 used, $U A$ 300 W/K at 10 L/min, 0.30 kW fan):
  unit and exploded view (fan, shroud, oil core). Images: HYDAC OK-ELD catalogue E 5.805, `refs/datasheets/Hydac_OK-ELD_E5805-3-08-16.html`.]) <fig-comp-rad>

== Chiller and refrigerant loop
<total-chiller>
#note[Drive chiller selected (D68, user 11-29); its duty is on the corrected basis (D65, D66). Fast-charge heat does not go to this chiller: it leaves to the charger (D67, user 11-29: the vehicle is stationary while charging, and carrying a 30--60 kW chiller for 10 minutes of use is not worth it), in two tracks (D73): an on-board fast-charge HX cooled by station water-glycol (Track 1) or the HX at the charger (Track 2). The refrigerant loop is shared with the cabin HVAC (user 11-25). Requirements and selection in full: `report/phase1/cooling/cooling_notes.typ` (chapters "Chiller and refrigerant loop: minimum requirements" and "Chiller selection").]

#note[*Pick (D68, user 11-29; `report/phase1/cooling/cooling_notes.typ`):* *Valeo battery
chiller*, R-1234yf, with the plug-type electronic expansion valve, in the family's ≈ 8--10 kW glycol class (family "4 to
20 kW", plate 132.8 × 62 mm, flux-free vacuum brazing). Why: the production part for exactly this job (battery coolant
against the vehicle refrigerant loop, in parallel with the cabin evaporator); one class above 6.5 kW because a
glycol rating does not carry over to AC-110; flux-free brazing keeps the dielectric clean; the e-valve covers part load
(1.5--6.3 kW). Open: AC-110 capacity and Δp from Valeo (until then 30 kPa, [S15]). Alternatives: Danfoss Micro Plate
chiller series (2--15 kW, data and software; bench reference), SWEP oil-rated plates (fallback). Rejected: Rheinmetall
eBTM 2.0 (complete 8 kW unit with its own compressor, 1006 × 694 × 303 mm). Fast-charge HX (Track 1, D71): SWEP B427-type
plate pack, 2-pass, 25 plates, 78.9 kPa at 120 L/min (≤ 91.7 kPa allowed), in a light frame (≈ 17 kg); station water-glycol
through ISO 16028-type dry-break couplings.]

#figure(
  table(columns: (1.2fr, 2fr),
    [Minimum requirement], [Value (source)],
    [Drive duty], [≈ 6.5 kW (6.29 kW at the sizing point; 1.49--6.29 kW over the six drive points; 6.27 kW in a short turbo at 40 °C, 13.0 kW if the turbo lasts long enough for the battery to reach steady state); AC-110 6.0 L/min, 50.4 → 15.5 °C at the sizing point; outlet ≥ 15 °C ([S11])],
    [Fast-charge duty], [none: 30--45 kW mean, 56--61 kW at end of charge (`results/phase1/battery/cfd_batt_sb2.json`) go to the charger side (D67, D73, @total-sb2)],
    [AC-110 side], [Δp 30 kPa at 10 L/min assumed ([S15]: 10 kPa WEG plate × 3 for viscosity); it is 47 of the 133.1 kPa turbo head at 40 °C, so it has to become a supplier figure for AC-110],
    [Refrigerant loop], [separate from AC-110 (brief); R1234yf (D68); COP 2.5 / 3.5 at 40 / 25 °C assumed ([S13]); compressor 2.52 kW at the sizing point for the chiller alone],
    [Shared with cabin HVAC], [one refrigerant loop, one e-compressor: cabin evaporator and battery chiller in parallel, one EXV each, cabin vs battery priority by control. Cabin load ([S26], @total-power): 1.5 kW electrical steady at 40 °C ≈ 3.75 kW thermal at COP 2.5; pull-down 3 kW ≈ 7 kW thermal #cite(<farrington1999>). → Refrigerant capacity ≈ 6.29 + 3.75 = 10.0 kW steady at the sizing point (≈ 13.3 kW during pull-down; 16.8 kW in a long turbo); compressor 2.52 + 1.5 ≈ 4.0 kW electrical. Same COP for both evaporators assumed (the cabin evaporator runs warmer in practice). In fast charge the compressor serves only the cabin (D67).],
    [Reference model (drive)], [team survey of Hanon, MAHLE, Valeo units: brazed plate HX + electronic expansion valve; standard class 3--7 kW, ≈ 180 × 80 × 70 mm, 1.0--1.8 kg, 5--15 kPa (WEG); high-power class 8--15 kW, ≈ 220 × 90 × 110 mm, 2.0--3.2 kg (`report/team_brief/2026_11_16_discussion/` chiller sheet). 6.5 kW in oil → upper standard or lower high-power class: WEG ratings do not carry over to AC-110 (lower oil-side $h$)],
    [Fast-charge cooling (D67, D73)], [heat to the charger, two tracks: Track 1 on-board AC-110 / station water-glycol plate HX (B427-type pack, 2-pass, 25 plates, light frame ≈ 17 kg, 78.9 kPa at 120 L/min; D71); Track 2 HX, pump and fluid conditioning at the charger (`report/phase1/cooling/cooling_notes.typ`)],
  ),
  caption: [Chiller and fast-charge cooling: what the loop needs.],
)

#figure(grid(columns: (0.8fr, 1.2fr), gutter: 8pt, align: horizon,
    image("../cooling/photos/valeo_chiller.png", width: 100%), image("../cooling/ch1_duty.png", width: 100%)),
  caption: [Drive chiller: Valeo battery chiller (D68; brazed plate, R-1234yf, ≈ 8--10 kW glycol class; image: Valeo battery
  chillers page) and the duty it must cover in AC-110 (≥ 6.5 kW; the long turbo needs 13.0 kW).]) <fig-comp-chiller>

#figure(image("../cooling/ch7_fc_two_track.png", width: 100%),
  caption: [Fast-charge cooling, two tracks (D73): Track 1 on-board HX (SWEP B427-type plate pack in a light frame,
  station water-glycol) and Track 2 HX at the charger (AC-110 loops out). Details in `report/phase1/cooling/cooling_notes.typ`.]) <fig-comp-fc>

== Valves, tank, filter, pipes
<total-bop>
#done[D69 (user 11-29), V3 D70 and V2 normally closed without V5 D71 (user 11-30). Picks in the table below; requirements, reasons and the datasheet data in `report/phase1/small_parts/small_parts_notes.typ`. D54 runs on these parts with datasheet masses where published (@app-separate).]

#figure(
  table(columns: (0.35fr, 1fr, 1.6fr),
    [Tag], [Function], [Proposed pick],
    [V1], [split valve (3-way, proportional)], [Rheinmetall proportional coolant valve: ≤ 60 L/min, < 350 mbar at 60 L/min (Kv ≈ 6.1 → 1.1 kPa at 10 L/min, 4.6 kPa at 20 L/min per port), −40 to +90 °C (sits at the inverter outlet ≤ 50 °C ✓), no holding current; balancing by partial closing; $x$ 0.15--1.0],
    [V2], [fast-charge isolation, 2 valves in the FC branch], [Rheinmetall 2-way ultra-high-flow inline poppet valve, *normally closed* (D71, 11-30): 140 mbar at 85 L/min, ≤ 150 L/min → 22.7 kPa each at 120 L/min; two closed valves in series are the drive-mode barriers, no power while driving; Track 2 needs no V2 (`small_parts_notes.typ`, `cooling_notes.typ` D71/D73)],
    [V3], [radiator bypass (cold start)], [Rheinmetall 3-way switching valve with position feedback, High Flow CSV (D70, 11-30): ≤ 50 L/min, < 200 mbar at 25 L/min (Kv 3.35), −40 to +140 °C, fail-safe position "through the radiator", energised only during warm-up; mass ≈ 0.5 kg (assumed). Replaced the AMOT wax valve (no element fits 53.6--99.7 °C, 7.5 kg)],
    [V4], [relief at the drive-pump outlet], [direct-acting cartridge set 1.7 bar, upstream of the filter (DOE inverter inlet ≤ 25 psi)],
    [V5], [check valve, FC branch], [*deleted* (D71): not needed with normally-closed V2 (Track 1) or without on-board FC hardware (Track 2); if V2 were normally open: Circle Seal 264A1-10PP (D72)],
    [F1 / F2 / F3], [strainer / filter / FC strainer], [suction mesh per Concentric; HYDAC LF 30, Betamicron BN4HC 10 µm, bypass, clogging indicator; DN32 basket strainer ≈ 0.5 mm],
    [T], [expansion tank], [*6 L* (expansion of 47.1 L incl. the FC Track 1 branch + 1 L reserve; T1, 11-30), PA66-GF30 or Al, deaeration, *vented through a desiccant breather* (no pressure cap: keeps the pack near atmospheric pressure, T3), low-level switch, above the drive pump],
    [P], [lines], [drive 16 mm ID PTFE- or FKM-lined oil hose (SAE J30 R7 class); suction 20 mm ≤ 0.5 m; fast charge 32 mm Al tube],
    [C, S], [coupling, sensors], [ISO 16028-type dry-break DN25 (station coolant); 6 NTC, 1 pressure sensor, level switch, FC flow meter],
  ),
  caption: [Small parts: picks (D69). Seals FKM or HNBR; AC-110 elastomer list still to confirm.],
)


- *Split valve:* three-way, sets $x$ = 0.15--0.59 by ambient temperature (0.21--0.29 in turbo, @total-split); balancing drop up to 24 kPa.
- *Fast-charge isolation valves (Track 1):* route the battery to the fast-charge HX at 80--120 L/min. No 3-way automotive coolant valve passes 120 L/min (Rheinmetall 3-way family ≤ 50 L/min), so V2 = two 2-way ultra-high-flow poppet valves in the FC branch, *normally closed* (D71): 22.7 kPa each at 120 L/min, no power while driving, two barriers in series, no check valve V5. In fast charge the stopped PD drive pump blocks the drive loop (D62). If a valve stays closed while charging, the FC flow meter and the end-position switches interlock the charge current. Track 2 (HX at the charger) needs neither V2 nor V5: unplugged, the dry-break couplings seal the stub (D73).
- *Pack pressure (T3, user 11-30: cheapest safe choice):* the cell volume (gaps) of the immersion pack is kept near atmospheric pressure, so its large flat enclosure walls need no pressure rating beyond ≈ 30 kPa design (gap Δp + hydrostatic head + margin): the tank is vented through a desiccant breather (no cap), and the pack outlet header is always open to the tank (no valve between them; in fast charge the FC suction branch, V2 and strainer sit after that node). The restrictions (V2, lines, HX) are upstream of the inlet header, so the *supply manifold and headers* (closed ducts) carry the pressure: rated for the eP80 maximum 2 bar (dead-head proof, no relief valve needed). Track 2: the charger returns the flow at vehicle-tank pressure (pump on its return side or a regulator).
- *Inverter manifold:* ≤ 10.7 kPa at 20 L/min, so the inverter stays ≤ 13.8 kPa in turbo (core 3.06 kPa). The 3.8 kPa Phase 1 reserve scaled with $V^2$ would be 15.2 kPa ✗ (@total-turbo).
- *Filter:* passes nothing above 1 mm (DOE particle rule). The gear drive pump (D62) needs a coarse suction strainer and a ≤ 20 µm
  pressure-side filter (D9 permits it; Δp in the model since D69).
- *Suction line:* pump at or below the reservoir, ≤ 0.5 m of 20 mm ID, so the pump inlet stays ≥ −0.3 bar (gauge) at −20 °C
  (16 mm pipe loses 14.6 kPa/m at 10 L/min and 170 cSt; `report/phase1/pump/pump_notes.typ` §3).
- *Pipes:* 6 m of 16 mm ID (placeholder, [S14]); $"Re"$ 1 490--2 040 → laminar, near transition.

#figure(image("../small_parts/sp1_layout.png", width: 100%),
  caption: [Where the small parts sit in the drive loop and the fast-charge loop (Track 1). `report/phase1/small_parts/small_parts_notes.typ`.]) <fig-comp-sp>

#figure(image("../small_parts/sp7_v3_final.png", width: 100%),
  caption: [Radiator bypass V3: Rheinmetall 3-way switching valve with position feedback (D70); fail-safe through the radiator,
  energised only during warm-up.]) <fig-comp-v3>

= The integrated loop (Phase 2 report and process record, merged)
<total-loop>
Merged 2026-11-25 from three old sections: the Phase 2 report and process record (converted from `report/phase2/*.tex` on
11-20; originals in git history before commit "report: split by part") and the fast-charge update of 11-23. Numbers are
from the later reruns (`jetc` inverter, SB 2.0 battery, D65--D75). Battery-gap model and CFD: `report/phase1/battery/battery_notes.typ`;
motor spray vs jacket: `report/phase1/motor/motor_notes.typ`.

#note[*The chain in one line.* Operating point → heat loads (@total-loads) → temperature chain and split ratio (@total-split) → pressure
drop and pump (@total-dp) → fast-charge mode (@total-sb2) → turbo mode (@total-turbo) → power chain over all
modes (@total-power). Separate-loop baseline: @app-separate.

*Reproduce:* `.venv/bin/python calc/phase1/total_design_deprecated/phase2_loop.py`, `calc/phase1/total_design_deprecated/separate_baseline.py`, `tools/phase1/total_design_deprecated/make_phase2_figs.py`,
`tools/make_tikz_figs.py`.]

== Basis and limits
<total-basis>
#figure(
  table(columns: (0.9fr, 2.6fr, 0.9fr),
    [Part], [Limit], [Source],
    [Motor, inverter], [150 kW peak (2017 edition: 100 kW) / 55 kW continuous; coolant ≤ 10 L/min, inlet ≤ 85 °C, Δp ≤ 2 psi (13.8 kPa), inlet pressure ≤ 25 psi, particles 1 mm; DC bus 650 V (525--775); isolation 3 kV], [DOE EDTT 2024 App. A, B #cite(<doe2024>)],
    [Battery], [operating −30 to +65 °C, survival −40 to +75 °C; no maximum voltage; 300 Wh/kg; fast charge to 80 % in 10 min at 30 °C], [USABC EV targets 2025-10-06 (cell) #cite(<usabc2025>)],
    [Battery (literature)], [cell 15--35/40 °C, cell-to-cell spread ≤ 5 K], [team sheet, battery reviews],
    [Drive system], [\$4/kW, 50 kW/L (2025); 200 kW at 800 V (2030)], [DOE EDTT 2024 Table 3 #cite(<doe2024>)],
    [Our targets], [$T_(j,"max")$ ≤ 150 °C (175 °C absolute); battery inlet 30 °C ([S10]); motor coolant outlet ≤ 100 °C ([S12]); battery cell ≤ 65 °C (USABC 2025 operating limit, user 11-30)], [Phase 1; ours; USABC],
  ),
  caption: [Limits used in Phase 2 (checked 2026-11-17).],
)

- *Are they current?* The 2024 EDTT roadmap replaces the 2017 one. Cooling guidelines are unchanged; the nominal peak rose
  from 100 to 150 kW. USABC 2025 replaces the 2020 goals: the 420 V cap is gone ([O1], resolved) and a 10-minute fast
  charge is required ([O2], now addressed by D58).
- *Three temperature zones follow.* Battery wants 30 °C; inverter and motor accept up to 85 °C at their inlets. So the
  battery comes first and its outlet feeds the inverter.
- *From Phase 1:* fluid AC-110 (`calc/fluids.py`); inverter on package E.

== Architecture and operating modes
<total-arch-modes>
See @fig-pid.

- *Drive mode (D46):* battery → pump → inverter → split: branch 1 ($x$) motor → radiator; branch 2 ($1 - x$) bypass →
  chiller; merge → battery. [S1] one flow of 10 L/min in series through battery and inverter. [S2] no heat exchange in
  pump or pipes.
- *Fast-charge mode (D58, D67, D73):* battery → fast-charge HX → battery at 80--120 L/min; Track 1 with the on-board charging pump and an on-board HX cooled by station water-glycol, Track 2 with pump and HX at the charger; drive parts and drive chiller valved off (@total-sb2).
- *Turbo mode (user 11-25):* drive-mode topology, drive pump at 20 L/min while the drive is at 150 kW (@total-turbo).
- *Cold start (D75):* radiator bypassed (V3), chiller branch open with the chiller off, pump speed limited for the 13.8 kPa motor spray (@total-cold).

#heading(level: 4, numbering: none, outlined: false)[Mode and control table (11-30)]
What each part does in each mode (@tab-modes) and the rules that move the loop between modes (@tab-control). Labels:
[D] = taken from a recorded decision or these notes; [P] = proposed with this table (user 11-30), not yet a design
decision of its own.

#figure(
  table(columns: (1.05fr, 1fr, 0.8fr, 1.35fr, 0.85fr, 0.85fr, 1fr, 0.6fr, 0.7fr),
    [Mode], [Drive pump P], [Charging pump CP], [V1 split ($x$ to motor + radiator)], [V2 (2 ×, FC)], [V3 radiator bypass], [Chiller / compressor], [Radiator fan], [Loop flow],
    [Drive, 55--150 kW (`cont`, `peak`, `p150`)], [on, variable speed [D]], [off [D]], [$x$ = 0.15--0.59 by ambient (optimum per point), capped so that the motor spray stays ≤ 13.8 kPa [D, D46]], [closed, de-energised (normally closed) [D, D71]], [de-energised = through radiator [D, D70]], [on; e-valve holds the chiller outlet ≥ 15 °C [D, S11]], [on (0.30 kW) [D]], [10 L/min [D]],
    [Turbo, 150 kW (our extension)], [on, 20 L/min [D, D60]], [off], [$x$ = 0.21--0.29 [D]], [closed], [through radiator], [on (6.27 kW short turbo) [D]], [on], [20 L/min [D]],
    [Cold start, −20 °C (warm-up)], [on, speed-limited so that the motor spray = 13.8 kPa [D, D75]], [off], [motor side 5.83 L/min ($x$ ≈ 0.94) + idle chiller branch 0.37 L/min [D, D75]], [closed], [energised = bypass [D, D70]], [branch open, chiller and compressor off [D, D75]], [off [D]], [6.2 L/min [D]],
    [Fast charge, Track 1 (vehicle stationary)], [stopped; the PD pump blocks the drive loop [D, D62]], [on, 80--120 L/min (MAHLE eP80) [D]], [not used (no drive flow)], [both energised = open [D, D71]], [any (no flow)], [drive chiller off; heat to the station water-glycol via the FC HX [D, D67]], [off], [80--120 L/min in the FC branch [D]],
    [Fast charge, Track 2], [stopped], [not fitted; the charger pumps [D, D73]], [not used], [not fitted [D, D73]], [any], [off; HX at the charger], [off], [set by the charger],
  ),
  caption: [Component states per operating mode (brief item 1, "control"; from D46, D60, D62, D67, D70, D71, D73, D75).],
) <tab-modes>

#figure(
  table(columns: (0.9fr, 2.2fr, 0.9fr, 1.1fr),
    [Item], [Rule], [Sensor], [Basis],
    [Battery inlet temperature], [30 °C target; the chiller e-valve and the split $x$ act on it], [NTC battery in], [[D, S10]],
    [Chiller outlet], [≥ 15 °C (no condensation, cell limit)], [NTC chiller out], [[D, S11]],
    [Split $x$], [lookup by ambient temperature and drive power (table from the `calc/phase1/total_design_deprecated/phase2_loop.py` optimum), clipped by the 13.8 kPa spray cap], [ambient, NTC motor out, P at the pump outlet], [[D] lookup values; [P] the lookup form],
    [Drive-pump speed], [10 L/min in drive, 20 L/min when turbo is requested; at cold start the speed rises until the pump outlet reaches the 140 kPa that corresponds to 13.8 kPa at the spray], [P at the pump outlet], [[D] flows; [P] pressure as the feedback signal],
    [Cold start → drive], [V3 de-energises when the motor-outlet NTC passes ≈ 50 °C (with hysteresis); the pump-speed limit is lifted as the oil thins and the loop returns to 10 L/min], [NTC motor out, P at the pump outlet], [[D] V3 switch point (D70); [P] lifting the speed limit on pressure],
    [Turbo exit], [after 60 s (motor rated peak time); the cooling side would allow ≈ 17 min], [timer, NTC inverter in], [[D, D74]],
    [Fast-charge entry (Track 1)], [vehicle stationary and station coupling connected → drive pump stopped → V2 open (end-position switches confirm) → eP80 on → charge current enabled only with flow on the FC flow meter], [V2 end switches, FC flow meter], [[D] interlock; [P] the order of the steps],
    [Over-pressure], [relief V4 1.7 bar at the pump outlet, upstream of the filter (DOE inlet ≤ 25 psi)], [-- (passive)], [[D]],
    [Fail-safe, power loss], [V3 → through radiator; V2 → closed (drive loop sealed from the FC branch); V1 stays where it was (no holding current)], [--], [[D, D70, D71]; V1 from the Rheinmetall data],
    [Low coolant], [tank low-level switch → warning and power derating], [level switch], [[D] switch; [P] the reaction],
    [Filter], [F2 clogging indicator → service warning; the 3 bar bypass never opens below the 1.7 bar relief], [F2 Δp indicator], [[D]],
  ),
  caption: [Control variables, transitions and fail-safes. Open [P] points: the lookup form of $x$; pump-outlet pressure as the cold-start feedback (needs the rest of the loop resistance; alternative: a fixed speed schedule against oil temperature); the reaction to a low coolant level.],
) <tab-control>

#heading(level: 4, numbering: none, outlined: false)[Why the radiator sits on the motor branch]
- If both branches simply re-merged before the chiller, $x$ could not change the chiller duty (same total heat).
- $x$ moves heat from chiller to radiator only if one branch passes the radiator first.
- The motor branch carries the hottest coolant, where an air radiator works best.

== Heat loads
<total-loads>
#figure(
  table(columns: (0.7fr, 1.6fr, 1.6fr),
    [Part], [Model], [Value at 55 / 100 / 150 kW],
    [Inverter], [$Q_"inv" = P_"ac" (1 \/ eta_"inv" - 1)$, $eta_"inv"$ = 0.98 (Phase 1)], [1.12 / 2.04 / 3.06 kW],
    [Motor], [$Q_"mot" = P_"ac" (1 - eta_"mot")$, $eta_"mot"$ = 0.95 ([S3], team sheet; no loss map)], [2.75 / 5.00 / 7.50 kW],
    [Battery], [$Q_"batt" = 200 thin I^2 R_"cell"$, $I = P_"ac" \/ (eta_"inv" V_"nom")$, $R_"cell"$ = 1.25 × 0.65 mΩ in every mode (D65; until 11-29 the code used 0.65 mΩ in drive mode) ([S4]: $I^2 R$ only)], [1.21 / 4.00 / 9.01 kW],
    [Total], [], [5.08 / 11.05 / 11.77 kW (150 kW with battery at 1.21 kW)],
  ),
  caption: [Heat loads (`calc/phase1/total_design_deprecated/phase2_loop.py`, `CASES`).],
)

- *[O3] Peak treated as steady.* The 4.00 kW battery peak lasts 30 s. As steady it heats the coolant 13.5 K across the
  pack; in 30 s an uncooled cell heats only 0.17 K. The 100 kW case is an upper bound; the chiller is sized on it anyway.
- *150 kW:* the battery's own 150 kW pulse (235 A, 9.01 kW) heats a cell 0.38 K in 30 s, so the `p150` case keeps the
  battery at its continuous 1.21 kW (D53).
- *Superseded:* Samsung SDI 94 Ah 177S1P #cite(<sdi94>) (Phase 2 prototype): 1.30 / 4.30 / 9.68 kW.

== Loop model and split ratio
<total-split>
#heading(level: 4, numbering: none, outlined: false)[Temperature chain]
With $C = rho c_p dot(V)$ (properties at each component's temperature):
$ T_("inv,in") = T_("bat,in") + Q_"batt" \/ C, quad T_("inv,out") = T_("inv,in") + Q_"inv" \/ C, quad
  T_("mot,out") = T_("inv,out") + Q_"mot" \/ (x C) $
$ T_("rad,out") = T_"amb" + (T_("mot,out") - T_"amb") e^(-U A \/ (x C)), quad
  T_("ch,out") = (T_("bat,in") - x T_("rad,out")) \/ (1 - x) $
- Radiator: $C_"air" >> C_"oil"$, so $epsilon = 1 - e^(-"NTU")$ #cite(<incropera2011>), $"NTU" = U A \/ (x C)$, with
  $U A = U A_10 (x dot(V) \/ 10 "L/min")^(0.565)$, $U A_10$ = 300 W/K: the HYDAC catalogue's own trend from 10 to 20 L/min,
  extrapolated below 10 L/min (D66; until 11-29 the code held 300 W/K at every branch flow).
- Chiller: its outlet is whatever brings the merged stream to the 30 °C battery target.
- Energy balance $Q_"rad" + Q_"ch" = Q_"tot"$ closes within 1 % (asserted in the code).
- Inverter junction: $T_j = 65 + (T_(j,65) - 65)(P \/ 100 "kW")^(0.97) + 1.05 (T_("inv,in") - 65)$ with $T_(j,65)$ = 152.5 °C.
  [O6] the slope 1.05 and exponent 0.97 belong to A + E (Phase 1 FD), not to `jetc`.

#heading(level: 4, numbering: none, outlined: false)[Split ratio]
For each point $x$ is swept 0.05--0.99. Kept: the feasible $x$ with the lowest chiller duty. Feasible = chiller outlet
≥ 15 °C, motor outlet ≤ 100 °C, motor inlet ≤ 85 °C, inverter inlet ≤ 65 °C, battery inlet reached. If no $x$ is feasible
(150 kW / 40 °C at 10 L/min since D66), the split with only the chiller-outlet limit relaxed is shown and flagged.

#figure(image("../../../figs/phase1/total_design_deprecated/fig16_loop_split.png", width: 100%),
  caption: [Chiller duty vs split ratio $x$ (solid: feasible; dot: chosen). `tools/phase1/total_design_deprecated/make_phase2_figs.py`, regenerated 11-29 (D65, D66).],
) <fig-split>

#figure(
  table(columns: (1.5fr, 0.6fr, 0.6fr, 0.6fr, 0.6fr, 0.6fr, 0.6fr),
    [], [100 kW, 25 °C], [100 kW, 40 °C], [55 kW, 25 °C], [55 kW, 40 °C], [150 kW, 25 °C], [150 kW, 40 °C#super[r]],
    [Heat inv / motor / batt [kW]], [2.04 / 5.00 / 4.00], [2.04 / 5.00 / 4.00], [1.12 / 2.75 / 1.21], [1.12 / 2.75 / 1.21], [3.06 / 7.50 / 1.21], [3.06 / 7.50 / 1.21],
    [Total [kW]], [11.05], [11.05], [5.08], [5.08], [11.77], [11.77],
    [Split $x$], [0.59], [*0.40*], [0.59], [0.15], [0.54], [0.46],
    [Radiator flow / $U A$ [L/min / W/K]], [5.9 / 223], [4.0 / 179], [5.9 / 223], [1.5 / 103], [5.4 / 212], [4.6 / 193],
    [Battery in → inverter in [°C]], [30.0 → 43.5], [30.0 → 43.5], [30.0 → 34.1], [30.0 → 34.1], [30.0 → 34.1], [30.0 → 34.1],
    [Inverter out / motor out [°C]], [50.4 / 78.6], [50.4 / 91.9], [37.9 / 53.6], [37.9 / 99.7], [44.5 / 90.9], [44.5 / 99.0],
    [Radiator out / chiller out [°C]], [40.3 / 15.2], [51.7 / 15.5], [33.0 / 25.7], [45.9 / 27.2], [42.7 / 15.0], [54.4 / *9.2*],
    [Radiator / chiller duty [kW]], [6.79 / 4.33], [4.83 / *6.29*], [3.60 / 1.49], [2.39 / 2.70], [7.78 / 4.04], [6.13 / 5.69],
    [Compressor [W]], [1 238], [2 516], [425], [1 080], [1 155], [2 277],
    [Inverter $T_(j,"max")$ [°C]], [129.9], [129.9], [81.5], [81.5], [*162.0*], [*162.0*],
    [Pump head [kPa] / power [W]], [40.7 / 15.1], [41.3 / 15.3], [43.1 / 16.0], [51.3 / 19.0], [39.4 / 14.6], [40.7 / 15.1],
    [Energy balance error [%]], [+0.72], [+0.72], [+0.16], [+0.16], [+0.39], [+0.39],
  ),
  caption: [Heat balance at the chosen split ratio (`results/phase1/total_design_deprecated/phase2_loop.json`, rerun 11-29 with D65/D66). Bold: sizing values, the 150 kW junction above target and the chiller outlet below 15 °C. #super[r] No feasible split: shown with only the chiller-outlet limit relaxed (D66).],
) <tab-balance>

#heading(level: 4, numbering: none, outlined: false)[Reading]
- *25 °C:* more flow passes the radiator ($x$ = 0.54--0.59, capped by the DOE 13.8 kPa on the motor spray ring); the chiller
  still runs (1.49 kW at 55 kW).
- *40 °C:* the inverter outlet (38--50 °C) is close to ambient, so only the hot motor stream can use the radiator. Best
  $x$ = as little motor flow as the 100 °C outlet limit allows (0.15 at 55 kW, 0.40 at 100 kW). At these small branch
  flows the radiator $U A$ is only 103--179 W/K (D66).
- *→ $x$ must follow ambient temperature.* Without the split the chiller would take 11.05 kW at 100 kW instead of 6.29 kW (−43 %).
- *[O7] 150 kW at 10 L/min, 40 °C: no feasible split.* With the radiator $U A$ falling with branch flow, the chiller
  outlet would have to drop to 9.2 °C (limit 15 °C, [S11]) for a duty of 5.69 kW. This is the 150 kW heating problem the
  turbo mode exists to solve: lifting the 10 L/min cap to 20 L/min (@total-turbo) makes 150 kW feasible at 40 °C with
  6.27 kW, the same as the sizing point, and brings the junction from 162.0 to 140.1 °C. The 10 L/min column is shown only
  to document the problem.
- *[O16] 150 kW junction at 10 L/min:* $T_(j,"max")$ = 162.0 °C, above the 150 °C target (below 175 °C absolute). The
  old 139.8 °C was a hybrid estimate (F-2 lane CFD coefficient in the Phase 1 FD model); the module CFD gives 158.9 °C
  even for `par`. The separate loop is worse (190.2 °C). → Solved by the turbo flow (140.1 °C, @total-turbo).

#heading(level: 4, numbering: none, outlined: false)[Sensitivity at the sizing point (100 kW, 40 °C)]
#figure(
  table(columns: (1.6fr, 0.5fr, 0.8fr),
    [Change], [$x$], [Chiller [kW]],
    [Baseline ($U A_10$ 300 W/K ∝ $dot(V)^(0.565)$, $eta_"mot"$ 0.95, battery in 30 °C)], [0.40], [6.29],
    [$U A_10$ 250 W/K], [0.34], [6.67],
    [$U A_10$ 500 W/K], [0.50], [5.26],
    [Battery inlet 35 °C], [0.53], [5.69],
    [$eta_"mot"$ 0.94 (HVH250 map, lower part of our region)], [0.41], [*infeasible*: chiller outlet 13.6 °C (6.52 kW)],
    [$eta_"mot"$ 0.93 (HVH250 map, lowest read)], [0.47], [*infeasible*: chiller outlet 7.8 °C (6.78 kW)],
    [$eta_"mot"$ 0.93--0.94 + two coolers in series ($U A_10$ 600)], [0.51--0.52], [5.04--5.13],
    [$eta_"mot"$ 0.92 (reference only: below the HVH250 map)], [--], [infeasible, also with two coolers],
  ),
  caption: [Sensitivity (`results/phase1/total_design_deprecated/phase2_loop.json`, `sens`).],
)
[O8] The motor efficiency decides how much radiator is needed. The reference motor's map (HVH250-090, read by eye) gives
≈ 0.93--0.958 over our operating region, so 0.92 is below the motor and kept only as a reference. But already at
0.93--0.94 the 100 kW / 40 °C point needs a chiller outlet of 7.8--13.6 °C (limit 15 °C, [S11]); one more cooler in series
restores it (chiller 5.0--5.1 kW). This point is the 30 s peak treated as steady ([O3]), so the real margin is larger,
but 0.95 sits on the edge (chiller outlet 15.5 °C): a loss map at our operating points decides whether one cooler is enough.

== Pressure drop and pump
<total-dp>
The two branches are in parallel: the lower one gets a balancing valve; the pump sees the higher one.

#figure(
  table(columns: (1.6fr, 0.6fr, 0.6fr, 0.6fr, 0.6fr, 0.6fr, 0.6fr),
    [Term [kPa]], [100 kW, 25 °C], [100 kW, 40 °C], [55 kW, 25 °C], [55 kW, 40 °C], [150 kW, 25 °C], [150 kW, 40 °C],
    [Battery (manifold + gaps)], [0.27], [0.27], [0.27], [0.27], [0.27], [0.27],
    [Inverter `jetc` + manifold], [4.7], [4.7], [4.7], [4.7], [4.7], [4.7],
    [Piping 6 m, 16 mm ID, fittings], [5.8], [5.8], [7.1], [7.1], [6.3], [6.3],
    [Filter F2 (HYDAC LF 30, 10 µm) + suction strainer F1], [12.2], [12.2], [13.0], [13.0], [13.0], [13.0],
    [Branch 1: motor spray + radiator 5 kPa × $x$ + V1, V3 ports], [17.8], [8.8], [18.1], [1.7], [15.2], [11.3],
    [#h(1em) of which motor spray (DOE ≤ 13.8)], [13.5], [6.2], [13.6], [0.9], [11.3], [8.2],
    [Branch 2: chiller 30 kPa × $(1 - x)$ + V1 port], [12.5], [18.4], [12.5], [26.3], [14.0], [16.5],
    [Balancing valve], [5.3], [9.6], [5.6], [24.6], [1.1], [5.2],
    [*Pump head*], [*40.7*], [*41.3*], [*43.1*], [*51.3*], [*39.4*], [*40.7*],
  ),
  caption: [Pressure drop at 10 L/min (`results/phase1/total_design_deprecated/phase2_loop.json`, `dp`).],
) <tab-dp>

- *[O9] Pump:* 39.4--51.3 kPa, 14.6--19.0 W (25.3--37.6 kPa before the filter and valve ports, D69: the filter adds 12--13 kPa, mostly its housing). Highest at 55 kW / 40 °C, where most flow passes the chiller branch. Pump outlet ≤ 51 kPa, far below the 170 kPa relief. Pump power < 1--2 % of the compressor's → the remaining Δp assumptions do not move the sizing.
- *DOE check:* inverter 4.7 kPa ≤ 13.8 ✓. Motor spray ≤ 13.6 kPa ✓ since the split is capped at the DOE limit (11-29).
  Uncapped, the optimum at 25 °C pushed up to 27 kPa (66 kPa in turbo) through the ring; the cap costs only chiller duty at
  25 °C (55 kW: 1.15 → 1.49 kW), where the compressor is far below its 40 °C size → not critical for the design.
- *[S14] Pipes* are placeholders; laminar $f = 64 \/ "Re"$ #cite(<shah1978>) up to $"Re"$ 2 040 (turbulent $f$ would be ≈ 30 % higher).
- *[S15]* Spray ring 25 × 1.2 mm, $C_d$ 0.6; radiator 5 kPa (HYDAC #cite(<hydac>), viscosity-corrected); chiller 30 kPa (assumed).
- *[O15] `jetc` at fixed flow.* At 10 L/min the `jetc` core saving (0.9 vs 5.7 kPa) is worth ≈ 1.8 W of pump power,
  while `par` is ≈ 9 K cooler. `jetc` is kept because it wins when Δp is the limit, which is the turbo mode (@total-turbo).

== Fast-charge mode (D58, D67, D73)
<total-sb2>
#heading(level: 4, numbering: none, outlined: false)[Why a separate fast-charge loop]
- 4.8 C fast charge: pack heat 71.3 kW (356.5 W/cell, 1.25× DCIR).
- At the drive-loop 10 L/min, AC-110 would rise > 100 K across the pack (102--154 K, depending on the target bulk
  temperature) → the drive loop cannot carry it.
- So: valves isolate inverter, motor, radiator and the drive chiller; AC-110 runs battery → fast-charge HX → battery at
  80--120 L/min (Track 1: on-board charging pump and HX; Track 2: pump and HX at the charger).

#figure(
  table(columns: (1.3fr, 1.2fr, 1.4fr, 1.2fr),
    [Item], [Phase 2 prototype (SDI 94 Ah)], [Current (SB 2.0 200S1P)], [Source],
    [Pack mass / heat capacity], [368--372 kg / 348--372 kJ/K], [496.0 kg / 704.3 kJ/K], [`calc/phase1/battery/fastcharge_cells.py`],
    [Drive battery heat (55 / 100 / 150 kW)], [1.30 / 4.30 / 9.68 kW], [1.21 / 4.00 / 9.01 kW (1.25 × BOL DCIR, D65)], [`results/phase1/total_design_deprecated/phase2_loop.json`],
    [Drive manifold Δp (10 L/min)], [865 Pa (`4 × 45`, 1.5 × 1.0 slot, 5.25 L)], [269 Pa (`4 × 51`, 1.5 × 1.5 slot, 8.06 L)], [same],
    [Fast-charge heat (4.8 C, 600 s)], [-- (cell limited to 1.5 C)], [71.30 kW], [`results/phase1/battery/fastcharge_cells.json`],
    [Bypass Δp / hydraulic power], [--], [11.2 kPa / 29.8 W (80 L/min); 24.7 kPa / 98.9 W (120 L/min)], [`results/phase1/battery/batt_manifold_sb2.json`],
    [Fast-charge cooling load (to the charger side, D67)], [--], [30.2--45.5 kW mean; 56.0--60.5 kW end of charge], [`results/phase1/battery/cfd_batt_sb2.json`],
    [Peak cell core (4.8 C, 600 s)], [--], [62.6 °C (120 L/min, 30 °C inlet, 3-D CFD); 52.7 °C (20 °C inlet, 3-D CFD, D73)], [same],
  ),
  caption: [Battery inputs: Phase 2 prototype vs current design.],
) <tab-total-sb2>

#heading(level: 4, numbering: none, outlined: false)[Where the heat goes: an external cooler at the charger (D67)]
- *Decided (user 11-29):* the fast-charge heat leaves through an on-board AC-110 / station-coolant plate HX to a cooler
  at the charger. The vehicle is stationary while it charges, and an on-board chiller for 30--60 kW (17--24 kW
  compressor) would be carried for 10 minutes of use. The drive chiller is sized by the drive alone (@total-chiller).
- *Pressure budget of the charging pump, Track 1* (MAHLE eP80, ≤ 200 kPa; `results/phase1/total_design_deprecated/phase2_loop.json`,
  `fastcharge_external`, `hx_allowance_track1`): battery 24.7 + lines 3 m of 32 mm ID with 10 velocity heads 33.2
  (Re 7073) + two V2 valves 45.4 (Rheinmetall 2-way ultra-high-flow, normally closed, D71) + strainer 5 = 108.3 kPa at
  120 L/min → the fast-charge HX may take 91.7 kPa; the 2-pass B427-type plate pack takes 78.9 kPa (D71, Martin 1996 with
  SWEP B427 data; 81.2 kPa at +30 % friction). The drive chiller (30 kPa at 10 L/min, laminar) would
  take ≈ 360 kPa at 120 L/min, which is why it cannot sit in this path.
- *Two tracks (D73, 11-30):* Track 1 keeps this on-board HX (light frame ≈ 17 kg, 20.4 kg of fast-charge parts on
  board); Track 2 moves HX, pump and fluid conditioning to the charger and loops the vehicle's AC-110 out (1.8 kg on
  board, battery inlet 20 °C → core 52.7 °C by CFD); details in `report/phase1/cooling/cooling_notes.typ`.
- *Fast-charge HX spec (Track 1):* ≥ 61 kW peak, 45 kW mean; AC-110 80--120 L/min, supply 20--30 °C (CFD: 62.6 °C core at a
  30 °C inlet, 52.7 °C at 20 °C); station coolant ≤ 20 °C; dielectric fluid stays on board. No standard vehicle--charger
  coolant interface is known to us (request.md B15).
- *Fallback without charger cooling:* the on-board chiller alone allows ≈ 2.5--2.9 C, 0--80 % in ≈ 17--19 min for
  6.3--10 kW (lumped bound with the stored heat of the verified 4.8 C case; `report/phase1/cooling/cooling_notes.typ`).


== Turbo mode: 150 kW with the DOE flow cap lifted (user 11-25)
<total-turbo>
#heading(level: 4, numbering: none, outlined: false)[Why a turbo mode]
- *150 kW is not a cruise power.* Road load of a mid-size EV ($C_d A$ 0.6 m², 2000 kg, $C_"rr"$ 0.010, drive
  efficiency 0.90; assumed): 15 kW at 100 km/h, 22 kW at 120 km/h, 61 kW at 180 km/h, 51 kW at 100 km/h on a 6 % grade.
  DOE defines 150 kW as "peak power for 30 s"; 55 kW is continuous #cite(<doe2024>).
- *Sustained 150 kW* (track, towing on long grades) is a performance scenario of its own: the *turbo mode*.
- *Definition (user):* only the DOE coolant-flow cap (10 L/min) is lifted; the whole drive loop runs at 20 L/min
  (6.67 L/min per inverter module, a CFD point). The 13.8 kPa Δp limit is kept. Duration: 60 s, set by the motor (@total-turbo-time).
- *[O17] Any 150 kW event needs it.* Inverter module time constant $tau = C_"th" R approx$ 15 J/K × 0.13 K/W ≈ 2 s
  (Cu 3 mm + lattice, solid fraction 0.35 assumed), so the inverter is at steady state within ≈ 10 s, also in the DOE 30 s
  peak. At 10 L/min that peak gives 162.0 °C ([O16]); the flow boost must therefore start with any 150 kW demand.

#heading(level: 4, numbering: none, outlined: false)[Why `jetc` suits it: the comparison basis]
#figure(
  table(columns: (1.6fr, 0.9fr, 0.9fr, 0.9fr, 0.6fr),
    [Basis ($theta_j = T_j - T_"in"$ at 100 kW, c16 mesh)], [`par`], [`jetc`], [A + E], [Best],
    [Equal flow 10 L/min (DOE flow cap binds)], [*85.9 K*], [95.0 K], [97.7 K], [`par` −9.1 K],
    [Equal core Δp 3 kPa], [90.6 K\* (6.8 L/min)], [*83.7 K* (19.2 L/min)], [91.6 K (16.4 L/min)], [`jetc` −6.9 K],
    [Equal core Δp 10 kPa (DOE 13.8 − 3.8 manifold)], [81.9 K (14.2 L/min)], [*73.6 K\** (37 L/min)], [83.2 K\* (34.7 L/min)], [`jetc` −8.3 K],
    [Equal pump power 0.3 W per module], [86.1 K\* (9.8 L/min)], [*84.0 K* (18.7 L/min)], [91.2 K (17.0 L/min)], [`jetc` −2.1 K],
  ),
  caption: [Inverter feeds under each comparison basis (`calc/phase1/inverter/inv_basis_check.py`; inverter flow in brackets; \* extrapolated: `par` has no 1.67 L/min run and no c24 run).],
)
- Flow-capped (normal drive) → `par` is best; Δp- or power-capped → `jetc` is best. Capped at 3 kPa, `par` is *not* best:
  it only gets 6.8 L/min.
- In turbo the flow cap is lifted and Δp is the limit → `jetc` (D59 kept, user 11-25). At 20 L/min its core needs
  3.06 kPa; `par` would need ≈ 17 kPa, above the DOE limit.

#heading(level: 4, numbering: none, outlined: false)[Loop result]
#figure(
  table(columns: (1.5fr, 0.8fr, 0.8fr, 0.8fr, 0.8fr),
    [], [Short turbo, 25 °C], [Short turbo, 40 °C], [Long turbo, 25 °C], [Long turbo, 40 °C],
    [Battery heat to coolant [kW]], [1.21], [1.21], [9.01], [9.01],
    [Total heat [kW]], [11.77], [11.77], [19.57], [19.57],
    [Split $x$ (20 L/min) / radiator $U A$ [W/K]], [0.21 / 184], [0.21 / 184], [0.29 / 221], [0.26 / 207],
    [Inverter in / out [°C]], [32.0 / 37.2], [32.0 / 37.2], [45.2 / 50.3], [45.2 / 50.3],
    [Motor out [°C] / spray Δp [kPa]], [97.4 / 6.9], [97.4 / 6.9], [93.4 / 13.0], [98.3 / 10.5],
    [Radiator / chiller duty [kW]], [6.96 / 4.83], [5.52 / *6.27*], [8.55 / 11.18], [6.70 / *13.04*],
    [Compressor [W]], [1 381], [2 509], [3 194], [5 215],
    [Inverter $T_(j,"max")$ [°C]], [*140.1*], [*140.1*], [*154.0*], [*154.0*],
    [Inverter Δp: core + manifold [kPa]], [3.06 + 15.2#super[a]], [3.06 + 15.2#super[a]], [3.06 + 15.2#super[a]], [3.06 + 15.2#super[a]],
    [Filter F2 + strainer F1 [kPa]], [34.9], [34.9], [32.7], [32.7],
    [Pump head [kPa] / power [W]], [133.1 / 98.6], [133.1 / 98.6], [123.6 / 91.6], [125.6 / 93.0],
  ),
  caption: [Turbo mode in the integrated loop (`results/phase1/total_design_deprecated/phase2_loop.json`, key `turbo`; energy balance within 0.9 %; D65/D66 rerun 11-29). Short = battery heat stored in the pack, battery at its continuous 1.21 kW; long = battery 150 kW heat as steady (upper bound). #super[a] 3.8 kPa manifold reserve scaled with $V^2$ ([S23]): above the DOE 13.8 kPa → the manifold must be designed for ≤ 10.7 kPa at 20 L/min (inverter total 18.3 kPa in the model), so the pump head is conservative by ≈ 4.5 kPa (review T5).],
) <tab-turbo>

#heading(level: 4, numbering: none, outlined: false)[Reading]
- *Inverter:* 140.1 °C in a short turbo (≤ 150 °C ✓). Each 5 min stores ≈ 3.3 K in the pack ((9.01 − 1.21) kW × 300 s ÷ 704 kJ/K), +3.5 K at
  the junction (≈ 143.6 °C after 5 min). The upper bound, battery at steady state, is 154.0 °C: above our 150 °C target but 21 K below the 175 °C SiC limit used
  since Phase 1, so it stays safe (noted, no change). Pack time
  constant at 20 L/min ≈ 704 kJ/K ÷ 592 W/K ≈ 20 min, so a turbo of a few minutes stays near the short case.
- *Chiller:* 6.27 kW in a short turbo at 40 °C, equal to the 6.29 kW sizing point; a long turbo needs 13.0 kW (2.1× the
  drive chiller). With the motor's 60 s limit (D74) the short-turbo value applies, so the 6.5 kW chiller suffices.
- *Pump:* 20 L/min at 123.6--133.1 kPa, 92--99 W. The assumed chiller Δp (44--47 kPa at 40 °C, ∝ $V$), the filter
  (≈ 34 kPa, of which 25 kPa housing, D69) and the pipes (27--29 kPa, Re ≈ 3 000--4 400) dominate; pump outlet ≤ 132 kPa <
  170 kPa relief ✓. The fast-charge
  pump (80--120 L/min) sits in the charge loop and is not used here.
- *Motor:* 4.2--5.8 L/min through the motor; outlet 93--98 °C (limit 100 °C); spray ring 6.9--13.0 kPa (≤ 13.8 ✓).
- *Duration:* see @total-turbo-time: the motor's rated peak time (60 s) ends a turbo; the cooling loop alone would last
  ≈ 17 min at 40 °C.

=== Allowed turbo time (D74, 2026-11-30)
<total-turbo-time>
Checked by the user 11-30 (merged from `turbo_duration_draft.md`). `calc/phase1/total_design_deprecated/turbo_duration.py` → `results/phase1/total_design_deprecated/turbo_duration.json`.

Four things can end a turbo:

#figure(
  table(columns: (0.7fr, 2fr, 1.4fr),
    [Limit], [Value], [Source],
    [Motor], [*rated peak operating time 60 s* at peak power#footnote[The 60 s is BorgWarner's rating with the vendor's cooling (≥ 8 L/min, coolant ≤ 90 °C, Dexron VI). Our spray branch carries 4--6 L/min ([O20]), so whether our spray cooling gives more or less than 60 s is not known; it needs a motor thermal model (D60).]; 150 kW is above the HVH250-090's continuous ≈ 115--140 kW at 600--700 V], [BorgWarner HVH250 product sheet; `report/phase1/motor/motor_notes.typ`],
    [Inverter], [$T_j$ ≤ 150 °C (our target), 175 °C absolute], [Phase 1],
    [Battery cells], [core ≤ 65 °C: the project's cell design limit (user 11-30, T6), our assumption from the USABC 2025 operating-environment maximum], [USABC 2025; battery notes],
    [Loop], [motor outlet ≤ 100 °C ([S12]), motor inlet ≤ 85 °C, inverter inlet ≤ 65 °C; motor spray ≤ 13.8 kPa], [loop model],
  ),
  caption: [What can end a turbo (150 kW, 20 L/min).],
)

*Why the cooling side runs out at all.* At 150 kW the battery makes 9.0 kW of heat (1.25 × BOL DCIR, D65). A long turbo
would need a 13.0 kW chiller at 40 °C against the 6.5 kW rating (D68). The battery heat reaches the coolant only with the
cells' thermal time constant, which the model follows.

*Model:* two thermal nodes on top of the quasi-steady loop model (same heat loads, split valve, radiator $U A$ ∝ branch
flow, inverter $T_j$ from the 20 L/min `jetc` CFD point with the Phase 1 inlet slope):
- *Cells:* $C_"pack"$ = 200 × 2.48 kg × 1420 J/kgK = 704.3 kJ/K; heat to the coolant $Q_"bc" = U A_c (T_"cell" - T_"fluid,mean")$,
  $U A_c$ = 3.18 kW/K from the laminar gap film (Nu 7.54) in series with slab conduction $L \/ (3 k_perp)$ ($L$ = 10 mm,
  $k_perp$ = 1.15 W/mK) over 21.6 m² of cell faces; time constant 221 s.
- *Coolant:* 39.3 L of AC-110 (metal of inverter, motor and radiator left out: conservative).
- *Chiller:* holds the battery inlet at 30 °C while the duty is ≤ 6.5 kW; above that it runs at 6.5 kW#footnote[The chiller is held at exactly its 6.5 kW rating. With a warmer loop it would deliver somewhat more, so the cooling-side times are conservative. Cabin A/C, which shares the compressor, is not subtracted.] and the loop warms.
- *Split $x$:* re-chosen every 2 s for the least chiller duty with motor outlet ≤ 100 °C and spray ≤ 13.8 kPa.
- *Start:* steady drive, battery inlet 30 °C, cells carrying their 55 kW continuous heat.

#figure(image("td_turbo_duration.png", width: 100%),
  caption: [Temperatures during a 150 kW / 20 L/min turbo at 25 °C (left) and 40 °C (right); dashed = limits, vertical
  line = the motor's rated peak time (`tools/phase1/total_design_deprecated/make_turbo_duration_fig.py`).]) <fig-turbo-time>

#figure(
  table(columns: (1.6fr, 0.8fr, 0.8fr),
    [Limit reached at], [25 °C ambient], [40 °C ambient],
    [*Motor, rated peak time*], [*60 s*], [*60 s*],
    [Inverter $T_j$ 150 °C (target)], [18.2 min], [16.6 min],
    [Cell core 65 °C (USABC, design limit)], [not within 60 min], [not within 60 min],
    [#h(1em) for reference: cell core 45 °C], [32.5 min], [25.2 min],
    [Motor outlet 100 °C (spray at 13.8 kPa, no split left)], [48.2 min], [37.8 min],
    [Inverter $T_j$ 175 °C, inverter inlet 65 °C], [not within 60 min], [not within 60 min],
  ),
  caption: [Allowed turbo time by limit (`results/phase1/total_design_deprecated/turbo_duration.json`).],
) <tab-turbo-time>

- *At 60 s nothing on the cooling side is close to a limit:* $T_j$ 139.7 °C, battery inlet still 30.0 °C, cell core 31.7 °C;
  only 0.9 kW of the battery's 9.0 kW has reached the coolant.
- *Answer:* *the turbo is limited by the motor's rated peak time of 60 s.* The cooling system alone would carry 150 kW for
  ≈ 17 min at 40 °C (18 min at 25 °C), until the inverter reaches its 150 °C target: the battery heat raises the inverter
  inlet, because the inverter sits right after the battery. The cells stay below their 65 °C limit for the whole hour (45 °C would be reached after ≈ 25 / 33 min).
- *For the design:* the cooling loop is not the turbo bottleneck; the motor is. Below the motor's continuous rating
  (≈ 115--140 kW at 600--700 V) there is no motor limit, so a turbo there could run as long as the cooling side allows
  (> 16 min), if the vendor's continuous rating holds at our 4--6 L/min branch flow ([O20]). If a 150 °C inverter limit
  beyond 15 min ever matters: more turbo flow, the 175 °C absolute limit (not reached in 60 min), or more chiller duty.
- *Caveat:* the cell time constant (221 s) uses the laminar film and slab conduction; the 4.8 C gap CFD showed in-cell
  conduction dominates, as assumed here. A 150 kW transient battery CFD would check it.

== Power chain: battery power $P_"elec"$ → shaft power $P_"mech"$
<total-power>
Steady energy balance on the HV bus (`calc/phase1/total_design_deprecated/power_chain.py` → `results/phase1/total_design_deprecated/power_chain.json`; reads the loop results, the
loop model is unchanged). $P_"ac"$ = case power (100 / 55 / 150 kW) = inverter AC output = motor input.
$ P_"elec" = P_"ac" / eta_"inv" + P_"aux", quad P_"mech" = eta_"mot" P_"ac" = P_"elec" - P_"aux" - Q_"inv" - Q_"mot" $
$ P_"aux" = W_"comp" + (W_"pump" + W_"fan") / eta_"DC/DC", quad P_("elec,tot") = P_"elec" + P_"cab", quad
  P_"wheel" = eta_"gear" P_"mech" $
- $eta_"inv"$ 0.98 (Phase 1), $eta_"mot"$ 0.95 ([S3]); compressor $W_"comp" = Q_"ch" \/ "COP"$ on the HV bus ([S13]);
  pump electrical at 0.45 ([S16]); fan 0.30 kW #cite(<hydac>). Pump and fan are 12/24 V parts behind the DC/DC
  converter, $eta_"DC/DC"$ = 0.93 ([S24]). Gear 0.97 ([S25]): shown because its 3 % loss is larger than all thermal aux.
- *Cabin A/C* $P_"cab"$ ([S26]): 1.5 kW electrical at 40 °C (ADAC, Tesla Model Y, 35 °C outside / 20 °C inside,
  steady: 1.3--1.5 kW #cite(<adac2024>); ≈ 1 kW steady for a small sedan #cite(<farrington1999>)), 0 at 25 °C (blower
  only). Pull-down after a hot soak: 3 kW (7 kW thermal at net COP 2.33 #cite(<farrington1999>)), used as a sensitivity.
  It loads the battery and the shared e-compressor (@total-chiller), not the AC-110 loop.
- Neglected (minor, user 11-25): displays, ECUs, lights, BMS, gate drivers, valve actuators (each ≪ 0.1 kW). Cabin
  heating matters only at the cold point (@total-cold).
- Hand check (100 kW, 40 °C): $P_"dc"$ = 100 / 0.98 = 102.04 kW; aux = 2 516 + (10.6 + 300) / 0.93 = 2 850 W →
  $P_"elec"$ = 104.89 kW; 104.89 − 2.85 − 2.04 − 5.00 = 95.00 kW = 0.95 × 100 ✓.

#figure(
  table(columns: (1.3fr, 0.6fr, 0.55fr, 0.55fr, 0.55fr, 0.6fr, 0.6fr, 0.45fr, 0.65fr, 0.95fr, 0.6fr),
    [Point], [$P_"elec"$ [kW]], [$P_"aux"$ [kW]], [$Q_"inv"$ [kW]], [$Q_"mot"$ [kW]], [$P_"mech"$ [kW]], [$P_"mech" \/ P_"elec"$], [$P_"cab"$ [kW]], [$P_("elec,tot")$ [kW]], [$P_"mech" \/ P_("elec,tot")$ (pull-down 3 kW)], [$P_"wheel"$ [kW]],
    [55 kW, 25 °C], [56.89], [0.77], [1.12], [2.75], [52.25], [0.918], [0], [56.89], [0.918 (0.873)], [50.68],
    [55 kW, 40 °C], [57.55], [1.42], [1.12], [2.75], [52.25], [0.908], [1.5], [59.05], [0.885 (0.863)], [50.68],
    [100 kW, 25 °C], [103.62], [1.58], [2.04], [5.00], [95.00], [0.917], [0], [103.62], [0.917 (0.891)], [92.15],
    [100 kW, 40 °C], [104.90], [2.86], [2.04], [5.00], [95.00], [0.906], [1.5], [*106.40*], [*0.893* (0.880)], [92.15],
    [150 kW, 25 °C (10 L/min)], [154.55], [1.49], [3.06], [7.50], [142.50], [0.922], [0], [154.55], [0.922 (0.904)], [138.22],
    [150 kW, 40 °C (10 L/min)#super[r]], [155.68], [2.62], [3.06], [7.50], [142.50], [0.915], [1.5], [157.18], [0.907 (0.898)], [138.22],
    [Turbo short, 25 °C], [154.87], [1.81], [3.06], [7.50], [142.50], [0.920], [0], [154.87], [0.920 (0.903)], [138.22],
    [Turbo short, 40 °C], [156.00], [2.94], [3.06], [7.50], [142.50], [0.913], [1.5], [157.50], [0.905 (0.896)], [138.22],
    [Turbo long, 40 °C], [158.70], [5.64], [3.06], [7.50], [142.50], [0.898], [1.5], [160.20], [0.890 (0.881)], [138.22],
  ),
  caption: [Power chain of the integrated loop (`results/phase1/total_design_deprecated/power_chain.json`, rerun 11-29). #super[r] chiller-outlet limit relaxed (@tab-balance). Pull-down: $P_"cab"$ = 3 kW at both ambients (first minutes after a hot soak; an upper bound at 25 °C).],
) <tab-power>

#heading(level: 4, numbering: none, outlined: false)[Reading]
- *Where the power goes (100 kW, 40 °C):* of 104.9 kW from the battery, motor loss 5.0 kW (4.8 %), aux 2.85 kW (2.7 %),
  inverter loss 2.04 kW (1.9 %); 95.0 kW at the shaft (90.6 %), ≈ 92 kW at the wheels.
- *Aux is the smallest of the three losses but the only one the loop design moves.* The compressor dominates
  (2.52 of 2.85 kW); pump + fan + DC/DC ≈ 0.33 kW.
- *Cabin A/C on a hot day is about half the thermal aux* (1.5 vs 2.85 kW at 100 kW; 1.5 vs 1.42 kW at 55 kW):
  $P_"mech" \/ P_("elec,tot")$ 0.906 → 0.893 (100 kW), 0.908 → 0.885 (55 kW). Equal in both loops → D54 unchanged.
- *Integrated vs separate* (same chain, @app-separate): $P_"mech" \/ P_"elec"$ 0.913--0.927 separate; at 100 kW / 40 °C
  the integrated loop draws 0.89 kW more battery power, at 25 °C 0.07 kW more.
- *[O18] Aux current heats the battery.* The loop model takes $I = P_"ac" \/ (eta_"inv" V)$ and ignores the aux current.
  With it, $Q_"batt"$ rises by $(P_"elec" \/ P_"dc")^2 - 1$ = +5.7 % at 100 kW / 40 °C (+227 W; compressor ≤ +91 W),
  +1.5 kW cabin A/C adds another ≈ +122 W. Second order: not fed back into the loop.
- *150 kW / turbo:* the instantaneous $I^2 R$ is 9.2--9.7 kW but the short cases store it in the pack; the long turbo
  (battery steady) is the bound: aux 5.61 kW, $P_"mech" \/ P_"elec"$ 0.898.
- *Cold start* is the lowest point of all: $P_"mech" \/ P_("elec,tot")$ 0.873 at 55 kW and −20 °C, set by cabin
  heating (@total-cold).

== Error budget
<total-errors>
#figure(
  table(columns: (1fr, 2fr),
    [Kind], [Items],
    [Computed], [heat loads from stated efficiencies and cell resistance; temperature chain and energy balance (≤ 1 %); battery manifold and gap (network + CFD); inverter junction (module CFD, shifted with a Phase 1 slope); pipe friction],
    [Assumed], [cabin A/C [S26] and heating [S27], cold DCIR [S28], DC/DC and gear efficiencies [S24, S25]; motor efficiency [S3]; radiator $U A$ [S9]; chiller COP [S13] and minimum outlet [S11]; spray and chiller Δp [S15]; pipe length [S14]; pump efficiency [S16]; part masses [S22]],
    [Moves the sizing most], [radiator $U A$ ($U A_10$ 250 → 6.67 kW chiller, 500 → 5.26 kW; below 10 L/min extrapolated, D66) and motor efficiency (0.93--0.94 needs a second cooler at the sizing point; 0.92 reference only); battery DCIR basis (BOL → 1.25×: +0.57 kW, D65)],
  ),
  caption: [What is computed and what is assumed.],
)

== Open items and next steps
<total-next>
+ *Fast-charge mode:* two tracks decided (D73); V2 normally closed without V5 (D71). *Open:* Track 1 light-frame HX and a
  SWEP selection for AC-110; *eP80 point at 120 L/min*; Track 2 dielectric quality limits (AmpCool) and the charger
  interface (no standard, B15).
+ *D54:* re-run 11-30 with the D69/D70 part list and the 6 L tank (@app-separate). *Open:* masses of the Rheinmetall valves and the
  chiller, cost.
+ *Turbo mode (@total-turbo):* duration 60 s by the motor's rated peak (D74); *motor thermal model for our spray cooling (D60)* to see if it is longer; inverter manifold ≤ 10.7 kPa at 20 L/min; confirm the
  Concentric 200 variant for 20 L/min at ≈ 133 kPa (fallback: OP80 + reservoir heater); chiller AC-110 Δp at 20 L/min (assumed ≈ 47 kPa at the 15.8 L/min branch flow, the largest head term).
+ *Inverter:* run a `jetc` inlet-temperature sensitivity to replace the A + E slope ([O6]); optional `mod_par_q3.33_c24`
  and `mod_par_q1.67` for a mesh-consistent `par` comparison.
+ *Hot-day strategy* (battery inlet 35 °C, second cooler) to close the aux.-power gap ([O14]).
+ *Motor (reference decided, D64):* branch flow below the 8 L/min rating ([O20]), *to be discussed*; spray thermal resistance with a loss map (replaces $eta_"mot"$).
+ *Radiator and chiller:* *bench-verify HYDAC $U A$ with AC-110 at 1.5--10 L/min* (D63, D66: now extrapolated below 10 L/min); *chiller oil-side Δp (30 kPa assumed)* and AC-110 rating (B16); refrigerant choice and cycle COP.
+ *Cold start* (@total-cold): *LFP power limit at −20 °C*, SB 2.0 cold DCIR data, *inverter at the cold-start flow*, pump curve × loop resistance vs temperature.
+ *Brief items still missing* (end-of-prototype review, @total-review2): *reliability and single point of failure* (FMEA);
  *fluid compatibility and fault isolation*; *mode / control table* and a *separate-baseline schematic*; *cost and
  volume*; *temperature uniformity* integrated vs separate. Serviceability (Das frame).
+ *Professor:* may the 30 s peak be treated as a transient?

= Cold start (−20 °C): a different operating regime
<total-cold>
Treated on its own (user 11-25) because nearly everything runs the other way from the warm points of @total-loop: the
loop must _add_ heat to the battery instead of removing it, the radiator is bypassed and the chiller is off, the compressor and fan
are off, the coolant is 15× more viscous, and the largest electrical load is cabin heating. Code:
`calc/phase1/total_design_deprecated/power_chain.py`, key `cold_m20` in `results/phase1/total_design_deprecated/power_chain.json`.

== Coolant viscosity and the pump
<total-cold-pump>
#figure(
  table(columns: 7, [T [°C]], [−30], [−20], [−10], [0], [30], [40],
    [$nu$ [cSt]], [423], [170], [80], [43 (datasheet 41.1)], [11.3], [8.1]),
  caption: [AC-110 kinematic viscosity: datasheet at 0/40/100 °C #cite(<ampcool>), Walther fit extrapolated below 0 °C (`calc/fluids.py`, `results/phase1/total_design_deprecated/review_checks.json`; pour point −57 °C).],
)
- At −20 °C $nu$ is 15× the 30 °C value. Laminar losses (gyroid, battery manifold, pipes, plate chiller, radiator) scale
  with $nu$ at fixed flow; the spray orifice does not.
- Warm-up path (battery + inverter + motor spray + pipes, ≈ 20 kPa of mostly viscous loss when warm): a centrifugal pump
  sized for ≈ 50 kPa would move only ≈ 2 L/min until the fluid warms (≈ 0.67 L/min per inverter module; the estimate
  before D62, `report/phase1/pump/pump_notes.typ`).
- Worked warm-up path at −20 °C, 10 L/min ($"Re"_"pipe"$ = 78, all flow through the motor, radiator bypassed): piping 88.7 + fittings 2.9 +
  motor spray 40.5 + inverter core 36.5 + inverter manifold 4.0 + battery manifold 4.2 = *176.9 kPa*, before the small
  parts. With them (D69, `calc/phase1/small_parts/small_parts.py`): filter F2 67.9 (element 59.1, viscous) + split-valve port 2.0 + bypass
  valve 4.6 → 251 kPa at 10 L/min, above the 170 kPa relief V4 (DOE inverter inlet ≤ 25 psi). With all flow through the
  motor (x = 1) the pump would run at the relief-limited 7.20 L/min, but the spray ring would then take 21.0 kPa, above the
  DOE 13.8 kPa (review T2).
- *Cold-start rule (D75, user 11-30):* V1 opens the chiller branch too, with the chiller and compressor off; the radiator
  stays bypassed (V3); the pump speed is limited so the spray stays at 13.8 kPa. The spray Δp is turbulent ($prop rho u^2$),
  so the motor takes at most 5.83 L/min at any temperature; the chiller branch is laminar (30 kPa at 10 L/min and 30 °C
  scaled with the viscosity, × 15.1 → 453 kPa at −20 °C) and takes 0.37 L/min when cold, more as the oil warms, until the
  loop is back at 10 L/min. At −20 °C: *6.20 L/min* (2.07 L/min per inverter module), outlet 140 kPa, head 143.5 kPa with
  the suction strainer, ≈ 33.0 W electrical at $eta$ = 0.45 (`calc/phase1/total_design_deprecated/power_chain.py`). The warm-up is unchanged: the idle
  chiller removes no heat.
- *Resolved by D62, and the cold condition picked the pump:* a positive-displacement oil pump removes the ≈ 2 L/min
  starvation. Of the two candidates, only the Concentric 200 e-OP is rated for −20 °C (−30 to +120 °C; ≤ 174 kPa within
  its 2 bar spec point; 143.5 kPa under the D75 rule); the EMP OP80 is rated for oil ≥ 0 °C and would need a reservoir heater. New constraint: the
  pump inlet must stay ≥ −0.3 bar, so the suction line is short and 20 mm ID (@total-bop). Still open: the strainer's
  real Δp at −20 °C (5 kPa budget) and a bench check of the pump at −20 °C.
- Das #cite(<das2026>) names the same effect for glycol and dielectric coolants (higher pump power, poorer uniformity,
  local freezing at cold inlets).

== Operating point and assumptions
<total-cold-point>
- −20 °C ambient; pack and coolant soaked at −20 °C; 55 kW continuous drive.
- Warm-up valve setting (D75): radiator bypassed (V3), chiller branch open with the chiller and compressor off, pump speed limited for the motor spray → no compressor, no fan. Drive and battery heat stay in the
  loop and warm the pack (waste-heat use, the reviews' main integrated-loop gain #cite(<esen2026>)).
- *Cabin heating [S27]: 3.7 kW electrical*, resistance heater (our loop has no heat pump and no heater core). DOE/ANL
  #cite(<doe2024cold>), Fig. 6: HVAC including battery thermal management 1.8--3.7 kW at 0 °F (−18 °C) and 20 °F (−7 °C)
  for a 22 °C cabin; 3.7 kW = the resistance-heater-only BEV at 0 °F. Same record: convection HVAC "typically 2,000 to
  4,000 W", heat pump −38 % at 20 °F. Our battery is warmed by drive heat, so 3.7 kW is an upper bound for the cabin alone.
- *Battery resistance at −20 °C [S28]: ×4.33* the 25 °C design DCIR (1.25 × 0.65 mΩ, D65), *measured* on prismatic 40 Ah LFP cells by
  impedance spectroscopy (Wu et al. #cite(<wu2021>), Table 2, 100 % SOC): $R_Omega + R_"ct"$ = 4.92 + 34.08 = 39.00 mΩ at
  −20 °C vs 4.40 + 4.61 = 9.00 mΩ at 25 °C. The ohmic part barely changes (×1.12); charge transfer sets the rise (×7.4).
  Bounds ×3--×5 from the P3 white paper #cite(<p3_2024>) (≈ 5× for Li-ion cells in general, chart "illustrative"; 3×
  for LFP-cathode charge transfer, cited from Ma et al. 2018). Transfer caveats: small-signal EIS (at drive current the
  charge-transfer resistance is lower → ×4.33 is on the high side for $I^2 R$), 100 % SOC only, diffusion below 10 mHz
  left out (raises DC resistance), a different cell. ×1 is kept as the slow bound.
- Warm-up time −20 → +15 °C:
  $ t = (C_"pack" + C_"coolant") Delta T \/ dot(Q)_"in", quad dot(Q)_"in" = Q_"inv" + Q_"mot" + Q_"batt" $
  pack 704.3 kJ/K (SB 2.0); circulating AC-110 34.1 L (39.3 L minus the 5.2 L radiator; $rho$ 830 kg/m³, $c_p$
  2051 J/kgK at −2.5 °C → 58.1 kJ/K); no loss to ambient; heat rates held at their −20 °C values.

== Power chain and warm-up
<total-cold-result>
#figure(
  table(columns: (1fr, 0.7fr, 0.6fr, 0.8fr, 0.7fr, 0.8fr, 0.7fr, 0.9fr, 0.9fr),
    [Battery R at −20 °C], [$P_"elec"$ [kW]], [$P_"cab"$ [kW]], [$P_("elec,tot")$ [kW]], [$P_"mech"$ [kW]], [$P_"mech" \/ P_("elec,tot")$], [$Q_"batt"$ [kW]], [Heat into pack + coolant [kW]], [Warm-up −20 → +15 °C [min]],
    [×1 (slow bound)], [56.16], [3.7], [59.86], [52.25], [*0.873*], [1.38], [5.25], [85],
    [×3], [56.16], [3.7], [59.86], [52.25], [0.873], [4.13], [8.01], [56],
    [*×4.33 (Wu 2021, design value)*], [56.16], [3.7], [59.86], [52.25], [0.873], [*5.97*], [*9.84*], [*45*],
    [×5], [56.16], [3.7], [59.86], [52.25], [0.873], [6.89], [10.76], [41],
  ),
  caption: [Cold start at 55 kW, −20 °C (`results/phase1/total_design_deprecated/power_chain.json`, `cold_m20`). Same chain as @total-power; pump 33.0 W (D62 PD pump, 6.20 L/min at 143.5 kPa head, cold-start rule D75, D69) ÷ 0.93 DC/DC, compressor and fan 0.],
) <tab-cold>
Hand check (×1): 1.12 (inverter) + 2.75 (motor) + 1.38 (battery) = 5.25 kW; (704.3 + 58.1) kJ/K × 35 K / 5.25 kW =
5 081 s = 84.7 min ✓.

#heading(level: 4, numbering: none, outlined: false)[Reading]
- *Lowest point of the power chain:* $P_"mech" \/ P_("elec,tot")$ 0.873, against 0.885--0.893 on a 40 °C day
  (@tab-power). Cabin heating (3.7 kW) is the whole difference; the thermal-management aux almost vanishes (pump 35 W incl. DC/DC).
- *The integrated loop's advantage shows here:* drive heat (3.87 kW) warms the pack without a battery heater. A separate
  loop needs one (DOE/ANL count battery thermal management inside their 1.8--3.7 kW). This is the cold half of the D54
  comparison (@app-separate), which was warm-only.
- *The cold battery heats itself:* at the measured ×4.33 the pack's own $I^2 R$ (5.97 kW) exceeds the drive heat
  (3.87 kW) and cuts the warm-up from 85 to *45 min* (41 min at ×5). The resistance falls as the pack warms, so the
  real time lies between 45 and 85 min.
- *Superseded:* the earlier 106 min (55 kW) / 58 min (100 kW) counted drive heat only and the pack only.
- *Caveats:* (1) at ×5 the pack drops ≈ 60 V of 650 V at 92 A; whether an LFP pack at −20 °C can deliver 55 kW at all
  (power derating) is not checked. (2) The inverter at 2.07 L/min per module in 170 cSt oil is not modelled. (3) No
  heat loss to ambient → the warm-up times are lower bounds.

== Open items for the cold start
<total-cold-open>
+ *LFP discharge power limit at −20 °C* (the 55 kW point may need derating).
+ *SB 2.0 cold DC-pulse resistance* to replace the Wu ratio in [S28].
+ *Inverter $T_j$ at the cold-start flow* (2.07 L/min per module, 170 cSt), or a pre-warming strategy.
+ *Pump at −20 °C:* Concentric 200 bench check and suction strainer Δp (pump chosen for the cold rating, D62; `report/phase1/pump/pump_notes.typ` §3).
+ *Cabin heat from the loop* (heater core or heat pump on the AC-110 loop) instead of a 3.7 kW resistance heater.

= Records
<total-records>
== Index of assumptions [S\#] and observations [O\#]
<total-so-index>
Definitions sit in this file, in `report/phase1/battery/battery_notes.typ` and in `report/phase1/motor/motor_notes.typ` (compiled
2026-11-22, statuses updated 11-30; *bold* labels = assumptions that move a sizing result and observations still open). The Phase 1 record (`report/phase1/inverter_deprecated/process.pdf`) has its own numbering.

#figure(
  table(columns: (0.45fr, 2.6fr, 1.5fr, 1.6fr),
    [Label], [Meaning], [Defined in], [Status],
    [S1], [One loop flow of 10 L/min (DOE inverter limit) in series through battery and inverter], [@total-arch-modes], [holds (drive mode)],
    [S2], [No heat exchange in pump or pipes; battery outlet = inverter inlet], [@total-arch-modes], [holds],
    [*S3*], [Motor efficiency 0.95 (battery note used 0.92)], [@total-loads], [assumed; HVH250 map ≈ 0.93--0.958 (read by eye), 0.92 = reference only (11-29)],
    [S4], [Battery heat is $I^2 R$ only (no reversible heat, busbar or contact losses)], [@total-loads], [holds],
    [S5], [Cell geometry and stacking; even flow split over the gaps], [battery: Gap model], [superseded by the manifold (battery §3, §8)],
    [S6], [Gap tolerance ±0.2 mm], [battery: Gap model], [holds],
    [S7], [Battery ports as $K = 3$ in a 12 mm port (2.64 kPa)], [battery: Gap model], [superseded: SB 2.0 manifold 269 Pa],
    [S8], [Cells upright, coolant flows upward], [battery: Gap model], [holds],
    [*S9*], [Radiator oil-side $U A$ = 300 W/K at 10 L/min from the HYDAC catalogue, scaled ∝ $dot(V)^(0.565)$ with the branch flow (D66)], [@total-rad, @total-split], [catalogue at ≥ 10 L/min; extrapolated below (11-29)],
    [S10], [Battery inlet target 30 °C], [@total-basis], [holds],
    [*S11*], [Chiller outlet ≥ 15 °C (evaporator ≈ 5 °C, 10 K approach)], [@total-chiller], [holds],
    [S12], [Motor coolant outlet ≤ 100 °C], [@total-basis], [holds],
    [*S13*], [Chiller COP 2.5 at 40 °C, 3.5 at 25 °C ambient], [@total-chiller], [assumed],
    [S14], [Pipes: 6 m of 16 mm ID], [@total-dp], [placeholder],
    [*S15*], [Motor spray ring 25 × 1.2 mm, $C_d$ 0.6; chiller Δp model], [@total-dp], [assumed],
    [*S16*], [Pump electrical efficiency 0.45], [@total-pump], [assumed (team sheet)],
    [S17], [Motor jacket geometry (0.26 m mean diameter, 4.4 turns, 3.59 m)], [motor: Spray vs jacket], [holds],
    [S18], [Suresh Eq. 5 read as period 2λ = 2 mm], [battery: First gap CFD], [holds],
    [S19], [Zhao fins (Al, 1 mm, 5 mm pitch, 3 mm) in a 4 mm gap], [battery: First gap CFD], [holds],
    [S20], [Asymmetric wavy fin edge (10 mm period, +0.2/−2.0 mm)], [battery: First gap CFD], [holds],
    [S21], [Cell represented by its 0.5 mm Al can only], [battery: First gap CFD], [superseded: anisotropic-core CFD],
    [S22], [Separate baseline: 6 m pipe per loop, same spray ring and chiller model; part masses], [@total-separate], [holds],
    [S23], [Turbo flow scaling: inverter manifold ∝ $V^2$, radiator/chiller Δp ∝ $V$, battery manifold log-log 10--80 L/min, pipe Blasius above Re 2300, radiator $U A$ ∝ branch flow#super[0.565] (D66)], [@total-turbo], [assumed (new 11-25)],
    [S24], [DC/DC converter efficiency 0.93 for the 12/24 V pump and fan], [@total-power], [assumed],
    [S25], [Gear (single-speed reducer) efficiency 0.97], [@total-power], [assumed],
    [*S26*], [Cabin A/C 1.5 kW electrical at 40 °C, 0 at 25 °C; 3 kW pull-down (ADAC 2024, NREL 1999); shares the e-compressor with the chiller], [@total-power, @total-chiller], [assumed (new 11-25)],
    [*S27*], [Cabin heating 3.7 kW electrical at −20 °C (resistance heater, DOE/ANL 2024)], [@total-cold-point], [assumed (new 11-25)],
    [*S28*], [Battery resistance at −20 °C = ×4.33 the 25 °C value (Wu 2021, EIS on 40 Ah LFP); bounds ×3--×5 (P3 2022)], [@total-cold-point], [measured ratio, other cell (11-25)],
    [*S29*], [Battery heat at 1.25 × the begin-of-life DCIR (0.65 mΩ) in every mode (D65)], [@total-loads], [*assumed* (11-29)],
    [*S30*], [Fast-charge station coolant: water-glycol ≤ 20 °C, 100 L/min (Track 1); Track 2 charger supplies AC-110 at 20 °C], [cooling: D71, D73], [*assumed* (11-30), no standard (B15)],
    [*S31*], [Track 1 HX light frame 2.5 kg on the B427-type plate pack (≈ 17 kg)], [cooling: D73], [*assumed* (11-30)],
    [S32], [Driving penalty 2.6--4.2 W/kg carried (C#sub[rr] 0.010, WLTC PKE 0.35 m/s², regen 60 % / none, drivetrain 0.85)], [cooling: D71], [assumed (11-30)],
    [S33], [Rheinmetall valve masses 0.5 kg each (V1, V2, V3; not published)], [small parts: D70], [assumed (11-30)],
    [*S34*], [FKM / HNBR (fluorosilicone for V5) compatible with AC-110 (datasheet "compatible: yes", no elastomer list)], [small parts §2], [*assumed*; AmpCool or soak test],
    [*S35*], [Rear-wheel drive: one traction motor (HVH250-090) on one inverter carries the whole drive power (55 / 100 / 150 kW); no front motor], [@total-loads; motor: D64], [*assumed* (user, 11-30, D76)],
    [O1], [Battery voltage vs the old USABC 420 V cap], [@total-basis], [resolved 11-17],
    [*O2*], [Fast charge: 10 min to 80 %], [@total-basis, @total-sb2], [addressed by D58; heat to an external cooler (D67); two tracks (D73), Track 1 HX sized (D71); *light-frame HX, eP80 curve and charger interface open*],
    [O3], [100 kW peak treated as steady is an upper bound (SB 2.0: +0.17 K per cell in 30 s)], [@total-loads], [holds],
    [O4], [Code's Nu 7.54 vs 8.235: $h$ about 8 % conservative], [battery: Gap model], [holds],
    [O5], [Do Zhao's fin gains transfer to our gaps?], [battery: Gap model], [answered by CFD: no],
    [*O6*], [Inverter $T_j$ slope taken from A + E, not the selected `jetc`], [@total-split], [caveat],
    [O7], [At 150 kW the chiller duty stays below the 100 kW sizing point], [@total-split], [changed 11-29 (D66): 150 kW / 40 °C at 10 L/min infeasible (chiller outlet 9.2 °C); with the turbo flow 6.27 ≈ 6.29 kW],
    [*O8*], [At 0.93--0.94 (lower part of the HVH250 map) the 100 kW / 40 °C point needs a second cooler; 0.92 = reference only], [@total-split], [*open*: motor loss map (11-29)],
    [O9], [Pump head 39.4--51.3 kPa with filter and valve ports (D69), highest at 55 kW / 40 °C], [@total-dp], [holds],
    [O10], [Motor jacket in AC-110 is laminar → spray cooling], [motor: Spray vs jacket], [holds (D53)],
    [O11], [S2 numerics: sheared mesh, 5 % heat loss], [battery: First gap CFD], [holds],
    [O12], [Energy deficit 0.6--1.7 % (conduction through the inlet face)], [battery: First gap CFD], [holds],
    [O13], [Even split assumed in the gap CFD], [battery: First gap CFD], [resolved: manifold],
    [*O14*], [Integrated loop better for the inverter, worse for the compressor on hot days], [@total-separate], [*open* (hot-day strategy)],
    [O15], [Best inverter feed depends on the binding limit: fixed flow → `par` ≈ 9 K cooler; Δp/pump power → `jetc`], [@total-dp, @total-turbo], [resolved 11-25: `jetc` kept for turbo (user)],
    [O16], [$T_(j,"max")$ 162.0 °C at 150 kW and 10 L/min, above the 150 °C target], [@total-split, @total-turbo], [resolved 11-25 by the turbo flow: 140.1 °C (11-29)],
    [O17], [Inverter reaches steady state in ≈ 2 s, so every 150 kW event (also the DOE 30 s peak) needs the turbo flow], [@total-turbo], [holds (estimate)],
    [O18], [Aux and cabin current raise battery $I^2 R$ (+5.7 % at 100 kW / 40 °C from aux), not fed back into the loop], [@total-power], [holds (second order)],
    [O19], [Cold start is the lowest $P_"mech" \/ P_("elec,tot")$ (0.873); battery self-heating (×4.33, Wu 2021) cuts the warm-up from 85 to 45 min], [@total-cold-result], [holds (no ambient loss)],
    [*O20*], [Motor branch flow (1.5--5.2 L/min at 40 °C and in turbo) is below the reference motor's 8 L/min rating condition (HVH250-090)], [@total-motor], [*open*, to be discussed (11-29)],
    [O21], [The on-board fast-charge HX is heavy: industrial SWEP B427 frame 45 kg (115--190 W while driving)], [cooling: D71], [addressed by the two tracks (D73): light frame ≈ 17 kg / HX at the charger],
    [O22], [At a 20 °C inlet the 4.8 C core-to-inlet rise is unchanged (32.69 vs 32.63 K): in-cell conduction dominates], [battery §4.8 C CFD], [holds (CFD 11-30)],
    [O23], [A turbo ends at the motor's rated peak time (60 s); the cooling loop alone lasts ≈ 17 min at 40 °C (inverter $T_j$ 150 °C)], [@total-turbo-time], [holds (D74; motor at vendor cooling)],
    [*O24*], [Brief items not yet covered: reliability and single point of failure, fluid compatibility and fault isolation, separate-baseline schematic, cost and volume, temperature uniformity integrated vs separate (mode/control table done 11-30, @tab-modes; sizes, masses and prices @tab-dims)], [@total-review2, @tab-key-open], [*open* (11-30)],
  ),
  caption: [Phase 2 assumptions and observations.],
  kind: table,
)

== Consistency review of the decided parts (2026-11-29)
<total-consistency>
Before the chiller and the small parts were chosen, the decided parts (inverter D59, battery D58, motor reference D64,
pumps D62, radiator D63) were checked against each other and against the code (user, 11-29; merged from
`consistency_bop_draft.md` after the user's check 11-29). Findings and how each was closed:

#figure(
  table(columns: (0.3fr, 2.2fr, 1.6fr, 1.5fr),
    [\#], [Finding], [Effect], [Resolution],
    [C1], [Battery drive heat used 0.65 mΩ (begin of life) in `phase2_loop.py` while the notes and the fast-charge case used 1.25 × 0.65 mΩ: two bases in one pack], [battery 1.21 / 4.00 / 9.01 kW instead of 0.97 / 3.20 / 7.21 kW (55 / 100 / 150 kW); chiller 4.82 → 5.39 kW alone], [*D65*: 1.25× in every mode],
    [C2], [Radiator $U A$ 300 W/K is the catalogue point at 10 L/min, but the radiator only gets the motor-branch flow (1.5--5.9 L/min); the catalogue trend is $U A prop dot(V)^(0.565)$], [chiller 4.82 → 5.69 kW alone; with C1 6.29 kW; 150 kW / 40 °C at 10 L/min becomes infeasible; the old "UA 250" sensitivity understated this (fixed $x$)], [*D66*: $U A(dot(V))$ in the model; HYDAC test below 10 L/min first priority (request.md B14)],
    [C3], [DOE inlet-pressure limit (≤ 25 psi = 172 kPa) listed but never checked; the pump outlet is the inverter inlet], [cold start already 176.9 kPa at 10 L/min, −20 °C, before any filter; with the D69 filter and valves 251 kPa], [relief V4 at 1.7 bar upstream of the filter, filter with own bypass (*D69*, `small_parts_notes.typ`); cold flow relief-limited to 7.24 L/min (11-29)],
    [C4], [One chiller drawn for both modes; the drive-chiller Δp law (30 kPa at 10 L/min, laminar) would take 240--360 kPa at 80--120 L/min, above the eP80's 200 kPa], [fast-charge path not closed], [*D67*: own fast-charge HX to an external cooler; P&ID redrawn],
    [C5], [Fast-charge line size undefined; 16 mm loses 286 / 620 kPa at 80 / 120 L/min], [--], [32 mm ID (*D69*)],
    [C6], [Cold-start text written for the old centrifugal pump at ≈ 2 L/min], [stale], [rewritten for the D62 PD pump (65.5 W at 10 L/min; 46.3 W at the relief-limited 7.20 L/min since the D69 parts); `power_chain.py` rerun],
    [C7], [Cold start "radiator and chiller closed" leaves the motor branch without a path past the radiator], [missing part], [radiator bypass V3 (*D69*; electric 3-way valve since D70); chiller branch shut by V1 at $x$ = 1 (since D75: chiller branch open, chiller off, pump speed-limited)],
    [C8], [D54 tank basis 0.6 kg + 1 L, but the 39.3 L inventory expands 3.7 L (−40 → 100 °C)], [tank undersized], [5 L tank (*D69*); 6 L since 11-30 (review T1, FC Track 1 volume); D54 re-run done],
    [C9], [`separate_baseline.py` docstring "battery gaps 7.7 L" (SDI era); code computes 22.1 L], [comment only], [fixed],
    [C10], [Terms table "FC (10→80 %)"; USABC is 80 % of usable energy in 10 min], [wording], [fixed],
    [C11], [steps.md D62 turbo head 95.6 kPa vs 95.5 kPa in the results], [rounding], [noted],
    [C12], [`cooling_notes.typ` status table held the pre-D65/D66 chiller and $U A$], [stale], [fixed],
  ),
  caption: [Consistency review of 11-29: findings C1--C12.],
)

Checked and consistent: heat loads ($P(1\/eta - 1)$ inverter, $P(1 - eta)$ motor, energy balance ≤ 0.6 %); fast-charge heat
71.3 kW = 200 × (4.8 × 138 A)² × 1.25 × 0.65 mΩ; loop $T_j$ vs the 65 °C-inlet spec (slope 1.05 K/K still borrowed, [O6]);
turbo head 95.5 kPa = chiller 60 + pipes 29 + rest (133.1 kPa with the D69 filter and valves); AC-110 expansion coefficient in `fluids.py` = datasheet. Not covered
by any part yet: USABC fast charge at −10 °C in 30 min (heating).

== End-of-prototype review (2026-11-30)
<total-review2>
Checked by the user 11-30 (merged from `project_review_draft.md`); second review after C1--C12 above.

=== What was fixed while checking (11-30, no decision needed)

#table(columns: 4,
  [\#], [Where], [Was], [Now], [F1], [Fig. 1 P&ID (`figs/phase1/total_design_deprecated/fig20_loop_pid*.png`)], [no small parts; fast-charge HX "≤ 100 kPa"; one track], [tank, strainer F1, filter F2, relief V4, split valve V1, bypass V3 drawn; Track 1 with 2 × normally-closed V2, HX 78.9 kPa (≤ 91.7); Track 2 noted], [F2], [small-parts layout (`sp1_layout.png`)], [check valve V5 drawn], [V5 removed; V2 marked NC], [F3], [total design, chiller section], [fast-charge HX "SWEP B25T/B220/B320T class, ≤ 100 kPa"], [B427-type pack, 2-pass, 25 plates, light frame (D71, D73)], [F4], [cooling notes, FC HX table and status table], [same, and no fast-charge row], [updated; two-track row added], [F5], [pump notes], [fast-charge "HX ≤ 100 kPa", envelope row "TBD", open items for a "fast-charge chiller"], [Track 1 numbers (≈ 187 kPa, ≈ 830 W at η 0.45); stale open items closed], [F6], [motor notes, cooling notes], [turbo duration "set by the motor, TBD"], [60 s rated peak; cooling side ≈ 17 min (D74)],
)

=== Coverage of the brief (Phase 2, items 1–5 and the evaluation criteria)

#table(columns: 3,
  [Brief item], [Status], [Gap], [1) Schematics of the separate and the integrated system, with pump, reservoir, filter, distributor, valves, HX, *sensors and control*], [integrated: Fig. 1 + the small-parts layout (sensors there) ✓], [*separate baseline (fig. 21) shows only pump–components–HX*: no tank, filter, valves or sensors; *control (what each valve does in each mode) is spread over the text, not one control table*], [2) Heat loads and temperature limits with sources; assumptions with sensitivity], [✓ (heat loads, DOE/USABC limits, [S]-index, error budget, key-assumption table)], [the cell limit is stated three ways: USABC 65 °C (battery notes), literature 35/40 °C, 45 °C (D74 assumption). Pick one design value], [3) Series / parallel / mixed paths; inlet temperatures, flows, total heat, rise, Δp, pump and HX sizing], [✓], [--], [4) Fluid compatibility with cells, motor windings/insulation, inverter package and seals; leakage, moisture, contamination, degradation, *fault isolation*], [partial: elastomers assumed (FKM/HNBR, [S34]); moisture effect unquantified; battery fouling studied; valve fail-safes], [*no consolidated compatibility and fault-isolation section*], [5) Separate vs integrated: parts, *cost*, mass, *volume*, aux power, peak temperature, *temperature uniformity*, under the same conditions], [parts, mass, aux power, T\_j ✓ (D54)], [*cost and volume not estimated*; temperature uniformity not compared between the two designs], [Reliability: maldistribution, clogging, leakage, fluid degradation, *single point of failure*], [parts exist (manifold Monte Carlo, slot fouling, ageing; valve fail-safes)], [*no reliability section, and the single point of failure of the integrated loop is not discussed*: one drive pump and one fluid serve inverter, motor and battery. A pump or leak failure stops all three, whereas the separate design keeps one loop alive],
)

=== Technical findings (open, need a decision or a fix)

#table(columns: 4,
  [\#], [Finding], [Numbers], [Proposed fix], [T1], [*Expansion tank too small once the Track 1 fast-charge loop is counted.* The 5 L tank (C8) was sized on the 39.3 L drive inventory; the FC branch (HX 4.9 L, 3 m of 32 mm line 2.4 L, pump/strainer ≈ 0.5 L) shares the tank], [0.094 × 47.1 L + 1 L = *5.4 L* > 5 L], [6 L tank for Track 1 (Track 2: the charger keeps the level)], [T2], [*Cold start puts all flow through the motor spray ring above the DOE motor Δp.* In drive the split is capped at 13.8 kPa, but at −20 °C V1 sends everything (x = 1) through the motor], [21.0 kPa at 7.20 L/min (40.5 kPa at 10 L/min) > 13.8 kPa], [small spray-ring bypass (fixed orifice or V3-type valve) for the warm-up, or state that the DOE limit applies at rated temperature only], [T3], [*No pressure rating for the immersion pack.* Drive: the pack sits on the pump suction side (near tank pressure). Fast charge Track 1: battery inlet ≈ 64 kPa gauge, eP80 outlet ≈ 187 kPa; Track 2: set by the charger pump], [≈ 0.6 bar at the pack in Track 1], [requirement: pack enclosure ≥ 1.5 bar design (2 × 0.64 + margin) or limit the FC pump pressure; Track 2 charger must regulate], [T4], [*DOE compliance should be stated, not only the turbo.* At the DOE flow cap (10 L/min), the 150 kW / 30 s peak gives T\_j 162.0 °C: above our 150 °C target, below the 175 °C absolute limit. The inverter is steady within ≈ 2 s ([O17]), so the 30 s peak is a steady point], [162.0 °C < 175 °C], [one sentence in the status table: the DOE 150 kW peak is met at 10 L/min within 175 °C; the turbo (20 L/min) is our extension beyond DOE and keeps 150 °C], [T5], [In turbo the inverter Δp in the model is 18.3 kPa (core 3.06 + manifold reserve 15.2, scaled ∝ V²) > DOE 13.8 kPa. It is already stated as a manifold requirement (≤ 10.7 kPa at 20 L/min), but the pump head (133 kPa) carries the 15.2], [18.3 kPa], [keep as requirement; say in the turbo table that the head is conservative by ≈ 4.5 kPa], [T6], [*Battery cells at the sizing point vs the cell limit.* 100 kW treated as steady: battery 30 → 43.5 °C, hottest cell face ≈ 44 °C. That is within USABC 65 °C but at the edge of the 45 °C used in D74 and above the literature 35/40 °C], [≈ 44 °C], [same as item 2 of §2: one design cell limit; note that 100 kW steady is an upper bound], [T7], [Fast-charge dead legs: in Track 2 (no V2) and in Track 1 between the tee and the closed V2, stagnant AC-110 and trapped air sit at the stubs], [--], [bleed points (V6) at both FC tees; short stubs], [T8], [Final report LaTeX (`report/final_report/report.tex`, last changed 11-22) predates D60–D74], [--], [expected: assembly at the final revision; list the decisions to carry over],
)

=== Logic checks that pass

- *Loop order and temperature zones:* battery (30 °C) → pump → inverter (inlet = battery outlet, 43.5 °C at the sizing point, ≤ 65 °C) → motor/radiator vs chiller. Every component inlet is within its DOE/USABC limit at all six drive points; the energy balance closes within 1 %.
- *Δp per component within DOE 13.8 kPa in drive:* inverter 4.7, motor spray ≤ 13.8 (capped). Pump outlet ≤ 51 kPa drive / ≤ 132 kPa turbo < 170 kPa relief < 172 kPa DOE inlet pressure; at −20 °C the outlet is 140 kPa under the D75 rule.
- *Fast charge:* 71.3 kW at 4.8 C, core 62.6 °C (30 °C inlet) / 52.7 °C (20 °C), both < 65 °C; Track 1 head 187 kPa < the eP80's 2 bar (eP80 range 50–235 L/min); filter bypass 3 bar never opens below the 1.7 bar relief.
- *Turbo:* motor-limited at 60 s; the cooling side does not limit before ≈ 17 min (D74).
- *DOE 1 mm particle rule:* gyroid passages (F-2, 2.5 mm cell), battery slots 1.5 × 1.5 mm, B427 (1 mm) ✓.
- *Refrigerant separate from the dielectric loop* (brief) ✓. Chiller rating 6.5 kW covers drive and the short turbo.
- *Integrated vs separate:* 14 vs 18 parts, 39.0 vs 45.7 kg (6 L tank, T1), inverter 10.8–28.2 K cooler, aux +0.57 to +1.76 kW at 40 °C. The trade-off is stated honestly: integration helps the inverter and mass and costs compressor power on hot days.
- *Phase 1 requirements:* ≥ 3 candidates in a dielectric, equal-Δp / equal-pump-power bases, weighted matrix with Dirichlet sensitivity, pin-fin gains checked by CFD, not assumed ✓.

=== Decisions (user, 11-30)

#table(columns: 2,
  [\#], [Decision], [T1], [*6 L tank* (expansion of 47.1 L incl. the FC Track 1 branch + 1 L reserve). Applied: small parts, total design, D54 (integrated 39.0 kg, difference 6.7 kg)], [T2], [User's idea: *open the chiller branch with the chiller off* during warm-up. Alone it is not enough: the chiller's oil side is laminar and AC-110 at −20 °C is 15.1 × more viscous than at 30 °C (≈ 453 kPa at 10 L/min), so it takes only 0.5 L/min and the spray stays at 18.9 kPa. *Combined with a pump-speed limit* it works: motor 5.83 L/min at exactly 13.8 kPa + 0.37 L/min through the idle chiller = 6.2 L/min (2.07 L/min per inverter module, pump outlet 140 kPa). The spray Δp is turbulent (∝ ρu², not ν), so 5.8 L/min is the motor's ceiling at any temperature; as the oil warms, the chiller branch takes more and the loop returns to 10 L/min. *Applied 11-30* (`calc/phase1/total_design_deprecated/power_chain.py`: 6.20 L/min, outlet 140 kPa, 33.0 W; warm-up unchanged)], [T3], [*Pack near atmospheric pressure, chosen for cost and safety:* vented tank (desiccant breather, no cap), pack outlet header always open to the tank, restrictions upstream of the inlet header. Cell enclosure ≈ 30 kPa design; supply manifold and headers 2 bar (eP80 maximum, dead-head proof, no relief valve). Track 2: charger returns at vehicle-tank pressure], [T4, T5], [as proposed (statements)], [T6], [*Cell design limit = USABC 65 °C.* Applied: basis table, turbo time (cells stay below 65 °C for the whole hour; 45 °C kept as a reference line)], [T7], [Fast-charge stubs: *bled from the charger side by the external loop* at each connection; no on-board bleed at the FC tees], [T8], [LaTeX assembly: not now],
)

=== Proposed next steps (in order)

1. #strike[T2 cold-start rule] applied 11-30.
2. Write the missing Phase 2 sections the brief asks for:
   - reliability and single point of failure, with a short FMEA of pump, leak, valve, clogging and fluid degradation;
   - fluid compatibility and fault isolation;
   - #strike[a mode / control table] done 11-30 (@tab-modes, @tab-control);
   - a separate-baseline schematic at the same detail as Fig. 1.
3. Rough *cost and volume* for the integrated vs separate comparison (catalogue prices where public, otherwise ranges), so item 5 of the brief is complete. Part sizes, masses and public prices are in @tab-dims (11-30); quotes for the pumps, B427 and valves still needed.
4. Then the LaTeX assembly (T8).

== File map
<total-files>
#figure(
  table(columns: (1.1fr, 1.6fr, 1.4fr),
    [File], [What it computes], [Output / used in],
    [`calc/fluids.py`], [AC-110 properties (Phase 1)], [every module],
    [`calc/phase1/total_design_deprecated/phase2_loop.py`], [heat loads, battery gap, loop chain, split ratio, Δp, pump, sensitivities], [`results/phase1/total_design_deprecated/phase2_loop.json`; #ref(<total-loads>)--#ref(<total-dp>)],
    [`calc/phase1/total_design_deprecated/separate_baseline.py`], [separate-loop baseline: aux. power, $T_j$, parts, mass], [`results/phase1/total_design_deprecated/separate_baseline.json`; @total-separate],
    [`calc/phase1/cooling/radiator_catalogue.py`], [radiator $U A$ from the HYDAC catalogue], [`results/phase1/cooling/radiator_catalogue.json`; @total-rad],
    [`calc/phase1/motor/motor_jacket_check.py`], [i3-type jacket with WEG vs AC-110], [`results/phase1/motor/motor_jacket_check.json`; @total-motor],
    [`calc/phase1/battery/fastcharge_cells.py`, `calc/phase1/battery/batt_manifold_sb2.py`], [fast-charge cell screening; SB 2.0 dual-mode manifold], [`results/phase1/battery/fastcharge_cells.json`, `batt_manifold_sb2.json`; @total-batt, @total-sb2],
    [`calc/phase1/inverter/cfd_module_post.py`], [inverter module CFD (`jetc`, A + E, Sung-type)], [`results/phase1/inverter/cfd_module.json`; @total-inv],
    [`calc/phase1/total_design_deprecated/review_checks.py`], [hand checks behind @total-compare], [`results/phase1/total_design_deprecated/review_checks.json`],
    [`calc/phase1/inverter/inv_basis_check.py`], [inverter feeds under each comparison basis; $T_j$ at 150 kW vs flow], [`results/phase1/inverter/inv_basis_check.json`; @total-turbo],
    [`calc/phase1/total_design_deprecated/power_chain.py`], [battery power → shaft power: aux, cabin A/C, inverter and motor losses; cold start with the D75 rule], [`results/phase1/total_design_deprecated/power_chain.json`; @total-power, @total-cold],
    [`calc/phase1/small_parts/small_parts.py`], [small-parts Δp and masses from datasheets (filter, valves, strainers)], [imported by `phase2_loop.py`, `power_chain.py`, `separate_baseline.py`; @total-bop],
    [`calc/phase1/small_parts/v3_selection.py`, `calc/phase1/small_parts/v5_selection.py`], [valve candidate matrices (D70, D72)], [`results/phase1/small_parts/v3_selection.json`, `v5_selection.json`; `small_parts_notes.typ`],
    [`calc/phase1/total_design_deprecated/fc_hx_sizing.py`, `calc/phase1/total_design_deprecated/fc_cooling_options.py`], [fast-charge HX (Martin 1996, SWEP B427), V2 options; two-track comparison (D71, D73)], [`results/phase1/total_design_deprecated/fc_hx_sizing.json`, `fc_cooling_options.json`; @total-sb2],
    [`calc/phase1/total_design_deprecated/turbo_duration.py`], [allowed turbo time: two-node transient on the loop model (D74)], [`results/phase1/total_design_deprecated/turbo_duration.json`; @total-turbo-time],
    [`tools/phase1/total_design_deprecated/make_phase2_figs.py`], [chiller duty vs split ratio], [`figs/phase1/total_design_deprecated/fig16_loop_split.png`],
    [`tools/make_tikz_figs.py`], [P&ID, separate loops, i3 diagram], [`figs/phase1/total_design_deprecated/fig20_*`, `fig21_*`, `fig22_*`],
    [`tools/team_brief/make_phase2_tables.py`], [PR2 tables and macros], [`report/team_brief/2026_11_16_PR2/tables/`],
  ),
  caption: [Which code produced which result.],
)

// ---------------------------------------------------------------- appendices
#counter(heading).update(0)
#set heading(numbering: "A.1", supplement: [App.])
= Separate-loop baseline (D54)
<app-separate>
The brief asks for a comparison of the integrated loop with a separate-loop baseline. This appendix holds all of it:
the baseline layout and model, the result against the integrated loop, why the literature reaches the opposite verdict,
and the evaluation frame. Code: `calc/phase1/total_design_deprecated/separate_baseline.py` → `results/phase1/total_design_deprecated/separate_baseline.json`.

== Layout and model
<total-separate>
#figure(image("../../../figs/phase1/total_design_deprecated/fig21_integrated_vs_separate.png", width: 62%),
  caption: [Separate-loop baseline of D54: the drive loop (pump, inverter, motor spray, radiator) and the battery loop (pump, immersed pack, chiller), both AC-110. Compare with the integrated loop in @fig-pid.],
) <fig-sep>

- Same parts in two AC-110 loops, 10 L/min each, no split valve.
- *Drive loop:* pump → inverter → motor spray → radiator → pump. All drive heat to air; inverter inlet = radiator outlet.
- *Battery loop:* pump → battery → chiller → pump. Chiller takes all battery heat, holds the 30 °C inlet (as in the i3,
  @fig-i3).
- WEG is not possible in the drive loop: the inverter cools a ceramic-free package directly.
- [S22] 6 m pipe per loop; same spray ring and chiller Δp model; one 0.30 kW fan in both.

Drive loop in steady state ($Q_d = Q_"inv" + Q_"mot"$):
$ T_("mot,out") = T_"amb" + Q_d \/ (C (1 - e^(-U A \/ C))), quad T_("inv,in") = T_("mot,out") - Q_d \/ C $

== Result
<total-sep-result>
#figure(
  table(columns: (1fr, 0.6fr, 0.6fr, 0.6fr, 0.6fr, 0.6fr, 0.6fr),
    [Point], [Int. chiller [kW]], [Int. aux. [W]], [Int. $T_(j,"max")$ [°C]], [Sep. chiller [kW]], [Sep. aux. [W]], [Sep. $T_(j,"max")$ [°C]],
    [100 kW, 25 °C], [4.33], [1 553], [129.9], [4.00], [1 489], [124.8],
    [100 kW, 40 °C], [6.29], [2 831], [129.9], [4.00], [1 946], [140.7],
    [55 kW, 25 °C], [1.49], [741], [81.5], [1.21], [692], [79.8],
    [55 kW, 40 °C], [2.70], [1 399], [81.5], [1.21], [829], [95.7],
    [150 kW, 25 °C], [4.04], [1 470], [162.0#super[!]], [1.21], [691], [174.2#super[!]],
    [150 kW, 40 °C], [5.69], [2 592], [162.0#super[!]], [1.21], [829], [190.2#super[!]],
  ),
  caption: [Integrated vs separate (`results/phase1/total_design_deprecated/separate_baseline.json`). #super[!] above the 150 °C target.],
) <tab-sep>

#figure(
  table(columns: (1fr, 1fr, 1fr),
    [], [Integrated], [Separate],
    [Own loop parts (D69, D70)], [7: pump, split valve V1, bypass valve V3, relief V4, strainer F1, filter F2, tank 6 L], [11: 2 pumps, V3, 2 × V4, 2 × F1, 2 × F2, tanks 1.7 + 4.0 L],
    [Common parts (counted, not weighed)], [7 (FC Track 1): radiator, chiller, charging pump, 2 × V2 (NC), strainer F3, FC HX, coupling], [same 7],
    [Total parts / sensors], [14 / 7], [18 / 8],
    [Part mass (own parts, hoses)], [7.3 kg (6 m hose 2.4 kg)], [12.2 kg (12 m hose 4.8 kg)],
    [Coolant], [39.3 L (31.7 kg)], [41.5 L (33.5 kg)],
    [Total (difference basis)], [39.0 kg], [45.7 kg],
  ),
  caption: [Parts and mass (`results/phase1/total_design_deprecated/separate_baseline.json`, re-run 11-30 with the D69 part list, the 6 L tank, the D70 bypass valve and FC Track 1 without V5). Datasheet masses: pump 1.5 kg (Concentric 200 e-OP), filter 0.82 kg (HYDAC LF 30). Assumed: bypass valve 0.5 kg (Rheinmetall 3-way switching valve, D70; mass not published; one in each design), split valve 0.5, relief 0.2, strainer 0.2 kg, tank 0.3 kg + 0.15 kg/L, hose 0.40 kg/m. Coolant: battery 30.1 L (gaps 22.1 L + headers 8.06 L), radiator 5.2 L, pipes 1.2 L per loop, motor 1 L, chiller 0.5 L, inverter 0.3 L, tank reserve 1 L per loop. Before 11-29 (generic parts): 6 vs 8 parts, 34.1 vs 37.3 kg.],
)

#heading(level: 4, numbering: none, outlined: false)[Reading]
- *[O14] Integrated = better for the inverter, worse for the compressor on hot days.*
- Inverter: separate drive loop feeds the inverter at the radiator outlet (60.8 °C at 150 kW/40 °C) → 190.2 °C; the
  integrated loop feeds it at the battery outlet → 162.0 °C (28.2 K cooler; 10.8 K at 100 kW/40 °C).
- Aux. power at 40 °C: +885 W (100 kW), +570 W (55 kW), +1 763 W (150 kW). At 25 °C: +64 W (100 kW), +50 W (55 kW),
  +779 W at 150 kW (filter and strainer in both designs; the separate loops pay them twice, −5 W for the integrated). Since D65/D66 and the spray cap the integrated loop no longer saves aux power at 25 °C (was −115 / −61 W):
  the weaker radiator at small branch flow moves heat to the chiller. Minor: ≈ 0.1 % of the drive power, small next to the
  inverter temperature gain.
- Lever: hot-day battery inlet 35 °C → chiller 6.29 → 5.69 kW.
- Mass: the integrated loop saves a pump, a relief, a strainer, a filter, a tank and 6 m of hose (−6.7 kg, ≈ 15 % of the
  difference basis). The fast-charge set is the same in both designs. The D70 bypass valve (≈ 0.5 kg instead of the
  7.5 kg AMOT wax valve) lowers both totals by 7.0 kg; the difference is unchanged.
- Cost: not estimated (no supplier prices). The turbo pump speed range is not in either count.

#figure(image("../../../figs/phase1/total_design_deprecated/fig22_i3_separate.png", width: 80%),
  caption: [Production example of separate loops: the 2015 BMW i3 #cite(<nrel17>) (WEG loop for inverter, DC/DC, charger and motor jacket; R134a loop for cabin and the battery floor, direct expansion). PR2 backup slide (`tools/make_tikz_figs.py`).],
) <fig-i3>

== Why the reviews and D54 disagree
<total-integrated>
Esen #cite(<esen2026>): integrated systems are 30 % more efficient than separate ones. D54 (our separate-loop baseline): the integrated loop
needs _more_ auxiliary power on a 40 °C day. Both can be right: they compare different things. The two designs use the
same parts (@fig-sep, @fig-pid).


#figure(
  table(columns: (1fr, 0.8fr, 0.8fr, 0.8fr, 0.8fr),
    [Operating point], [Integrated aux. [W]], [Separate aux. [W]], [Integrated [% of drive]], [Separate [% of drive]],
    [55 kW, 25 °C], [741], [692], [1.35], [1.26],
    [55 kW, 40 °C], [1 399], [829], [2.54], [1.51],
    [100 kW, 25 °C], [1 553], [1 489], [1.55], [1.49],
    [100 kW, 40 °C], [2 831], [1 946], [2.83], [1.95],
    [150 kW, 25 °C], [1 470], [691], [0.98], [0.46],
    [150 kW, 40 °C], [2 592], [829], [1.73], [0.55],
  ),
  caption: [Auxiliary power and Das' energy-consumption ratio #cite(<das2026>) (aux. power / drive power) for our two loops
  (`results/phase1/total_design_deprecated/separate_baseline.json`, rerun 11-30 with D65/D66, the small parts and the 6 L tank). The 150 kW case uses the continuous battery load.],
)

- *What drives our penalty.* In the shared loop the drive heat must come down to the 30 °C battery inlet. On a hot day
  the radiator cannot get it there, so the chiller pumps drive heat as well as battery heat. In the separate baseline the
  drive loop rejects its heat to air at a higher temperature; the chiller sees only the battery.
- *25 °C.* Since D65/D66 the integrated loop needs slightly more aux. power at every point, also at 25 °C (+0.05 / +0.06 kW at 55 / 100 kW, +0.78 kW at 150 kW).
- *What drives the reviews' gain.* Esen's integrated systems win mostly by _using_ drive heat in cold weather (WHR replaces
  PTC energy, up to 40 % of system energy at −10 °C) and by coordinated control. Our points are all warm, so this benefit
  is absent from D54 by construction.
- *Our own cold-climate estimate (@total-cold).* Radiator bypassed, chiller off: drive heat plus the cold battery's own
  $I^2 R$ warm the pack from −20 to +15 °C in ≈ 45 min (41--85 min) at 55 kW, without a battery heater. The separate baseline needs
  a heater for this.
- *Energy ratio.* Our aux. power is 0.5--2.8 % of drive power (Das' comparison figure).

*Consequence:* the integrated-vs-separate verdict depends on climate. State it per operating point and add a cold point
(−10 or −20 °C) before concluding. D54 currently shows only the warm half.

== Evaluation frame
<total-eval>
Das' "integration penalties" #cite(<das2026>) match the Phase 2 items of the brief:

#figure(
  table(columns: (1.3fr, 1.4fr, 1.6fr),
    [Das penalty / brief item], [Covered in D54?], [Value (integrated vs separate)],
    [Part count], [yes], [14 vs 18 (7 of them common)],
    [Mass (loop parts + coolant)], [yes], [39.0 vs 45.7 kg (difference basis)],
    [Auxiliary power], [yes], [table above],
    [Specific cooling power (55 kW)], [derived], [5.08 kW / 39.0 kg = 0.130 vs 5.08 / 45.7 = 0.111 kW/kg],
    [Volume, serviceability, cost], [*no*], [open],
  ),
  caption: [Das' evaluation frame against D54.],
)

A Phase 2 weighted matrix (as in Phase 1: weights stated, sensitivity checked) would put these on one page. Das' matrix
is a template for the criteria, not for the weights.

#bibliography("total_design_deprecated_refs.yml", style: "ieee", title: [References])
