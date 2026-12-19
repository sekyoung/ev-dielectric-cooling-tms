# Reference priority

Every paper and datasheet in `refs/` and `refs/datasheets/`, ranked by the role it plays in the **current design**:
the Phase 2 total design, the component models and the part reports (the shared set, `report/README.md`). Read top-down.
Within a tier, sources are grouped by part. "Where" names the main place a source is used. `tools/refs_index.py` checks
the list against `refs/` and against where each file is actually cited (see "Keeping this file sorted").

Last updated: 2026-12-03 (111 documents; 11 added by the D95 source check; reorganised by role in the current design, previously ranked by citations in
the deprecated Phase 1 `report.tex`; 29 files that were missing are now listed).

## Tier 1: the design basis

Limits, the fluid, and the data the component models are fitted to. Changing one of these changes the design numbers.

| # | File | Role | Where |
|---|------|------|-------|
| | **System limits** | | |
| 1 | USDRIVE_2024_EDTT-Roadmap | DOE 2024: inverter and motor limits per component (10 L/min, 2 psi, 85 °C inlet, 1 mm particles), 150 kW peak | total design, Basis |
| 2 | USDRIVE_2017_EETT-Roadmap | DOE 2017: the same App. A / App. B limits, 100 kW peak; inverter comparison basis | total design; inverter report |
| 3 | USABC_2025_EV-performance-targets | 4.8 C / 10-min fast charge (80 %), 65 °C cell design limit | battery notes; total design, Fast charge |
| 4 | USABC_2020_EV-battery-goals | battery operating range −30 to +52 °C (the hard limit of the safety check) | component-model notes, Safety check |
| | **Fluid** | | |
| 5 | datasheets/AmpCool_AC-1XX_TDS_2026-06 | AC-110 properties (`calc/fluids.py`); the five grades used for the Walther family check (D93) | everywhere |
| | **Inverter** | | |
| 6 | datasheets/Infineon_FS03MR12A6MA1B_HPD-SiC_datasheet | SiC switch losses of the inverter model; production benchmark point | component models; inverter report |
| 7 | Kemerli-Moreno_2025_JHMT_TPMS-gyroid-lattice-AC110-dielectric-cooling | gyroid lattice in AC-110: origin of the selected F-2 lattice, CFD validation case R2 | inverter report, App. A; CFD appendix |
| 8 | Moreno_2022_TPEL_single-phase-dielectric-fluid-power-dense-automotive-PE | experiment behind the ceramic-free package E | inverter report; CFD appendix R3 |
| 9 | Moreno_2025_IEEE-EPS_dielectric-fluid-cooling-power-modules-driveline-fluids | dielectric cooling in AC-110 with a ceramic-free package; benchmark points | inverter report, Benchmark |
| | **Battery** | | |
| 10 | datasheets/Batemo_CellExplorer_BYD-Blade-2-0 | 13 measured discharges → the cell heat and voltage model | component models, Battery |
| 11 | datasheets/BYD_Blade2_2026-03_Launch | BYD Short Blade 2.0 specification (5.8 C average / 8 C peak charge); cell selection D58 | battery notes |
| | **Motor** | | |
| 12 | datasheets/Remy_HVH250-090-SOM_DataSheet | HVH250-090 efficiency map (low-efficiency bound), BEMF line | component models, Motor |
| 13 | datasheets/BorgWarner_HVH250_ProductSheet | HVH250 series map (high-efficiency bound), mass | component models, Motor |
| 14 | datasheets/Remy_HVH250_090_115_Specs_2010 | torque envelope (315 / 210 N m) and corner power vs bus voltage | component models, Motor |
| | **Pumps** | | |
| 15 | datasheets/Concentric_200Series_eOP_Datasheet | spec point and flow-vs-Δp chart (Spirax S6 95 °C) of P1 and P2: displacement and slip fit (D111) | component models, Pumps |
| 16 | datasheets/MAHLE_eP80_ProductPage | Track 1 fast-charge pump platform (2 bar, 235 L/min, 800 W) | component models; pump notes |
| 17 | datasheets/Pierburg_CWA400_Datasheet_EN | curve shape and efficiency point used for the eP80 model | component models, Pumps |
| | **Heat rejection** | | |
| 18 | datasheets/Hydac_OK-ELD_E5805-3-08-16 | radiator: whole catalogue family fitted for the radiator model (D92) | component models, Radiator; cooling notes |
| 19 | Martin_1996_CEP_chevron-plate-HX | chevron-plate friction and heat transfer: chiller and fast-charge HX models | component models, Chiller; cooling notes |
| 20 | datasheets/SWEP_B427_datasheet | plate geometry and mass of the Track 1 fast-charge HX (D71) | cooling notes |
| | **Small parts** | | |
| 21 | datasheets/HYDAC_LF_InlineFilter_E12-E15 | filter F2 Δp and mass | small-parts notes; `small_parts.py` |
| 22 | datasheets/Rheinmetall_F0001_CoolantValves_2-3way | 3-way valve data (V3 radiator bypass, D70) | small-parts notes |
| 23 | datasheets/Rheinmetall_F0054b_2WayInlineCSV | 2-way inline valve (V2 fast-charge isolation, D71) | small-parts notes |
| 24 | datasheets/Rheinmetall_CoolantValves_page | valve family overview (flow limits, Δp) | small-parts notes; `small_parts.py` |
| 25 | datasheets/Rheinmetall_ProportionalCoolantValve_page_de | proportional valve (V1 split valve) | small-parts notes |

