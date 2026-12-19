<!-- Moved out of the report supplement (D115, 2026-12-17); converted from TeX by pandoc. This file is now the source. -->
# Design record

**Table 1.** Main design steps.

| Step | Change | Result |
|---|---|---|
| D77–D78 | component models fitted to public data; conservative motor default between the two maps | motor heat about 1.6–1.9 times that of an assumed efficiency of 0.95 (as of D78–D92; 2.0 times after D103); inverter heat halved; battery heat 12 % at 100 kW |
| D79 | motor speed from the gear ratio and tyre; 10 kHz switching; first loop run on the models | closes at 55 kW only; chiller short at 100 kW; no feasible split at 150 kW |
| D80 | flow limit applied per component (inverter and motor); motor-branch boost pump; 42-hole spray ring | 25 °C cases close; 40 °C short by 0.2 kW–1.6 kW |
| D81 | 12 kW chiller class, evaporating temperature $\ge$0 °C, motor flow $\ge$8 l min<sup>−1</sup> | all but the steady high-power cases at 40 °C close |
| D84 | separate-loop baseline, transient and cold start rerun on the models | basis of report §14, report §8, report §11 |
| D86 | safe-use rule adopted (`model_conservatism.apply_pessimistic()`) | design on default models; 30 °C-inlet and 150 kW steady claims verified or qualified against the pessimistic stack (report §10, report App. F) |
| D92 | radiator catalogue point corrected (it had been read from the neighbouring cooler size); family fit | $UA$ +28 % at 10 l min<sup>−1</sup>; every case closes (default models) |
| D93 | measured-gerotor pump slip and torque; viscosity corrections | pump power about doubled, 2 %–5 % of the compressor power at 40 °C |
| D95–D97 | compressor COP and cold-start cut-off checked against measurements; pessimistic viscosity; $T_j$ constraint | derated cold start (report §11); no design change |
| D98 | chiller gap 1.0 mm (77 plates, same capacity) to respect the 1 mm particle rule | main pump head 84.5 to 56.5 kPa at the sizing point (pre-D103; 56.4 kPa after D103) |
| D99 | 20 l min<sup>−1</sup> high-flow mode dropped | no hard limit exceeded in 30 min at 150 kW (motor outlet reaches 100 °C; battery-inlet target lost at 40 °C); base pump variant sufficient |
| D100 | fast charge only through a heat exchanger at the charger | 18.6 kg removed from the car |
| D102 | tank from 6 to 5 l | integrated loop 4.8 kg lighter than separate loops (pre-D107; 4.2 kg after adding P2 check and P1 isolation valves in D107) |
| D103 | motor loss fitted on the loss instead of on $1/\eta-1$ | motor heat +0.71 kW at 100 kW (9.28 to 9.99 kW); chiller margin 17 to 14 %; pessimistic 150 kW no longer steady at 25 °C |
| D106 | 43-hole separate-loop spray ring, cell-core pessimistic/failure checks, 20-corrector fast-charge CFD, inverter manifold network | closes separate-loop spray cap; tracks weakest-gap cell core across pessimistic/failure states; adds 1-D manifold model (report §3.4.4) |
| D107 | consistent $Q_\mathrm{inv}$ at converged $T_\mathrm{inv,in}$, p150 $\dot C(V+V_b)$ and $C_\mathrm{pack}=704.3 kJ/K$, flow-dependent $f_\mathrm{wc}(V_\mathrm{bat})$, Bajura–Jones $1/2$ factor + pitch check, P2 check + P1 iso valves in BOM, four sensitivities | p150 40 °C saturation 7.6 min ($T_b=32.4 °C$, $T_j=111.3 °C$); 100 kW shaft closes ($+7.1$ %); condenser preheat break-even $+5.8 K$; chiller wall-viscosity $-4.1$/$-4.9$ % (margin $9.5$/$8.6$ %); $\Delta 1$ hydraulic part, 4.2 kg wet |
| D109 | 150 kW transient starts from the consistent 55 kW state; −20 °C pump point on the current loop; P2 check and P1 isolation valves in the pressure budget; battery benchmark at 1.42 kW | saturation 5.5 min, $T_b=32.6 °C$, $T_j=111.5 °C$; cold point 8.6 l min<sup>−1</sup>, 174 kPa, relief-limited; P1 head 57.7 kPa; 55 kW surface spread 5.2 K |
| D110 | Round-4 verification fixes: explicit isothermal $T_\mathrm{mean}=T$ in `Chiller.run` for −20 °C cold start; switching-frequency limits, held-state pessimistic P1 speeds, warm-suction P1 shift, no-floor check, cut-off check, gear-ratio and HV wiring persisted to JSON; `benchmark_battery.py` added to `run_all.sh` | −20 °C point 8.5 l min<sup>−1</sup> (motor 6.9 , chiller 1.6 ) , spray 6.9 kPa , 2807 rpm , 153 W ; 150 kW / 65 °C $f_\mathrm{sw}\le12.1 kHz$ (150 °C target); pessimistic held 100 kW / 40 °C P1 3527 rpm (3610 rpm warm suction) |
| D111 | Concentric 200 displacement and slip fitted to the data-sheet flow chart instead of one inferred point | $D=3.55 cm³$ per revolution; P1 about 2900 rpm (pessimistic $\le3000 rpm$); sizing-point auxiliary power 3113 W; cold point 2453 rpm, 136 W; B19 resolved; data-sheet speed range 250–3500 rpm then enforced for P1 and a running P2 (final review), P2 off at 55 kW and 25 °C |
| D112 | sensors cut to the control minimum, each with one task (report §3.9); same rule for the separate baseline | integrated 5 sensors (was 9), separate 7 (was 9); parts with sensors and controller 16 against 19 (was 20 against 21) |
| D113 | Hele–Shaw and full-width 3-D CFD check of battery gap spread; inlet redesigned to 1.50 mm restrictor + $10\times10 mm$ chamber + five $⌀2.0 mm$ exits at $0.4W$ (report §3.5.3, report E.6) | single slot fails at 4.8 C (89 °C–94 °C); new inlet gives 64.8 °C (0.2 K thin margin on Model B, 65.4 °C at $f=0.93$) at 71.3 kW and 46.3 °C at 33.3 kW; pack 25.2 kPa ($+2\,\%$ above 24.7 kPa screening limit), $f_\mathrm{p5}=0.912/0.932$, oil 8.75 L (8.8 L, 7.10 kg at 32 °C, loop 48.3 L / 51.2 L with stubs), +11 mm height, tank 5 L $\to$ 6 L, warm-up 0.8 min–1.5 min; separate deltas unchanged |
| D114 | gap-top return collector ($10\times10 mm$ along $W$, drained at $W/4$, $3W/4$) and a second row return header per row (report E.6.4) | collector 3 Pa, core 0.05 K at nominal flow (64.8 $\to\approx64.9 °C$), weakest gap net −0.05 K; pack $\Delta p$ 24.4 kPa, p5 0.916 / 0.944; oil 10.55 L (loop 58.8 L / 61.7 L), +11 mm height, tank 6 L $\to$ 7 L, warm-up to $\approx46.4 min$; separate deltas unchanged |
| D117 | battery heat fit includes the C/10 reference run's own heat (review finding S04-1) | default battery heat +11–33 % (×1.18 at 100 kW: 4.05 → 4.78 kW); sizing-point chiller margin 14.2 → 10.9 %, auxiliary power 3.11 → 3.38 kW; all six drive cases still close (default models). Pessimistic stack exceeds the 52 °C core limit at steady 100 kW / 40 °C (held inlet 39.5 °C, weakest-gap core 54.4 °C, hot core 53.5 °C) and holds only 31.0 °C at 25 °C; disclosed, design kept |
| D118 | pump-speed range imposed in the flow-path comparison; separate-loop inventory includes the battery chambers and collectors (result fixes found in review) | layout P is infeasible in every row (7000-10600 rpm), no power changes; separate-loop and integrated inventory 58.8 / 60.8 L, tanks 6.7 / 6.1 L, wet mass 57.4 / 61.6 kg now come from the model; deltas (2.5 kg dry, 4.2 kg wet) unchanged; pack heat capacity defined once, F_WC table re-checked | the reported values did not change |
| D119 | battery heat and voltage-drop resistance take no Arrhenius credit above 25 °C (the heat law is already fitted to self-heating, warm-cell runs; review round 19) | pack heat 1.82 → 2.17 kW (55 kW), 4.78 → 5.60 kW (100 kW), 9.16 → 10.52 kW (150 kW); sizing-point chiller margin 10.9 → 7.7 %, auxiliary power 3.38 → 3.70 kW, $T_j$ 74.9 → 76.6 °C; all six drive cases still close (default models); cold start no longer derates the pack at −20 °C |

