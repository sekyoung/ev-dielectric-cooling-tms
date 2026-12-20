// Total design working notes -- the single working file of report/phase2/total_design/ (new 12-01, D78; user rule 11-20: one Typst
// file per part folder). The Phase 2 integrated loop rebuilt from the old total design §5 on the component models.
// Merged 12-01 from total_design_draft.md (calculation) and total_design_outline_draft.md (decision history), user request.
// Numbers: calc/phase2/component_remodel/component_models.py -> results/phase2/component_remodel/component_models.json; calc/phase2/total_design/loop_model.py -> results/phase2/total_design/loop_model.json.
// Figures: tools/phase2/total_design/make_td_loop_fig.py (td_loop.png), tools/phase2/total_design/make_td_pid_fig.py (figs/phase2/total_design/fig27_td_loop_pid.png).
// Build: .venv/bin/python tools/build_notes.py report/phase2/total_design/total_design_notes.typ
#set document(title: "Total design working notes")
#set page(paper: "a4", margin: (x: 1.6cm, y: 1.8cm), numbering: "1 / 1",
  header: context { if counter(page).get().first() > 1 [#text(size: 7.5pt, fill: gray)[Total design working notes -- total_design_notes]] })
#set text(size: 10.5pt, lang: "en")
#set par(justify: true, leading: 0.68em, spacing: 1.0em)
#set list(spacing: 0.75em)
#set enum(spacing: 0.75em)
#show figure: set block(spacing: 1.3em)
#show figure.caption: set text(size: 9pt)
#set heading(numbering: "1.1")
#show heading.where(level: 1): it => { v(0.6em); set text(size: 15pt); it; v(0.3em) }
#show heading.where(level: 2): set text(size: 12pt)
#show heading.where(level: 3): set text(size: 10.5pt)
#show table: set text(size: 8.5pt)
#show table.cell: set align(left)
#show figure.where(kind: table): set block(breakable: true)
#show table.cell.where(y: 0): set text(weight: "bold")
#show table: set par(justify: false, leading: 0.4em)
#set table(inset: (x: 4pt, y: 3.5pt), stroke: 0.3pt + luma(160), fill: (_, y) => if y == 0 { luma(230) })
#show raw.where(block: false): it => text(font: "DejaVu Sans Mono", size: 0.92em, it.text.clusters().join(sym.zws))
#show link: set text(fill: rgb("#1a4f8a"))
#let note(body) = block(fill: luma(245), inset: 6pt, radius: 2pt, width: 100%, body)
#let ok = text(fill: rgb("#1b5e20"))[closes]
#let short(v) = text(fill: rgb("#b71c1c"))[short #v kW]

#align(center)[#text(size: 17pt, weight: "bold")[Total design: the integrated AC-110 loop on component models] \
  #text(size: 11pt)[Phase 2 main design --- one dielectric loop for battery, inverter and motor] \
  #text(size: 9pt, fill: gray)[`report/phase2/total_design/total_design_notes.typ`, built with `tools/build_notes.py`. Last change 2026-12-19 (D119: battery heat and R0/R1 take no Arrhenius credit above 25 °C; chain rerun: pack heat 4.78 → 5.60 kW at 100 kW, sizing-point chiller margin 10.9 → 7.7 %, $W_"aux"$ 3384 → 3699 W, all six cases still close with the default models; current values in the final report and `results/phase2/`). Previous: 2026-12-19 (D118: flow-path model imposes the pump-speed range, P infeasible in every row; separate-loop inventory includes the D113/D114 battery chambers and collectors, deltas unchanged). Previous: 2026-12-18 (D117: battery heat fit corrected, all cases rerun; numbers in this file are pre-D117, the current values are in the final report and `results/phase2/`; sizing-point chiller margin 14.2 → 10.9 %, pessimistic 100 kW / 40 °C exceeds the 52 °C core limit, disclosed). Previous: 2026-12-04 (D111: Concentric 200 refitted to the data-sheet flow chart, pump values and the 55 kW / 25 °C optimum changed, @td-d111; before: D109: round-2 code-audit fixes — 150 kW transient starts at the true 55 kW steady state (40 °C chiller saturation 7.6 → 5.5 min), cold-start hydraulic point recomputed on the current loop (8.6 L/min, 174 kPa, relief-limited), P2 check and P1 isolation valves in the pressure budget, @td-d109. Previous: D107: pre-submission review fixes and sensitivities — `loop_model.py` consistent $Q_"inv"$ at converged $T_"inv,in"$ (−8 W at 100 kW), `p150_duration_model.py` step battery flow $V + V_b$ in $dot(C)$ and $C_"pack"$ 704.3 kJ/K + flow-dependent $f_"wc"(V_"bat")$ (40 °C chiller saturation 14 → 7.6 min), `inverter_manifold_model.py` Bajura--Jones $1\/2$ factor + packaging check, shaft-power / condenser-preheat / chiller-viscosity sensitivities (`sensitivities_model.py`), P2 check + P1 isolation valves in `separate_model.py`, @td-d107; earlier 12-04: fast-charge core temperature updated to the 20-corrector battery CFD). Previous: 2026-12-03 (D106: separate-loop spray ring 43 holes, single-failure cell core and derating, inverter manifold 1-D network, stale values synced; before: merged the 12-02 drafts: gear-ratio check and HV wiring in @td-loads, materials and reliability @td-reliability, baseline on the same basis and production cars in @td-separate-sum, separate-loop P&ID in @td-separate, flow-path alternatives @td-flowpath; D103: motor loss refitted on the loss, default motor heat +0.06 / +0.71 / +1.22 kW at 55 / 100 / 150 kW, pessimistic 150 kW no longer steady; D101: `jetc` inverter cooler kept; D102: tank 5 L for fast charge at the charger; design history moved to Appendix B; D98: chiller 1.0 mm gap adopted; D99: 20 L/min turbo dropped, 150 kW = p150 at 10 L/min; D100: fast charge at the charger only; D97: $T_j$ ≤ 150 °C in the search; separate-loop baseline moved to Appendix A; D96: pessimistic AC-110 viscosity × 1.12; D95: cold start checked against the cell cut-off, derated start; pessimistic COP × 0.8; earlier 12-02: pump, eP80 and AC-110 viscosity models from the family checks, D93; radiator basis corrected, D92; every case rerun; clarity pass for sharing: document map, current mode table; long paragraphs split, references to unshared prototype records removed).]]
#v(0.5em)
#outline(depth: 2, indent: auto)

= Purpose and how to use this design
<td-purpose>
This is the Phase 2 main design: one AC-110 dielectric loop cooling the battery (immersion), the inverter and the motor.
*Every component value is computed at its operating point by a model of the selected part*, not taken as a fixed number,
so anyone can change a component, a flow or the layout, rerun, and get consistent numbers (user 12-01).

*Where to read what (start here).*
#figure(
  table(columns: (1.15fr, 2.2fr),
    [Document], [What it gives you],
    [*This file*], [The loop: architecture, heat loads, split, pumps, all cases, safety check, open items.],
    [`report/phase2/component_remodel/component_remodel_notes.typ`], [How each part model is derived from its data and how conservative it is; section Family checks tests each non-CFD model against its product family (D92--D94).],
    [`report/phase1/<part>/` (`inverter`, `battery`, `motor`, `pump`, `cooling`, `small_parts`)], [One report per part: selection, candidates, datasheet checks, design changes with dates. Inverter: `inverter_report.typ` (its Appendix A: why the cooler is a jet-fed gyroid, with the Phase 1 candidates) + `appendix_cfd_notes.typ` (CFD set-up, validation, gallery).],
    [`steps.md`, `log.md`, `request.md`], [Decision table (D\#), dated Q&A log, open data requests (B\#).],
  ),
  caption: [Document map of the shared set.],
) <tab-docmap>

Not in the shared set: the prototype records `report/phase1/total_design_deprecated/` (loop with fixed component values,
superseded by this file) and `report/phase1/inverter_deprecated/` (the first correlation-based inverter study, summarised
in Appendix A of the inverter report), and the team-brief decks. Where this file says "old" or "prototype", it means that superseded loop.

#note[*Reproduce everything:* `.venv/bin/python calc/phase2/component_remodel/component_models.py` (fits the part models from their data →
`results/phase2/component_remodel/component_models.json`), then `.venv/bin/python calc/phase2/total_design/loop_model.py` (the loop → `results/phase2/total_design/loop_model.json`), then
`.venv/bin/python tools/phase2/total_design/make_td_pid_fig.py` and `tools/phase2/total_design/make_td_loop_fig.py` (figures). Each part model has a `fit_*`
function to recalibrate it from bench or vehicle measurements (`report/phase2/component_remodel/component_remodel_notes.typ`).]

#figure(
  table(columns: (0.9fr, 2fr, 1.6fr),
    [Quantity], [Model call (`calc/phase2/component_remodel/component_models.py`, `calc/phase2/total_design/loop_model.py`)], [Inputs anyone may change],
    [Motor heat], [`Motor("conservative").at_power(P_mech, n)`: loss map fitted to two HVH250 maps, conservative midpoint (D77/D78)], [case power, vehicle speed, gear ratio, tyre],
    [Inverter heat, $T_j$], [`Inverter(f_sw).operate(P_ac, T_in)`: Infineon SiC switch losses + jetc CFD scaling], [switching frequency, modulation, $cos phi$],
    [Battery heat], [`Pack().heat(P_dc, T)`: BYD Blade 2.0, Butler--Volmer heat law from Batemo data], [power, cell temperature],
    [Chiller capacity, $Delta p$, COP], [`loop_model.CH.run(fluid, T_in, V, T_evap)` (`Chiller(77, 1.0e-3)`), `Chiller.cop(T_amb, T_evap)`: brazed-plate model, 12 kW class, 1.0 mm gap (D98)], [class rating, minimum $T_"evap"$],
    [Radiator], [`radiator_ua(V)` = $384 thin (V\/10)^(0.329)$ W/K: HYDAC OK-ELD family fit, lower bound in AC-110 (D92)], [unit, count],
    [Pumps], [`concentric200().power(V, Δp, T)`], [flows, pipe sizes],
    [Loop], [`loop_model.best(case, T_amb)`: split $x$ and boost flow $V_b$ for least auxiliary power], [layout, limits, cases (`CASES`), `V_MOT_MIN`],
  ),
  caption: [What is computed and what can be varied.],
) <tab-api>

*Design changes against the prototype (D77--D81):* component values from models; motor-branch boost pump (D80); motor flow
≥ 8 L/min, [O20] resolved (D81); chiller 12 kW glycol class with evaporating temperature ≥ 0 °C (D81); motor spray ring
42 holes of 1.2 mm (D80); inverter switching frequency 10 kHz (D79); radiator model corrected to the OK-ELD 4.5 family fit (D92); pump slip and torque from a measured gerotor, eP80 viscosity correction and the AC-110 cold viscosity through the 0 °C datapoint (D93); inverter $T_j$ ≤ 150 °C in the search (D97); chiller
1.0 mm gap (D98); no 20 L/min turbo, 150 kW at 10 L/min (D99); fast charge only through the charger (D100); tank 5 L
(D102). Each step, and the prototype design run on the same models, is in Appendix B (@td-history).

= Terminology
<td-terms>
Phase 2 (folder `report/phase2/`) is written for an engineer who did not do the prototyping in `report/phase1/`. Every label,
abbreviation and code used in this file and in `report/phase2/component_remodel/component_remodel_notes.typ` is defined here.

