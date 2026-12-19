<!-- Moved out of the report supplement (D115, 2026-12-17); converted from TeX by pandoc. This file is now the source. -->
# Full glossary and nomenclature

This file holds the full reference tables moved out of report §1: detailed hardware specifications and secondary loop terms (Table 1), standards, model quantities, and abbreviations (Table 2), CFD and analysis terms (Table 3), and the symbol list (Table 4).

**Table 1.** Detailed hardware specifications, secondary loop tags, and older working names.

| **Term** | **Meaning** |
|---|---|
| T, F1, F2 | Vented 7 L tank (5 L before D113, 6 L before D114) with desiccant breather (T); coarse suction strainer (F1); 10 $\mu$m HYDAC LF 30 pressure filter (F2). |
| V1, V3, V4, V6, CV, ISO | Proportional split valve after inverter (V1, motor share $x$); 3-way radiator bypass valve for warm-up (V3); 1.7 bar relief valve to tank (V4); manual bleed and drain screws (V6, not drawn in report Fig. 2); P2 outlet check valve (CV); P1 normally-open fast-charge isolation valve (ISO). |
| M0, M1, S, P | Flow-path layouts (report App. B): M0 selected mixed loop; M1 radiator return to pump suction; S series; P parallel. |
| HPD SiC | Infineon HybridPACK Drive SiC MOSFET module (`FS03MR12A6MA1B`); datasheet supplies switch losses. SiC: silicon carbide; MOSFET: metal-oxide-semiconductor field-effect transistor, the power switch whose die (“chip”) is cooled. |
| HVH250-090, eGearDrive | BorgWarner (formerly Remy) oil-cooled traction motor (interior permanent magnet, hairpin winding), coupled to the eGearDrive 31-03 reducer (ratio 9.07). Two digitised efficiency maps of the same motor family bound its losses: *map A* = Remy HVH250-090-SOM map (2011, our exact variant, low-efficiency bound); *map B* = BorgWarner (BW) 2022 series map (high-efficiency bound). Default conservative motor model (`conservative`): BW-map loss $\times 1.344$, the geometric midpoint of the two maps (report F.1). |
| BYD Blade 2.0 (200S1P) | LFP prismatic cell (138 Ah nominal, 140.9 Ah Batemo); 200S1P = 200 cells in series, one string (650 V nominal). Pack of 4 rows of 50 cells with 51 immersion gaps per row ($4\times 51$ gaps: the two end gaps of each row, cell to wall, are also cooled). |
| Valeo chiller, HYDAC OK-ELD 4.5 | 12 kW glycol-class brazed-plate chiller ($T_\mathrm{evap}\ge 0~^\circ$C, 1.0 mm gap; the 0.60 mm gap of the 12 kW class is inferred by our plate model, not published, report §3.8); oil–air radiator with 0.30 kW DC fan. |
| SWEP B427, DN32 | Brazed-plate heat exchanger of the dropped on-board fast-charge option (Track 1); replaced by charger-side cooling through two DN32 dry-break couplings (DN32: nominal bore 32 mm; dry-break: closes on both sides when uncoupled, so no oil is spilled). |
| Fast charge (4.8 C), cold start, RWD | USABC 10-min charge (80 %, 662 A/cell) via charger heat exchanger (HX); $-20~^\circ$C soak and warm-up with V3 bypassing radiator, chiller off. RWD: rear-wheel drive, one motor and one inverter carry the whole drive power \[S35\]. |
| Battery coolant-rise cap | Assumed $\le10$ K inlet-to-outlet rise of the battery oil (outlet $\le40~^\circ$C at the 30 $^\circ$C inlet); a uniformity preference, not a computed limit (report App. B). |
| Aux power, mixing penalty | Auxiliary electrical power $W_\mathrm{aux}$ of compressor + P1 + P2 (fan equal in all variants, excluded). Mixing penalty: extra chiller duty from returning warm radiator oil to the battery inlet (report App. A). |
| Phase 1.5b, Track 1 | Older working names appearing in the text. *Phase 1.5b*: the two-phase extension of the brief’s Phase 1 screening, with a manifold two-phase plate (M2); Novec 649 was rejected on critical heat flux. *Track 1*: the dropped on-board fast-charge option, with a heat exchanger and charging pump in the car. |

