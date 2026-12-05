// Pump working notes -- the single working file of report/phase1/pump/ (user rule 11-20: one Typst file per part folder).
// Build: .venv/bin/python tools/build_notes.py report/phase1/pump/pump_notes.typ  (-> pump_notes.pdf)
#set document(title: "Pump working notes")
#set page(paper: "a4", margin: (x: 1.6cm, y: 1.8cm), numbering: "1 / 1",
  header: context { if counter(page).get().first() > 1 [#text(size: 7.5pt, fill: gray)[Pump working notes -- pump_notes]] })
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
#align(center)[#text(size: 17pt, weight: "bold")[Pump: flow, pressure budget and cold start -- working notes] \
  #text(size: 9pt, fill: gray)[`report/phase1/pump/pump_notes.typ`, built with `tools/build_notes.py`. Last change 2026-12-04 (Concentric 200 refitted to the data-sheet flow chart, D111, @pump-d111; before: valve Δp in the pump heads and new cold-start point, D109, @pump-d109). Previous: 2026-12-03 (no turbo, D99; no fast-charge pump, D100; lower head with the 1.0 mm chiller, D98; @pump-1203)]]
#v(0.5em)
#outline(depth: 2, indent: auto)

= Where the pump stands
<pump-status>
#note[*Update 2026-12-04 (D111, @pump-d111):* $D$ = 3.55 cm³/rev fitted to the data-sheet chart; P1 2882--2909 rpm, 30--35 W; P2 off at 55 kW / 25 °C, otherwise 1607--2323 rpm, ≤ 24 W (speed range 250--3500 rpm enforced); cold start 2453 rpm, 136 W; B19 resolved. Replaces speeds, powers and displacements below.]

#note[*Update 2026-12-04 (D109, @pump-d109):* P1 57.7 kPa and P2 43.6 kPa at the sizing point; cold start 8.6 L/min at 174 kPa. These replace the matching values below.

*Current state (2026-12-03, Phase 2 design; details in `report/phase2/total_design/total_design_notes.typ`, "Pressure drop and pumps"):* main pump P1 Concentric
200 e-OP at 10 L/min, *41--58 kPa*, 3308--3374 rpm (inside its 3500 rpm limit), 32--37 W; no 20 L/min duty (turbo
dropped, D99), so the base variant (≈ 3.2 cm³/rev; 3.05 needed) is enough (B19: confirmation only). *Boost pump P2*
(second Concentric 200, D80): 0--8 L/min, ≤ 41 kPa, ≤ 24 W. No fast-charge pump on board (D100: the charger pumps).
Models: D93 (@pump-models-1202). Changes of 12-03: @pump-1203.

The duty table and P&ID
below are the prototype state (11-30).

References in this file to `total_design_deprecated`, `inverter_deprecated` or `phase2_loop.py` point to the prototype records, which are not in the shared set; tables and figures marked *prototype* keep their dated values for traceability.]

This file is the pump part of the report (assembly: `report/final_report/`). The loop pressure budget and the pump
operating point were set in Phase 2 (`calc/phase1/total_design_deprecated/phase2_loop.py`; full breakdown in `report/phase1/total_design_deprecated/total_design_deprecated_notes.typ`,
"Pressure drop and pump"). COTS pump selections were confirmed on 2026-11-29 (D62): *Concentric 200 Series e-OP* (drive +
turbo + cold start, with *EMP OP80* as data-rich reference) and *MAHLE eP80* (fast-charge bypass, immersion-oil rated).

#figure(
  table(columns: (1.4fr, 0.8fr, 0.8fr, 0.8fr, 0.8fr, 0.8fr, 0.8fr),
    [Term [kPa] at 10 L/min], [100 kW 25 °C], [100 kW 40 °C], [55 kW 25 °C], [55 kW 40 °C], [150 kW 25 °C], [150 kW 40 °C],
    [Battery (SB 2.0 manifold + gaps)], [0.27], [0.27], [0.27], [0.27], [0.27], [0.27],
    [Inverter `jetc` + manifold], [4.7], [4.7], [4.7], [4.7], [4.7], [4.7],
    [Piping 6 m, 16 mm ID, fittings], [5.8], [5.8], [7.1], [7.1], [6.3], [6.3],
    [Filter F2 + suction strainer F1 (D69)], [12.2], [12.2], [13.0], [13.0], [13.0], [13.0],
    [Branch 1: motor spray + radiator + V1/V3 ports], [17.8], [8.8], [18.1], [1.7], [15.2], [11.3],
    [Branch 2: chiller + V1 port], [12.5], [18.4], [12.5], [26.3], [14.0], [16.5],
    [Balancing valve], [5.3], [9.6], [5.6], [24.6], [1.1], [5.2],
    [*Pump head*], [*40.7*], [*41.3*], [*43.1*], [*51.3*], [*39.4*], [*40.7*],
  ),
  caption: [*Prototype* pump duty at 10 L/min (`results/phase1/total_design_deprecated/phase2_loop.json`, rerun 11-30 with D65/D66, the D69 filter/valve terms and the D70 bypass valve of `calc/phase1/small_parts/small_parts.py`; full breakdown in `report/phase1/total_design_deprecated/total_design_deprecated_notes.typ` §5.5).],
)

