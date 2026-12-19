// Cooling working notes -- the single working file of report/phase1/cooling/ (user rule 11-20: one Typst file per part folder).
// Build: .venv/bin/python tools/build_notes.py report/phase1/cooling/cooling_notes.typ  (-> cooling_notes.pdf)
#set document(title: "Cooling working notes")
#set page(paper: "a4", margin: (x: 1.6cm, y: 1.8cm), numbering: "1 / 1",
  header: context { if counter(page).get().first() > 1 [#text(size: 7.5pt, fill: gray)[Cooling working notes -- cooling_notes]] })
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
#align(center)[#text(size: 17pt, weight: "bold")[Cooling: heat rejection (radiator, chiller) -- working notes] \
  #text(size: 9pt, fill: gray)[`report/phase1/cooling/cooling_notes.typ`, built with `tools/build_notes.py`. Last change 2026-12-04 (fast-charge core temperatures and charger duty updated to the 20-corrector CFD; charger supply ≤ 30 °C requirement). Previous: 2026-12-03 (D103 motor refit: chiller duties rerun, @cooling-d103; chiller 1.0 mm gap adopted, D98; fast charge at the charger only, Track 1 dropped, D100; 20 L/min turbo dropped, D99; @cooling-1203)]]
#v(0.5em)
#outline(depth: 2, indent: auto)

= Where heat rejection stands
<cooling-status>
#note[*Current state (2026-12-03, Phase 2 design; details in `report/phase2/total_design/total_design_notes.typ`):* radiator HYDAC OK-ELD 4.5, $U A$ = 384 (V/10)^0.329
W/K on the loop basis (D92, @cooling-radiator-1202: the old 300 W/K basis had been read from the OK-ELD 4 curve).

Chiller: Valeo-class brazed plate, *12 kW glycol class*, $T_"evap"$ ≥ 0 °C (D81); at the
sizing point (100 kW, 40 °C) duty 7.60 kW against 8.67 kW capacity (14 % margin, D103), COP 2.5; *1.0 mm gap, 77 plates, 108 mm
pack (D98, adopted 12-03)*, AC-110 Δp 5.9 kPa at 10 L/min.
Fast charge: *heat exchanger at the charger only* (Track 2 of D73; the on-board HX, Track 1, dropped in D100, @cooling-1203).

The figure and tables before the D79--D81 section are the prototype state.

References in this file to `total_design_deprecated`, `inverter_deprecated` or `phase2_loop.py` point to the prototype records, which are not in the shared set; tables and figures marked *prototype* keep their dated values for traceability.]

This file is the heat-rejection part of the report (radiator, chiller, oil-side heat exchangers; assembly:
`report/final_report/`). The duties come from the Phase 2 loop model (`calc/phase1/total_design_deprecated/phase2_loop.py`, full text in
`report/phase1/total_design_deprecated/total_design_deprecated_notes.typ`); the radiator $U A$ comes from `calc/phase1/cooling/radiator_catalogue.py`.

#figure(
  table(columns: (1fr, 2.2fr),
    [Item], [Phase 2 value],
    [Radiator], [motor branch; HYDAC OK-ELD 4.5 mobile oil cooler (fan 0.30 kW, 22 kg); $U A$ = 300 W/K backed out of the catalogue (D51/D52; 300--360 W/K, 500 assumed before); 4.83 kW at the sizing point (100 kW, 40 °C), 7.42 kW at 100 kW/25 °C, up to 8.93 kW at 150 kW/25 °C; turbo 6.5--9.4 kW],
    [Chiller], [*revised 12-01: 12 kW glycol class, $T_"evap"$ ≥ 0 °C (D81, @cooling-revision-1201)*; bypass branch; Valeo battery chiller, R-1234yf, e-valve, ≈ 8--10 kW glycol class (D68, @cooling-chiller-sel); spec ≥ 6.5 kW in AC-110 (@cooling-chiller-req); AC-110 side 30 kPa at full flow (assumed); 6.29 kW at the sizing point (43 % less than without the split; D65/D66 rerun 11-29); 1.49--2.70 kW at 55 kW; turbo 150 kW at 40 °C: 6.27 kW (short) to 13.0 kW (long; total design, turbo mode); fast-charge heat goes to an external cooler at the charger, not to this chiller (D67); outlet ≥ 15 °C (evaporator ≈ 5 °C, [S11])],
    [Refrigerant loop], [separate from the dielectric loop (brief); COP 2.5 at 40 °C and 3.5 at 25 °C assumed ([S13]); R1234yf (D68)],
    [Fast-charge cooling], [heat to the charger, two tracks (D73): Track 1 on-board B427-type plate HX (25 plates, light frame ≈ 17 kg) cooled by station water-glycol, V2 normally closed (D71); Track 2 HX at the charger, the vehicle's AC-110 loops out (@cooling-fc-tracks)],
    [Compressor power], [0.43--2.52 kW over the six drive points, 2.5--5.2 kW in turbo at 40 °C (`results/phase1/total_design_deprecated/phase2_loop.json`, rerun 11-29 with D65/D66)],
    [Candidate HX technology], [AM gyroid (TPMS) oil cooler, Liu 2024: 20 kW Al gyroid HX tested; performance insensitive to wall $k$ above ≈ 100 W/mK → aluminium (final report §6)],
  ),
  caption: [Heat rejection in the loop, *prototype* state (11-29); current values in the box above.],
)

#figure(image("../../../figs/phase2/total_design/fig27_td_loop_pid.png", width: 100%),
  caption: [Current integrated AC-110 loop after the Phase 2 calculation: P&ID at the sizing point (100 kW, 40 °C) and all cases (`tools/phase2/total_design/make_td_pid_fig.py`, `results/phase2/total_design/loop_model.json`). Replaces the prototype P&ID on 12-02.],
) <fig-pid>


= Literature added 2026-11-20: refrigerant, heat pump, cold climate
<cooling-lit>
Esen 2026 is the useful source here (the battery reviews say only that liquid systems need "a radiator and a chiller").

#figure(
  table(columns: (0.8fr, 0.6fr, 0.6fr, 0.6fr, 0.5fr, 2fr),
    [Refrigerant], [$T_b$ [°C]], [$T_c$ [°C]], [$p_c$ [MPa]], [GWP], [Reported behaviour (Esen 2026)],
    [R134a], [−26.1], [101.1], [4.06], [1360], [reference; being phased out],
    [R1234yf], [−29.4], [94.7], [3.38], [< 1], [≈ 10 % lower cooling capacity than R134a, COP comparable; mildly flammable],
    [R152a], [−24], [113.3], [4.52], [124], [better cooling, lower discharge temperature; flammable],
    [R290 (propane)], [−42.1], [96.7], [4.25], [3], [better heat transfer and 15 % lower $Delta p$ than R1234yf in a brazed plate chiller; flammable],
    [R744 (CO₂)], [−78.4], [31.1], [7.38], [1], [heat pump: 25 % more heating capacity and COP than R134a in cold climates; transcritical, high pressure],
  ),
  caption: [Refrigerants for the chiller loop (properties from Esen 2026 Table 6; not checked against REFPROP).],
)

- *Choice for our chiller.* R1234yf is the default automotive choice (GWP < 1). Its ≈ 10 % lower capacity is covered by
  sizing, and our COP assumption (2.5/3.5) is a round number, not refrigerant-specific. R290 and R152a bring
  flammability into a pack-adjacent unit; R744 pays off only if the chiller also works as a heat pump.
- *Heat pump.* Esen's range and energy gains in cold weather come from heat pumps fed by waste heat (COP 1.7--2.5 in
  conventional systems, range +4--33 % vs PTC). Our loop already holds the drive heat in the dielectric fluid; a reversible
  refrigerant loop could add ambient heat to it, but cabin heating is outside the brief. Kept as a remark, not a design item.
- *Secondary-loop pre-cooling.* Esen (Chang et al.) pre-cools the battery coolant on grid power before driving (up to 4 kW).
  For us this would lower the chiller duty on hot days at the sizing point, the case where the integrated loop loses to the
  separate one (`total_design_deprecated_notes.typ` §3.2). Not quantified.

= Radiator screening and baseline confirmation (D63, 2026-11-29)
<cooling-rad-selection>
Consistent with our Phase 1 evidence-first rule (D35/D39), baseline sizing must rest on verifiable manufacturer oil-cooler
curves rather than reverse-engineered internal geometries. We therefore screened both *oil-rated catalog coolers* (with
published $k W \/ K$ and $Delta p$ curves) and *production EV front radiators* (WEG cores evaluated for automotive
packaging and thermal potential), separating verified baselines from unverified estimates rather than assigning a weighted
score to assumed internal geometries.