== Project structure and record labels
#figure(
  table(columns: (0.85fr, 2.6fr),
    [Term], [Meaning],
    [*Brief Phase 1 / Phase 2*], [The assignment's two stages: Phase 1 = preliminary design of the inverter switch cooling (candidate comparison); Phase 2 = the integrated loop for inverter, motor and battery. Used in the brief, the decks and older records.],
    [*Folder `phase1/` / `phase2/`*], [The project's two working stages (user, 12-01), *not* the brief's phases. `report/phase1/` = basic prototyping: every component folder (inverter, battery, motor, pump, cooling, small_parts), the old Phase 1 TeX record (`inverter_deprecated`) and the prototype total design with fixed component values (`total_design_deprecated`). `report/phase2/` = the model-based design: component models (`component_remodel`) and this total design (`total_design`). Team briefs (`report/team_brief/`) and the final report (`report/final_report/`) stay outside both.],
    [*Prototype record*], [`report/phase1/total_design_deprecated/total_design_deprecated_notes.typ` and `calc/phase1/total_design_deprecated/phase2_loop.py`: the loop with fixed component values (η 0.98 / 0.95, 1.25 × 0.65 mΩ, 30 kPa chiller). Quoted as "old" in this file.],
    [*Component model*], [A small model of one selected part, fitted to its public data (`calc/phase2/component_remodel/component_models.py`), documented with its conservatism in `component_remodel_notes.typ`.],
    [*D\#*], [Decision number in `steps.md` (decision table: date, decision, status). The ones cited here are listed in @tab-terms-labels.],
    [*[S\#] / [O\#]*], [Assumption / observation of the prototype process record. Every one cited in this file is defined in @tab-terms-labels.],
    [*B\#*], [Request to the user or a supplier for missing data, in `request.md`.],
    [*Fast charge at the charger*], [The fast-charge cooling of this design (Track 2 of D73; the only option since D100): heat exchanger, pump and fluid conditioning at the charger; the AC-110 leaves the car through two DN32 dry-break couplings. *Track 1* (on-board HX + charging pump) was dropped in D100.],
  ),
  caption: [Structure and record labels.],
) <tab-terms-struct>

== Loop parts and their labels
#figure(
  table(columns: (0.55fr, 2.9fr),
    [Label], [Part (see @fig-loop and @fig-pid)],
    [*P1*], [Main pump: Concentric 200 e-OP, positive displacement, after the tank; drives the inverter flow $V$ (10 L/min).],
    [*P2*], [Motor-branch boost pump (D80): a second Concentric 200; draws battery-outlet oil from the suction header and feeds the motor branch.],
    [*T*], [Vented coolant tank, 5 L (D102; 6 L with the dropped Track 1, D75), with desiccant breather.],
    [*F1*], [Suction strainer (coarse, before P1 and the suction header).],
    [*F2*], [Pressure-side filter HYDAC LF 30, 10 µm (D69), after P1, protects the inverter.],
    [*V1*], [Split valve after the inverter: sends the fraction $x$ of the inverter flow to the motor branch, $1 - x$ to the chiller.],
    [*V3*], [Radiator bypass valve (warm-up): sends the motor-branch oil around the radiator at cold start (D70).],
    [*V4*], [Relief valve, 1.7 bar, from the P1 outlet back to the tank (DOE inlet ≤ 25 psi).],
    [*Suction header*], [The line after F1 from which both P1 and P2 draw (battery-outlet oil).],
    [*Motor branch*], [V1 motor port + P2 → motor spray ring → V3 → radiator → merge.],
    [*Chiller branch*], [V1 chiller port → chiller → merge.],
    [*Merge*], [Junction of the radiator and chiller outlets; the mixed oil goes to the battery inlet (target 30 °C).],
    [*Spray ring*], [The motor's oil inlet: 42 holes of 1.2 mm spraying the end windings (D80; 25 holes before); its Δp is the motor's Δp.],
    [*$x$*], [Split fraction at V1 (0--0.99).],
    [*$V$, $V_b$, $V_m$, $V_c$, $V_"bat"$*], [Flows [L/min]: inverter (= P1), boost (P2), motor branch ($x V + V_b$), chiller branch ($(1-x) V$), battery and return ($V + V_b$).],
  ),
  caption: [Loop part labels.],
) <tab-terms-parts>

== Selected parts and products
#figure(
  table(columns: (0.95fr, 2.5fr),
    [Term], [Meaning],
    [*AC-110*], [AmpCool AC-110, the dielectric hydrocarbon coolant of the whole loop (D44).],
    [*WEG*], [Water--ethylene glycol 50/50, the usual automotive coolant; catalogue ratings (chiller, pumps) are given in WEG.],
    [*jetc*, *F-2*, *package E*], [The selected inverter cooler: jet-fed gyroid lattice (F-2, cell 2.5 mm, meets the 1 mm particle rule) on package E, a ceramic-free copper power package; 3 modules × 6 dies (D59).],
    [*HPD SiC / FS03MR12A6MA1B*], [Infineon HybridPACK Drive SiC MOSFET module; its datasheet supplies the switch losses of our inverter model.],
    [*HVH250-090*], [BorgWarner oil-cooled traction motor, the reference motor (D64). HVH = high-voltage hairpin winding. *Remy* = Remy International, which developed the HVH250 and was acquired by BorgWarner on 10 Nov 2015; the motor is the same, only the maker's name changed. Remy sheets: 2010--2011 (`Remy_HVH250_090_115_Specs_2010.pdf`, renamed 12-01 from `BorgWarner_HVH250_090_115_Specs.pdf`); BorgWarner sheet: 2022.],
    [*BW map / Remy map*], [The two digitised efficiency maps of the *same* HVH250 family: the BorgWarner 2022 series map ("typical representative", high-efficiency bound) and the Remy 2011 HVH250-090-SOM map (our exact variant at ≈ 400 V, low-efficiency bound). Their losses differ by ≈ 1.81 × (1.75 before D103); the default model takes BW × 1.344.],
    [*BYD Blade 2.0, 200S1P*], [The battery cell (LFP prismatic, 140.9 Ah) and pack: 200 cells in series, one string, 650 V nominal, immersion in 4 × 51 gaps (D58).],
    [*Valeo chiller class*], [Automotive brazed-plate battery chiller family; modelled as the 12 kW glycol class (D81).],
    [*HYDAC OK-ELD 4.5*], [The radiator (oil--air cooler with fan, D51/D63).],
    [*Concentric 200 e-OP*], [Wet-rotor positive-displacement electric oil pump; P1 and P2 (D62, D80).],
    [*eGearDrive 31-03*], [BorgWarner single-speed reducer sold with HVH motors; ratio 9.07 sets the motor speed (D79).],
  ),
  caption: [Products.],
) <tab-terms-products>

== Operating cases and results words
#figure(
  table(columns: (0.95fr, 2.5fr),
    [Term], [Meaning],
    [*55 kW (cont)*], [DOE continuous power, 90 km/h, 6099 rpm.],
    [*100 kW (peak)*], [DOE 2017 peak, treated as steady (conservative), 120 km/h, 8133 rpm.],
    [*150 kW (p150)*], [DOE 2024 peak, treated as steady for the drive; the battery at its 55 kW heat because the 30 s pulse is stored in the cells.],
    [*Turbo*], [Dropped in D99: 150 kW with the DOE flow cap lifted to 20 L/min (D60). 150 kW is now the p150 point at 10 L/min (@td-p150).],
    [*Sizing point*], [100 kW at 40 °C ambient: the case the chiller and pumps are sized for.],
    [*Fast charge, 4.8 C*], [The USABC 10-min charge (80 % in 10 min) = 4.8 × the cell capacity in A (662 A per cell).],
    [*Cold start*], [−20 °C soak, warm-up with the drive heat (D75 rule: V3 bypasses the radiator, chiller off).],
    [*RWD*], [Rear-wheel drive: one motor and one inverter carry the whole drive power ([S35], D76).],
    [*closes / short*], [A case *closes* when a split meets every constraint with the battery inlet held at 30 °C; *short X kW* = the chiller lacks X kW of capacity for that.],
    [*Aux power*], [Auxiliary electrical power of the thermal system: compressor + P1 + P2 (the radiator fan is the same in every variant and is left out).],
    [*Mixing penalty*], [The extra chiller duty because the radiator outlet returns into the battery inlet and must be over-cooled by the chiller stream (@td-separate).],
  ),
  caption: [Cases and result words.],
) <tab-terms-cases>

== Quantities and model terms
#figure(
  table(columns: (0.95fr, 2.5fr),
    [Term], [Meaning],
    [*$T_j$*], [Junction temperature of the inverter's SiC dies; target ≤ 150 °C, device maximum 175 °C.],
    [*$T_"evap"$*], [Evaporating temperature of the refrigerant (R-1234yf) in the chiller; minimum 0 °C (D81).],
    [*COP*, *$eta_"II"$*], [Coefficient of performance = chiller duty / compressor power; modelled as $eta_"II"$ (0.445) × the Carnot COP between $T_"evap"$ and $T_"amb"$ + 15 K.],
    [*EXV*, *EPR*], [Electronic expansion valve (sets the refrigerant flow of an evaporator); evaporator pressure regulator (keeps the cabin evaporator above freezing when the chiller runs at 0 °C).],
    [*BPHE*], [Brazed-plate heat exchanger (the chiller).],
    [*$U A$*, *NTU*, *$epsilon$*], [Overall conductance [W/K]; number of transfer units $U A \/ C$; effectiveness $1 - e^(-"NTU")$ when the other side is at constant temperature (radiator air, evaporating refrigerant).],
    [*$C$*], [Heat capacity rate $rho c_p dot(V)$ [W/K].],
    [*$R_"DS(on)"$*, *$f_"sw"$*, *$m$*, *$cos phi$*, *$hat(I)$*], [MOSFET on-resistance; switching frequency (10 kHz); modulation index (0.9); power factor (0.9); peak phase current.],
    [*$E_"on"$, $E_"off"$, $E_"rec"$*], [Switching energies per event (turn-on, turn-off, body-diode reverse recovery), from the datasheet.],
    [*OCV*, *SOC*, *DCIR*], [Open-circuit voltage; state of charge; DC internal resistance (the prototype's battery heat basis, 1.25 × 0.65 mΩ).],
    [*C-rate*, *C/10*], [Current as a multiple of the capacity in Ah (4.8 C = 662 A); C/10 = the slow reference discharge.],
    [*Butler--Volmer*, *Arrhenius*], [The heat-law term $b I "asinh"(I\/I_0)$ (charge-transfer overpotential); the temperature factor $exp(E_a\/R (1\/T - 1\/298.15))$ on the battery heat.],
    [*PD pump*, *$D$*, *slip $K_s$*, *$eta_v$*, *$eta_"hm"$*, *$eta_"mc"$*], [Positive-displacement pump; displacement per revolution; internal leakage coefficient ($dot(V)_"slip" = K_s Delta p \/ mu_"ref" (mu_"ref" \/ mu)^(0.66)$, D93); volumetric efficiency; hydraulic-mechanical efficiency (Wilson torque model); motor + controller efficiency (0.80 assumed).],
    [*BEMF*], [Back-EMF coefficient of the motor (V#sub[rms]/krpm), falls with magnet temperature.],
    [*NNLS*], [Non-negative least squares (motor loss fit; keeps every loss term ≥ 0).],
    [*`conservative` motor*, *`in_map`*], [Default motor model = BW-map loss × 1.344 (D78; × 1.32 before the D103 refit); flag that an operating point lies inside a digitised map (false = extrapolated).],
    [*Pessimistic set*, *safe-use rule*], [All models switched to their pessimistic values at once (`model_conservatism.apply_pessimistic()`); the rule (D86) that conclusions on the 30 °C target or a 150 kW steady state must survive it (@td-safe).],
  ),
  caption: [Quantities and model terms.],
) <tab-terms-quant>

== Standards, sources and labels cited
#figure(
  table(columns: (0.95fr, 2.5fr),
    [Term], [Meaning],
    [*DOE EDTT 2024 / EETT 2017*], [U.S. DRIVE Electrical (Electric Drive) Tech Team roadmaps. *App. A* = power-module (AIPM, the inverter) guidelines; *App. B* = motor (AEMD) guidelines. Both cap coolant flow ≤ 10 L/min, Δp ≤ 2 psi (13.8 kPa), inlet ≤ 85 °C, ≤ 25 psi, particles 1 mm, *per component*.],
    [*USABC*], [U.S. Advanced Battery Consortium EV goals: operating environment up to 52 °C (2020) / 65 °C (2025), 10-min fast charge; using these as cell limits is our design assumption.],
    [*CFD*], [Computational fluid dynamics (OpenFOAM) of the inverter module (`cfd/`), source of $T_j$ and the inverter Δp.],
    [*Batemo*], [Cell-testing company whose public Cell Explorer page gives the 13 measured discharges of the BYD Blade 2.0.],
    [*Martin (1996)*], [Chevron-plate heat-transfer and friction correlation used for the chiller and the fast-charge HX.],
    [*[S12]*, *[S14]*, *[S35]*], [Motor coolant outlet ≤ 100 °C (our margin); pipes 6 m of 16 mm (placeholder); rear-wheel drive.],
    [*[O16]*, *[O20]*], [$T_j$ above 150 °C at 150 kW in the prototype (resolved); motor branch flow below the HVH250's 8 L/min rating (resolved by P2, D81).],
    [*[O24]*--*[O26]*, *[S36]*], [55 kW not available at −20 °C within the cell cut-off (derated start, @td-cold); measured R1234yf chiller mode inoperable at a 40 °C sink (Song 2023); AC-110 viscosity model up to 12.5 % thin at 70 °C; provisional AC-110 wall limit 145--160 °C (D95).],
    [*B16*, *B18*--*B21*], [Supplier data requested: Valeo chiller AC-110 rating; eP80 Q--H in AC-110 (moot since D100); Concentric 200 displacements; HVH250-090 map at 650--700 V; BYD charge-direction heat.],
    [*C1*--*C9*], [Vendor requests drafted 12-03 (`request.md` C): Engineered Fluids (AC-110 table and limits), HYDAC, Concentric, MAHLE, BYD/Batemo (cold power map, cut-off), BorgWarner/Cascadia, e-compressor maker, SWEP/Alfa Laval run, IPOSIM run.],
    [*D44--D76*], [Prototype decisions cited: loop architecture (D44--D46), radiator UA (D51, D66), motor spray (D53), separate baseline (D54), battery (D58), turbo (D60, D74), motor (D64), fast-charge HX (D71, D73), cold-start rule (D75), RWD (D76).],
    [*D77--D86*], [This design: component models (D77), conservative motor + folders (D78), speed/f#sub[sw]/chiller (D79), boost (D80), chiller 12 kW + 0 °C + 8 L/min (D81), write-up (D82), merge (D83), reruns (D84), component-model document (D85), safe-use rule (D86).],
  ),
  caption: [Standards, sources and labels.],
) <tab-terms-labels>

= Basis and limits
<td-basis>
#figure(
  table(columns: (1.1fr, 2fr, 1.4fr),
    [Item], [Value], [Source],
    [Coolant], [AmpCool AC-110 (dielectric hydrocarbon); at 40 °C: $rho$ 807 kg/m³, $c_p$ 2212 J/kgK, $k$ 0.136 W/mK, $nu$ 8.1 cSt], [D44; `calc/fluids.py` (TDS at 0/40/100 °C; Walther through 0/40 below 40 °C and 40/100 above, D93)],
    [Inverter (power module)], [≤ 10 L/min, $Delta p$ ≤ 2 psi (13.8 kPa), inlet ≤ 85 °C, ≤ 25 psi, 1 mm particles], [DOE EDTT 2024 App. A],
    [Motor], [*the same limits, as its own component*], [DOE EDTT 2024 App. B (also EETT 2017)],
    [Battery, chiller, radiator, loop total], [no DOE flow limit], [the roadmaps cap components only],
    [Battery inlet], [30 °C target], [team sheet],
    [Motor oil outlet], [≤ 100 °C], [[S12] (our margin)],
    [Ambient], [25 °C and 40 °C], [Phase 2 basis],
    [Drive cases], [55 kW continuous; 100 kW peak and 150 kW (DOE 2024 peak), both treated as steady (the 20 L/min turbo of D60 dropped in D99)], [D53, D99],
    [Drive layout], [rear-wheel drive, one motor + one inverter], [D76 [S35]],
  ),
  caption: [Basis.],
) <tab-basis>

*Why the motor may have its own flow.* The 10 L/min limit appears twice in both roadmaps: in App. A for the inverter and in
App. B for the motor ("Cooling system flow rate, max (lpm) 10"), each as a component guideline
(`md/USDRIVE_2024_EDTT-Roadmap.md`, `md/USDRIVE_2017_EETT-Roadmap.md`). Nothing limits the loop total. That is what allows
the boost pump of @td-arch.

= Architecture
<td-arch>
#figure(image("td_loop.png", width: 92%),
  caption: [The rebuilt loop at the sizing point, 100 kW and 40 °C (`tools/phase2/total_design/make_td_loop_fig.py`). Full detail in @fig-pid.],
) <fig-loop>

*Flow path in the drive modes.*
+ *Main pump P1* (Concentric 200 e-OP; 10 L/min): tank and strainer F1 → P1 → filter F2 (10 µm) → inverter
  (jet-fed gyroid `jetc` on package E).
+ *Split valve V1:* fraction $x$ of the inverter flow to the motor branch, $1 - x$ to the chiller.
+ *Boost pump P2* (second Concentric 200, D80): draws battery-outlet oil from the suction header after F1 and feeds the
  motor branch. Motor flow $V_m = x V + V_b$, between 8 L/min (HVH250 rating, D81) and 10 L/min (DOE App. B).
+ *Motor branch:* HVH250-090 end-winding spray (42 × 1.2 mm) → V3 (warm-up bypass) → radiator HYDAC OK-ELD 4.5 → merge.
+ *Chiller branch:* Valeo-class plate chiller, 12 kW glycol class, 1.0 mm gap (D98) → merge.
+ *Merge* → battery (immersion, 4 × 51 gaps, BYD Blade 2.0 200S1P) → tank. Battery and return line carry $V + V_b$.

A stopped gerotor pump leaks internally under back-pressure, so boost pump P2 carries a 1/2" inline poppet check valve
(Circle Seal 200-series `-4PP` Al, 0.145 kg, $K_v$ 5.71 m³/h, 4.2 kPa at 8 L/min incl. 3.45 kPa cracking) to stop reverse
flow at 55 kW / 25 °C, and P1 carries a normally-open 2-way inline shut-off valve (Rheinmetall 776.65.8, 0.50 kg assumed,
$K_v$ 5.67 m³/h, 1.3 kPa at 10 L/min) for fast-charge isolation (D107, counted in @td-separate). The refrigerant loop
(R-1234yf) stays separate from the AC-110 loop, as the brief requires; it is shared with the cabin evaporator, which needs
its own EXV and an evaporator pressure regulator when the chiller runs at 0 °C.

*Modes.* [D] = decided; [P] = proposed, not yet decided.

#figure(
  table(columns: (1fr, 0.95fr, 0.95fr, 0.95fr, 0.8fr, 1.2fr, 0.7fr),
    [Mode], [Main pump P1], [Boost pump P2], [Split V1 ($x$ to motor)], [V3 radiator bypass], [Chiller], [Fan],
    [Drive 55--150 kW], [on, 10 L/min [D]], [0--8 L/min, set by the motor flow target 8 L/min [D, D80/D81]], [$x$ 0--0.80, per point for least aux power [D]], [through radiator [D, D70]], [on; capacity check, $T_"evap"$ ≥ 0 °C [D, D81]], [on [D]],
    [Cold start, −20 °C], [on, 8.5 L/min, limited by the 170 kPa relief (D75 rule, D109, D110)], [off [P]], [motor side 6.9 L/min, chiller side 1.6 [D, D75, D110]], [bypass until the motor outlet ≈ 50 °C [D, D70]], [branch open, compressor off [D, D75]], [off],
    [Fast charge (at the charger)], [stopped; the PD pump blocks the drive loop [D, D62]], [stopped], [no drive flow], [any], [off; the charger pumps and cools the battery's AC-110 [D, D100]], [off],
  ),
  caption: [Component states per mode (all normal operation). Fast-charge details: @td-fc and `report/phase1/cooling/cooling_notes.typ`.],
) <tab-modes>

#page(flipped: true)[
#figure(image("../../../figs/phase2/total_design/fig27_td_loop_pid.png", height: 15.2cm),
  caption: [Full P&ID after the calculation (`tools/phase2/total_design/make_td_pid_fig.py`; every number from `results/phase2/total_design/loop_model.json`). Top: the sizing point (100 kW, 40 °C) with all components and small parts, node temperatures, flows, duties (old values grey), $Delta p$, pump operating points, the separate refrigerant loop and the constraint checks. Bottom: all cases.],
) <fig-pid>
]

== Control and fail-safes
<td-control>
Every mode of @tab-modes is normal operation. The control below keeps the loop at its set points; the fail-safes act only
on a fault. Tags as in @fig-pid; from the prototype control table, still valid.

*Normal control.*
- Battery inlet 30 °C: the chiller's expansion valve (evaporating temperature) and the split $x$ of V1.
- Motor flow 8 L/min: the speed of boost pump P2.
- Warm-up: V3 bypasses the radiator until the motor outlet reaches ≈ 50 °C.

*Fail-safes (faults only).*
- Over-pressure: relief V4 opens at 1.7 bar (170 kPa) from the P1 outlet back to the tank.
- Power loss: V3 goes to "through radiator"; V1 stays where it was.
- Warnings: tank low-level switch; F2 clogging indicator.
- Fast charge starts only after the drive pump has stopped, the charger couplings are latched and flow is measured in the
  charging path; the vehicle-side dielectric/moisture sensor checks the AC-110 the charger returns (D73).

= Heat loads, step by step
<td-loads>
== Motor speed
<td-speed>
$ n = v / (3.6 thin r) dot 60 / (2 pi) dot G $

$G$ = 9.07 (BorgWarner eGearDrive 31-03, the single-speed reducer sold with HVH motors; catalogue range 6.54--9.07, listing
not checked against a BorgWarner datasheet) and $r$ = 0.355 m (Hyundai Ioniq 5 RWD tyre class, dynamic radius estimated from
235/55R19 and 255/45R20; the Ioniq's own 10.65 ratio would cap the HVH250 at ≈ 126 km/h) → 67.8 rpm per km/h, 147 km/h at
10 000 rpm. Case speeds (assumed, D79): 55 kW at 90 km/h → *6099 rpm*; 100 and 150 kW at 120 km/h → *8133 rpm*.

*Gear-ratio check (12-02, D103 numbers).* The eGearDrive 31-03 is listed with 6.54, 7.17, 8.28, 8.76 and 9.07; the design uses the highest. Motor loss at 100 / 150 kW mechanical, 120 km/h (default model; at 9.07: 11.0 / 16.1 kW):

#table(columns: 5,
  [Ratio], [Motor speed], [Loss at 100 kW], [Loss at 150 kW], [Top speed at 10 000 rpm], [7.17], [6429 rpm], [−20 %], [−16 %], [187 km/h], [8.28], [7424 rpm], [−9 %], [−7 %], [162 km/h], [*9.07*], [*8133 rpm*], [*reference*], [*reference*], [*148 km/h*],
)

Iron loss dominates at these speeds, so a lower ratio lowers the motor heat. 9.07 is therefore the _conservative_ choice for the cooling design. A sedan with a 150 kW drive usually has a top speed of 160–180 km/h, which points to 8.28 or lower; the ratio is a vehicle decision, not a cooling one. Production final drives for comparison (Argonne, Al Haddad et al. 2025): Tesla Model 3 9.04, Nissan Leaf Plus 8.14, Chevrolet Bolt 7.05. Ours, 9.07, sits at the Model 3 value. *Basis kept:* 9.07; 8.28 (−9 % motor heat) is margin.


== Motor loss (HVH250-090, conservative model)
<td-motor>
$ P_"loss" = c_0 + k_c T^2 + k_h omega + k_w omega^3 + k_"Fe" T omega^2 $

Coefficients = BW map fit × 1.344 (D78; fitted on the loss since D103): $c_0$ 151 W, $k_c$ 0.0481 W/(N m)², $k_h$ 0, $k_w$ 2.52 · 10⁻⁶ W s³,
$k_"Fe"$ 1.011 · 10⁻⁴ W s²/(N m). $P_"ac"$ = inverter AC output = motor electrical input; solve
$P_"mech" = P_"ac" - P_"loss" (P_"mech" \/ omega, omega)$. All loss goes to the oil.

*Worked example (100 kW).* $omega$ = 8133 · 2π/60 = 851.7 rad/s; converged $P_"mech"$ = 90.01 kW → $T$ = 105.7 N m.
Loss terms: copper $k_c T^2$ 538 W, iron $k_"Fe" T omega^2$ 7748 W, windage $k_w omega^3$ 1558 W, constant 151 W
→ *$P_"loss"$ = 9.99 kW, $eta$ = 90.0 %* (9.29 kW before the D103 refit; prototype 5.00 kW at $eta$ 0.95). At this speed the iron term dominates.

== Inverter loss (Infineon FS03MR12A6MA1B switches, 10 kHz)
<td-inv>
Six switches (each = 3 of our 18 dies), sinusoidal PWM ($m$ 0.9, $cos phi$ 0.9 assumed). Per switch: conduction
$R_"DS(on)" (T_j) hat(I)^2 \/ 4$ (synchronous rectification), switching $f_"sw" (E_"on" + E_"off")$ fitted to the 150 °C
datasheet chart and scaled $(V_"dc" \/ 600)^(1.3)$, and diode recovery. The model and its data are in the component-model
notes (Inverter section).

*Worked example (100 kW, 650 V).* $V_"ph,rms"$ = 206.8 V, $hat(I)$ = 253.2 A. At the loop's converged inverter inlet
37.6 °C ($T_j$ = 73.4 °C, D107): $R_"DS(on)"$ = 3.09 mΩ → $P_"cond"$ = 49.5 W; $P_"sw"$ = 10⁴ · (6.94 + 0.35) mJ · 1.110 = 80.9 W;
$P_"rec"$ = 10.3 W. Per switch 140.6 W → *$Q_"inv"$ = 0.844 kW, $eta$ = 99.16 %*, 46.9 W per die (old basis 113 W).

*Junction temperature*, from our jetc module CFD point (152.5 °C at 65 °C inlet and 113.4 W per die) with the project's
exponents, solved together with $R_"DS(on)" (T_j)$:
$ T_j = 65 + 87.5 (Q_"die" \/ 113.4)^(0.968) + 1.053 (T_"in" - 65) $
At the loop's inverter inlet 37.6 °C: *$T_j$ = 73.4 °C* (old 129.9 °C).

== Battery heat (BYD Blade 2.0, 200S1P)
<td-batt>
$P_"dc" = P_"ac" + Q_"inv"$. Current from the pack open-circuit voltage and the steady voltage-drop resistance
($R_0 + R_1$ = 1.69 mΩ per cell):
$ I = (V_"ocv" - sqrt(V_"ocv"^2 - 4 R P_"dc")) / (2 R) $
Heat per cell, ohmic + Butler--Volmer overpotential, fitted to the energy shortfall of Batemo's 13 measured discharges
(7/7 points within 4 %):
$ q = (R_h I^2 + b I "asinh"(I \/ I_0)) exp(E_a / R (1/T - 1/298.15)) $
$R_h$ 0.0726 mΩ, $b$ 77.3 mV, $I_0$ 59.6 A, $E_a$ 20.4 kJ/mol; cell temperature = battery inlet + 2 K = 32 °C (factor 0.828).

*Worked example (100 kW).* $P_"dc"$ = 100.85 kW; $V_"ocv"$ = 200 · 3.269 = 653.8 V; $R$ = 0.280 Ω → *$I$ = 166.1 A*, terminal
607 V. Per cell (2.00 + 22.41) · 0.828 = 20.2 W → *$Q_"batt"$ = 4.05 kW* (old 200 · 157² · 0.8125 mΩ = 4.00 kW). Close
here, but the shape differs: at 55 kW 1.42 vs 1.21 kW.

*Not modelled: HV wiring and busbar heat.*

ASSUMED harness: DC pack → inverter 2 × 3 m of 50 mm² Cu; AC inverter → motor 3 × 1 m of 35 mm²; inside the pack 200 welded cell joints × 20 µΩ (typical 10–50 µΩ), 2 contactors × 0.2 mΩ, fuse 0.3 mΩ, 4 connectors × 0.05 mΩ; copper at 90 °C.

#table(columns: 8,
  [Case], [DC current], [AC current], [DC cables], [AC cables], [Pack busbars, contactors], [Total], [vs loop heat], [55 kW], [89 A], [98 A rms], [21 W], [18 W], [39 W], [78 W], [1.3 %], [100 kW], [169 A], [179 A rms], [75 W], [60 W], [140 W], [276 W], [1.9 %], [150 kW], [270 A], [269 A rms], [191 W], [136 W], [356 W], [683 W], [3.9 %],
)

- *Drive: not critical for the loop.* The cables sit in air, so their heat never reaches the coolant. The pack-internal part (140 W at 100 kW) goes into the immersion coolant. That is 3.5 % of the 4.05 kW battery heat and lies inside the pessimistic × 1.10 on battery heat.
- *Fast charge (662 A): the wiring does matter.* Pack-internal heat is 2.15 kW against 33–37 kW of cell heat (+6 %, inside the spread of the heat laws). The charge path itself is the real issue:

#table(columns: 3,
  [Inlet → pack cable (2 × 2 m)], [Heat], [Adiabatic rise in 10 min], [1 × 95 mm² per pole], [406 W], [186 K (not feasible)], [2 × 95 mm² per pole], [203 W], [46 K], [2 × 120 mm² per pole], [161 W], [29 K],
)

A 662 A DC path needs about 2 × 95–120 mm² per pole or a liquid-cooled inlet and cable (as high-power charge cables use). The DC inlet, contactors and fuse need a 662 A, 10-min rating.


== Heat loads, all cases
#figure(
  table(columns: (1.4fr, 0.8fr, 1fr, 1fr, 0.7fr, 1fr),
    [Case], [Motor speed [rpm]], [Motor $eta$ [%] / heat [kW]], [Inverter $eta$ [%] / heat [kW]], [Battery [kW]], [Total [kW] (old)],
    [55 kW], [6100], [92.0 / 4.38], [99.32 / 0.38], [1.42], [6.18 (5.08)],
    [100 kW], [8133], [90.0 / 9.99], [99.16 / 0.84], [4.05], [14.88 (11.05)],
    [150 kW (battery at 55 kW: 30 s pulse)], [8133], [90.3 / 14.58†], [98.95 / 1.59], [1.42], [17.60 (11.77)],
    [150 kW, battery at 150 kW (beyond the 30 s pulse; duration check @td-p150)], [8133], [90.3 / 14.58†], [98.95 / 1.59], [8.11], [24.28 (19.57)],
  ),
  caption: [Heat loads. † Outside both efficiency maps: extrapolated (flag `in_map`). The loop heat rises 22--50 %, all of it from the motor; the inverter heat roughly halves.],
) <tab-loads>

