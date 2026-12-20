// Component models working notes -- the single working file of report/phase2/component_remodel/ (user 12-01: the old total design
// moved to report/phase1/total_design_deprecated/; this folder now documents the component models; Markdown draft converted, D85).
// Code: calc/phase2/component_remodel/component_models.py (-> results/phase2/component_remodel/component_models.json); conservatism and the pessimistic loop:
// calc/phase2/component_remodel/model_conservatism.py (-> results/phase2/component_remodel/model_conservatism.json); figure: tools/phase2/component_remodel/make_component_fit_figs.py (cm_validation.png).
// Family checks (section "Family checks", merged 12-02 from family_priors_draft.md): calc/phase2/component_remodel/family_priors.py (-> family_priors.json), figure tools/phase2/component_remodel/make_family_figs.py (fp_family.png).
// Build: .venv/bin/python tools/build_notes.py report/phase2/component_remodel/component_remodel_notes.typ
#set document(title: "Component models working notes")
#set page(paper: "a4", margin: (x: 1.6cm, y: 1.8cm), numbering: "1 / 1",
  header: context { if counter(page).get().first() > 1 [#text(size: 7.5pt, fill: gray)[Component models working notes -- component_remodel_notes]] })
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
#let yes = text(fill: rgb("#1b5e20"), weight: "bold")[yes]
#let no = text(fill: rgb("#b71c1c"), weight: "bold")[no]
#let partly = text(fill: rgb("#a06000"), weight: "bold")[partly]

#align(center)[#text(size: 17pt, weight: "bold")[Component models: derivation, validation and conservatism] \
  #text(size: 11pt)[Equivalent models of the selected parts, reverse-engineered from their public data] \
  #text(size: 9pt, fill: gray)[`report/phase2/component_remodel/component_remodel_notes.typ`, built with `tools/build_notes.py`. Last change 2026-12-20 (review 1220, @cm-1220: pessimistic motor at the default shaft power with the map-A floor outside map A, pessimistic table and held states rerun, 150 kW $T_j$ CFD band, battery-inlet target sweep). Previous: 2026-12-19 (D119: no Arrhenius credit above 25 °C, stage 2 refitted, @cm-batt; numbers refreshed to D119; before that, numbers refreshed to D117 and D111 from `component_models.json`, `model_conservatism.json`, `model_summary.json`: summary and status tables, inverter UA table, battery stage-2 fit, chiller sizing margin and wall-viscosity check, pessimistic table and safe-use conclusions, fitted-parameter and fit-score tables; dated entries below are left as written; motor model name `Motor("conservative")`, `conservative_K`; inverter pessimistic values at the 39.0 °C inlet). Previous: 2026-12-18 (D117: battery stage-1 heat includes the C/10 reference heat, +18 % at 100 kW, @tab-heatforms). Previous: 2026-12-04 (D111: Concentric 200 fitted to the data-sheet flow chart, @cm-pump-d111, replacing the single-spec-point calibration; before: D107: chiller wall-viscosity sensitivity $(mu\/mu_w)^(0.14)$ and Martin $"Re"$ = 11.3 validity check in @cm-chiller; battery $C_"pack"$ aligned to 704.3 kJ/K → $tau$ 221 s; pessimistic table and flow-dependent $f_"wc"(V_"bat")$ cell core rerun in @cm-safety: 100 kW / 40 °C weakest-gap core 51.3 → 51.0 °C). Previous: 2026-12-03 (D106: cell core of the pessimistic held states, @cm-safety; before: D103: motor loss fitted on the loss, @cm-motor-refit, pessimistic table rerun; thermal-path UA of inverter and battery, @cm-inv-ua, @cm-batt-ua; past → revised equations in @cm-fam-adopted; fitted parameters and fit scores, @cm-scores; loop rerun with the 1.0 mm chiller, D98, and without the 20 L/min turbo, D99: pessimistic table updated; D96: pessimistic AC-110 viscosity × 1.12; D95: compressor COP against measured data, pessimistic COP × 0.8; PAO 2/4 and AC-110 70 °C viscosity hold-outs; earlier 12-02: family checks merged as a section, @cm-family; pump and eP80 models from them, D93; radiator model corrected, D92; safety check rerun; clarity pass).]]
#v(0.5em)
#outline(depth: 2, indent: auto)

= Purpose, use and the safety statement
<cm-purpose>
*Terms* (part labels, products, abbreviations, record codes): `report/phase2/total_design/total_design_notes.typ`, §2 Terminology.

Each selected part of the integrated AC-110 loop has a small model calibrated on its public data, so that (1) the loop
(`report/phase2/total_design/total_design_notes.typ`) computes every component value at its operating point, (2) bench or vehicle
measurements can be compared with it, and (3) each model can be re-fitted to those measurements (@cm-refit).

#note[*Reproduce:* `.venv/bin/python calc/phase2/component_remodel/component_models.py` (digitises the sources, fits, prints model vs source →
`results/phase2/component_remodel/component_models.json`), `.venv/bin/python calc/phase2/component_remodel/model_conservatism.py` (conservatism checks and the pessimistic loop
→ `results/phase2/component_remodel/model_conservatism.json`), `.venv/bin/python tools/phase2/component_remodel/make_component_fit_figs.py` (@fig-cm).
*Use:* `import component_models as CM`; e.g. `CM.Motor().at_power(P_mech, n)`, `CM.Inverter().operate(P_ac, T_in)`,
`CM.Pack().heat(P_dc, T)`, `CM.Chiller().run("AC-110", T_in, V, T_evap)`, `CM.concentric200().power(V, dp, T)`.]

*Safety statement (details @cm-safety).* The models are not all conservative; this file says which are and which are not.
- *Conservative against their own data:* the motor default predicts *more* loss than the BorgWarner map at 95.6 % of its
  points; the battery heat lies 1.22--1.99 × above an independent lower bound; the inverter uses the largest (150 °C)
  switching energies; the radiator is taken at the low end of its catalogue-family fit (D92).
- *Not conservative:* the inverter's *typical* on-resistance (maximum: +13 % heat) and the chiller capacity (class-calibrated; 7.7 % margin at the sizing point with the 1.0 mm pack, D98, D119). The battery's Arrhenius credit above 25 °C (−17 % at 32 °C) was removed in D119.
- *All pessimistic at once:* the loop still holds every hard limit in steady state up to 100 kW ($T_j$ ≤ 100 °C, motor
  outlet ≤ 99 °C; battery inlet held at 30.5 / 39.5 °C at 100 kW / 25 / 40 °C, where the weakest-gap cell core reaches 53.7 °C against our 52 °C limit, taken from the USABC operating-environment maximum: exceeded, disclosed and accepted, D117). The 30 °C battery-inlet target slips above 55 kW (100 kW: 0.05 kW short at 25 °C, 2.71 kW at 40 °C) and at 150 kW; 150 kW, a time-limited event, has no steady state at 25 or 40 °C (D103).
- *Rule (user, D86):* design with the default models; check any conclusion that depends on the 30 °C target or on a
  150 kW steady state against the pessimistic set (@tab-pess): `model_conservatism.apply_pessimistic()` before
  `loop_model.best()`.

*Family checks (12-02, @cm-family):* the non-CFD models (pump, radiator, chiller, battery, AC-110, inverter losses) are
checked against their product families. Adopted so far: the radiator
correction (P4, D92, @cm-rad), the pump slip and torque law, the eP80 viscosity correction and the AC-110 cold viscosity
(P1--P3, D93), and the battery and inverter error bands (P5, P6, text below).

#figure(image("cm_validation.png", width: 100%),
  caption: [Each model against its own evidence (`tools/phase2/component_remodel/make_component_fit_figs.py`). (a) motor efficiency error over every digitised map point; (b) battery heat vs current with the energy balance, the surface-rise lower bound and the prototype basis; (c) switching energy fit; (d) pump curves; (e) chiller capacity, default and pessimistic, with the sizing duty; (f) the battery inlet each case can hold under the pessimistic set.],
) <fig-cm>