== Operating requirements
<cooling-rad-req>
At the sizing point (`100 kW / 40 °C`, split $x = 0.40$) the radiator branch carries $4.0$ L/min. Oil-side $U A$ = 300 W/K
at 10 L/min ([S9]), scaled with the branch flow by the catalogue's own trend, $U A prop dot(V)^(0.565)$ (D66, user 11-29;
extrapolated below 10 L/min): 179 W/K at the sizing point, 103--223 W/K over all points ($U A_10$ = 250 W/K adds +0.38 kW
to the chiller). Duty 4.83 kW at sizing (2.39--7.78 kW across drive points, 5.52--8.55 kW in turbo), and
$Delta p <= 5$ kPa at 10 L/min with AC-110 (D53).

== Candidate screening: oil-rated coolers vs. production EV radiators
<cooling-rad-matrix>
#figure(
  table(columns: (0.45fr, 1.35fr, 1.05fr, 1.15fr, 1.45fr),
    [Rank], [Candidate], [Catalog / est. $U A$], [Mass / Fan / Oil vol.], [Reliability & assessment],
    [*1*], [*HYDAC `OK-ELD 4.5` (baseline)*], [*300--360 W/K* @ 10--12 L/min (250--360 sens.)], [22.0 kg / 0.30 kW / 5.2 L], [*Highest* (`Hydac_OK-ELD_E5805-3-08-16.html`). Oil-native Al bar-and-plate; conservative baseline (D51/D52).],
    [8], [ASA Hydraulik `TT 11 Rail` (DC)], [≈ 75--91 W/K (extrap. to 3.2 L/min; max y-axis 0.20 kW/K)], [≈ 8.7--9.2 kg / 0.27--0.30 kW], [High (`ASA_TT11_Rail_Datasheet.pdf`; lowest curve 11.14 L/min). Insufficient $U A$: chiller outlet drops to 12--14 °C (< 15 °C [S11]).],
    [9], [AKG CooL-Line `D4` / `D9` (DC)], [≈ 74--79 W/K (prior mixed input -- invalid)], [`D4` 6.4 kg / `D9` 8.3 kg; 1.4 L], [High catalog (`AKG_CoolLine_DSeries_Datasheet.pdf`), but prior screening merged `D4` and `D9`; deferred pending separate digitization.],
  ),
  caption: [Oil-rated catalog coolers (aluminum bar-and-plate with internal oil turbulators; D63).],
)

#figure(
  table(columns: (0.45fr, 1.45fr, 1.05fr, 1.8fr),
    [Rank], [Production EV WEG radiator], [Est. AC-110 $U A$], [Data reliability & assessment],
    [2], [Porsche Taycan (700 × 528 × 32 mm aftermarket)], [325--347 W/K (unverified)], [Low: OE P/N ↔ internal channel/area unconfirmed. *Not adopted as baseline* (see @cooling-rad-why); #1 automotive upgrade target.],
    [3], [Hyundai/Kia E-GMP (EV6 class)], [214--229 W/K (assumed)], [Low: HT `253E0-CV200` vs. LT `253L0-CV100` P/N needs VIN check; below 300 W/K under assumed geometry.],
    [4], [BYD ATTO 3 (NRF 715 × 340 × 16 mm)], [Not computed], [Low--Medium: outer dims known (150 kW class), prior input mixed with LEAF; no AC-110 $U A$ / $Delta p$.],
    [5], [BMW i3 BEV], [Invalid (i3 REx P/N)], [Low: prior P/N `17118672107` is i3 REx; LT-loop benchmark only until BEV P/N and geometry are verified.],
    [6], [Nissan LEAF (636 × 328 × 16 mm, `21410-3NA0A`)], [156--167 W/K], [Low--Medium: compact/lightweight reference, but roughly half the 300 W/K target.],
    [7], [Tesla Model 3 (`1077082-00-C` / VEMO `V58-60-0003`, 646 × 193 × 16 mm)], [120--150 W/K (`calc/fluids.py`)], [Medium: 1-row WEG flat tubes leave AC-110 deeply laminar ($"Re" approx 140$--$280$), raising sizing-point chiller load 4.82 → 5.77--6.21 kW (+380--556 W compressor).],
  ),
  caption: [Production EV front radiators (50/50 WEG cores; reverse-engineered AC-110 estimates, D63).],
)

== Why HYDAC `OK-ELD 4.5` stays — and why Porsche Taycan is not adopted
<cooling-rad-why>
- *Data reliability & evidence level (D35/D39):* Taycan's 325--347 W/K rests on unverified internal tube count, wetted
  oil area, laminar $"Nu"$ and air-side $U A$ without an OEM drawing or verified OE part-number match. HYDAC `OK-ELD 4.5`
  provides a published oil-cooler datasheet (`E 5.805.3/08.16`) with measured $k W \/ K$, $Delta p$, viscosity factor $K$
  and fan power (0.30 kW).
- *Fluid, elastomer and pressure mismatch (WEG vs. AC-110):* Production EV radiators are engineered for 50/50 WEG: smooth
  rolled flat tubes lack internal oil turbulators (deep laminar AC-110), and crimped plastic end tanks with EPDM gaskets
  swell in synthetic hydrocarbons and are rated for ≈ 1.5--2.0 bar WEG rather than oil-circuit surges. HYDAC `OK-ELD 4.5`
  is an all-aluminum brazed bar-and-plate oil cooler natively built for oil.
- *Conservative design bound:* Carrying HYDAC's 22.0 kg dry mass, 5.2 L oil hold-up and 0.30 kW fan sets a conservative
  upper bound on vehicle mass and auxiliary power. A production EV would package an aluminum bar-and-plate oil core into
  a Taycan/E-GMP front-end envelope (≈ 5--8 kg class without industrial steel shroud) or an AM Al gyroid HX (Liu 2024),
  which improves mass and packaging without risking thermal under-sizing.
- *Low-flow caveat (D66, 11-29):* at the sizing point ($x = 0.40$) the branch flow is 4.0 L/min, below HYDAC's lowest plotted
  curve point (10 L/min), and the HYDAC test oil is unstated ([S9]). Until 11-29 the loop held 300 W/K at every flow; the
  catalogue trend gives 179 W/K there, which raised the chiller from 4.82 to 5.69 kW (6.29 kW with the D65 battery heat)
  and makes 150 kW / 40 °C at 10 L/min infeasible. Bench-testing HYDAC with AC-110 at 1.5--10 L/min is Priority 1 (request.md B14).

= Chiller and refrigerant loop: minimum requirements (D65--D67, 2026-11-29)
<cooling-chiller-req>
Basis: the loop model on the corrected basis (`calc/phase1/total_design_deprecated/phase2_loop.py`, `results/phase1/total_design_deprecated/phase2_loop.json`, rerun 11-29): battery
heat at 1.25 × DCIR in every mode (D65), radiator $U A = 300 thin (dot(V)_b \/ 10)^(0.565)$ W/K (D66), fast-charge heat to
an external cooler at the charger (D67). "Before" = the values coded until 11-29 (0.65 mΩ, constant $U A$ 300 W/K).
Checked by the user 11-29 (merged from `chiller_requirements_draft.md`).

