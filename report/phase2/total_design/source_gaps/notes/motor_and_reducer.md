# Drivetrain efficiency sources: HVH250-090 at high DC voltage (B20) and single-speed reducer efficiency (B9)

Research date: 2026-12-03. Web search plus PDF text extraction (pdftotext) and page renders. Values marked "eye-read" were read off a rendered plot by eye (about ±5 kW / ±10 N·m). Nothing here is digitised with a tool.

Files already in `refs/` (not re-downloaded): `refs/datasheets/BorgWarner_HVH250_ProductSheet.pdf`, `Remy_HVH250-090-SOM_DataSheet.pdf` (the same file as the EV West REM-03 sheet below), `Remy_HVH250_090_115_Specs_2010.pdf`.

## Q1 (B20): Is an HVH250-090 efficiency or loss map at 600–800 V DC public? What data show how the motor depends on voltage?

### Takeaway
I found no public HVH250-090 (or -115/-150) **efficiency or loss map** at 600–800 V DC. Every map I found is at 320–400 V DC, or its bus voltage is not stated. There is one public source of **voltage-dependence data**: the 2011 Remy *HVH250 Application Manual* (preliminary draft). It gives peak and continuous **torque-speed and power-speed curves at 200, 300, 400, 500, 600 and 700 V DC** for the -060S/D, -090S/D and -115S/D variants (pp. 9–14), plus back-EMF constants vs temperature. It has curves only, with no efficiency data. This manual is not yet in `refs/` and is the item to fetch.

### Cited findings
**The voltage-sweep source (new, highest value)**
- Remy, *HVH250 Application Manual*, preliminary draft "HVH250 MotorManual20110407.doc", 31 pp., 2011. Direct PDF: https://wiki.neweagle.net/images/archive/a/a6/20140501174637!HVH250_MotorManual20110408.pdf (old link https://www.neweagle.net/support/wiki/images/archive/a/a6/20140501174637!HVH250_MotorManual20110408.pdf redirects here). Contents below are tabulated values from the PDF text: [Remy HVH250 Application Manual 2011](https://wiki.neweagle.net/images/archive/a/a6/20140501174637!HVH250_MotorManual20110408.pdf)
  - Table 1 "Typical ratings" (p. 6). All variants: max bus voltage 700 V DC. Max current 300 A_rms for S (series), 600 A_rms for D (dual path). Cooling: Dexron VI ATF, 5–15 L/min, 60 µm filter.
  - Table 1 ratings are given **at 320 V DC, 100 °C inlet oil, 10 L/min** (peak = 30 s minimum):

    | Variant | Peak torque / power / at rpm | Continuous torque / power / at rpm | Mass (total / cartridge) | Rotor inertia |
    |---|---|---|---|---|
    | 090S | 310 N·m / 80 kW / 2400 | 210 N·m / 60 kW / 2600 | 50 / 35 kg | 0.054 kg·m² |
    | 090D | 320 N·m / 140 kW / 4100 | 160 N·m / 100 kW / 5700 | 50 / 35 kg | 0.054 kg·m² |
    | 115S | 400 N·m / 80 kW / 1800 | 270 N·m / 60 kW / 2000 | 57 / 42 kg | 0.069 kg·m² |
    | 115D | 400 N·m / 150 kW / 3500 | 210 N·m / 100 kW / 4400 | 57 / 42 kg | 0.069 kg·m² |
    | 060S / 060D | 210 N·m / 70 / 140 kW | 110 N·m / 45 / 90 kW | 37 / 28 kg | 0.048 kg·m² |

  - Temperature derating curve (% current vs temperature, p. 7): "Demagnetization will occur at 180C". Back-EMF coefficient vs rotor temperature is given as a plot in V_dc/krpm (p. 7).
  - **p. 11, Fig. "HVH250-090S"**: torque-speed and power-speed curves, peak (dashed) and continuous (solid), one pair per bus voltage from 200 to 700 V DC, 0–10 000 rpm. Eye-read from a 200 dpi render:

    | V_DC | Peak power max (kW, rpm) | Continuous power plateau (kW) |
    |---|---|---|
    | 200 | ≈ 53 (≈ 2000) | ≈ 44 |
    | 300 | ≈ 74 (≈ 2600) | ≈ 59 |
    | 400 | ≈ 97 (≈ 3500) | ≈ 75 |
    | 500 | ≈ 121 (≈ 4000) | ≈ 93 |
    | 600 | ≈ 147 (≈ 4800) | ≈ 113 |
    | 700 | ≈ 180 (≈ 5800) | ≈ 138 (from ≈ 7000 rpm) |

    Torque plateaus are ≈ 310 N·m (peak) and ≈ 210 N·m (continuous) at every voltage. Only the corner speed changes, roughly in proportion to V_DC. The plot's cooling and temperature conditions are not stated on that page; Table 1 conditions (100 °C oil, 10 L/min) probably apply.
  - **p. 12, Fig. "HVH250-090D"**: same format. Peak torque ≈ 320 N·m; continuous ≈ 165 N·m. Peak power at 700 V rises to ≈ 330 kW at 10 000 rpm (eye-read, still rising at the plot edge, so it is current/voltage-limited rather than thermally limited). Peak at 600 V ≈ 270 kW, at 500 V ≈ 210 kW, at 400 V ≈ 175 kW. Continuous ≈ 170 kW at 10 000 rpm at 700 V.
