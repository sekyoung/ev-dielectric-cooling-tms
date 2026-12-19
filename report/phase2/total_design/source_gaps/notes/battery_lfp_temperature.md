# LFP (LiFePO4/graphite) cell temperature dependence: resistance, power limits, charge heat

Scope: replace [S28] (R ×4.33 at −20 °C from EIS on a 40 Ah cell), the 55 kW @ −20 °C discharge assumption, and the 3–5 C charge heat estimate (33–37 kW vs 71.3 kW sizing). Search date 2026-12-03. Several key full texts (ScienceDirect, Cell Press, Fraunhofer, MDPI) refused automated fetch (HTTP 403/500/bot-wall); those are marked.

Full-text / PDF URLs to save into `refs/` later (not downloaded into the project):
- A1 Yi et al. 2018 (open access, CC BY): https://pmc.ncbi.nlm.nih.gov/articles/PMC9080700/ (PDF: https://pmc.ncbi.nlm.nih.gov/articles/PMC9080700/pdf/ ; publisher PDF: https://pubs.rsc.org/en/content/articlepdf/2018/ra/c8ra03062f)
- EVE LF280 product specification, version E (2019-04-30), File No. LF280-72174: https://mikrocontroller.net/attachment/572319/LF280-280Ah-product_specification-version-e.pdf
- A2 Ma et al. 2018 (open access, CC BY-NC-ND per Semantic Scholar; publisher PII S1002007118307536): https://doi.org/10.1016/j.pnsc.2018.11.002 → https://www.sciencedirect.com/science/article/pii/S1002007118307536 (blocked to the fetch tool, should open in a browser)
- Gorsch et al. 2025, BYD Blade vs Tesla 4680 teardown, Cell Rep. Phys. Sci. (open access): https://doi.org/10.1016/j.xcrp.2025.102453 (blocked to the fetch tool)
- Barai et al. 2019 (review of characterisation methods, author manuscript): https://www.osti.gov/pages/servlets/purl/1530390
- Heat generation of LFP pouch cells, charge and discharge 1–4 C, Energies 11(5):1243 (2018): https://doi.org/10.3390/en11051243 (PDF: https://pdfs.semanticscholar.org/a9ca/b84285fdc9da33587737967ac8a87ec03169.pdf, >10 MB, not read)
- 100 Ah prismatic LFP with HPPC, Energies 18(5):1281 (2025): https://mdpi.com/1996-1073/18/5/1281 (not read, timeout)
- Review of LFP low-temperature performance, Carbon Neutralization (Wiley, OA): https://onlinelibrary.wiley.com/doi/pdfdirect/10.1002/cnl2.70001 (not read)
- 40 Ah prismatic LFP heat by ARC, Int. J. Hydrogen Energy 2018 (paywalled): https://www.sciencedirect.com/science/article/abs/pii/S0360319918308188

## Q1. R(−20 °C)/R(25 °C) for DC-pulse resistance of large LFP cells

### Takeaway
No open source with DC-pulse (HPPC 10/18/30 s) resistance vs temperature for a large-format (≥ 50 Ah) or BYD Blade LFP cell was found. The best measured data available (A1, EIS on a 1 Ah lab pouch) gives full-cell R_total(−20 °C)/R(20 °C) = 3.7 / 5.1 / 6.2 at 100 / 50 / 0 % SOC, so the current ×4.33 sits inside that range but is not conservative at mid-to-low SOC. The −20 °C rise comes from the graphite anode (SEI + charge transfer), not the LFP cathode.