= Loop model and the split
<td-loop>
== Equations
Heat capacity rates $C = rho c_p dot(V)$ (AC-110 at the local temperature), in flow order:
+ Battery: $T_"inv,in" = T_"bat,in" + Q_"batt" \/ C(V + V_b)$
+ Inverter: $T_"inv,out" = T_"inv,in" + Q_"inv" \/ C(V)$
+ Motor inlet (inverter oil + boost oil): $T_"m,in" = (x V T_"inv,out" + V_b T_"inv,in") \/ V_m$
+ Motor: $T_"m,out" = T_"m,in" + Q_"mot" \/ C(V_m)$
+ Radiator (effective $U A$ at the catalogue air flow; air inlet = $T_"amb"$, parallel/upstream air path, @td-d107): $T_"rad,out" = T_"amb" + (T_"m,out" - T_"amb") e^(-U A \/ C(V_m))$, $U A = 384 (V_m \/ 10)^(0.329)$ W/K (D92)
+ Chiller outlet for a 30 °C battery inlet: $T_"ch,out" = (V_"bat" T_"bat,in" - V_m T_"rad,out") \/ ((1 - x) V)$; duty $Q_"ch" = C((1-x)V)(T_"inv,out" - T_"ch,out")$
+ Chiller check: $Q_"ch" <= Q_"max"$ (plate-model capacity at $T_"evap"$ = 0 °C); the $T_"evap"$ that just delivers $Q_"ch"$ sets $"COP" = 0.445 thin T_e \/ (T_"amb" + 15 "K" - T_e)$ and $W_"comp" = Q_"ch" \/ "COP"$

*Constraints:* motor outlet ≤ 100 °C; motor inlet ≤ 85 °C; 8 ≤ $V_m$ ≤ 10 L/min; spray $Delta p$ ≤ 13.8 kPa; inverter inlet
≤ 65 °C; inverter $T_j$ ≤ 150 °C (design target, added 12-03 in D97; no selected point changes); chiller capacity; pump outlet ≤ 170 kPa (relief V4). *Search:* $x$ 0--0.99, $V_b$ 0--10 L/min in 0.5 L/min steps;
objective = least auxiliary power (compressor + both pumps).

== Worked example: 100 kW, 40 °C
<td-worked>
Optimum $x$ = 0, $V_b$ = 8.0 L/min: all inverter flow goes to the chiller, the motor runs on boost oil.

#figure(
  table(columns: (1.3fr, 2fr),
    [Step], [Value],
    [Battery: 18 L/min, $C$ = 532 W/K], [$T_"inv,in"$ = 30 + 4046/532 = *37.6 °C*],
    [Inverter: 10 L/min, $C$ = 297 W/K], [$T_"inv,out"$ = 37.6 + 844/297 = *40.4 °C*],
    [Motor: 8 L/min of boost oil, $C$ = 237 W/K], [$T_"m,in"$ = 37.6 °C → $T_"m,out"$ = 37.6 + 9994/237 = *79.7 °C* (≤ 100 ✓)],
    [Radiator: $U A$ = 384 · 0.8^0.329 = 357 W/K, NTU 1.51, $epsilon$ 0.78], [$T_"rad,out"$ = 40 + 39.7 · 0.222 = *48.8 °C*, $Q_"rad"$ = *7.33 kW*],
    [Chiller outlet for a 30 °C battery inlet], [$T_"ch,out"$ = (18 · 30 − 8 · 48.8)/10 = *14.9 °C*],
    [Chiller duty], [$Q_"ch"$ = 297.6 · (40.4 − 14.9) = *7.59 kW*],
    [Capacity at 0 °C (77 plates, 1.0 mm gap, NTU 1.32, $epsilon$ 0.73)], [$Q_"max"$ = *8.66 kW* ✓ (margin 14.2 %)],
    [Evaporating temperature for 7.59 kW], [*5.1 °C* → COP 2.48 → *$W_"comp"$ = 3.06 kW*],
    [Heat balance], [$Q_"rad" + Q_"ch"$ = 14.92 vs 14.88 kW (+0.23 %)],
  ),
  caption: [Sizing point, step by step (`results/phase2/total_design/loop_model.json`, `best.peak_40`).],
) <tab-worked>