== Drive chiller (drive and turbo modes)
<cooling-chiller-drive>
#figure(
  table(columns: (1.3fr, 0.9fr, 1.4fr, 1.6fr),
    [Requirement], [Before 11-29], [*Spec (D65/D66)*], [Note],
    [Duty at the sizing point (100 kW treated as steady, 40 °C)], [4.82 kW], [*6.29 kW* ($x$ = 0.40)], [C1 alone 5.39, C2 alone 5.69 kW],
    [Duty, short turbo 150 kW / 40 °C (20 L/min)], [5.08 kW], [6.27 kW], [same size as the sizing point],
    [Duty, long turbo 40 °C (battery steady)], [10.39 kW], [13.04 kW], [> 2× the drive size: limits the turbo duration (@cooling-chiller-else)],
    [Duty, 55 kW continuous / 40 °C], [2.23 kW], [2.70 kW], [part load 0.2--0.45 of the rating → EXV + variable-speed compressor],
    [*Rated duty*], [≈ 5 kW], [*≥ 6.5 kW* in AC-110 at the conditions below], [3 % margin on 6.29 kW; long turbo not covered],
    [AC-110 flow through it], [1.3--8.5 L/min (drive), 15.8 L/min (turbo)], [1.7--8.5 L/min (drive), *6.0 L/min at the sizing point*, 14.8--15.8 L/min (turbo 40 °C)], [$(1 - x)$ × loop flow],
    [AC-110 inlet / outlet at the sizing point], [47.7 → 24.1 °C], [*50.4 → 15.5 °C*], [inlet = inverter outlet],
    [Minimum AC-110 outlet], [≥ 15 °C ([S11])], [≥ 15 °C; *the sizing point sits on it* (15.5 °C)], [evaporating ≈ 5 °C assumed; 150 kW / 40 °C at 10 L/min would need 9--13 °C → not allowed → any 150 kW event needs the 20 L/min turbo flow ([O17])],
    [AC-110-side Δp], [30 kPa at 10 L/min, ∝ $dot(V)$ (assumed, [S15])], [*≤ 30 kPa at 10 L/min, 30 °C* (ν 11.3 cSt) as a supplier spec; ≤ 60 kPa at 20 L/min], [largest single term of the turbo head (≈ 47 of 133.1 kPa at the 15.8 L/min chiller-branch flow, 40 °C); a WEG rating (5--15 kPa) does not give this number in oil],
    [Design pressure, AC-110 side], [--], [≥ 3.5 bar (2 × relief 170 kPa, factor assumed)], [relief V4, `small_parts_notes.typ`],
    [Temperature range, AC-110 side], [--], [−40 °C soak to 100 °C (no flow above ≈ 50 °C in drive)], [cold start (D75): chiller branch open with the chiller off; it takes 0.37 L/min at −20 °C (laminar, ≈ 450 kPa at 10 L/min) and more as the oil warms],
    [Materials], [Al brazed plates], [Al brazed plate (BPHE) + FKM/HNBR seals], [AC-110 datasheet "compatible: yes", no elastomer list],
    [Refrigerant side], [R1234yf proposed, COP 2.5 / 3.5 at 40 / 25 °C ([S13])], [unchanged; one EXV per evaporator], [separate from AC-110 (brief)],
    [Reference size], [standard class 3--7 kW, 1.0--1.8 kg, ≈ 180 × 80 × 70 mm], [*upper standard or lower high-power class* (8--15 kW WEG rating, 2.0--3.2 kg, ≈ 220 × 90 × 110 mm)], [team chiller survey (11-16); WEG ratings do not carry over to oil (lower oil-side $h$)],
  ),
  caption: [Drive-chiller requirements (D65/D66 basis).],
) <tab-chiller-req>

#figure(image("ch1_duty.png", width: 95%),
  caption: [Drive-chiller duty per sizing case before and after the D65/D66 correction (`results/phase1/total_design_deprecated/phase2_loop.json`).
  The rating of 6.5 kW covers drive and the short turbo; the long turbo needs twice that. `tools/phase1/cooling/make_chiller_figs.py`.]) <fig-ch-duty>

=== Shared refrigerant loop (chiller + cabin, user 11-25)
#figure(
  table(columns: (1.3fr, 1fr, 2fr),
    [Item], [Before 11-29], [*D65/D66 basis*],
    [Refrigerant capacity, steady, sizing point], [4.82 + 3.75 = 8.6 kW], [*6.29 + 3.75 = 10.0 kW*],
    [During cabin pull-down (7 kW thermal)], [11.8 kW], [*13.3 kW*],
    [Long turbo 40 °C + cabin], [14.1 kW], [16.8 kW (not covered)],
    [Compressor electrical at COP 2.5], [1.93 + 1.5 ≈ 3.4 kW], [*2.52 + 1.5 ≈ 4.0 kW* steady; ≈ 5.3 kW in pull-down],
    [Condenser heat (front end)], [--], [≈ 10.0 + 4.0 = 14.0 kW steady at 40 °C ambient, in front of / beside the HYDAC oil cooler (air-side interaction not modelled)],
    [Control priority], [cabin vs battery by control], [battery inlet 30 °C has priority over cabin pull-down only if the pack is above its limit; otherwise the cabin may take ≤ 7 kW for the first minutes and the battery runs warmer (a 35 °C battery inlet lowers the chiller to 4.32 kW)],
  ),
  caption: [Refrigerant loop shared by the battery chiller and the cabin evaporator.],
)

== Fast-charge cooling (4.8 C, 10 min; D67)
<cooling-fc>
Required (updated 2026-12-04 to the 20-corrector battery CFD, `results/phase1/battery/cfd_batt_sb2.json`): *30.2--45.5 kW mean* (energy balance for a `65 / 52 °C` bulk cell, not CFD-dependent), *58.8--58.9 kW into the oil at end of charge* (3-D CFD, 120 L/min, 20 / 30 °C inlet; was 55.9; mean over the 600 s at 30 °C 37.3 kW, was 33.8), AC-110 80--120 L/min, supply 20--30 °C, core ≤ 65 °C (63.9 °C reached at 30 °C, was 62.6). The 2-D model reads 2.3 kW below the CFD at 120 L/min and 30 °C; shifting its 160 L/min, 20 °C value (60.5 kW) by that gives about 63 kW (not run), so the `≥ 61 kW` peak below covers 120 L/min only.
*Requirement:* the charger must supply the oil at 30 °C or lower; at about 32 °C the hottest core would reach about 65.9 °C, above 65 °C (30 °C CFD shifted by 2 K). The drive chiller (≤ 30 kPa at
10 L/min, laminar) would need ≈ 360 kPa at 120 L/min, so it cannot sit in the fast-charge path (C4). Three options were
compared:

#figure(
  table(columns: (1fr, 1fr, 1.7fr, 1.5fr),
    [Option], [On-board hardware], [Requirement], [Feasibility],
    [A. One large on-board chiller for both modes], [one BPHE + the shared compressor], [≥ 61 kW peak / 45 kW mean refrigerant capacity; compressor 17--24 kW electrical at COP 3.5--2.5; ≤ 100 kPa at 120 L/min _and_ controllable at 1.8 L/min in drive], [*no*: 4× the high-power class of the team survey, 4--6× the 4 kW compressor the drive needs; carried for 10 min of use],
    [*B. Off-board cooling* (adopted, D67)], [on-board AC-110 / station-coolant plate HX in the fast-charge loop + coupling], [*≥ 61 kW peak, 45 kW mean* at ≤ 100 kPa (AC-110) and 120 L/min; station coolant ≤ 20 °C; the dielectric stays on board; drive chiller as in @tab-chiller-req], [possible as a concept; no standard vehicle--charger coolant interface known to us (request.md B15)],
    [C. On-board chiller only, slower charge (fallback)], [the drive chiller or an upsized one], [lumped bound (below): 6.3 kW → 2.5 C, 0--80 % in *19 min*; 10 kW → 2.9 C, 17 min; 15 kW → 3.2 C, 15 min; 30 kW → 4.1 C, 12 min], [feasible; *misses the USABC 10 min target*; pump, lines and valves can shrink (flow ∝ heat)],
  ),
  caption: [Fast-charge cooling options (D67: B, user 11-29: the vehicle is stationary while charging).],
)

Lumped bound for C: $(Q_(4.8) (C \/ 4.8)^2 - Q_"ch") thin t <= 15.5$ MJ (the stored heat of the verified 4.8 C case,
22 K bulk) with $t = 0.8 \/ C$ h and $Q_(4.8)$ = 71.3 kW; it ignores the lower core-to-bulk difference at lower C
(conservative) and the varying chiller duty during the charge. @fig-ch-fc plots the bound.

#figure(image("ch2_fc_time.png", width: 95%),
  caption: [Charge time (0--80 %) vs the cooling available during the charge, from the lumped bound above. The 10 min
  target needs ≈ 45 kW on average, out of reach of an on-board chiller sized for driving.]) <fig-ch-fc>

Pressure budget of the fast-charge loop with the picked parts (MAHLE eP80 ≤ 200 kPa; `results/phase1/total_design_deprecated/phase2_loop.json`
`fastcharge_external` plus the valve data of `report/phase1/small_parts/small_parts_notes.typ`):

#figure(
  table(columns: (2fr, 0.7fr),
    [Term at 120 L/min, AC-110 30 °C (Track 1)], [kPa],
    [eP80 maximum], [200],
    [battery manifold + gaps], [−24.7],
    [lines 32 mm ID (3 m + 10 velocity heads)], [−33.2],
    [2 × Rheinmetall 2-way ultra-high-flow valve V2, normally closed (Kv 13.6, 22.7 kPa each; D71)], [−45.4],
    [strainer F3], [−5],
    [*→ fast-charge HX, AC-110 side*], [*≤ 91.7* (2-pass B427-type pack: 78.9)],
  ),
  caption: [Fast-charge loop Δp budget of Track 1 (`results/phase1/total_design_deprecated/phase2_loop.json`, `fastcharge_external`, `hx_allowance_track1`; D71, 11-30: V2 normally closed, no check valve V5). The compared alternative, normally-open V2 with V5 (D72), leaves 100.7 kPa (@cooling-fchx). Track 2 (D73) has no on-board budget.],
)