**Table 2.** Standards, abbreviations, and model quantities.

| **Term** | **Meaning** |  |
|---|---|---|
| *Standards and external data sources* |  |  |
| DOE EDTT / EETT | U.S. DRIVE roadmaps (DOE EDTT 2024, EETT 2017; report refs. doe2024, doe2017): $\le 10$ L/min, $\Delta p\le 2$ psi (13.8 kPa), inlet $\le 85~^\circ$C, $\le 25$ psi, 1 mm particle cap per component (App. A inverter, App. B motor). |  |
| USABC | U.S. Advanced Battery Consortium EV goals: operating environment $-30$ to $+52$ $^\circ$C (USABC 2020) and $-30$ to $+65$ $^\circ$C, 10-min charge (USABC 2025); applying the upper ends to the cell core (52 $^\circ$C continuous, 65 $^\circ$C fast charge) is our design assumption. |  |
| Batemo, Martin (1996) | Cell test database (13 Blade 2.0 constant-power discharges; the 7 that deliver about the full charge, 70–563 A, give the heat fit); chevron-plate HX correlation (Martin 1996). |  |
| *Model quantities and thermal parameters* |  |  |
| Battery Stage 1 (heat law) | First of the two battery cell model steps (report F.3): heat law $R_hI^2+bI\,\mathrm{asinh}(I/I_0)$ fitted to the energy shortfall of the 7 full-charge Batemo runs (gives the battery heat in the loop). Not to be confused with the two-stage battery CFD (frozen-flow step in Table 3). |  |
| Battery Stage 2 (voltage model) | Second step of the battery cell model (report F.3): voltage model OCV$-R_0-R_1\ | C_1$ with a two-node thermal cell, fitted to energy, runtime, and surface temperature of all 13 runs. Sets pack current only; the loss implied by its voltage-drop resistance $R_0+R_1$ differs from the Stage 1 heat (4.57 against 5.60 kW at 100 kW). |
| CoV, FF ($f$), `in_map` | Coefficient of variation ($\sigma/\mu$); gap flow fraction ($q/\bar q$, “FF” in early plots); `in_map`: flag indicating whether a motor operating point lies inside a digitised efficiency map. |  |
| $f_\mathrm{wc,tol}$ | Deterministic worst-case tolerance flow fraction (gap 0.2 mm and slot 0.05 mm narrow, used in manifold selection, report §3.5.4). |  |
| $f_\mathrm{p5}$ | Monte Carlo 5th-percentile worst-gap flow fraction (written $f_\mathrm{wc}(V_\mathrm{bat})$ in report §10, Manual, notebook 03 §1, used in the 52 $^\circ$C cell-core check). |  |
| Butler–Volmer, Arrhenius | Overpotential term $bI\,\mathrm{asinh}(I/I_0)$: extra voltage the electrode reaction needs to pass current, growing less than linearly with $I$. Temperature factor $\max\{1,\exp[(E_a/R)(1/T-1/298.15)]\}$: reaction and ion transport slow down when cold, so the cell makes more heat below 25 $^\circ$C ($E_a=20.4$ kJ/mol); no credit is taken above 25 $^\circ$C (factor 1 at 32 $^\circ$C, D119). |  |
| PD pump, $D$, $K_s$, $\eta_v$, $\eta_{hm}$, $\eta_{mc}$ | Positive-displacement pump; displacement; slip coefficient; volumetric, hydraulic-mechanical, and motor-controller (0.80) efficiencies. |  |
| BEMF, NNLS, $T_j$, $T_\mathrm{evap}$ | Back-EMF constant; non-negative least squares; SiC junction temperature ($\le 150~^\circ$C target, 175 $^\circ$C max); R-1234yf evaporating temperature ($\ge 0~^\circ$C). |  |
| $UA$, NTU, $\epsilon$ | Overall conductance; $UA/C$; effectiveness $1-e^{-\mathrm{NTU}}$, exact when the other side stays at constant temperature (evaporating refrigerant in the chiller). For the radiator, air warms ($C_r\approx0.32$–0.54), so its $UA$ is an *effective* value: catalogue cross-flow duty converted to this $C_r=0$ form so the pair reproduces the duty (report F.5). |  |
| COP, $\eta_\mathrm{II}$ | Chiller coefficient of performance $=Q_\mathrm{ch}/W_\mathrm{comp}=\eta_\mathrm{II}T_\mathrm{evap}/(T_\mathrm{amb}+15~\mathrm{K}-T_\mathrm{evap})$ (temperatures in K; $T_\mathrm{amb}+15$ K is an assumed condenser approach). $\eta_\mathrm{II}=0.445$ is the mean of the values reproducing two assumed COP points \[S13\] at $T_\mathrm{evap}=5~^\circ$C: 3.5 at 25 $^\circ$C (0.440) and 2.5 at 40 $^\circ$C (0.449) ambient. |  |
| *Abbreviations and material codes* |  |  |
| CFD, CHT | Computational fluid dynamics (OpenFOAM); conjugate heat transfer (CHT, “conjugate CFD”): conduction in the solids and convection in the fluid solved together, coupled at the walls. Used for the inverter module (report App. D) and the 3-D battery gap (report App. E). |  |
| DBC, TIM, TPMS, AM | Direct-bonded copper substrate; thermal interface material; triply periodic minimal surface (gyroid); additive manufacturing (3-D printing of the copper lattice). |  |
| LFP, NMC, LMFP | LiFePO$_4$, LiNi$_x$Mn$_y$Co$_z$O$_2$, and LiMn$_x$Fe$_{1-x}$PO$_4$ cell chemistries. |  |
| NTC, PTC, EXV, EPR, BPHE | Negative-temperature-coefficient thermistor; positive-temperature-coefficient electric cabin heater; electronic expansion valve; evaporator pressure regulator; brazed-plate heat exchanger. |  |
| WLTC, CHF, PFAS, GWP | Worldwide Harmonized Light Vehicles Test Cycle; critical heat flux (boiling heat flux at which vapour blankets the wall and wall temperature jumps; “Zuber CHF” is Zuber’s pool-boiling estimate; CHF “margin” is $q''_\mathrm{CHF}/q''_\mathrm{die}$, so below 1 means burnout); per-/polyfluoroalkyl substances; global warming potential. |  |
| HFC, HFO, FKM, HNBR, EPDM | Hydrofluorocarbon and hydrofluoro-olefin refrigerants; fluoroelastomer and hydrogenated nitrile seals (compatible with hydrocarbon oil); ethylene propylene diene rubber (water–glycol seal, swells in oil). |  |
| ECU, BMS, NO, NPT, CSV, PA66-GF30 | Electronic control unit; battery management system; normally open (valve); US national pipe taper thread; Rheinmetall’s coolant switching valve product line; glass-fibre-filled polyamide 66 (tank material). |  |
| OCV, SOC, DCIR, C-rate | Open-circuit voltage; state of charge; DC internal resistance; current normalised by Ah capacity (C/10 slow reference). |  |