## Review loop

Independent AI reviewers checked the final report against the stored code and results. Each review took the role of an examiner: thesis chair, co-chair, external examiner, or code-and-numbers auditor. Each reviewer started without the authors’ context and could only read: it could rerun scripts in a scratch copy but could not edit the report or `results/`. Each review listed its findings as critical, major or minor, with the location and the evidence for each. Separate AI agents then checked every finding against the code and the result files. They fixed the root cause in the code, reran the Phase 2 chain (`calc/phase2/run_all.sh`) and updated the report and the part notes. A finding was rejected only with a stated reason. The next round reviewed the fixed revision. The planned stop rule was a round in which no reviewer found a critical or major error, followed by one final check at the highest reasoning effort. The first clean individual review came in round 7 (numbers, 0/0/7), while the literature review of the same round and the final check still found major errors, so three chairman reviews followed; the loop stopped after the second and third were clean. Chairman reviews 4 to 6 then checked the later additions (D112 and this subsection); review 6 was clean. Chairman reviews 7 to 14 (12-07 to 12-17, files `review_chairman*.md` in this folder and the log) checked D113 and D114 and are not in Table 2; the last one (14b, high effort) found 0/1/3, fixed in commit 1b10653a. Design decisions stayed with the team (e.g. D108). Table 2 lists the rounds.

