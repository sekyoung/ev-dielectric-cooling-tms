# Pump, radiator and chiller performance data for the AC-110 dielectric loop (B14/B16/B18/B19/B22)

Research date 2026-12-03. Fluid context: AmpCool AC-110, about 10 cSt near 40 °C and 4–5 cSt at 60–70 °C. PDF text was extracted with pdftotext from copies in the session scratchpad; nothing was saved into the project.

Direct PDF URLs to save into refs/datasheets/ later:
- Concentric 200W eOP data sheet (1 page): https://www.concentricab.com/content/uploads/2023/09/IntegratedOilPumpDataSheet.pdf
- HYDAC OK-ELD 0-6 with DC motor, E 5.805.3 / 08.16 (English, 10 pages): https://www.hydac.co.nz/media/productattach/e/_/e.5.805.2.11.14_1.pdf (the file is named e.5.805.2.11.14, but every page footer reads E 5.805.3 / 08.16). Japanese edition: https://hydac.com/download/ok-eld-oilair-cooler-units-mobile-series-with-dc-motor-1000451014-ja.pdf
- HYDAC USA "OK industrial coolers" (PN#02085359 / 10.26, includes the HYDAC ETD rating guide): https://www.hydac.com/media/local_resources_usa/downloads/catalog/standard_coolers/cooler_coolingsys_pdfs/ok_industrial-coolers.pdf
- HYDAC USA "HEX industrial coolers" (brazed plate, oil/water, ISO VG 46 basis): https://www.hydac.com/media/local_resources_usa/downloads/catalog/standard_coolers/cooler_coolingsys_pdfs/hex_industrial-coolers.pdf
- Rheinmetall electrical coolant pump brochures (MEP / WUP; coolant pumps, not oil): https://www.rheinmetall.com/Rheinmetall%20Group/brochure-download/Power-Systems/F0062a-e1026-PB-Electrical-Coolant-Pumps-MEP.pdf and https://www.rheinmetall.com/Rheinmetall%20Group/brochure-download/Power-Systems/F0062b-e1026-PB-Electrical-Coolant-Pumps-WUP.pdf (not opened)

## Q1. What are the Concentric 200 Series displacements and measured Q–n–Δp–current data, and in what oil? (B19)

### Takeaway
No public Concentric source gives a displacement, a Q–n curve or current data. The only tabulated performance point is "10 LPM at 2 bar ΔP" in Shell Spirax S6 oil, with a speed range of 250–3500 rpm. The data sheet does not state the speed, temperature or viscosity grade at that point. The project's 3.17 cm³/rev equals 10 L/min ÷ 3500 rpm ÷ 0.90. This only holds if the spec point is at maximum speed, which the source does not say. Public comparison pumps (Rheinmetall, MAHLE eP60 oil) give single rated points only.

### Cited Findings
- Concentric 200W eOP data sheet (1 page, tabulated): spec point "10LPM at 2 Bar ΔP". Other entries: fluid "SPIRAX S6"; temperature range −30 to 120 °C; inlet pressure −0.3 bar minimum; speed range 250 to 3500 rpm; 9–32 V; CAN SAE J1939; brushless DC permanent-magnet wet rotor; IP6K9K; 1.5 kg. It gives no displacement, current, power, Spirax S6 grade or test temperature. — [Concentric data sheet PDF](https://www.concentricab.com/content/uploads/2023/09/IntegratedOilPumpDataSheet.pdf)
- Concentric product page, "200 Series, Performance Range": flow "up to 5.5 GPM / up to 21 L/m", pressure "up to 116 PSI / up to 8 bar", 9–32 VDC, On/Off or CAN J1939, −40 to +125 °C, 140 × 130 × 130 mm, 1.5 kg, cast aluminium and PBT, 50,000 h rated life. The page also says the design can be tailored to customer needs and offers 12 V/24 V capability. — [Concentric Electric Oil Pumps page](https://www.concentricab.com/?p=258)
- The two Concentric sources disagree. The page gives up to 21 L/min and up to 8 bar, while the data sheet gives a single 10 L/min at 2 bar point. The page values are probably the envelope across tailored variants, but the source does not say so. — same two sources
- Search result "PDS 191 200 Series Pump with Integrated Electronics" is from The Lee Company and is not related to Concentric. It is a radial piston fuel pump, 0.52 GPM at 100 psid in MIL-PRF-7024 Type II. Do not confuse the two. — [Lee PDS 191](https://www.theleeco.com/uploads/2022/08/PDS-191-2022-06-200-Series-Pump-with-Integrated-Electronics-1.pdf)
- Rheinmetall electric oil pumps, single points only, all 12 V. EC-E 20 SL is a G-rotor at 1 L/min, 1.0 bar, ATF. EC-E 150 SL and EC-I 150 SL are G-rotors at 15 L/min, 2.5 bar, ATF, in the ≤150 W class. EC-I 250 HS is a G-rotor at 20 L/min, 3.0 bar, ATF, >150 W. EC-E 400 SL is a G-rotor at 6 L/min, 14 bar, ATF. C3-E 400 is an impeller pump at 77 L/min, 1.4 bar for **dielectric fluid** battery cooling, −40 to +90 °C. No curves, currents or test viscosities are given. — [Rheinmetall oil pumps](https://www.rheinmetall.com/en/products/thermal-management/pumps/oil-pumps)
- MAHLE eP60 oil variant: 1–35 L/min, max 8 bar, 12–48 V, 0.5–1.1 kg, no curve. — [MAHLE electric pumps (cn site)](https://www.cn.mahle.com/en/products-and-services/passenger-cars/mechatronics/motors-for-electric-pumps-for-water-and-other-liquids/)
- PMC Technologies gerotor eOP: 26 L/min at 2 bar, 80–350 W. This comes from the search snippet only; the page was not opened. — [DirectIndustry PMC eOP](https://www.directindustry.com/prod/pmc-technologies-inc/product-4597130-2650243.html)
- The best public source for gerotor Q, torque and efficiency against viscosity, speed and pressure is Schumacher et al. 2024, Applied Sciences 14, 6723 (doi 10.3390/app14156723). The paper reports agreement between simulation and measurement within 5 % for flow and 7 % for torque and efficiency. It is already in the project's pump model (D93). — [DOAJ record](https://doaj.org/article/c8626185b0b84594a212bc3d2a3ab983)

### Inferences
- 10 L/min ÷ 3500 rpm = 2.86 cm³/rev at η_v = 1, and 3.17 cm³/rev at η_v = 0.90. The project value is therefore the smallest displacement consistent with the data sheet, under the assumption that the spec point is at maximum speed. If the spec point is at a lower speed, the displacement is larger. The Concentric page's 21 L/min ceiling at 3500 rpm would need at least 6 cm³/rev, which hints at a larger variant.
- "Spirax S6" is a Shell family (ATF, axle and gear oils) whose viscosity spans roughly 30 to more than 100 cSt at 40 °C depending on grade. The "35 cSt" assumption is plausible for an ATF grade, but no source found confirms the grade or the test temperature.

### Gaps
- No public displacement list, Q–n–Δp map or current data for the Concentric 200 Series. Ask Concentric (Hof or Rockford) for the variant table and a test report at 50/92/170 kPa in 8–11 cSt oil.
- No public full Q–n–Δp–current data in oil from Nidec, Bosch, Hanon, SHW or Mahle. Nothing at all was found for Nidec, SHW or Hanon. The SAE paper 2020-24-0022 on electric oil pumps was not opened. — [SAE 2020-24-0022](https://saemobilus.sae.org/content/2020-24-0022)

## Q2. MAHLE eP80 pump curve up to 120 L/min (B18)

### Takeaway
MAHLE publishes only the eP80 envelope: 50–235 L/min, max 2 bar, 12–48 V, water/glycol **or immersion oil**. No Δp–Q curve or electrical power is published.

### Cited Findings
- eP80: fluids "Water/-Glycol, Immersion Oil"; flow rate "50-235l/min"; max pressure "2 bar"; voltage "12-48V"; weight "1,3-1,6kg"; control CAN, LIN or PWM; −40 to 125 °C. The page lists no power rating and no PDF. — [MAHLE electric pumps (cn site)](https://www.cn.mahle.com/en/products-and-services/passenger-cars/mechatronics/motors-for-electric-pumps-for-water-and-other-liquids/)
- eP60 water/glycol variant: 10–50 L/min, 2 bar, and also immersion oil. — same source

### Inferences
- The minimum flow of 50 L/min is above the loop's present operating range, so a 10 L/min operating point lies outside the published eP80 envelope. eP60 (10–50 L/min, 2 bar, immersion oil listed) may fit the operating range better, but this has to be checked against a curve.

### Gaps
- No public eP80 or eP60 curve and no electrical power figure. Request them from MAHLE.

## Q3. HYDAC OK-ELD: test oil, viscosity correction, low-flow performance (B14/B22)

### Takeaway
The OK-ELD catalogue (E 5.805.3/08.16) states that capacity is measured at ΔT = 40 °C (oil inlet minus air inlet) with ±5 % tolerance. Δp is measured at 30 mm²/s, with a viscosity factor K that applies **to Δp only**. At 10 mm²/s, K = 0.35. The catalogue does not name the test oil or its viscosity for the capacity curve, and has no viscosity correction for capacity. HYDAC refers users to its cooler calculation software. HYDAC's plate-cooler catalogue uses ISO VG 46 as its basis and says capacity rises at lower viscosity. Two non-HYDAC air-cooler makers rate with ISO VG 46 at 60 °C (EN 1048).

### Cited Findings
- OK-ELD 0-6 technical data table (tabulated, E 5.805.3/08.16, p. 4). Max fluid flow is 180 L/min for OK-ELD 4, 4.5 and 5. Other values for OK-ELD 4 / 4.5 / 5:

  | | OK-ELD 4 | OK-ELD 4.5 | OK-ELD 5 |
  |---|---|---|---|
  | Air flow (m³/h) | 2,052 | 2,284 | 3,581 (2 fans) |
  | Fan power (kW) | 0.30 | 0.30 | 0.46 each |
  | Current at 24 V (A) | 10.5 | 10.5 | 16.0 each |
  | Fan diameter (mm) | 385 | 385 | 305 |
  | Fluid volume (L) | 3.0 | 5.2 | 4.2 |
  | Mass (kg) | 15.9 | 22.0 | 30.3 |

  — [HYDAC OK-ELD E 5.805.3](https://www.hydac.co.nz/media/productattach/e/_/e.5.805.2.11.14_1.pdf)
- Operating data (p. 1): fluids are mineral, synthetic, high-viscosity and biological oils, phosphate ester, water-glycol and HFC. Viscosity up to 2,000 mm²/s. Medium temperature +20 to +130 °C, ambient −20 to +40 °C. Cooling range 2–34 kW. A pushing fan gives about 10 % less capacity than the standard suction fan. — same source
- Capacity chart (p. 5): heat dissipation at ΔT = 40 °C [kW], with a right-hand axis in specific heat dissipation [kW/K], against oil flow 0–200 L/min. The note reads "values are measured at ΔT = 40 °C. For smaller ΔT values, the values can change. You can also use our cooler calculation software." Tolerance ±5 %. No test oil or viscosity is stated. The chart is readable only as a figure; no tabulated low-flow points are given. — same source
- Δp chart (p. 5): "measured at 30 mm²/s", ±5 %. "For other viscosities, the pressure loss must be multiplied by the conversion factor K". At OK-ELD 4.5 the chart shows about 0.6 bar near the top of its flow range (digitised by eye; re-read the chart). — same source

  | Viscosity (mm²/s) | 10 | 15 | 22 | 30 | 46 | 68 | 100 | 150 |
  |---|---|---|---|---|---|---|---|---|
  | K | 0.35 | 0.5 | 0.75 | 1.0 | 1.4 | 1.9 | 2.5 | 3.5 |

- HYDAC USA OK industrial coolers: rated at ΔT (ETD) = 40 °F (22 °C). "Adjusting the HP rating to a different ETD is a simple ratio", i.e. capacity is treated as linear in ETD. Fluids are mineral oil to DIN 51524 parts 1 and 2 and water glycol; contact the factory for other fluids. No test viscosity is stated. — [HYDAC OK industrial coolers](https://www.hydac.com/media/local_resources_usa/downloads/catalog/standard_coolers/cooler_coolingsys_pdfs/ok_industrial-coolers.pdf)
- HYDAC HEX brazed-plate oil coolers (a different product, but the same company's rating practice): the capacity charts state "Oil: ISO VG 46, oil temp in 140 °F, water temp in 70 °F, oil/water flow = 4". The Δp table is "based on an ISO VG45 [sic] oil at 130 °F". The catalogue also says "cooling capacity is also dependent on the viscosity class. At a lower viscosity class the cooling capacity increases, at a higher viscosity class it decreases", and refers to the selection program. — [HYDAC HEX industrial coolers](https://www.hydac.com/media/local_resources_usa/downloads/catalog/standard_coolers/cooler_coolingsys_pdfs/hex_industrial-coolers.pdf)
- Industry practice from other makers (secondary, from search snippets, pages not opened). HBE ACI air-oil cooler: "test oil ISO VG 46, oil-inlet temperature 60 °C", ±5 %. Olaer LHC: curves "in accordance with EN 1048 ... ISO VG 46 at 60 °C", ±10 %. — [HBE ACI](https://pdf.directindustry.com/pdf/hbe-gmbh/air-oil-cooler-aci/245939-1061871.html); [Olaer LHC brochure](https://paro.nl/library//storage/datasheets/Olaer/LHC_brochure_EN_LowRes.pdf/datasheet.html)

### Inferences
- The OK-ELD capacity basis is most likely ISO VG 46 at about 60 °C oil inlet, which is about 20–25 mm²/s. This follows EN 1048 industry practice and HYDAC's own HEX basis, but it is not confirmed for OK-ELD. The Δp reference of 30 mm²/s fits that range. AC-110 at 40–70 °C (4–10 cSt) is 2–6 times thinner, so the oil-side h should be higher than at the catalogue condition. Reading capacity straight off the catalogue chart is therefore conservative for the oil side. At low flow the oil-side resistance is a large part of the total, so the conservatism is largest there.
- Δp for AC-110 can be scaled with K: about 0.35 × chart Δp at 10 cSt. Below 10 mm²/s the table has no value. The table's trend (Δp roughly ∝ ν^0.7–0.8) would give about 0.2 at 4–5 cSt, but that is an extrapolation.
- No low-flow data (2–12 L/min) exist in the catalogue. The OK-ELD 4.5 curve starting at about 10.8 L/min, as noted in the brief, is consistent with this.

### Gaps
- No HYDAC document found that states the OK-ELD capacity test oil, test viscosity or a capacity viscosity factor. No published HYDAC KULI or cooler-calculation output was found. Ask HYDAC technical sales for a software run with AC-110 properties at 2–12 L/min.

## Q4. Oil-side capacity and Δp for refrigerant-to-oil chillers in the 5–15 kW class (B16)

### Takeaway
No public measured data were found for an automotive or brazed-plate chiller running a ~10 cSt synthetic hydrocarbon on the coolant side. The nearest public references are HYDAC HEX oil/water BPHE charts on ISO VG 46, SWEP design guidance, and NREL dielectric-fluid component Δp points. Vendor selection software (SWEP SSP, Alfa Laval, Danfoss) with AC-110 properties remains the route.

### Cited Findings
- HYDAC HEX brazed-plate oil coolers: ISO VG 46, oil in 140 °F (60 °C), water in 70 °F (21 °C), oil/water flow ratio 4. HEX 610-10 Δp is 3 / 5 / 8 psi at 6.3 / 12.6 / 18 L/min in ISO VG 46 at 130 °F (tabulated). This is oil/water, not refrigerant. — [HYDAC HEX industrial coolers](https://www.hydac.com/media/local_resources_usa/downloads/catalog/standard_coolers/cooler_coolingsys_pdfs/hex_industrial-coolers.pdf). A search snippet citing catalog.hydac.com gave 4 / 9 / 15 psi for a "HEX 615-10" at the same flows (not verified on the page). — [catalog.hydac.com HEX](https://catalog.hydac.com/item/plate-heat-exch-brazed-liq-cooled-stand-/hex-series/2582234)
- SWEP: models B25T, B220, B320T and B427 are positioned for oil cooling. The handbook says turbulent oil flow is harder to reach and advises choosing the unit whose pressure drop is closest to the allowed maximum in the SWEP software. — [SWEP oil coolers](https://www.swepgroup.com/applications/manufacturing/oil-coolers); [SWEP handbook, hydraulic oil cooling](https://swep.net/industrial-handbook/hydralic-oil-cooling)
- SWEP D-Thermx wiki (from a search snippet): port pressure drop should stay below 20 % of the total BPHE Δp. Oils of the same ISO VG can differ in c_p by more than 10 %. — [SWEP D-Thermx wiki](https://dthermx-wiki.swep.net/en/Warnings/SinglePhase)
- NREL (secondary snippet): dielectric fluids bring "high pressure drop (due to higher viscosities)". One power-electronics HX measured 0.43 psi at 6 L/min, and a double-side-cooled AC-100 design measured about 4 kPa at 4 L/min. These are not chillers. — [NREL FY24 85894](https://www.nrel.gov/docs/fy24osti/85894.pdf)
- Siemens/TotalEnergies: a simulation of a heat-pump architecture with a plate chiller and immersion battery cooling (neural-network surrogate for the refrigerant cycle). It reports a maximum C-rate of 2.25 → 2.41, but no chiller oil-side Δp or UA. — [Siemens Simcenter blog](https://blogs.sw.siemens.com/simcenter/totalenergies-immersion-cooling/)
- Rheinmetall C3-E 400 is an impeller pump specified for dielectric-fluid battery cooling (77 L/min, 1.4 bar). It shows that OEM-grade dielectric battery loops exist, but there is no chiller data. — [Rheinmetall oil pumps](https://www.rheinmetall.com/en/products/thermal-management/pumps/oil-pumps)

### Inferences
- With no oil-side data, the project's Martin plate model for the Valeo chiller, with AC-110 properties, remains the only basis. HYDAC HEX ISO VG 46 Δp points, scaled to 10 cSt, could serve as an order-of-magnitude cross-check of oil-side Δp at 6–18 L/min. In the laminar regime Δp scales roughly with ν, so about 0.2–0.3 × the VG 46 value at 60 °C.

### Gaps
- No Valeo, Mahle, Hanon, Modine or Dana battery-chiller data with oil coolant found. No SWEP, Danfoss or Alfa Laval BPHE sheet with refrigerant/oil data found. No paper with measured refrigerant-to-dielectric-oil chiller capacity and Δp found in this pass. Searching Applied Thermal Engineering or IJHMT for "R1234yf evaporator oil coolant plate" was not done (tool budget).