- Remy, *Hybrid Application Manual Rev. 2.0* (2013-09-25), 28 pp. Direct PDF: https://wiki.neweagle.net/images/c/c2/Remy_Hybrid_Application_Manual_Rev_2-TRB-9-25-2013.pdf. It lists 8 HVH250 configurations (90/115 mm, Series/Dual path, Oil/WEG, assembly/cartridge, p. 3). "Voltages up to 700 V". **Table of open-circuit line-to-line back-EMF constant (V_rms/krpm)** (p. 16): series 90 mm 45.7 at 20 °C, 40.5 at 100 °C, 37.6 at 140 °C; series 115 mm 58.4 / 51.8 / 48.0; dual path 90 mm 22.9 / 20.3 / 18.8; dual path 115 mm 29.2 / 25.9 / 24.0. "Oil cooled machines typically have up to 40% better continuous performance than a WEG cooled system" (p. 15). Stator end-turn limit 160 °C (p. 15). It has no efficiency maps. [Remy Hybrid Application Manual Rev 2.0](https://wiki.neweagle.net/images/c/c2/Remy_Hybrid_Application_Manual_Rev_2-TRB-9-25-2013.pdf)

**Datasheets and other public maps (all ≤ 400 V or voltage not stated)**
- Remy HVH250-090-SOM datasheet REM-03 08/11 (= `refs/datasheets/Remy_HVH250-090-SOM_DataSheet.pdf`): operating conditions are coolant inlet up to 90 °C, 5–30 L/min, DC bus up to 700 V, peak current 300 A_rms, rated peak time 60 s, Dexron VI, cartridge 34 kg / assembly 49 kg, inertia 0.067 kg·m². It notes that ratings "are based on typical operating conditions as noted on the performance graphs". [EV West copy](https://www.evwest.com/support/REM-03_HVH250_DataSht_master.pdf)
- A DIY forum user reports that sales sheets for the HVH250-090-SOC3/-115-SOC3 state "320 VDC nom", while the -090-SOM sheet shows curves to 700 V DC. This is anecdotal and I did not verify it. [DIYElectricCar forum](https://www.diyelectriccar.com/threads/tahoe-hybrid-remy-hvh250-model-voltage-rating.175002/)
- x-engineer.org re-plots BorgWarner HVH250 torque and efficiency maps "at 400 V nominal voltage, extracted from the pictures provided by the supplier (BorgWarner)", with a DC limit of 700 V. This is a secondary copy at 400 V. [x-engineer EV design](https://x-engineer.org/ev-design-electric-motor/)
- Silicon Mobility, EVS34 paper (2021): a measured test of the HVH250-090-SOM with an FPCU-controlled inverter **at 400 V DC**, not at high voltage (per the search snippet; I did not read the full text). Direct PDF: [EVS34 full paper](https://www.silicon-mobility.com/silicon-mobility/wp-content/uploads/2021/06/EVS34_FullPaper_v14.pdf)
- The University of Washington MS thesis (A. S. Gowda, 2015) uses Remy HVH250 efficiency data in Autonomie (Figs 16–18). It is a model input, not a dyno test, and the bus voltage is not given in the snippet. [UW thesis PDF](https://digital.lib.washington.edu/server/api/core/bitstreams/5ed74a1d-75c6-4dc1-80f4-f4d2801d7738/content)
- A ResearchGate electric-tractor model uses "Remy HVH250-090 motor maps", max 320 N·m, 12 000 rpm. This is a secondary use. [ResearchGate figure](https://www.researchgate.net/figure/Electric-motor-speed-torque-and-efficiency-map_fig3_353214209)
- I found no NREL, ORNL or ANL test of an HVH250, and no Cascadia Motion document with an HVH250 efficiency map at > 400 V. The search returned nothing relevant (see Gaps).

### Inferences (mine, not from a source)
- **Below the corner speed for a given voltage**, the 090S torque limit is the same at every voltage (p. 11). At a given (torque, speed) operating point in that region, the phase current and therefore the copper loss are set by torque. The flux, and therefore the fundamental iron loss, is set by speed and torque. So the motor's fundamental losses there should be almost independent of V_DC. A higher V_DC mainly adds PWM-ripple harmonic loss (larger current ripple at the same switching frequency). This is a qualitative argument, and no HVH250 data quantify it.
- **Above the 400 V corner speed** (≈ 3500 rpm peak at 400 V for the 090S), the 400 V map is in field weakening, with extra d-axis current and copper loss. At 700 V the same point is still in the constant-torque region, so the motor loss there should be **lower** at 700 V. Using a 400 V map at 700 V is therefore conservative for the motor in that region, which agrees with the ×1.32 factor.
- **The 150 kW extrapolation is inside the published 700 V envelope** for the 090S: peak ≈ 180 kW at ≈ 5800 rpm and continuous ≈ 138 kW (eye-read). It is not an extrapolation beyond the rating. 150 kW continuous would be just above the 090S continuous curve at 700 V (≈ 138 kW). At 100 °C oil, 10 L/min, it is a peak (≥ 30–60 s) operating point, not a continuous one. Which variant (S or D) the project's model represents should be checked against `component_models.py`; the 090D carries 150 kW continuously at 700 V above ≈ 9000 rpm.
- Back-EMF check: 45.7 V_rms/krpm (series 90 mm, 20 °C) × 10 krpm = 457 V_rms line-to-line. That exceeds what 400 V DC can supply (with SVPWM ≈ 0.707 × V_DC = 283 V_rms) but not what 700 V DC can supply (≈ 495 V_rms). This agrees with the 090S reaching 10 000 rpm without deep field weakening only at ≈ 700 V.

### Gaps
- No efficiency or loss map at 600–800 V DC for any HVH250 variant was found in public sources: not BorgWarner product sheets, not Remy archives, not Cascadia Motion, not ORNL/NREL/ANL, not FSAE reports, not theses. The only way to get one is to request it from BorgWarner or Cascadia Motion (support/application engineering). Cascadia's own documentation was not reached in this session. Formula Student HVH250 dyno reports were not found.
- The plot conditions (coolant temperature, flow) for the p. 11–12 voltage sweeps are not printed on those pages. The manual is marked "Preliminary Draft" (2011). It covers the -090S/-090D, not the later BorgWarner -090-SOM/-DOM/-SOC3 product codes, which may differ in winding.
- The HVH250-150 variant was not found in any of these sources (the 2011 manual covers -060/-090/-115 only).

## Q2 (B9): What efficiency do the eGearDrive and comparable single-speed reducers reach across their operating range?

### Takeaway
BorgWarner gives only a single marketing figure for the eGearDrive: "> 97 %" (transverse single-speed). A longitudinal "32-01" variant is listed at "> 98 %". I found no public efficiency map for the eGearDrive. Independent measurements show that single-speed reducer efficiency is **high (≈ 95–98 %) at medium-to-high load** but **drops sharply at low torque / high speed** because of load-independent churning, bearing and seal losses. One small-vehicle reducer averaged ≈ 50 % over low-load driving cycles. A constant 0.97 is reasonable at the high-load points used for thermal sizing (peak/150 kW), and optimistic for part-load and drive-cycle averages.

### Cited findings
- eGearDrive: "highly efficient gear train … delivering more than 97 percent efficiency" (trade-press reproduction of the BorgWarner release; marketing figure, conditions not stated). [Automotive World](https://www.automotiveworld.com/news-releases/borgwarners-egeardrive-transmission-launches-geelys-first-electric-vehicle/)
- DirectIndustry product listings: single-speed transverse eGearDrive "high efficiency (> 97 %)"; 32-01 longitudinal eGearDrive "> 98 %". These are supplier catalogue figures with no conditions. [DirectIndustry 2693286](https://www.directindustry.com/prod/borg-warner/product-141660-2693286.html); [DirectIndustry 2693291](https://www.directindustry.com/prod/borg-warner/product-141660-2693291.html)
- An ORNL multi-speed transmission study (medium-duty PEDV) cites a single-speed gearbox efficiency of 93.4 %. Its Eaton-supplied input was "speed dependent: from 98 % at low speeds down to 86 %" (search snippet; I did not verify the page or conditions). [ORNL Pub208700](https://info.ornl.gov/sites/publications/Files/Pub208700.pdf); [OSTI 1418158](https://www.osti.gov/servlets/purl/1418158)
- ORNL 2012 Nissan Leaf benchmarking measured the motor and inverter only (combined > 96 % peak). Leaf final-drive ratio is reported inconsistently across ORNL documents (7.94 / 7.93 / 8.38), and the transaxle efficiency itself was not measured in the documents found (search snippet). [ORNL APE006 2013 slides](https://www.energy.gov/sites/prod/files/2014/03/f13/ape006_burress_2013_o.pdf); [ORNL/TM-2013/498](https://info.ornl.gov/sites/publications/files/Pub46377.pdf)
- Petr et al., "Measuring the Efficiency of Reduction Gearboxes for Electric Utility Vehicles during Specific Driving Cycles", Strojniški vestnik – J. Mech. Eng. 68(5) (2022) 303–313, DOI 10.5545/sv-jme.2021.7437, CC BY 4.0. Measured on a powertrain bench (two dynamometers) on three driving cycles. The gearbox is a single-speed, 11.447:1, max input 150 N·m, 6000 rpm, oil at ≈ 26–28 °C, ambient ≈ 24 °C. Maximum efficiency 94.8 %; "around 50 % in the predominant areas of driving cycles" (low load). It quotes typical car manual-gearbox efficiency of 92–97 %, spur-gear pair efficiency 99–99.8 %, and bevel gears 90–93 % (its ref. [7]). Measured; small utility vehicle, not a passenger-car reducer. Direct PDF: [SV-JME PDF](https://www.sv-jme.eu/wp-content/uploads/ns_articles/files/ojs30/125/628cbf9d8042e.pdf)
- "Power Loss Evaluation of an E-Axle Gearbox Considering the Influence of Gear Oil Factors", Lubricants 12(1):11 (2024). Measured at 50 °C and 80 °C oil. A low-viscosity BEV 75W-80 oil gained up to 1.04 percentage points of efficiency over 75W-90 at 80 °C (search snippet; full text not read). [MDPI Lubricants](https://doi.org/10.3390/lubricants12010011)
- KTH/DiVA thesis "Drag loss and efficiency analysis of an electric vehicle …" (two-stage EV reduction gearbox): efficiency fell at high speed, especially at low torque, and the differences between lubricants grew at low temperature and low speed (search snippet; full text not read). Direct PDF: [DiVA FULLTEXT01](https://www.diva-portal.org/smash/get/diva2:2040062/FULLTEXT01.pdf)
- Review in Energies 14 (2021) 7805, "Losses in Efficiency Maps of Electric Vehicles: An Overview". It cites the NTN in-wheel reducer map (Itoh, Sakai, Makino, NTN Tech. Rev. 79 (2011) 22–28, Figs 4–5 p. 25): "efficiency of the reducer is larger than 95 %" across the torque-speed envelope (in-wheel reducer, not a central single-speed unit). It gives gearbox efficiency as the product of bearing and mesh efficiencies, η = η_b^N_b · η_m^N_m (its Eq. 8, after Lynwander). [Energies review PDF](https://researchnow-admin.flinders.edu.au/ws/portalfiles/portal/49339837/energies_14_07805_v2.pdf)
- Durack, "Automotive Traction Drive Speed Reducer Efficiency Testing" (ResearchGate PDF, 403 when fetched; content not read). This is a traction-drive (Silk Drive-type) fixed-ratio reducer with a measured efficiency map, not a gear reducer. [ResearchGate link](https://www.researchgate.net/profile/James-Durack-2/publication/349419531_Automotive_Traction_Drive_Speed_Reducer_Efficiency_Testing/links/608b4936299bf1ad8d68e7c4/Automotive-Traction-Drive-Speed-Reducer-Efficiency-Testing.pdf)

### Inferences
- For the eGearDrive 9.07:1 (two-stage helical plus differential), a mesh/bearing product estimate gives about 0.99^2 for the meshes × about 0.995^n for the bearings ≈ 0.96–0.97 at rated load. This agrees with BorgWarner's "> 97 %" being a best-point (high-load) value.
- Thermal sizing uses peak and 150 kW points (high load), so 0.97 is reasonable there. The heat the reducer puts into its oil at 150 kW and η = 0.97 is ≈ 4.5 kW. For a conservative oil/heat check, 0.95–0.96 would be safer (≈ 6–7.5 kW at 150 kW input). If the reducer shares the dielectric loop, that heat matters.
- For energy and drive-cycle use, a constant 0.97 overstates part-load efficiency. Load-independent drag losses (oil churning, seals, bearings) dominate at low torque and high speed, and at cold oil.

### Gaps
- No public measured efficiency map of the eGearDrive (any variant), the Tesla, Nissan Leaf or BMW i3 reducer was found. The ORNL benchmarking reports read so far measure motor and inverter, not transaxle efficiency. ANL's Downloadable Dynamometer Database gives vehicle-level data from which a combined drivetrain efficiency could be backed out, but it was not checked in this session.
- The ORNL Pub208700 "98 % → 86 %" Eaton curve was seen only in a search snippet. Check the page and conditions before citing it.
- The Lubricants 2024 and DiVA thesis numbers (efficiency vs torque/speed/oil temperature) were not extracted. Read the full texts if a torque/speed-dependent reducer loss model is wanted.

## PDF URLs for `refs/` (not downloaded into the project)
1. Remy HVH250 Application Manual 2011 (voltage-sweep curves, 200–700 V DC): https://wiki.neweagle.net/images/archive/a/a6/20140501174637!HVH250_MotorManual20110408.pdf
2. Remy Hybrid Application Manual Rev 2.0 2013 (back-EMF table): https://wiki.neweagle.net/images/c/c2/Remy_Hybrid_Application_Manual_Rev_2-TRB-9-25-2013.pdf
3. Silicon Mobility EVS34 (HVH250-090SOM tested at 400 V): https://www.silicon-mobility.com/silicon-mobility/wp-content/uploads/2021/06/EVS34_FullPaper_v14.pdf
4. Petr et al. 2022 SV-JME (measured single-speed reducer): https://www.sv-jme.eu/wp-content/uploads/ns_articles/files/ojs30/125/628cbf9d8042e.pdf
5. Energies 14:7805 (2021) loss-map review: https://researchnow-admin.flinders.edu.au/ws/portalfiles/portal/49339837/energies_14_07805_v2.pdf
6. ORNL multi-speed transmission (single-speed 93.4 %, Eaton curve): https://info.ornl.gov/sites/publications/Files/Pub208700.pdf
7. DiVA thesis on EV reducer drag loss: https://www.diva-portal.org/smash/get/diva2:2040062/FULLTEXT01.pdf
8. UW Gowda 2015 thesis (HVH250 maps in Autonomie): https://digital.lib.washington.edu/server/api/core/bitstreams/5ed74a1d-75c6-4dc1-80f4-f4d2801d7738/content