#figure(image("ch3_fc_budget.png", width: 95%),
  caption: [The fast-charge budget as bars: decided Track 1 (V2 normally closed, no V5) leaves the HX 92 kPa, the
  normally-open alternative with V5 101 kPa; the 2-pass B427-type HX needs 79 kPa (D71).]) <fig-ch-fcbudget>

== What the chiller size decides elsewhere
<cooling-chiller-else>
- *Turbo duration (D74, 11-30):* a long turbo at 40 °C would need 13.0 kW; with the 6.5 kW chiller the loop warms, but the
  battery heat reaches the coolant only with the cells' 221 s time constant. The cooling side lasts ≈ 17 min at 40 °C
  (inverter $T_j$ reaches 150 °C), far beyond the motor's 60 s rated peak, which ends a turbo (`total_design_deprecated_notes.typ`,
  "Allowed turbo time").
- *Cold fast charge* (USABC −10 °C, 30 min): heating, not cooling; not covered by any part yet.
- *D54:* the corrected chiller and compressor values change the integrated-vs-separate aux power at 40 °C (rerun 11-29:
  +0.58 to +1.77 kW for the integrated loop).

= Chiller selection (D68, 2026-11-29)
<cooling-chiller-sel>
Checked by the user 11-29 (merged from `chiller_selection_draft.md`). Web sources are listed at the end of this chapter;
no maker publishes an AC-110 (oil) rating, so every capacity below is a glycol (WEG) figure.

== Candidates
#figure(
  table(columns: (1fr, 1.6fr, 1.1fr, 1.6fr),
    [Candidate], [What it is], [Data found], [Fit],
    [*A. Valeo battery chiller* (R-1234yf version)], [automotive brazed-plate battery chiller; family "cooling power 4 to 20 kW", plate 132.8 × 62 mm, flux-free vacuum brazing, plug-type e-valve option; R-1234yf or R-744 [W1]], [capacity range, refrigerant, plate size; *no* coolant-side Δp, mass or oil rating], [*best fit*: the production part for this job (battery coolant against the vehicle refrigerant loop shared with the cabin); covers 6.5 kW with room for the oil-side derating; AC-110 rating must come from Valeo],
    [B. Danfoss Micro Plate (MPHE) chiller series], [industrial brazed-plate evaporator, chiller series 2--15 kW, design pressure up to 49 bar on the listed unit [W2]], [datasheets + selection software], [good *bench/data reference* (software can be run for oil); industrial, Cu-brazed (Cu leaching into oil to check), no vehicle qualification],
    [C. SWEP brazed-plate oil coolers / evaporators], [single-phase oil coolers (B25T, B220, B320T, B427 for hydraulic/transmission oil); Sealix coating against Cu leaching [W3]], [oil-cooler datasheets; evaporator use with oil not confirmed], [fallback if no automotive maker gives an AC-110 rating],
    [D. Rheinmetall/Pierburg eBTM 2.0], [complete battery thermal unit: 8 kW cooling, own HV scroll compressor, 7/10 kW heater, R-1234yf, 60 L/min, 1006 × 694 × 303 mm, weight "< 90" (unit not given) [W4]], [spec page], [*rejected*: a whole system with its own compressor; our loop shares the compressor with the cabin; size and mass far above a 1--3 kg chiller],
  ),
  caption: [Chiller candidates.],
)

== Pick: Valeo battery chiller
*Valeo battery chiller, R-1234yf, with the plug-type electronic expansion valve, in the family's ≈ 8--10 kW (glycol
rating) class* (D68, user 11-29). Reasons:

+ Same function as in production EVs: battery coolant against the vehicle's R-1234yf loop, in parallel with the cabin
  evaporator (our architecture, user 11-25). B and C are industrial parts; D duplicates the compressor.
+ The family range (4--20 kW) brackets our 6.5 kW. A glycol-rated unit gives less in AC-110 (lower oil-side $h$,
  laminar plate flow), so the selection starts one class up (≈ 8--10 kW glycol) until Valeo states the AC-110 rating. The
  team survey's high-power class (8--15 kW, 2.0--3.2 kg, ≈ 220 × 90 × 110 mm, 5--15 kPa in WEG) is the size and mass
  placeholder.
+ Flux-free vacuum brazing (internal cleanliness) suits a dielectric loop, where flux residue would contaminate the coolant
  that insulates package E.
+ The e-valve gives the part-load control (1.5--6.3 kW) the split-valve strategy needs.

*Open (supplier, request.md B16):* AC-110-side capacity and Δp at 6--16 L/min and 15--50 °C (47 of the 133 kPa turbo
head if the 30 kPa assumption holds), plate count, mass, seal compatibility (FKM/HNBR). Until then the loop keeps 30 kPa
([S15]). Bench reference if Valeo gives no oil data: Danfoss/SWEP selection software run for AC-110.

== Fast-charge HX (D67), same family of part
#figure(
  table(columns: (0.6fr, 2.4fr),
    [Item], [Pick],
    [Part], [single-phase brazed-plate HX, AC-110 against the station coolant (water-glycol), on board in the fast-charge loop],
    [Duty], [≥ 61 kW peak, 45 kW mean; AC-110 80--120 L/min; station coolant ≤ 20 °C; AC-110 Δp ≤ 91.7 kPa at 120 L/min with normally-closed V2 (D71; ≤ 100 kPa before)],
    [Reference], [SWEP single-phase oil-cooler range [W3]; sized 11-30 with the SWEP B427 plate data (D71): 2-pass, 25 plates, 78.9 kPa; light frame ≈ 17 kg for Track 1 (D73); SWEP selection software not run (B18)],
    [Coupling], [flat-face dry-break quick couplings (ISO 16028 type, DN25 class) on the station-coolant side: no spill, no air ingress; the AC-110 side never opens],
  ),
  caption: [Fast-charge HX (D67; sized in D71, two tracks in D73).],
)

== Sources (web, 11-29)
- [W1] Valeo, Battery chillers (page updated 02 Sep 2024), #link("https://www.valeo.com/en/catalogue/ths/battery-chillers/")
- [W2] Danfoss Design Center, Micro Plate brazed plate heat exchangers (e.g. MPHE C12L), #link("https://designcenter.danfoss.com/products/climate-solutions-for-cooling/heat-exchangers/brazed-plate-heat-exchangers/micro-plate-brazed-plate-heat-exchangers/mphe-c12l-ez/p/111H0301")
- [W3] SWEP, Oil coolers, #link("https://www.swepgroup.com/applications/manufacturing/oil-coolers")
- [W4] Rheinmetall/Pierburg, eBTM 2.0 technical specifications, #link("https://online.flippingbook.com/view/1000863515/2")

Web pages only; the datasheets are not yet in `refs/datasheets/`.

= Fast-charge HX sizing and V2 (D71, 2026-11-30)
<cooling-fchx>
Checked by the user 11-30 (merged from `fc_hx_v2_draft.md`).

== Question

V2 is two 2-way valves in the fast-charge branch. Their state without power changes two things:

- how much of the charging pump's 200 kPa is left for the fast-charge HX;
- whether the coils must be powered while driving.

Does a normally-closed V2 (more Δp) cost more in HX mass than a normally-open V2 costs in coil power?

== Fast-charge pressure budget at 120 L/min, AC-110 at 30 °C (with V5)

#table(columns: 3,
  [Term], [V2 normally open], [V2 normally closed], [battery manifold + gaps], [24.7], [24.7], [lines 32 mm], [33.2], [33.2], [2 × V2 (Rheinmetall 2-way ultra-high-flow)], [25.9], [45.4], [strainer F3], [5.0], [5.0], [*check valve V5* (Circle Seal 264A1-10PP, D72; missing before)], [*10.5*], [*10.5*], [*left for the HX* (eP80 200 kPa)], [*100.7 kPa*], [*81.2 kPa*], [left for the HX without V5], [111.1 kPa], [91.7 kPa],
)

All values in kPa.

== HX model, checked against the paper

*Model.* Counterflow chevron brazed-plate HX, Martin (1996), `refs/Martin_1996_CEP_chevron-plate-HX.pdf`:

- Friction factor from Eqs. 6–10 and 18, with the "standard set" (a, b, c) = (3.8, 0.18, 0.36).
- Heat transfer from Eq. 28: Nu = 0.122 Pr^(1/3) (μ/μ\_w)^(1/6) (ξ Re² sin 2φ)^0.374.
- d\_h = 4â/Φ, and u = flow / (number of gaps × width × 2â).

The code (`calc/phase1/total_design_deprecated/fc_hx_sizing.py`) matches these equations.

*Plate: SWEP B427* (`refs/datasheets/SWEP_B427_datasheet.pdf`, B427M2):

