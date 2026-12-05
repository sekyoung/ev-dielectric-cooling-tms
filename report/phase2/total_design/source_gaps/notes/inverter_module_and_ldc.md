# Inverter module (FS03MR12A6MA1B) chip area and losses, and LDC efficiency

Research date 2026-12-03. Nothing was downloaded into the project. PDFs fetched for reading were kept in a scratch folder only.
Confidence marks used below: **[P]** = primary source read directly (page or table given); **[S]** = secondary source or search-engine snippet that was not read in full; **[U]** = unverified.

## B11: How many SiC dies per switch, what die size and total SiC area per switch in FS03MR12A6MA1B?

### Takeaway
The die count is confirmed by Infineon: **8 chips per switch** in the 400 A FS03MR12A6MA1B and 4 per switch in the 200 A FS05MR12A6MA1B. **No public source gives the die size.** The only area figure found is "200 mm² SiC MOSFET", and it comes from a search snippet of an Infineon-authored paper. If that figure is per switch (likely, but not confirmed), each die is about 25 mm² (for example 5 × 5 mm). Treat the area as unverified until the paper or a teardown is read.

### Cited findings
- [P] Infineon product brief (NPI sheet): "available in two variants with different chip counts 1200 V/400 A (8 chips per switch) and 1200 V/200 A (4 chips per switch)". Same sheet: T_vj,op = 150 °C, Si3N4 ceramic, direct-cooled PinFin baseplate, "higher power up to 250 kW". OPNs FS03MR12A6MA1BBPSA1 (SP001720764) and FS03MR12A6MA1LBBPSA1 (SP002725554), both AG-HYBRIDD-2. Source: [Infineon NPI "HybridPACK Drive CoolSiC" (1 page, hosted by All About Circuits)](https://www.allaboutcircuits.com/uploads/articles/NPI_1_HybridPACK%E2%84%A2_Drive_CoolSiC%E2%84%A2.pdf). Trade press repeats the same counts: [Electronic Design](https://www.electronicdesign.com/markets/automotive/article/21165328/electronic-design-sic-power-module-built-for-ev-traction-inverters), [Power Electronics News](https://www.powerelectronicsnews.com/infineon-launches-automotive-qualified-sic-power-module-for-ev-traction-inverters/).
- [P] Datasheet FS03MR12A6MA1B v1.00 (2021-03-23), p. 4, Table 4: R_DS(on) at I_D = 400 A and V_GS = 15 V is 2.75 mΩ typ / 3.70 max at 25 °C, 4.00 mΩ typ at 125 °C and 4.55 mΩ typ at 150 °C. Module lead resistance terminal to chip: R_CC'+EE' = 0.75 mΩ per switch at T_F = 25 °C (p. 3). The datasheet gives no chip size. Source: [Infineon datasheet PDF](https://www.infineon.com/assets/row/public/documents/10/49/infineon-fs03mr12a6ma1b-datasheet-en.pdf) (older URL: [fileId link](https://www.infineon.com/dgdl/Infineon-FS03MR12A6MA1B-DataSheet-v01_00-EN.pdf?fileId=5546d4627862c3e501787e48f6ef330c)).
- [S] A search snippet of the Infineon-authored paper "Benefits of new CoolSiC MOSFET in HybridPACK Drive package for electrical drive train applications" (ResearchGate 377231160; the full text returned HTTP 403) says a "1200 V/600 A" FS03MR12A6MA1B prototype "uses a 200mm2 SiC MOSFET". It was compared with an IGBT4/EDT2 chipset at V_DC = 400 V, f_sw = 8 kHz, I_D,max ≈ 450 A RMS. The 600 A rating differs from the 400 A production part, the snippet does not say whether 200 mm² is per switch or per chip, and the chip generation is early prototype. This is probably where the "200 mm²" caption comes from. Source: [ResearchGate entry](https://www.researchgate.net/publication/377231160_Benefits_of_new_CoolSiC_MOSFET_in_HybridPACK_TM_Drive_package_for_electrical_drive_train_applications).
- [P] For comparison, the 2017 HybridPACK Drive Si-IGBT/SiC-diode hybrid study from the same Infineon group gives chip areas explicitly: 3 × 100 mm² IGBT per switch (A_I = 300 mm²) and 3 × 50 mm² diodes (A_D = 150 mm²) for the 750 V module. The 200 mm² figure is **not** from this paper. Source: [ASTESJ 3(1) 2018, "Mission Profile Analysis of a SiC Hybrid Module…", p. 3 (Section 3)](https://www.astesj.com/publications/ASTESJ_030140.pdf).
- [S] Teardowns exist but are paywalled. LTEC sells "Infineon SiC Power Module of Hyundai IONIQ5 EV (2021) Rear Inverter Analysis Report" (FS03MR12A6MA1B and FS05MR12A6MA1B), which includes "onboard chip planar and cross-sectional structure analysis"; the public page gives no die numbers. Source: [LTEC report page](https://www.ltec-biz.com/en/report/infineon-sic-power-module-of-hyudai-ioniq5-ev2021-rear-invertor-analysis-report/). The same page confirms that the Ioniq 5 (E-GMP) rear inverter uses this module.
- [S] The System Plus/Yole public samples for HybridPACK Drive found online are IGBT versions only (FS820R08A6P2B, SP17332), and their die areas are redacted ("xxxx mm²"). No public System Plus summary of the CoolSiC HybridPACK Drive was found. Source: [System Plus sample PDF](https://medias.yolegroup.com/uploads/2019/02/Yole_Infineon_FS820R08A6P2B_HybridPACK_Drive_IGBT_Module_Sample_System_Plus_Consulting_SP17332.pdf).
- [S] Infineon's bare-die page lists 750 V and 1200 V CoolSiC MOSFET dies, but the page text that could be fetched did not include the product table, so no die dimensions were obtained. Source: [Infineon SiC bare dies](https://www.infineon.com/products/power/mosfet/silicon-carbide/baredies).
- [P] Infineon describes the CoolSiC HybridPACK Drive (introduced 2021) as a trench MOSFET and says G2 parts come in 750 V and 1200 V with various current ratings. No chip data is given. Source: [Infineon documentation, HybridPACK Drive](https://documentation.infineon.com/atv-high-power/docs/gvb1701056349559). G2 datasheets also give no chip area: [FS02MR12A8MA2B](https://www.infineon.com/assets/row/public/documents/10/49/infineon-fs02mr12a8ma2b-datasheet-en.pdf?fileId=8ac78c8c8eeb092c018f10b16f0042eb), [FS01MR12A8MA2B](https://www.infineon.com/assets/row/public/documents/10/49/infineon-fs01mr12a8ma2b-datasheet-en.pdf?fileId=8ac78c8c93956f500193b4e973de349d).

### Inferences
- With 8 dies per switch and 2.75 mΩ per switch at 25 °C (datasheet value, which may include part of the 0.75 mΩ lead path), each die is about 22 mΩ, i.e. the module uses roughly "20 mΩ-class" Gen1 1200 V trench dies in parallel. This is arithmetic from the [P] values, not a published die rating.
- If 200 mm² is per switch, each die is about 25 mm², and the area-specific resistance would be 2.75 mΩ × 2 cm² ≈ 5.5 mΩ·cm² at module level. That is plausible for a 1200 V Gen1 trench device once package resistance is included, but it is a consistency check, not a confirmation. If 200 mm² were per chip, the total would be 1600 mm² per switch, which would not fit six switches in a 154.5 × 100.5 mm package together with the dies of the other switches. So the "per switch" reading is the physically consistent one.
- For the thermal model, the 200 mm² figure should stay marked as [S] (one snippet of a prototype paper, with a 600 A rating rather than 400 A).

### Gaps
- No die dimensions (mm × mm) were found in any free source. The definitive sources are the LTEC Ioniq 5 report (paid), a System Plus/TechInsights report on the CoolSiC HybridPACK Drive (none found publicly), or the full text of the "Benefits of new CoolSiC MOSFET in HybridPACK Drive" paper (likely PCIM Europe; ask the library for the PDF).
- No die-level datasheet that matches the module's dies was identified.
- Chip counts for G2 (FS02MR12A8MA2B and others) were not found.

## B23: What per-switch losses (W) are published for this module at a stated operating point?

### Takeaway
**No independent per-switch loss figure (W) at a stated inverter operating point was found** for FS03MR12A6MA1B, whether from IPOSIM output, an application note, a paper or a vehicle efficiency map. The only usable independent check is the datasheet itself. Note that **its switching energies are specified at V_DS = 600 V**, which matters for our K_V = 1.3 scaling to 650–800 V.

### Cited findings
- [P] Datasheet v1.00, Table 4, pp. 4–5 (I_D = 400 A, R_G = 5.1 Ω, V_GS = −5/+15 V, **V_DS = 600 V**, L_σ = 20 nH):
  - E_on = 19.48 mJ at 25 °C, 19.85 mJ at 125 °C and 20.16 mJ at 150 °C.
  - E_off = 17.61 mJ at 25 °C, 17.95 mJ at 125 °C and 18.21 mJ at 150 °C.
  - The switching energies depend only weakly on temperature (+3.5 % from 25 to 150 °C).
  - R_thJF = 0.1 K/W typ and 0.1081 K/W max per MOSFET, measured with 10 dm³/min of 50/50 water-glycol at T_F = 60 °C.
  - T_vj,op runs from −40 to 150 °C.

  Source: [Infineon datasheet](https://www.infineon.com/assets/row/public/documents/10/49/infineon-fs03mr12a6ma1b-datasheet-en.pdf).
- [P] Infineon support says no SPICE model exists for this module and recommends IPOSIM, which reports conduction and switching losses separately. The thread contains no loss numbers. Source: [Infineon community thread](https://community.infineon.com/t5/MOSFET-Si-SiC/FS03MR12A6MA1B/td-p/372485).
- [P] Applied Sciences 10 (2020) 8024 (doi 10.3390/app10228024) models this exact module from its *target* datasheet v1.1. It uses per-device average conduction and switching losses per modulation period, with diode reverse recovery neglected. Its operating point is far from ours: V_DC = 300 V, f_sw = 25 kHz (reduced to about 10 kHz by the thermal algorithm). Losses appear only as time traces in Figs. 6–9, and no table of W per switch is given. The method can serve as a check, but the numbers cannot. Source: [MDPI PDF](https://mdpi-res.com/d_attachment/applsci/applsci-10-08024/article_deploy/applsci-10-08024-v2.pdf?version=1605240964).
- [S] The "Benefits of new CoolSiC…" paper reports about 70 % lower total switching losses than an IGBT4 chipset in the same package. These were early-prototype measurements at 500 V and 600 A, and no per-switch watts appear in the snippet. Source: [ResearchGate](https://www.researchgate.net/publication/377231160_Benefits_of_new_CoolSiC_MOSFET_in_HybridPACK_TM_Drive_package_for_electrical_drive_train_applications).
- [S] Vehicle use: Hyundai Ioniq 5 (2021) rear inverter, according to the [LTEC teardown listing](https://www.ltec-biz.com/en/report/infineon-sic-power-module-of-hyudai-ioniq5-ev2021-rear-invertor-analysis-report/) and the [42how Ioniq 5 inverter teardown](https://en.42how.com/2022/09/30/technology-disassembly-inverter-tear-down-of-the-modern-ioniq-5/) (that URL now returns 404; known only from a search snippet). No published Ioniq 5 inverter efficiency map was found.
- [S] Infineon evaluation kit with this module: [EV-GMC-HPD1-SIC-FS03-12 (eval-kit-hpd-g1-sic)](https://infineon.com/cms/en/product/evaluation-boards/eval-kit-hpd-g1-sic). The kit's documentation may contain measured losses or efficiency; it was not checked.

### Inferences
- Because E_on and E_off are given at 600 V, scaling to 800 V with K_V = 1.3 gives (800/600)^1.3 = 1.45. Scaling to 650 V gives 1.11. The scaled energies at 800 V are therefore E_on + E_off ≈ 1.45 × 38.4 mJ ≈ 55.6 mJ at 400 A and 150 °C. Our model should state that its reference voltage is 600 V.
- The datasheet does not state whether the switching energies include the body-diode reverse-recovery contribution (E_rec appears in the body-diode section, p. 5 onward, which was not extracted here). This should be checked in the PDF before the totals are trusted.
- R_thJF = 0.1 K/W was measured with water-glycol on the PinFin baseplate. It does not transfer to our dielectric-fluid cooler. That is consistent with our use of CFD for T_j.

### Gaps
- No IPOSIM printout, application note or paper gives per-switch W for this module at about 650–800 V, 10 kHz, m ≈ 0.9 and cos φ ≈ 0.9. The cleanest independent reference would be **an IPOSIM run made by us** (free online tool, account needed), using the module's built-in model at our operating point. That would replace the missing literature value.
- The body-diode E_rec values and the R_DS(on)(I_D) curve were not extracted in this pass. They are in the same datasheet on pp. 5–8.

## B8: What efficiency do production LDCs reach at 0.3, 0.5 and 1 kW, and at what input voltage?

### Takeaway
Production LDC datasheets publish only **peak or nominal efficiency, about 92–95 %**, typically for a 1.8–3.5 kW unit at 300–400 V input. **No production part-load curve at 0.3–1 kW was found** in free sources. Lab prototypes reach a 96–97 % peak near full load, and efficiency falls at light load. An assumption of 0.93 at 0.3–1 kW therefore sits at the optimistic end of what can be justified for light load. Something like 0.85–0.92 at 0.3 kW is more defensible, but that range is an inference, not sourced data.

### Cited findings
- [S] Eaton HERC 21-3K: 3 kW, 400 V in, 12 V out, liquid-cooled, about 95 % "nominal" efficiency (search snippet; direct fetch returned 403). Source: [Eaton DC/DC brochure EMOB0008](https://www.eaton.com/content/dam/eaton/products/emobility/power-electronics/dc-dc-converters/eaton-dcdc-converter-data-sheet-brochure-emob0008-en-us.pdf).
- [S] Brusa BSC624-12V (bidirectional 400 V ↔ 12 V, 3 kW class): the Brusa validation report has sections on efficiency vs HV and LV voltage in buck mode (p. 11 onward), efficiency vs coolant temperature (p. 20), an **efficiency map vs LV current (p. 26)**, and no-load losses in buck and boost mode (pp. 32, 36). The page that was fetched (p. 11) held only the test setup, so the numbers are not yet extracted. This is the most promising free source for part-load data. Source: [Brusa BSC624-12V-B Validierungsbericht on ManualsLib, p. 26](https://www.manualslib.de/manual/219406/Brusa-Bsc624-12V-B.html?page=26).
- [S] Lab prototypes:
  - On-board LDC: 96.7 % peak, 95.8 % at 260 A for 14 V output ([ResearchGate 351296641](https://www.researchgate.net/publication/351296641_A_High-Efficiency_High-Power-Density_On-Board_Low-Voltage_DC-DC_Converter_for_Electric_Vehicles_EVs_Application)).
  - Wide-input hybrid LLC, 3 kW: about 96 % peak and about 94.4 % at 3 kW ([ResearchGate 342460491](https://www.researchgate.net/publication/342460491_Wide-Input-Voltage-Range_3_kW_DC-DC_Converter_with_Hybrid_LLC_Boundary_Discontinuous_Mode_Control)).
  - 3–3.3 kW design: 96.5 % peak, 95 % rated, with efficiency rising with load ([Sun et al. 2023, Adv. Mech. Eng.](https://journals.sagepub.com/doi/full/10.1177/16878132231199888)).
  - 2.5 kW 400/12 V design with synchronous-rectification control: 93.2 % ([ResearchGate 261207969](https://www.researchgate.net/publication/261207969_Design_of_a_25-kW_40012-V_High-Efficiency_DCDC_Converter_Using_a_Novel_Synchronous_Rectification_Control_for_Electric_Vehicles)).
  - Interleaved 3-phase design: above 93 % at full load ([ResearchGate 241169851](https://www.researchgate.net/publication/241169851_Interleaved_3_phase_DCDC_converter_for_automotive_applications)).
- [S] ST application note on a 1.5 kW HEV auxiliary converter: "efficiency values higher than 90 % over a wide load range". Source: [ST/Arrow Times PDF](https://www.st.com/resource/en/magazine/tp-wspc-1800-wspc-dc-dc-wspc-converter-wspc-for-wspc-hybrid-wspc-electric-wspc-vehicle-wspc-and-wspc-ev-wspc--wspc-arrowtimes.pdf).
- [S] Industry overview: modern units reach 92–95 % peak ([Ovar Tech](https://ovartech.com/complete-working-process-of-the-automotive-high-voltage-dc-dc-converter-the-lifeline-of-the-low-voltage-12v-power-supply/); low-grade source).
- [S] ORNL benchmarking: the 2004 and 2010 Prius reports describe the 202 V → 12 V converter in the PCU. In the 2004 tests the 12 V converter was disabled, and no LDC efficiency was found in the snippets. The ORNL FY17 AMR deck says ORNL "aims to publish efficiency maps for motor, inverter, converter, and charger" (2017 Prius Prime). Sources: [ORNL/TM-2004/247](https://info.ornl.gov/sites/publications/Files/Pub57399.pdf), [2010 Prius ORNL report](https://info.ornl.gov/sites/publications/files/pub26762.pdf), [ORNL AMR 2017 edt087](https://www.energy.gov/sites/prod/files/2017/06/f34/edt087_burress_2017_o.pdf). The 2012 Leaf inverter benchmark excludes the 12 V converter ([DOE AMR 2013 ape006](https://www.energy.gov/sites/default/files/2014/03/f13/ape006_burress_2013_o.pdf)).

### Inferences
- An LDC rated at 1.8–3 kW runs at 10–50 % load when it delivers 0.3–1 kW. Its fixed losses (gate drive, control, magnetising current; of order 15–30 W in kW-class units, a typical range rather than a sourced value) then pull efficiency below the peak. At 0.3 kW, 20 W of fixed loss alone costs about 6 %.
- 0.93 is a reasonable mid-value at 1 kW, but it is probably optimistic at 0.3 kW. For the thermal and auxiliary-power budget, the effect is small either way: 0.3 kW at η = 0.88 instead of 0.93 adds about 18 W of heat.

### Gaps
- No production LDC datasheet with a load-dependent efficiency curve (Hella, Bosch, LG Magna, Vitesco, Delta, TDK-Lambda) was found in free sources during this pass. The Brusa BSC624 validation report (p. 26 map, pp. 32/36 no-load losses) is the next thing to read and could close B8 with a real part-load curve.
- No ORNL LDC efficiency number was found. The 2017 Prius Prime ORNL final report is the candidate.

### Direct PDF URLs for refs/ (to save later)
- FS03MR12A6MA1B datasheet v1.00: https://www.infineon.com/assets/row/public/documents/10/49/infineon-fs03mr12a6ma1b-datasheet-en.pdf
- FS05MR12A6MA1B datasheet (4 chips per switch): https://www.infineon.com/assets/row/public/documents/10/49/infineon-fs05mr12a6ma1b-datasheet-en.pdf?fileId=8ac78c8c80027ecd01804c356f6d0874&da=t
- Infineon NPI brief (8 and 4 chips per switch): https://www.allaboutcircuits.com/uploads/articles/NPI_1_HybridPACK%E2%84%A2_Drive_CoolSiC%E2%84%A2.pdf
- G2 FS02MR12A8MA2B datasheet: https://www.infineon.com/assets/row/public/documents/10/49/infineon-fs02mr12a8ma2b-datasheet-en.pdf?fileId=8ac78c8c8eeb092c018f10b16f0042eb
- HybridPACK Drive assembly application note (AN-HPDPERF-ASSEMBLY family): https://www.mouser.com/pdfDocs/Infineon-HybridPACK_Drive-ApplicationNotes-v01_50-EN.pdf
- MDPI Appl. Sci. 2020 (FS03 loss model): https://mdpi-res.com/d_attachment/applsci/applsci-10-08024/article_deploy/applsci-10-08024-v2.pdf?version=1605240964
- ASTESJ 2018 HybridPACK Drive hybrid (IGBT and diode chip areas): https://www.astesj.com/publications/ASTESJ_030140.pdf
- Eaton DC/DC brochure: https://www.eaton.com/content/dam/eaton/products/emobility/power-electronics/dc-dc-converters/eaton-dcdc-converter-data-sheet-brochure-emob0008-en-us.pdf
- ORNL 2004 Prius: https://info.ornl.gov/sites/publications/Files/Pub57399.pdf ; 2010 Prius: https://info.ornl.gov/sites/publications/files/pub26762.pdf
- Library request: the "Benefits of new CoolSiC MOSFET in HybridPACK Drive package…" paper (ResearchGate 377231160, likely PCIM), and the Brusa BSC624-12V-B Validierungsbericht (ManualsLib 219406).