#figure(image("../../../figs/phase2/total_design/fig27_td_loop_pid.png", width: 100%),
  caption: [Current integrated AC-110 loop after the Phase 2 calculation: P&ID at the sizing point (100 kW, 40 °C) and all cases (`tools/phase2/total_design/make_td_pid_fig.py`, `results/phase2/total_design/loop_model.json`). Replaces the prototype P&ID on 12-02.],
) <fig-pid>

- *Normal drive:* 10 L/min at 39.4--51.3 kPa (filter F2 12--13 kPa of it), 14.6--19.0 W electrical at an assumed 45 % efficiency ([S16]). The pump is
  1--2 % of the compressor power, so its sizing does not drive the system result. DOE limits the inverter to 13.8 kPa (ours 4.7 kPa).
- *Turbo mode (user 11-25; total design §5.8):* 150 kW with the DOE flow cap lifted → 20 L/min at 123.6--133.1 kPa, 92--99 W.
  The chiller branch (≈ 44--47 kPa at 40 °C, assumed), the filter (≈ 32--34 kPa, mostly housing) and pipes (≈ 27--29 kPa, Re ≈ 3 000--4 400) dominate; outlet ≤ 132 kPa < 170 kPa relief. → *variable-speed drive pump.*
- *Fast charge (Track 1, D71/D73):* a separate charging pump, 80--120 L/min through battery → fast-charge HX (station water-glycol) → battery: 108.3 kPa without the HX at 120 L/min (battery 24.7, 32 mm lines 33.2, two normally-closed V2 45.4, strainer 5) → the HX may take 91.7 kPa and needs 78.9 kPa (2-pass B427-type pack), pump outlet ≈ 187 kPa within the eP80's 2 bar. Track 2 (HX at the charger) has no charging pump on board (`report/phase1/cooling/cooling_notes.typ`).

= Literature added 2026-11-20 and cold start
<pump-lit>
- *Flow limit (Khalaf 2025, citing Wang).* Above a certain coolant flow, cooling stops improving and only pump energy
  rises. In our loop the flow is fixed by the DOE inverter limit (10 L/min), not chosen for the battery; the battery cell
  temperature still falls with flow because the coolant rise sets it (`report/phase1/battery/battery_notes.typ` §5.2).
- *Viscosity at low temperature (Das 2026).* Dielectric and glycol coolants thicken sharply below 0 °C: higher pump power,
  poorer flow uniformity, risk of local freezing. For AC-110 (`calc/fluids.py`, datasheet 0/40/100 °C, Walther fit
  extrapolated below 0 °C; pour point −57 °C):

#figure(
  table(columns: 7, [T [°C]], [−30], [−20], [−10], [0], [30], [40],
    [$nu$ [cSt]], [423], [170], [80], [43 (datasheet 41.1)], [11.3], [8.1]),
  caption: [AC-110 kinematic viscosity (`results/phase1/total_design_deprecated/review_checks.json`).],
)

*Order-of-magnitude cold-start check (not yet a calculation in `calc/`).* At −20 °C $nu$ is 15× the 30 °C value. The viscous
terms (piping in laminar flow, battery gaps, the plate chiller, the radiator, most of the gyroid) scale with $nu$ at fixed
flow; the spray orifice does not. In a warm-up configuration (radiator bypassed and chiller off, so battery + inverter +
motor spray + pipes, about 20 kPa of mostly viscous loss when warm), holding 10 L/min would need of order 0.3 MPa. A pump
sized for ≈ 50 kPa would deliver only about 2 L/min until the fluid warms.

