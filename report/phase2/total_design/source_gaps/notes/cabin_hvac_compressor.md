# EV cabin climate power and R1234yf e-compressor performance (A3, B4, B7)

Research date 2026-12-03. Nothing has been downloaded into the project. URLs to save into `refs/` are listed under each item.
"Primary" means the organisation that ran the test published it. "Secondary" means a report about someone else's test.

## Q1 (A3): What A/C power did ADAC measure, per vehicle, under what conditions? Are there comparable primary tests at 35–40 °C?

### Takeaway
ADAC tested **only one vehicle, a Tesla Model Y**. In an 8 h stationary "traffic-jam" test in its climate chamber at up to 35 °C with UV/solar lamps and the cabin set to 20 °C, it drew about 1.5 kW continuously (the article gives 1.3–1.5 kW), about 12 kWh in 8 h. The primary source can replace the ArenaEV citation. ANL stationary soak data at 95 °F (35 °C), cabin 72 °F (22 °C), give lower HVAC power: 0.76–0.96 kW for two BEVs.

### Cited Findings
- **ADAC article (primary, 30.07.2024)**, "Mit E-Auto im Sommerstau: Wie viel Reichweite frisst die Klimaanlage?" ([ADAC](https://www.adac.de/rund-ums-fahrzeug/elektromobilitaet/laden/elektroauto-reichweite-klimaanlage-verbrauch/)):
  - Vehicle: Tesla Model Y, the only vehicle measured.
  - Power: "1,3 bis 1,5 kW Batterieleistung", i.e. 1.3–1.5 kWh per hour and "12 kWh Stromverbrauch in acht Stunden".
  - Range and battery loss: about 8 km/h (64 km in 8 h), or about 2 %/h of battery (16 % in 8 h).
  - Conditions: lab base temperature 35 °C, cabin set point 20 °C, 8 h stationary, sun simulated by lamps (intensity not given), outer windscreen surface up to 60 °C. Preconditioning is not stated.
- **ADAC press release (primary, 30.07.2024)** ([ADAC Presse](https://presse.adac.de/meldungen/adac-ev/technik/adac-testlabor-elektromobilitaet-hitzetest-eroeffnet-neuen-klima-pruefstand.html)):
  - Power: "about 1.5 kW" of continuous cooling power, with short deviations when the solar load changed or doors were opened.
  - Energy: about 12 kWh, i.e. 16 % SOC in 8 h.
  - Vehicle and mode: start at 60 % SOC, in Camping Mode.
  - Temperatures: up to 35 °C ambient on a simulated summer day; cabin held below 25 °C at head and foot level; dashboard 30–45 °C; windscreen outside above 60 °C.
  - Location: new climate test bench in Landsberg am Lech.
  - No other vehicles were tested.
- Secondary coverage gives "1.2 to 1.5 kW" ([auto motor und sport](https://www.auto-motor-und-sport.de/tech-zukunft/elektroauto-klimaanlagen-und-die-reichweite-bleiben-e-autos-im-sommer-stau-liegen/)). That is a slight mismatch with ADAC's own 1.3–1.5 kW, so cite ADAC.
- **DOE VTO Program Record, 09/12/2024 (primary, ANL AMTL data)**, "Impact of Cold Ambient Temperature and Extreme Conditions on Electric Vehicles", by Walsh, Isaac (DOE) and Vijayagopal, Rousseau, Seo, Kim (ANL) ([DOE PDF](https://www.energy.gov/sites/default/files/2024-10/Impact_of_Cold_Ambient_Temperature_on_BEV_Performance_v15_TechEditFinal_12Sep2024__0.pdf)).
  - Source: Table 2, "BEV and ICEV Stationary Runtime to Maintain 72°F Cabin Temperature", stationary/idle.
  - Values at **95 °F (35 °C)** ambient:
    - BEV 1 (62 kWh pack, heat pump + resistance heater): HVAC 956 W, other 544 W, runtime 39.5 h.
    - BEV 2 (66 kWh pack, resistance heater only): HVAC 755 W, other 239 W, runtime 64.6 h.
    - Idling ICEVs for comparison: 11 and 11.7 kW of fuel power.
  - I checked the runtimes against UBE/(HVAC + other); they close (59.3/1.500 = 39.5 h).
  - Solar load is not stated in the record.
- Same record: in dynamometer drive cycles at 95 °F, BEV range fell by an average of 14 % against 72 °F ([DOE PDF](https://www.energy.gov/sites/default/files/2024-10/Impact_of_Cold_Ambient_Temperature_on_BEV_Performance_v15_TechEditFinal_12Sep2024__0.pdf), Fig. 1). Cycles: EPA city/highway, cabin 72 °F.
- DOE VTO merit review 2014 (Stutenberg, ANL): a 2013 Nissan Leaf on a sunny 95 °F day with a 72 °F target. A search snippet showed "5.7 kW" and "2.2 kWh" without saying what they measure. Not verified ([DOE AMR 2014](https://www.energy.gov/sites/prod/files/2014/07/f17/vss030_stutenberg_2014_o.pdf)).

### Inferences
- Steady stationary A/C at 35 °C:
  - With strong simulated sun and a 20 °C set point: about 1.3–1.5 kW electrical (ADAC).
  - With a 22 °C set point (ANL; solar not stated): about 0.8–1.0 kW.
- Our 1.3–1.5 kW is the upper, sun-loaded case at 35 °C. At 40 °C, and while driving with fresh-air ventilation, it would be higher. Both data sets are idle, recirculation-type soaks, not driving.
- Back-calculated refrigerant duty: with COP 2–3, 1.5 kW electrical means roughly 3–4.5 kW of cabin cooling duty at 35 °C steady state. This is consistent with a cabin share of the ≈ 8.6 kW refrigerant duty only during pull-down or at 40 °C.

### Gaps
- No primary source gives ADAC's solar intensity (W/m²) or the exact test date.
- No other vehicles were in the ADAC heat test.
- I did not find primary AAA, NAF or Consumer Reports A/C kW measurements at 35–40 °C. AAA (2019) reported range loss, not kW, and I did not fetch it.
- The ANL raw data in the D3 database (anl.gov/taps/d3) should have 95 °F + 850 W/m² cycles with HVAC power traces, but I did not access them.

## Q2 (B4): What COP does an R1234yf EV system achieve at 25 and 40 °C ambient for 5–12 kW chiller/evaporator duty?

### Takeaway
The cleanest measured R1234yf EV data (Song et al., Energies 2023, real EV heat-pump/AC hardware, water-cooled condenser) gives a **system COP (compressor + fan) of 3.52 / 3.05 / 2.01 at condenser coolant 20 / 30 / 40 °C** in cabin cooling (7.5 / 7.4 / 5.5 kW). In battery-chiller mode it gives **COP 4.20 / 3.87 at 20 / 30 °C** (6.05 / 6.56 kW); 40 °C coolant was "inoperable". Our assumptions compare as follows:
- COP 3.5 at 25 °C ambient is plausible for chiller duty but optimistic for cabin cooling (about 3.0).
- COP 2.5 at 40 °C ambient is **optimistic**: the condenser sink at 40 °C ambient is above 40 °C, where the measured COP is already about 2.0 and capacity drops by about 26 %.

### Cited Findings
- **Song J., Eom S., Lee J., Chu Y., Kim J., Choi S., Choi M., Choi G., Park Y.**, "Experimental Study of an Air-Conditioning System in an Electric Vehicle with R1234yf", *Energies* 16 (2023) 8017, doi:10.3390/en16248017 (Pusan National Univ.; primary, open access) ([PDF](https://mdpi-res.com/d_attachment/energies/energies-16-08017/article_deploy/energies-16-08017.pdf), [HTML](https://www.mdpi.com/1996-1073/16/24/8017)).
  - **System:** an R134a-designed EV heat-pump system run on R1234yf with an internal heat exchanger, a water-cooled condenser and a water chiller.
  - **Optimum charge:** 0.9 kg for cooling and battery cooling (Fig. 3).
  - **Measurements:** compressor power from measured V·I; system power = compressor + fans; steady-state average of the last 5 min.
  - **Test matrix:** Table 2.
  - **Cooling mode, Fig. 5c** (compressor 50 %, HVAC fan 12 V, condenser coolant 10 L/min, condenser coolant temperature 20 / 30 / 40 °C):

    | Condenser coolant | Cooling capacity | COP |
    |---|---|---|
    | 20 °C | 7.52 kW | 3.52 |
    | 30 °C | 7.43 kW | 3.05 |
    | 40 °C | 5.49 kW | 2.01 |

  - **Cooling mode, Fig. 5a** (compressor load 30 / 50 / 80 %, condenser coolant 30 °C):
    - Capacity: 4.83 / 7.43 / 8.13 kW.
    - COP: starts at 2.87, peaks near 50 % load, then falls. The text says the COP rises to "2.87, 3.05, and …"; the 80 % value was garbled in the extraction, so read it from the figure.
  - **Battery-cooling (chiller) mode, Fig. 6a** (compressor 30 / 50 / 80 %, evaporator coolant 30 °C / 10 L/min):
    - Capacity: 0.22 / 6.56 / 7.92 kW.
    - COP: 0.22 / 3.87 / 2.52.
  - **Battery-cooling (chiller) mode, Fig. 6b** (condenser coolant 20 / 30 °C):
    - Capacity: 6.05 / 6.56 kW.
    - COP: 4.20 / 3.87.
    - 40 °C condenser coolant was "an inoperable condition".
  - **Not stated:** evaporating and condensing saturation temperatures, compressor displacement and compressor speed (load is given as % of voltage).
- **Sanden electric compressor brochure** ("Electric Compressors from Sanden", 2025 expanded range; primary manufacturer data; R134a/R1234yf; the plotted curves could not be extracted as text) ([PDF](https://sanden.com/wp-content/uploads/2023/08/sanden-2025_Expanded_Range_Electric_Compressor_Brochure.pdf)):

  | Model | Voltage | Speed | Cooling | Rating point | Saturation temps (if absolute) |
  |---|---|---|---|---|---|
  | SHS15, 15 cc | 24 V | 700–5000 rpm | 3 kW | 4250 rpm, Pd/Ps = 1.1/0.4 MPa, SH/SC 10/5 K | — |
  | SEE27, 27 cc | 155–460 V | 1000–5100 rpm | 4 kW | 7000 rpm (as printed), Pd/Ps = 2.5/0.3 MPa, SH/SC 25/10 K | — |
  | SHS33, 33 cc Gen2 | 165–432 V | 700–8500 rpm | **5 kW** | **5000 rpm, Pd/Ps = 1.5/0.3 MPa, SH/SC 25/10 K** | T_evap ≈ −1.5 °C, T_cond ≈ 56 °C |

  - The saturation temperatures come from my CoolProp check for R1234yf: 0.3 MPa → −1.5 °C, 1.5 MPa → 56.0 °C.
  - If the pressures are gauge, the SHS33 point is about 7 / 59 °C.
  - The brochure also mentions an 800 V 33 cc SEE33 (800–8500 rpm). Its data were not extracted.
- Valeo TME 34 sheet (2024): 33.5 cc, 600–9000 rpm, for cabin/battery cooling and heat pump use. Capacity was not visible in the search snippet ([Valeo/Spheros PDF](https://spheros.com/media/Document/5009/Valeo_TME_34_-2pgs.-2024.pdf)). Not verified.
- Guo et al. 2024 (snippet only; secondary; journal not confirmed):
  - System: an R1234yf A/C with a battery chiller loop under realistic EV conditions, compared with R134a.
  - Result at maximum cooling capacity with a 1.5 kW chiller load: −23.6 % HVAC capacity, −10.5 % compressor power, −8.1 % COP.
  - Result at high load: COP −1 to −16.3 %.
  - I could not reach the full text, so treat it as unverified.
- Reviews: R1234yf has 0.8–2.7 % (up to about 11.8 %) lower COP than R134a, depending on conditions (search snippets of reviews; secondary). The heat-pump PDF at [Springer s43979-024-00091-x](https://link.springer.com/article/10.1007/s43979-024-00091-x) is likely relevant but was not read.

### Inferences
- **25 °C ambient:** the condenser coolant/air sink is about 30 °C.
  - Measured system COP ≈ 3.05 (cabin evaporator) to 3.87 (chiller) at about 6.5–7.4 kW.
  - COP 3.5 is defensible for chiller-dominated duty. For a mixed cabin + chiller 8.6 kW duty, about 3.0–3.3 is more defensible.
- **40 °C ambient:** with a radiator approach of about 5–10 K, the condenser sink is 45–50 °C. Song's data stop at 40 °C coolant: COP 2.01 with capacity down 26 %; the chiller was inoperable at 40 °C.
  - A COP of **about 1.8–2.0** (Sanden's 5 kW rating at about 56 °C condensing has the same order of lift) is a more defensible design value than 2.5.
  - Suggestion: run the pessimistic set with COP 2.0 at 40 °C, or 1.8 if the condenser is air-cooled at 40 °C.
- **Capacity:** a single 33 cc compressor delivers about 5 kW at 5000 rpm at hot rating conditions (Sanden SHS33).
  - Linear speed scaling to about 8000 rpm suggests about 8 kW. This is an upper estimate, since volumetric efficiency falls.
  - About 8.6 kW of total refrigerant duty at 40 °C therefore needs a 33–45 cc class unit near maximum speed. The 12 kW chiller class is a heat-exchanger rating, not a compressor capacity at 40 °C.
- Electrical compressor input for 8.6 kW of duty: about 4.3–4.8 kW at COP 1.8–2.0 (40 °C), against 3.4 kW at COP 2.5. About 2.5–2.9 kW at COP 3.0–3.5 (25 °C).

### Gaps
- I found no public Hanon, Denso, Mahle, Brose or Valeo e-compressor map giving capacity and input power against condensing temperature. Suppliers publish nominal capacity only. Sanden's charts are only in the PDF graphics, so read them off the saved PDF.
- No measured EV system data at 40 °C **air** ambient with stated evaporating and condensing temperatures were found. Song uses coolant temperatures, not air ambient.
- SAE J2765 test-point data for R1234yf were not accessible (paywalled). The SAE CRP1234 reports may have them.
- Whether the Sanden pressures are absolute or gauge is not stated.

## Q3 (B7): What cabin heating power is drawn at −20 °C by PTC vs heat-pump EVs (steady state and warm-up)?

### Takeaway
No primary −20 °C measurement was found. The closest primary data are ANL stationary tests at **0 °F (−17.8 °C), cabin 72 °F**. They give HVAC power including battery thermal management of:
- **3.73 kW for a resistance-heater-only BEV**;
- **3.38 kW for a heat-pump + PTC BEV**, where the heat pump contributes little at 0 °F.

This matches our 3.7 kW resistance-heater assumption almost exactly. Warm-up peaks are higher: about 8.75 kW for a Tesla Model 3 heat pump at −10 °C, with about 4–5 kW average over the first cycle.

### Cited Findings
- **DOE VTO Program Record (09/12/2024, ANL AMTL; primary)** ([DOE PDF](https://www.energy.gov/sites/default/files/2024-10/Impact_of_Cold_Ambient_Temperature_on_BEV_Performance_v15_TechEditFinal_12Sep2024__0.pdf)):
  - **Table 2**, stationary, cabin 72 °F (22.2 °C):

    | Ambient | BEV 1 (heat pump + resistance, 62 kWh) | BEV 2 (resistance only, 66 kWh) |
    |---|---|---|
    | **0 °F (−17.8 °C)** | HVAC 3376 W + other 390 W; runtime 14.5 h on 54.5 kWh UBE | **HVAC 3732 W** + other 390 W; runtime 15.0 h on 61.6 kWh UBE |
    | 20 °F (−6.7 °C) | HVAC 1848 W + other 479 W | HVAC 2898 W + other 253 W |

  - The runtimes close: 61.6/(3.732 + 0.390) = 14.9 h.
  - **Fig. 6 text:** HVAC power "including thermal management of the battery" is **1.8–3.7 kW** for these two BEVs at 0 °F and 20 °F. The heat pump cuts HVAC power by 38 % at 20 °F. At 0 °F, BEV 1 "must use the electric resistance heater to meet most of the heating load"; the heat pump contributes "a small portion because of limited COP".
  - **Secondary, cited in the record:** a real-world Tesla Model 3 at 15 °F with a 65 °F cabin used 1.6 kW of resistance heating (Car and Driver).
  - **Background statement:** convection HVAC "typically require 2,000 to 4,000 W".
  - The ANL dynamometer range is 0 °F to 95 °F, so there is no −20 °C point.
- **Humphries K., Loiselle-Lapointe A. (Environment and Climate Change Canada)**, "…Tesla Model 3 PTC vs heat pump…", *World Electric Vehicle Journal* 17(4) 168, 2026, doi:10.3390/wevj17040168 (primary; extended from an EVS38 paper) ([MDPI](https://www.mdpi.com/2032-6653/17/4/168)).
  - Vehicles: a 2020 Model 3 LR AWD with a PTC heater and a 2022 Model 3 LR AWD with an R1234yf heat pump.
  - Tests: chassis dynamometer, UDDS cycles at −10, −7, 0 and 25 °C. The lowest point is −10 °C: "testing at temperatures colder than −10 °C was not possible".
  - Warm-up:
    - Heat-pump cold-start peak: almost 8.75 kW at −10 °C, above the PTC peak (the PTC is PWM-controlled).
    - Average cold-start heating load: 4–5 kW over the first UDDS cycles at the lowest temperatures, for both heater types.
  - Estimated heat-pump COP (PTC energy / HP energy): 0.80–1.93 at −10 °C, 1.09–2.10 at −7 °C, 1.53–3.33 at 0 °C.
- **ADAC heating test** (article 16.12.2022; primary; −10 °C ambient, target average cabin 20 °C) ([ADAC](https://www.adac.de/rund-ums-fahrzeug/elektromobilitaet/tests/heizung-elektroauto/)):
  - **Heat-up energy:**

    | Vehicle | Heat pump | Heat-up energy | Time to 20 °C |
    |---|---|---|---|
    | Hyundai Kona Elektro | not stated | 1.5 kWh | ~25 min |
    | Fiat 500e | no (implied) | 1.5 kWh | just over 30 min |
    | Tesla Model Y | yes | 1.6 kWh | not reached in 40 min (max 15 °C) |
    | Renault Zoe | yes | 1.8 kWh | not reached in 40 min (max 14 °C) |
    | VW e-Up | no (implied) | 2.0 kWh | not reached in 40 min (max 10 °C) |
    | BMW iX | yes | 2.0 kWh | 12.5 min |
    | VW ID.3 | yes | 2.3 kWh | ~25 min |

  - **Holding power (stationary):** 1.5–2 kW across vehicles, not given per vehicle.
  - **Conclusion:** no significant heat-pump advantage at −10 °C.
- Recurrent cites an average of 1.6 kW (PTC) against 1.1 kW (heat pump) for a Model 3. Temperature not stated; secondary ([Recurrent](https://recurrentauto.com/research/heat-pumps)).

### Inferences
- **Steady state at −20 °C:** extrapolating ANL's 0 °F (−17.8 °C) data by about 2 K adds only a few %, giving about 3.5–4.0 kW of HVAC electrical power for a mid-size BEV holding 22 °C. This figure includes battery thermal management. Heat pumps give little benefit at this temperature (their COP is near 1).
  - Our **3.7 kW resistance-heater assumption is well supported as a steady-state value**, and is mildly conservative for heat-pump cars.
- **Warm-up/pull-down at −20 °C:** expect 5–9 kW peaks for the first 10–20 min. ECCC measured 8.75 kW at −10 °C, and PTC heaters in this class are typically rated 5–7 kW.
  - If the design case is a cold start, the transient heater load should be about 6–8 kW, not 3.7 kW.
  - The 5–7 kW PTC rating is a general industry figure, not from a source fetched here. Verify it before use.

### Gaps
- No primary measurement at −20 °C itself (ANL stops at −17.8 °C, ECCC at −10 °C, ADAC at −10 °C).
- Norwegian NAF/Motor "El Prix" winter tests report range, not heater kW. I did not fetch them.
- The ANL record does not say which vehicles BEV 1 and BEV 2 are. The D3 database files should, but I did not access them.
- I found no Hyundai Ioniq 5 or VW ID.4 heater kW data at −20 °C.

### URLs to save into refs/
- ADAC A/C test: https://www.adac.de/rund-ums-fahrzeug/elektromobilitaet/laden/elektroauto-reichweite-klimaanlage-verbrauch/ (HTML, 30.07.2024)
- ADAC press release: https://presse.adac.de/meldungen/adac-ev/technik/adac-testlabor-elektromobilitaet-hitzetest-eroeffnet-neuen-klima-pruefstand.html (HTML, 30.07.2024)
- ADAC heating test: https://www.adac.de/rund-ums-fahrzeug/elektromobilitaet/tests/heizung-elektroauto/ (HTML, 16.12.2022)
- DOE/ANL program record: https://www.energy.gov/sites/default/files/2024-10/Impact_of_Cold_Ambient_Temperature_on_BEV_Performance_v15_TechEditFinal_12Sep2024__0.pdf (PDF)
- Song et al. 2023: https://mdpi-res.com/d_attachment/energies/energies-16-08017/article_deploy/energies-16-08017.pdf (PDF, open access)
- Humphries & Loiselle-Lapointe 2026: https://www.mdpi.com/2032-6653/17/4/168 (HTML/PDF, open access)
- Sanden e-compressor brochure: https://sanden.com/wp-content/uploads/2023/08/sanden-2025_Expanded_Range_Electric_Compressor_Brochure.pdf (PDF)
- Valeo TME 34 (not verified): https://spheros.com/media/Document/5009/Valeo_TME_34_-2pgs.-2024.pdf (PDF)