#table(columns: 2,
  [Quantity], [Value], [Port centres (= L\_p)], [567 mm], [Plate width], [304 mm], [Plate pitch], [2.29 mm], [Channel volume], [0.405 dm³], [Mass], [30.52 + 0.59 × number of plates kg (excl. connections)], [Connections], [4″], [Largest particle], [1 mm (meets the DOE 1 mm rule)],
)

*ASSUMED for the plate:*

- 0.4 mm plate, so the gap is 1.89 mm. Check: channel volume / gap = 0.214 m², against the plate face 0.211 m².
- 0.28 m width between the brazed edges.
- "M" plate = mixed H/L channels, taken as φ = 45°; the sensitivity cases use 30° and 60°.

*Duty:*

#table(columns: 2,
  [Quantity], [Value], [Heat to remove], [61 kW (covers the 58.9 kW of the 12-04 CFD)], [AC-110], [120 L/min, 47.1 → 30 °C (12-04 CFD outlet 47.8 °C)], [Station coolant (ASSUMED)], [WEG 50/50 at 20 °C, 100 L/min],
)

== Result: normally open and normally closed need the same HX

#table(columns: 4,
  [Arrangement (station coolant 100 L/min)], [NO: plates / mass / AC-110 Δp], [NC: plates / mass / AC-110 Δp], [What limits it], [1 pass], [37 / 52.3 kg / 8.4 kPa], [same], [heat transfer (UA)], [*2 passes*], [*25 / 45.3 kg / 78.9 kPa*], [*25 / 45.3 kg / 78.9 kPa*], [Δp], [3 passes], [43 / 55.9 kg / 93.6 kPa], [49 / 59.4 kg / 76.8 kPa], [Δp], [4 passes], [73 / 73.6 kg / 86.3 kPa], [81 / 78.3 kg / 74.3 kPa], [Δp],
)

- *Single pass:* the oil flows laminar (Re ≈ 80) and transfers heat poorly (h ≈ 0.9 kW/m²K), so the plate area sets the HX. At that size the oil Δp is only 8 kPa.
- *Two passes:* the lightest arrangement. Its 78.9 kPa fits inside *both* allowances, even the 81.2 kPa of normally closed.
- *+30 % on the friction factor* (Martin at Re 80–250 is at the low end of its data): both options need 29 plates, 47.6 kg, 81.2 kPa. Still the same HX.
- *Chevron angle:* 30° gives 31 plates and 48.8 kg; 60° gives the best design as 25 plates in one pass. Again the same for both options.

*So with the real B427 plate, normally-closed V2 costs no HX mass.* A first estimate (11-29) with an assumed B320-class plate found +3.6 kg. That assumed plate was smaller and shorter, so its Δp limit bit harder.

== HX mass vs coil power, and the barrier count

Penalty while driving, as battery power, against the lightest arrangement:
- mass costs 2.6–4.2 W/kg (WLTC; 60 % regen or none);
- holding coils cost 8–24 W (2 × 0.8 A at 13.5 V through a 0.90 DC/DC; peak-and-hold at the low end).

Two normally-closed V2 valves sit *in series* in the branch, one at each tee. So they are already two drive-mode barriers, and V5 adds a third.

#table(columns: 4,
  [Arrangement], [Drive-mode barriers], [Battery power while driving], [HX allowance], [*NC V2, no V5*], [2 (two closed valves in series)], [*0 W*], [91.7 kPa], [NO V2 + V5], [1 (V5 only)], [2–3 W (V5's 0.73 kg)], [100.7 kPa], [NC V2 + V5], [3], [2–3 W], [81.2 kPa], [NO V2 held closed + V5], [3], [10–27 W], [100.7 kPa],
)

#figure(image("ch4_fc_hx_v2.png", width: 100%),
  caption: [Left: B427 HX mass for the NO and NC allowances (both with V5). Right: battery power drawn while driving by each arrangement, with the number of drive-mode barriers.],
)

*Answer to the question:* holding the coils costs more than the HX mass in every case: 8–24 W against 0 kg of extra HX. Normally-closed valves need no holding current while driving at all.

*Decision (D71, user 11-30): V2 = 2 × Rheinmetall 2-way ultra-high-flow, normally closed, and V5 deleted.*

- It is the only arrangement with two barriers and zero penalty while driving.
- The HX keeps 91.7 kPa, against 78.9 kPa used by the 2-pass B427 (81.2 kPa at +30 % friction).
- The coils are powered only while charging. The charger supplies that power.
- *Failure mode:* if a valve stays closed while charging, there is no cooling flow. The flow meter in the fast-charge loop and the valves' end-position switches must therefore interlock the charge current. This interlock is already in the V2 requirement.
- The V5 selection (D72, `small_parts_notes.typ`, "V5 check valve (D72)") applies if V2 stays normally open.

== The bigger finding: the on-board HX is heavy

The B427 HX for 61 kW weighs *45 kg*: 30.5 kg of frame (4″ connections, rated for industrial pressure) plus 25 plates of 0.59 kg. With only 60 L/min of station coolant it is 69 kg. It is carried only for charging:

- At 2.6–4.2 W/kg, 45 kg costs about 115–190 W while driving.
- That is more than the whole integrated-vs-separate (D54) mass difference (6.7 kg ≈ 20–30 W).

It does not change D54, since both designs carry it. But it is the largest single small-parts mass and belongs in the vehicle-mass budget of option B (D67).

The plate pack itself is about 15 kg. An automotive-grade BPHE with the same plate area and light end plates would come close to that. *Ask SWEP for a lighter frame for the same plate.*

== Uncertain

- Martin at Re 80–250: ±30 % on ξ and h. The ξ side is covered above.
- B427 plate thickness, effective width and chevron angle are assumed, from the datasheet geometry.
- Station flow and temperature: no standard (request.md B15).
- The eP80's 200 kPa at 120 L/min is unconfirmed (B18).
- The ultra-high-flow valve's coil current is not published (B17); it matters only for the held-NO case.
- A SWEP SSP run for AC-110 (B18) would replace sections 3–4.

== Sources

- H. Martin, "A theoretical approach to predict the performance of chevron-type plate heat exchangers", Chem. Eng. Process. 35 (1996) 301–310, `refs/Martin_1996_CEP_chevron-plate-HX.pdf`.
- SWEP, Product sheet B427 (B427M2/D-SC-S, generated 2025-03-04), `refs/datasheets/SWEP_B427_datasheet.pdf`.
- Rheinmetall coolant valves page and F0001 brochure (V2 data, coil current), `refs/datasheets/`.
- Circle Seal check valves catalog (V5), `refs/datasheets/CircleSeal_CheckValves_Catalog.pdf`.
- Loop numbers: `results/phase1/total_design_deprecated/phase2_loop.json` (`fastcharge_external`, with V5 since 11-30).

= Fast-charge cooling architecture: two tracks (D73, 2026-11-30)
<cooling-fc-tracks>
Checked by the user 11-30 (merged from `fc_architecture_draft.md`).

== Question

The user's idea (11-30): since the vehicle stands still while it charges, put the fast-charge HX on the charger side and loop the vehicle's AC-110 out through the charger. If two designs each have a clear strength, carry both (two tracks). The project's aim is a concept that meets the DOE/USABC targets and follows the current design trend.

D67 chose an on-board AC-110 / station-coolant HX so that the dielectric never leaves the vehicle. D71 then found that this HX, as a SWEP B427, weighs 45 kg on board.

== Three architectures

#figure(image("ch5_fc_options.png", width: 100%),
  caption: [B: on-board HX in the industrial B427 frame. B-light: the same plate pack in a light frame. B2: HX, pump and fluid conditioning at the charger; the vehicle's AC-110 crosses the plug.],
) <fig-a1>