Consequences: inverter derating during warm-up,
or a pump with a steep curve / higher head, or electric pre-warming of the coolant. The drive heat that would warm the
battery (§ cold start in the battery and total-design notes) first has to warm the fluid enough to circulate. _(Superseded by the D62 positive-displacement pump and the D75 cold-start rule: 6.20 L/min at 140 kPa, @pump-envelope.)_

= COTS pump selection (D62, 2026-11-29)
<pump-selection>
Because pump engineering is dominated by rotating-machinery fluid mechanics, durability and integrated BLDC drive
packaging rather than heat-transfer novelty, commercial off-the-shelf (COTS) automotive/mobile electric pumps are
selected instead of designing custom hardware. Priority is given to candidates with publicly documented quantitative
specifications so operating points, mass and electrical power stay traceable in the loop model.

== Operating envelope and −20 °C cold-start check
<pump-envelope>
#figure(
  table(columns: (1.3fr, 0.8fr, 1.1fr, 0.7fr, 0.8fr, 1.1fr),
    [Mode], [Flow], [Required head $Delta p$], [$W_"hyd"$], [$W_"el"$ ($eta = 0.45$)], [AC-110 condition],
    [Normal drive (55/100/150 kW)], [10 L/min], [39.4--51.3 kPa (max 55 kW/40 °C)], [6.5--8.6 W], [14.6--19.0 W], [30--50 °C (6.2--11.3 cSt)],
    [Turbo mode (150 kW)], [20 L/min], [123.6--133.1 kPa (chiller, filter, pipes)], [41.2--44.4 W], [91.6--98.6 W], [32--50 °C (6.2--10.7 cSt)],
    [Cold start (−20 °C warm-up)], [6.20 L/min (motor 5.83 + idle chiller 0.37; speed-limited, D75)], [143.5 kPa (140 kPa outlet + strainer; motor spray at the DOE 13.8 kPa)], [≈ 14.8 W], [≈ 33.0 W], [−20 °C (170 cSt, 15.1× 30 °C)],
    [Fast charge, Track 1 (4.8 C, 71.3 kW)], [80--120 L/min], [≈ 187 kPa at 120 L/min (battery 24.7, lines 33.2, 2 × V2 NC 45.4, strainer 5, HX 78.9; D71)], [≈ 374 W], [≈ 830 W], [20--30 °C (11.3--16.5 cSt)],
  ),
  caption: [Pump operating envelope (`results/phase1/total_design_deprecated/phase2_loop.json`, `results/phase1/battery/batt_manifold_sb2.json`, `calc/fluids.py`). Cold-start warm-up breakdown at −20 °C, 10 L/min ($"Re"_"pipe" = 78$, all flow through the motor, radiator bypassed): piping viscous 88.7 + fittings 2.9 + motor spray 40.5 + inverter core 36.5 + inverter manifold 4.0 + battery manifold 4.2 = 176.9 kPa.],
)

== Drive pump: three COTS candidates
<pump-drive>
A positive-displacement BLDC electric oil pump (gear / gerotor / trochoid) is selected over a centrifugal pump because
it covers both 10 L/min (normal) and 20 L/min (turbo) via CAN/PWM speed control, is natively built for hydrocarbon/ATF
oils, and its 500--800 kPa pressure rating pushes through the ≈ 177--300 kPa viscous resistance at −20 °C—resolving the
cold-start flow starvation (≈ 2 L/min) of a 50 kPa centrifugal pump noted in @pump-lit.