## Tier 2: the evidence behind the decisions

Validation cases, family data and candidate data that decided or checked a model or a selection.

| # | File | Role | Where |
|---|------|------|-------|
| | **Inverter: CFD validation and selection** | | |
| 26 | Osman_2024_JEP_SiC-modular-manifold-embedded-heat-sink | jet onto pins: CFD validation case R1/R4; the Phase 1 package and chip basis | CFD appendix; inverter report |
| 27 | Osman_2021_GaTech-MS-thesis_jet-impingement-enhanced-surfaces-SiC | part-by-part check of the Phase 1 model (D38), jet-on-pin correction | inverter report, Introduction |
| 28 | You_2024_ICHMT_multi-directional-graded-TPMS-electronics-cooling | measured gyroid: CFD validation R5 | CFD appendix |
| 29 | Lee-Kim_2024_IJHMT_manifold-microchannel-pin-fins | manifold pins (the brief's micropillar paper): CFD validation R8, candidate C2 | CFD appendix; inverter report |
| 30 | Sung-Mudawar_2008_IJHMT_single-phase-hybrid-microchannel-microjet | hybrid jets into channels: CFD validation R9, the Sung-type finalist | CFD appendix; inverter report |
| 31 | Sung-Mudawar_2008_IJHMT_low-temp-hybrid-microchannel-microjet-1ph-2ph | hybrid jet data used in R9 | CFD appendix |
| 32 | Waye_2014_NREL_jet-impingement-microfinned-inverter | vehicle test of jets + microfins: evidence for candidate B | inverter report, App. A |
| | **Family checks of the component models (D92--D94)** | | |
| 33 | Schumacher_2024_ApplSci_gerotor-eop-cold-start | measured gerotor pump: slip ∝ μ^−0.66 and Wilson torque in the pump model | component models, Family checks |
| 34 | datasheets/Wolfspeed_EAB450M12XM3_Datasheet | switching energy at 600 / 800 V: voltage exponent of the inverter model | component models, Family checks |
| 35 | datasheets/Wolfspeed_CAB525F12XM3_Datasheet | idem | idem |
| 36 | datasheets/Wolfspeed_CAB760M12HM3_Datasheet | idem | idem |
| 37 | datasheets/Wolfspeed_CAB400M12XM3_Datasheet | idem (the outlier, K_V ≈ 2.2) | idem |
| 38 | datasheets/EMP_OP80_QuickStartGuide | EMP OP40/OP80/OP3530 displacements and maximum flows: η_v range; pump candidate (D62) | pump notes; Family checks |
| 39 | datasheets/Batemo_CellExplorer_BYD-Blade-C102F | LFP family cell: heat-law hold-out check; fast-charge candidate | Family checks; battery notes |
| 40 | datasheets/Batemo_CellExplorer_Tesla-4680 | NMC family cell: heat-law hold-out check; candidate | Family checks; battery notes |
| 41 | datasheets/Batemo_CellExplorer_LG-E63B | NMC cell: no usable energy plateau (excluded from the hold-out); candidate | Family checks; battery notes |
| 42 | Song_2023_Energies_EV-heat-pump-R1234yf-COP | measured R1234yf EV system COP vs condenser temperature (3.52 / 3.05 / 2.01 at 20 / 30 / 40 °C): compressor-COP check, pessimistic COP × 0.8 (D95) | component models (conservatism); total design D95 |
| 43 | datasheets/Remy_HVH250_ApplicationManual_2011 | HVH250 power–speed curves at 200–700 V DC: the motor envelope's 700 V points and the 150 kW peak framing (D95) | component models, Motor |
| 44 | datasheets/HYDAC_OK-ELD_E5805_catalogue | PDF edition of the OK-ELD catalogue: Δp factor K vs viscosity (0.35 at 10 mm²/s), fan and mass data | prototype radiator Δp; source_gaps research report |
| 45 | datasheets/HYDAC_HEX_IndustrialCoolers | HYDAC rates its coolers on ISO VG 46 at 60 °C: chart UA conservative for AC-110 (B22) | source_gaps research report; request.md |
| | **Battery: cell selection and cold behaviour** | | |
| 46 | datasheets/BYD_C102F_PushEVs | BYD Blade C102F specification: fast-charge candidate (D58) | battery notes |
| 47 | datasheets/LGChem_E63_Datasheet | LG E63 specification: candidate (fails 4.8 C) | battery notes |
| 48 | datasheets/Panasonic_NCR21700A_KinStar | 21700 cell: candidate | battery notes |
| 49 | datasheets/Samsung_INR21700-50E_Datasheet | 21700 cell: candidate | battery notes |
| 50 | datasheets/BatteryDesign_Tesla-4680 | 4680 data for the candidate screening | battery notes |
| 51 | datasheets/BatteryDesign_21700-Cylindrical | 21700 data for the candidate screening | battery notes |
| 52 | datasheets/BatteryDesign_Specific-Heat-Capacity | cell c_p ranges for the screening | battery notes |
| 53 | datasheets/BatteryDesign_Thermal-Conductivity | in-plane / through-plane k of cells | battery notes |
| 54 | Wu_2021_IOP-EES_LFP-EIS-temperature | LFP resistance × 4.33 at −20 °C: the Arrhenius factor of the cell model, cold start | component models, Battery |
| 55 | Hackmann_2022_P3_cell-behaviour-low-temperatures | cold-resistance cross-check (≈ 5× at −20 °C, illustrative) | prototype record (cold start) |
| | **Small parts: candidates of the valve selections** | | |
| 56 | datasheets/AMOT_ModelE_ThermostaticValve_0820rev16 | thermostatic V3 candidate, rejected (no element fits, D70) | small-parts notes |
| 57 | datasheets/CircleSeal_CheckValves_Catalog | V5 check valve, chosen if V2 stays normally open (D72) | small-parts notes |
| 58 | datasheets/Bonomi_S250_InlineSpringCheck | V5 candidate | small-parts notes |
| 59 | datasheets/SpiraxSarco_DCV4_DiscCheck_TI-P134-04 | V5 candidate | small-parts notes |

## Tier 3: benchmarks, comparisons and reviews

Used to place the design against production hardware and the literature; no design number depends on them.

| # | File | Role | Where |
|---|------|------|-------|
| | **Benchmarks against production** | | |
| 60 | Moreno_2022_JEP_EDV-power-electronics-thermal-management-review | NREL R″ and pumping power of the Leaf, Accord and i3 inverters | inverter report, Benchmark |
| 61 | Boyd_2022_ElectronicsCooling_battery-cold-plate-characterization | industry-typical battery cold plate: the battery benchmark | battery notes, Benchmark |
| 62 | AlHaddad_2025_ECM-preprint_EV-TMS-Leaf-Bolt-Model3 | Argonne: thermal architectures of Leaf Plus, Bolt and Model 3; final drives | brief-items draft §4.1; gear-ratio check |
| | **System and battery reviews** | | |
| 63 | Khalaf_2025_JTAC_BTMS-review-OEM-strategies | battery-cooling review with an OEM table (Tesla glycol, i3 refrigerant, Leaf air) | battery notes; brief-items draft |
| 64 | Das_2026_CleanEnergy_small-EV-BTMS-review | evaluation metrics, integration penalties, certification list | battery notes |
| 65 | Esen_2026_JTAC_integrated-TMS-heat-pump-cold-climate-review | integrated TMS, heat pumps, cold climate | battery notes; prototype record |
| 66 | Rallabandi_2024_EnergyTech_battery-cooling-review | battery-cooling review (OEM attributions partly implausible) | battery notes |
| 67 | Priyadi_2025_MESI_battery-cooling-systematic-review | short systematic review (air / liquid / PCM / TEC) | battery notes |
| 68 | Roe_2022_JPS_immersion-cooling-li-ion-batteries-review | battery immersion review | battery notes |
| 69 | Dhamodharan_2026_ATE_AC-110-static-immersion-battery | AC-110 static immersion experiment (same fluid) | battery notes |
| 70 | Zhao_2026_ATE_corrugated-fin-immersion-battery-optimisation | corrugated fins in immersion: surface-feature alternative (not adopted) | battery notes (SDI appendix, condensed) |
| 71 | Suresh_2024_JPCS_wavy-fin-immersion-multichip | wavy fins in immersion (not adopted) | idem |
| 72 | Wang_2025_CSTE_topology-optimised-battery-cold-plate | cold-plate alternative | idem |
| | **Cabin and auxiliary loads** | | |
| 73 | DOE-ANL_2024_program-record_cold-ambient-BEV | HVAC load in the cold (1.8--3.7 kW): the cabin heater of the cold start | cold-start model basis |
| 74 | Farrington_1999_NREL-EVS16_AC-loads-cabin-soak | order of magnitude of the cabin A/C load | prototype record (power chain) |
| 75 | ADAC_2024_web_EV-AC-consumption-heat-test | primary A/C load: Tesla Model Y 1,3–1,5 kW at 35 °C, 20 °C set point (A3, replaces the ArenaEV citation) | request.md; prototype record [S26] |
| 76 | ADAC_2022_web_EV-heating-test | heating at −10 °C: warm-up 1.5–2.3 kWh, hold 1.5–2 kW | total design @td-cold background; source_gaps research report |
| 77 | datasheets/Sanden_eCompressor_Brochure_2025 | e-compressor rating point (SHS33: 5 kW at 5000 rpm): compressor capacity at 40 °C | source_gaps research report; request.md |
| 78 | Petr_2022_SV-JME_single-speed-reducer-efficiency | measured single-speed reducer: 94.8 % max, ≈ 50 % at low load (B9) | source_gaps research report; request.md |
| 79 | LighteningEnergy_2013_US8350526_charger-fed-battery-coolant | prior art: charger-fed insulating oil through the cells (≈ 300 kW, ≥ 44 L/min), fast-charge option B (B15) | request.md Done |
| 80 | datasheets/Remy_HybridApplicationManual_Rev2_2013 | back-EMF vs temperature of the HVH series (motor background) | source_gaps notes |
| 81 | datasheets/Infineon_HPD-CoolSiC_NPI-brief | 8 SiC chips per switch in FS03MR12A6MA1B (B11) | request.md; inverter benchmark |
| | **Gyroid / TPMS background** | | |
| 82 | Kaur-Singh_2021_NHTA_gyroid-vs-SchwarzP-flow-thermal | why the gyroid among TPMS | gyroid background |
| 83 | Liu_2024_ApplSci_TPMS-heat-exchangers-additive-manufacturing | printed TPMS heat exchangers; thin-wall limits | gyroid background |
| 84 | Beer-Rybar_2024_Processes_modified-gyroid-TPMS-heat-exchanger | combined sheet/skeletal gyroid (unvalidated CFD) | gyroid background |
| 85 | Fu_2026_JMEP_multilayer-gyroid-mechanical-thermal | mechanical strength of graded gyroids | gyroid background |
| 86 | Jones-Jackson_2021_TPEL_jet-impingement-power-electronics-review | jet-impingement review | inverter background |

## Tier 4: Phase 1 background and superseded parts

Sources of the first, correlation-based inverter study (not in the shared set), and datasheets of parts that were not
chosen or were dropped. Kept as the record.

| # | File | Role | Where |
|---|------|------|-------|
| | **Phase 1 inverter candidates (correlation study)** | | |
| 87 | Womac_1993_JHT_liquid-jet-impingement-correlations-FC77 | jet correlations (candidate B) | Phase 1 record |
| 88 | Li-Garimella_2001_IJHMT_Prandtl-effects-confined-jet-impingement | Prandtl effects on confined jets | Phase 1 record |
| 89 | Kosar-Peles_2006_JHT_micro-pin-fin-heat-sink-thermal-hydraulic | micro pin fins | Phase 1 record |
| 90 | Ndao-Peles-Jensen_2012_IJHMT_micro-pin-fins-impinging-jet | micro pins under a jet | Phase 1 record |
| 91 | Moreno_2013_JTSEA_microstructured-surfaces-jet-impingement | microstructured surfaces under jets | Phase 1 record |
| 92 | Feng-Kim-Lu_2010_JHT_semi-empirical-pin-fin-heat-sink-impinging-jet | hot-gas jet onto pins (not jet cooling; citation withdrawn 11-15) | Phase 1 record |
| 93 | Renfer_2011_ExpFluids_vortex-structure-pressure-drop-micro-pin-cavities | laminar / transition in pin arrays | Phase 1 record |
| 94 | Chamanroy-Khoshvaght_2019_IJTS_wavy-miniature-heat-sink-wavy-pin-fins | wavy channels, checked and rejected (D21) | Phase 1 record |
| 95 | Drummond_2018_IJHMT_hierarchical-manifold-microchannel-two-phase | two-phase manifold | Phase 1 record |
| 96 | Jung_2019_IJHMT_embedded-cooling-3D-manifold-vehicle-PE | 3-D manifold | Phase 1 record |
| 97 | Gilmore_2020_IJHMT_open-manifold-microchannel-reduced-dp | open manifold, reduced Δp | Phase 1 record |
| 98 | Huang_2017_ATE_slotted-microchannel-metal-foam-header | slotted microchannel | Phase 1 record |
| 99 | Cheng_2023_IJHMT_manifold-microchannel-corrugated-bottom-nanofluid-jet | corrugated manifold | Phase 1 record |
| 100 | Sung-Mudawar_2006_IJHMT_single-phase-hybrid-slot-jet-microchannel | single-phase hybrid slot jet | Phase 1 record |
| | **Two-phase options (dropped, D44)** | | |
| 101 | Sung-Mudawar_2006_IJHMT_CHF-correlation-hybrid-slot-jet-microchannel | hybrid CHF correlation (E2--E7) | Phase 1 record |
| 102 | Mudawar-Wadsworth_1991_IJHMT_CHF-confined-slot-jet-dielectric | slot-jet CHF | Phase 1 record |
| 103 | datasheets/Chemours_2018_Opteon-SF33_TDS | R-1336mzz(Z) properties | Phase 1 record |
| 104 | Wang_2026_ATE_R1336mzzZ-vs-R141b-flow-boiling-microchannel | R-1336mzz(Z) flow boiling | Phase 1 record |
| 105 | datasheets/3M_Novec649_TDS_de | Novec 649 properties (fluid discussion 11-08) | Phase 1 record |
| | **Parts not chosen or dropped** | | |
| 106 | datasheets/Samsung_SDI_94Ah_Datasheet | the dropped first battery cell (fails DOE 2024 peak and 4.8 C) | battery notes, appendix |
| 107 | datasheets/AKG_CoolLine_DSeries_Datasheet | radiator candidate (D63, not chosen) | cooling notes |
| 108 | datasheets/ASA_TT11_Rail_Datasheet | radiator candidate (D63, not chosen) | cooling notes |
| 109 | datasheets/YASA_P400R_Datasheet_Rev14 | axial-flux motor candidate (D64, not chosen) | motor notes |
| 110 | datasheets/Concentric_600W_eWP_Datasheet | water-pump candidate for the fast-charge loop (not chosen) | prototype record |
| 111 | datasheets/Concentric_WP150HV_Datasheet | HV water pump, considered (not chosen) | none |

## Keeping this file sorted

When a file is added to or removed from `refs/`, or starts or stops being used:

1. Run `.venv/bin/python tools/refs_index.py`. It lists every file that is not listed here, listed but missing from
   `refs/`, used nowhere, or used only in deprecated records. `--all` shows every file with its counts:
   - *shared*: file-name and citation-key mentions in the shared reports;
   - *code*: mentions in `calc/` and `tools/`;
   - *alias*: approximate "Surname 2024" or model-number mentions;
   - *deprec*: mentions in the deprecated records and team briefs.
2. Place the file by its role in the current design, not by date:
   - Tier 1 if a design number depends on it;
   - Tier 2 if it decided or checked a model or a selection;
   - Tier 3 if it is a benchmark, comparison or review;
   - Tier 4 for Phase 1 background and parts not chosen.
   Within a tier, put it in its part group.
3. Renumber, then update the date and the document count at the top. The script should report no flags apart from
   intentional Tier 4 entries.