**Table 2.** Review rounds (C/M/m = critical/major/minor findings per review).

| Round | Reviewers | C/M/m | Fix | Change to the design or its numbers |
|---|---|---|---|---|
| 1 (12-03) | external examiner | 1/9/10 | D105, D106 | separate loop gets its own 43-hole spray ring; cell core stored for pessimistic and failure cases (weakest gap 51.3 °C); inverter manifold network shows the concept bores give a 2.2 max/min slot-flow ratio |
| 1b (12-04) | chair; co-chair | 4/10/10; 1/6/8 | D107, D108 | $Q_\mathrm{inv}$ at the converged inverter inlet; 150 kW transient on the real battery-branch flow and pack heat capacity (40 °C chiller saturation 14.0 to 7.6 min); P2 check and P1 isolation valves added; `jetc` kept at 10 l min<sup>−1</sup> as a stated override |
| 2 (12-04) | code; chair | 1/4/6; 0/2/8 | D109 | 150 kW transient starts from the true 55 kW state (saturation 7.6 to 5.5 min); −20 °C point on the current loop (relief-limited); valve $\Delta p$ in the pump budget (P1 56.4 to 57.7 kPa) |
| 3 (12-04) | code; physics | 0/3/7; 0/2/9 | text | stale tables, one wrong-sign validation row |
| 4 (12-04) | numbers; chair | 0/6/8; 0/8/12 | D110 | −20 °C chiller viscosity evaluated at −15 °C (bug); 150 kW switching-frequency limit computed (12.1 kHz); missing quoted numbers stored in result files |
| 5 (12-04) | numbers; chair | 0/1/4; 0/2/7 | code, text | hard-coded value replaced by a lookup |
| 6 (12-04) | literature; numbers | 0/2/7; 0/1/6 | code, JSON, text | fine-mesh decision matrix stored; source attributions corrected |
| 7 (12-04) | literature; numbers | 1/4/7; 0/0/7 | D111 | Concentric 200 refitted to the full data-sheet chart instead of one inferred point ($D=3.55 cm³$ per revolution, P1 about 2900 rpm); three unsupported literature claims dropped or re-attributed, cell resistances marked unverified |
| final (12-04) | chair, highest effort | 0/1/7 | D111 | 250 rpm pump floor enforced: at 55 kW / 25 °C P2 is off, $x=0.80$, 121 W auxiliary power |
| chairman 1–3 (12-04/05) | chair | 0/2/6; 0/0/1; 0/0/3 | code, text | stale table values, four script fixes; last two rounds clean |
| chairman 4 (12-06) | chair | 0/4/7 | figures, text | stale sensor count in report §14; separate battery loop given a pressure–temperature sensor; control text matched to the sensor tasks; this table corrected |
| chairman 5 (12-06) | chair | 0/1/3 | text | pipe-roughness note recomputed at the sizing point; this table and the sensor-cost notes corrected |
| chairman 6 (12-06) | chair | 0/0/3 | text | clean; Korean range dashes and one overfull line fixed |