#figure(
  table(columns: (1.1fr, 1.3fr, 1.3fr, 1.2fr),
    [Parameter], [1. EMP OP80 (reference)], [*2. Concentric 200 Series (selected)*], [3. Sanhua EOP (120/150 W)],
    [Type], [Single-stage external gear, BLDC, IP69K], [*Wet-rotor* BLDC e-oil pump (no dynamic shaft seal)], [Internal gear / trochoid BLDC, IP6K9K],
    [Max flow / pressure], [30.3 L/min / 550 kPa (5.5 bar); 7.67 cm³/rev, 500--5000 rpm], [*10 L/min at 2 bar* (datasheet spec point, Shell Spirax S6; 250--3500 rpm); family page: up to 21 L/min / 8 bar (variant not identified)], [18--25 L/min / 500 kPa (5.0 bar)],
    [Voltage / power], [12 or 24 V; ≤ 25 A (≈ 300 W); cold-start rollback], [*9--32 VDC* (dual 12/24 V)], [12 or 24 V; 120 / 150 W class],
    [Control / fluid temp], [CAN J1939, PWM; oil *0 to 100 °C* ("sub-zero operation is application dependent"); air ≤ 95 °C], [CAN J1939; *−30 to +120 °C*; inlet ≥ −0.3 bar (gauge)], [LIN / CAN; −40 to +100/120 °C],
    [Dry mass], [4.3 kg (guide; a cartridge-mount code exists, its mass is not given)], [*1.5 kg*], [0.82 kg],
    [Public data richness], [Highest (full curves, filtration, rollback)], [High (envelope, ratings, dims, mass, CAN)], [Medium (brochure specs; P--Q OEM-only)],
    [Turbo fit (20 L/min, ≈ 96 kPa)], [Pass (datasheet)], [*Not confirmed* (datasheet stops at 10 L/min; needs the 21 L/min variant)], [Pass (25 L/min variant)],
    [−20 °C fit (≈ 177 kPa)], [*Outside rating* (0 °C minimum)], [*Pass* (inside −30 °C rating; 177 < 200 kPa spec point)], [Pass (−40 °C rating)],
  ),
  caption: [Drive pump COTS comparison (D62).],
)

- *Selected (D62): Concentric 200 Series e-OP (1.5 kg)* — purpose-built for EV e-axle oil cooling, 2.8 kg lighter than
  the inline EMP OP80 (preserving the integrated loop's 3.2 kg mass advantage over the separate-loop baseline, D54), and
  sealless wet-rotor design eliminates dynamic shaft-seal leak risk in AC-110.
- *Data-rich reference:* *EMP OP80* (same parent company, Concentric AB) is
  retained as the quantitative reference for cold-start rollback and filtration practice. *Sanhua EOP* (0.82 kg) marks
  the passenger-EV OEM mass floor.
- *Mandatory caveats (all three):* (1) *Filtration vs. DOE 1 mm rule (D9):* tight gear/trochoid clearances cannot pass
  1 mm debris without seizing (EMP specifies a coarse suction strainer + ≤ 20 µm downstream filter); under D9 this is
  permitted provided its $Delta p$ is budgeted and maintenance is noted. (2) *Elastomers:* confirm FKM (Viton) or HNBR
  static seals for AC-110 (avoid EPDM).

== Why the cold condition decides: Concentric 200 over EMP OP80 (review 2026-11-29)
<pump-cold-decision>
Both positive-displacement pumps have the head for all three drive duties (normal 46 kPa, turbo ≈ 96 kPa, −20 °C
warm-up ≈ 177 kPa). What separates them is the temperature rating, re-checked against the local datasheets
(`refs/datasheets/Concentric_200Series_eOP_Datasheet.pdf`, `refs/datasheets/EMP_OP80_QuickStartGuide.pdf`):

#figure(
  table(columns: (1.2fr, 1.2fr, 1.2fr, 1.4fr),
    [Check], [Concentric 200 e-OP], [EMP OP80], [Our loop],
    [Minimum fluid temperature], [*−30 °C*], [*0 °C* ("sub-zero operation is application dependent"; the OP3530 is rated −20 °C, the OP80 is not)], [−20 °C soak (total design, "Cold start")],
    [Maximum fluid temperature], [120 °C], [100 °C (air 95 °C)], [pump sits after the battery: 30--48 °C, so not decisive],
    [Viscosity limit], [not stated; rated with a transmission oil (Shell Spirax S6)], [≈ 5 000 cSt], [170 cSt at −20 °C, 423 cSt at −30 °C: not the limit for either],
    [Head at −20 °C], [177 kPa < 200 kPa spec point], [177 kPa < 550 kPa], [warm-up path 176.9 kPa at 10 L/min],
    [Turbo 20 L/min], [*not in the datasheet*], [30 L/min max], [≈ 96 kPa],
  ),
  caption: [Drive pump: the cold condition against the ratings.],
)

- *Decision: the Concentric 200 stays selected (D62), and the cold condition is the reason.* The −20 °C start is a
  stated design case. The OP80 is rated only down to 0 °C, so using it would need the coolant warmed above 0 °C by a
  reservoir heater before the pump may run, which adds a part and delays the start. The Concentric covers −20 °C with
  10 K margin, at 177 kPa against its 200 kPa spec point, and weighs 2.8 kg less.