#table(columns: 4,
  [], [B. On-board HX, B427], [B-light. On-board HX, light frame], [B2. HX at the charger], [Fluid across the plug], [station water-glycol], [station water-glycol], [*the vehicle's AC-110*], [On-board fast-charge parts], [HX 45.3 kg, eP80 1.45, F3 0.5, 2 × V2 (NC) 1.0, flow meter 0.2], [HX ≈ 17.3 kg (25 × 0.59 kg plates + 2.5 kg frame, assumed), rest as B], [inlet filter 1.5, relief to tank 0.2, dielectric/moisture sensor 0.1 (assumed)], [On-board mass], [48.4 kg], [20.4 kg], [*1.8 kg*], [Driving penalty (2.6–4.2 W/kg)], [124–201 W], [52–85 W], [*5–7 W*], [Battery inlet while charging], [30 °C (HX approach to 20 °C water)], [30 °C], [*20 °C* (charger supplies AC-110 at the chiller temperature, assumed)], [Core at 4.8 C, 10 min (limit 65 °C)], [62.6 °C (CFD), margin 2.4 K], [62.6 °C, 2.4 K], [*52.7 °C (CFD at a 20 °C inlet), 12.3 K*], [Pump-head limit], [eP80 200 kPa (budget tight, D71)], [same], [none on board: the charger pump is sized for the charger], [Valves V2 / V5], [needed (D71: NC V2, no V5)], [same], [*not needed*: unplugged, the dry-break couplings seal the stub, and the stopped PD drive pump blocks the drive loop], [Dielectric integrity], [AC-110 never leaves], [same], [AC-110 mixes with the charger loop's ≈ 15 L (hoses 2 × 5 m of 32 mm = 8 L, HX ≈ 5 L) shared by other vehicles; it is fully mixed within the first minute at 120 L/min], [What the charger must do], [supply water-glycol ≤ 20 °C], [same], [pump; HX/chiller; filter ≤ 10 µm; dryer; dielectric-strength and fluid-type check before flow; level control (return the exact inventory); keep the vehicle loop ≤ 0.3 bar (pump on the return side or a regulator)], [Prior art / trend], [Hanon Systems US 11,590,855 (2019/2023): charger fluid through no-drip couplers into an *on-vehicle coolant-to-coolant HX*, loops "not in fluid communication"], [same, with a lighter part], [Lightening Energy US 8,350,526 (2011) and US 2017/0297431 (2014): coolant from the station *into the battery* through the connector; off-board pump "may effectively reduce vehicle weight"],
)

*Common to all three:*
- Liquid-cooled charging cables and connectors are already standard at high-power and megawatt chargers. For example, VOSS / Amphenol / GG Group (2025) showed a 1 MW harness circulating water-glycol or immersion fluids between the battery and the charging inlet.
- No vehicle–charger battery-coolant standard exists yet (request.md B15).
- All three keep the same fallback C: on-board chiller only, ≈ 19 min.

== Decision method

This is the same method as V3/V5 and the inverter.

*Gates:*

#table(columns: 5,
  [Gate], [Requirement], [B], [B-light], [B2], [G1], [meets the USABC 10-min fast charge thermally (core ≤ 65 °C at 4.8 C)], [✓], [✓], [✓], [G2], [a fallback exists when the charger lacks the interface (C)], [✓], [✓], [✓],
)

All three pass, so the matrix decides:

#table(columns: 6,
  [Criterion], [Weight], [Scale / reason], [B], [B-light], [B2], [Driving penalty], [0.25], [mid W/kg; 0 W → 5, 200 W → 1], [1.75], [3.63], [4.88], [Charge thermal margin], [0.20], [core margin to 65 °C: 0 → 1, 15 K → 5], [1.63], [1.63], [4.30], [Dielectric integrity], [0.25], [AC-110 stays on board 5; mixes with a shared charger loop 2], [5], [5], [2], [Interface / standard burden], [0.15], [water-glycol coupling, close to existing cable-cooling loops 3; AC-110-specific loop and fluid standard 2], [3], [3], [2], [Vehicle complexity], [0.15], [HX + pump + strainer + 2 valves + flow meter 2 (B-light also needs a custom frame); couplings + filter + relief + sensor 4], [2], [2], [4], [*Total*], [1.00], [], [*2.76*], [*3.23*], [*3.48*],
)

#figure(image("ch6_fc_options_scores.png", width: 100%),
  caption: [Weighted score per architecture, split by criterion, with the share of 5,000 random weight sets each wins.],
) <fig-a2>

*Robustness (5,000 random weight sets):*
- *B wins none.* B-light matches or beats it on every criterion, so the industrial B427 frame drops out.
- *B2 wins 68 %*, in weight sets that favour mass, thermal margin and vehicle simplicity.
- *B-light wins 32 %*, in sets that put dielectric integrity and the interface burden first.

So the ranking depends on how the project values the dielectric's integrity against mass. That is the condition for two tracks.

== Result: two tracks

#figure(image("ch7_fc_two_track.png", width: 100%),
  caption: [Track 1 (B-light) and Track 2 (B2). Photo: SWEP B427 product sheet (industrial frame with 4″ flanges; Track 1 uses its plate pack in a light frame).],
) <fig-a3>

*Track 1, B-light (the dielectric stays on board).* A B427-type plate pack, 2 passes, 25 plates, AC-110 Δp 79 kPa at 120 L/min, in a light automotive frame of about 17 kg.
- The station supplies water-glycol at ≤ 20 °C through dry-break couplings.
- On board: eP80, F3, 2 × V2 normally closed (D71), flow meter. 20.4 kg in total, 52–85 W while driving.
- Strength: works with any charger that already circulates coolant for its cable. This is the Hanon-type architecture.
- What to ask for: an automotive BPHE with this plate area (request B18).

*Track 2, B2 (HX at the charger).* The AC-110 leaves through two DN32 dry-break couplings. The charger handles pumping, cooling and fluid conditioning.
- On board: inlet filter, relief, sensor. 1.8 kg, 5–7 W while driving.
- Strengths: it takes six parts off the vehicle (HX, eP80, F3, 2 × V2, flow meter): 18.6 kg against Track 1, 46.6 kg against the B427. It gives 12 K more core margin at 4.8 C, which could also be traded for an even faster charge. It follows the Lightening Energy off-board-coolant patents.
- What it needs: a charger-side dielectric quality loop, plus a vehicle-side inlet filter and dielectric sensor as the vehicle's own protection.

*Both tracks:*
- Meet the USABC 10-min target (G1).
- Share the fallback C.
- Leave the drive loop, inverter, motor and chiller unchanged.

Only the fast-charge branch differs:
- D71 (V2 normally closed, no V5) and D72 (V5, only for normally-open V2) apply to Track 1.
- Track 2 deletes V2 and V5.

*For the report:* present Track 1 as the baseline concept, because it needs no change to what the charger handles beyond coolant. Present Track 2 as the advanced concept for future chargers, with its condition (charger-side dielectric quality control) stated.

== CFD check of the 20 °C inlet (11-30)

Track 2's thermal margin rested on an assumption: that the inlet-to-core rise stays at 32.6 K when the inlet drops from 30 to 20 °C. The colder oil is more viscous (μ 12.4 against 8.5 mPa·s), so its film coefficient is lower. The 4.8 C gap CFD was rerun with a 20 °C inlet:

- case `cfd/battery/batt_sb2_gap_fc_T20`, generator `tools/phase1/battery/cfd_case_batt_sb2.py gap_fc_T20`;
- identical mesh, 600 s transient and heat load;
- AC-110 properties at 22 °C instead of 32 °C;
- post-processing `calc/phase1/battery/cfd_batt_sb2_post.py`.

#table(columns: 3,
  [], [30 °C inlet], [20 °C inlet], [Outlet], [47.76 °C (+17.76 K)], [37.93 °C (+17.93 K)], [Core min / avg / max], [42.73 / 57.39 / 63.94 °C], [32.77 / 47.45 / *54.01 °C*], [Inlet-to-core rise (max)], [33.94 K], [34.01 K],
)

(Updated 2026-12-04: both cases rerun with 20 outer correctors instead of 3; was 62.63 / 52.69 °C.) The rise grows by only 0.07 K. The core temperature is set by conduction inside the cell (k⊥ 1.15 W/mK), not by the film, so the lower oil h hardly matters at 2 mm gaps. The earlier 2-D FD pack model (`results/phase1/battery/cfd_batt_sb2.json`, pack map) gives 52.8 °C at 20 °C supply (cells starting at 30 °C), 1.2 K below this 3-D result; it is not conservative here.

*Result:* Track 2 gives a 54.0 °C core and an 11.0 K margin at 4.8 C.

== Open and uncertain