### Cited Findings
- A1 (Yi, Wang, Chen, Wang, Wang 2018, RSC Adv. 8:18597–18603), Table 1 / Fig. 9: full-cell EIS (100 kHz–10 mHz, 5 mV), LFP/graphite soft-pack lab cell with built-in LTO reference, 65 × 60 × 8 mm, 1000 mAh at 0.2 C, 1 M LiPF6 EC/DMC/DEC. R_total = R0 + R_SEI + R_ct, in Ω — [PMC9080700](https://pmc.ncbi.nlm.nih.gov/articles/PMC9080700/):

  | SOC | 20 °C | 0 °C | −10 °C | −20 °C | ratio −20/20 |
  |---|---|---|---|---|---|
  | 100 % | 72.93 | 117.84 | 214.88 | 273.01 | 3.74 |
  | 50 % | 83.65 | 131.74 | 257.65 | 427.27 | 5.11 |
  | 0 % | 85.63 | 155.78 | 412.07 | 531.01 | 6.20 |

  At 50 % SOC the ratios vs 20 °C are 1.57 (0 °C), 3.08 (−10 °C), 5.11 (−20 °C). Ohmic R0 alone: 20.97 → 25.22 Ω (×1.20); R_SEI: 11.35 → 251.30 Ω (×22); R_ct: 51.33 → 150.75 Ω (×2.9) (ratios computed here from the table).
- A1, Table 2 / Fig. 10: electrode split at 50 % SOC vs LTO reference, Ω — [PMC9080700](https://pmc.ncbi.nlm.nih.gov/articles/PMC9080700/):

  | Electrode | 20 °C | 0 °C | −10 °C | −20 °C | ratio −20/20 |
  |---|---|---|---|---|---|
  | Graphite anode (R0/R_SEI/R_ct at −20 °C: 14.55/232.70/81.09) | 26.06 | 58.48 | 173.76 | 328.34 | 12.6 |
  | LFP cathode (R0/R_SEI/R_ct at −20 °C: 10.87/15.77/65.29) | 65.48 | 75.52 | 83.92 | 91.93 | 1.40 |

  The electrode sums do not close exactly on the full cell (20 °C: 91.54 vs 83.65 Ω; −20 °C: 420.27 vs 427.27 Ω). The split by electrode is given only at 50 % SOC.
- A1 test method: EIS only, no DC pulse test; GITT at 0.2 C (20, 0 °C), 0.1 C (−10 °C), 0.05 C (−20 °C) used only for diffusion coefficients (Fig. 8, no numbers in text). The paper warns of lithium deposition during low-temperature charging but gives no current threshold — [PMC9080700](https://pmc.ncbi.nlm.nih.gov/articles/PMC9080700/).
- HPPC resistance depends strongly on pulse length: for one cell (Schweiger et al., cited in the review) R after a 1 C, 10 s pulse = 11 mΩ, after 18 s = 14 mΩ; 10 s and 18 s pulse lengths "have little scientific motivation" but are standard (USABC, IEC 62660-1 pulses C/3, 1C, 2C, 5C, max) — [Barai et al. 2019, OSTI author manuscript](https://www.osti.gov/pages/servlets/purl/1530390), §5.1. (Secondary for that number; not an LFP-specific value.)
- EVE LF280 (280 Ah prismatic LFP, ESS cell) spec gives only AC impedance ≤ 0.25 mΩ (no T dependence, no DCR) — [EVE LF280 spec v.E](https://mikrocontroller.net/attachment/572319/LF280-280Ah-product_specification-version-e.pdf), §4 item 4.
- A 40 Ah prismatic LFP EIS study (−20 to 45 °C) reported that temperature affects R_Ω only slightly but R_ct "more obviously" (search-result snippet only; source paper not identified with certainty — probably the source of [S28]; unverified).
- A 2025 Energies paper on a 100 Ah prismatic LFP cell ran HPPC to fit RC parameters; whether it reports −20 °C values could not be checked (fetch timed out) — [Energies 18(5):1281](https://mdpi.com/1996-1073/18/5/1281).
- No published BYD Blade resistance-vs-temperature data was found. Gorsch et al. 2025 (Blade vs 4680 teardown) report Blade energy density 160 Wh/kg, 355.26 Wh/L and "half the energy losses per volume of the Tesla 4680 cell at the same C-rate" (abstract via secondary coverage; full text blocked) — [Fraunhofer record](https://publica.fraunhofer.de/handle/publica/487289), [DOI 10.1016/j.xcrp.2025.102453](https://doi.org/10.1016/j.xcrp.2025.102453).

### Inferences
- EIS R_total at the lowest frequency (10 mHz, ~100 s time scale) includes SEI and charge-transfer arcs, so it is closer to a long-pulse (10–30 s) DCR than to R0. A ratio from A1 is therefore a fair proxy for a 10–30 s pulse ratio, but A1 is a 1 Ah lab cell whose absolute resistance (~80 Ω, inflated by the reference-electrode design) is unusable; use only ratios.
- A1 is referenced to 20 °C, not 25 °C; extrapolating with the Arrhenius trend would raise the −20/25 ratio a little (order +10–20 %; not computed from data).
- For a design check, ×4.33 is close to the 100 % SOC value (3.7) but below the 50 % SOC (5.1) and 0 % SOC (6.2) values. A pessimistic case of ×5–6 at −20 °C for mid/low SOC is supported by A1.
- Because the anode dominates at −20 °C (×12.6 vs cathode ×1.4), charge-direction resistance and plating risk at −20 °C are worse than the discharge-direction resistance suggests.

### Gaps
- No HPPC (10/18/30 s) DCR vs temperature (−20…45 °C) for a ≥ 50 Ah prismatic LFP or BYD Blade cell found in open sources. Candidates to check by hand: Energies 18(5):1281 (100 Ah), Gorsch et al. 2025 supplementary data, McMaster thesis on a 280 Ah LFP cell (https://prod-ms-be.lib.mcmaster.ca/server/api/core/bitstreams/66e44891-aa1d-4d3b-92ca-4d1cf704f22f/content, not read).
- The 40 Ah EIS paper behind [S28] was not positively identified.

## Q2. LFP discharge power / current limit at −20, −10, 0 °C vs 25 °C

### Takeaway
The only primary map found is the EVE LF280 (280 Ah prismatic LFP) manufacturer specification: at 50 % SOC the allowed 30 s pulse discharge is 1 C at 25 °C and 0 °C, 0.5 C at −10 °C and 0.3 C at −20 °C; continuous discharge drops to 0.1 C at −20 °C. Charging is forbidden below 0 °C. This is a stationary-storage (1 C) cell and a BMS-style limit with life margin, so it is a pessimistic bound for an EV power cell such as the Blade.

### Cited Findings
- EVE LF280 spec v.E, Table 4 "permissible transient (30 s) maximum discharge current (Id)", A (280 A = 1 C) — [EVE LF280 spec](https://mikrocontroller.net/attachment/572319/LF280-280Ah-product_specification-version-e.pdf):

  | T \ SOC % | 100 | 90 | 80 | 70 | 60 | 50 | 40 | 30 | 20 | 10 | 0 |
  |---|---|---|---|---|---|---|---|---|---|---|---|
  | 55 °C | 280 | 280 | 280 | 280 | 280 | 280 | 280 | 280 | 280 | 280 | 0 |
  | 25 °C | 280 | 280 | 280 | 280 | 280 | 280 | 280 | 280 | 280 | 280 | 0 |
  | 10 °C | 280 | 280 | 280 | 280 | 280 | 280 | 280 | 280 | 140 | 140 | 0 |
  | 0 °C | 280 | 280 | 280 | 280 | 280 | 280 | 140 | 140 | 140 | 56 | 0 |
  | −10 °C | 280 | 280 | 280 | 280 | 140 | 140 | 56 | 56 | 56 | 0 | 0 |
  | −20 °C | 140 | 140 | 140 | 140 | 84 | 84 | 28 | 28 | 28 | 0 | 0 |

- Same spec, Table 2 "current MAP of continuous discharging", A, selected rows (columns 55/50/45/25/10/0/−10/−20 °C): 100 % SOC 140/140/280/280/280/84/56/56; 50 % SOC 280/280/280/280/84/56/28/28; 30 % SOC 84/84/84/84/56/28/28/14; 20 % SOC 84/84/84/84/56/28/14/0 — [EVE LF280 spec](https://mikrocontroller.net/attachment/572319/LF280-280Ah-product_specification-version-e.pdf).
- Same spec, capacity at −20 °C: ≥ 70 % of nominal at 0.2 C to 2.0 V after 20 h soak at −20 °C (charged at 23 °C); discharge range −20…55 °C; max continuous discharge 1 C; charge 1 C max only within 0–45 °C — [EVE LF280 spec](https://mikrocontroller.net/attachment/572319/LF280-280Ah-product_specification-version-e.pdf), §4 and performance table item 3.
- Retail copies of the newer LF280K sheet list 1 C continuous, 2 C/30 s pulse, discharge −20…55 °C, ≥ 70 % capacity at −20 °C (secondary, not cross-checked against EVE) — [search summary of LF280K listings](https://www.manualslib.com/manual/3499281/Eve-Lf280k.html).
- Standards: ISO 12405-1/-2 specify capacity tests from −20 °C to 40 °C; self-heating at 10 C, −10 °C can raise cell temperature to ~45 °C, so high-rate cold tests do not stay at the test temperature — [Barai et al. 2019](https://www.osti.gov/pages/servlets/purl/1530390), §2.

### Inferences
- Ratios to 25 °C from LF280 Table 4 (30 s pulse): at 50 % SOC 1.0 (0 °C), 0.5 (−10 °C), 0.3 (−20 °C); at ≥ 70 % SOC 1.0 / 1.0 / 0.5. Continuous (Table 2) at 50 % SOC: 0.2 (0 °C), 0.1 (−10 °C), 0.1 (−20 °C).
- If the pack follows a map like LF280's, deliverable current at −20 °C, 50 % SOC is ~0.3 × the 25 °C value for 30 s and ~0.1 × continuous; voltage sag lowers power further. Holding 55 kW at −20 °C would then need a pack whose 25 °C 30 s current rating is ≥ ~3× the −20 °C current demand. Whether a Blade 2.0 pack meets this depends on its own map (not found).
- Cross-check with resistance: A1's ×5.1 resistance at −20 °C (50 % SOC) is consistent in size with a 0.1–0.3 current fraction from a voltage-limited map.

### Gaps
- No BYD Blade / Blade 2.0 cell or pack power map vs temperature was found in open sources. No CATL/CALB EV-grade LFP map was read.
- No SAE / NREL / INL pack-level cold power data for LFP was found within the search budget.

## Q3. Heat generated in LFP during 3–5 C charge vs discharge

### Takeaway
No open, quantitative measurement of LFP heat at 3–5 C charge on a large prismatic cell was found and read. Qualitative findings: irreversible (overpotential) heat dominates at high rate; the reversible (entropic) term is endothermic on charge and exothermic on discharge for LFP, so at equal current and temperature the charge heat is slightly lower than discharge heat. The current 33–37 kW estimate vs 71.3 kW sizing cannot be confirmed or refuted from what was read.

### Cited Findings
- Calorimetry on a 20 Ah A123 prismatic/pouch LFP cell (0.25–3 C discharge, −10…40 °C): heat rate increases with C-rate; the reversible heat is exothermic during discharge and endothermic during charge (search summary of the paper; full text not read) — [Measurements of heat generation in prismatic Li-ion batteries, J. Power Sources 2014](https://www.sciencedirect.com/science/article/abs/pii/S0378775314003504).
- LFP pouch cells, charge and discharge at 1–4 C: heat rate from entropy coefficient and overpotential increases with SOC during charge and DOD during discharge; fitted polynomials given for 3 C charge and 3 C discharge (abstract-level; numbers not extracted) — [Energies 11(5):1243](https://doi.org/10.3390/en11051243).
- 4C–1C–CV charge of a 2.3 Ah A123 cylindrical LFP cell: heat "dominated by the irreversible component associated with cell overpotential", the CV stage cuts heat (search summary; full text timed out) — [Batteries 2(4):32 (2016)](https://www.mdpi.com/2313-0105/2/4/32).
- 40 Ah prismatic LFP: ARC heat measurement with HPPC resistance and potentiometric entropy coefficient (paywalled) — [Int. J. Hydrogen Energy 2018](https://www.sciencedirect.com/science/article/abs/pii/S0360319918308188).
- Isothermal calorimetry on an LFP/graphite pouch cell: reversible heat both endo- and exothermic and more important at low rates; ambient temperature changes irreversible heat through resistance, reversible heat little affected (thesis, search summary) — [Chalmers thesis](https://odr.chalmers.se/server/api/core/bitstreams/fd012da8-2844-48b1-bd12-b2cac048e2a7/content).
- BYD Blade has about half the loss per volume of a Tesla 4680 at equal C-rate (secondary) — [Fraunhofer record of Gorsch et al. 2025](https://publica.fraunhofer.de/handle/publica/487289).
- LF280 spec: fast charge (1 C) only at 10–45 °C; 30 s pulse charge at 50 % SOC: 280 A (1 C) at 25 °C, 56 A (0.2 C) at 0 °C; no charge below 0 °C (Tab. 1, Tab. 3) — [EVE LF280 spec](https://mikrocontroller.net/attachment/572319/LF280-280Ah-product_specification-version-e.pdf).

### Inferences
- Since q = I²R_eff − I·T·dU/dT and the LFP entropic term opposes Joule heat on charge, using discharge resistance for charge heat is slightly conservative at 25–45 °C. At low temperature the anode-dominated rise (A1 Table 2) makes charge-direction overpotential larger, which can reverse this; fast charge would only run warm (≥ 10–25 °C) anyway.
- Without a measured R_eff for the Blade at 3–5 C, the 71.3 kW sizing value is not supported or ruled out by these sources; the 33–37 kW estimate stays an estimate.

### Gaps
- No W/cell or W/Ah data at 3–5 C charge for a large prismatic LFP cell was extracted. Best next reads (by hand): Energies 11(5):1243 (3 C charge vs discharge curves), Int. J. Hydrogen Energy 2018 40 Ah ARC paper (paywalled), Gorsch et al. 2025 (Blade loss data at several C-rates).

## Q4. What A1 and A2 actually report

### Takeaway
A1 is fully read (numbers above): at −20 °C and 50 % SOC the LFP cathode resistance rises only ×1.40 vs 20 °C while the graphite anode rises ×12.6, and the full cell ×5.1. A2's full text could not be retrieved, so its "LFP cathode resistance ~3× at −20 °C" statement and its primary source remain unverified; A1 does not support a ×3 cathode rise.

### Cited Findings
- A1: Tables 1 and 2, Figs. 9 and 10 (values in Q1). Cell is a lab LFP/graphite pouch (1000 mAh) with LTO reference, EIS only, temperatures 20/0/−10/−20 °C, SOC 100/50/0 % — [PMC9080700](https://pmc.ncbi.nlm.nih.gov/articles/PMC9080700/). The paper itself does not state which electrode dominates; that reading is from Table 2.
- A2: Ma S., Jiang M., Tao P., Song C., Wu J., Wang J., Deng T., Shang W., Prog. Nat. Sci.: Mater. Int. 28(6):653–666 (2018), DOI 10.1016/j.pnsc.2018.11.002, PII S1002007118307536, listed as open access (hybrid, CC BY-NC-ND) — [Semantic Scholar API record](https://api.semanticscholar.org/graph/v1/paper/DOI:10.1016/j.pnsc.2018.11.002?fields=title,openAccessPdf,externalIds). ScienceDirect returned HTTP 403 to the fetch tool; no mirror with readable text was found ([Scribd fragment](https://www.scribd.com/document/685980121/2018-Batteries-muy-bueno) only).
- A separate review attributes the low-temperature resistance rise of LFP cells to charge transfer at the LFP/electrolyte interface (search snippet) — [Carbon Neutralization review, cnl2.70001](https://onlinelibrary.wiley.com/doi/pdfdirect/10.1002/cnl2.70001). This conflicts with A1, where the cathode R_ct rises only 47.85 → 65.29 Ω (×1.36) from 20 to −20 °C.

### Inferences
- If the project cites "LFP cathode ×3 at −20 °C" from A2, A1 contradicts it for the cathode alone (×1.4); ×3 fits the A1 full-cell value at −10 °C (×3.08) or the full-cell R_ct at −20 °C (×2.9). The A2 statement may refer to the whole cell or to a different cell; check the A2 text before using it.

### Gaps
- A2 statement, its figure/section and primary reference not read (publisher blocked the tool). Open https://doi.org/10.1016/j.pnsc.2018.11.002 in a browser; the paper is open access.