- *Viscosity is not what limits either pump.* AC-110 at −20 °C (170 cSt) is far below the OP80's ≈ 5 000 cSt limit. A
  transmission oil like the Concentric's test fluid is usually thicker than AC-110 (pour point −57 °C) at the same low
  temperature. What limits the OP80 is its stated temperature rating (seals, electronics), not the fluid.
- *New check: suction side at −20 °C.* The Concentric needs ≥ −0.3 bar (gauge) at its inlet. A laminar 16 mm pipe at
  10 L/min and 170 cSt loses 14.6 kPa/m (88.7 kPa over the 6 m loop). So the tank-to-pump line plus the suction strainer
  must stay under ≈ 30 kPa: about 2 m of 16 mm pipe with no strainer.

  Layout rule: mount the pump at or below the
  reservoir, keep the suction line short (≤ 0.5 m), use 20 mm ID there (≈ 6.0 kPa/m, since $Delta p prop D^(-4)$), put a
  coarse strainer on the suction side and the ≤ 20 µm filter on the pressure side (D9).
- *Remaining risk: turbo flow.* The datasheet gives only 10 L/min at 2 bar, at speeds up to 3 500 rpm. The 20 L/min
  turbo point (95 % of the family's 21 L/min) needs the larger 200 Series variant, confirmed by Concentric. If no
  variant reaches it: (a) the OP80 plus a reservoir heater for sub-zero starts, or (b) two Concentric pumps in parallel
  for turbo. (a) is preferred because the OP80's turbo margin is datasheet-backed.

== Fast-charge (supercharge) bypass pump: three COTS candidates
<pump-fc>
None of the three drive pumps (≤ 30.3 L/min) can serve 4.8 C fast charge (80--120 L/min): even at 30.3 L/min, AC-110
heat capacity rate is ≈ 875 W/K, giving a ≈ 64 K coolant rise at 56 kW and violating the 65 °C cell limit. A dedicated
bypass pump (D58) stays required.

#figure(
  table(columns: (1.05fr, 1.35fr, 1.3fr, 1.25fr),
    [Parameter], [*1. MAHLE eP80 (selected)*], [2. Concentric 600W e-Pump], [3. Pierburg CWA 400],
    [Supported media], [*Immersion oil* & WEG (natively oil-rated)], [WEG only in datasheet (wet-rotor; needs FKM seals)], [WEG only (wet-rotor; needs FKM seals)],
    [Flow / head], [*50--235 L/min* (scalable OEM platform), ≤ 200 kPa], [100 L/min @ 240--250 kPa (2.4--2.5 bar)], [150 L/min @ 85 kPa (0.85 bar)],
    [Voltage / power], [12--48 V DC (platform ≤ 800 W)], [600 W; 12/24 V or *HV 500--850 V*], [≈ 400 W; 12 V only (≈ 33 A)],
    [Control / temp], [CAN, LIN, PWM; −40 to +125 °C], [CAN J1939; −40 to +125 °C], [LIN 2.2 / PWM (needs gateway for CAN); −40 to +125 °C],
    [Dry mass], [*1.3--1.6 kg*], [≈ 3.0--3.5 kg], [2.2--2.5 kg],
    [Public data richness], [Medium--High (platform envelope; exact Q--H OEM-configured)], [Medium (rated point; low-head curve on request)], [Highest (full public P--Q curves)],
  ),
  caption: [Fast-charge bypass pump COTS comparison (D62; required: 80--120 L/min against 24.7 kPa battery + chiller + valves).],
)

- *Selected (D62; Track 1 only, D73): MAHLE eP80 (1.3--1.6 kg)* — the only candidate natively
  qualified for dielectric immersion oil, covering 80--120 L/min with 200 kPa head margin at roughly half the mass of
  Concentric 600W. Note: `50--235 L/min` is MAHLE's scalable OEM platform range (not a single published Q--H curve), so
  the exact 120 L/min AC-110 operating point still requires supplier confirmation.
- *Alternatives:* *Concentric 600W* (240--250 kPa head, HV 500--850 V option) is the high-head / HV backup if the
  30--60 kW fast-charge chiller has high oil-side $Delta p$ (WEG-only in its datasheet); *Pierburg CWA 400* is the
  public-curve reference if total bypass $Delta p <= 80$ kPa (LIN 2.2 control, not CAN J1939). *EMP Smart Flow WP150*
  (170 L/min @ 140 kPa LV; 284--417 L/min HV) was checked and rejected as bus/truck oversized (7.0--7.25 kg, 50 mm
  ports, WEG-only).