| **Term** | **Meaning** |
|---|---|
| `c16`, `c24` | Standard and fine CFD meshes of the inverter module: background cells of $a/16=156~\mu$m and $a/24=104~\mu$m for the gyroid cell size $a=2.5$ mm (report App. D). |
| Caloric term | The coolant’s own temperature rise $Q/(\dot m c_p)$, set by the flow rate alone (last term of report Eq. (23)). |
| Static vs. total $\Delta p$ | Static: difference of static pressure inlet to outlet (used for the core comparison). Total: adds the change of dynamic head $\tfrac12\rho u^2$; it counts the kinetic energy put into the slot jet that is not recovered, which the pump must also supply (Manual, notebook 04 §6.1). |
| Film (wall) temperature | Temperature of the oil layer touching a hot wall, where oxidation and coking start; it is above the bulk oil temperature. AC-110 has no published limit; we use a provisional 145–160 $^\circ$C \[S36\] (report §2.1). |
| Frozen-flow step (battery CFD) | Second step of the two-step battery CFD: the velocity field of a steady isothermal solve is held fixed and only the energy equation is marched in time (Manual, notebook 05 §1–6). |
| Co, outer corrector | Courant number $u\,\Delta t/\Delta x$ (cells crossed per time step); outer correctors are the coupling iterations per time step of the PIMPLE algorithm between the solid and fluid energy equations. |
| Gr, Ri, Gz | Grashof number $g\beta\Delta T D_h^3/\nu^2$ ($\Delta T$: wall-to-oil temperature difference, $D_h$: gap hydraulic diameter); Richardson number $\mathrm{Gr}/\mathrm{Re}^2$ (buoyancy against inertia; above 1 buoyancy matters); Graetz number $D_h\mathrm{Re}\,\mathrm{Pr}/L$ (entrance-region strength). |
| Richardson extrapolation | Estimate of the mesh-independent value from two meshes under an assumed order of convergence (bounds for order 1 and 2 when the true order is unknown). |
| Wall-viscosity ratio, Lévêque | Correction $(\mu/\mu_w)^{n}$ for a cold, more viscous oil layer at the chiller plate that lowers $h$; Lévêque: thermally developing laminar flow on a smooth flat plate, used as a lower bound. |
| Dirichlet(1) weights | Random weight sets drawn uniformly over all non-negative weights that sum to 1; “wins” is the share of 5000 draws in which a design has the highest total. |
| PP | Pumping (hydraulic) power $\Delta p\,\dot V$. |
| PKE | Positive kinetic energy of a drive cycle, $\sum(v_f^2-v_i^2)/d$ over accelerations, per unit distance (Manual, notebook 03 §5). |

