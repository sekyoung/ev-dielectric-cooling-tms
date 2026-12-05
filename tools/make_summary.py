"""Build literature_summary.pdf for the thermoproject (Phase 1 literature base)."""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import sys
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, PageBreak, KeepTogether)

OUT = sys.argv[1]
ss = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=ss["Heading1"], fontSize=15, spaceBefore=10, spaceAfter=6,
                    textColor=colors.HexColor("#1f3b57"))
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontSize=12, spaceBefore=8, spaceAfter=3,
                    textColor=colors.HexColor("#1f3b57"))
B = ParagraphStyle("B", parent=ss["BodyText"], fontSize=9.5, leading=12.5, spaceAfter=3)
SM = ParagraphStyle("SM", parent=B, fontSize=8.3, leading=10.5)
CELL = ParagraphStyle("CELL", parent=B, fontSize=8, leading=10, spaceAfter=0)
CELLB = ParagraphStyle("CELLB", parent=CELL, fontName="Helvetica-Bold")
NOTE = ParagraphStyle("NOTE", parent=SM, textColor=colors.HexColor("#7a4b00"),
                      backColor=colors.HexColor("#fff6e0"), borderPadding=4, spaceBefore=4, spaceAfter=6)

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
pdfmetrics.registerFont(TTFont("Greek", "/usr/share/fonts/google-droid-sans-fonts/DroidSans.ttf"))
D = '<font face="Greek">Δ</font>'  # Greek Delta
ETA = '<font face="Greek">η</font>'
DP = D + "p"
R2 = "R''<sub>th,j-f</sub>"
M2KW = "mm<super>2</super>K/W"


def P(t, s=B):
    return Paragraph(t, s)


def bullets(items, s=B):
    return [P("&bull; " + i, s) for i in items]