== All cases
#figure(
  table(columns: (1fr, 0.7fr, 0.9fr, 0.9fr, 0.6fr, 0.9fr, 0.6fr, 0.6fr, 0.5fr, 0.8fr),
    [Case], [$x$ / $V_b$], [Flows motor / chiller / battery [L/min]], [$T_m$ in → out [°C]], [$Q_"rad"$ [kW]], [$Q_"ch"$ / $Q_"max"$ [kW]], [$T_"evap"$ [°C]], [$W_"comp"$ [W]], [$T_j$ [°C]], [Result],
    [55 kW, 25 °C], [0.80 / 0], [8 / 2 / 10], [36.1 → 54.6], [5.45], [0.73 / 2.07], [23.6], [91], [50.3], [#ok],
    [55 kW, 40 °C], [0 / 8.0], [8 / 10 / 18], [32.7 → 51.2], [2.06], [4.12 / 7.24], [14.8], [1290], [48.0], [#ok],
    [100 kW, 25 °C], [0.25 / 5.5], [8 / 7.5 / 15.5], [39.7 → 81.7], [10.49], [4.43 / 7.34], [16.8], [798], [74.7], [#ok],
    [*100 kW, 40 °C*], [0 / 8.0], [8 / 10 / 18], [37.6 → 79.7], [7.33], [7.59 / 8.66], [5.1], [3055], [73.4], [#ok],
    [150 kW, 25 °C], [0.10 / 7.0], [8 / 9 / 17], [33.5 → 95.2], [12.93], [4.69 / 7.62], [14.9], [917], [99.9], [#ok],
    [150 kW, 40 °C], [0 / 8.0], [8 / 10 / 18], [32.7 → 94.4], [10.02], [7.62 / 8.14], [2.5], [3260], [99.7], [#ok],
  ),
  caption: [All cases (heat balance within 0.3 % in every case; motor loss fit of D103).],
) <tab-cases>

- *With the default models every case closes*, at 25 and 40 °C, including 150 kW held steady (at 40 °C with 7 % chiller
  margin). *Safe-use check* (@td-safe): with every model pessimistic, 55 kW and 100 kW at 25 °C hold
  the 30 °C battery inlet; 100 kW at 40 °C holds every hard limit (battery inlet ≤ 38.0 °C, motor outlet ≤ 99 °C);
  150 kW has no pessimistic steady state and is safe only as the time-limited event it is (D103).
- $T_j$ ≤ 100 °C everywhere (target 150 °C, [O16] met with ≈ 50 K margin).
- *What the split does:* with the motor fed by cool battery oil, the optimum at 40 °C puts all inverter flow through the
  chiller ($x$ = 0); at 25 °C, where the radiator is cheap, it sends 10--80 % of it to the motor branch and runs the boost
  pump less. The radiator takes 33--88 % of the heat because the motor outlet (51--95 °C) is above ambient.
- *Cost of the 8 L/min motor flow*, at 55 kW / 40 °C: cool motor inlet → radiator inlet only 51 °C → radiator 2.06 kW,
  compressor 1290 W. With the minimum off (`V_MOT_MIN=0`) the motor would run at 2.4 L/min and the compressor at 526 W.

= Pressure drop and pumps
<td-dp>
Terms (hydraulics from `calc/phase1/total_design_deprecated/phase2_loop.py`, chiller from the plate model):
- battery manifold + gaps (`calc/phase1/battery/batt_manifold_sb2.py`, log-log in flow);
- inverter core (CFD) + 3.8 kPa manifold reserve;
- piping 6 m of 16 mm at the battery flow (conservative; laminar 64/Re, Blasius above 2300, $K$ = 10);
- filter F2 (HYDAC LF 30) and strainer F1;
- P1 isolation valve (main path, $K_v$ 5.67 m³/h) and P2 check valve (boost path, 3.45 kPa cracking + $K_v$ 5.71 m³/h; zero with P2 off), D109;
- motor branch = spray orifice + radiator + V1/V3 ports; chiller branch = plate model + V1 port. The branch with the
  lower $Delta p$ gets the balancing valve.

Main pump head = the larger branch path plus the series terms; boost head = F1 + battery + piping + motor path + check valve.

#figure(
  table(columns: 11,
    [Battery], [Inverter], [Piping (18 L/min)], [F2], [F1], [P1 iso valve], [Motor branch], [Chiller branch], [P2 check valve], [*Main pump P1*], [*Boost P2*],
    [0.77], [4.66], [23.4], [12.4], [0.51], [1.26], [14.7 (spray 8.8)], [7.0 (chiller 5.9)], [4.24], [*57.7*], [*43.6*],
  ),
  caption: [Pressure drop at 100 kW / 40 °C [kPa]. With the 1.0 mm chiller (D98) the motor branch decides the main pump head; the 0.6 mm pack (chiller 41.7 kPa, Re ≈ 18) had made it 84.5 kPa.],
) <tab-dp>

Pump model (Concentric 200, positive displacement; D93, D111): $D$ = 3.55 cm³/rev fitted to the data-sheet flow chart,
$n = (dot(V) + dot(V)_"slip") \/ D$ with $dot(V)_"slip" = K_s Delta p \/ mu_"ref" (mu_"ref" \/ mu)^(0.66)$ (measured gerotor);
shaft torque from the Wilson loss model of the same pump, motor + controller 0.80 (assumed). Details: component-model
notes, Pumps.

#figure(
  table(columns: (0.8fr, 1.6fr, 1.8fr),
    [Case], [Main pump P1: head, speed, $P_"el"$], [Boost P2: flow, head, speed, $P_"el"$],
    [55 kW], [42--59 kPa, 2882--2909 rpm, 30--35 W], [off (25 °C) or 8 L/min, ≤ 45 kPa, ≤ 2323 rpm, ≤ 24 W],
    [100 kW], [52--58 kPa, 2897--2906 rpm, 33--34 W], [5.5--8 L/min, 37--44 kPa, 1607--2321 rpm, 14--23 W],
    [150 kW], [56--58 kPa, 2904--2907 rpm, 34--35 W], [7--8 L/min, 41--44 kPa, 2036--2322 rpm, 20--23 W],
  ),
  caption: [Pump operating points (25 / 40 °C ranges).],
) <tab-pumps>

- The data-sheet speed range 250--3500 rpm is enforced for P1 and a running P2 (@td-d111); P2 is off at 55 kW / 25 °C.
- The main pump stays inside its 3500 rpm limit in every case (≤ 2909 rpm, about 17 % margin; pessimistic ≤ 3000 rpm, D111).
- Displacement needed at 3500 rpm (`calc/phase2/total_design/open_items_model.py`, slip scaled with size): *2.93 cm³/rev*
  for 10 L/min at the highest drive head, 59 kPa (fitted 3.55), 2.47 for the cold start (8.5 L/min, 174 kPa).
- B19 (displacement) is resolved by the data-sheet chart (D111); open is the chart oil's grade/viscosity (B24).
- Pumping (30--59 W in drive) is 2--5 % of the compressor power at 40 °C; at 55 kW / 25 °C, where the compressor runs
  only 91 W, it is about a quarter of the auxiliary power.

== Chiller gap and the 1 mm rule (D98, adopted)
<td-gap>
The 12 kW class calibrates to a 0.60 mm gap, below the DOE 1 mm rule. *The design uses a 1.0 mm pack* of the same plate
size and the same capacity at the sizing point (8.67 kW at 40.5 °C, 10 L/min, $T_"evap"$ 0 °C;
`calc/phase2/total_design/open_items_model.py`). It is larger for the same duty, but a clogged chiller channel would starve the
battery's only active cooling, and that risk is not acceptable for a size gain.

#figure(
  table(columns: 6,
    [Gap [mm]], [Plates], [Pack [mm]], [AC-110 $Delta p$ at 10 / 15.8 L/min [kPa]], [WEG rating [kW]], [1 mm rule],
    [0.6], [49], [49], [45.9 / 76.4], [12.1], [no],
    [0.8], [63], [76], [15.0 / 25.0], [12.9], [no],
    [*1.0 (design)*], [*77*], [*108*], [*6.4 / 10.8*], [13.4], [*yes*],
    [1.2], [93], [149], [3.3 / 5.7], [13.8], [yes],
  ),
  caption: [Chiller plate packs of equal capacity.],
) <tab-gap>

*What the 0.6 mm pack would offer.* Less than half the length (49 instead of 108 mm, ≈ 0.9 kg lighter) for the same
capacity, and the geometry the Valeo class rating was calibrated on. It sits behind the 10 µm filter F2, so the particles
that reach it are far below 1 mm. In the loop it would raise the main pump head to 86--91 kPa at 40 °C (≤ 2957 rpm,
inside the limit; D111) and change auxiliary power by under 2 %. It would be worth revisiting only with Valeo's AC-110
rating (B16) and evidence that wear debris downstream of F2 stays small.

== Pipe routing estimate
<td-pipes>
The 6 m placeholder ([S14]) at the full battery flow gives 23.4 kPa. A segment-by-segment estimate for a RWD sedan (drive
unit, tank and pumps at the rear; pack under the floor; radiator and chiller at the front; all positions ASSUMED, no CAD):
9.2 m of 16 mm hose, each segment at its own flow → *11.9 kPa* in the main-pump path and *9.8 kPa* in the boost path at
100 kW / 40 °C. The placeholder is conservative by about 2 × on head; the hose length (9.2 m) is longer than the 7 m in the
mass count.

= Fast charge (4.8 C)
<td-fc>
Same cell model at the USABC 10-min charge: $I$ = 4.8 · 138 = 662 A per cell; at 30 °C
$q$ = (0.0726 · 10⁻³ · 662² + 0.0773 · 662 · asinh(11.1)) · 0.873 = *166 W per cell → 33.3 kW per pack* (old basis
1.25 · 0.65 mΩ: *71.3 kW*).

*Robust across heat laws, not yet a design change.*
- The three forms that fit the same energy-balance data give 166 / 173 / 187 W per cell, i.e. *33.3--37.4 kW* per pack
  (`calc/phase2/total_design/open_items_model.py`): about half the old basis whichever form is used.
- Limits of the data: 662 A is 18 % above the highest energy-balance current (563 A), and Batemo's runs are discharges
  (charge data only in its paid tier; request B21). This still matters with the cooler at the charger: the heat sets the
  duty the charger must take and the cell-core margin. To check first: Batemo charge data or a 4.8 C bench charge.

*Where the heat goes (D100): a heat exchanger at the charger, not in the car.* The car is parked for the ten minutes of a
fast charge, so the design sends the battery's AC-110 out to the charger through two DN32 dry-break couplings; the charger
pumps it, cools it and checks its quality (Track 2 of D73, `report/phase1/cooling/cooling_notes.typ`). The on-board
alternative (Track 1: B427-type plate HX, eP80 pump, strainer, two valves, flow meter) is dropped:
- *Driving efficiency.* The on-board set weighs 20.4 kg against 1.8 kg (inlet filter, relief, dielectric sensor), and it is
  carried on every drive to be used only while charging. At 2.6--4.2 W/kg (WLTC, 60 % / no regeneration, $C_"rr"$ 0.010,
  drivetrain 0.85; D71, assumed vehicle data) the 18.6 kg cost *48--77 W at the WLTC mean speed, +1.0--1.7 Wh/km: about
  0.7--1.1 % of the driving energy* of a 150 Wh/km car (2--3 % with the industrial B427 frame).
- *Thermal margin.* With a 20 °C charger supply (an assumed charger capability) and cells pre-chilled to 20 °C, the cell core stays at 54.0 °C at 4.8 C (CFD, updated 12-04), 12 K more margin to
  the 65 °C limit than the on-board HX (which would be near 65.9 °C, estimate).
- *Fewer parts* on the vehicle: the HX, the charging pump, its strainer and the two isolation valves leave the design.
- *What it costs:* the charger must handle the vehicle's dielectric (quality control) and no vehicle--charger coolant
  coupling standard exists yet (request B15). Chargers without the interface use the fallback: on-board chiller only,
  slower charge. The tank shrinks from 6 to 5 L (D102): only the 32 mm stubs to the vehicle inlet (2.4 L) and the inlet
  filter (≈ 0.5 L, assumed) stay filled on board, against the 7.8 L Track 1 branch.

= 150 kW peak (p150)
<td-p150>
*One treatment of 150 kW (D99).* 150 kW is the DOE 2024 peak and, for the HVH250 at 700 V, a peak point (continuous
≈ 138 kW; rated peak time 60 s). The 20 L/min turbo (D60) was introduced when the prototype reached $T_j$ 161 °C at
10 L/min. With the boost pump (D80) and the corrected radiator (D92) the 10 L/min loop now holds 150 kW by itself:
$T_j$ 100 °C (87 °C at 20 L/min), motor outlet 89--91 °C (90--92 °C), auxiliary power 873 / 3119 W at 25 / 40 °C
(827 / 2795 W) (D99 values; with the D103 motor fit: motor outlet 94--95 °C, 976 / 3327 W). The turbo was dropped: no 20 L/min pump variant (≥ 7.0 cm³/rev), no pump head at the relief setting, and
one case set for 150 kW instead of two.

*Steady state* (@tab-cases): closes at 25 and 40 °C with the battery heat of the 30 s pulse stored in the cells;
$T_j$ 100 °C, motor outlet 94--95 °C, compressor 0.9--3.3 kW.

*Duration, default models* (`calc/phase2/total_design/p150_duration_model.py`, updated 12-04 D109: two-node cells + coolant
transient with $C_"pack"$ = 704.3 kJ/K and battery oil capacity rate $dot(C)(V + V_b)$ evaluated at each step's actual
battery flow 18--19 L/min; split and boost re-optimised every 5 s, battery heat from the cell model at 150 kW and the cell
temperature). The start is the 55 kW steady state, $T_c (0) = T_b + Q_"b,55" (1\/U A_c + 1\/(2 dot(C)))$ with $dot(C)$ at that
ambient's 55 kW battery flow (10 / 18 L/min): 32.85 / 31.78 °C, so $Q_"bc" (0)$ = 1.42 kW (asserted in the code):
- *No hard cooling limit is crossed in 30 min* at 25 or 40 °C, but the motor oil outlet reaches 99.9 °C (25 °C, at 8.5 min)
  and *100.00 °C* (40 °C, at 27.5 min) while the split/boost holds it ≤ 100 °C. At 25 °C the battery inlet stays at
  30 °C throughout; at 40 °C the chiller reaches capacity after *5.5 min (330 s)* (7.6 min with the D107 start state)
  and the battery inlet drifts to *32.6 °C* by 30 min.
- After 60 s (25 / 40 °C): $T_j$ 102.5 / 100.7 °C, motor outlet 96.6 / 95.2 °C, cell core 33.8 / 32.9 °C, chiller need /
  capacity 5.67 / 8.65 and 7.91 / 8.32 kW. After 30 min: pack-mean cell core 38.4 / 39.6 °C, $T_j$ 111.1 / *111.5 °C*,
  Arrhenius-decayed battery heat 6.75 / 6.52 kW (6.33 / 5.43 kW transferred to oil).
- *The motor's 60 s rated peak (HVH250) is the only limit on 150 kW.* A longer event needs a motor thermal model.

= Power chain (battery → shaft)
<td-chain>
#figure(
  table(columns: 6,
    [$P_"ac"$ [kW]], [$P_"dc"$ [kW]], [Battery heat [kW]], [$P_"chem"$ [kW]], [$P_"mech"$ [kW]], [Chain $eta$ [%]],
    [55], [55.38], [1.42], [56.80], [50.62], [89.1],
    [100], [100.84], [4.05], [104.89], [90.01], [85.8],
    [150], [151.59], [8.11], [159.70], [135.42], [84.8],
  ),
  caption: [Power chain, $P_"chem" = P_"dc" + Q_"batt"$.],
) <tab-chain>
The motor is the largest loss at these speeds, so the case speeds matter: 100 kW at 90 km/h instead of 120 km/h gives
$eta_"mot"$ 92.2 % (7.8 instead of 10.0 kW).

= Error budget
<td-error>
#figure(
  table(columns: (1fr, 1.8fr, 1.5fr),
    [Source], [Size], [Effect],
    [Motor map fit], [loss 0.53--0.70 kW rms (13--18 %), unbiased at ≥ 5000 rpm / ≥ 40 kW (D103); max 4--6 kW at map edges], [±0.7--1.1 kW motor heat at 100 kW],
    [Motor bound], [BW … Remy = loss × 1 … × 1.81; default × 1.344], [7.4--13.4 kW at 100 kW / 8133 rpm],
    [Motor 150 kW points], [outside both maps], [extrapolated],
    [Battery heat], [7/7 points within 4 % (25 °C, ≤ 563 A, discharge)], [±0.2 kW at 100 kW],
    [Inverter], [$f_"sw"$, $m$, $cos phi$, switching voltage exponent 1.3 assumed], [±30 % switching loss → ±0.25 kW at 100 kW],
    [Chiller], [calibrated to a class rating (12 kW, 10 kPa WEG) at 0.6 mm and moved to the 1.0 mm pack with the same plate model (D98); refrigerant-side $h$ 3000 W/m²K and rating condition assumed; WEG viscosity at 65 °C], [capacity and $Delta p$ ±20 % (judgement); Valeo data needed (B16)],
    [Radiator $U A$], [HYDAC family fit, lower bound (D92): laminar oil side without viscosity credit, least-UA air fraction], [upper bound (turbulent oil side) is 25--40 % higher; ±5 % catalogue tolerance; B22],
    [Pumps], [Concentric: one spec point; slip law and torque from one measured gerotor (D93); $eta_v$ 0.9 and $eta_"mc"$ 0.8 assumed], [power ±35 % (how the measured friction scales); speed ±10 %, power ±30 %],
    [Piping], [6 m of 16 mm placeholder ([S14])], [7--24 kPa of the head (drive cases)],
  ),
  caption: [Error budget.],
) <tab-error>

== Safe-use rule (D85/D86)
<td-safe>
The component models are not all conservative (`report/phase2/component_remodel/component_remodel_notes.typ`: the chiller capacity is
class-calibrated, the inverter uses typical $R_"DS(on)"$, the battery credits warm cells). Decision (user, D86): *design with the
default models; check every conclusion that depends on the 30 °C battery-inlet target or on a 150 kW steady state
against the pessimistic set* (`calc/phase2/component_remodel/model_conservatism.py`, `apply_pessimistic()`: motor at the Remy level, inverter at
maximum $R_"DS(on)"$ and × 1.3 switching energy, battery heat × 1.10 without Arrhenius credit, chiller capacity × 0.8 and
$Delta p$ × 1.3, compressor COP × 0.8 (D95, Song 2023), AC-110 viscosity × 1.12 (D96, [O26]), radiator × 0.9, pumps derated).