#figure(
  table(columns: (0.8fr, 1.2fr, 1.2fr, 0.65fr, 0.95fr, 1.3fr),
    [Part (decision)], [Data], [Model], [Fit], [Conservative?], [For safe use],
    [Motor HVH250-090 (D64)], [two efficiency maps (colour-digitised, 25--27 k points), envelope, BEMF line], [loss $c_0 + k_c T^2 + k_h omega + k_w omega^3 + k_"Fe" T omega^2$, NNLS], [loss 0.53 / 0.70 kW rms (13 / 18 %)], [#yes vs BW map (95.6 %); between the two maps], [default = BW × 1.344; upper bound Remy level (× 1.81); flag `in_map` = extrapolation],
    [Inverter (Infineon HPD SiC switches)], [datasheet tables + charts], [sync-rectified conduction, switching $a I + b I^2$, recovery], [chart points], [#partly (150 °C energies yes; typical $R_"DS(on)"$ no)], [max $R_"DS(on)"$: +13 % heat, +4.8 K $T_j$],
    [Battery BYD Blade 2.0 (D58)], [13 Batemo discharges (exact SVG coordinates)], [heat $R_h I^2 + b I "asinh"(I\/I_0)$; voltage OCV−R0−R1‖C1], [heat 7/7 within 1.2 %], [#yes at 25 °C, ≤ 563 A, no Arrhenius credit above 25 °C (D119)], [extrapolation above 563 A],
    [Chiller (Valeo class, D81)], [plate size, class rating, survey Δp, COP points], [Martin (1996) plate model, ε-NTU at $T_"evap"$], [calibrated, not fitted], [#no (7.7 % margin)], [capacity × 0.8, Δp × 1.3, COP × 0.8 (D95); ask Valeo (B16, C8)],
    [Radiator HYDAC OK-ELD 4.5 (D92)], [catalogue family, sizes 2--6 (±5 %), fan air flows], [cross-flow ε-NTU family fit; $U A = 384 (V\/10)^(0.329)$ on the loop basis], [1.6 % rms (203 points)], [#yes (lower bound of the oil-side regime and the air fraction)], [UA × 0.9 below 10 L/min],
    [Pumps (Concentric 200, eP80)], [one spec point + a measured gerotor (Schumacher 2024); platform envelope + CWA400 curve], [PD slip ∝ μ#super[−0.66], Wilson torque; affinity quadratic + HI 9.6.7], [slip 5 %, torque 15 % rms (family pump)], [#partly], [slip × 1.5, full friction, $eta_"mc"$ 0.75; supplier Q--n (B19)],
  ),
  caption: [Summary of the component models and their conservatism (`results/phase2/component_remodel/model_conservatism.json`).],
) <tab-summary>

= Motor: BorgWarner (Remy) HVH250-090
<cm-motor>
== Data
- *Efficiency map A, Remy HVH250-090-SOM* (`refs/datasheets/Remy_HVH250-090-SOM_DataSheet.pdf` p. 2): our exact motor, 70 °C
  coolant inlet, 15 L/min, colour bar 74--94 %. Its envelope is the sheet's ≈ 400 V peak curve (max ≈ 96 kW at 5000 rpm,
  50 kW at 8000 rpm), so it does *not* cover 100 kW above ≈ 4000 rpm.
- *Efficiency map B, BorgWarner HVH250 product sheet* (`report/phase1/motor/photos/hvh250_map.png`, crop of p. 2): "typical
  representative" series map, envelope to 420 N m, voltage not stated, colour bar to 95.8 %.
- *Envelope* (Remy 2010 HVH250-090S series-stator sheet, `Remy_HVH250_090_115_Specs_2010.pdf`, read by eye): 315 N m peak, 210 N m continuous; corner power vs
  bus voltage, peak (200, 45), (400, 98), (600, 148), (700, 180) kW and continuous (400, 66), (500, 97), (600, 120),
  (700, 140) kW, fitted $P = a V$: $a_"pk"$ = 250 W/V, $a_"co"$ = 194 W/V → 163 / 126 kW at 650 V.
- *BEMF coefficient* vs rotor temperature (Remy sheet): 50 V#sub[rms]/krpm at −40 °C to 36 at 160 °C, linear.

== Digitisation by colour, step by step
+ Read the map image (Remy: page 2 rendered once with `pdftoppm` 300 dpi, crop origin 150, 300 px, saved as `report/phase1/motor/photos/remy_map_p2.png`; BW: the saved crop).
+ Axis calibration from the gridlines: Remy $x$ = 170 px at 1000 rpm, 0.092857 px/rpm; $y$ = 610 px at 50 N m, −2.202 px/(N m).
  BW $x$ = 135 px at 0 rpm, 0.0707 px/rpm; $y$ = 712.5 px at 0 N m, −1.58 px/(N m).
+ Colour bar: Remy column 887 px, its ends = 94 / 74 %; BW column 960 px, tick-label rows 94 % at 106 px and 74 % at
  712.5 px (30.3 px per %), clipped at 95.8 %.
+ Every 3rd pixel inside the plot frame: reject black contour lines, grid and white (colour spread < 60), match the pixel
  to the nearest colour-bar colour, reject antialiased edges (squared RGB distance > 600). Result: *27 349* (Remy) and
  *25 394* (BW) points $(n, T, eta)$; the colour bands limit the resolution to ≈ ±0.5 %-pt.

== Loss model and fit
$ P_"loss" = c_0 + k_c T^2 + k_h omega + k_e omega^2 + k_w omega^3 + k_"Fe" T omega^2 $
(constant, copper, hysteresis, eddy, windage, load-dependent iron loss). Fit: *non-negative least squares on the loss
itself*, $P_"mech" (1\/eta - 1)$ [W] (D103; non-negative keeps every term physical). Until D103 the residual was
$1\/eta - 1 = P_"loss" \/ P_"mech"$; on that residual the $k_"Fe" T omega^2$ term cut the rms error from 3.0 to 1.0 %-pt,
and $k_e$ fits to zero in both.

#figure(
  table(columns: (0.7fr, 0.9fr, 0.9fr, 0.9fr, 0.9fr, 0.9fr, 1fr),
    [Map], [$c_0$ [W]], [$k_c$ [W/(N m)²]], [$k_h$ [W s]], [$k_w$ [W s³]], [$k_"Fe"$ [W s²/(N m)]], [loss rms / max [kW]; $eta$ rms [%-pt]],
    [Remy], [0], [0.0644], [0], [0], [1.71 · 10⁻⁴], [0.53 / 3.9; 1.66],
    [BW], [112.7], [0.0358], [0], [1.88 · 10⁻⁶], [7.52 · 10⁻⁵], [0.70 / 6.3; 1.12],
  ),
  caption: [Fitted loss coefficients ($k_e$ = 0 in both; fitted on the loss, D103).],
) <tab-motor-fit>

== Refit on the loss (D103, 12-03)
<cm-motor-refit>
*Why.* The $1\/eta - 1$ residual divides each point's loss error by its power, so the many low-power map points set the
fit. In the region the loop runs in (≥ 5000 rpm, ≥ 40 kW: 3549 Remy / 6092 BW points) that fit sat *below* both maps:
mean −0.79 kW (Remy) and −0.24 kW (BW), i.e. not conservative where it matters.

*What limits the fit.* The digitising itself scatters 0.18 kW (Remy) and 0.44 kW (BW) rms (same-colour points inside
150 rpm × 4 N m bins). Tested on the same points, in the operating region (rms / mean error [kW], Remy; BW):
#figure(
  table(columns: (1.6fr, 1fr, 1fr, 1fr),
    [Option], [Remy], [BW], [Reaches 150 kW?],
    [6 terms on $1\/eta - 1$ (until D103)], [1.19 / −0.79], [1.21 / −0.24], [yes],
    [11 terms on $1\/eta - 1$ (+ $T omega$, $T^2 omega$, $T^2 omega^2$, $omega^(1.5)$, $T omega^(1.5)$)], [1.02 / −0.74], [1.21 / −0.24], [yes],
    [*6 terms on the loss (adopted)*], [*0.70 / +0.01*], [*1.08 / +0.05*], [*yes*],
    [binned map, linear interpolation (5-fold held out)], [0.21 / −0.01], [0.86 / 0.00], [no (outside both maps)],
  ),
  caption: [Motor fit options in the operating region.],
) <tab-motor-refit>
*Effect.* The Remy/BW in-map ratio rises 1.75 → 1.81 and the default factor 1.324 → 1.344; default motor heat in the loop
4.32 → 4.38, 9.29 → 9.99 and 13.36 → 14.58 kW at 55 / 100 / 150 kW. The price is the low-power efficiency: $eta$ rms
1.01 → 1.66 %-pt (Remy) and 0.95 → 1.12 %-pt (BW), up to 8.8 / 17.5 %-pt at points with a few hundred watts of loss,
which no design case uses (the slowest derated cold start, `coldstart_model.json`, still drives at 23 kW and 6099 rpm).

== Conservative default and temperature
The two maps disagree: on a 250 rpm × 10 N m grid inside both envelopes (533 points) the Remy/BW loss ratio has median
*1.81* (p25--p75 1.64--1.91; 1.75 before D103), also at low speed, so it is not only the Remy map's lower voltage. Default (D78, "conservative
but not too much"): *BW loss × $sqrt(1.81)$ = × 1.344*, the geometric midpoint (1.324 before D103). Temperature (relative to the assumed 90 °C map
condition): copper term × $(1 + 0.00393 (T_w - 90))$ × $(k_E (90) \/ k_E (T_r))^2$ from the BEMF line. All loss goes to the oil.

== Conservatism check (`calc/phase2/component_remodel/model_conservatism.py`)
- Against the BW map: model efficiency ≤ map efficiency at *95.6 %* of 25 394 points, mean *−1.84 %-pt*, 95th percentile
  −0.07 %-pt (@fig-cm a). Against the older Remy map the default is *less* conservative (9.7 % of points, mean +1.99 %-pt):
  the Remy level (× 1.81) is the upper bound and is in the pessimistic set (@cm-safety).
- Peak efficiency of the default over the 650 V envelope: *95.34 %*, below the BorgWarner datasheet's 95.8 % (94.86 % before D103).
- All loss to the oil (a real housing also loses heat to the air): the loop's motor heat is an upper estimate.
- *Not covered:* 150 kW above ≈ 5000 rpm lies outside both maps (`in_map` = false): extrapolated, and the reason a
  650--700 V map is requested from BorgWarner (B20).

= Inverter: Infineon FS03MR12A6MA1B SiC switches on package E
<cm-inv>
== Data (datasheet v1.00, `refs/datasheets/`)
$R_"DS(on)"$ at 400 A: 2.75 / 4.00 / 4.55 mΩ at 25 / 125 / 150 °C (typical; maximum 3.70 mΩ at 25 °C only), from the chart
50, 75, 100 °C → 2.92, 3.18, 3.55 mΩ; $R_"DS(on)"(I)$ rises 2.68 → 2.87 mΩ from 50 to 800 A (25 °C). $E_"on" + E_"off"$ at
600 V, 150 °C, read from the chart: 4.2, 18.0, 38.4, 59.0, 83.0 mJ at 50, 200, 400, 600, 800 A; table at 400 A:
37.09 / 37.80 / 38.37 mJ at 25 / 125 / 150 °C. $E_"rec"$ 4.7 mJ at 400 A, 150 °C.

== Model
Six switches (each = 3 of our 18 dies), sinusoidal PWM, $m$ 0.9, $cos phi$ 0.9 (assumed):
$ V_"ph,rms" = (m V_"dc") / (2 sqrt(2)), quad hat(I) = (sqrt(2) P_"ac") / (3 V_"ph,rms" cos phi) $
Per switch:
- conduction $P_"cond" = R_"DS(on)" (T_j, hat(I)\/2) hat(I)^2 \/ 4$ (synchronous rectification: the channel conducts in
  both current directions);
- switching $P_"sw" = f_"sw" (a hat(I) \/ pi + b hat(I)^2 \/ 4)(V_"dc" \/ 600)^(1.3)$ (average of $a I + b I^2$ over a half
  sine), fitted to the chart: *$a$ = 86.1 µJ/A, $b$ = 21.8 nJ/A²*;
- recovery $P_"rec" = f_"sw" E_"rec" (hat(I)\/pi)\/400 thin (V_"dc"\/600)$;
- $R_"DS(on)"(T)$ quadratic through the six points.

$T_j$ comes from the jetc module CFD point (152.5 °C at 65 °C inlet, 113.4 W per die) with $theta prop Q^(0.968)$ and
$d T_j \/ d T_"in"$ = 1.053, solved together with $R_"DS(on)"(T_j)$.
*Worked example* (100 kW, 650 V, 10 kHz): $hat(I)$ 253.2 A; 49.8 + 80.9 + 10.3 = 140.9 W per switch → *0.846 kW, $eta$ 99.16 %*.

== Thermal path: junction → coolant (UA)
<cm-inv-ua>
The whole path (SiC die → Ag sinter → 3 mm Cu spreader of package E → jet-fed gyroid → AC-110) is inside the module CFD, so
the model carries it as one resistance per die, referred to the module inlet as the brief defines it:
$ R_"th,j-f" = (T_j - T_"in") \/ q_"die", quad U A_"inv" = 18 \/ R_"th,j-f" $
- *CFD reference* (65 °C inlet, 113.4 W per die, 3.33 L/min per module): $T_j - T_"in"$ = 87.5 K → *$R_"th,j-f"$ = 0.772 K/W per
  die, $U A$ = 1.30 W/K per die, 23.3 W/K for the inverter*.
- *Load and inlet dependence:* $theta prop q^(0.968)$, so $U A prop q^(0.032)$ is almost constant; $d T_j \/ d T_"in"$ = 1.053
  (colder oil is more viscous, the path conducts slightly worse), so $U A$ rises a little at the loop's cool inlet.

#figure(
  table(columns: 6,
    [Loop case], [$Q_"inv"$ [W]], [$T_"in"$ [°C]], [$T_j$ [°C]], [$R_"th,j-f"$ per die [K/W]], [$U A_"inv"$ [W/K]],
    [55 kW, 25 / 40 °C], [378 / 377], [36.7 / 34.1], [52.3 / 49.5], [0.743 / 0.737], [24.2 / 24.4],
    [100 kW, 25 / 40 °C], [850 / 848], [42.2 / 40.5], [78.5 / 76.6], [0.768 / 0.766], [23.4 / 23.5],
    [150 kW, 25 / 40 °C], [1596 / 1595], [34.3 / 34.1], [101.7 / 101.4], [0.760 / 0.759], [23.7 / 23.7],
  ),
  caption: [Inverter junction-to-coolant path in the loop (`calc/phase2/component_remodel/model_summary.py` → `results/phase2/component_remodel/model_summary.json`, from `loop_model.json`). 0.74--0.77 K/W per die in every case.],
) <tab-inv-ua>

== Conservatism check
- Switching energies at *150 °C*, the largest of the three published temperatures (+3.4 % vs 25 °C) (@fig-cm c).
- $R_"DS(on)"$ is *typical*. With the only published maximum (× 1.345): 100 kW heat 0.848 → *0.96 kW*, $T_j$ 76.6 → *81.4 °C* (at the 40.5 °C inlet);
  the 150 °C target keeps ≥ 68 K margin at 100 kW, so the conclusion does not change.