- *WEG-to-oil note (Concentric 600W & CWA 400):* both require FKM static seals in place of EPDM and incur mild (~5--10 %
  head/flow) centrifugal derating at 30--40 °C AC-110 (8--11 cSt); never run a centrifugal bypass pump at −20 °C.

= Motor-branch boost pump and the rebuilt loop (D80--D81, 2026-12-01)
<pump-boost>
*Design change (user 12-01).* A *second Concentric 200 e-OP* (same part as the drive pump, D62) draws battery-outlet oil
from the suction header (after strainer F1) and feeds it into the motor branch, beside the inverter.

Why: in the rebuilt loop
(`calc/phase2/total_design/loop_model.py`, conservative motor model) the motor needs more flow than the split of the 10 L/min inverter flow can
give, and the motor's own rating asks for ≥ 8 L/min ([O20]).

The DOE flow cap (10 L/min, 2 psi, 85 °C) is a per-component
guideline in App. A (inverter) *and* App. B (motor) of both roadmaps, not a loop cap, so the motor may get up to 10 L/min of
its own. A pump that only recirculated oil around the motor would not help (same net flow, same bulk outlet temperature).

#figure(
  table(columns: (1.2fr, 1fr, 1fr, 1.1fr, 1.1fr),
    [Case (25 / 40 °C)], [Main pump: head, speed, $P_"el"$], [Boost: flow, head], [Boost speed, $P_"el"$], [Battery flow (main + boost)],
    [55 kW], [51--85 kPa, 3444--3642 rpm, 15--27 W], [4.0--8.0 L/min, 28--41 kPa], [1422--2754 rpm, 4--10 W], [14--18 L/min],
    [100 kW], [80--88 kPa, 3613--3658 rpm, 26--28 W], [8.0 L/min, 39 kPa], [2747 rpm, 10 W], [18 L/min],
    [150 kW], [85--92 kPa, 3639--3680 rpm, 27--30 W], [8.0 L/min, 40 kPa], [2749 rpm, 10 W], [18 L/min],
    [Turbo (main 20 L/min)], [160--170 kPa, 7222--7281 rpm, 102--109 W], [3.0 L/min, 55 kPa], [1259 rpm, 6 W], [23 L/min],
  ),
  caption: [Pumps in the rebuilt loop (`results/phase2/total_design/loop_model.json`; Concentric 200 model of `calc/phase2/component_remodel/component_models.py`: $D$ 3.17 cm³/rev from the 10 L/min / 2 bar spec point, laminar slip, $eta_"hmd"$ 0.60 assumed).],
)

- *Boost pump:* within the Concentric 200 base variant in every case (≤ 2754 rpm of 3500, ≤ 10 W). When it stops, the
  positive-displacement rotor blocks its branch, so no check valve is needed.
- *Main pump:* the drive points need 3444--3680 rpm against the 3500 rpm limit, and the turbo 7.2--7.3 krpm. The heads are
  higher than before (51--92 kPa vs 39--51 kPa) because the chiller now carries nearly all of the inverter flow at 37--48 kPa
  and the battery/return line carry 14--18 L/min. The 20 L/min turbo head (170 kPa) sits at the relief setting (V4 170 kPa).
  This sharpens the open item: confirm the larger 200 Series variant (or the OP80 fallback) for both 10 L/min at ≈ 90 kPa
  and 20 L/min at ≈ 170 kPa.
- *Total pump power* stays 19--40 W in drive (115 W in turbo), against a 0.2--6.2 kW compressor: pumping is still not the
  system driver.

= Pump models revised from measured family data (D93, 2026-12-02)
<pump-models-1202>
*Design change (user 12-02, P2 and P3 of `report/phase2/component_remodel/component_remodel_notes.typ`, Family checks).* The selected pumps
stay (Concentric 200 e-OP for P1 and P2, MAHLE eP80 for Track 1); their models change.
- *Concentric 200 slip:* $dot(V)_"slip" prop Delta p mu^(-0.66)$ instead of laminar $mu^(-1)$, from the measured slip of an
  automotive electric gerotor pump at 30--110 °C (Schumacher et al. 2024, `refs/`). Reason: the D62 laminar law
  over-states slip in thin AC-110.