#figure(
  table(columns: (1fr, 1.3fr, 1.9fr),
    [Case], [Default models (@tab-cases)], [Pessimistic set: battery inlet held, $T_j$ / motor outlet],
    [55 kW, 25 / 40 °C], [closes / closes], [*30.0 °C* (target held), 55 / 60 °C and 54 / 58 °C],
    [100 kW, 25 °C], [closes], [*30.0 °C*, 88 / 95 °C],
    [100 kW, 40 °C], [closes], [38.0 °C, 97 / 99 °C],
    [150 kW, 25 °C], [closes], [no steady state (short 1.4 kW at 30 °C; above 32 °C the motor outlet passes 100 °C; 31.5 °C before D103)],
    [150 kW, 40 °C], [closes], [no steady state ≤ 52 °C (short 4.4 kW; time-limited: ≈ +4 K in 60 s)],
  ),
  caption: [Results under the safe-use rule (`results/phase2/component_remodel/model_conservatism.json`). Hard limits: battery inlet ≤ 52 °C (USABC), $T_j$ ≤ 150 °C, motor outlet ≤ 100 °C.],
) <tab-safe>

*Statements that survive the rule:*
- the 30 °C battery inlet holds at 55 kW (25 and 40 °C) and at 100 kW at 25 °C;
- up to 100 kW at 40 °C, even held steady, every hard limit holds (battery inlet ≤ 38.0 °C, $T_j$ ≤ 97 °C, motor outlet
  ≤ 99 °C, 1 K under its limit);
- 150 kW (25 and 40 °C) is safe as the time-limited event it is (DOE 30 s, motor 60 s rating).

*Statements that need the qualifier "with the default models":* the 30 °C target at 100 kW / 40 °C; 150 kW as a steady
state at 25 or 40 °C (at 25 °C since D103); the duration result of @td-p150 (cooling side). Design variants
are checked the same way: `import model_conservatism as MC; MC.apply_pessimistic()`, then `loop_model.best(case, T_amb)`.

= Cold start (−20 °C)
<td-cold>
- *Main pump* at the cold hydraulic point (D109, D110, `coldstart_model.py` `cold_point()`, JSON `cold_point`; AC-110 154 cSt, isothermal `T_mean = T` in `Chiller.run`).
  D75 rule on the current loop: V1 opens the chiller branch too (compressor off), V3 bypasses the radiator, boost off, largest
  flow with spray ≤ 13.8 kPa, outlet ≤ 170 kPa (relief V4), ≤ 3500 rpm and ≤ 10 L/min. Result: *8.54 L/min* (motor 6.95,
  chiller 1.60), head *174.3 kPa*, 2453 rpm, $eta_v$ from the pump model, *136 W* (D111). *The relief valve binds; with the 42-hole
  ring the spray cap does not* (6.93 kPa; the cap alone would allow 9.8 L/min on the motor side). The earlier 6.2 L/min,
  143.5 kPa, 86 W point and its 5.8 L/min motor limit belonged to the prototype's 25-hole ring. Terms [kPa]: piping 70.7,
  filter F2 52.6, inverter core 28.2 (CFD Δp scaled with viscosity, assumed laminar, upper bound), motor/chiller branches 10.9,
  strainer 4.3, battery 3.1, inverter manifold 2.8, P1 isolation valve 1.63. The point sits on the relief set value, so it
  has no relief margin.
- *Battery:* the heat factor at −20 °C is $exp(E_a \/ R (1\/253.15 - 1\/298.15))$ = *4.32* at the same current (at 50 A:
  13.5 vs 3.1 W per cell), which helps self-warming. Over 20 → −20 °C the same law gives × 3.75, the full-charge value of
  Yi et al. 2018 (EIS, LFP/graphite: × 3.74 / 5.11 / 6.20 at 100 / 50 / 0 % SOC; the rise sits in the graphite anode). The
  50 % and 0 % SOC values are run as variants on a separate pack instance (D95).
- *Warm-up −20 → 15 °C rerun* (`calc/phase2/total_design/coldstart_model.py`, 55 kW at 90 km/h, cabin heater 3.7 kW, every heat rate
  recomputed at the current temperature; $C_"pack"$ 704.3 kJ/K since D107): *44.2 min* (44.0--44.3 min for winding offsets +20 to +60 K). Battery heat
  13.6 kW at −20 °C falling to 2.7 kW at 15 °C; motor 4.2--4.3 kW (iron loss dominates at 6099 rpm, so the winding
  temperature hardly matters); inverter 0.37 kW. The prototype held the rates fixed and gave 45 (41--85) min: the same
  centre, now without the multiplier guess.
- *Cell cut-off (D95).* The warm-up draws ≈ 59 kW (55 kW drive, inverter loss, 3.7 kW cabin, pump). At −20 °C the default
  pack gives at most *52.6 kW* within the 2.5 V/cell cut-off (OCV at 50 % SOC, steady R0 + R1 × Arrhenius): 59 kW would
  pull the cells to ≈ 2.35 V. With a 2.2 / 2.0 V cold cut-off it gives 64 / 70 kW (the EVE LF280 spec rates −20 °C
  capacity to 2.0 V); under Yi's 50 % / 0 % SOC resistance only 37 / 30 kW. *[O24]: 55 kW is not available at −20 °C.*
- *Resolved by a derated start* (`warmup_derated()`: drive at the largest power within the cut-off, up to 55 kW):

#figure(
  table(columns: (1.4fr, 1fr, 1fr, 1fr),
    [Case], [Drive at −20 °C], [Full 55 kW after], [Warm-up to 15 °C],
    [Default (× 3.75)], [48.7 kW], [2.6 min], [44.5 min],
    [Cabin heater 7 kW], [45.4 kW], [3.8 min], [42.4 min],
    [Yi × 5.11 (50 % SOC)], [33.6 kW], [9.8 min], [41.7 min],
    [Yi × 6.20 (0 % SOC)], [26.4 kW], [14.4 min], [41.5 min],
    [Yi × 6.20 + heater 7 kW], [23.1 kW], [15.5 min], [40.3 min],
  ),
  caption: [Derated cold start (`results/phase2/total_design/coldstart_model.json`, `derated`). A real BMS keeps a voltage margin: a few kW less and somewhat longer.],
) <tab-cold-derate>

  The warm-up to 15 °C barely changes (41--45 min). At the cut-off the battery makes the most heat it can, so the
  high-resistance cases warm themselves fastest. The cold-start case is therefore a *derated start*: a BMS power limit for
  the first 2.6--15.5 min, no hardware change. 23--49 kW is enough to drive; the 55 kW is a grade or acceleration demand
  (inference).
- *Cabin load:* 3.7 kW is confirmed for steady state (ANL 2024 program record, Table 2: 3.73 kW at −17.8 °C). Warm-up
  peaks are higher (8.75 kW at −10 °C, Humphries & Loiselle-Lapointe 2026, browser copy requested); the 7 kW case above
  covers it.
- *Still needed:* the Blade 2.0 power map vs temperature and its cold cut-off voltage (C5). The only public LFP map
  (EVE LF280, a 1 C storage cell) allows 0.3× pulse and 0.1× continuous current at −20 °C, a pessimistic bound.
- *Proposed, not decided:* the boost pump stays off at cold start (motor branch at the cold-start rule flow).

= Materials compatibility and reliability (brief item 4)
<td-reliability>

== Compatibility with AC-110

#table(columns: 4,
  [Interface], [Material], [Basis], [Status], [Battery cells], [BYD Blade: Al can, polymer insulation wrap, vent; welded Al busbars], [AC-110 TDS: "broadest material compatibility index", material-compatibility warranty; synthetic hydrocarbon (PAO class)], [to confirm for the cell wrap and vent membrane with BYD / Engineered Fluids], [Motor windings], [HVH250 enamelled hairpin, insulation system for oil (ATF) spray cooling], [the motor is built for direct oil cooling; AC-110 is a lower-viscosity synthetic hydrocarbon], [compatible by class; confirm varnish with BorgWarner], [Inverter package E], [live Cu spreader, Ag sinter, SiC dies in the coolant; insulation by the fluid], [AC-110 > 60 kV over 2 mm (ASTM D1816) against 650 V], [depends on keeping the fluid clean and dry (next subsection)], [Seals, hoses], [FKM or HNBR static seals (no EPDM); PTFE-lined or FKM/ACM hose (SAE J30 R7)], [pump and small-parts notes (D62, D69)], [specified; elastomer swell test with AC-110 still open], [Pumps, valves, filter], [wet-rotor pump, Rheinmetall valves, HYDAC LF 30], [oil-rated parts], [the Concentric pump's datasheet is oil-rated (Spirax S6)], [Refrigerant side], [R-1234yf in a separate loop; chiller plates separate the two fluids], [brief requirement], [a chiller leak would mix refrigerant into AC-110 → pressure switch, service],
)

== Leaks, moisture, contamination, fluid ageing, fault isolation

- *Leaks:* one loop holds 39.5 L. A leak drains battery, inverter and motor together; the separate baseline loses only one loop.
  - Mitigation: tank low-level switch with power derating; dry-break coupling at the fast-charge inlet (D100: the charger side carries the rest); FKM seals.
  - A dielectric leak is not an electrical hazard, unlike water–glycol.
- *Moisture:* the vented tank breathes through a desiccant. Water lowers the dielectric strength that package E relies on; AC-110's moisture sensitivity is not quantified (open).
  - One dielectric/moisture sensor at the charger interface only (D112); none in the tank; fluid checks at service.
- *Contamination:*
  - 1 mm minimum passage everywhere (DOE rule; gyroid 1.02 mm, chiller 1.0 mm since D98).
  - 10 µm filter F2 before the inverter, plus a coarse strainer F1.
  - The battery slots (1.5 × 1.5 mm) are the uniformity-critical part: on the earlier SDI pack (1.5 × 1.0 mm slots) about 0.03 mm of uneven deposit used up the 0.5 K uniformity budget; no fouling limit has been computed for the present slots, which have little or no margin at 10 L/min.
  - F2's bypass (3 bar) cannot open below the 1.7 bar relief, so a clogged filter shows as falling flow at full pump speed. The clogging indicator gives the warning.
- *Fluid ageing:* the TDS gives a 10-year service life (oxidation stability) and a 0/5/10-year warranty; flash point 193 °C. The hottest wetted copper reaches ≈ 150 °C at the CFD design point; the fluid's film-temperature limit is requested (B13).
- *Fault isolation:* no valve isolates a component (the fast-charge valves V2 left with D100). A fault inside the loop affects all three components. That is the price of integration.

== Single failures, computed on the loop model

`calc/phase2/total_design/reliability_model.py` → `reliability_model.json`: the loop is re-optimised after each failure. If it can no longer hold 30 °C at the battery inlet, the lowest battery inlet it can hold is given, with the *hottest cell core* there (D106/D107: `p150_duration_model.cell_core`, outlet-end cell in the weakest gap, oil rise / $f_"wc"(V_"bat")$ from the manifold Monte Carlo p5: 0.902 at 10 L/min, 0.923 at 18 L/min). The last two columns give the largest continuous drive power that keeps that core ≤ 52 °C (assumed 90 km/h up to 55 kW, linear to 120 km/h at 100 kW).

#table(columns: 7,
  [Failure], [55 kW, 25 °C: inlet / core], [55 kW, 40 °C], [100 kW, 25 °C], [100 kW, 40 °C], [Power at core ≤ 52 °C, 25 °C], [40 °C],
  [Chiller / compressor lost], [33.0 / 38.4], [47.5 / 51.1], [43.0 / *54.5*], [*no steady state ≤ 52 °C inlet*], [93 kW], [58 kW],
  [Radiator fan lost (UA × 0.3, low speed)], [30.0 / 33.4 (aux 0.8 kW)], [30.0 / 33.4 (1.9 kW)], [34.5 / 43.0], [38.5 / 46.1 (4.56 kW)], [≥ 100 kW], [≥ 100 kW],
  [Boost pump P2 lost], [30.0 / 35.9], [36.0 / 41.0], [32.0 / 47.7], [43.0 / *54.5*], [≥ 100 kW], [92 kW],
  [Split valve V1 stuck at x = 0], [30.0 / 33.4], [30.0 / 33.4], [30.0 / 39.8], [30.0 / 39.8], [≥ 100 kW], [≥ 100 kW],
  [Main pump P1 lost], table.cell(colspan: 6)[inverter without flow: drive must stop (single point of failure)],
)

In every computed case $T_j$ stays ≤ 90 °C and the motor outlet ≤ 97 °C. *What limits the drive after a failure:*

- the main pump P1 lost: the drive stops (as in any one-pump loop; the separate baseline has one per loop);
- the chiller lost: derate to 93 kW at 25 °C and 58 kW at 40 °C (55 kW holds a 47.5 °C inlet with the core at 51.1 °C);
- P2 lost at 40 °C: 100 kW would put the core at 54.5 °C; derate to 92 kW.

Default models; margins of about 1 K would not survive the pessimistic set. Under the pessimistic set the held 100 kW / 40 °C
state (inlet 38.0 °C, 18.5 L/min, $f_"wc"$ = 0.924) has a pack-mean, outlet-end and weakest-gap cell core of 45.1 / 50.2 / 51.0 °C
(`model_conservatism.json`).

*Flow maldistribution:*

- battery: Monte Carlo of the 4 × 51 manifold: worst gap 0.902 (10 L/min), 0.923 (18 L/min) and 0.940 (120 L/min) × the mean flow (p5, ±0.03 mm slot tolerance), and 100 % yield at ±0.05 mm;
- inverter: the three-module manifold is not designed yet (symmetry assumed in the CFD; ≤ 3.8 kPa reserve at 10 L/min since
  D99). A 1-D network of assumed passages (D106, Bajura--Jones $1\/2$ factor fixed D107, `inverter_manifold_model.py`; inverter report, 12-04 section) gives slot flow
  max/min 2.18 and 13.8 kPa with the concept drawing's bores (7 mm riser, $k_s$ = 1.0, $k_c$ = 2.0 on $rho\/2 thin Delta V^2$; 1.59 and 10.5 kPa at low-loss 0.5/1.0), 1.31 and 4.8 kPa (5.9 kPa total, 7.9 mm die clearance on 24 mm pitch) with 12 mm riser / 6 mm fingers, and 1.15 and 3.5 kPa (+0.8 / +1.5 K worst die, 5.9 mm clearance, 25 mm O-ring boss) with 16 mm riser / 8 mm fingers.

= Separate-loop baseline (summary)
<td-separate-sum>
The brief asks for a comparison with separate loops; the full calculation is in Appendix A (@td-separate). With the same
parts and models in two AC-110 loops (drive: pump → inverter → motor → radiator; battery: pump → battery → chiller):
- where both work, the separate loops need 1.7--5.4 × less auxiliary power (3.2 × at the sizing point; only at 55 kW /
  25 °C does the integrated loop need less, 121 vs 182 W): the integrated
  loop pays a mixing penalty because the radiator outlet returns to the battery inlet;
- only the integrated loop covers 150 kW at 40 °C (separate: motor outlet 114 °C > 100 °C), and at 40 °C it runs the
  inverter 14--37 K cooler (19 K at the sizing point) and the battery more uniformly (7.6 vs 13.7 K coolant rise);
- with the P2 check valve and P1 fast-charge isolation valve counted (D107), the integrated loop has 1 fewer part (10 vs 11; 2 fewer if the separate battery loop also carries a fast-charge isolation valve) and is 4.2 kg wet (2.5 kg dry) lighter;
- the mixing penalty is the price: the M1 layout (radiator to the pump suction, @td-flowpath) removes most of it but lets
  the battery coolant rise 13.7--14.4 K at 100 kW.

== Same basis at the sizing point (brief item 5)

Sizing point, 100 kW and 40 °C, unless noted. Common parts (radiator, chiller, cells, motor, inverter; fast charge at the charger since D100) are left out of the difference.