- Assumed and not bounded by data: $m$, $cos phi$; the pessimistic set adds × 1.3 on switching energy.
- *Family check (P6, 12-02):* four Wolfspeed 1200 V SiC modules give a switching-voltage exponent of 1.21--1.43 (one
  outlier 2.3); at our 650 V bus the whole range moves the 100 kW inverter heat by ≤ 5 %. Their $R_"DS(on)"$ max/typ is
  1.30--1.42 (Infineon 1.345); no maker publishes a hot maximum. Brute-force integration over one fundamental period
  reproduces the closed-form averages within 1.2 %; the neglected dead-time diode conduction adds 2--4 % (0.5 µs, 4 V
  assumed). The model is therefore about 3--5 % low at high power, inside the pessimistic set.

= Battery: BYD Blade 2.0 cell, pack 200S1P
<cm-batt>
== Data
Batemo Cell Explorer page (`refs/datasheets/Batemo_CellExplorer_BYD-Blade-2-0.html`): 13 constant-power discharges at 25 °C
(stop at 2.5 V or 80 °C) with usable energy, runtime and maximum surface temperature; capacity 140.88 Ah, mass 2.50 kg,
430 × 126 × 20.5 mm.

The chart points are read from the *exact SVG coordinates* (no image digitising), with axis maps from the tick labels
(energy $x$ 65 + 153.143 px/kW, $y$ 366 px at 150 Wh, 86.857 px per 100 Wh; temperature $y$ 366 px at 20 °C, 6.08 px/K;
runtime log axis 366 px at 100 s, 101.333 px per decade). Check: the page's printed values (208.3 Wh, 46.0 °C, 4 min at
3246 W; 456.5 Wh and 10 h 08 min at 45 W) are reproduced exactly.

== Heat (stage 1): from the energy balance
For runs that deliver about the full charge (P ≤ 1.7 kW), the energy shortfall against the C/10 run is the heat:
$ q = (E_"C/10" + H_"C/10" - E(P)) \/ t, quad I = Q \/ t $
*Correction 2026-12-18 (D117, review round 16, S04-1).* Until D116 the shortfall was taken against the C/10 run's
delivered energy alone, which omits that run's own heat $H_"C/10"$; the heat came out 11--33 % low (×1.18 at 100 kW,
4.05 → 4.78 kW). $H_"C/10"$ = 4.08 Wh is now taken from the law itself at the C/10 current (13.9 A, extrapolated below
the fitted range) and iterated to self-consistency (`fit_cell_heat`; same in `family_priors.heat_points`). Effect on the
loop (all cases rerun, `run_all.sh`): every case still closes with the default models; sizing-point chiller margin
14.2 → 10.9 %; the pessimistic stack exceeds the 52 °C core limit at a steady 100 kW / 40 °C (weakest gap 54.4 °C),
which the user chose to disclose rather than resize (steps.md D117). Values below are the corrected fit.
*Correction 2026-12-19 (D119, review round 19, finding A1).* The law is fitted to the run-average heat of discharges
that self-heat from 25 °C to a 33--60 °C surface, so it is already a warm-cell law. Until D118 `Cell.heat` still
multiplied it by the Arrhenius factor, which credited a second warm-cell reduction (× 0.83 at the 33 °C loop cell).
`Cell.rfac` is now $max(1, exp(E_a\/R (1\/T - 1\/298.15)))$: no credit above 25 °C, on the heat and on R0/R1
(stage 2 refitted with the same factor); below 25 °C the factor > 1 stays. Clamping only the heat was rejected: the
stage-2 fit then drifts to R0 + R1 = 2.17 mΩ and the cold-start pack cannot deliver 59 kW at −20 °C. Effect (chain
rerun, `run_all.sh`): pack heat 1.82 → 2.17 kW (55 kW), 4.78 → 5.60 kW (100 kW), 9.16 → 10.52 kW (150 kW);
sizing-point chiller margin 10.9 → 7.7 %, $W_"aux"$ 3384 → 3699 W, $T_j$ 74.9 → 76.6 °C; all six drive cases still
close with the default models; the cold start no longer derates (101 kW at −20 °C). Cross-checked in a scratch copy
(review X3, option iii).
Seven points, 70--563 A. A pure $I^2 R$ does not fit ($q\/I$ is not proportional to $I$). Three forms were fitted:
#figure(
  table(columns: (1.2fr, 1.6fr, 1fr),
    [Form], [Parameters], [Max deviation],
    [*$R_h I^2 + b I "asinh"(I\/I_0)$* (ohmic + Butler--Volmer)], [$R_h$ 0.0857 mΩ, $b$ 71.8 mV, $I_0$ 35.0 A], [*1.2 %*],
    [$k I^n$], [refit with D117 (`open_items_model.json`)], [8.7 %],
    [$u I + R I^2$], [refit with D117], [23.8 %],
  ),
  caption: [Heat-law forms on the energy-balance points; the first is the model.],
) <tab-heatforms>
Temperature: × $max(1, exp(E_a\/R (1\/T - 1\/298.15)))$ (D119: no credit above 25 °C), $E_a$ 20.4 kJ/mol (from the −20/25 °C DCIR ratio of Wu 2021 used in
`calc/phase1/total_design_deprecated/power_chain.py`; not fitted, all runs start at 25 °C). Pack: 200 cells in series.

== Thermal path: cell → oil (UA)
<cm-batt-ua>
Each cell sits between two 2 mm oil gaps (4 × 51 gaps, laminar). The path used by the transient models
(`calc/phase2/total_design/p150_duration_model.py`; the steady loop only needs the heat):
- *Oil film:* fully developed laminar flow between plates, $"Nu"$ = 7.54 on $D_h$ = 2 × gap = 4 mm, AC-110 $k$ at 35 °C →
  $h$ = 257 W/m²K; wetted area 2 faces × 0.429 × 0.126 m × 200 cells = 21.6 m² → *$U A_"film"$ = 5.55 kW/K*.