- *Concentric 200 power:* Wilson torque model fitted to the same pump's measured efficiency, motor + controller 0.80
  (assumed), instead of a fixed $eta_"hmd"$ 0.60. Reason: at the loop's low heads (40--90 kPa) friction dominates and
  0.60 was optimistic.
- *eP80:* ANSI/HI 9.6.7 viscosity correction in AC-110 (B ≈ 3.3 at 30 °C). Reason: the model had none.
- *AC-110 viscosity below 40 °C* now runs through the datasheet's 0 °C point (−20 °C: 154 instead of 170 cSt; P1).

#figure(
  table(columns: (1.2fr, 1fr, 1fr),
    [Quantity (rebuilt loop)], [Before (D92)], [After (D93)],
    [P1 speed in drive], [3389--3663 rpm (up to 5 % over 3500)], [*3308--3492 rpm* (inside 3500)],
    [P1 power in drive / turbo], [12--29 W / 82--108 W], [32--47 W / 134--156 W],
    [P2 power], [≤ 10 W], [≤ 25 W],
    [P1 at the cold-start point (6.2 L/min, 143.5 kPa, −20 °C)], [25 W], [86 W],
    [Displacement needed at 3500 rpm, normal / turbo], [3.37 / 7.94 cm³/rev], [*3.18* / 7.03 cm³/rev],
    [eP80 at 120 L/min, 187 kPa (Track 1)], [98 % speed, 825 W], [99 % speed, *953 W*],
  ),
  caption: [Pump results before and after the model change (`results/phase2/total_design/loop_model.json`, `component_models.json`, `open_items_model.json`).],
)

*What it changes.*
- The base Concentric 200 variant fits every drive case; only the 20 L/min turbo needs a larger variant (≈ 7.0 cm³/rev,
  B19).
- Pump power roughly doubles but stays 2--5 % of the compressor power at 40 °C. Every loop case still closes; the
  chiller, temperatures and the safety check are unchanged within 1 %.
- *The eP80 is over its 800 W platform by 19 %* at the Track 1 point once viscosity is counted. Track 1 needs a larger
  pump, a lower charging flow, or the lower 33--37 kW fast-charge heat of the Phase 2 cell model (which allows less
  flow), to be decided with B18/B21.

= No turbo, no fast-charge pump, 1.0 mm chiller (D98--D100, 2026-12-03)
<pump-1203>
*Design changes (user 12-03).*
- *D99, turbo dropped:* the 20 L/min duty at 131--168 kPa (≈ 7.0 cm³/rev, 6.9 krpm, 134--156 W) leaves the design.
  P1 runs only at 10 L/min; the displacement needed at 3500 rpm is 3.05 cm³/rev at the highest drive head (58 kPa) and
  1.82 cm³/rev for the cold start, both within the base variant.
- *D98, 1.0 mm chiller:* the chiller branch drops from 42 to 7 kPa at the sizing point, so the motor branch now sets the
  P1 head: 84.5 → 56.5 kPa, 3477 → 3368 rpm, 46 → 37 W. P1 range 41--58 kPa, 3308--3374 rpm, 32--37 W.
- *D100, fast charge at the charger:* the MAHLE eP80 (Track 1) is no longer on the vehicle; its model stays in
  `component_models.ep80()` as a record. Its open point (953 W against the 800 W platform) closes.
- *Elsewhere:* B19 shrinks to a displacement confirmation; C4 (eP80 curve in oil) is no longer needed.

= Valve pressure drops in the pump heads, new cold-start point (D109, 2026-12-04)
<pump-d109>
*Change.* The P1 isolation valve (Rheinmetall 776.65.8, $K_v$ 5.67 m³/h) and the P2 check valve (Circle Seal `-4PP`, 3.45 kPa
cracking + $K_v$ 5.71 m³/h) are now in the pressure sums of `loop_model.py` (round-2 code audit M2). The cold-start hydraulic
point is now computed on the current loop (`coldstart_model.py` `cold_point()`; audit M1) instead of the prototype's
25-hole-ring value.
- Sizing point (100 kW / 40 °C): P1 56.4 → *57.7 kPa*, 3368 → 3373 rpm, 36.9 → 37.3 W; P2 39.4 → *43.6 kPa*, 2672 → 2689 rpm,
  24.2 → 25.2 W. All drive cases: P1 42--59 kPa, ≤ 3379 rpm; P2 ≤ 45 kPa, ≤ 2693 rpm.
