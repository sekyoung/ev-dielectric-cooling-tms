# AmpCool AC-110: properties outside the datasheet range, and comparable fluids

Prepared 2026-12-03. Values marked **[measured]** are measured supplier or literature values. Values marked **[extrap.]** are my Walther (ASTM D341) extrapolations, computed with `log10(log10(nu+0.7)) = A - B log10(T[K])` from the cited points. They are not data. Script: `/tmp/claude-1000/-home-sek-kim-Desktop-thermoproject/d9f0377a-fde8-5cf8-9c9b-1e56f648575b/scratchpad/walther.py` (scratch only).

Access notes: engineeredfluids.com PDFs (the TDS dated 2026-05-05, SDS-AC-130) and the Knowde AC-110 page return HTTP 403 or a bot-check HTML page to automated fetches, so I could not read them. The user has to download them in a browser. nrel.gov did not resolve from this machine. The Repsol PDF returned HTTP 418.

## Q1. Is there a current AC-110 TDS (or AC-100/AC-120 family document) with more temperature points or a max operating/film temperature?

### Takeaway
I found no public Engineered Fluids document that gives more than the 0/40/100 °C viscosity points or states a maximum operating, bulk or film temperature for AC-110. There is a newer AC-1XX TDS dated 2026-05-05, but I could not read it (HTTP 403). Engineered Fluids says it supplies full property-vs-temperature tables on request.

### Cited Findings
- Newer TDS file name "AmpCool-AC-1XX-ENG-Technical-Data-Sheet-AC-1XX-ENG-TDS-20260505-1.pdf". It is a different file from our `refs/datasheets/AmpCool_AC-1XX_TDS_2026-06.pdf`, but I could not compare contents (403). URL for manual download: https://www.engineeredfluids.com/wp-content/uploads/2026/05/AmpCool-AC-1XX-ENG-Technical-Data-Sheet-AC-1XX-ENG-TDS-20260505-1.pdf — [EF upload](https://www.engineeredfluids.com/wp-content/uploads/2026/05/AmpCool-AC-1XX-ENG-Technical-Data-Sheet-AC-1XX-ENG-TDS-20260505-1.pdf)
- Other documents found but not read (403): the AC-2XX TDS https://www.engineeredfluids.com/wp-content/uploads/2026/06/AmpCool-AC-2XX-TDS.pdf, the SDS for AC-130 https://www.engineeredfluids.com/wp-content/uploads/2026/06/SDS-AC-130.pdf, the TDS index page https://www.engineeredfluids.com/?p=8485 and the SDS index page https://www.engineeredfluids.com/?p=5734. An SDS for AC-110 should sit at the analogous `SDS-AC-110.pdf` path, but this is unverified — [search listing](https://www.engineeredfluids.com/?p=5734)
- Our local TDS (`md/AmpCool_AC-1XX_TDS_2026-06.md`, AC-110 column) gives:
  - kinematic viscosity 41.10 / 8.11 / 2.22 cSt at 0 / 40 / 100 °C;
  - pour point −57 °C;
  - flash point 193 °C;
  - density 0.82 g/cc at 15.6 °C;
  - "Boiling Point: None";
  - no test methods, no fire point and no maximum operating temperature in the extracted text — local file `refs/datasheets/AmpCool_AC-1XX_TDS_2026-06.pdf`