- *Cell conduction:* half thickness $L$ = 10 mm, $k_perp$ = 1.15 W/mK, uniform heat. To the mean cell temperature the slab
  adds $L\/(3 k)$ per unit area → *$U A$ surface + film = 3.18 kW/K per pack (15.9 W/K per cell)*; to the core it adds the
  centre-to-mean rise $q''' L^2 \/ (6 k)$ → *$U A_"core"$ = 2.62 kW/K per pack (13.1 W/K per cell)*.
- *Split:* the film is about half of the core-to-oil resistance (0.18 of 0.38 mK/W per pack), conduction in the cell the
  other half. Cell time constant $m c_p \/ U A$ = 221 s ($C_"pack"$ = 704.3 kJ/K, 2.48 kg/cell, D107; 223 s at 2.50 kg).
- *At 100 kW* (5.60 kW pack heat) the core runs ≈ 1.5 K above the local oil, the mean ≈ 1.3 K. The battery limits in the loop
  are therefore set by the oil temperature (30 °C inlet target), not by the cell's internal path.

== Voltage and bench thermal (stage 2, heat fixed)
OCV(SOC) − R0 − R1‖C1 (generic LFP OCV shape, shifted by a fitted $d V$) and a two-node cell (core/surface, half the heat
capacity each, $R_c$ between them, $h A$ to 25 °C air), fitted by Nelder--Mead in log space to energy, runtime and surface
temperature of all runs (the 2.5 V cutoff makes the residuals step-like, which stops gradient methods).

Result (D119 refit): $R_0$ 0.158 mΩ, $R_1$ 0.724 mΩ, $tau$ 222 s, $d V$ +1.3 mV, $h A$ 0.933 W/K, $R_c$ 0.116 K/W; energy NRMSE 3.3 % (max 28.6 Wh), surface temperature RMSE 2.0 K (max 4.3 K), runtime NRMSE 0.9 %. The voltage branch sets the pack current in the loop; *the heat comes from stage 1 only*. Single-resistance models
could not fit: the voltage-drop (polarisation) resistance is larger than the part that appears as surface heat.

== Conservatism check
- Against the energy balance: −0.5 to *+1.2 %* (@fig-cm b).
- Independent lower bound: the surface rise in an adiabatic cell, $q >= m c Delta T_s \/ t$ (the surface is colder than the
  mean, heat to air ignored). The model lies *1.22--1.99 ×* above it at every point.
- Against the prototype basis $1.25 times 0.65$ mΩ: the model is *higher below 271 A* per cell, which covers most drive
  currents (86--266 A); above it the model is lower (fast charge, @cm-safety).
- Method bias: the shortfall also contains energy left in the cell when a run stops early, which counts as "heat" and
  over-predicts it; assigning $I = Q\/t$ assumes the full charge. Both are small below ≈ 1.3 kW (≥ 93 % delivered).
- *Arrhenius credit (removed in D119):* until D118 the term credited warm cells beyond the 25 °C data (× 0.828 at 32 °C,
  −17 %). Since D119 the factor is ≥ 1 (1.000 at 32 °C), so the default has no credit; the pessimistic set adds 10 %.
- *Not covered:* currents above 563 A (the 4.8 C charge, 662 A, is 18 % beyond) and the charge direction (Batemo charge
  data are only in its paid tier, B21).
- *Family check (P5, 12-02):* fitted on the lower 3/4 of the current range, the same heat law predicts the top points of
  both BYD Blade cells (LFP) within 3 % at 1.3--1.5 × extrapolation; single-resistance forms miss by 17--39 %. The
  662 A extrapolation (× 1.18) is therefore expected within ≈ 3 %, inside the pessimistic × 1.10. For an NMC 4680 the
  same law under-predicts by up to 19 %: the form does not carry across chemistries.

= Chiller: Valeo battery-chiller class, 12 kW glycol rating
<cm-chiller>
== Model and calibration, step by step
+ Geometry: Valeo plate 132.8 × 62 mm → flow length 0.105 m, width 0.050 m (ASSUMED within the outline); 0.4 mm Al plate,
  chevron 60°, enlargement 1.17, ports 16 mm.
+ AC-110 side: Martin (1996) chevron correlation (as `calc/phase1/total_design_deprecated/fc_hx_sizing.py`), $"Nu" = 0.122 "Pr"^(1\/3)(xi "Re"^2 sin 2 phi)^(0.374)$.
  Refrigerant side: evaporating R-1234yf at $T_"evap"$, $h$ 3000 W/m²K (ASSUMED, BPHE range 2000--5000).
+ $epsilon = 1 - e^(-"NTU")$ (refrigerant at constant temperature); $Q = epsilon C (T_"in" - T_"evap")$; $Delta p$ = channel
  friction + 1.5 port velocity heads.
+ Calibration: plate count $N$ and gap so that WEG at 10 L/min, 35 °C inlet, $T_"evap"$ 5 °C gives the class rating and
  10 kPa (team survey 5--15 kPa). Class (D81): the smallest rating meeting the ≥ 6.5 kW AC-110 spec was 11 kW (9 → 5.57,
  10 → 6.08, 11 → 6.51 kW), then one more class: *12 kW → 49 plates, gap 0.60 mm* (the loop uses the equal-capacity 1.0 mm pack, 77 plates, since D98).
+ Compressor: COP $= eta_"II" T_e \/ (T_"amb" + 15 "K" - T_e)$, $eta_"II"$ = 0.445 from the old COP 3.5 / 2.5 at 25 / 40 °C.

== Conservatism check
*Not demonstrably conservative.* The capacity rests on a class mid-point and an assumed refrigerant-side $h$; at the sizing
point (100 kW / 40 °C) it exceeds the duty by *7.7 %* (9.31 vs 8.64 kW, @fig-cm e; 3 % with the radiator basis before D92). The WEG properties in
`calc/fluids.py` are constant 65 °C values (35 °C viscosity understated ≈ 2 ×), so the calibrated gap is on the small side and
the $Delta p$ on the high side. Safe use: capacity × 0.8 and $Delta p$ × 1.3 (pessimistic set) until Valeo states the AC-110
rating (B16). The 1.0 mm-gap pack (77 plates, 6.4 kPa, total design §7.1) was adopted in D98.

*Wall-viscosity ratio and Martin (1996) validity at low Re (2026-12-04, Co-chair M3, D107).* At the sizing point
($T_"in"$ 41.8 °C, 10 L/min, $T_"evap"$ 0 °C, 77 plates, 1.0 mm gap; `sensitivities_model.py` → `sensitivities_model.json`),
the AC-110 channel runs at *$"Re"$ = 11.6, $"Pr"$ = 166* (against $"Re"$ = 131 in the WEG calibration). Martin's chevron
correlation covers $"Re" approx 10$--$10^4$ (VDI Heat Atlas N6), so $"Re"$ = 11.6 sits at the extreme low end of its data while
its 0.374 exponent is steeper than laminar Lévêque $1\/3$. Solving the wall temperature $T_w approx 6.5$--$6.6$ °C
self-consistently ($mu \/ mu_w approx 0.44$):
- Sieder--Tate $(mu \/ mu_w)^(0.14)$ (factor 0.890 on $h$, oil film 72--75 % of resistance, $"NTU"$ 1.32 → 1.21): $Q_"max"$ drops *−4.2 %* (8.97 → *8.60 kW*), sizing margin *+6.3 %* (still closes);
- Martin's own $(mu \/ mu_w)^(1\/6)$ (factor 0.870): $Q_"max"$ drops *−5.0 %* (8.97 → *8.52 kW*), sizing margin *+5.3 %* (still closes);
- pure flat-plate laminar Lévêque with $(mu \/ mu_w)^(0.14)$ (zero chevron enhancement, lower bound): $Q_"max"$ = 6.78 kW (−24.4 %, 16.2 % short).
The wall-viscosity effect is a known negative bias of 4--5 % on $Q_"max"$ (still well inside the pessimistic × 0.8), so the default model's 10.9 % sizing margin is ≈ 5--6 % after wall-viscosity correction.

*Compressor COP against measured data (D95).* Song et al. 2023 (`refs/Song_2023_Energies_EV-heat-pump-R1234yf-COP.pdf`,
§3.3--3.4) measured an R1234yf EV heat pump with a coolant-cooled condenser at 50 % compressor load. Its system COP
includes the fans. Condenser coolant temperature is taken as $T_"amb"$:

#table(columns: 4,
  [Sink], [Model ($T_e$ 5 °C)], [Song, cabin mode], [Song, battery-chiller mode],
  [20 °C], [4.12], [3.52], [4.20],
  [30 °C], [3.09], [3.05], [3.87],
  [40 °C], [*2.47*], [*2.01*], [*inoperable*],
)

The model agrees at 20--30 °C and is about 20 % high at a 40 °C sink. The pessimistic set therefore multiplies the
COP by 0.8 (instance attribute; `model_conservatism.py` prints the comparison). In the battery-chiller mode the measured
system could not run at all with 40 °C coolant ([O25]). Our 40 °C cases rely on the chiller, so refrigerant-side
capacity at ≈ 55 °C condensing is a risk the heat-exchanger model does not see. A compressor map is requested (C7).

= Radiator: HYDAC OK-ELD 4.5
<cm-rad>
*Model since D92 (12-02, P4 of the family checks):* `radiator_ua(V)` = *384 (V/10)^0.329 W/K* on the loop basis
($T_"out" = T_"amb" + (T_"in" - T_"amb") e^(-U A \/ C)$), fitted in `component_models.fit_radiator_ua()`.
- *Why it changed:* the prototype value, 300 W/K at 10 L/min (D52), came from 7.27 kW at 10 L/min on the HYDAC chart. That
  point lies on the OK-ELD 4 curve: the OK-ELD 4.5 curve starts at 10.8 L/min (8.43 kW). The 4.5 points at 12--30 L/min
  were read correctly.
- *Data:* all sizes 2--6 of the catalogue chart (embedded image, red-curve pixels, 203 points, ΔT 40 K, ±5 %) and each
  size's fan air flow (910--5020 m³/h) from the same catalogue.
- *Model:* cross-flow ε-NTU (both fluids unmixed) with the real air capacity rate; $1\/U A = 1\/(A V^m) + 1\/B_"air"$, one
  oil-side exponent $m$ for the family and $A$, $B_"air"$ per size: 1.6 % rms ($m$ 0.76 at 0.8 × rated air flow).
- *Moved to AC-110 at its lower bound:* the oil-side regime is not stated, so the oil side gets no viscosity credit
  (thermally developing laminar flow, $h prop k^(2\/3) (rho c_p)^(1\/3)$: × 1.06 over the test oil), and the air fraction
  (0.6 / 0.8 / 1.0 × rated) that gives the least $U A$ is taken. Result 323 / 359 / 386 / 406 W/K at 6 / 8 / 10 / 12 L/min
  (power-law fit within 0.7 %). The other bound (oil side ∝ Re#super[m] Pr#super[1/3]) is 25--40 % higher.
- *Conservative:* yes, by construction (both unknowns at their low end); × 0.9 more in the pessimistic set. A HYDAC
  calculation run in a 4--5 cSt oil is requested (B22).

= Pumps
<cm-pumps>
== Concentric 200 e-OP (drive pump and boost pump)
=== D111 (12-04): fit to the data-sheet chart
<cm-pump-d111>
*Change.* The data sheet (p. 1) prints a chart "Flow vs deltaP, Shell Spirax S6 95 [°C]" with curves at 1000--3500 rpm;
the earlier model used only the 10 L/min / 2 bar specification point with an assumed speed and $eta_v$. The chart is now
digitised (`calc/phase2/component_remodel/digitise_concentric200.py`, 138 points, 0.6--5.0 bar) and `concentric200()` fits
*$D$ = 3.55 cm³/rev* (was 3.17), *$K_s$ = 7.21 · 10⁻¹³ m³*: RMSE 0.10 L/min, max 0.24 L/min, $R^2$ 0.999. ASSUMED: chart-oil
viscosity, ATF class 35 / 7.0 cSt at 40 / 100 °C → 7.7 cSt at 95 °C, 800 kg/m³ (grade not given, B24). Slip exponent 0.66 and
torque law (Schumacher 2024) unchanged. The chart gives 11.0 L/min at 3500 rpm / 2 bar (specification point: 10 L/min, speed
not stated).
New values: P1 about 2900 rpm in every drive case (≤ 2909 rpm), pessimistic ≤ 3000 rpm; cold point 2453 rpm, 136 W;
displacement needed 2.93 (drive) / 2.47 cm³/rev (cold). B19 resolved; B24 (chart-oil grade) open. Numbers quoted in the
family check (@cm-fam-pump) that start from the single spec point are the earlier record.

*Model since D93 (12-02; family checks, @cm-fam-pump).* The slip law and the torque come from a measured
automotive electric gerotor pump (Schumacher et al. 2024, 1.4 cm³/rev, 30--110 °C, 1000--5000 rpm, read from the PDF
vector paths):
- *Slip* $dot(V)_"slip" = K_s Delta p \/ mu_"ref" (mu_"ref" \/ mu)^(0.66)$: the measured slip does not depend on speed
  (±5 %) and grows with $mu^(-0.66)$, not $mu^(-1)$. The exponent changes by ±0.01 over the plausible test-oil grades.
- *Torque* (Wilson form): $T = D_"rad" Delta p + C_v mu omega D_"rad" + T_f$, fitted to the 20 measured efficiency points
  (15 % rms): $C_v$ = 1.51 · 10⁴, and a constant loss that is either Coulomb friction ($0.219 D_"rad" Delta p$ at 5 bar) or
  a constant torque (0.0244 N m, scaled with displacement). One pressure cannot separate the two; the default takes half
  of each, the pessimistic set both in full.
- $P_"el" = T omega \/ eta_"mc"$, motor + controller 0.80 (ASSUMED; Concentric states none).

Effect against the D62 model (laminar slip, $eta_"hmd"$ 0.60): less speed in a thin oil (normal point 3396 instead of
3563 rpm at 40 °C) and about twice the electrical power at low $Delta p$ (33 instead of 16 W at 51 kPa; $eta_"hm"$ 0.35),
86 W at −20 °C. Conservative? *Partly*: the torque transfer from a 1.4 to a 3.2 cm³/rev pump is a size scaling, and
$eta_v$ and the spec speed remain assumptions. Pessimistic set: slip × 1.5, both friction readings in full, $eta_"mc"$
0.75. AC-110 flow and current data requested (B24). `fit_pd_pump` refits $D$ and $K_s$ (laminar form) from bench data.

== MAHLE eP80 (fast-charge pump, Track 1)
Centrifugal, $Delta p = a_0 s^2 + a_1 s dot(V) + a_2 dot(V)^2$ fitted to the Pierburg CWA400 curve (chart points + printed
150 L/min @ 0.85 bar, 220 @ 0.55), scaled to the eP80 platform (max 2 bar, max 235 L/min); efficiency parabola from the
CWA400 point (0.48). *Viscosity correction since D93:* ANSI/HI 9.6.7 (B parameter at the speed-scaled best-efficiency
point, top speed 5900 rpm assumed): at 120 L/min, 187 kPa, AC-110 at 30 °C, B = 3.3, so the pump needs 99 % speed and
*953 W* (825 W without the correction) against an 800 W platform (@fig-cm d shows the water curve). Lowest-confidence
model (shape borrowed).

= Safety check: the whole loop with every model pessimistic
<cm-safety>
`calc/phase2/component_remodel/model_conservatism.py` (`apply_pessimistic()`) applies all of these at once and reruns the loop (boost, split and chiller as in the total
design): motor loss at the Remy level (× 1.81 / 1.344 = × 1.344; outside map A at least the extrapolated map-A fit; at the default shaft power since 12-20, see @cm-1220); inverter $R_"DS(on)"$ × 1.345 and switching energy × 1.3; battery
heat × 1.10 with no Arrhenius credit above 25 °C; chiller capacity × 0.8 and $Delta p$ × 1.3; compressor COP × 0.8 (D95);
AC-110 viscosity × 1.12 (D96, [O26]); radiator $U A$ × 0.9; pump slip × 1.5, both friction readings in full and motor + controller 0.75.

#figure(
  table(columns: (1fr, 0.9fr, 0.9fr, 0.8fr, 0.8fr, 1fr, 1.4fr),
    [Case], [Loop heat [kW] (default)], [Aux [W] (default)], [$T_j$ [°C] (default)], [Motor out [°C]], [At 30 °C battery inlet], [Battery inlet it can hold, with $T_j$ / motor out],
    [55 kW, 25 °C], [8.88 (6.92)], [596 (172)], [56.9 (52.3)], [61.4], [closes], [30.0 °C],
    [55 kW, 40 °C], [8.88 (6.92)], [2878 (1536)], [55.6 (49.5)], [59.6], [closes], [30.0 °C],
    [100 kW, 25 °C], [21.60 (16.45)], [3540 (1111)], [93.0 (78.5)], [99.7], [short 0.49 kW], [*32.0 °C*, 95 / 99.7 °C],
    [100 kW, 40 °C], [21.60 (16.45)], [6351 (3699)], [93.0 (76.6)], [99.7], [short 3.17 kW], [*41.5 °C*, 105 / 99.7 °C],
    [150 kW, 25 °C], [26.39#super[a] (18.35)], [4096#super[a] (1106)], [136.9#super[a] (101.7)], [≥ 107.8], [no state], [none: motor outlet ≥ 107.8 °C at every split],
    [150 kW, 40 °C], [26.39#super[a] (18.34)], [7326#super[a] (3606)], [136.9#super[a] (101.4)], [≥ 107.8], [no state], [none],
  ),
  caption: [Pessimistic set through the whole loop (`results/phase2/component_remodel/model_conservatism.json`), at the default shaft power (12-20, @cm-1220: $P_"ac"$ 56.5 / 103.9 / 156.8 kW). #super[a] No split meets the motor limits; values of the coolest-motor state with the chiller and motor-outlet limits relaxed (`pessimistic_unclosed`; 2.58 / 5.64 kW chiller shortfall). Before 12-20: the loop heat rose 24--29 % (values refreshed to D119, 2026-12-19). The COP × 0.8 (D95) adds 0.1--1.2 kW of auxiliary power; the viscosity × 1.12 (D96) adds ≤ 0.06 kW, raises the held battery inlet by 0.5 K at 100 kW / 40 °C and 150 kW / 25 °C. Rerun 12-03 with the 1.0 mm chiller (D98: held inlet 0.5 K lower again) and without the 20 L/min turbo cases (D99); rerun after the D103 motor refit (held inlet at 100 kW / 40 °C 36.5 → 38.0 °C; 150 kW / 25 °C held 31.5 °C before) and 12-04 D107 (consistent $Q_"inv"$ and flow-dependent $f_"wc"$).],
) <tab-pess>

*What is safe to conclude.*
+ *Cell core in the held states (D106/D107, 12-04):* `pessimistic_hold` stores it (`p150_duration_model.cell_core`: pack-mean
  cell / cell at the oil outlet / that cell in the weakest gap, oil rise ÷ $f_"wc"(V_"bat")$ from the manifold Monte Carlo p5):
  55 kW 33.9 / 36.8 / 37.3 °C (25 °C) and 33.3 / 35.6 / 36.0 °C (40 °C);
  100 kW / 25 °C (held inlet 32.0 °C, 18 L/min, $f_"wc"$ 0.923) 40.7 / 46.8 / 47.8 °C; 100 kW / 40 °C (held inlet 41.5 °C, 19.5 L/min, $f_"wc"$ 0.925)
  *49.6 / 55.3 / 56.2 °C*, i.e. 4.2 K *above* the 52 °C operating limit (disclosed, D117; was 1.7 K before 12-20). P1 speed (D111) is 2947 rpm at held 100 kW / 25 °C (2985 rpm at the warm suction) and 2995 rpm at held 100 kW / 40 °C (3037 rpm): under the 3500 rpm limit.
+ *Continuous driving (55 kW) is safe even when every model is pessimistic*: the 30 °C target holds at 25 and 40 °C; at
  25 °C it holds at 100 kW only at a 32.0 °C inlet (0.49 kW short at 30 °C).
+ *100 kW, held as steady state, stays inside the $T_j$ and motor-outlet limits but not the cell limit*: $T_j$ 105 °C (target 150 °C), motor outlet 99.7 °C (≤ 100 °C, the limit that now binds the held inlet), but the weakest-gap cell core reaches 56.2 °C at 40 °C against our 52 °C limit from the USABC operating-environment maximum (design limit 65 °C core); battery inlet held 32.0 / 41.5 °C.
+ *150 kW* has no state at 25 or 40 °C under the pessimistic set (12-20): even at the 30 °C target the coolest split leaves
  the motor outlet at 107.8 °C. It is a time-limited event (DOE peak 30 s, motor 60 s); the pessimistic 60 s transient
  keeps the cell core ≤ 35.4 °C but the motor outlet reaches 107.5--109.0 °C (over the 100 °C surrogate) and $T_j$ 138.8 °C
  (149.5--161.2 °C with the CFD allowance, @cm-1220).
+ *Not safe to claim:* that the 30 °C battery-inlet target holds above 55 kW in the worst case, or that the 52 °C cell limit holds at 100 kW / 40 °C, or that 150 kW
  can run indefinitely at any ambient. Any conclusion of that kind must be checked with the pessimistic set.

== Review 1220 change (2026-12-20): pessimistic motor, $T_j$ band, battery-inlet target
<cm-1220>
*Change (C1, user decision Q2).* Two errors made the pessimistic motor milder than stated. (1) `loop_model.motor` solves
$P_"mech" = P_"ac" - P_"loss"$ at fixed $P_"ac"$, so the larger pessimistic loss lowered the shaft power (100 kW: 86.97 instead
of 90.01 kW) and raised the loss only × 1.304. Now a variant motor keeps the default motor's shaft power
(`loop_model.case_of`: $P_"ac"$ and the battery heat basis grow by the extra loss; inverter and battery see the extra power).
(2) Map A ends at 7875 rpm / 64 N m, so at 8133 rpm (100 and 150 kW) the median factor is carried outside its data. The
pessimistic motor (`model_conservatism.PessMotor`, on the instance) now takes $max("default" times 1.344, "map-A fit")$
outside map A's envelope (extrapolated map-A fit; inside map A the factor alone). Pessimistic motor heat 5.88 / 13.85 /
21.38 kW at 55 / 100 / 150 kW (was 5.74 / 13.03 / 18.98), $P_"ac"$ 56.5 / 103.9 / 156.8 kW. `p150_duration_model.p150_start`
now takes $P_"ac"$ from `case_of` as well.

*Effect on the safety check.* 55 kW unchanged in substance. 100 kW: held inlet 30.5 → 32.0 °C (25 °C) and 39.5 → 41.5 °C
(40 °C), weakest-gap core 45.4 → 47.8 and 53.7 → 56.2 °C (+4.2 K over 52 °C); the motor outlet (99.7 °C) now binds.
150 kW: no state at all (motor outlet ≥ 107.8 °C); 60 s transient motor outlet 107.5--109.0 °C (was 99.5--100.8), $T_j$
max 137.1 / 138.8 °C (was 127.7 / 129.6). With the Lévêque chiller estimate (× 0.754 instead of × 0.8,
`pessimistic_hold_leveque`) the held inlets are 33.5 °C (core 48.9 °C) and 43.0 °C (core 57.3 °C).

*$T_j$ band at 150 kW (C2).* The one-sided CFD allowance, true $theta_j = (theta_"law" + 1.1 "K") \/ (1 - d)$ with
$d$ = 0.085--0.17 (inverter CFD appendix; +1.1 K law gap at 150 kW, `p150_tj_cfd_band`), applied to the pessimistic
150 kW states: coolest-motor steady state 136.9 → 147.6--159.2 °C; 60 s transient peak 138.8 → 149.5--161.2 °C (25 °C)
and 137.1 → 147.8--159.4 °C (40 °C). The top of the band passes the 150 °C $T_"vj,op"$ by up to 11 K and stays 14 K
below the 175 °C rating; the bottom is at the limit. 150 kW $T_j$ is therefore a disclosed limit case of the pessimistic set,
not a surviving statement. Levers: lower $f_"sw"$ during the pulse (switching and recovery ≈ 47 % of the 150 kW loss at 10 kHz)
or a lower inverter inlet.

*Battery-inlet target sweep (Q1, user decision).* `sensitivities_model.t_bin_sweep` at 100 kW / 40 °C:

#figure(
  table(columns: (0.8fr, 0.8fr, 1.2fr, 0.9fr, 0.9fr, 1fr, 0.7fr),
    [Target [°C]], [$W_"aux"$ [W]], [Chiller duty / capacity [kW] (margin)], [Motor out [°C]], [$T_j$ [°C]], [Weakest-gap core [°C]], [Closes],
    [30], [3699], [8.64 / 9.31 (+7.7 %)], [82.5], [76.6], [43.5], [yes],
    [33], [3034], [8.11 / 9.97 (+22.9 %)], [85.3], [79.9], [46.5], [yes],
    [35], [2633], [7.75 / 10.41 (+34.3 %)], [87.2], [82.1], [48.5], [yes],
    [38], [2091], [7.21 / 11.07 (+53.6 %)], [90.1], [85.4], [51.4], [yes],
  ),
  caption: [Default models. Under the pessimistic set no target from 30 to 38 °C closes (shortfall 3.17 / 2.34 / 1.86 / 0.95 kW); the loop holds 41.5 °C at best ($W_"aux"$ 5489 W, motor out 99.7 °C, $T_j$ 105 °C, core 56.2 °C), so the target sweep moves nothing there.],
) <tab-tbin>

Raising the target trades auxiliary power (−43 % at 38 °C) against cell temperature: the 52 °C core limit is reached near
38 °C with the default models. Everything quoted with the 30 °C target (7.7 % margin, 3.70 kW aux) holds only with the
default models and without the cabin A/C load.

*Smaller fixes in the same session.* $f_"sw"$ table at the 34.1 °C 150 kW loop inlet (was 32.7 °C): 20 kHz gives
$T_j$ 143.5 °C, the 150 °C target is reached at 21.5 kHz; flat-channel Lévêque estimate ($D_h = 2B$, no area
enlargement) 5.88 kW, −36.9 %, the lower bound (the 7.02 kW value keeps the chevron $D_h$ and area); Martin's ξ basis
(Focke, vortices from Re ≈ 20) does not reach the AC-110 Re 11--14; $E_a$ is from an EIS ($R_Omega + R_"ct"$) ratio;
LG-E63B (2 plateau points) is no longer fitted with the 3-parameter law; panel (f) of the validation figure uses dots.

*Opens / closes.* Closes review items C1, C2, Q1. Opens: the 150 kW pessimistic motor outlet and $T_j$ band (disclosed limit
cases), and a motor loss at 8133 rpm measured or from a map that reaches it.

= Family checks: what one datasheet does not state
<cm-family>
The default models in the sections above come from one datasheet per part. This section checks what such a datasheet leaves out against the product family and physics, and records the model changes that followed (D92, D93; checked by the user 12-02).

- Code: `calc/phase2/component_remodel/family_priors.py` → `results/phase2/component_remodel/family_priors.json` (run log `family_priors.log`).
- Figure: `tools/phase2/component_remodel/make_family_figs.py` → `fp_family.png`.

== Why, and the rule used
<cm-fam-rule>

Each selected part has one datasheet, and that sheet leaves out values the loop needs: the pump's slip in a thin oil, the radiator below its lowest catalogue flow and in AC-110, the chiller's refrigerant side, the battery heat above the tested current, and AC-110 below 0 °C. A black-box learner (neural net or Gaussian process) cannot recover these from one to three points. What can supply them:

1. *a physical law* that has the right form, so it extrapolates (Walther, Poiseuille slip, Wilson torque, Nu \~ Re^m Pr^1/3 or Lévêque, Cooper boiling, HI 9.6.7);
2. *family members* of the same product type that do publish the missing curve; the law is fitted on them, and its parameter or its error is carried over to our part;
3. *a hold-out check*: fit on part of the data, predict the rest, and report the error as the band for our extrapolation.

Rule: fit no more parameters than there are independent data points. Everything else comes from (1) or (2) and is stated as an assumption.

#figure(image("fp_family.png", width: 100%),
  caption: [ (a) Walther hold-out errors. (b) Gerotor slip against viscosity. (c) HYDAC OK-ELD family, sizes 2–6, digitised. (d) Radiator UA used by the loop compared with the family estimate. (e) Chiller capacity against the refrigerant-side h. (f) Battery heat law, hold-out test.],
) <fig-f1>

== AC-110 viscosity (Walther, ASTM D341)
<cm-fam-ac110>

*Family:* all five AmpCool AC-1XX grades (TDS, 0/40/100 °C). Walther is fitted through 40 and 100 °C and used to predict 0 °C, a point the fit never sees:

#table(columns: 4,
  [Grade], [ν(0 °C) datasheet], [Walther 40/100 prediction], [Error], [AC-110], [41.10 cSt], [43.10], [+4.9 %], [AC-120], [109.4], [109.4], [−0.0 %], [AC-122], [18.99], [19.08], [+0.5 %], [AC-130], [288.0], [290.8], [+1.0 %], [AC-140], [794.6], [813.2], [+2.3 %],
)

Every error is on the high side, and AC-110 has the largest (+4.9 %).

Further below the fit range:

- *PAO 6* (ExxonMobil SpectraSyn 6 sheet, typical values 31.0 / 5.8 / 7800 cSt at 40 / 100 / −40 °C): Walther from 40/100 predicts 16 344 cSt at −40 °C, *+110 %*. 80 K below the fit range, the 40/100 extrapolation can be off by a factor of two.
- *PAO 2* (ExxonMobil SpectraSyn 2 PDS 07/2019, ASTM D445: 5.0 / 1.7 / 252 cSt, D95; the Palmer Holland listing agreed): exact match at −40 °C.
- *PAO 4* (SpectraSyn 4 PDS 07/2019: 19.0 / 4.1 / 2900 cSt, D95): Walther predicts 6499 cSt, *+124 %*.
- For this fluid class the 40/100 extrapolation is therefore exact or too viscous at the cold end, never too thin. (The PDS refuse scripted download; browser copies are requested, `request.md` D.)
- *AC-110 at 70 °C* (inside the operating range, D95): the 40/100 fit gives 3.80 cSt against 4.34 cSt in Kemerli & Moreno 2025 Table 1 (μ 0.0034 Pa s, ρ 783 kg/m³), *−12.5 %*, and against 3.98 cSt in NREL slides 89404 (−5 %, read from a search excerpt only). The Kemerli value is not a measurement: the paper took the datasheet values and interpolated them to 70 °C (log-linear between 40 and 100 °C gives 3.36 mPa s, printed 0.0034), so the −12.5 % is the gap between two readings of the same datasheet, not a hold-out; no measured viscosity inside the operating window is available (PR5 review, 12-05). Near the 60--70 °C operating point the model may therefore read up to 5--12.5 % thin, so laminar Δp as much low ([O26]). Covered, all but about 2 %, since D96 by AC-110 viscosity × 1.12 in the pessimistic set; the supplier table (C1) can replace it.

*AC-110 at cold start*, from three ways of using the data:

#table(columns: 4,
  [Fit], [−30 °C], [−20 °C], [−10 °C], [40/100 (current `fluids.py`)], [423 cSt], [170], [80.3], [0/40 (the two nearest points)], [368], [154], [74.9], [0/40/100 least squares], [388], [159], [76.4],
)

*Reading.*

- The current model over-predicts the cold viscosity: +4.9 % at 0 °C, and about +7–10 % at −20 °C compared with the fits that use the 0 °C point. The PAO 6 case shows the real value could be lower still.
- In the cold-start model this direction is conservative for pump work and warm-up, because a thicker oil means more work and a lower h. It is slightly non-conservative only for PD-pump slip, which is negligible at −20 °C.
- The other properties need no family correction. k and c\_p are linear between 0 and 100 °C in every grade: the middle point deviates by at most 0.06 % (k) and 0.26 % (c\_p).

*Adopted (P1, D93):* for T < 40 °C the Walther line now runs through the 0 and 40 °C datasheet points (40/100 °C above), so it is exact at all three datasheet points (`calc/fluids.py`; −20 °C: 154 cSt). Keep the request to the supplier for measured −20/−30 °C values (B5).

== Drive pump, Concentric 200 (positive displacement, gerotor)
<cm-fam-pump>

*What the datasheet leaves open:* one point (10 L/min at 2 bar, Spirax S6, speed and oil temperature not given). The model assumes η\_v 0.90 at 3500 rpm, a 35 cSt test oil, laminar slip ∝ 1/μ and η\_hmd 0.60.

*Family evidence*

- *Schumacher et al. 2024* (Appl. Sci. 14, 6723; open access; now in `refs/Schumacher_2024_ApplSci_gerotor-eop-cold-start.pdf`): a measured automotive electric gerotor pump. It has 1.4 cm³/rev, a 7/8-tooth gear set, gaps of 0.06 mm between the gears, 0.1 mm radial and 0.04 mm axial. It was tested at 5 bar, 30/60/90/110 °C and 1000–5000 rpm. Fig. 7 (flow and overall efficiency) was read *from the PDF's vector paths*, which gives exact values; nothing was read by eye.
- *EMP OP40/OP80/OP3530* (EMP is Concentric's e-pump brand): theoretical displacement and maximum flow → volumetric efficiency at maximum flow of 0.94–0.96 (OP40, OP3530) and 0.78 (OP80). The pressure at that flow is not stated.

*Findings*

1. *Slip does not depend on speed.* At each temperature the slip (theoretical minus measured flow) varies by only 3–5 % over 1000–5000 rpm: 0.28 / 0.56 / 1.04 / 1.28 L/min at 30 / 60 / 90 / 110 °C. This supports the model's form Q = D n − Q\_slip(Δp, μ).
2. *Slip ∝ $mu^(-0.66)$, not $mu^(-1.)$* The paper does not name its oil. Taking the paper's "standard lubricating oil" (about 5000 cSt at −30 °C and 10 cSt at 100 °C) gives an exponent of *0.66*. It changes by only ±0.01 when the 100 °C viscosity is moved to 8 or 12 cSt, so the result does not hinge on that assumption. The model's laminar 1/μ overstates how much slip grows in a thin oil (#ref(<fig-f1>) b), which makes the model pessimistic for AC-110.
3. *η\_v at the spec point.* With the same absolute gaps, Poiseuille slip (b δ³ / 12 μ l) does not depend on pump size. The Schumacher slip moved to 2 bar and 35 cSt gives η\_v ≈ 0.98 at the Concentric spec point, against the model's 0.90. The family bounds the model's η\_v from the optimistic side only if the Concentric gaps are as tight as SHW's. The EMP ratings (0.94–0.96) lie in between.
4. *Hydro-mechanical efficiency is the weak assumption.*
   - Fitting the Wilson torque loss C\_v μ ω D + c₀ to the 20 measured points gives about 15 % rms. Torque losses are 31 % of the shaft torque on average at 5 bar.
   - Carried to the Concentric size (displacement ratio 2.26) and to AC-110, η\_hm comes out as follows. The two bounds differ in whether c₀ scales with Δp or is constant.

     | Point | η\_hm |
     |---|---|
     | spec, 2 bar | 0.57–0.70 |
     | turbo, 133 kPa | 0.42–0.57 |
     | normal, 51 kPa | 0.26–0.53 |
     | cold, −20 °C, 144 kPa | 0.20–0.23 |

   - With an ASSUMED motor and controller efficiency of 0.75–0.85, η\_hmd at the normal point is *0.20–0.45*. The model uses *0.60*, and the pessimistic set 0.45.
   - At low Δp the fixed friction dominates, so the model's pump electrical power at the normal point (about 16 W per pump) may really be 21–48 W.
   - This is small against the 0.25–3.7 kW auxiliary power, but it is the one pump number the family says is *optimistic*.

Loop operating points, model against family (AC-110 at 40 °C unless noted):

#table(columns: 3,
  [Point], [Model (a = 1): n, η\_v], [Family slip exponent (a = 0.66): n, η\_v], [normal 10 L/min, 51 kPa], [3563 rpm, 0.88], [3395 rpm, 0.93], [turbo 20 L/min, 133 kPa], [7371, 0.85], [6937, 0.91], [spec 10 L/min, 2 bar], [4760, 0.66], [4107, 0.77], [cold −20 °C, 6.2 L/min, 144 kPa], [2006, 0.97], [2043, 0.96],
)

*Reading.*

- On slip, the model is conservative (it needs more speed than the family predicts).
- On electrical power at low Δp, it is not.
- The normal point sits at the 3500 rpm limit under both assumptions, and the turbo point needs a larger displacement in every case (the turbo was dropped in D99). Both are already known (B19).

*Adopted (P2, D93):* slip ∝ $mu^(-0.66)$ and the Wilson torque model; the model form and its effect are in the Pumps section above.

== Fast-charge pump, MAHLE eP80 (centrifugal), in AC-110
<cm-fam-ep80>

*Missing:* any viscosity derating, which the model leaves out. The *Hydraulic Institute ANSI/HI 9.6.7* method gives one, from the B parameter of AC-110 at the model's best-efficiency point (160 L/min = 9.6 m³/h, 179 kPa = 22.3 m of AC-110; speed 4000–5900 rpm because the eP80 speed is not stated):

#table(columns: 4,
  [AC-110 temperature], [B], [Head factor C\_H], [Efficiency factor C\_η], [25 °C], [3.6–4.0], [0.97], [0.82–0.84], [40 °C], [2.8–3.1], [0.98–0.99], [0.88–0.89], [60 °C], [2.1–2.4], [0.99], [0.92–0.93],
)

Head is barely affected, but efficiency drops 7–18 %. The family's wire-to-water efficiencies range from 0.48 (CWA400, which the model uses) to 0.67 (Concentric 600 W eWP, if its 600 W is the electrical input). The eP80 is Track 1 fast charge only.

*Adopted (P3, D93):* the HI 9.6.7 correction is applied in `CentrifugalPump.power()`; Pumps section above.

== Radiator, HYDAC OK-ELD 4.5
<cm-fam-rad>

*Family:* all sizes of the same catalogue chart. Sizes 2–6 were digitised from the embedded chart image, 203 points; sizes 0–1.5 overlap and are too small. Each size's *fan air flow* comes from the catalogue's technical-data table (910–5020 m³/h).

Model, fitted to the whole family:

- cross-flow ε-NTU (both fluids unmixed) with the real air capacity rate;
- 1/UA = 1/(A V^m) + 1/B\_air;
- one oil-side exponent m shared by all sizes, plus A and B\_air per size.

Fit: rms 1.6 % with m = 0.76, taking the air through the core as 0.8 × the rated fan flow. With 0.6 / 1.0 × rated flow, m = 0.68 / 0.91 and rms 3.2 / 1.8 %.

*Finding 1, a reading error in the current basis (D52).*

- The current UA\_RAD = 300 W/K at 10 L/min comes from the value 7.27 kW at 10 L/min in `calc/phase1/cooling/radiator_catalogue.py`.
- In the chart, the *OK-ELD 4.5 curve starts at 10.8 L/min (8.43 kW)*. At 10 L/min only the *OK-ELD 4* curve is drawn, and it reads exactly 7.27 kW (#ref(<fig-f1>) c).
- The other OK-ELD 4.5 points of that script (12, 15, 20, 30 L/min: 8.78, 10.11, 12.11, 14.99 kW) are reproduced exactly. Only the 10 L/min point belongs to the smaller size.
- Through the family fit, the OK-ELD 4.5 gives *8.22–8.35 kW at 10 L/min*. On the same C\_air → ∞ basis as D52 that is *UA 377–391 W/K instead of 300* (+26–30 %).
- The flow exponent D66 took from 10 → 20 L/min (0.565) is affected the same way. The family fit gives a flatter 8 → 10 L/min slope (≈ 0.3).

*Finding 2, AC-110 instead of the test oil.* The oil-side h ratio depends on the flow regime inside the cooler, which the catalogue does not state, so two bounds:

- laminar, thermally developing flow (Lévêque, Nu \~ (Re Pr d/L)^1/3): viscosity drops out, ratio *1.06*;
- Re^m Pr^1/3 with the family m: ratio 2.0–2.4. The test oil is ASSUMED to be 20–30 cSt; the chart's Δp basis is 30 mm²/s.

On the loop's C\_air → ∞ basis, the AC-110 UA at 10 L/min is *386–396 W/K (laminar bound)* to 486–548 (other bound), and at 8 L/min 359–376 W/K, against the model's 300 and 264.

*What it changed (loop rerun at D92 with the family lower bound, 386 (V/10)^0.32 W/K; adopted as 384 (V/10)^0.329):*

#table(columns: 3,
  [Case], [Chiller duty], [Auxiliary power], [55 kW, 25 °C], [1.77 → 0.76 kW], [246 → 96 W], [55 kW, 40 °C], [4.38 → 4.10 kW], [1462 → 1322 W], [100 kW, 25 °C], [5.97 → 4.07 kW], [1315 → 748 W], [100 kW, 40 °C], [8.37 → 7.42 kW], [3721 → 2979 W],
)

At the chiller sizing point (100 kW, 40 °C), the margin of the 12 kW-class chiller grows from 3 % to about 16 %.

*Reading.*

- The prototype radiator model was conservative by at least 26–30 %, not by the "qualitative, thicker test oil" argument of the notes, but because of a curve mix-up at 10 L/min.
- Adopted as D92; the chiller class was kept at 12 kW because the pessimistic set still leaves 100 kW / 40 °C short of 30 °C.

*Adopted (P4, D92):* model and numbers in the Radiator section above; cooling report, dated D92 section.

== Chiller, refrigerant side (Valeo class)
<cm-fam-chiller>

*Missing:* the evaporating R1234yf h. The model ASSUMES 3000 W/m²K, the middle of the 2000–5000 BPHE range.

*Physics prior:* the Cooper (1984) nucleate-boiling correlation, which Longo (Int. J. Refrig. 35, 2012) found to reproduce R1234yf vaporisation in a BPHE. It is evaluated at the model's own heat flux, iterated:

#table(columns: 4,
  [Point], [Heat flux], [Cooper h], [Capacity / default], [10 L/min, 50 °C in, T\_evap 5 °C], [35.3 kW/m²], [4510 W/m²K], [1.074], [10 L/min, 50 °C in, T\_evap 0 °C], [39.1 kW/m²], [4550 W/m²K], [1.076], [6 L/min, 50.4 °C in, T\_evap 5 °C], [23.7 kW/m²], [3460 W/m²K], [1.017],
)

- Cooper describes the saturated-boiling zone only. A real evaporator also has a superheat zone with a low h, so the effective value is lower. With Cooper × 0.7 for that, the capacity factor is 0.97–1.01.
- Across the whole 2000–5000 range, the capacity moves only −10 to +9 %. The AC-110 side (Martin correlation, laminar, Re of order 100) dominates the resistance.

*Reading.* The assumed 3000 W/m²K is consistent with the physics prior and on the safe side by 0–7 %. The chiller's real uncertainty is the class calibration and the AC-110 side, not the refrigerant h. The pessimistic capacity × 0.8 covers more than this. No change proposed; B16 (a Valeo AC-110 rating) remains the item that would settle it.

== Battery heat law across cells (Batemo family)
<cm-fam-batt>

*Family:* the four Batemo Cell Explorer pages already in `refs/datasheets`. All are parsed with the same code, axes from each page's own tick labels. All use the same energy-balance heat and the same run selection: the energy plateau before the knee where runs start to end on the voltage or temperature limit. For the Blade 2.0 this reproduces the 7 points of `fit_cell_heat` exactly (to 563 A, fit max error 1.6 %).

*Hold-out test:* fit q = R\_h I² + b I asinh(I/I₀) on the lower 3/4 of the current range, predict the top points:

#table(columns: 6,
  [Cell], [Fitted to], [Predicted at], [Error, asinh law], [Error, I²R only], [Error, u I + R I²], [BYD Blade 2.0 (model cell, LFP)], [3.0 C], [×1.33 (4.0 C)], [*−2.9 %*], [+39 %], [+17 %], [BYD Blade C102F (LFP)], [1.5 C], [×1.5 (2.2 C)], [*−0.7 to +1.5 %*], [+24 to +30 %], [+14 to +19 %], [Tesla 4680 (NMC)], [1.5 C], [×1.3 (2.0 C)], [*−15 to −19 %*], [−15 to −19 %], [−11 to −15 %], [LG E63B (NMC)], [—], [—], [not usable: no energy plateau, runs end on the limit almost at once (2 points)], [], [],
)

*Reading.*

- For the two LFP Blade cells the heat-law form extrapolates ×1.3–1.5 within 3 %. That covers the Blade 2.0 gap from 563 A to the 662 A of the 4.8 C charge (×1.18).
- For an NMC 4680 the same form under-predicts by up to 19 %, so the form does not carry across chemistries.
- The single-resistance forms would have been 17–39 % off even within the LFP family. This supports the choice made in D77.

*Done (P5, D93):* state in the notes that heat-law extrapolation to 662 A carries a family error of about 3 % (LFP). The existing pessimistic × 1.10 covers it; no model change.

== Inverter loss model (datasheet part only; $T_j$ stays the CFD question)
<cm-fam-inv>

*Unstated values in the Infineon FS03MR12A6MA1B datasheet:*

- how the switching energy scales with DC voltage: chart at 600 V only, model ASSUMES E ∝ V^1.3;
- R\_DS(on) maximum at hot junction: published only at 25 °C, ×1.345 over typical;
- an independent check of the closed-form loss averages.

*Family:* four Wolfspeed 1200 V SiC half-bridge modules, now in `refs/datasheets/` (CAB400M12XM3, EAB450M12XM3, CAB525F12XM3, CAB760M12HM3). Each publishes E\_on + E\_off against drain current at *both 600 V and 800 V* (Figs. 11/12) under identical gate and stray-inductance conditions. The curves were read from the PDF vector paths, exact.

1. *Voltage exponent.* K\_V = ln(E₈₀₀/E₆₀₀)/ln(4/3) at 200–800 A:

   | Module | K\_V |
   |---|---|
   | EAB450 | 1.22–1.35 |
   | CAB525 | 1.21–1.36 |
   | CAB760 | 1.33–1.43 |
   | CAB400 | 2.16–2.30 (an outlier, same test conditions) |

   The model's 1.3 sits in the middle of the three consistent modules.
   - *Effect at our 650 V bus, 65 °C inlet:* over the whole family range 1.21–2.30, the 100 kW inverter heat moves only 882–929 W (model 886 W) and $T_j$ 103.9–105.9 °C. At 150 kW: 1752–1836 W, $T_j$ 140.5–144.0 °C.
   - The bus is only 8 % above the 600 V chart, so the exponent hardly matters.
   - It *would* matter on an 800 V bus: ×1.45 against ×1.94 on the switching energy.
2. *R\_DS(on) max/typ.* The family gives 1.30–1.42 at 25 °C (Infineon 1.345).
   - No maker in the family publishes a hot maximum either, so "max/typ at 25 °C applied at all temperatures" (pessimistic set) is the best available assumption, and its size is confirmed (P6 below).
3. *Closed-form vs brute-force averaging.* Losses were integrated over one fundamental period with the model's own device data: sine PWM, synchronous rectification, R\_DS(on)($T_j$, |i|) at every instant, E(|i|) at every carrier period.

   | Point | Conduction (closed form / numeric) | Switching (closed form / numeric) |
   |---|---|---|
   | 55 kW | 15.5 / 15.5 W | identical |
   | 100 kW | 56.5 / 56.9 W | identical |
   | 150 kW | 153.5 / 155.3 W (−1.2 %; R\_DS(on) taken at I\_pk/2) | identical |

   - The neglected dead-time diode conduction is 1.8 / 3.2 / 4.8 W per switch. This ASSUMES 0.5 µs dead time and a 4 V body-diode drop, i.e. 2–4 % of the switch loss.
   - *Together: the model is low by about 3–5 % at high power.* That is inside the pessimistic ×1.3 on switching energy and ×1.345 on R\_DS(on).
4. *No independent loss measurement for this module was found.*
   - Infineon's IPOSIM needs an account and an interactive run.
   - The only calorimetric study found (Pai et al., ASTESJ 3(1) 2018) is for a Si-IGBT / SiC-diode HybridPACK Drive. It only states that behavioural loss models agree with calorimetry within about 5 %, with no numbers in the text.
   - An IPOSIM run for FS03MR12A6MA1B at 650 V, 10 kHz, 100 and 150 kW would close this item (B23).

*Reading.*

- The inverter's datasheet part needs no change.
- The 1.3 exponent is confirmed by the family and is irrelevant at 650 V.
- The averaging is exact to about 1 %; dead time adds 2–4 %.
- The pessimistic set already covers both.
- As said before, the inverter's design-critical uncertainty is the CFD junction temperature, not these losses.

*Done (P6, D93):* text only. State the family range of K\_V and of R\_DS(on) max/typ in the notes, and add dead-time loss as a +3 % note (or a term) at high power.

== Not covered
<cm-fam-notcov>

- *Motor:* the two maps already bound it. No other map of a similar motor is in `refs/` (the YASA P400R sheet has envelopes only).
- *Inverter thermal path* ($T_j$ from the module CFD): outside the family approach.
- *Small parts:* no change.

== Changes adopted and open requests
<cm-fam-adopted>

#figure(
  table(columns: (0.35fr, 1.1fr, 2.1fr, 1.1fr, 1.3fr),
    [\#], [Change], [Past equation → revised equation], [Effect], [Status],
    [P1], [AC-110 viscosity below 40 °C], [$log log(nu + 0.7) = A - B log T$ through the 40 / 100 °C points at every $T$ \ → the same law, below 40 °C through the 0 / 40 °C points (piecewise)], [−7…−10 % viscosity at −20 °C; cold start slightly less pessimistic], [*adopted (D93)*: `calc/fluids.py`, exact at all three datasheet points],
    [P2], [Gerotor pump slip and torque], [$dot(V)_s = K_s Delta p \/ mu$, $P_"el" = D n Delta p \/ 0.60$ \ → $dot(V)_s = K_s Delta p \/ mu_"ref" (mu_"ref" \/ mu)^(0.66)$; \ $T = D_r Delta p + C_v mu omega D_r + T_f$, \ $P_"el" = T omega \/ 0.80$], [lower pump speed; power at low $Delta p$ up to about 3 × (tens of W)], [*adopted (D93)*: `PDPump`; main pump inside 3500 rpm],
    [P3], [eP80 in a viscous oil], [$P_"el" = Delta p dot(V) \/ eta(dot(V))$ on the water curve \ → curve at $dot(V)\/C_Q$, $Delta p\/C_H$, $eta C_eta$; $B = 16.5 nu^(0.5) H^(0.0625) \/ (Q^(0.375) N^(0.25))$ (HI 9.6.7)], [+7…+18 % fast-charge pump power], [*adopted (D93)*; moot since D100 (no on-board fast-charge pump)],
    [P4], [Radiator basis], [$U A = 300 (V\/10)^(0.565)$ W/K (OK-ELD 4 curve read at 10 L/min) \ → $U A = 384 (V\/10)^(0.329)$ W/K, \ from the family fit $1\/U A = 1\/(A V^m) + 1\/B_"air"$ (cross-flow ε-NTU), lower bound in AC-110], [UA +26--30 %; chiller duty at the sizing point −0.93 kW], [*adopted (D92)*: `component_models.radiator_ua`],
    [P5], [Battery heat extrapolation], [unchanged: $q = R_h I^2 + b I "asinh"(I\/I_0)$; error band ±3 % (LFP family) stated], [none (inside × 1.10)], [*done (D93)*: text],
    [P6], [Inverter loss bands], [unchanged: $P_"sw" prop (V_"dc"\/600)^(1.3)$, typical $R_"DS(on)"$; bands $K_V$ 1.21--1.43, max/typ 1.30--1.42, dead time +2--4 % stated], [≤ +5 % inverter heat, $T_j$ +2--3 K at 650 V], [*done (D93)*: text],
  ),
  caption: [Changes from the family checks, with the equation before and after.],
) <tab-fam-adopted>

Requests updated: B5 (AC-110 below 0 °C), B19 (Concentric Q–n and current in thin oil, test-oil grade and temperature), new B22 (HYDAC cooler-calculation run for the OK-ELD 4.5 in a 4–5 cSt oil at 8–10 L/min), and B23 (Infineon IPOSIM run for the FS03MR12A6MA1B).

*Assumptions introduced by these checks:*

- the Schumacher oil viscosity;
- the motor and controller efficiency of 0.75–0.85;
- geometric similarity (same gaps) for the pump transfer;
- the radiator air fraction of 0.6–1.0 × the rated fan flow, and test oil 20–30 cSt, 870 kg/m³, 1900 J/kgK;
- R1234yf saturation pressures (NIST-typical values) and Cooper with R\_p 1 µm;
- inverter dead time 0.5 µs and body-diode drop 4 V.

*Sources added (D95, 12-03):* Song et al. 2023 (refs/); Remy HVH250 Application Manual 2011 (refs/datasheets/); ExxonMobil SpectraSyn 2 and 4 PDS (web). Kemerli & Moreno 2025 (refs/) is now also used for the 70 °C viscosity point.

*Sources added (12-02):* Schumacher et al. 2024 (refs/); Wolfspeed CAB400M12XM3, EAB450M12XM3, CAB525F12XM3 and CAB760M12HM3 datasheets (refs/datasheets/). Cited without a local copy (web): the ExxonMobil SpectraSyn 6 datasheet and the Palmer Holland SpectraSyn 2 listing; ANSI/HI 9.6.7-2010; Cooper 1984; Longo 2012; Pai et al., ASTESJ 3(1) 2018 (doi 10.25046/aj030140).

= Refitting to measurements
<cm-refit>
#figure(
  table(columns: (0.8fr, 1.5fr, 1.3fr),
    [Model], [Measure], [Call],
    [Motor], [dyno efficiency map $(n, T, eta)$ at our oil flow and 650 V], [`fit_motor(n, T, eta)` → `Motor(c=...)`],
    [Inverter], [inverter heat at several $(P_"ac", V_"dc", T_"in")$], [`fit_inverter_scale(points)` (scales the switching energy)],
    [Battery], [constant-power discharges (energy, runtime, surface T); charge runs at 3--5 C], [`fit_cell_heat(data)`, `fit_cell(data, heat)`],
    [Chiller], [capacity at $(T_"in", dot(V), T_"evap")$ in AC-110], [`fit_chiller_UA(points)` (refrigerant-side $h$)],
    [Pumps], [$dot(V)$ vs $n$ at 2--3 heads, electrical power], [`fit_pd_pump(n, dp, Q, mu, P_el)`, `fit_centrifugal(Q, dp)`],
  ),
  caption: [What to measure and which function re-fits each model.],
) <tab-refit>

= Fitted parameters and fit quality
<cm-scores>
Every parameter the models fit, and how well each fit reproduces the data it was fitted to
(`calc/phase2/component_remodel/model_summary.py` → `results/phase2/component_remodel/model_summary.json`).

*Which score.* Least squares minimises the mean squared error (MSE) of the residual $r$ = model − data, so MSE is the right
objective, but on its own it is a poor score here:
- its unit is the square of the data's (kW², mJ²…), so it cannot be compared across models; RMSE = $sqrt("MSE")$ keeps
  the data's unit;
- the fits are made on different scales (absolute, relative, weighted), so the table also gives NRMSE = RMSE / mean |data|;
- $R^2$ = 1 − SS#sub[res] / SS#sub[tot] depends on how wide the data range is: the battery runtime spans 4 min to 10 h and
  gets $R^2$ 0.99998 with 0.9 % NRMSE, while the motor efficiency (a narrow 80--97 % band) gets only 0.84 with 1 %-pt RMSE;
- for safety the largest miss matters more than the mean: max |r| is given;
- every score is in-sample. Out-of-sample checks are the family checks (@cm-family) and the conservatism checks of each
  section. Calibrations with as many parameters as data points have zero residual by construction and no score.

#figure(
  table(columns: (1fr, 2.6fr),
    [Model (fitted to)], [Parameters],
    [Motor, Remy map (27 349 points)], [$P_"loss" = c_0 + k_c T^2 + k_omega omega + k_(omega 2) omega^2 + k_(omega 3) omega^3 + k_(T omega) T omega^2$: $c_0$ 0, $k_c$ 0.06442 W/(N m)², $k_omega$ 0, $k_(omega 2)$ 0, $k_(omega 3)$ 0, $k_(T omega)$ 1.712 × 10#super[−4] W s²/(N m) (NNLS on the loss, D103: four terms at the zero bound)],
    [Motor, BorgWarner map (25 394)], [$c_0$ 112.7 W, $k_c$ 0.03582, $k_omega$ 0, $k_(omega 2)$ 0, $k_(omega 3)$ 1.877 × 10#super[−6] W s³, $k_(T omega)$ 7.522 × 10#super[−5]; default = BW × 1.344],
    [Inverter switching energy (5 chart points)], [$E_"on" + E_"off" = a I + b I^2$: $a$ 86.07 µJ/A, $b$ 21.84 nJ/A²],
    [Inverter $R_"DS(on)"(T)$ (6 points)], [$r_2 T^2 + r_1 T + r_0$: 7.60 × 10#super[−8] Ω/K², 1.111 × 10#super[−6] Ω/K, 2.674 mΩ; current slope 9 × 10#super[−5] /A (chart, not fitted)],
    [Battery heat (7 energy-balance points)], [$q = R_h I^2 + b I "asinh"(I\/I_0)$: $R_h$ 0.0857 mΩ, $b$ 71.8 mV, $I_0$ 35.0 A; $E_a$ 20.4 kJ/mol (not fitted)],
    [Battery voltage + bench thermal (13 runs × 3 quantities)], [$R_0$ 0.1576 mΩ, $R_1$ 0.7235 mΩ, $tau$ 222.2 s, $d V$ +1.32 mV, $h A$ 0.933 W/K, $R_c$ 0.1164 K/W],
    [Radiator family (203 chart points)], [$m$ 0.683 / 0.758 / 0.906 at air fraction 0.6 / 0.8 / 1.0, plus $A$ and $B_"air"$ for each of the 6 sizes (13 parameters per fit; values in the JSON)],
    [Radiator, loop basis (4 flows)], [$U A = U A_10 (V\/10)^n$: $U A_10$ 384.2 W/K, $n$ 0.3288],
    [eP80 curve shape (7 CWA400 points)], [$Delta p = a_0 + a_1 Q + a_2 Q^2$: $a_0$ 81.39 kPa, $a_1$ 285.7 Pa min/L, $a_2$ −1.835 Pa (min/L)²; then scaled to the eP80 envelope (record only since D100)],
    [Concentric 200 flow chart (138 points, D111)], [$D$ 3.55 cm³/rev, $K_s$ 7.21 × 10#super[−13] m³ (chart oil 7.7 cSt, assumed); RMSE 0.10, max 0.24 L/min; slip exponent 0.66 (Schumacher 2024)],
    [Calibrations (no residual)], [chiller: 49 plates, 0.60 mm (2 rating targets), $eta_"II"$ 0.445 (2 COP points); AC-110 Walther lines through 3 datasheet points; motor factor $K$ 1.344],
  ),
  caption: [Fitted parameters of every model (full set; SI units unless stated).],
) <tab-params>

#figure(
  table(columns: (1.5fr, 0.55fr, 0.35fr, 0.9fr, 0.6fr, 0.8fr, 0.6fr),
    [Fit (quantity scored)], [N], [p], [RMSE], [NRMSE], [max |r|], [$R^2$],
    [Motor Remy: loss], [27 349], [6], [0.53 kW], [13.0 %], [3.9 kW], [0.965],
    [#h(1em) same, efficiency], [], [], [1.66 %-pt], [1.8 %], [8.8 %-pt], [0.577],
    [Motor BW: loss], [25 394], [6], [0.70 kW], [17.9 %], [6.3 kW], [0.930],
    [#h(1em) same, efficiency], [], [], [1.12 %-pt], [1.2 %], [17.5 %-pt], [0.821],
    [Inverter $E_"on" + E_"off"$], [5], [2], [0.33 mJ], [0.8 %], [0.50 mJ], [0.99986],
    [Inverter $R_"DS(on)"(T)$], [6], [3], [0.003 mΩ], [0.08 %], [0.005 mΩ], [0.99998],
    [Battery heat per cell], [7], [3], [0.35 W], [0.44 %], [0.75 W], [0.99995],
    [Battery runs: energy], [13], [6 / 3], [12.2 Wh], [3.3 %], [28.6 Wh], [0.979],
    [#h(1em) runtime], [13], [], [38 s], [0.9 %], [64 s], [0.99998],
    [#h(1em) surface temperature], [13], [], [2.0 K], [4.3 %], [4.3 K], [0.949],
    [Radiator family, air 0.6 / 0.8 / 1.0], [203], [13], [0.45 / 0.22 / 0.25 kW], [2.7 / 1.3 / 1.5 %], [1.44 / 0.86 / 0.97 kW], [0.9973 / 0.9994 / 0.9992],
    [Radiator loop basis], [4], [2], [2.0 W/K], [0.55 %], [2.4 W/K], [0.996],
    [CWA400 curve shape], [7], [3], [0.94 kPa], [1.2 %], [2.0 kPa], [0.994],
  ),
  caption: [Fit scores, in-sample, on the quantity each fit was made in (motor: fitted on loss since D103, efficiency shown as well). The battery runs share 6 parameters over 3 quantities.],
) <tab-scores>

*What the scores say.*
- *Motor loss is the least certain fitted quantity:* 13--18 % of the mean loss (0.53--0.70 kW) after the D103 refit,
  misses of 4--6 kW at the map edges. The digitising scatters only 0.2--0.4 kW; the rest is the 6-term form, and a
  richer basis does not remove it (@cm-motor-refit). The larger uncertainty is between the two maps (Remy ≈ 1.8 × BW),
  which is why the default is their geometric midpoint (× 1.344) and the pessimistic set takes the Remy level.
- *Inverter and battery heat fit their data within about 1 %*, but on 5--7 points with 2--3 parameters: the fit is tight;
  how far it carries is the family-check question (P5, P6).
- *Battery bench thermal is the weakest fit* (surface temperature up to 4.3 K off). It only validates the
  voltage model; the loop takes the heat from the stage-1 law (0.44 %), so the weakness does not reach the design numbers.
- *Radiator:* the family fit reproduces all 203 catalogue points within 1.3--2.7 %; the loop-basis power law adds 0.55 %.

= Limits and open requests
<cm-open>
- Motor: no 650--700 V loss map for the -090 (B20, C6); 150 kW above ≈ 5000 rpm extrapolated; the two maps differ by ≈ 1.8 × (Remy/BW, the default sits at the geometric midpoint), which no fit can resolve; the loss fit's 0.5--0.7 kW rms scatter is the 6-term form (digitising floor 0.2--0.4 kW), and low-power efficiency is fitted worse (D103, @cm-motor-refit). The power envelope at 700 V (≈ 180 kW peak, ≈ 138--140 kW continuous) is confirmed by the Remy HVH250 Application Manual 2011 (D95), so 150 kW is a peak point.
- Inverter: maximum $R_"DS(on)"$ published at 25 °C only; switching energies at 600 V scaled with exponent 1.3 (600 V is the datasheet's own reference, confirmed D95); no independent loss figure is public, so an IPOSIM run is requested (B23, C9).
- Battery: data at 25 °C, ≤ 563 A, discharge only; charge-direction data (B21); generic OCV shape; the stage-2 bench thermal model mispredicts the surface temperature by up to 4.3 K and must not be used for cell temperatures (nothing in the design uses it; cell temperatures come from the oil-gap path, @cm-batt-ua).
- Loop: with every model pessimistic, 150 kW has no steady state at 25 or 40 °C (D103); it is designed as a time-limited event, and beyond the motor's 60 s rating a motor thermal model is needed.
- Chiller: AC-110 rating, $Delta p$ and real gap from Valeo (B16, C8); WEG properties at 65 °C in the calibration; compressor capacity and COP at a 40 °C sink (C7, [O25]).
- Pumps: Concentric 200 chart-oil grade, AC-110 slip and motor current (B24; B19 resolved by the chart, D111); eP80 AC-110 Q--H (B18).