- Cold start −20 °C: 6.2 L/min, 143.5 kPa, 2049 rpm, 86 W → *8.60 L/min, 174.3 kPa, 2827 rpm, 154 W*, limited by the 170 kPa
  relief, not by the spray cap (6.15 kPa on the 42-hole ring). The inverter core term scales the CFD Δp with viscosity
  (assumed). The point has no relief margin; a speed margin below it is not decided.
- Displacement needed at 3500 rpm: 3.05 → *3.06 cm³/rev* (59 kPa), cold 1.82 → *2.54* (base 3.17).
- Pessimistic set: P1 at 150 kW 3512 → 3519 rpm (over 3500, as before). The 0.6 mm chiller variant now reaches 3501 rpm.
- Open: relief-limited cold operation (margin), Concentric displacement (B19).

= Concentric 200 fitted to the data-sheet flow chart (D111, 2026-12-04)
<pump-d111>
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
    [Separate loops aux (same order, 55/25 first)], [186, 341, 512, 967, 182, 340 W], [182, 338, 508, 963, 178, 337 W],
    [Displacement needed at 3500 rpm: drive; cold], [3.06; 2.52 cm³/rev], [2.93; 2.47 cm³/rev (fitted 3.55)],
    [Cold point −20 °C: P1 speed; power], [2807 rpm; 153 W], [2453 rpm; 136 W],
    [Pessimistic P1 speed, highest], [3610 rpm (over 3500)], [3000 rpm (under 3500)],
  ),
  caption: [D111 changes (`loop_model.json`, `separate_model.json`, `open_items_model.json`, `coldstart_model.json`, `model_conservatism.json`).],
)

*Effect.* P1 keeps about 17 % speed margin on the default models; the pessimistic set no longer exceeds the limit. B19 is
resolved by the chart. Open: chart-oil grade/viscosity (B24; a factor of 2 changes slip ×1.6, about 50 rpm), slip and motor
current in AC-110 never measured.

*Speed floor (final review, 2026-12-04).* The D111 optimum at 55 kW / 25 °C ran P2 at 182 rpm (0.5 L/min), below the
data-sheet range of 250--3500 rpm; the model had only the upper limit. `PDPump.n_min` = 250 rpm now, and `loop_model.py`
enforces the range for P1 and a running P2. New point: P2 off, $x$ 0.80, P1 2882 rpm / 30.4 W at 42.2 kPa, auxiliary power
121.2 W (was 121.1 W). The other five cases are unchanged (`loop_model.json`).

= Open items
<pump-open>
- Grade and viscosity of the chart oil of the Concentric 200 chart; flow and motor current in AC-110 (B24; B19 resolved, @pump-d111).
- #strike[Filter/strainer Δp into the loop model] done 11-29 (`calc/phase1/small_parts/small_parts.py`: HYDAC LF 30 datasheet sizing; strainer 5 kPa budget at −20 °C).
- #strike[Track 1 pump: the eP80 is 19 % over its platform at 120 L/min in AC-110 (D93); choose a larger pump or a lower charging flow (B18, B21).] moot since D100 (no on-board fast-charge pump).
- #strike[Get the Concentric 200 Series variant (displacement, Q--H at 20 L/min) confirmed for the 20 L/min turbo point (≈ 170 kPa in the rebuilt loop, @pump-boost; was ≈ 133 kPa) and 10 L/min at ≈ 90 kPa (base variant at 3444--3680 rpm vs 3500 limit); fallback rule in @pump-cold-decision.] closed by D111 (@pump-d111): the chart fit gives 3.55 cm³/rev against 2.93 needed.
- Suction side at −20 °C: line length/ID and strainer $Delta p$ so the pump inlet stays ≥ −0.3 bar (gauge) (@pump-cold-decision).
- #strike[Update pump masses in `calc/phase1/total_design_deprecated/separate_baseline.py` (D54)] done 11-29 (drive pump 1.5 kg; the charging pump is a common part, not weighed).
- #strike[Verify total fast-charge Δp ≤ 200 kPa for the eP80] done 11-30 (Track 1: 108.3 + 78.9 = 187 kPa at 120 L/min, D71); the eP80 Q--H point at 120 L/min in AC-110 still needs MAHLE (B18).
- Confirm FKM/HNBR elastomer compatibility with the AmpCool AC-110 datasheet / pump suppliers.
- Pipe length and diameter are placeholders ([S14]); $"Re"$ 1 550--2 250 in the 16 mm pipe is at the edge of transition.