The loop layout, the inverter concept, the 12 kW chiller class and the 42-hole spray ring survived every round, so the review loop did not move the design. It corrected the numbers that justify it and found four code defects that had made results look better or worse than they were: the 150 kW transient start state and flow, the cold-start viscosity, the single-point pump fit and the missing pump speed floor. It added the P2 check and P1 isolation valves, which leave the integrated loop one hydraulic part ahead (10 against 11), and removed literature claims that the cited sources do not support. After the last fixes every case in report Table 20 (all drive cases, `tab:cases`) still closes with the default models. The reviewers spot-checked literature values rather than verifying all of them, did not re-digitise published curves and did not open the CFD field data.

## Index of internal record labels

Table 3 indexes the project-log codes cited in the text (`steps.md` and `request.md`; the latter is internal, not published).

| Prefix / code | Meaning and key instances |
|---|---|
| `D#` | Dated engineering decisions in `steps.md`; every one cited in the report is listed in Table 4. |
| `[S#]` | Explicit modelling assumptions: `[S12]` self-chosen 100 °C motor oil-outlet limit; `[S13]` two assumed chiller COP points, 3.5 at 25 °C and 2.5 at 40 °C ambient (prototype values, no external source), giving $\eta_\mathrm{II}=0.445$; `[S14]` 6 m of 16 mm hose hydraulic placeholder; `[S35]` single-motor RWD drive layout; `[S36]` provisional 145 °C–160 °C AC-110 wall film-temperature limit. |
| `[O#]` | Process observations: `[O20]` 8 l min<sup>−1</sup> minimum motor flow resolved in D81; `[O26]` the Walther fit reading 5–12.5 % below published AC-110 viscosity points at 70 °C (motivating $\times1.12$ pessimistic viscosity). |
| `B#` / `C#` | External data / supplier requests (`request.md`, internal, not published): `B13` AC-110 film-temperature limit; `B16` Valeo chiller rating in AC-110; `B17` component/seal AC-110 compatibility; `B19` Concentric 200 displacement (resolved by the data-sheet chart, D111); `B24` its chart-oil grade; `B20` HVH250 650–700 V loss map; `B21` 4.8 C charge-direction cell heat; `B22` HYDAC radiator rating in 4–5 cSt oil; `B23` IPOSIM inverter loss run; `C1`–`C9` Phase 1/2 component and cell test requests. |
| Superseded terms | “Prototype” = fixed-efficiency pre-D77 loop (this file); “Track 1” = dropped on-board fast-charge branch (`B427` HX, `eP80` pump, `V2` isolation); “turbo” = dropped 20 l min<sup>−1</sup> high-flow 150 kW mode (report H.1). |