| **Symbol** | **Quantity** | **Unit** |
|---|---|---|
| $x$, $V$, $V_b$, $V_m$, $V_c$, $V_\mathrm{bat}$ | V1 split fraction; P1 (10), P2 boost, motor ($xV+V_b$), chiller ($(1-x)V$), and battery ($V+V_b$) flows | –; L/min |
| $\dot V$, $C=\rho c_p\dot V$ | Volumetric flow rate; heat capacity rate | m$^3$/s; W/K |
| $\rho$, $c_p$, $k$, $\mu$, $\nu$, Pr, Re | Density, specific heat, thermal conductivity, dynamic/kinematic viscosity, Prandtl and Reynolds numbers | kg/m$^3$, J/(kg K), W/(m K), Pa s, m$^2$/s, –, – |
| $Q$, $Q_\mathrm{die}$, $T$, $\Delta p$ | Heat rate (subscripts batt, inv, mot, rad, ch); die heat; temperature (or motor torque); pressure drop / head | W; $^\circ$C (N m); Pa |
| $W_\mathrm{comp}$, $P_\mathrm{el}$, $R_{\mathrm{th},j\text{-}f}$ | Compressor power; pump electrical power; junction-to-fluid thermal resistance | W; K/W |
| $n$, $\omega$, $v$, $r$, $G$ | Rotational speed, angular speed; vehicle speed, tyre radius, gear ratio | rpm, rad/s; km/h, m, – |
| $P_\mathrm{ac}$, $P_\mathrm{dc}$, $P_\mathrm{mech}$ | Inverter AC output, battery DC output, motor shaft power | W |
| $I$, $\hat I$, $R_\mathrm{DS(on)}$, $f_\mathrm{sw}$, $m$, $\cos\phi$ | Cell current; peak phase current; MOSFET on-resistance, switching frequency, modulation index, power factor | A; $\Omega$, Hz, –, – |
| $E_\mathrm{on}$, $E_\mathrm{off}$, $E_\mathrm{rec}$ | Turn-on, turn-off, and diode-recovery switching energies | J |
| $C_d$, $K_v$, $F_v$, SG | Orifice discharge coefficient (0.6 for the spray holes and slots); valve flow coefficient (m$^3$/h of water at 1 bar drop); viscosity correction factor and specific gravity of the oil in the $K_v$ law | –; m$^3$/h; –; – |
| Nu, $h$ | Nusselt number $hL/k$; heat-transfer coefficient | –; W/(m$^2$ K) |
| $h_{fg}$, $T_\mathrm{sat}$ | Latent heat of vaporisation; saturation temperature (two-phase candidates) | J/kg; $^\circ$C |
| $UA_c$, $C_\mathrm{pack}$ | Chiller (plate) overall conductance; heat capacity of the battery pack (704.3 kJ/K) | W/K; J/K |
| $\varphi$ | Radiator air-flow fraction of rated fan flow (0.6–1.0, assumed, report F.5) | – |