- *B-light frame mass* (2.5 kg) is assumed. SWEP or an automotive maker must give a real figure (B18).
- *B2:*
  - charger inlet temperature 20 °C (assumed);
  - coupling Δp (not budgeted, it is on the charger's side);
  - vehicle-side inlet filter rated 120 L/min (mass assumed);
  - pack pressure rating against the charger pump.
- *Dielectric quality control:* what conductivity, moisture and particle limits keep package E safe? AmpCool data are needed (AC-110 moisture sensitivity is unquantified, `small_parts_notes.typ`).
- *Driving penalty per kg* uses rolling resistance plus WLTC inertia with 60 % / no regen (D71); the vehicle mass is not specified.
- *Patent sources:* read on Google Patents (front matter and claims verbatim); parts were summarised by the fetch tool. The Lightening Energy "≈ 23 kg saved" figure was not verified, so it is not used here.

== Sources

- Hanon Systems (I. Wainwright), US 11,590,855 B2, "Electric vehicle fast charging and battery cooling system using a charger cooled fluid-to-battery cooled fluid heat exchange device", priority 2019-04-26, granted 2023-02-28, https://patents.google.com/patent/US11590855B2/en
- Lightening Energy, US 8,350,526 B2, "Station for rapidly charging an electric vehicle battery", filed 2011-07-25, granted 2013-01-08, https://patents.google.com/patent/US8350526B2/en
- Lightening Energy, US 2017/0297431 A1 (granted US 10,857,887 B2), "Electric vehicle battery thermal management system and method", priority 2014-10-03, https://patents.google.com/patent/US20170297431A1/en
- Charged EVs, "VOSS, Amphenol and GG Group unveil 1 MW liquid-cooled EV charging harness with reduced cable size", 2025-06-20, https://chargedevs.com/newswire/voss-amphenol-and-gg-group-unveil-1-mw-liquid-cooled-ev-charging-harness-with-reduced-cable-size/
- SWEP B427 product sheet, `refs/datasheets/SWEP_B427_datasheet.pdf` (photo, plate data).
- Battery CFD at 4.8 C: `results/phase1/battery/cfd_batt_sb2.json` (`batt_sb2_gap_fc`: core 62.63 °C at a 30 °C inlet).

= Chiller revision from the component model and loop rebuild (D79--D81, 2026-12-01)
<cooling-revision-1201>
*Design change (user 12-01).* The chiller is now the Valeo family's *12 kW glycol class* (was ≈ 8--10 kW, D68; 11 kW in
D79), and the minimum evaporating temperature is *0 °C* (was 5 °C, [S11]).

Basis: `calc/phase2/component_remodel/component_models.py` (brazed-plate
evaporator, Martin 1996 on the AC-110 side, calibrated to the glycol rating and 10 kPa in WEG; 49 plates of
132.8 × 62 mm) inside the rebuilt loop `calc/phase2/total_design/loop_model.py` (new `report/phase2/total_design/`), with the motor-branch boost pump
(D80) and the motor at ≥ 8 L/min (D81).

The duty must fit the plate model's capacity at the minimum evaporating
temperature; the evaporating temperature that delivers it sets the COP ($eta_"II"$ = 0.445 Carnot fraction, fitted to the
old COP 3.5 / 2.5 at 25 / 40 °C).

#figure(
  table(columns: (1.1fr, 0.9fr, 0.9fr, 0.7fr, 0.6fr, 0.7fr, 1fr),
    [Case (ambient)], [Duty / capacity [kW]], [Chiller flow [L/min]], [$T_"evap"$ [°C]], [COP], [$W_"comp"$ [W]], [AC-110 $Delta p$ [kPa]],
    [55 kW (25 °C)], [1.77 / 5.19], [6.0], [23.0], [7.8], [227], [20.0],
    [55 kW (40 °C)], [4.38 / 7.21], [10.0], [13.5], [3.1], [1425], [41.2],
    [100 kW (25 °C)], [5.97 / 8.63], [10.0], [12.7], [4.7], [1280], [37.6],
    [100 kW (40 °C)], [8.37 / 8.63], [10.0], [1.3], [2.3], [3683], [45.4],
    [150 kW (25 °C)], [6.19 / 8.11], [10.0], [9.2], [4.1], [1520], [41.4],
    [150 kW (40 °C)], [*8.59 / 8.11*], [10.0], [0.0], [2.2], [3889], [48.4],
    [Turbo 20 L/min (25 / 40 °C)], [5.96 / 9.32, 8.35 / 9.32], [15.0], [12.7 / 3.7], [4.7 / 2.4], [1277 / 3476], [65.0 / 75.3],
    [Long turbo (25 / 40 °C)], [11.36 / 12.33, *13.76 / 12.33*], [16.0], [3.6 / 0.0], [3.4 / 2.2], [3363 / 6229], [69.8 / 73.8],
  ),
  caption: [12 kW-class chiller in the rebuilt loop (`results/phase2/total_design/loop_model.json`). Bold: duty above capacity.],
)

- *What closes:* every case at 25 °C, 100 kW and the short turbo at 40 °C. *What does not:* 150 kW treated as steady at
  40 °C (0.48 kW short, 3 % of the 16.4 kW loop heat; over the real 30 s DOE peak that is ≈ 14 kJ, taken up by the cells)
  and the long turbo at 40 °C (1.43 kW short; it is time-limited by the motor's 60 s rating anyway, D74).
- *Δp is now above the old spec.* The 12 kW pack calibrates to a 0.60 mm gap, and nearly all inverter flow now goes
  through the chiller (the motor is fed by the boost pump), so the AC-110 side takes 37--48 kPa at 10 L/min and 65--75 kPa
  at 15 L/min.

  The ≤ 30 kPa / ≤ 60 kPa line in @tab-chiller-req is not met; the loop pump head covers it (main pump
  ≤ 92 kPa in drive, 170 kPa in turbo = at the relief setting). The 0.60 mm gap also breaks the 1 mm rule (D9): ask Valeo
  for the real gap (B16) or accept it behind filter F2 (10 µm).
- *0 °C evaporating temperature:* allowed on the AC-110 side (no freezing; AC-110 ≈ 35--43 cSt at a 0--5 °C wall). The refrigerant
  loop is shared with the cabin evaporator (user 11-25), which frosts below ≈ 0 °C; at 0 °C the cabin branch needs an
  evaporator pressure regulator (or the cabin evaporator stays above 0 °C by its own EXV). Only the 40 °C peaks reach it.
- *COP at high $T_"evap"$* (7.8 at 55 kW / 25 °C) comes from the Carnot-fraction model; real small-lift COP is lower, so the
  part-load compressor power is optimistic.

= Radiator basis corrected; chiller duties rerun (D92, 2026-12-02)
<cooling-radiator-1202>
*Design change (user 12-02, P4 of `report/phase2/component_remodel/component_remodel_notes.typ`, Family checks).* The radiator stays the
HYDAC OK-ELD 4.5; its model changes.
- *Reason:* the D52 basis, 7.27 kW at 10 L/min (→ $U A$ 300 W/K), was read from the OK-ELD 4 curve of the catalogue
  chart. The OK-ELD 4.5 curve starts at 10.8 L/min (8.43 kW); its 12--30 L/min points (8.78, 10.11, 12.11, 14.99 kW) were
  read correctly. The D66 flow exponent 0.565 used the same wrong 10 L/min point.
- *New model:* all sizes 2--6 of the chart (203 points) and their fan air flows, fitted with cross-flow ε-NTU and
  $1\/U A = 1\/(A V^m) + 1\/B_"air"$ (1.6 % rms), moved to AC-110 at the lower bound of the unknown oil-side regime and air
  fraction: *$U A$ = 384 (V/10)^0.329 W/K* on the loop basis (`component_models.radiator_ua`), 359 W/K at the motor
  branch's 8 L/min (was 264). Details: `report/phase2/component_remodel/component_remodel_notes.typ`, Radiator.

#figure(
  table(columns: (1.1fr, 0.9fr, 0.9fr, 0.7fr, 0.6fr, 0.7fr, 1fr),
    [Case (ambient)], [Duty / capacity [kW]], [Chiller flow [L/min]], [$T_"evap"$ [°C]], [COP], [$W_"comp"$ [W]], [AC-110 $Delta p$ [kPa]],
    [55 kW (25 °C)], [0.77 / 2.55], [2.5], [25.2], [8.9], [86], [7.6],
    [55 kW (40 °C)], [4.10 / 7.21], [10.0], [14.8], [3.2], [1288], [40.4],
    [100 kW (25 °C)], [4.10 / 6.74], [6.5], [16.8], [5.6], [738], [21.4],
    [100 kW (40 °C)], [7.44 / 8.63], [10.0], [5.7], [2.5], [2956], [42.1],
    [150 kW (25 °C)], [4.27 / 7.07], [8.0], [15.4], [5.2], [817], [29.1],
    [150 kW (40 °C)], [7.36 / 8.11], [10.0], [3.6], [2.4], [3070], [45.4],
    [Turbo 20 L/min (25 / 40 °C)], [4.09 / 8.31, 7.09 / 9.32], [12.0 / 15.0], [18.0 / 8.5], [5.9 / 2.7], [693 / 2631], [46.3 / 69.6],
    [Long turbo (25 / 40 °C)], [9.03 / 11.33, 12.27 / 12.33], [12.8 / 16.0], [9.5 / 0.2], [4.1 / 2.2], [2187 / 5530], [48.2 / 73.6],
  ),
  caption: [12 kW-class chiller with the D92 radiator (`results/phase2/total_design/loop_model.json`). Every duty is within capacity.],
)