#table(columns: 4,
  [Quantity], [Integrated (M0)], [Separate], [Basis], [Parts (pumps, valves, filters, strainers, relief, tanks)], [10 (incl. P2 check + P1 iso, D107)], [11], [`separate_model.json`], [Balance-of-loop mass / with fluid], [9.7 kg / 41.6 kg], [12.2 kg / 45.7 kg], [idem (Δ 2.5 kg dry, 4.2 kg wet)], [AC-110 inventory], [39.5 L], [41.5 L], [idem], [Envelope volume of the differing parts], [reference], [≈ +5.1 L (second filter 1.3 L, +5 m hose ≈ 2.3 L, relief + strainer ≈ 0.4 L; tanks 4.9 (5) vs 1.7 + 4.3 L)], [\[E\] from catalogue envelopes], [Cost of the differing parts (single unit, USD)], [reference], [*≈ +0.4 to +0.9 k*], [see below], [Auxiliary power (compressor + pumps)], [3118 W], [*967 W*], [loop and separate models], [$T_j$, max], [*73 °C*], [92 °C], [idem], [Motor outlet], [*80 °C*], [90 °C], [idem], [Battery coolant rise (uniformity)], [*7.6 K* (18 L/min)], [13.7 K (10 L/min)], [idem; 55 kW: 2.7 vs 4.8 K], [Inverter die-to-die spread], [4.7 K], [4.7 K], [same cooler (module CFD)], [150 kW at 40 °C], [closes], [fails (motor outlet 114 °C)], [idem],
)

*Cost of the differing parts.* The separate loop adds:

#table(columns: 3,
  [Part], [Cost], [Basis], [HYDAC LF 30 filter], [342–408], [\[W\] motion.com, 11-30], [Relief cartridge], [40–120], [\[E\]], [Strainer], [20–60], [\[E\]], [Second tank], [50–150], [\[E\]], [5 m of oil hose], [50–125], [\[E\] 10–25 USD/m], [2 L of AC-110], [20–60], [\[E\] 10–30 USD/L; price not published],
)

It saves split valve V1: 50–150 \[E\] (sold by quote only). Net: *separate ≈ 0.4–0.9 k USD more.* These are single-unit or list prices, not OEM volume prices. \[W\] = web price, \[E\] = estimate (TBD until quoted).

== Comparison with production cars

Production data are for water–glycol systems; no production car uses a dielectric fluid loop shared by battery, inverter and motor.

#table(columns: 6,
  [Vehicle], [Battery cooling], [Drive unit], [Loops / integration], [Cabin heat], [Source], [Nissan Leaf Plus 2019], [*air (passive), no active heating*], [liquid-cooled inverter (WEG)], [separate], [heat pump + PTC], [Al Haddad et al. 2025 (Argonne); Moreno 2022 (inverter)], [Chevrolet Bolt 2020], [coolant loop with chiller, PTC heating], [own coolant loop and radiator], [separate battery and drive loops (dedicated battery loop, no exchange valves)], [PTC], [Al Haddad 2025; teardown (Electrek-style, 2018)], [Tesla Model 3 2020], [glycol coolant, chiller, PTC], [glycol; motor heat can warm the battery], [*integrated*: multi-way valve (Superbottle) routes coolant among battery, motor and cabin; switches series / parallel with the radiator], [PTC], [Al Haddad 2025], [Tesla Model Y], [glycol coolant, chiller], [glycol], [integrated: Octovalve, 2 coolant pumps, chiller and liquid-cooled condenser on one manifold], [heat pump], [Munro teardown (InsideEVs, 2020)], [BMW i3], [refrigerant direct (evaporator plate under the modules)], [WEG loop, HybridPACK 2 on a Cu pin-fin baseplate], [separate (refrigerant for the battery)], [not covered by our sources], [Khalaf 2025 review; Moreno 2022 (NREL)], [*This design*], [*AC-110 immersion*, 4 × 51 gaps, chiller], [*same AC-110*: jet-fed gyroid on ceramic-free Cu; motor spray], [*one dielectric loop*, 2 pumps, 1 split valve], [(cabin PTC assumed, 3.7 kW)], [this report],
)

*What the comparison shows.*

- *Integration trend.* Tesla moved from integrated coolant routing (Model 3 Superbottle) to a single manifold with two pumps and a heat pump (Model Y Octovalve). Our loop has the same pump count (2) but one fluid for all three parts and no glycol-to-oil interfaces.
- *Inverter.* The NREL measurements put production inverters at R″ ≈ 124 (Leaf), 69 (Accord) and 50 mm²K/W (i3). Ours is 19.4 at a lower pumping power; most of the gain is the ceramic-free package (inverter report, Benchmark).
- *Battery.* The air-cooled Leaf reaches a cell-to-cell ΔT of ≈ 8 °C in extreme climates (Khalaf 2025). Liquid cold-plate packs are typically held to < 5 °C. Our immersion pack has a coolant rise of 2–9 K, and in the gaps a wall-to-coolant step of only ≈ 0.23 K at 55 kW (0.67 K at 100 kW).
- *Gear ratio check.* Final drives of 9.04 (Model 3), 8.14 (Leaf) and 7.05 (Bolt) are all below our 9.07, Model 3 closest (Motor speed section).
- *Energy.* Argonne measured the A/C penalty on the highway cycle at 7–11 % of energy at 35 °C (Bolt 7.25 %, Leaf 10 %, Model 3 10.8 %); this includes the cabin, so it is not directly comparable with our battery/drive auxiliary power. Our 55 kW / 40 °C point uses 1.35 kW of thermal auxiliary power, 2.5 % of the drive power.
- *Not comparable:* production systems also condition the cabin and use heat pumps; ours models the drive and battery thermal load only, with an assumed cabin heater for the cold start.


= Review fixes and sensitivities (D107, 2026-12-04)
<td-d107>
Pre-submission review fixes (Chair C1, C3, C4.2, C4.3, M1.3, m8; Co-chair K1, M3) and four quantitative sensitivities
(`calc/phase2/total_design/sensitivities_model.py` → `results/phase2/total_design/sensitivities_model.json`;
`separate_model.py` → `separate_model.json`). Whole Phase 2 chain rerun via `calc/phase2/run_all.sh` (every energy balance
within 0.3 %, all 6 default cases feasible).

- *Code fixes:* (1) `loop_model.py` now updates $Q_"inv"$ and $eta_"inv"$ at the converged $T_"inv,in"$ (at 100 kW / 40 °C:
  $Q_"inv"$ 851.8 → 843.8 W, $Q_"ch"$ 7.60 → 7.59 kW, $W_"aux"$ 3121 → 3117 W); (2) `p150_duration_model.py` evaluates
  $dot(C)$ at each step's actual battery flow $V + V_b$ (18--19 L/min) with $C_"pack"$ = 704.3 kJ/K (2.48 kg/cell,
  `tab:bat-cell`) and flow-dependent $f_"wc"(V_"bat")$ from the manifold Monte Carlo p5 (0.902 at 10 L/min → 0.923 at
  18 L/min): 40 °C chiller saturation moves 14.0 → *7.6 min*, 30-min $T_b$ 31.6 → *32.4 °C*, $T_j$ 108.5 → *111.3 °C*,
  pessimistic held core at 100 kW / 40 °C 51.3 → *51.0 °C*; (3) `inverter_manifold_model.py` restores the Bajura--Jones
  $1\/2$ dynamic-head factor ($k_s$ = 1.0, $k_c$ = 2.0 on $rho\/2 thin Delta V^2$, matching `batt_manifold.py`) and adds a
  24 mm pitch packaging check (inverter report, 12-04 entry).

#figure(
  table(columns: (1.2fr, 1.3fr, 1.9fr),
    [Sensitivity (review item)], [Condition], [Result (default models, 40 °C ambient unless noted)],
    [Shaft power (Chair C4.2)], [100 kW shaft ($P_"ac"$ 111.0 kW); 150 kW shaft ($P_"ac"$ 166.1 kW, $P_"bat"$ 55 kW)], [100 kW shaft *still closes at 30 °C*: $Q_"tot"$ 16.80 kW, $Q_"rad"$ 8.36 kW, $Q_"ch"$ 8.49 / 9.10 kW (*+7.1 % margin*, $W_"aux"$ 3.66 kW, $T_"m,out"$ 85.3 °C). 150 kW shaft is *0.11 kW (−1.3 %) short* at 30 °C ($Q_"ch"$ 8.38 / 8.28 kW) and closes at $T_"bat,in"$ = *30.5 °C* ($T_"m,out"$ 99.8 °C, core 33.9 °C); closes at 25 °C (+46.5 % margin).],
    [Condenser air preheat (Co-chair K1)], [Sizing point (100 kW / 40 °C), radiator air inlet $T_"amb" + Delta T_"air"$ (0, 5, 10, 14.5 K); $Q_"cond"$ 10.64 kW, $C_"air"$ 735 W/K], [0 K: $Q_"ch"$ 7.59 kW (*+14.2 %*). +5 K: 8.51 kW (*+1.8 %*, barely closes; *break-even 5.81 K*). +10 K: 9.44 kW (*−8.2 %*, short 0.78 kW, holds 32.0 °C / core 41.2 °C). +14.5 K (full series stack): 10.27 kW (*−15.7 %*, short 1.61 kW, holds 34.0 °C / core 42.7 °C). *Hard packaging requirement:* radiator must sit in a parallel or upstream air path ($Delta T_"air" <= 5.8$ K).],
    [Chiller wall viscosity & Martin validity (Co-chair M3)], [Sizing point ($"Re"$ = 11.3, $"Pr"$ = 170 vs WEG $"Re"$ = 131; $N$ = 77, $B$ = 1.0 mm)], [Default Martin $Q_"max"$ = 8.66 kW (+14.2 %). With Sieder--Tate $(mu\/mu_w)^(0.14)$ ($T_w$ 6.4 °C, factor 0.892): *8.31 kW (−4.1 %, margin +9.5 %)*. With Martin $(mu\/mu_w)^(1\/6)$ (factor 0.873): *8.24 kW (−4.9 %, margin +8.6 %)*. Flat-plate laminar Lévêque bound (no chevron gain): 6.56 kW (−24.3 %, short 13.5 %). $"Re"$ = 11.3 sits at the low end of Martin's 10--10⁴ data range.],
    [Added valves (Chair C4.3)], [P2 check (Circle Seal `-4PP`, 0.145 kg, 4.24 kPa @ 8 L/min) + P1 iso (Rheinmetall 776.65.8 NO, 0.50 kg, 1.26 kPa @ 10 L/min)], [Integrated BOM 8 → *10 parts* (vs 11 separate, Δ *1 part*, or 2 if separate also isolates its battery pump for fast charge); dry 9.05 → *9.70 kg* (Δ *2.54 kg*); wet 40.94 → *41.58 kg* (Δ *4.15 kg*).],
  ),
  caption: [12-04 review sensitivities (`results/phase2/total_design/sensitivities_model.json`, `separate_model.json`).],
) <tab-d107>

= Round-2 code-audit fixes (D109, 2026-12-04)
<td-d109>
Findings C1, M1, M2, M4 of `report/final_report/review_r2_code.md`, fixed in code; whole Phase 2 chain rerun
(`calc/phase2/run_all.sh`, exit 0, all 6 default cases feasible, heat balances closed).
#figure(
  table(columns: (1.3fr, 1.2fr, 1.2fr, 1.6fr),
    [Quantity (25 / 40 °C where two)], [Before (D107)], [After (D109)], [JSON key],
    [150 kW start cell temperature [°C]], [30.45], [32.85 / 31.78], [`p150_duration_model` `cases.*.T_cell0`, `Q_bc0` = 1.42 kW (at 25 °C see note below)],
    [40 °C chiller saturation], [455 s], [330 s], [`cases.40.chiller_sat_s`],
    [30 min: battery inlet 40 °C; $T_j$ [°C]], [32.36; 110.8 / 111.3], [32.60; 111.1 / 111.5], [`cases.*.t_end`],
    [60 s: $T_j$; motor outlet [°C]], [98.4; 93.5], [102.5 / 100.7; 96.6 / 95.2], [`cases.*.t60`],
    [Cold point: flow; head; speed; power], [6.2 L/min; 143.5 kPa; 2049 rpm; 86 W], [8.54 L/min; 174.3 kPa; 2807 rpm; 153 W (D110 isothermal chiller fix)], [`coldstart_model` `cold_point`],
    [P1 / P2 head at 100 kW / 40 °C [kPa]], [56.4 / 39.4], [57.7 / 43.6], [`loop_model` `best.peak_40.dp.total`, `.boost`],
    [Displacement at 3500 rpm: drive; cold [cm³/rev]], [3.05; 1.82], [3.06; 2.53], [`open_items_model` `pump_displacement`],
    [Pessimistic 150 kW P1 speed [rpm]], [3512], [3519 (over 3500)], [`model_conservatism` `pessimistic.p150_*.P1_rpm`],
  ),
  caption: [D109 changes. At 25 °C the printed $Q_"bc" (0)$ in `hist[0]` is after the first re-optimisation (18 L/min, 2.28 kW), while the start state itself is asserted at the 55 kW flow (10 L/min).],
) <tab-d109>
The M0 / S / P / M1 comparison includes the isolation valve in every layout and the check valve in M1; no verdict changes.
The separate-loop baseline's own pressure sums are unchanged.

= Pump refit to the data-sheet flow chart (D111, 2026-12-04)
<td-d111>
*Change.* The data sheet (p. 1) prints a chart "Flow vs deltaP, Shell Spirax S6 95 [°C]" with curves at 1000--3500 rpm;
the earlier model used only the 10 L/min / 2 bar specification point with an assumed speed and $eta_v$. The chart is now
digitised (`calc/phase2/component_remodel/digitise_concentric200.py`, 138 points, 0.6--5.0 bar) and `concentric200()` fits
*$D$ = 3.55 cm³/rev* (was 3.17), *$K_s$ = 7.21 · 10⁻¹³ m³*: RMSE 0.10 L/min, max 0.24 L/min, $R^2$ 0.999. ASSUMED: chart-oil
viscosity, ATF class 35 / 7.0 cSt at 40 / 100 °C → 7.7 cSt at 95 °C, 800 kg/m³ (grade not given, B24). Slip exponent 0.66 and
torque law (Schumacher 2024) unchanged. The chart gives 11.0 L/min at 3500 rpm / 2 bar (specification point: 10 L/min, speed
not stated).

#figure(
  table(columns: (2fr, 1.2fr, 1.2fr),
    [Quantity], [Before (D110)], [D111],
    [P1, all drive cases: speed; power], [3313--3379 rpm; 33--38 W], [2883--2909 rpm; 31--35 W],
    [P2: speed; power], [≤ 2693 rpm; ≤ 26 W], [≤ 2323 rpm; ≤ 24 W],
    [Sizing point P1 / P2], [3373 / 2689 rpm; 37.3 / 25.2 W], [2906 / 2321 rpm; 34.5 / 23.4 W],
    [55 kW / 25 °C: $x$; $V_b$; $V_"bat"$; aux], [0.80; 0; 10 L/min; 123 W], [0.75; 0.5; 10.5 L/min; 121 W],
    [Aux, other cases (55/40, 100/25, 100/40, 150/25, 150/40)], [1354, 849, 3118, 975, 3323 W], [1349, 845, 3113, 971, 3318 W],
    [Separate loops aux (same order, 55/25 first)], [186, 341, 512, 967, 182, 340 W], [182, 338, 508, 963, 178, 336 W],
    [Displacement needed at 3500 rpm: drive; cold], [3.06; 2.52 cm³/rev], [2.93; 2.47 cm³/rev (fitted 3.55)],
    [Cold point −20 °C: P1 speed; power], [2807 rpm; 153 W], [2453 rpm; 136 W],
    [Pessimistic P1 speed, highest], [3610 rpm (over 3500)], [3000 rpm (under 3500)],
  ),
  caption: [D111 changes (`loop_model.json`, `separate_model.json`, `open_items_model.json`, `coldstart_model.json`, `model_conservatism.json`).],
)

*Effect.* P1 keeps about 17 % speed margin on the default models; the pessimistic set no longer exceeds the limit. B19 is
resolved by the chart. Open: chart-oil grade/viscosity (B24; a factor of 2 changes slip ×1.6, about 50 rpm), slip and motor
current in AC-110 never measured.

*Speed floor (final review, 2026-12-04).* The D111 optimum at 55 kW / 25 °C ($x$ 0.75, $V_b$ 0.5 L/min) ran P2 at 182 rpm,
below the data-sheet range of 250--3500 rpm. `PDPump.n_min` = 250 rpm and `loop_model.py` now enforces the range for P1
and a running P2 (constraint `pump_speed`). Only this case moved: $x$ 0.80, P2 off, $V_"bat"$ 10 L/min, $W_"aux"$ 121.2 W,
$T_j$ 50.3 °C, motor oil 36.1 → 54.6 °C, $Q_"rad"$ 5.45 kW, $Q_"ch"$ 0.73 of 2.07 kW, $T_"evap"$ 23.6 °C, compressor 91 W,
battery rise 4.81 K. Flow paths (M0 / P / M1, 55/25): 121 / 270 / 107 W; M1 at 55/40 463 W. These replace the matching
values of the D111 table and of the sections above and below.