def table(rows, widths, header=True):
    data = [[P(c, CELLB if (header and r == 0) else CELL) for c in row] for r, row in enumerate(rows)]
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    st = [("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9aa7b4")),
          ("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3)]
    if header:
        st.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dde6ef")))
    t.setStyle(TableStyle(st))
    return t


def paper(title, cite, facts, take, caveat=None):
    out = [P(title, H2), P(cite, SM), P("<b>What they did and found</b>", B)]
    out += bullets(facts)
    out.append(P("<b>What we take for our design</b>", B))
    out += bullets(take)
    if caveat:
        out.append(P("<b>Caveat:</b> " + caveat, NOTE))
    return out


story = []
story += [P("Literature Summary", ParagraphStyle("T", parent=ss["Title"], fontSize=20)),
          P("Dielectric-fluid direct cooling of EV traction-inverter power switches<br/>"
            "Thermal System Design term project, Phase 1 literature base &middot; compiled 2026-11-07",
            ParagraphStyle("ST", parent=B, alignment=1, fontSize=10.5, leading=14)),
          Spacer(1, 6)]
story.append(P(
    "<b>How to read this.</b> Section 1 maps every paper to the cooling candidates in the brief "
    "(A micropillar microchannel, B impinging jet, C jet + micropillar, D two-phase) and to Phase 2. "
    "Section 2 covers the three papers named in the brief. Section 3 covers recommended papers that are "
    "already downloaded to <i>refs/</i>. Section 4 lists recommended papers that need library access; "
    "their summaries come from abstracts and bibliographic records only. Section 5 lists what the "
    "literature means for our design. All numbers were taken from text extracted from the PDFs, so check them "
    "against the original figures and tables before using them in a calculation.", B))

# ---------------- Section 1 ----------------
story.append(P("1. Map of the literature", H1))
story.append(table([
    ["Paper", "Fluid", "Cooling concept", "Role in our project"],
    ["Waye et al. 2014 (NREL)", "50/50 WEG", "Channel flow vs. jets on plain vs. jets on microfinned surface, full inverter",
     "Evidence for B and C at inverter scale; reliability of finned jet targets; 'passive stack dominates' lesson"],
    ["Osman et al. 2024 (J. Electron. Packag.)", "WEG", "Plastic manifold jets onto LPBF-printed elliptical pin fins embedded in DBC; SS and DS",
     "Architecture template for C; manifold flow balancing; benchmark " + R2],
    ["Lee &amp; Kim 2024 (IJHMT)", "DI water", "Manifold microchannel (MMC) with micro pin-fins vs. plate-fins, Si embedded",
     "Pins beat plates at equal pumping power; short flow length via manifold; fin-side physics for A and C"],
    ["Moreno &amp; Narumanchi (IEEE EPS TC article, posted 2025)", "AmpCool 110 (synthetic hydrocarbon)",
     "Slot jets onto dense Cu fins, ceramic-free SiC module", "Shows C works with a dielectric oil; supports a shared driveline fluid in Phase 2"],
    ["Sung &amp; Mudawar 2008a (IJHMT 51:4342)", "HFE-7100", "Hybrid micro-channel / micro-jet, single-phase",
     "Hybrid jet-channel physics and a correlation with a dielectric fluid (C)"],
    ["Sung &amp; Mudawar 2008b (IJHMT 51:3882)", "HFE-7100", "Same hybrid module, single- and two-phase", "Input for the D (two-phase) discussion"],
    ["Roe et al. 2022 (J. Power Sources)", "HFEs, mineral oils, esters, ...", "Battery immersion cooling review",
     "Phase 2 battery immersion; fluid property, flash point and safety data"],
], [33*mm, 24*mm, 55*mm, 58*mm]))

# ---------------- Section 2 ----------------
story.append(P("2. Core papers (named in the brief)", H1))
story += paper(
    "2.1 Osman et al. (2024): SiC power module cooling with a modular manifold and DBC-embedded heat sink",
    "A. Osman, G. Moreno, S. Myers, J. Major, X. Feng, S. Narumanchi, Y. Joshi, J. Electronic Packaging 146(2) 021007, 2024. "
    "DOI: 10.1115/1.4062869. File: refs/Osman_2024_JEP_SiC-modular-manifold-embedded-heat-sink.pdf",
    ["Motivation: jet impingement is not used in commercial EVs because of " + DP + " and reliability concerns. "
     "The paper adds a low-cost plastic manifold that generates jets in a <b>parallel-flow</b> arrangement to keep " + DP + " low.",
     "Heat sink: millimetre-scale <b>elliptical pin fins</b> additively manufactured (LPBF) onto the DBC copper. "
     "The geometry was optimised for submerged jets with a unit-cell model and exhaustive search, then validated with unit-cell experiments. "
     "The calculated jet diameter is 2.38 mm.",
     "Compared against direct DBC cooling and a baseplate-integrated heat sink, for single-sided (SS) and double-sided (DS) cooling of a half-bridge SiC module "
     "(three MOSFETs per switch position, three stacked modules per inverter).",
     "Results (WEG): " + R2 + " = <b>11.8 " + M2KW + " (SS)</b> and <b>6.87 " + M2KW + " (DS)</b>, which is 75% and 85% lower than the 2015 BMW i3 "
     "(~47 " + M2KW + ", 1.6 W pumping) at the same 10 L/min inverter flow. For comparison, the 2014 Honda Accord is ~67 " + M2KW + " at 1.0 W.",
     "Against direct DBC cooling, jets on the optimised pins reduce R by ~36% (SS) and ~63% (DS). "
     "DBC-embedded and baseplate-integrated pins give similar R, but embedding removes bonded interfaces, which helps reliability.",
     "Manifold: CFD-tuned taper angles and fillets balance six jet orifices to within 4%. "
     "Module " + DP + " = 4420 Pa at 3.33 L/min; inverter pumping power ~0.74 W; inverter volume ~250 cm<super>3</super> (100 kW/L achievable).",
     "DS jets dissipated 1.2 kW/cm<super>2</super> at T<sub>j,max</sub> &lt; 150 &deg;C, single-phase. Heat spreading near the junction is needed to stay below "
     "onset of nucleate boiling (ONB) and below the fluid flash point."],
    ["This is the <b>architecture template for candidate C</b>: a plastic manifold makes jets that hit a pin-fin array integrated into the substrate or spreader, not the die. "
     "This matches the brief's preference for heat-spreader integration.",
     "The manifold flow-balancing method (equal flow per jet) maps directly to the brief's 'flow uniformity' metric.",
     "Use the " + R2 + " values in Section 5 as sanity-check benchmarks."],
    "All results are for WEG. The pin geometry was optimised for WEG and has to be re-optimised, or at least re-evaluated, for a dielectric oil "
    "with lower k and higher viscosity.")

story += paper(
    "2.2 Lee &amp; Kim (2024): Manifold microchannel with pin-fins for ultra-high heat flux",
    "Y.J. Lee, S.J. Kim (KAIST), Int. J. Heat Mass Transfer 224, 125336, 2024. DOI: 10.1016/j.ijheatmasstransfer.2024.125336. "
    "File: refs/Lee-Kim_2024_IJHMT_manifold-microchannel-pin-fins.pdf",
    ["Embedded silicon cooler (1 mm thick): a glass manifold wafer with five inlet/outlet conduits, anodically bonded onto a Si wafer with etched micro pin-fins "
     "(diameter 50 &micro;m, height 75 &micro;m, porosity 0.75). The heater is 5 &times; 5 mm<super>2</super>. Plate-fins with the same porosity, thickness and height are the control.",
     "In an MMC, the overlaying manifold splits the channels into many short impingement zones. "
     "Flow length is short, so " + DP + " and the chip temperature difference are much lower than in conventional microchannels.",
     "DI water, single-phase, 50-300 ml/min (pumping power 0.28-33 mW).",
     "At <b>fixed pumping power</b>, pin-fins have on average <b>40% lower effective thermal resistance</b> than plate-fins, "
     "from ~20% higher h, ~40% more effective area and ~25% lower " + DP + ".",
     "At 300 ml/min: ~1.2 kW/cm<super>2</super> with heater &lt; 110 &deg;C at only 7 mW pumping power (COP 41,300, 5.3&times; the plate-fin COP)."],
    ["Evidence for <b>pins over plate fins or straight microchannels</b> when the flow is fed from a manifold. This supports choosing a pin array as the target surface in C.",
     "The 'short flow length' principle: alternate many inlet and outlet slots across the die instead of one long channel. "
     "This reduces " + DP + " and the streamwise temperature rise, and it applies to both A and C.",
     "A <b>fixed-pumping-power</b> comparison method, which is exactly the basis the brief asks for. COP = Q / W<sub>pump</sub> is a useful extra metric."],
    "The design is die-embedded silicon with 50 &micro;m features, tested with DI water at 1 kW/cm<super>2</super>. The brief warns explicitly against copying "
    "high-density lab pillar geometries and against assuming that literature gains transfer to dielectric fluids. With a viscous dielectric oil and an automotive "
    "contamination environment, 50 &micro;m gaps are a clogging risk. Rescale to sub-mm or mm pins on a Cu spreader or DBC, and use this paper for the "
    "<i>principle</i>, not the dimensions.")

story += paper(
    "2.3 Waye et al. (2014): Jet impingement and microfinned surfaces for a traction-drive inverter",
    "S.K. Waye, S. Narumanchi, M. Mihalic, G. Moreno, K. Bennion, J. Jeffers (NREL), NREL/CP-5400-61060, 2014 (IEEE ITherm conference paper). "
    "File: refs/Waye_2014_NREL_jet-impingement-microfinned-inverter.pdf",
    ["A commercial inverter (IGBT + diode modules) was tested on a dynamometer at 40-100 kW in three configurations: baseline aluminium channel-flow heat exchanger, "
     "submerged jets on plain surfaces, and jets on microfinned surfaces.",
     "Coolant: 50/50 WEG at 70 &deg;C, 2-10 L/min (10 L/min is the typical industry rate). Nozzles are 1.4 mm, eight per nozzle plate, one under each IGBT or diode. "
     "Jet Re is ~500-2500. The manifold is plastic (Delrin or nylon), so it is lighter.",
     "Microfins are ~100 &micro;m wide and ~200 &micro;m tall, giving ~11&times; the area of a plain surface. On microfins, h at velocity v is about the same as on a plain surface at 2v.",
     "Full power: jets + microfins gave up to <b>17%</b> lower thermal resistance than channel flow. "
     "<b>Plain jets gave only ~3%.</b> Specific power improved by up to 36%, power density by 12%, and weight dropped by ~3 kg.",
     "Low power (105 W): R dropped by 5% (plain) and 13% (microfin). The <b>convective resistance dropped by up to 37%</b>, but the total resistance moved much less, "
     "because the passive package stack (baseplate, thermal grease, DBC) dominates.",
     "Reliability: Ni-plated microfins under 5 m/s jets of 65 &deg;C automotive WEG were tested for several months with no surface degradation."],
    ["<b>More useful than 'reliability only'.</b> It is direct inverter-scale evidence that B alone (jets on a flat surface) is weak and that B plus an enhanced surface (C) is better. "
     "This predicts the ranking we should then check by calculation.",
     "The 'passive stack dominates' lesson tells us where to spend design effort: once convection is good, the package (ceramic, thermal grease, baseplate) limits " + R2 + ". "
     "This motivates DBC-embedded fins (Osman) or a ceramic-free spreader (Moreno, Section 3).",
     "Gives B-candidate geometry (one 1.4 mm nozzle per device) and erosion and clogging evidence for the reliability and cleanability criteria."],
    "WEG, an IGBT-generation package and a 2014 thermal-grease stack. Use it for trends and reliability, not for absolute numbers.")

# ---------------- Section 3 ----------------
story.append(P("3. Recommended papers already in refs/", H1))
story += paper(
    "3.1 Moreno &amp; Narumanchi: Dielectric fluid cooling of power electronics modules (strongly recommended)",
    "G. Moreno, S. Narumanchi (NREL), 'Dielectric Fluid Cooling of Power Electronics Modules', IEEE EPS Thermal &amp; Mechanical TC article "
    "(posted at eps.ieee.org, 2025). File: refs/Moreno_2025_IEEE-EPS_dielectric-fluid-cooling-power-modules-driveline-fluids.pdf",
    ["<b>Ceramic-free module:</b> SiC MOSFETs (650 V, ~5&times;5 mm) are soldered directly onto a finned copper heat spreader that is both conductor and spreader. "
     "The dielectric fluid touches only the finned copper, not the devices. "
     "Removing the ceramic, usually the largest package resistance, offsets the dielectric fluid's poorer properties.",
     "Convection: <b>slot jets onto dense copper fins</b> directly under the devices (fins 0.2 mm thick, 4 mm tall, 0.43 mm gaps). "
     "The jet manifold is 3D-printed PEEK and the housing is PPS, both automotive high-temperature plastics compatible with dielectric fluids.",
     "Predicted h<sub>eff</sub> ~17,300 W/m<super>2</super>K at 4 L/min (0.33 m/s jet velocity). Tests used <b>AmpCool 110</b> (synthetic hydrocarbon) at 70 &deg;C inlet, "
     "1-4 L/min. CFD matched experiments within ~10%.",
     R2 + " = <b>17.4 " + M2KW + "</b> predicted at 6 L/min. Compared with the 2015 BMW i3 (WEG, 10 L/min), R is 65% lower and pumping power 80% lower. "
     "Compared with a Cree SiC module on a cold plate, R is 20% lower and pumping power 80% lower.",
     "Single-phase was chosen on purpose. Driveline fluids are oils and cannot be used for two-phase cooling. Single-phase is simpler. "
     "It also allows one driveline fluid to cool both the power electronics and the electric machine. "
     "The authors also note that two-phase dielectrics are expensive and raise PFAS concerns. Alpha 6, Ford Mercon LV and new Infineum e-driveline fluids were also evaluated."],
    ["This is the closest published match to our brief: dielectric-fluid direct cooling of EV power switches using concept C.",
     "It gives a rationale for <b>excluding D</b> (two-phase), and the shared-driveline-fluid argument leads straight into Phase 2.",
     "The ceramic-free package is a strong design lever, but it changes the package. To keep the comparison fair, use the same package for A, B and C, "
     "and treat 'ceramic-free' as a separate variant or sensitivity case."],
    "This is a short magazine-style article; the full study is Moreno et al. 2022 (Section 4). The 17.4 " + M2KW + " value is a validated-model prediction, not a measurement.")

story += paper(
    "3.2 Sung &amp; Mudawar (2008a): Single-phase hybrid micro-channel / micro-jet impingement cooling",
    "M.K. Sung, I. Mudawar, Int. J. Heat Mass Transfer 51 (2008) 4342-4352. DOI: 10.1016/j.ijheatmasstransfer.2008.02.023. "
    "File: refs/Sung-Mudawar_2008_IJHMT_single-phase-hybrid-microchannel-microjet.pdf",
    ["A row of circular micro-jets feeds coolant into each micro-channel, so jet impingement and channel flow are combined.",
     "Working fluid: <b>HFE-7100 (dielectric)</b>. 304.9 W/cm<super>2</super> was removed without phase change despite HFE-7100's poor properties.",
     "Higher jet velocity lets the jets penetrate the channel flow and reach the wall, which lowers wall temperature sharply. The effect is strongest in shallow channels.",
     "The standard k-epsilon model predicted the data well. A <b>superposition correlation</b> (heated surface split into jet-dominated and channel-dominated zones) "
     "fits the data with 6.04% mean absolute error."],
    ["Peer-reviewed proof that the jet + extended-surface hybrid (C) works with a dielectric fluid.",
     "The zone-superposition idea is a practical way to <b>hand-calculate C</b>: use jet-zone h from an impingement correlation and fin or channel h elsewhere, then area-weight them."],
    "HFE-7100 is a fluorinated (PFAS-family) fluid that is now hard to source. Use the physics, not the fluid.")

story += paper(
    "3.3 Sung &amp; Mudawar (2008b): Single- and two-phase low-temperature hybrid module",
    "M.K. Sung, I. Mudawar, Int. J. Heat Mass Transfer 51 (2008) 3882-3895. "
    "File: refs/Sung-Mudawar_2008_IJHMT_low-temp-hybrid-microchannel-microjet-1ph-2ph.pdf",
    ["Same hybrid concept with HFE-7100, in both single-phase and boiling operation.",
     "In boiling, subcooled jet fluid causes repeated bubble growth and collapse along the channel instead of continuous vapour build-up. "
     "This lowers void fraction and improves wall-temperature uniformity. More subcooling or flow delays ONB and raises CHF considerably."],
    ["Optional reference for <b>candidate D</b>: what a two-phase hybrid buys, and the extra control it needs (subcooling, saturation pressure, CHF margin)."],
    "This uses a refrigeration-chilled, low-temperature loop. That is not representative of a 65-70 &deg;C automotive loop.")

story += paper(
    "3.4 Roe et al. (2022): Immersion cooling for lithium-ion batteries, a review (Phase 2)",
    "C. Roe, X. Feng, G. White, et al., J. Power Sources 525 (2022) 231094. DOI: 10.1016/j.jpowsour.2022.231094 (open access). "
    "File: refs/Roe_2022_JPS_immersion-cooling-li-ion-batteries-review.pdf",
    ["Reviews single- and two-phase battery immersion cooling and the fluids used: hydrofluoroethers, mineral oils, synthetic oils, esters and water-glycol. "
     "The review is co-authored by Shell.",
     "Covers heat-transfer gains, flash point, viscosity trade-offs, dielectric breakdown (transformer-oil-like fluids &gt; 35 kV per 2 mm gap), "
     "safety, and research gaps such as lifetime, fluid stability and material compatibility."],
    ["Phase 2 source for battery immersion, and a <b>fluid property and safety table</b> for the fluid-selection step (Phase 1, item 2)."],
    None)

# ---------------- Section 4 ----------------
story.append(P("4. Recommended papers not downloaded (need library access)", H1))
story.append(P("DOIs were checked against publisher or bibliographic records on 2026-11-07. Summaries are from abstracts or records only.", SM))
story.append(table([
    ["Paper", "DOI", "Why read it"],
    ["G. Moreno, S. Narumanchi, J. Tomerlin, J. Major, 'Single-Phase Dielectric Fluid Thermal Management for Power-Dense Automotive Power Electronics', "
     "IEEE Trans. Power Electron. 37(10) 12474-12485, 2022", "10.1109/TPEL.2022.3171744",
     "<b>Top priority.</b> Full design study behind Section 3.1: fin and jet design, CFD and package modelling with dielectric fluids (Alpha 6, AmpCool). "
     "Osman et al. cite ~19 " + M2KW + " from it. Free full text may be on OSTI (osti.gov/biblio/1869695)."],
    ["D.J. Womac, S. Ramadhyani, F.P. Incropera, 'Correlating equations for impingement cooling of small heat sources with single circular liquid jets', "
     "J. Heat Transfer 115 (1993) 106-115", "10.1115/1.2910635",
     "Standard <b>liquid-jet Nu correlation</b> (free-surface and submerged) for chip-sized heaters. Use it to calculate h for B and the jet zone of C. "
     "Check the Pr range in the full text before applying it to an oil."],
    ["A. Kosar, Y. Peles, 'Thermal-hydraulic performance of MEMS-based pin fin heat sink', J. Heat Transfer 128(2) 2006",
     "10.1115/1.2137760 (from an aggregator; confirm on asmedigitalcollection)",
     "Nu and friction-factor data for staggered <b>micro pin-fin banks</b> in cross-flow. A starting correlation set for candidate A."],
    ["S. Jones-Jackson, R. Rodriguez, A. Emadi, 'Jet Impingement Cooling in Power Electronics for Electrified Automotive Transportation: Current Status and Future Trends', "
     "IEEE Trans. Power Electron. 36(9) 10420-10435, 2021", "10.1109/TPEL.2021.3059558",
     "Review (cited by Osman) of automotive jet designs, " + DP + " and reliability issues. Good for the introduction and the reliability section."],
    ["G. Moreno, S. Narumanchi, X. Feng, P. Anschel, S. Myers, P. Keller, 'Electric Drive Vehicle Power Electronics Thermal Management: Current Status, Challenges, and Future Directions', "
     "J. Electron. Packag. 144(1), 2022", "10.1115/1.4049815",
     "Benchmark of commercial EV inverter cooling (Prius, Leaf, i3, Model 3). Use it for the baseline (separate-loop WEG) system in Phase 2."],
    ["K.P. Drummond et al., 'A hierarchical manifold microchannel heat sink array for high-heat-flux two-phase cooling of electronics', IJHMT 117 (2018) 319-330",
     "10.1016/j.ijheatmasstransfer.2017.10.015",
     "Only if D is analysed: two-phase manifold microchannels with HFE-7100, up to 910 W/cm<super>2</super>."],
], [70*mm, 33*mm, 67*mm]))

# ---------------- Section 5 ----------------
story.append(P("5. What this means for our Phase 1 design", H1))
story += bullets([
    "<b>Lead concept C is well supported:</b> manifold-fed jets onto a pin-fin array integrated in the spreader or substrate. "
    "Four independent groups (NREL 2014, Osman 2024, Moreno, Sung &amp; Mudawar) found jets plus an extended surface beat plain jets or channel flow. "
    "Lee &amp; Kim add that, under manifold feeding, pins beat plates at equal pumping power. "
    "The brief still requires A, B and C to be <i>calculated</i> on the same basis. The literature gives the hypothesis; our numbers must confirm it.",
    "<b>Expected ranking to verify:</b> B (plain jets) is weakest per NREL 2014 (~3-5% over channel flow). Between A and C, C should win on peak temperature and uniformity, "
    "while A may win on " + DP + " and simplicity. The weighted table and sensitivity analysis should show this trade-off.",
    "<b>The dielectric penalty is the core engineering question.</b> All three core papers used water or WEG. Dielectric oils have roughly a third of the thermal conductivity "
    "of WEG and are more viscous (typical values; confirm from datasheets in the fluid step), so h falls and " + DP + " rises at the same geometry. "
    "Every correlation must be re-evaluated with the chosen fluid's properties at its stated T and p.",
    "<b>Scale:</b> use sub-mm to mm features like Osman (2.38 mm jets, mm-scale pins) and Moreno (0.2 mm fins, 0.43 mm gaps), not Lee &amp; Kim's 50 &micro;m Si pins. "
    "This matches the brief's warning about pillar geometry.",
    "<b>Package lever:</b> once convection is good, the package dominates (NREL 2014). A dielectric fluid allows the ceramic to be removed (Moreno). "
    "Recommended approach: compare A, B and C on the same package (DBC with fins on the bottom copper), then show ceramic-free as an upgrade for the selected concept.",
    "<b>D (two-phase):</b> recommend a qualitative evaluation and documented exclusion. Driveline oils cannot boil usefully, two-phase dielectrics are costly and PFAS-related "
    "(3M ended PFAS manufacturing, including the Novec and Fluorinert lines, at the end of 2025), and it adds pressure and phase control. "
    "It also conflicts with one shared single-phase fluid for motor and battery in Phase 2.",
])
story.append(P("Benchmarks for sanity checks", H2))
story.append(table([
    ["System", "Fluid / flow", R2 + " (" + M2KW + ")", "Pumping power"],
    ["2014 Honda Accord (via Osman Table 6)", "WEG", "~67", "1.0 W"],
    ["2015 BMW i3 (via Osman Table 6)", "WEG, 10 L/min", "~47", "1.6 W"],
    ["Moreno et al. 2022 dielectric jets (cited in Osman)", "Alpha 6 / AmpCool", "~19 (predicted)", "-"],
    ["Moreno &amp; Narumanchi, ceramic-free, slot jets on Cu fins", "AmpCool 110, 6 L/min, 70 &deg;C", "17.4 (predicted, validated model)", "~80% below i3"],
    ["Osman 2024 SS jets on DBC-embedded pins", "WEG, 10 L/min", "11.8", "0.75 W"],
    ["Osman 2024 DS jets on DBC-embedded pins", "WEG, 10 L/min", "6.87", "0.75 W"],
], [62*mm, 40*mm, 40*mm, 28*mm]))
story.append(Spacer(1, 6))
story.append(P("Useful relations (from the brief): R<sub>th,j-f</sub> = (T<sub>j,max</sub> - T<sub>f,in</sub>) / Q<sub>chip</sub>; "
               "Q = m c<sub>p</sub> (T<sub>out</sub> - T<sub>in</sub>); W<sub>pump</sub> = " + DP + " V / " + ETA + "<sub>pump</sub>; "
               "area-specific " + R2 + " = A<sub>chip</sub> R<sub>th,j-f</sub>; COP = Q / W<sub>pump</sub>.", SM))


def footer(c, d):
    c.saveState()
    c.setFont("Helvetica", 7.5)
    c.setFillColor(colors.grey)
    c.drawString(18*mm, 10*mm, "Thermal System Design term project - literature summary (2026-11-07)")
    c.drawRightString(A4[0]-18*mm, 10*mm, "p. %d" % d.page)
    c.restoreState()


doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=18*mm, rightMargin=18*mm, topMargin=16*mm, bottomMargin=16*mm,
                        title="Literature Summary - Dielectric-fluid cooling of EV power switches", author="thermoproject")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print("wrote", OUT)