*What it changes.*
- *Every case closes*, also 150 kW held steady and the long turbo at 40 °C (0.5 % margin). At the sizing point (100 kW,
  40 °C) the radiator takes 6.78 instead of 5.86 kW, the chiller duty falls from 8.37 to 7.44 kW (margin 3 → 16 %),
  $T_"evap"$ rises from 1.3 to 5.7 °C and the compressor power falls from 3.68 to 2.96 kW.
- *Chiller class kept (12 kW).* The extra margin is not used to step down: with every model pessimistic, 100 kW at 40 °C
  is still 2.2 kW short of the 30 °C battery inlet (it holds 36.5 °C, was 41.5 °C).
- *Δp:* the chiller-branch values in the table of the 12-01 section stand within a few kPa at 10 L/min; at 25 °C the
  chiller now gets less flow (2.5--8 L/min), so its Δp is lower there.
- *Elsewhere:* total design (all cases, safety check, separate-loop baseline, turbo duration) and the component-model notes
  rerun the same day. Separate loops now also hold 150 kW and turbo at 25 °C; they still fail at 40 °C (motor outlet 108 °C).

*Open:* the D92 model is a lower bound; a HYDAC calculation run for the OK-ELD 4.5 in a 4--5 cSt oil at 6--12 L/min (B22)
would replace it. The 12-01 section above keeps its dated numbers.

= Chiller 1.0 mm gap; fast charge at the charger only; turbo dropped (D98--D100, 2026-12-03)
<cooling-1203>
*Design changes (user 12-03).*

*D98, chiller plate gap 0.60 → 1.0 mm.* The 12 kW pack keeps its plate size and capacity at the sizing point; it gets
77 plates instead of 49 (`calc/phase2/total_design/open_items_model.py`, `loop_model.CH`).
- *Reason:* the 0.60 mm gap breaks the DOE 1 mm particle rule that every other channel of the loop meets; clogging in a
  dielectric loop that also carries the battery's wear particles is not acceptable, even at some cost in size.
- *Cost:* pack 49 → 108 mm (the team survey's high-power class is ≈ 110 mm), ≈ +0.9 kg of plates; WEG rating 12.1 → 13.4 kW.
- *Gain:* AC-110 Δp 46 → 6.4 kPa at 10 L/min (laminar pack, Re ≈ 11). The chiller branch no longer sets the main pump
  head (sizing point 84.5 → 56.5 kPa); auxiliary power 0--2 % lower.

#figure(
  table(columns: (1.1fr, 0.9fr, 0.9fr, 0.7fr, 0.6fr, 0.7fr, 1fr),
    [Case (ambient)], [Duty / capacity [kW]], [Chiller flow [L/min]], [$T_"evap"$ [°C]], [COP], [$W_"comp"$ [W]], [AC-110 $Delta p$ [kPa]],
    [55 kW (25 °C)], [0.72 / 2.07], [2.0], [23.8], [8.1], [88], [0.8],
    [55 kW (40 °C)], [4.10 / 7.24], [10.0], [14.9], [3.2], [1284], [5.6],
    [100 kW (25 °C)], [4.19 / 7.03], [7.0], [17.2], [5.7], [739], [3.2],
    [100 kW (40 °C)], [7.44 / 8.67], [10.0], [5.9], [2.5], [2943], [5.8],
    [150 kW (25 °C)], [4.27 / 7.07], [8.0], [15.4], [5.2], [817], [4.1],
    [150 kW (40 °C)], [7.36 / 8.15], [10.0], [3.8], [2.4], [3057], [6.3],
  ),
  caption: [Chiller duties with the 1.0 mm pack (`results/phase2/total_design/loop_model.json`). The 12-02 table above keeps the 0.6 mm values (Δp 6--73 kPa).],
)

*D99, no 20 L/min turbo.* 150 kW is now the `p150` peak point at the 10 L/min DOE flow with the boost pump. The largest
chiller duty falls from 12.3 kW (long turbo, 40 °C) to 7.44 kW (100 kW, 40 °C). The 12 kW class stays: with every model
pessimistic, 100 kW at 40 °C is still 2.2 kW short of the 30 °C battery inlet.

*D100, fast charge only through the charger (Track 2, B2).* Track 1 (on-board B427-type HX) is dropped.
- *Reason:* the on-board HX set (HX, eP80, F3, 2 × V2, flow meter) is 18.6 kg more than Track 2 and is carried on every
  drive to be used for ten minutes at a charger: 48--77 W more at the WLTC mean speed, *+1.0--1.7 Wh/km, about 0.7--1.1 %
  of the driving energy* of a 150 Wh/km car (2--3 % with the industrial B427 frame; D71 penalty 2.6--4.2 W/kg, assumed
  vehicle data). Track 2 also gives 12 K more cell-core margin at 4.8 C (54.0 °C core, @cooling-fc-tracks; updated 12-04, the on-board branch with a 32 °C return would be near 65.9 °C).
- *What it needs:* a charger that pumps and conditions the vehicle's AC-110 (dielectric quality control), the
  vehicle-side inlet filter and dielectric sensor, and a coupling standard that does not exist yet (B15).
- *Fallback C* (on-board chiller only, slower charge) stays for chargers without the interface.
- *Elsewhere:* V2, V5, F3, the eP80 and the fast-charge HX leave the design; the tank, sized by the Track 1 volume
  (6 L, D75), is resized to 5 L (D102, small-parts notes). Total design: modes table and the fast-charge section.

= Chiller duties after the motor loss refit (D103, 2026-12-03)
<cooling-d103>
*Change.* No cooling part changes. The motor loss model is now fitted on the loss itself (D103, motor notes): motor heat
+0.06 / +0.71 / +1.22 kW at 55 / 100 / 150 kW, so the chiller and radiator carry more.

#figure(
  table(columns: (1.1fr, 0.9fr, 0.9fr, 0.7fr, 0.6fr, 0.7fr, 1fr),
    [Case (ambient)], [Duty / capacity [kW]], [Chiller flow [L/min]], [$T_"evap"$ [°C]], [COP], [$W_"comp"$ [W]], [AC-110 $Delta p$ [kPa]],
    [55 kW (25 °C)], [0.73 / 2.07], [2.0], [23.6], [8.0], [91], [0.8],
    [55 kW (40 °C)], [4.12 / 7.24], [10.0], [14.8], [3.2], [1290], [5.6],
    [100 kW (25 °C)], [4.44 / 7.34], [7.5], [16.8], [5.6], [799], [3.5],
    [100 kW (40 °C)], [7.60 / 8.67], [10.0], [5.1], [2.5], [3060], [5.9],
    [150 kW (25 °C)], [4.70 / 7.63], [9.0], [14.9], [5.1], [919], [4.7],
    [150 kW (40 °C)], [7.63 / 8.15], [10.0], [2.5], [2.3], [3265], [6.4],
  ),
  caption: [Chiller duties after D103 (`results/phase2/total_design/loop_model.json`); the 12-03 D98 table above is the state before the refit.],
)
*What it changes.* Margin at the sizing point 17 → 14 %, at 150 kW / 40 °C 11 → 7 %; the 12 kW class still covers every
case. With every model pessimistic, 100 kW at 40 °C is 2.5 kW short of the 30 °C battery inlet (was 2.2) and holds 38.0 °C.
At 150 kW / 40 °C held, the chiller reaches its capacity after ≈ 14 min (was 22). No class change proposed: the thinner
150 kW margin rests on the class-calibrated capacity (±20 %), which the Valeo AC-110 rating (B16) would settle.

= Open items
<cooling-open>
- Choose the refrigerant (R1234yf proposed) and replace the round COP by a cycle estimate at the evaporator/condenser
  temperatures of the sizing point.
- Chiller (D68, Valeo; 12 kW class since D81): AC-110-side capacity and Δp from Valeo or selection software (model with the adopted 1.0 mm pack: 5.9 kPa at 10 L/min, D98/D103; @cooling-d103); save the datasheets. Fast charge (Track 2): charger-side AC-110 quality limits and coupling interface (B15).
- Radiator rating in AC-110 (D92 model is a lower bound): HYDAC calculation run (B22) or a bench test of the `OK-ELD 4.5` $U A$ and $Delta p$ with AC-110 at 3.2--10 L/min ([S9]); optionally
  digitize AKG `D4` (6.4 kg) and `D9` (8.3 kg) separately from `refs/datasheets/AKG_CoolLine_DSeries_Datasheet.pdf`.
- Charger heat exchanger (fast charge at the charger, D100): the ≥ 61 kW peak rating covers 58.9 kW at 120 L/min (20-corrector CFD, 12-04), but a rough shift of the 2-D 160 L/min point gives ≈ 63 kW. Confirm empirically: bench test of the exchanger with AC-110 at 120--160 L/min (user, 12-04).
- Cold-climate mode: radiator and chiller bypassed while the drive heat warms the battery (see battery and pump notes).