= Review 1220, stage 6b: warm-up battery heat, enclosure pressure (12-20)

*Warm-up with the voltage-consistent battery heat (F08).* The warm-up uses the Stage 1 heat law (× Arrhenius), the larger
of the two battery models; that is conservative for cooling but optimistic for warm-up. `coldstart_model.py` now also runs
the default case with the heat $I (V_"ocv" - V_"term")$ of the same pack (Stage 2 voltage model; new key
`warmup_volt_heat`, existing keys unchanged): battery heat at −20 °C 8.04 kW instead of 12.24 kW, warm-up to 15 °C
52.0 min instead of 41.8 min (+24 %). The 41.8 min therefore is not a lower bound on the heat side; the honest band is
about 42–52 min before the ambient-loss and metal-mass corrections (which lengthen it further). No design change.

*Battery enclosure pressure (F17).* Flow order (§3): tank → F1 → P1 → F2 → inverter → split → merge → battery → tank
(vented, ≈ 0 kPa gauge). The pack therefore sees only its own drop plus the return line; the loop model places the whole
6 m of piping in that leg (§6), so the pack-inlet gauge pressure below is an upper bound (from `loop_model.json`,
`best.*.dp` battery + piping; `coldstart_model.json`, `cold_point.dp`):
- drive, default models: 8.4–24.8 kPa (sizing point 100 kW / 40 °C: 0.77 + 23.0 = 23.8 kPa);
- −20 °C start at the relief-limited 8.54 L/min: 3.09 + 70.7 = 73.8 kPa (P1 outlet at the 170 kPa relief); a relief
  event returns P1 flow to the tank upstream of the pack, so it does not raise the pack pressure;
- fast charge: the charger pumps 120 L/min through the pack (internal drop about 25 kPa); the inlet pressure is set by
  the charger and its return, not by our loop.
No source gives an allowable gauge pressure for the immersion enclosure; none is set. *Open item:* enclosure design pressure ≥ 74 kPa at −20 °C (or a cold-start P1
speed limit), and the charger's inlet-pressure limit.

= Open items
<td-open>
Status after the 12-03 reruns (D98--D100, D103 motor refit; `calc/phase2/total_design/open_items_model.py`, `calc/phase2/total_design/p150_duration_model.py`, `calc/phase2/total_design/coldstart_model.py`,
`calc/phase2/total_design/separate_model.py`).

#figure(
  table(columns: (1.1fr, 0.6fr, 2.2fr),
    [Item], [Status], [Result / what is still needed],
    [Separate-loop baseline], [*done*], [@td-separate: separate loops 1.7--5.4 × less aux power where they work, fail 150 kW at 40 °C; integrated −1 part (10 vs 11 incl. P2 check + P1 iso, D107), −4.2 kg wet (−2.5 kg dry). Radiator return point answered by the flow-path comparison (@td-flowpath: M1).],
    [150 kW duration], [*done*], [@td-p150: at 10 L/min + boost no hard limit is crossed in 30 min, but motor outlet peaks at 100.00 °C and at 40 °C the chiller saturates after *5.5 min* (battery inlet 32.6 °C, $T_j$ 111.5 °C at 30 min, D109); the motor's 60 s rating is the other limit. Needs a motor thermal model for longer.],
    [Cold-start warm-up], [*done*], [@td-cold: 44.2 min with temperature-dependent heat ($C_"pack"$ 704.3 kJ/K, D107). D95: 55 kW exceeds the cell cut-off at −20 °C; derated start, full power after 2.6--15.5 min, warm-up 40--45 min. Blade cold power map and cut-off (C5).],
    [Fast-charge heat 33 vs 71 kW], [partly], [@td-fc: 33--37 kW across three heat laws. Needs charge-direction data (Batemo Insights or a 4.8 C bench test) before the charger-side duty is specified.],
    [Fast charge at the charger (D100)], [open], [charger-side AC-110 quality limits and the coupling interface (B15); the charger must return the volume it takes (the 5 L tank holds 1 L reserve). Tank resized to 5 L (D102).],
    [Main pump variant], [*done* (D111)], [@td-d111: chart fit 3.55 cm³/rev against 2.93 needed, ≤ 2909 rpm; chart-oil grade and AC-110 slip open (B24).],
    [Chiller gap / Δp], [*done* (D98)], [@td-gap: 1.0 mm gap, 77 plates, 6.4 kPa adopted; Valeo confirmation of the AC-110 rating (B16) still needed.],
    [HVH250-090 map at 650--700 V], [open], [no public loss map (web searches 12-01, 12-03) → request to BorgWarner / Cascadia (C6); removes the 150 kW extrapolation and the 1.344 factor (after the D103 refit the Remy map is ≈ 1.8 × the BW map; a better fit cannot close that gap). The 700 V power envelope (≈ 180 kW peak, ≈ 138 kW continuous) is confirmed by the Remy HVH250 Application Manual 2011: 150 kW is a peak point.],
    [Charger heat exchanger], [open], [the ≥ 61 kW peak covers 58.9 kW at 120 L/min (20-corrector CFD); ≈ 63 kW estimated at 160 L/min. To be tested empirically (bench test with AC-110, user 12-04).],
    [Fast-charge DC path (662 A)], [open], [@td-batt (HV wiring): inlet → pack cable needs ≈ 2 × 95--120 mm² per pole or a liquid-cooled inlet and cable; DC inlet, contactors and fuse need a 662 A, 10 min rating.],
    [Pipe routing], [estimate], [@td-pipes: 9.2 m, 11.9 kPa main path (placeholder 23.4 kPa). Needs the vehicle layout (CAD).],
    [Battery enclosure pressure (stage 6b F17)], [open], [pack-inlet gauge ≤ 24.8 kPa in drive, 73.8 kPa at the −20 °C start (upper bounds, all piping downstream); no allowable set: enclosure design pressure, or a cold-start P1 speed limit, and the charger inlet-pressure limit.],
    [EPR on the cabin evaporator at 0 °C], [open], [refrigerant-side detail (cooling notes §8).],
    [Radiator rating in AC-110], [open], [the D92 model is a lower bound from the catalogue family (oil-side regime unknown: ×1.06--2.4); a HYDAC calculation run in a 4--5 cSt oil (B22, C2) would fix it.],
    [Chiller class], [question], [with the D92 radiator and the 1.0 mm pack the 12 kW class has 14 % margin at the sizing point (D103); the pessimistic set still leaves 100 kW / 40 °C 2.5 kW short of 30 °C, so a smaller class is not proposed.],
    [Motor loss fit (D103)], [limitation], [fitted on the loss (unbiased where the loop runs); remaining scatter 0.5--0.7 kW rms against a digitising floor of 0.2--0.4 kW is the 6-term form (an 11-term basis gains < 0.2 kW; a map lookup is tighter in-map but cannot reach 150 kW). Low-power efficiency is fitted worse (up to 18 %-pt at a few hundred watts of loss). Only the 650--700 V map (C6) improves it.],
    [150 kW steady state, pessimistic], [limitation], [no steady state at 25 or 40 °C with every model pessimistic (motor outlet limit at a 33 °C battery inlet, 25 °C). 150 kW is designed as a time-limited event; beyond the motor's 60 s rating it needs a motor thermal model.],
  ),
  caption: [Open items.],
) <tab-open>

#pagebreak()
#counter(heading).update(0)
#set heading(numbering: "A.1")

= Separate-loop baseline (integrated vs separate)
<td-separate>
`calc/phase2/total_design/separate_model.py` (prototype record: `calc/phase1/total_design_deprecated/separate_baseline.py`, D54). The same parts in two AC-110 loops, same
component models: *drive loop* pump → inverter → motor spray → radiator (10 L/min; the DOE caps of inverter and motor and
the spray ring's 13.8 kPa point fix it; inverter inlet = radiator outlet, closed form
$T_"inv,in" = T_"amb" + Q e \/ (C (1 - e))$, $e = exp(-U A \/ C)$); *battery loop* pump → battery → chiller (12 kW class,
capacity check and COP as the integrated loop), 10 L/min. The separate design's spray ring has the smallest hole count
that meets 13.8 kPa in every case: *43* × 1.2 mm against 42 in the integrated loop (D106; 42 holes would give 13.87 kPa
at 55 kW / 25 °C).

== P&ID of the separate loops (brief item 1)

#figure(image("td_separate.png", width: 100%),
  caption: [ Separate-loop baseline at 100 kW, 40 °C (`separate_model.json`).],
) <fig-a1>

- *Drive loop:* tank 1 + strainer F1 → pump → filter F2 → inverter → motor spray → V3 → radiator → tank 1, with relief V4.
- *Battery loop:* tank 2 + F1 → pump → F2 → battery → chiller → tank 2, with its own relief V4.
- *Refrigerant loop (R-1234yf):* compressor → condenser → EXV → chiller, kept separate from AC-110 as the brief requires.
- *Sensors (D112 rule, each with one control task):* one pressure–temperature sensor at each pump outlet (drive: inverter inlet; battery: battery inlet, own 170 kPa relief); temperature at the motor outlet; a level switch and an F2 clogging indicator per loop (7; integrated 5).

The integrated P&ID is in the Architecture section (`fig27_td_loop_pid.png`).