**Table 4.** Decision labels cited in the report (`steps.md`; dates 2026).

| Label | Decision |
|---|---|
| D3 | (11-08) Coolant AmpCool AC-110 (report §2.1). |
| D9 | (11-08) 1 mm particle rule applied to flow-critical passages (nozzles, slots, pin gaps); open surface features may be smaller (report App. C). |
| D11 | (11-08) Phase 1 single-phase selection: pin-fin A on ceramic-free 3 mm Cu spreader (package E); base weighting adopted by the team. |
| D17 | (11-08) “Phase 1.5b”, the two-phase extension of the inverter screening: manifold two-phase plate M2 keeps the hot spots wet; Novec 649 fails CHF; R-1336mzz(Z) kept as the two-phase fluid. |
| D23–D29 | (11-09) Candidate labels E (ceramic-free Cu), E2–E7 (hybrid two-phase subcooled boiling variants) and F-1/F-2 (gyroid lattices); provisional estimates and E7 selected as best two-phase option. |
| D30 | (11-09) Unified decision matrix adding the 0.15 boiling-safety weight (Phase 1 weights $\times0.85$) and hard gates. |
| D44 | (11-16) Start of the integrated-loop prototype: gyroid F-2 on package E, AC-110 loop. |
| D45 | (11-16) Initial battery reference pack Samsung SDI 94 Ah NMC (177S1P, 61.2 kWh), setting the energy floor for later cell screening. |
| D53 | (11-17) Motor stator-jacket check (rejects jacket in AC-110, adopts spray ring, $C_d=0.6$), fixed radiator oil-side drop 5 kPa$\cdot V_m/10$, assumed 10 kPa WEG chiller drop, and DOE 2024 150 kW case added. |
| D58 | (11-23) BYD Blade 2.0 (200S1P) selected for 4.8 C fast charge; dual-mode $4\times51$ Z/U manifold (10 and 120 L/min) and 4.8 C CFD completed. |
| D59 | (11-24) Inverter finalists merged; jet-fed gyroid (`jetc`) adopted for the integrated loop, A + E kept as fallback. |
| D62 | (11-29) Pumps: Concentric 200 e-OP selected over EMP OP80. |
| D63 | (11-29) Radiator: HYDAC OK-ELD 4.5 kept as the catalogue-verified baseline; water–glycol EV radiators not adopted. |
| D64 | (11-29) Reference motor BorgWarner (Remy) HVH250-090, oil-cooled; alternatives YASA P400 R and Hyundai E-GMP. |
| D68 | (11-29) Chiller: Valeo battery-chiller family, R-1234yf with electronic expansion valve. |
| D69, D70 | (11-29) Small parts (valves, filters, strainer, relief); V3 radiator bypass reselected: Rheinmetall on/off valve. |
| D73 | (11-30) Two fast-charge tracks: Track 1 on board, Track 2 heat exchanger at the charger with a vehicle-side moisture sensor. |
| D75 | (11-30) End-of-prototype review: vented tank and pack near atmospheric pressure, cold-start rule (V3 bypass, chiller branch open, compressor off). |
| D77–D79 | (12-01) Component models fitted to public data; conservative motor default; motor speed from gear and tyre, 10 kHz switching. |
| D80, D81 | (12-01) Motor-branch boost pump P2 and 42-hole spray ring; 12 kW chiller class, $T_\mathrm{evap}\ge0 °C$, motor flow $\ge$8 L/min. |
| D84, D86 | (12-01) Separate baseline, transient and cold start rerun on the models; safe-use rule. |
| D92, D93 | (12-02) Radiator catalogue point corrected and family fit; measured-gerotor pump slip and torque, viscosity law refit. |
| D95 | (12-03) Public-source check of the open data requests (compressor COP $\times0.8$ in the pessimistic set, provisional film-temperature limit \[S36\]). |
| D97, D98 | (12-03) Junction limit added to the loop search; chiller 1.0 mm gap adopted. |
| D99, D100 | (12-03) 20 L/min high-flow mode dropped; fast charge only through the charger (Track 1 dropped). |
| D101 | (12-03) `jetc` retained after D99 dropped the 20 L/min high-flow mode (confirmed as a stated matrix override in D108). |
| D102, D103 | (12-03) Tank 6 to 5 L; motor loss fitted on the loss. |
| D105 | (12-03) Full report drafted from the Typst records and reviewed. |
| D106, D107 | (12-03/04) Examiner and chair review fixes (Table 1). |
| D108 | (12-04) `jetc` kept at the DOE 10 L/min cap for its development potential, not a thermal lead: a team decision that overrides the matrix ranking (A + E first), stated as such in report §3.4. |
| D109–D112 | (12-04/06) Code-audit fixes, pump refit to the data-sheet chart, sensors cut to the control minimum (Table 1). |
| D113 | (12-15) Battery gap-spread Hele–Shaw and 3-D CFD check; 1.50 mm-restrictor chamber-and-five-exit gap inlet adopted (report E.6). |
| D114 | (12-16) Gap-top return collector ($10\times10 mm$, drained at $W/4$, $3W/4$) and a second row return header; tank 6 to 7 L (report E.6.4). |
| D117 | (12-18) Battery heat fit includes the C/10 reference run's own heat (+18 % at 100 kW; review finding S04-1); chiller margin 14.2 → 10.9 %; the pessimistic stack exceeds the 52 °C core limit at steady 100 kW / 40 °C, disclosed, design kept (user decision; report §10, App. F). |
| D118 | (12-19) Flow-path model imposes the 250-3500 rpm pump range (P infeasible in every row); separate model includes the D113/D114 battery chambers and collectors (27.36 L manifold); no delta changes. |
| D119 | (12-19) Battery heat and R0/R1 take no Arrhenius credit above 25 °C (review round 19, finding A1); stage 2 refitted; the whole chain rerun (pack heat +15–19 %, chiller margin 10.9 → 7.7 %). |