- The Knowde listing repeats 41.1 / 8.11 / 2.22 cSt at 0 / 40 / 100 °C (aggregator) — [Knowde AC-110](https://www.knowde.com/stores/engineered-fluids/products/ampcool-dielectric-coolants-ac-110)
- Engineered Fluids FAQ: "As AC-110 cools, its viscosity rises until it stops pouring altogether at -65C … Engineered Fluids can provide you with tables of all characteristics of AC-110 as a function of temperature; contact support@engineeredfluids.com" — [EF FAQ](https://faq.engineeredfluids.com/3856372/How-cold-can-ac110-get-for-sub-zero-operation-before-it-loses-viscosity)
- **Conflict:** the FAQ gives a −65 °C no-pour temperature, but the TDS pour point is −57 °C. The TDS states no method; pour points are normally by ASTM D97. Dhamodharan 2026 also cites −57 °C — local `md/Dhamodharan_2026_ATE_AC-110-static-immersion-battery.md`, Table 2.
- No numeric oxidation-stability result appears in what I could read. EF marketing claims a 10-year operating life and 25-year shelf life, and "high-temperature oxidation stability" for the AC-200 line (search-snippet level only) — [EF AmpCool page](https://www.engineeredfluids.com/ampcool/)

### Inferences
- One column of the AC-1XX table reads 5.02 / 1.70 cSt at 40 / 100 °C, pour point −66 °C, flash point 163 °C. This is almost exactly ExxonMobil SpectraSyn 2 (5.0 / 1.7 cSt, −66 °C, 157 °C COC; see Q3). The AC-100 family is therefore very likely PAO-based. AC-110 (8.11 / 2.22 cSt, flash 193 °C) sits between PAO 2 and PAO 4, consistent with a PAO 2/4 blend or a PAO ~2.5 cut plus additives.
- The quickest way to close B5 and B13 with a supplier number is an email to support@engineeredfluids.com, asking for the viscosity table vs temperature (−40…150 °C) and for maximum bulk and film temperatures. Add this to request.md and todo.md.

### Gaps
- I could not read the 2026-05-05 TDS or any AC-110 SDS, so I cannot say whether they add temperature points or limits.
- I found no stated maximum operating, bulk or film temperature for AC-110 in any public source.

## Q2. AC-110 viscosity at −20/−30/−40 °C and at 120–180 °C (measured or supplier-stated)

### Takeaway
I found no measured AC-110 value below 0 °C or above 100 °C. The only extra measured points are at 25 °C and 70 °C:
- NREL measured 3.984 cSt at 70 °C. The 40/100 Walther fit gives 3.80 cSt, 5 % below.
- Kemerli 2025 used 4.34 cSt at 70 °C (as μ = 0.0034 Pa·s).
- Dhamodharan 2026 quotes 19.5 cSt at 25 °C, about 45 % above all fits. This value is suspect.

The PAO analogues suggest a Walther fit through 40/100 °C is accurate (PAO 2) or conservative/high (PAO 4, about ×2.2 at −40 °C) at low temperature. The fit does not under-predict for this fluid class.

### Cited Findings (measured literature points)
- NREL VTO presentation (2024): "Measured AmpCool-110 properties at 70 °C": viscosity 3.984 cSt, cp 2534 J/(kg·K), k 0.156 W/(m·K). The search snippet gives no method. URL: https://nrel.gov/docs/fy24osti/89404.pdf — [NREL 89404](https://nrel.gov/docs/fy24osti/89404.pdf). I did not open it (DNS failure here), so check the table there.
- Kemerli & Moreno 2025 (JHMT 147, 111501), Table 1 "AmpCool AC-110 properties" for a 70 °C inlet: ρ 783 kg/m³, cp 2326 J/(kg·K), k 0.134 W/(m·K), μ 0.0034 kg/(m·s), giving ν = 4.34 cSt; Pr 59.5. Local: `md/Kemerli-Moreno_2025_JHMT_TPMS-gyroid-lattice-AC110-dielectric-cooling.md`, lines 156–163 — [OSTI 3013249](https://www.osti.gov/pages/biblio/3013249)
- Dhamodharan et al. 2026 (ATE 300, 131529), Table 2: kinematic viscosity 19.5 cSt at 25 °C, pour point −57 °C, flash point 193 °C, cp 2060 J/(kg·K) at 25 °C. This cp equals the TDS value at 0 °C, a sign that the table mixes sources. Local `md/Dhamodharan_2026_ATE_AC-110-static-immersion-battery.md`, lines 493–513.

### Walther extrapolations for AC-110 [extrap.] (cSt)

| T (°C) | fit 40/100 | fit 0/40 | LSQ 0/40/100 | measured |
|---|---|---|---|---|
| −54 | 9930 | 7400 | 8410 | – |
| −40 | 1294 | 1070 | 1156 | – |
| −30 | 423 | 368 | 388 | – |
| −20 | 170 | 154 | 159 | – |
| 0 | 43.1 | 41.1 | 41.5 | 41.10 (TDS) |
| 25 | 13.5 | 13.3 | 13.3 | 19.5 (Dhamodharan, suspect) |
| 70 | 3.80 | 3.85 | 3.79 | 3.984 (NREL); 4.34 (Kemerli) |
| 120 | 1.68 | 1.73 | 1.69 | – |
| 140 | 1.33 | 1.37 | 1.34 | – |
| 150 | 1.21 | 1.24 | 1.21 | – |
| 160 | 1.10 | 1.13 | 1.11 | – |
| 180 | 0.93 | 0.96 | 0.94 | – |

- The three fits agree within 3 % from 120 to 180 °C, so the high-temperature viscosity is well constrained by the 40/100 points. Walther is the standard ASTM D341 form for petroleum and hydrocarbon liquids in this range.
- At −20 °C the 40/100 fit is 7 % above the 0/40 fit and 10 % above it at −30 °C, which matches the user's numbers.

### Validation of Walther on PAO analogues (measured data from the producer datasheets in Q3)

| Fluid | Fit points | Fit at −40 °C | Measured at −40 °C | measured / fit | Fit at −54 °C | Measured at −54 °C | measured / fit |
|---|---|---|---|---|---|---|---|
| SpectraSyn 2 | 5.0/1.7 cSt | 252 | 252 cSt (D445) | 1.00 | 1154 | 1263 | 1.09 |
| Synfluid PAO 2 | 5.1/1.7 cSt | 293 | 260 cSt | 0.89 | – | – | – |
| SpectraSyn 4 | 19.0/4.1 cSt | 6500 | 2900 cSt (D445) | 0.45 | 60700 | 14500 | 0.24 |

### Inferences
- Walther through 40/100 °C gives an AC-110 value at −20 °C of about 170 cSt. The PAO analogues show it either matching (PAO 2, within ±11 % at −40 °C) or over-predicting (PAO 4, ×2.2 at −40 °C). For a cold-start pump check, the 40/100 fit is therefore likely conservative (high viscosity). I would expect real AC-110 values of roughly 150–170 cSt at −20 °C and 370–420 cSt at −30 °C. This is inference, not data.
- The PAO 4 over-prediction is the same kind of ×2 error the user saw for PAO 6. The direction is over-prediction, so it does not threaten a worst-case pump sizing.
- The 70 °C checks show the fit may under-predict by about 5 % (NREL) to about 14 % (Kemerli) in the mid range. The measurements disagree with each other by 9 %, so the fit is within the spread of measurements. For heat transfer at 120–180 °C a ±10 % viscosity band is a reasonable uncertainty. This is inference.
- The Dhamodharan value of 19.5 cSt at 25 °C is inconsistent with every Walther fit through the TDS (≈13.3 cSt). Do not use it. It may come from a different grade or a dynamic viscosity in mPa·s mislabelled as cSt (13.3 cSt × 0.81 g/cc = 10.8 mPa·s also does not match).
- Low-temperature pumpability: by analogy with SpectraSyn 2, whose Brookfield viscosity (D2983) at −40 °C is 360 cP against a kinematic viscosity of 252 cSt (about ×1.43 after the density factor ≈ ×1.2), a PAO fluid stays Newtonian-ish near −40 °C, well above its pour point.

### Gaps
- No measured AC-110 kinematic viscosity (ASTM D445) or Brookfield viscosity (ASTM D2983) below 0 °C was found in any public document or paper.
- No AC-110 viscosity above 100 °C was found. All 120–180 °C values above are extrapolations.
- I did not read the NREL slide table directly. The 3.984 cSt value comes from the search snippet and should be checked against the PDF.

## Q3. Comparable PAO-based and other EV dielectric coolants: low/high-temperature viscosity and stated temperature limits

### Takeaway
Producer datasheets for PAO 2 and PAO 4 give full low-temperature data down to −54 °C (ASTM D445, Brookfield D2983), plus flash point, fire point and 150 °C volatility. None of them, nor any EV dielectric coolant datasheet I could read (Mobil EV Therm Elite 701, Shell/Panolin eCOOL LV, MIVOLT DF7), states a maximum bulk or film temperature for long-term service. PAO 2 loses 75 wt % in 22 h at 150 °C (open evaporation test), so volatility near the copper-wall temperatures is a real concern for light PAO cuts.

### Cited Findings

**ExxonMobil SpectraSyn 2** (PDS rev. 07/01/2019, typical values; most likely the base stock in the 5.02/1.70 AC-1XX column) — [SpectraSyn 2 PDS](https://www.exxonmobilchemical.com/en/chemicals/webapi/dps/v1/datasheets/150000000348/0/en)
- Kinematic viscosity (ASTM D445): 1.7 cSt at 100 °C, 5.0 at 40 °C, 252 at −40 °C, 1263 at −54 °C.
- Brookfield viscosity (ASTM D2983): 360 cP at −40 °C.
- Pour point −66 °C (D5950/D97); flash point COC 157 °C (D92); fire point COC 176 °C (D92).
- Evaporation loss (D972): 75.3 wt % at 150 °C, 22 h. Vapour pressure (D2879): 18.0 mmHg at 150 °C.
- Density at 15.6 °C 0.798; dielectric constant 2.08 at 25 °C; breakdown voltage 43.1 kV (D877).

**ExxonMobil SpectraSyn 4** (same revision) — [SpectraSyn 4 PDS](https://www.exxonmobilchemical.com/en/chemicals/webapi/dps/v1/datasheets/150000000349/0/en)
- Kinematic viscosity (D445): 4.1 cSt at 100 °C, 19.0 at 40 °C, 2900 at −40 °C, 14500 at −54 °C. Viscosity index 126.
- Brookfield viscosity (D2983): 2500 cP at −40 °C. Cold-cranking simulator (D5293): 910 cP at −30 °C, 1424 cP at −35 °C. Mini-rotary viscometer (D4684): < 5000 cP at −40 °C.
- Pour point −66 °C; flash point 220 °C; fire point 256 °C. Evaporation loss 1.6 wt % at 150 °C, 22 h; vapour pressure 0.2 mmHg at 150 °C. Noack < 14 wt %.

**ExxonMobil low-viscosity PAO overview** (KV 40/100 °C, pour and flash points, °F) — [XOM low-vis PAO table](https://www.exxonmobilchemical.com/es/resources/product-data-sheets/synthetic-base-stocks/low-viscosity-polyalphaolefins)
- SpectraSyn 2B: 5.0 / 1.8 cSt.
- SpectraSyn 2C: 6.4 / 2.0 cSt, pour point −71 °F, flash point > 302 °F. This is the closest viscosity match to AC-110 below 40 °C, but its 100 °C value is below AC-110's 2.22 cSt.
- SpectraSyn 5: 25 / 5.1 cSt. SpectraSyn 6: 31 / 5.8 cSt.
- Individual PDS links: 2B https://www.exxonmobilchemical.com/en/chemicals/webapi/dps/v1/datasheets/150000101890/0/en ; 2C https://www.exxonmobilchemical.com/en/chemicals/webapi/dps/v1/datasheets/150000000356/0/en ; 6 https://www.exxonmobilchemical.com/en/chemicals/webapi/dps/v1/datasheets/150000000352/0/en

**Chevron Phillips Synfluid PAO 2 cSt** (rev. April 2011) — [CPChem PAO 2](https://www.cpchem.com/sites/default/files/2020-04/Synfluid%2520PAO%25202%2520cSt_0_0.pdf)
- Kinematic viscosity: 1.7 cSt at 100 °C, 5.1 at 40 °C, 260 at −40 °C.
- Pour point −73 °C; flash point COC 159 °C; fire point COC 178 °C.
- "Maximum temperatures of 65 °C … for handling" (a handling and storage limit, not a service limit).

**Mobil EV Therm Elite 701** (EV dielectric immersion fluid) — [Mobil PDS](https://www.mobil.com/en-nl/Passenger-Vehicle-Lube/pds/eu-xx-Mobil-EV-Therm-Elite-701)
- KV at 100 °C 1.7 mm²/s (ASTM D7042); density 0.800 g/ml at 15 °C; pour point < −60 °C (D97).
- No other temperatures and no operating range given. The values match a PAO 2-class fluid (inference).

**Shell PANOLIN eCOOL LV** (synthetic, readily biodegradable heat-transfer fluid) — [Knauber PDS](https://shop.knauber.de/media/a1/71/f9/1774858170/50073468%20Shell%20PANOLIN%20eCOOL%20LV.pdf)
- KV at 40 °C 5.5 mm²/s (D445); pour point −50 °C (D97).
- Snippet level only, not opened. I found no "Shell E-Thermal Fluid" datasheet.

**M&I Materials MIVOLT DF7** (synthetic ester, 2019 brochure) — [brochure via toxicdocs](https://cdn.toxicdocs.org/N2/N2aEpJ6Nx10dDbeDKBkwDBMx8/N2aEpJ6Nx10dDbeDKBkwDBMx8.pdf)
- KV 16.4 mm²/s at 20 °C, 87.4 at −10 °C, 534 at −30 °C; pour point −75 °C.
- Snippet level, not opened. I found no DF-K datasheet.

**Castrol ON EV Thermal Fluid** — [Castrol page](https://www.castrol.com/en/global/corporate/products/our-brands/cars/castrol-on/castrol-on-ev-thermal-fluids.html)
- Marketing only ("lower viscosity", "high flash point"); I found no numeric PDS. The Castrol PDSs found are transmission fluids (D1: 18 / 4.6 cSt at 40 / 100 °C, flash point 202 °C, Brookfield 3500 cP at −40 °C) and are not comparable.

**Heat-transfer-fluid practice for film vs bulk temperature** (general, not PAO-specific) — [Eastman HTF guide](https://www.eastman.com/content/dam/eastman/corporate/en/literature/s/sfehtf20212.pdf)
- Film temperature is typically about 25–30 °C above bulk in well-designed heaters. Fluid makers state both a maximum bulk and a maximum film temperature.

### Inferences
- **Flash point vs wall temperature (B13).** AC-110's flash point of 193 °C sits between PAO 2 (157–159 °C) and PAO 4 (220 °C). On the PAO pattern, its fire point is probably about 20–35 °C above the flash point, roughly 210–230 °C (inference, not data). The hottest copper wall of 149–176 °C leaves only 17–44 K to the flash point. A wall above about 150 °C is in the range where PAO 2-class fractions evaporate fast in open air (75 wt % in 22 h at 150 °C).
  - In a closed, pressurised loop, flash point is a fire-safety property, not a degradation limit.
  - Long-term limits for hydrocarbons are usually set by oxidation, with oxidation rates roughly doubling per 10 K. No EF number exists for this.
- **Proposed design rule (engineering judgement, not a sourced limit):**
  - keep bulk ≤ about 100–120 °C and film (wall) temperatures at least 30–50 K below the 193 °C flash point, i.e. a wall ≤ about 145–160 °C, until EF confirms a value;
  - state this as an assumption [S#] in the report and flag it as needing supplier confirmation;
  - wall temperatures of 160–176 °C would then exceed this assumed limit.
- **Low-temperature viscosity.** If a supplier value cannot be obtained, use the SpectraSyn 2 and 4 datasheets as bounds. AC-110 at −40 °C should lie between 252 cSt (PAO 2) and 2900 cSt (PAO 4). The Walther value of 1070–1290 cSt falls inside that range.

### Gaps
- I found no maximum bulk or film temperature, or numeric oxidation result (e.g. ASTM D2272 RPVOT, D943, D2893), for AC-110 or for any PAO-based EV coolant.
- I found no Shell E-Thermal, Castrol ON thermal fluid, Fuchs or MIVOLT DF-K full datasheet with viscosity vs temperature. These look OEM-on-request. The Repsol EV battery thermal fluid PDF (https://lubricants.repsol.com/content/dam/repsol-corporate/en_gb/productos-y-servicios/lubricantes-documentos/ev-fluids-battery-thermal-fluid-en.pdf) blocked automated access.
- I did not gather 3M Novec or other non-hydrocarbon contrast data in this pass. The local file `refs/datasheets/3M_Novec649_TDS_de.pdf` already exists.

### URLs to save (manual browser download; datasheets go to refs/datasheets/)
- https://www.engineeredfluids.com/wp-content/uploads/2026/05/AmpCool-AC-1XX-ENG-Technical-Data-Sheet-AC-1XX-ENG-TDS-20260505-1.pdf (AC-1XX TDS, 2026-05-05)
- https://www.engineeredfluids.com/?p=5734 (SDS index, for the AC-110 SDS)
- https://www.exxonmobilchemical.com/en/chemicals/webapi/dps/v1/datasheets/150000000348/0/en (SpectraSyn 2)
- https://www.exxonmobilchemical.com/en/chemicals/webapi/dps/v1/datasheets/150000000349/0/en (SpectraSyn 4)
- https://www.exxonmobilchemical.com/en/chemicals/webapi/dps/v1/datasheets/150000000356/0/en (SpectraSyn 2C)
- https://www.cpchem.com/sites/default/files/2020-04/Synfluid%2520PAO%25202%2520cSt_0_0.pdf (Synfluid PAO 2)
- https://nrel.gov/docs/fy24osti/89404.pdf (NREL slides, AC-110 measured at 70 °C)
- https://www.mobil.com/en-nl/Passenger-Vehicle-Lube/pds/eu-xx-Mobil-EV-Therm-Elite-701 (Mobil EV Therm Elite 701)