#figure(
  table(columns: (1fr, 1.3fr, 1.6fr, 0.8fr, 0.8fr),
    [Case], [Integrated: aux [W], $T_j$ [°C]], [Separate: aux [W], $T_j$, inverter in / motor out [°C]], [Integrated], [Separate],
    [55 kW, 25 °C], [121, 50], [182, 46, 31 / 47], [#ok], [#ok],
    [55 kW, 40 °C], [1349, 48], [338, 62, 46 / 62], [#ok], [#ok],
    [100 kW, 25 °C], [845, 75], [508, 75, 39 / 75], [#ok], [#ok],
    [100 kW, 40 °C], [3113, 73], [963, 92, 54 / 90], [#ok], [#ok],
    [150 kW, 25 °C], [971, 100], [178, 117, 46 / 99], [#ok], [#ok],
    [150 kW, 40 °C], [3318, 100], [337, 136, 62 / *114*], [#ok], [*fails* (motor out)],
  ),
  caption: [Integrated vs separate on the same models (`results/phase2/total_design/separate_model.json`). Aux = compressor + pumps (the radiator fan is the same in both).],
) <tab-separate>

#figure(
  table(columns: (1fr, 1fr, 1fr),
    [Difference basis], [Integrated], [Separate],
    [Parts (pumps, valves, filters, strainers, relief, tanks)], [10 (2 pumps, V1, V3, V4, P2 check, P1 iso, F1, F2, 1 tank 4.9 L; D107)], [11 (2 pumps, V3, 2 × V4, 2 × F1, 2 × F2, 2 tanks)],
    [Balance-of-loop mass], [9.7 kg], [12.2 kg],
    [AC-110 inventory], [39.5 L (31.9 kg)], [41.5 L (33.5 kg)],
    [Total difference basis], [*41.6 kg*], [*45.7 kg*],
    [Price difference (known prices)], [adds split valve V1, P2 check, P1 iso (quote only)], [adds one HYDAC LF 30 filter (\$342--408), relief, strainer, tank],
  ),
  caption: [Parts and mass (common parts: radiator, chiller, fast-charge set, not in the difference). If the separate battery loop also carries a fast-charge isolation valve, the delta is 2 parts and 4.7 kg wet.],
) <tab-sep-mass>

*What the comparison says.*
+ *Where both work, the separate loops need 1.7--5.4 × less auxiliary power* (3.2 × at the 100 kW / 40 °C sizing point),
  except at 55 kW / 25 °C, where the integrated loop needs 61 W less (121 vs 182 W).
  The integrated loop pays a mixing penalty: the radiator outlet (49 °C at the sizing point) returns into the battery
  inlet, so the chiller must over-cool its stream to 14.9 °C ($T_"evap"$ 5.1 °C, COP 2.5). In the separate drive loop the
  radiator outlet goes back to the inverter (54 °C, inside the 65 °C limit) and never meets the battery; the battery
  chiller then runs at $T_"evap"$ ≈ 25 °C.
+ *Only the integrated loop covers 150 kW at 40 °C.* One 10 L/min drive loop through a single radiator holds
  them at 25 °C (motor outlet 99 °C) but not at 40 °C (114 °C > 100 °C); the integrated loop adds the chiller to the drive
  heat path and the boost flow.
+ *At 40 °C the integrated loop runs the inverter 14--37 K cooler* (19 K at the sizing point); at 25 °C between 4 K
  warmer and 17 K cooler (150 kW). With the P2 check and P1 isolation valves counted (D107), it saves 1 part and 4.2 kg wet (2.5 kg dry).
+ *Design question this raises:* an integrated layout that returns the radiator outlet to the pump suction instead of the
  battery inlet (M1) removes most of the mixing penalty; it is computed in @td-flowpath (fails the 10 K battery-rise limit at
  100 kW).

#pagebreak()
= Flow-path alternatives: series, parallel, mixed (brief item 3)
<td-flowpath>

Four layouts, all on the same parts and models, the same constraints and the same objective (least auxiliary power). The battery inlet is held at 30 °C in every layout.

#table(columns: 2,
  [Label], [Flow path], [*M0* (current, mixed)], [P1 → inverter → split: x to motor (+ boost P2) → radiator; 1 − x to chiller; both → battery → P1], [*S* (series)], [P1 → chiller → battery → inverter → motor → radiator → P1; one flow (10 L/min)], [*P* (parallel)], [P1 → chiller → battery ∥ inverter ∥ motor (all fed at 30 °C) → radiator → P1], [*M1* (mixed, radiator to the suction)], [as M0, but the radiator outlet returns to the pump suction, not the battery inlet; the battery sees only chiller oil],
)

Calculation: `calc/phase2/total_design/flowpath_model.py` → `flowpath_model.json` (15 K run: `DT_BAT_MAX=15`, `flowpath_model_dT15.json`). *Constraint for all layouts:* battery coolant rise ≤ 10 K (outlet ≤ 40 °C). It is ASSUMED, as a uniformity criterion: the brief gives none, and M0 reaches 8.8 K. A 15 K run shows the sensitivity.

#table(columns: 5,
  [Case], [M0 (current)], [S (series)], [P (parallel)], [M1 (radiator to suction)], [55 kW, 25 °C], [121 W ✓], [fails: spray 13.9 kPa], [270 W† (24 L/min, 149 kPa)], [*107 W* ✓], [55 kW, 40 °C], [1349 W ✓], [fails: spray 13.9 kPa], [1918 W†], [*463 W* ✓], [100 kW, 25 °C], [*845 W* ✓], [fails: battery rise 13.7 K], [over relief (242 kPa at 33 L/min)], [fails: battery rise], [*100 kW, 40 °C*], [*3113 W* ✓], [fails: battery rise 13.7 K], [over relief (243 kPa)], [fails: battery rise], [150 kW, 25 °C], [971 W ✓], [449 W ✓], [1207 W†], [*287 W* ✓ ($T_j$ 112 °C)], [150 kW, 40 °C], [3318 W ✓], [1868 W ✓], [4321 W†], [*1137 W* ✓ ($T_j$ 120 °C)],
)

† Within the relief pressure, but the selected pump would need ≈ 7000 rpm for 24 L/min (3500 rpm limit; `pump_speed_ok` false): not feasible with the selected pump.
Auxiliary power = compressor + pumps. With the 15 K limit, S closes at 100 kW (1619 W at 40 °C, 13.7 K rise) and so does M1 (1469 W at 40 °C, 14.4 K rise).

*Reading.*

- *Series* fails on the battery: at one 10 L/min flow, a 4.05 kW battery heats the coolant 13.7 K. The motor spray at 10 L/min of cool oil is marginal (13.9 vs 13.8 kPa). Where it closes (150 kW), it uses about half the auxiliary power of M0.
- *Parallel* is thermally the best ($T_j$ 65 °C at 100 kW; every part fed at 30 °C). But all 24--33 L/min pass through the chiller, radiator and filter. With the 1.0 mm chiller (D98) it comes within the relief at 55 and 150 kW (144--149 kPa at 24 L/min, but ≈ 7000 rpm), at 1.2--2.2 × the auxiliary power of M0; at 100 kW the 33 L/min needs 242 kPa, over the 170 kPa relief. It would need a second pump. Not feasible across all cases with the selected parts.
- *Mixed M0 (current)* is the only layout that closes in every case at a ≤ 10 K battery rise. It pays for that with the mixing penalty: radiator outlet oil (49 °C at the sizing point) returns into the battery inlet and must be over-cooled by the chiller.
- *Mixed M1* removes the mixing penalty: 1.1–3.4 × less auxiliary power where it closes (2.9 × at 55 kW / 40 °C). Its battery flow can never exceed the inverter's 10 L/min, so at 100 kW the battery coolant rises 13.7–14.4 K. It needs either a looser uniformity limit or a battery feed from the boost pump. It also runs the inverter hotter ($T_j$ up to 120 °C at 150 kW, 40 °C), still below the 150 °C target.
- *Decision:* keep M0 as the design (it is the only layout meeting every limit). M1 is the candidate if a ≈ 14 K battery coolant rise is acceptable; that would halve the auxiliary power at the sizing point.

#pagebreak()
= How the design got here
<td-history>
The loop was rebuilt in steps; each step is a decision in `steps.md`. The intermediate runs explain why the layout differs
from the prototype.

#figure(
  table(columns: (0.55fr, 1.7fr, 2fr),
    [Step], [What changed], [Result],
    [D77], [Component models fitted to the parts' public data (motor maps, Infineon data, Batemo runs, chiller class, pump spec points)], [motor heat ≈ 1.6--1.9 × the assumed $eta$ 0.95; inverter heat halves; battery heat +12 % at 100 kW],
    [D78], [Motor default conservative: BW map loss × 1.32 (geometric midpoint of the Remy and BW maps, in-map ratio 1.75); folder `total_design` → `component_remodel` (→ `total_design_deprecated` 12-01), new `total_design`], [100 kW / 6000 rpm: 7.87 kW],
    [D79], [Motor speed from eGearDrive 9.07 + 0.355 m tyre; $f_"sw"$ 10 kHz; chiller 11 kW class; first run of `calc/phase2/total_design/loop_model.py`], [closes at 55 kW only; 100 kW chiller short 0.3--2.2 kW; 150 kW no feasible split],
    [D80], [DOE check: flow limit per component (inverter *and* motor). Motor-branch boost pump; spray ring 42 holes], [25 °C closes at 100/150 kW and turbo; 40 °C short 0.2--1.6 kW],
    [D81], [Chiller 12 kW class; minimum evaporating temperature 0 °C; motor flow ≥ 8 L/min], [everything closes except 150 kW steady (−0.49 kW) and long turbo (−1.44 kW) at 40 °C],
    [D82], [Calculation written up; $T_j$ evaluated at the loop's own inverter inlet], [$T_j$ 73 / 100 / 87 °C at 100 / 150 kW / turbo],
    [D84], [Separate-loop baseline, turbo duration, cold-start warm-up and the computable open items rerun on the models (@td-separate, @td-open)], [separate loops: 3--4 × less auxiliary power at 55--100 kW but fail 150 kW and turbo; 1 mm chiller gap proposed],
    [D92], [Radiator basis corrected: the D52 catalogue point at 10 L/min had been read from the OK-ELD 4 curve; OK-ELD 4.5 family fit, lower bound in AC-110 ($U A$ +28 % at 10 L/min); everything rerun], [every case closes, also 150 kW and long turbo at 40 °C; chiller margin at the sizing point 3 → 16 %],
    [D93], [Family checks adopted: gerotor slip ∝ μ#super[−0.66] and Wilson torque (Schumacher 2024 pump) instead of laminar slip and $eta_"hmd"$ 0.60; HI 9.6.7 viscosity correction on the eP80; AC-110 Walther through the 0 °C datapoint below 40 °C], [main pump inside 3500 rpm in every drive case; pump power about 2 × (still ≤ 2 % of the compressor at 40 °C); eP80 953 W at the fast-charge point],
    [D95], [Public-source check of the open requests (web research, 11 sources added); compressor COP checked against Song 2023 (pessimistic COP × 0.8); cold start checked against the cell cut-off with Yi 2018's resistance rise], [no design change; 55 kW not available at −20 °C ([O24]): derated start, full power after 3--15 min (@td-cold); 40 °C aux power +0.1--1.2 kW in the pessimistic set],
    [D96], [Pessimistic set: AC-110 viscosity × 1.12 ([O26], the Kemerli 70 °C ratio)], [held battery inlet +0.5 K at 100 kW / 40 °C (37.0 °C), 150 kW / 25 °C (32.0 °C) and turbo / 25 °C (30.5 °C, 0.17 kW short); everything else unchanged],
    [D97], [Inverter $T_j$ ≤ 150 °C added to the loop constraints], [no selected point changes (max 100.2 °C)],
    [D98], [Chiller 1.0 mm gap, 77 plates, same capacity (DOE 1 mm rule; @td-gap)], [main pump head 84.5 → 56.5 kPa at the sizing point; aux power 0--2 % lower],
    [D99], [20 L/min turbo dropped; 150 kW only as p150 at 10 L/min + boost (@td-p150)], [no cooling limit in 30 min at 10 L/min; base pump variant enough],
    [D100], [Fast charge only through the charger (Track 2); on-board HX (Track 1) dropped (@td-fc)], [−18.6 kg on board, about 1 % driving energy],
    [D101], [`jetc` inverter cooler kept after the turbo was dropped (user)], [no change; $T_j$ 100 °C at 150 kW],
    [D103], [Motor loss fitted on the loss instead of $1\/eta - 1$ (unbiased at ≥ 5000 rpm, ≥ 40 kW); default × 1.344], [motor heat +0.71 kW at 100 kW, chiller margin 17 → 14 %; pessimistic 150 kW no longer steady at 25 °C],
    [D102], [Tank 6 → 5 L: 9.4 % expansion of 41.4 L on board (incl. 2.9 L fast-charge stubs) + 1 L minimum level], [−0.2 kg; integrated 4.8 kg lighter than separate loops],
    [D106], [Examiner reruns: separate-loop spray ring 43 holes; cell core stored after failures and in the pessimistic set; inverter manifold 1-D network], [separate feasible at 55 kW / 25 °C (186 vs 123 W); chiller or P2 loss needs derating (58--93 kW); concept manifold passages too small],
    [D109], [Round-2 code-audit fixes: 150 kW start state, cold hydraulic point on the current loop, P2 check + P1 isolation valve Δp, battery benchmark 55 kW row (@td-d109)], [40 °C chiller saturation 5.5 min; cold point 8.6 L/min relief-limited; P1 57.7 / P2 43.6 kPa at the sizing point],
    [D107], [Chair / Co-chair review fixes (`loop_model` $Q_"inv"$, `p150_duration` $V+V_b$ & $C_"pack"$ & $f_"wc"(V)$, `inverter_manifold` $1\/2$ factor + packaging) and 4 sensitivities (@td-d107)], [p150 40 °C chiller saturation 14 → 7.6 min ($T_b$ 32.4 °C, $T_j$ 111.3 °C); 100 kW shaft still closes (+7.1 %); condenser preheat breaks 30 °C above 5.8 K; chiller $(mu\/mu_w)^(0.14)$ −4.1 % (+9.5 % margin); P2 check + P1 iso → Δ 1 part, 4.2 kg wet],
  ),
  caption: [Design steps (12-01 to 12-04).],
) <tab-steps>

== The old Phase 2 design on the models
<td-old-on-models>
The prototype design (no boost, 25-hole spray ring, no motor flow minimum) was run on the same component models
(`loop_model.old_design_on_models()`). A = the prototype record (fixed values, `results/phase1/total_design_deprecated/phase2_loop.json`); B = design A on
the models with its own 9 kW-class chiller at $T_"evap"$ ≥ 5 °C; B2 = design A with the D81 chiller; C = this design.

#figure(
  table(columns: (1fr, 1.1fr, 1.3fr, 1.2fr, 1.3fr),
    [Case], [A: old values], [B: old design, models], [B2: + 12 kW / 0 °C chiller], [C: this design],
    [55 kW, 25 / 40 °C], [closes / closes], [closes / closes (motor 2.3 L/min, outlet 99 °C)], [closes / closes], [closes / closes (motor 8 L/min, 51--55 °C)],
    [100 kW, 25 °C], [closes], [closes], [closes], [closes],
    [100 kW, 40 °C], [closes], [#short(1.42)], [#short(0.18)], [closes],
    [150 kW, 25 / 40 °C], [closes / outlet floor relaxed], [*no feasible split*], [*no feasible split*], [closes / closes],
  ),
  caption: [The same loop with only the component values changed (component models as of D92). The 20 L/min turbo rows were removed with D99; on the models the old design B/B2 had no feasible split there either.],
) <tab-old-on-models>

*Major problems the old design shows on the models:*
+ *Motor heat* rises from 5.0 to 9.3 kW at 100 kW (13.4 kW at 150 kW). The motor branch then needs ≥ 58 % of the 10 L/min
  to stay ≤ 100 °C; at 150 kW even the 25-hole spray ring's 13.8 kPa limit (≈ 5.9 L/min) is not enough.
+ *The chiller is starved:* what the motor takes, the chiller loses (4.2 L/min left at 100 kW). A larger chiller alone (B2)
  cannot fix 40 °C, because its capacity is flow-limited.
+ *The inverter improves:* 0.85 vs 2.04 kW and $T_j$ 80 vs 130 °C at 100 kW. It was never the bottleneck.
+ Only a second flow source for the motor decouples the branches. Levers that were considered at D79: more flow outside the
  inverter (chosen: boost), a higher motor outlet limit, a larger chiller or a second radiator, the motor's own rated flow
  ([O20]), and the case speeds. A pump that only recirculates oil around the motor would not help: same net flow, same bulk
  outlet temperature.

= Review 1220, group G4: reliability and fail-safe changes (12-20, D122)

Design additions (no model rerun; results unchanged):
- *Pressure switch PS* at the chiller AC-110 outlet detects refrigerant ingress (chiller plate crack). Armed while the
  compressor runs; provisional set point 100 kPa gauge (engineering estimate, below the 170 kPa V4 relief); response:
  compressor off, derate to the chiller-lost fallback, warning. One more part (not yet in the separate-loop part count,
  mass or cost; handed to the separate-loop group).
- *Fail-safe actions defined:* low level → warn, derate, stop pumps (set point open); F2 clog or high P1 speed for 10 L/min
  → derate (PT sits upstream of F2); BMS cell-vent flag → ECU opens the HV contactors (proposal).
- *Open items added:* P2-path filtration (F2 is in the P1 line), P1 isolation valve stuck open in charge, P1-loss numbers
  (not computed), single failures on the separate baseline (not computed), motor sump / scavenge return (E5).
- *Model simplification stated (Q4):* the loop model puts spray ring, V3 and radiator in one pressurised series path;
  a real motor drains to an unpressurised sump and needs a scavenge return. Effect not quantified.
- Table of failures: derated powers rounded down (70 → 69 kW P2 lost at 40 °C, 95 → 94 kW fan lost at 40 °C).
- New appendix I (DFMEA, AIAG-VDA S/O/D + AP) in `report/final_report/sections/I_dfmea.tex`.

= Review 1220, group G3: separate-loop baseline matched (12-20, D124)

User decision Q3 option 1 (12-20): the same limits for both designs, and the difference priced. Script
`calc/phase2/total_design/separate_model.py` (rerun; `--pessimistic` writes `separate_model_pessimistic.json`).

*Motor limits (tab:basis).* The Remy 2010 sheet prints a maximum coolant inlet of 90 °C (Dexron VI); the 2011 manual rates
peak and continuous output at 100 °C inlet oil (10 L/min), class H insulation (180 °C) and demagnetisation at 180 °C. All are
for Dexron VI, not AC-110. Hard limit for both designs: 90 °C motor inlet (the DOE 85 °C cap is tighter and stays); the
100 °C oil outlet stays our common design target ([S12]).

*Changes to the baseline model:*
- *Cell core (R2c-01).* The battery loop is now held to the 52 °C weakest-gap core (law of `p150_duration_model.cell_core`).
  Smallest flow: 10.6 L/min at 100 kW (core 51.9 °C, rise 17.9 K, pump 28.4 W at 3027 rpm); 10 L/min stays at 55 and 150 kW
  (7.3 K, 38.9 °C). Separate auxiliary power at 100 kW: 1398 → 1407 W (40 °C), 763 → 772 W (25 °C). Ratio range
  1.5–4.3 → 1.4–4.3 (1111/772 = 1.44); 2.6 at the sizing point unchanged.
- *Matched drive radiator (D1).* HYDAC family fit (`component_models.fit_radiator_ua`): UA at 10 L/min 384 (OK-ELD 4.5),
  435 (5), 679 W/K (6). Only size 6 closes 150 kW / 40 °C: motor outlet 99.3 °C, inlet 51.9 °C, $T_j$ 116.9 °C,
  compressor + pumps 501 W. Price of matching: fan 0.60 against 0.30 kW (+0.30 kW at every point), 36.6 against 22.0 kg
  (+14.6 kg), envelope 532 × 233 × 950 against 454 × 227 × 602 mm (+55.7 L), price about USD 3,560 against 2,140
  (mass-scaled estimate, +USD 1,420). Size 5/6 curves start at 30 L/min, so the UA at 10 L/min is the family-law extrapolation.
  At the sizing point the matched baseline needs 1408 + 600 W (fan) against 3699 + 300 W integrated (ratio 2.0 with fans).
- *Part count (D2, R9-06; G4 handover).* The open P2 over-pressure part is counted as an allowance (V4 unit, 0.2 kg,
  USD 40–120 estimate): hydraulic parts 11 against 11 (12 against 11 if the separate battery loop also isolates its pump
  for fast charge). G4's PS is in both (integrated at the chiller outlet, separate in the battery loop): sensors 6 against 8,
  parts with sensors and controller 18 against 20. Dry / wet delta 2.5 / 4.2 → 2.3 / 4.0 kg.
- *Envelope (D2).* The +5.1 L gross now has the integrated-only valves deducted (V1 and P1 iso 0.3 L each, P2 check
  0.05 L, P2 relief 0.2 L, assumed; no dimensions published): +4.2 L net.
- *Cost.* Saving USD 522–923 minus V1 (50–150) minus the P2 relief (40–120): USD 250–830 (was 370–870), before the
  radiator; with the matched radiator the separate design costs about USD 1,670–2,250 more.

*D86 check (pessimistic set, `separate_model_pessimistic.json`).* 150 kW / 40 °C is a steady state for neither design
(integrated 5.64 kW short; separate OK-ELD 6 motor outlet 129 °C, $T_j$ 165 °C). At the sizing point the OK-ELD 4.5 baseline
breaks the motor outlet (112.2 °C) and the OK-ELD 6 baseline holds it (96.7 °C); with Concentric 200 neither separate
battery loop reaches the 52 °C core (pump speed limit at 12.2 L/min, 52.5 °C), as the integrated loop does not either
(56.2 °C at the held inlet, G1).

*What changes elsewhere.* Reason two for keeping M0 is restated as the price of matching (a larger, heavier radiator with
twice the fan power), not a failure of the baseline. Abstract and conclusion (G5) carry the ratio 1.4–4.3, the part
count, the mass and cost deltas. Separate-loop schematic redrawn in the fig27 style (controller, signals, L, ΔP, PS, fan,
V3 bypass).

= Final red team: pessimistic separate drive loop at the pessimistic $P_"ac"$ (12-20)

`separate_model.drive()` sized the inverter at the nominal case power (`CASES[case]`) while the heat loads used
`loop_model.case_of()`, which with the pessimistic motor raises $P_"ac"$ (103.85 kW at 100 kW, 156.80 kW at 150 kW).
Now both use `case_of()` (found by the blind agy red team, F06). Default runs are unchanged (`case_of` returns the
nominal case there); only `separate_model_pessimistic.json` moves: OK-ELD 6 at 150 kW / 40 °C motor outlet 128 → 129 °C,
$T_j$ 154 → 165 °C; sizing point OK-ELD 6 96.4 → 96.7 °C, OK-ELD 4.5 111.8 → 112.2 °C. No verdict changes (size 6 still
holds the sizing-point motor outlet; neither design has a steady state at 150 kW pessimistic). Appendix A.4 updated.