## The prototype design on the component models

We ran the prototype layout (no boost pump, 25-hole spray ring, no minimum motor flow) on the same component models (`loop_model.old_design_on_models()`; Table 5). Table 5 is the D92 snapshot (commit `9096d3e`); after the D103 motor refit the function finds no feasible split at 100 or 150 kW for B and B2 (`loop_model.json`, `old_design_on_models`), so the table cannot be reproduced from the stored result. A: prototype with its fixed values; B: same design on the models with its 9 kW-class chiller and evaporating temperature $\ge$5 °C; B2: B with the 12 kW, 0 °C chiller; C: final design.

| Case | A | B | B2 | C |
|---|---|---|---|---|
| 55 kW, 25 / 40 °C | closes | closes (motor 2.3 L/min, outlet 99 °C) | closes | closes (motor 8 L/min, 51–55 °C) |
| 100 kW, 25 °C | closes | closes | closes | closes |
| 100 kW, 40 °C | closes | short 1.42 kW | short 0.18 kW | closes |
| 150 kW, 25 / 40 °C | closes / outlet floor relaxed | no feasible split | no feasible split | closes |

The prototype fails on the models (evaluated as of D92, before the final D103 motor fit that raised 100 kW motor heat further to 9.99 kW) for four reasons: the motor heat rises from 5.0 to 9.3 kW at 100 kW (13.4 kW at 150 kW), so the motor branch needs at least 58 % of the 10 l min<sup>−1</sup>; the chiller loses the flow the motor takes, so a larger chiller alone (B2) cannot close 40 °C; the inverter was never the bottleneck (0.85 against 2.04 kW, $T_j$ 80 against 130 °C); and only a second flow source for the motor decouples the branches, which led to the boost pump.
