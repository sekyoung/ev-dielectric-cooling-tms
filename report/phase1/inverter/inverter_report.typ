// Inverter part report (user 11-20): why CFD, what was simulated, all CFD results, the three finalists and the decision.
// The CFD set-up, validation detail, governing equations, trial log and the full figure gallery are in the appendix
// appendix_cfd_notes.typ. Build: .venv/bin/python tools/build_notes.py report/phase1/inverter/inverter_report.typ
#set document(title: "Inverter cooling: CFD-based design selection")
#set page(paper: "a4", margin: (x: 1.8cm, y: 2cm), numbering: "1 / 1",
  header: context { if counter(page).get().first() > 1 [#text(size: 7.5pt, fill: gray)[Inverter cooling -- CFD-based design selection (working report)]] })
#set text(size: 10pt, lang: "en")
#set par(justify: true, leading: 0.6em)
#set heading(numbering: "1.1")
#show heading.where(level: 1): set text(size: 14pt)
#show heading.where(level: 2): set text(size: 11.5pt)
#show table: set text(size: 8pt)
#show table.cell: set align(left)
#show table.cell.where(y: 0): set text(weight: "bold")
#set table(inset: (x: 3.5pt, y: 3pt), stroke: 0.3pt + luma(160), fill: (_, y) => if y == 0 { luma(230) })
#show figure.where(kind: table): set block(breakable: true)
#show raw.where(block: false): it => text(font: "DejaVu Sans Mono", size: 0.9em, it.text.clusters().join(sym.zws))
#let note(body) = block(fill: rgb("#fff4d6"), inset: 6pt, radius: 3pt, width: 100%, text(size: 9pt, body))

#align(center)[
  #text(size: 17pt, weight: "bold")[Inverter switch cooling: CFD-based design selection] \
  #text(size: 10pt)[Dielectric coolant AC-110, six SiC dies per module, ceramic-free Cu package (E) -- working report] \
  #text(size: 8.5pt, fill: gray)[`report/phase1/inverter/inverter_report.typ`; appendix: `appendix_cfd_notes.typ` (set-up, validation, equations, trial log, gallery)]
]
#v(0.4em)
#outline(depth: 2, indent: auto)

#note[*Current state (2026-12-04; last change: 12-04 Chair C2 selection rationale & C3 manifold fix, @inv-c2c3-1204):* selected cooler = jet-fed gyroid `jetc` (F-2 lattice, a = 2.5 mm) on the ceramic-free
package E (D59); A + E pins are the fallback. With the datasheet switch losses (10 kHz, @inv-losses-1201; consistent $Q_"inv"$ D107: 0.84 / 1.59 kW) the loop gives
$T_j$ 73 / 100 °C at 100 / 150 kW (10 L/min; the 20 L/min turbo was dropped on 12-03, D99, @inv-noturbo-1203). *`jetc` kept* (user 12-04, D108, @inv-c2c3-1204): at the DOE 10 L/min cap all three finalists (A + E, `par`, `jetc`) keep > 70 K margin to 150 °C in the loop, so the team keeps `jetc` for its higher potential (graded/tunable lattice, AM freedom, lowest core Δp), not for a thermal lead (which exists only above 10 L/min). Open: the inlet/outlet manifold (≤ 3.8 kPa reserve at 10 L/min; 1-D network fixed with Bajura--Jones $1\/2$ factor and 24 mm pitch packaging check 12-04, @inv-c2c3-1204); the AC-110 wall-temperature limit (provisional [S36]
≤ 145–160 °C, D95: reached only at the brief's 65 °C-inlet point, not in the loop). $T_j$ law checked by CFD at the loop points (12-03: 1.7 K optimistic at 100 kW, kept, @inv-tjcheck-1203). Appendix A
summarises the Phase 1 candidates and why this design was chosen. The first,
correlation-based study (`report/phase1/inverter_deprecated/`) and the prototype loop record (`total_design_deprecated`)
are not in the shared set; the results of them used here are restated where needed.]

= Introduction: why the decision moved from the correlation model to CFD

Phase 1 (`report/phase1/inverter_deprecated/`) ranked the candidates with a *correlation model*: textbook or paper
correlations for the coolant side (Zukauskas pin banks, Martin jets, channel Nusselt numbers) feeding a 3-D
finite-difference conduction model of the package. It selected A + E (pin-fin channel on a ceramic-free 3 mm Cu
spreader, 144.8 °C junction temperature) by a weighted matrix whose leading options were separated by a few kelvin
(A + E vs C2 + E: 0.9 K in the first version).

Four checks showed that the correlation layer cannot carry decisions at that resolution:

- *Jets on pins (C1):* our own conjugate CFD gave a base heat-transfer coefficient 1.25–1.35× the correlation value
  (D43); Osman's validated jet-on-pin data are 1.84× our correlation mapping (D38). The candidate ranking flips within
  that factor.
- *Gyroid lattices (F):* no correlation exists for the graded network gyroid in our geometry; Phase 1 used provisional
  estimates.
- *Model-vs-paper checks:* our set-up reproduces each author's own model within 1–2 %, but against measurements the
  agreement depends on geometry and flow regime (appendix R1). A ranking built on mixed sources (correlation for one
  option, CFD for another) inherits these differences.
- *A + E itself (pins, the best-modelled geometry):* the Phase 1 correlation and our conjugate CFD of the same design
  at the same operating point give 144.8 vs 156.9–162.7 °C; the gap is entirely the pin bank's heat-transfer
  coefficient (@ae-gap).

Therefore the final comparison uses *one CFD method for all finalists*: the same conjugate solver, mesh rules,
coolant properties, dies, package and pressure-drop definition. Relative results between designs computed this way are
far more reliable than the absolute values (appendix R1: our absolute Δp is good to about ±30 %).

== The A + E check: correlation and CFD for the same design
<ae-gap>

Design A + E (staggered round Cu pins d 0.75 mm, S#sub[T] 1.75 × S#sub[L] 1.52 mm, 6 mm tall, on a 3 mm ceramic-free
Cu spreader), AC-110 at 65 °C, 3.33 L/min per module, 6 × 113 W, computed both ways (`calc/phase1/inverter/ae_gap_check.py` →
`results/phase1/inverter/ae_gap_check.json`):

#figure(table(columns: 4,
  [Chain], [How h is obtained], [T#sub[j] [°C]], [θ#sub[j] = T#sub[j] − T#sub[in] [K]],
  [Phase 1 model (selection D11)], [Zukauskas staggered-bank correlation + fin efficiency → base h#sub[b] 18,428 W/m² K, applied uniformly under a 3-D FD conduction solve], [144.8], [79.8],
  [Module CFD, standard mesh (`c16`)], [conjugate CFD, pins and Cu resolved], [162.7], [97.7],
  [Module CFD, fine mesh (`c24`)], [same, finer mesh], [156.9], [91.9],
), caption: [The same design, the same operating point: 12–18 K apart (15–22 % of θ#sub[j]).])

Everything except the coolant-side heat transfer is matched between the two chains:
- pin geometry, flow direction (along the 30 mm side over the full 34 mm width) and flow;
- coolant heating at the hottest, downstream die: 5.0 K in both (1.5 lane rises in the model, 254 W / 50.8 W/K in the CFD);
- die + Ag sinter: meshed in the FD, 3.63 K added 1-D in the CFD;
- the 3 mm Cu spreader: the CFD's continuous slab spreads slightly better than the FD's split spreader, which would make
  the CFD cooler, not hotter.

So the whole gap sits in one quantity: *how well the pin bank transfers heat to the coolant (the effective base
heat-transfer coefficient h#sub[b])*. Running the Phase 1 FD chain backwards gives the h#sub[b] that reproduces each CFD
result:

#figure(table(columns: 4,
  [Source], [h#sub[b] [W/m² K]], [vs Phase 1], [θ#sub[j] [K]],
  [Phase 1 correlation (with wall-viscosity correction (Pr/Pr#sub[s])#super[0.25])], [18,428], [—], [79.8],
  [Same correlation, constant properties at the coolant reference temperature (what the CFD assumes)], [17,066], [−7 %], [83.1],
  [Module CFD `c16` (FD-equivalent)], [12,816], [−30 %], [97.7],
  [Module CFD `c24` (FD-equivalent)], [14,238], [−23 %], [91.9],
  [Richardson extrapolation from `c16` / `c24`, order 2 / order 1], [15,380 / 17,080], [−17 % / −7 %], [87.2 / 80.2],
  [Phase 1 unit-cell CHT `A_cht_m0` (real Cu pins, constant properties)], [14,864], [−19 %], [—],
), caption: [Effective base heat-transfer coefficient of the A + E pin bank from each source.])

Breakdown of the 17.9 K on the standard mesh:

+ *Constant viscosity in the CFD: about 3.3 K (−7 % h#sub[b]).* The CFD uses μ(65 °C) everywhere; near the hot base
  the real AC-110 viscosity is 2–3× lower (3.36 mPa s at 65 °C, 1.01 mPa s at 140 °C). The correlation's wall
  correction is only +8 % in h#sub[b] here, because most of the wetted area is pin surface, which runs much cooler than
  the base (fin efficiency 0.60). Checked directly by a run with temperature-dependent viscosity (@cfd-limits, item 1).
  *AC-110 viscosity above 100 °C is extrapolated* (Walther fit through the datasheet's 40 / 100 °C points).
+ *Mesh resolution: about 6 K seen so far, up to about 14 K by extrapolation.* `c16` → `c24` already raises h#sub[b]
  by 11 % (θ#sub[j] −5.8 K); the wall thermal layer is resolved by about one cell on `c16` (first fluid cell 56 K below
  the Cu top). Two meshes cannot fix the order of convergence: extrapolated θ#sub[j] lies between 87 K (order 2) and
  80 K (order 1, which would close the gap to the correlation almost completely); a third mesh level (`c32`, about
  26 M cells) is beyond our machines. Our Osman reproduction showed the same direction (pins 8–11 % lower R″ on
  refining, appendix R4).
+ *Correlation uncertainty: the remainder (0–8 K).* Zukauskas at Re#sub[max] ≈ 90 is at the edge of the staggered-bank
  band (10–100; the next band, from 100, gives about 10 % less), measured on tube banks with Pr ≤ 500, not short
  full-height pins on a heated base in Pr 58 oil; correlations of this type are usually quoted at about ±20 %
  (typical figure, source still to be added).

*Primary factor: the convective h#sub[b] of the pin bank, not spreading, coolant heating or the package.* Within it
the largest single contributor is the CFD mesh resolution at the wall, then the correlation's own uncertainty;
constant viscosity is a smaller part.

Even for the best-understood geometry, correlation and CFD disagree by 7–30 % in h#sub[b] (12–18 K in T#sub[j]), more
than the differences between the leading candidates (A + E vs `jetc` 8–12 K at equal Δp). The CFD's own errors (mesh,
constant properties) act in the same direction for all designs run in one model with the same mesh rules, fluid,
boundary conditions and Δp definition. The selection was also checked on two meshes: the lead of `jetc` over A + E grows
on the finer mesh (appendix R10). *Hence: CFD for the comparison, absolute T#sub[j] read with an uncertainty band*
(@cfd-limits).

= Method in brief

All runs use OpenFOAM v2406 `chtMultiRegionSimpleFoam` (steady conjugate heat transfer: Navier–Stokes and energy in
the coolant, Fourier conduction in the copper; equations in appendix section 3). Two kinds of model were run:

+ *Paper reproductions* (36 families of runs): the published structure (2) in the paper's own conditions, against its
  measurement (1), and our gyroid (3) in the same envelope; corrected gyroid = (3) × (1)/(2) (appendix sections 4–5).
+ *Module models* (`tools/phase1/inverter/cfd_case_module.py`): one inverter module of our design, the same for every finalist:
  30 × 34 mm Cu spreader 3 mm thick (package E), six 5 × 5 mm dies at 113 W each, AC-110 at 65 °C,
  1.67 / 3.33 / 6.67 L/min per module (3.33 = the Phase 1 design flow), half or quarter module by symmetry, laminar
  (jet Re ≈ 440, AC-110 ν = 4.2e-6 m²/s). Reported: hottest point on the Cu under a die (+3.6 K for die and sinter →
  junction), static Δp inlet to outlet, hydraulic power.

Mesh, boundary conditions and numerics per family are tabulated in appendix section 2.

= CFD assumptions and limitations, and why they do not change the decision
<cfd-limits>

The module CFD simplifies the real hardware in the ways listed below. The question for each is not whether the
absolute temperature is exact, but whether the simplification could reverse the finalist ranking or push the
selected design past a limit (T#sub[j] 175 °C, DOE Δp 13.8 kPa, 1 mm passages). An assumption is harmless to the
decision when it (a) acts in the same direction and by about the same amount on every design run in the same model,
or (b) makes the reported result worse than reality (conservative).

#figure(table(columns: 5,
  [\#], [Assumption], [Effect on the result], [Same for all finalists?], [Can it change the decision?],
  [1], [*Constant fluid properties at 65 °C* (viscosity, k, c#sub[p], ρ). Real AC-110 viscosity falls from 3.36 mPa s at 65 °C to about 1.0 mPa s at 140 °C next to the hot wall], [real h higher, real Δp lower → reported T#sub[j] and Δp are conservative. Pin-bank correlation estimate: h#sub[b] +7 %, T#sub[j] about −3 K. Check with temperature-dependent viscosity at 3.33 L/min (appendix R11): `jetc` −5.2 K, Δp −12 %; A + E −1.6 K, Δp −27 %], [yes: both designs use the same fluid and have almost the same wetted-wall temperature under the hottest die (`jetc` 136.8 °C, A + E 140.5 °C)], [no: the equal-Δp lead of `jetc` is 8–12 K, the equal-flow lead 2.7–4.4 K; the check *widens* the equal-flow lead from 2.7 to 6.3 K, with `jetc` still at lower Δp. *AC-110 viscosity above 100 °C is extrapolated* (Walther fit through the datasheet's 40 / 100 °C points; it predicts the datasheet's 0 °C value within 5 %). The 40/100, 0/40 and 0/40/100 fits agree within 3 % at 120--180 °C (1.68 / 1.21 / 0.93 cSt at 120 / 150 / 180 °C), so the extrapolation is well constrained; at 70 °C the fit reads 5--12 % thin against two published values (D95)],
  [2], [*Mesh not fully converged*: the wall thermal layer (about 20–30 µm at Pr ≈ 58) is resolved by about one cell (78 µm `c16`, 52 µm `c24`)], [`c16` → `c24` lowers T#sub[j] by 2–13 % of ΔT; the CFD-equivalent h#sub[b] of A + E is 23–30 % below the pin-bank correlation → absolute T#sub[j] conservative], [yes: every design moves the same way on refinement (appendix R10)], [no: the `jetc` lead _grows_ on the finer mesh (2.7 → 4.4 K at 3.33 L/min, 8 → 10 K at 3 kPa)],
  [3], [*Laminar, steady*], [AC-110 at DOE flows: pin Re#sub[d,max] 42–169, slot jet Re ≈ 440 (at the 65 °C viscosity) → laminar is the right model. One run (A + E, 6.67 L/min, `c24`) shows stalled residuals, probably unsteady pin wakes; its T#sub[max] and Δp are steady (±0.1 K, ±0.01 kPa)], [yes], [no: the design point (3.33 L/min) converges cleanly for both],
  [4], [*Die and Ag sinter not meshed*: +3.63 K added 1-D (die 2.71 + sinter 0.91 K)], [small, uniform offset], [yes (identical stack)], [no],
  [5], [*Uniform heat flux on each die footprint* (113 W per die, no in-die hot spot or switching transients)], [real local peak slightly higher], [yes], [no; a hot-spot margin belongs to the electrical design, not to the coolant-side ranking],
  [6], [*Manifold not modelled*: end faces (A + E) or 1 mm cover slots (`jetc`) with a uniform inlet; Δp = heat-sink core only, plus a 3.8 kPa manifold budget (DOE 13.8 − 10 kPa) for every design], [real Δp higher; slot feeding needs a more complex distribution cover than end feeding], [no: the `jetc` manifold is more complex], [no: `jetc` total 0.86 + 3.8 = 4.7 kPa vs DOE 13.8 kPa; its manifold could take 3× the budget and still pass. Flow maldistribution between slots is not captured (see 7)],
  [7], [*Symmetry*: half module (A + E) or quarter module (`jetc`), i.e. equal flow to every slot and die], [maldistribution would raise the worst die], [partly (end feeding self-distributes, slot feeding depends on the manifold)], [needs a manifold design check before hardware; not a ranking issue at the concept level],
  [8], [*Energy balance +1.4 … +2.0 %* (outlet enthalpy flux above heat input)], [numerical error of the same size in the coolant temperature rise (≈ 0.1 K)], [yes], [no],
  [9], [*Validation scatter* of the set-up against measured papers (appendix R1): h −9 … −19 % (Kemerli gyroid), pins −10 … +2 % (Osman), absolute Δp up to ±30 %], [absolute values uncertain], [the gyroid and pins were each validated against their own measured data], [no: the decision rests on CFD-vs-CFD differences in one model, which these offsets largely cancel],
), caption: [CFD assumptions, their effect, and whether they can change the finalist decision.])

*Not a CFD assumption, but temperature-related:* AC-110's flash point is 193 °C. The hottest copper reaches
149–156 °C at the design point (`c24` / `c16`) and 176 °C at 1.67 L/min. The datasheet gives no maximum film
temperature for long-term ageing, and none is public (web search 12-03, D95); asked of the vendor (`request.md` B13, C1).
Until it answers, a provisional limit is used: *[S36] wall ≤ 145–160 °C* (30–50 K below the flash point, heat-transfer-fluid
practice; not a supplier value). At the brief's 65 °C-inlet design point, 149–156 °C is at or above its lower bound, and
176 °C (1.67 L/min) exceeds it. In the integrated loop of the Phase 2 total design the inverter inlet is 33–47 °C:
$T_j$ ≤ 100 °C with the default models (copper ≈ 96 °C, die and sinter 3.6 K) and ≈ 126 °C with pessimistic models
(copper ≈ 123 °C; the 150 kW inverter evaluated alone, the pessimistic loop has no steady state there, D103, @inv-sync-1203), both inside the limit. No design number or selection changes.

*Reading.* Of the nine simplifications, the two with the largest effect on absolute temperature (constant
viscosity, mesh) are both conservative and act the same way on all designs; on the finer mesh the selected design's
lead increases. The only design-dependent item is the manifold (6, 7), which has a large Δp margin and is a detailed
design task. None of them can reverse the selection of `jetc`; they mean the reported T#sub[j] values are upper
estimates.

= Validation of the CFD set-up

#figure(table(columns: 5,
  [Check (paper)], [Quantity], [Agreement], [Inside the paper's error bound?], [Note],
  [Osman 2024, jet on pins], [R″ at 3 flows], [−9.8 / −3.4 / +2.0 % (standard mesh); −17 / −12.5 / −9.5 % (fine)], [2 of 3 (standard)], [matches Osman's own CFD within 1.8 %],
  [Moreno 2022, slot jet on fins], [R″ at 3 flows], [−13 / −11 / −8.5 % vs test; +0.1–1.0 % vs his model], [1 of 3 (test)], [part had 14.5 instead of 16 fins],
  [Moreno unit cell], [h, Δp], [+0.5 %, −3.6 %], [yes], [],
  [Kemerli 2025, gyroid], [h; Δp], [−9 … −19 %; ×2.4], [borderline; no], [mesh-independent (T9)],
  [You 2024, gyroid], [R#sub[total]], [+9.4 % best (k-ε, fine mesh)], [no], [SST/laminar +25 %],
  [Lee & Kim 2024, manifold pins], [R″#sub[eff]], [+35 / +19 / +1 %], [1 of 3], [],
  [Sung & Mudawar 2008, hybrid jets], [ΔT#sub[th] at 6 points], [−31 … +16 % (k-ε)], [1 of 6], [SST +22 … +61 %],
), caption: [Validation summary (appendix R1 for every number and bound).])

The heat transfer is reproduced within about ±10–20 % at most points and within 1–2 % of the authors' own models; the
pressure drop only within about ±30 %, up to ×3–4 for lattices. *Every design comparison below is therefore relative*:
both designs in one envelope, one model, one mesh rule.

= Results

== Gyroid against each paper's structure (paper envelopes)

#figure(table(columns: 4,
  [Paper envelope], [Structure (2)], [Gyroid (3) vs (2), same model], [Reading],
  [Osman (jet on pins, WEG)], [elliptic pins], [±2 % thermally, 15–31 % lower Δp], [gyroid ≥ pins],
  [Lee & Kim (manifold microchannel, water)], [75 µm pins], [−10 … −22 % at equal flow; equal at equal pumping power], [tie],
  [Moreno (slot jet on fins, AC-100)], [0.425 mm fins], [34–65 % worse; better with 1 mm channels at equal pumping power], [fine fins win],
  [Sung & Mudawar (jets into micro-channels, HFE-7100)], [0.39 mm jets, 1 mm channels], [+34 … +104 % ΔT at equal flow, +89 … +141 % at equal pumping power], [hybrid wins],
  [same, jets enlarged to 1 mm (DOE rule)], [1 mm jets], [≈ equal at equal flow; +40 … +90 % at equal pumping power], [hybrid wins],
), caption: [The gyroid (F-2, a = 2.5 mm) against each paper's own structure; appendix R3–R9, T27.])

The gyroid wins or ties wherever the coolant is fed *into* it from above (Osman's jet, Lee & Kim's manifold) and loses
where it is fed in long parallel flow against a design that puts fresh coolant on the heated floor (Sung) or uses
fins finer than 1 mm (Moreno). Under the DOE 1 mm rule the best competitor is Sung's jets into 1 mm channels.

#grid(columns: 2, gutter: 6pt,
  image("figs/cfd_cases/sungf_q91_re3050_keps_jetrow_xz.png"), image("figs/cfd_cases/G_sung0k_q2320_mid_xz.png"))
#align(center)[#text(size: 8.5pt)[Sung's envelope: hybrid jets (left, k-ε, 91 W/cm²) and the parallel-fed gyroid (right). Top: mesh coloured by
cell size; middle: temperature; bottom: velocity and projected streamlines.]]

== Gyroid optimisation step 1: how to feed the lattice (our module)

Three feeds of the F-2 lattice on the same module: *par* (end inlet, coolant along the 30 mm module, the Phase 1 F-2),
*jet* (1 mm slots in the cover over each die, outlets at the cell ends) and *jetc* (as jet, with the lattice cleared
under the slot down to 1 mm above the base).

#figure(table(columns: 6,
  [Feed], [Flow [L/min]], [T#sub[Cu,max] [°C]], [ΔT [K]], [Δp [kPa]], [P#sub[hyd] [W]],
  [par], [3.33], [147.3], [82.3], [5.65], [0.31],
  [par], [6.67], [139.5], [74.5], [17.45 (> DOE 13.8)], [1.94],
  [jet], [3.33], [154.7], [89.7], [2.19], [0.12],
  [jet], [6.67], [143.4], [78.4], [8.07], [0.90],
  [jetc], [3.33], [156.4], [91.4], [0.91], [0.05],
  [jetc], [6.67], [144.3], [79.3], [3.24], [0.36],
), caption: [Step 1 results (module CFD, AC-110, 6 × 113 W).])

At equal Δp (log–log interpolation along each flow sweep) jetc is 7–8 K below the other two at every level
(1 / 3 / 10 kPa: jetc 90.4 / 80.0 / 70.0 K, par 95.8 / 87.0 / 78.3 K, jet 97.2 / 86.8 / 76.7 K). Clearing the
lattice under the slot lets the jet reach the root region cheaply; the saved pressure buys flow. *Step 1 winner: jetc.*

Caveat (11-25): at equal _flow_ the ranking flips. At 3.33 L/min per module `par` is 9.1 K cooler than `jetc` (82.3 vs
91.4 K), and the 3 kPa basis puts `jetc` at 19 L/min through the inverter, above the DOE 10 L/min cap. Which basis
applies is a system question (@inv-basis).

#grid(columns: 2, gutter: 6pt,
  image("figs/cfd_cases/mod_jetc_q6.67_die_xz.png"), image("figs/cfd_cases/mod_jetc_q6.67_iso.png"))
#align(center)[#text(size: 8.5pt)[Jet-fed gyroid (jetc, 6.67 L/min): cut through the die centre (left) and the lattice surface coloured by wall
temperature (right).]]

== The three finalists in one module model

All three finalists are evaluated in the same module model (`tools/phase1/inverter/cfd_case_module.py`, `calc/phase1/inverter/cfd_module_post.py` → `results/phase1/inverter/cfd_module.json`): 3 mm Cu spreader (package E), six 5 × 5 mm dies at 113 W each, AC-110 at 65 °C, laminar, uniform mesh rule (16 cells per 2.5 mm, background cell 156 µm), identical static pressure-drop definition, 500 iterations, and energy balance closing within +1.4 … +1.9 %. Junction temperature is T#sub[j] = T#sub[Cu,max] + 3.63 K (SiC die 0.18 mm at 300 W/mK: 2.71 K; Ag sinter 50 µm at 247 W/mK: 0.91 K; 1-D).

*Sung-type 3-jet correction (2026-11-21).* The first Sung-type runs (`mod_sung_q*`) fed each channel through the gyroid's single slot (one jet per channel per die) rather than Sung's jet row. All Sung-type results below use the corrected jet-row runs (`mod_sung_q*_jets3`, three 1 × 1 mm jets per channel per die); the single-jet runs (T#sub[j] 197–278 °C; 232.4 °C at 6.21 kPa for 3.33 L/min) are superseded and the verdict is unchanged (+2.5 K at 3.33 L/min).

#figure(table(columns: 5,
  [Finalist (layout)], [Flow [L/min]], [T#sub[j] [°C]], [Δp [kPa]], [P#sub[hyd] [W]],
  [Jet-fed gyroid *jetc* (F-2 lattice, one 1 mm slot per die, cleared under slot)], [1.67 / 3.33 / 6.67], [179.7 / *160.0* / 148.0], [0.27 / *0.91* / 3.24], [0.008 / 0.051 / 0.361],
  [*A + E* (design A pins: d 0.75, S#sub[T] 1.75 × S#sub[L] 1.52 mm, 6 mm, parallel)], [1.67 / 3.33 / 6.67], [180.7 / *162.7* / 154.3], [0.47 / *1.35* / 4.13], [0.013 / 0.075 / 0.459],
  [*Sung-type hybrid* (1 mm channels, 1.83 mm pitch, 4 mm, 3 jets/ch/die)], [1.67 / 3.33 / 6.67], [289.4 / *234.9* / 209.0], [1.74 / *6.55* / 25.6], [0.048 / 0.364 / 2.84],
), caption: [The three finalists in one module model (standard mesh `c16`, AC-110 at 65 °C, 6 × 113 W).])

Rejected layouts in the same module model: gyroid with three jets per die (`mod_jetc_q3.33_jets3`: T#sub[j] 169.0 °C at 0.98 kPa vs 160.0 °C with one slot, because clearing three columns removes a third of the lattice over the die); superseded single-jet Sung-type (`mod_sung_q3.33`: 232.4 °C at 6.21 kPa); parallel and un-cleared jet gyroid feeds (Step 1 above); and open off-die lattice (`mod_jetc_q3.33_phi_off0.8-0.9`: 169.2 °C at 0.62 kPa, bypassed the dies).

#figure(table(columns: 4,
  [Equal Δp], [*jetc* gyroid], [*A + E* pins], [*Sung-type* (jet rows)],
  [1 kPa], [90.4 K], [98.9 K], [248.7 K],
  [3 kPa], [80.0 K], [88.0 K], [196.5 K],
  [10 kPa], [70.0 K\*], [79.6 K\*], [157.7 K],
), caption: [Equal-Δp comparison (ΔT = T#sub[Cu,max] − T#sub[in], log–log along each flow sweep). \*Extrapolated above the `jetc` (3.24 kPa) and `A + E` (4.13 kPa) sweeps; the 3 kPa basis used in the matrix is inside both sweeps.])

=== Junction-to-inlet temperature breakdown (3.33 L/min)

#figure(table(columns: 4,
  [Layer / metric], [*jetc* gyroid], [*A + E* pins], [*Sung-type*],
  [SiC die + Ag sinter (1-D)], [3.6 K], [3.6 K], [3.6 K],
  [Cu 3 mm spreader (CFD)], [19.6 K], [18.6 K], [21.4 K],
  [*Cu top → coolant inlet (CFD)*], [*71.8 K*], [*75.5 K*], [*144.9 K*],
  [Junction − inlet], [95.0 K], [97.7 K], [169.9 K],
  [Hottest junction location], [middle die, under slot], [downstream die (`x = 23.2 mm`, heated coolant)], [outer die (`y′ = 7.56 mm`, middle jet; +0.7 K over middle die)],
), caption: [Chip-to-coolant thermal resistance breakdown at 3.33 L/min per module (`results/phase1/inverter/cfd_module.json`, `*_stack.json`).])

The package layers match within 3 K across all three designs; performance is governed entirely by the convective step from the copper surface into the AC-110 coolant.

#figure(
  grid(columns: 3, gutter: 6pt,
    image("figs/cfd_cases/mod_jetc_q3.33_die_xz.png"),
    image("figs/cfd_cases/mod_pins_q3.33_die_xz.png"),
    image("figs/cfd_cases/mod_sung_q3.33_jets3_die_xz.png"),
  ),
  caption: [Cut planes through the die centre at 3.33 L/min: jet-fed gyroid `jetc` (left), `A + E` pins (middle), and `Sung-type` jet rows (right). Top: mesh; middle: temperature (°C, inlet 65 °C); bottom: in-plane velocity and streamlines.],
)

#figure(image("figs/cfd_cases/mod_jetc_q3.33_stack.png", width: 82%),
  caption: [Chip-to-coolant temperature breakdown for the jet-fed gyroid `jetc` at 3.33 L/min (T#sub[j] 160.0 °C).],
)

#figure(image("figs/cfd_cases/mod_pins_q3.33_stack.png", width: 82%),
  caption: [Chip-to-coolant temperature breakdown for `A + E` pins at 3.33 L/min (T#sub[j] 162.7 °C).],
)

#figure(image("figs/cfd_cases/mod_sung_q3.33_jets3_stack.png", width: 82%),
  caption: [Chip-to-coolant temperature breakdown for the `Sung-type` jet-row hybrid at 3.33 L/min (T#sub[j] 234.9 °C).],
)

=== Why the Sung-type hybrid fails in our module

In Sung's own microscale envelope (`T27`, Table 2), the 1 mm-hole hybrid beat the parallel-fed gyroid (+40 … +90 % lower ΔT at equal pumping power for the hybrid). In our inverter module, the Sung-type is 75 K hotter than the gyroid. Three differences separate the two cases:

+ *Fluid properties (via the reachable jet Reynolds number).* AC-110 at 65 °C (`calc/fluids.py`) has kinematic viscosity `ν = 4.23e-6 m²/s` (8.5× HFE-7100 at 0 °C, `0.50e-6`), thermal conductivity `k = 0.134 W/mK` (1.8× HFE-7100, `0.074`), and `Pr = 57.6` (4.8× HFE-7100, `11.9`). Under laminar impingement scaling (Nu ∝ Re#super[0.5] Pr#super[0.4], i.e., h ∝ (k/d) Re#super[0.5] Pr#super[0.4]), at the same 1 mm hole and `1.04 m/s` jet velocity (`3.33 L/min` spread over three jets per channel per die; fin tops block 41–45 % of the slot), AC-110's higher `k` keeps its single-jet `h` comparable to HFE-7100 (`1.0` vs `0.85` relative, and `3.0` for 50/50 WEG), but shifts the *regime*.

  #figure(table(columns: 6,
    [Fluid], [k [W/mK]], [ν [m²/s]], [Pr], [Jet Re (at 1.04 m/s)], [Relative jet h],
    [AC-110, 65 °C (our coolant)], [0.134], [4.2e-6], [58], [≈ 250], [1.0],
    [HFE-7100, 0 °C (Sung)], [0.074], [0.50e-6], [12], [≈ 2,100], [0.85],
    [WEG 50/50, 65 °C (`calc/fluids.py`)], [0.42], [1.15e-6], [10], [≈ 900], [3.0],
  ), caption: [Laminar impingement scaling across fluids at fixed 1 mm hole diameter and 1.04 m/s velocity.])

  Sung's jets operate in the transitional regime (`Re ≈ 900–3,600`), whereas in AC-110 at DOE flow they drop to `Re ≈ 250–265` (purely laminar). Reaching `Re ≈ 900` in oil requires ~3.7× fewer holes or 3.7× higher velocity (`Δp ∝ U²`). Running one jet per die instead (`Re ≈ 750–800`) leaves T#sub[j] within 3 K because the single jet covers only a fraction of the 5 mm die: in viscous oil at a capped flow rate, the design cannot have both many jets and fast jets.
+ *Layout correction (+2.5 K, not the cause).* Replacing the initial single-jet simplification with Sung's three-jet row changed T#sub[j] by only +2.5 K at 3.33 L/min.
+ *Gyroid feed (worth ~7 K).* In Sung's envelope the gyroid was parallel-fed; in our module `jetc` feeds the gyroid from above through a cleared 1 mm slot, saving pressure and dropping ΔT by 7–8 K at equal Δp.
+ *Flow-length dynamics and scale.* A jet's high heat transfer is confined to ~1–2 jet diameters around stagnation.
  - In Sung's microscale cell, 0.39 mm jets repeat every 1.43 mm along the entire 20 mm channel (`~4 d` per jet).
  - Under the DOE 1 mm rule in our 15 mm half-cell, 1 mm jets sit only over the 5 mm die (`x ≈ 4.8–9.2 mm`). After
    impingement the coolant travels 4–6 mm along closed 1 × 4 mm channels at `~0.4 m/s` (`Re ≈ 150`), and full-height
    fins prevent lateral redistribution into unfed channels: the coolant core stays near 65 °C while the Cu reaches
    200–230 °C.
  - The gyroid's interconnected 3-D pores split and re-merge every half cell (`~1.25 mm`) everywhere in the lattice,
    restarting boundary layers and allowing lateral flow toward hot spots without relying on the jet Reynolds number.
  - Consistent with this, enlarging Sung's jets from 0.39 to 1 mm in Sung's own envelope (`T27`) eliminated the hybrid's
    equal-flow lead, and switching to AC-110 at module scale reversed the ranking.

*Pressure-drop artefact (stated, not corrected).* Of the Sung-type's 6.55 kPa at 3.33 L/min, most comes from the 0.5 mm outlet strips at the cell ends (open only over the channels, `~4.5e-6 m²` per quarter, exiting at 3–4 m/s; Δp barely changed when jet velocity tripled). Wider outlets would lower Δp, but the concept remains thermally infeasible (T#sub[j] > 175 °C at every flow, even 6.67 L/min).

= Decision

== Weighted evaluation matrix

All three finalists are scored on the same module-CFD metrics (`calc/phase1/inverter/cfd_finalists_matrix.py` → `results/phase1/inverter/cfd_finalists.json`) using the Phase 1 linear clipped 1–5 scales (T#sub[j] 125 °C → 5, 175 °C → 1; die spread 0 → 5, 10 K → 1; `Δp` 0 → 5, 10 kPa → 1; boiling safety = 5 for all single-phase candidates) and weights (Phase 1 weights × 0.85 + boiling 0.15). Qualitative scores for clogging, manufacturing, electrical insulation and cost follow the baseline assumptions (`report/phase1/inverter/instruction.md` Q2): `A + E` = `2 / 4 / 3 / 4`, `jetc` gyroid = `2 / 2 / 3 / 2`, `Sung-type` = `3 / 3 / 3 / 3`.

#figure(table(columns: 10,
  [Criterion], [T#sub[j]], [Uniformity], [Δp], [Clogging], [Manufacturing], [Insulation], [Cost], [Boiling], [Sum],
  [Phase 1 weight], [0.25], [0.10], [0.10], [0.15], [0.15], [0.10], [0.15], [—], [1.00],
  [Weight used], [0.2125], [0.085], [0.085], [0.1275], [0.1275], [0.085], [0.1275], [0.15], [1.00],
), caption: [Evaluation criteria and weights (`calc/phase1/inverter/cfd_finalists_matrix.py`).])

#figure(table(columns: 4,
  [Criterion (weight)], [*A + E* (pins)], [*jetc* gyroid], [*Sung-type* (jet rows)],
  [T#sub[j,max] (0.2125)], [156.7 °C → 2.46 → 0.524], [148.7 °C → 3.10 → 0.660], [267.0 °C → 1.00 → 0.213],
  [Die spread (0.085)], [8.2 K → 1.72 → 0.146], [4.7 K → 3.12 → 0.265], [0.6 K → 4.76 → 0.405],
  [Δp (0.085)], [3.0 kPa → 3.80 → 0.323], [3.0 kPa → 3.80 → 0.323], [3.0 kPa → 3.80 → 0.323],
  [Boiling safety (0.15)], [5 → 0.750], [5 → 0.750], [5 → 0.750],
  [Clogging (0.1275)], [2 → 0.255], [2 → 0.255], [3 → 0.383],
  [Manufacturing (0.1275)], [4 → 0.510], [2 → 0.255], [3 → 0.383],
  [Insulation (0.085)], [3 → 0.255], [3 → 0.255], [3 → 0.255],
  [Cost (0.1275)], [4 → 0.510], [2 → 0.255], [3 → 0.383],
  [*Total score*], [*3.27*], [*3.02*], [*3.09 (infeasible: T#sub[j] > 175 °C)*],
), caption: [Worked weighted totals at equal `Δp = 3 kPa` (standard `c16` mesh; `results/phase1/inverter/cfd_finalists.json`).])

#figure(table(columns: 6,
  [Basis], [Finalist], [Total], [Wins, all criteria], [Wins, thermal only (T#sub[j], spread, Δp)], [Wins, feasible finalists only],
  [Equal flow (3.33 L/min)], [*A + E*], [3.19], [53 %], [0 %], [71 %],
  [], [*jetc* gyroid], [2.90], [11 %], [75 %], [29 %],
  [], [Sung-type], [2.97], [36 %], [25 %], [infeasible (T#sub[j] > 175 °C)],
  [Equal Δp (3 kPa)], [*A + E*], [3.27], [42 %], [0 %], [73 %],
  [], [*jetc* gyroid], [3.02], [8 %], [56 %], [27 %],
  [], [Sung-type], [3.09], [50 %], [44 %], [infeasible (T#sub[j] > 175 °C)],
), caption: [Robustness over 5,000 Dirichlet(1) random weight draws (`results/phase1/inverter/cfd_finalists.json`).])

Matrix notes: (i) boiling (5 for all) and insulation (3 for all) add a constant `1.005` to every total and do not separate the candidates; (ii) the T#sub[j] score floors at 1, so a 267 °C design scores identically to a 175 °C one, making the 175 °C gate essential; (iii) the Sung-type's thermal-only Dirichlet wins come only from weight draws dominated by uniformity (its 0.6 K spread belongs to a uniformly overheated module); (iv) die spread compares a half module for `A + E` (coolant warms downstream) against a quarter module for the slot-fed designs (each die receives fresh coolant).

== Comparison basis and the turbo mode (2026-11-25)
<inv-basis>
The ranking depends on which limit sets the operating point (`calc/phase1/inverter/inv_basis_check.py` → `results/phase1/inverter/inv_basis_check.json`;
system side: turbo section of the Phase 2 total design):

#figure(table(columns: 5,
  [Basis (θ#sub[j] at 100 kW, c16)], [`par`], [*`jetc`*], [A + E], [Best],
  [Equal flow 3.33 L/min/module (DOE 10 L/min cap)], [*85.9 K*], [95.0 K], [97.7 K], [`par`],
  [Equal core Δp 3 kPa (matrix basis)], [90.6 K\*], [*83.7 K*], [91.6 K], [`jetc`],
  [Equal core Δp 10 kPa (DOE 13.8 − 3.8 manifold)], [81.9 K], [*73.6 K\**], [83.2 K\*], [`jetc`],
  [Equal pump power 0.3 W/module], [86.1 K\*], [*84.0 K*], [91.2 K], [`jetc`],
), caption: [Feeds under each comparison basis. θ#sub[j] = T#sub[j] − T#sub[in]; \* extrapolated (`par` has no 1.67 L/min and no c24 run).])

- *Flow-capped (DOE 10 L/min):* `par` is best; `jetc`'s Δp saving is worth only ≈ 1.8 W of pump power there.
- *Δp- or power-capped:* `jetc` is best.
- *Why `jetc` stays (user, 11-25):* the system adds a *turbo mode*: 150 kW for longer than the DOE 30 s peak, with only the
  DOE flow cap lifted (20 L/min = 6.67 L/min per module, Δp limit kept). There Δp is the limit. `jetc` (fine mesh) gives
  T#sub[j] 140.1 °C at 150 kW with a 3.06 kPa core (loop rerun 11-29); `par` would need ≈ 17 kPa for the same flow.
- *Why the turbo flow is needed:* the module's thermal time constant is ≈ 2 s, so every 150 kW event (also the 30 s
  peak) is steady for the inverter. At 10 L/min, 150 kW gives 162.0 °C, above the 150 °C target.
- *Requirement on the inverter manifold:* ≤ 10.7 kPa at 20 L/min, so the inverter stays within 13.8 kPa in turbo.


== Final selection: jet-fed gyroid (`jetc`, F-2 + E)

On thermal and hydraulic CFD performance alone, the *jet-fed gyroid (`jetc`)* is unambiguously the best design: it runs 8–10 K cooler than `A + E` at every equal Δp on the standard mesh (10–12 K cooler on the fine `c24` mesh; appendix R10), cuts heat-sink Δp by 32–38 % at 3.33 L/min (`0.91` vs `1.35 kPa` standard; `0.86` vs `1.38 kPa` fine), halves the die-to-die temperature spread (`4.7` vs `8.2–9.4 K`), and wins 100 % of feasible thermal-only weight draws on both meshes.

Under the conservative Phase 1 qualitative scores (`2 / 2` for AM manufacturing and cost vs `4 / 4` for `A + E`), `A + E` leads the full weighted matrix (`3.27` vs `3.02` on `c16`; `3.38` vs `3.19` on `c24`), with the entire margin coming from manufacturing and cost (`0.1275` weight each).

Commercial metal-AM Cu gyroid cold plates are already produced by multiple vendors (manufacturing `3` is defensible), and automotive mass production reduces the unit-cost penalty. On the fine mesh (`c24`), raising manufacturing and cost from `2 / 2` to `3 / 3` flips the full matrix to the gyroid (`3.44` vs `3.38`); at `3 / 2` `A + E` still leads (`3.38` vs `3.32`).

*Selected design for the inverter and integrated Phase 2 system: jet-fed gyroid (`jetc`, F-2 lattice, `a = 2.5 mm`, graded porosity `φ = 0.5 → 0.8`, 1 mm slot per die with cleared impingement channel, on 3 mm ceramic-free Cu package E).*
- It leads every thermal and uniformity metric of the three finalists under the DOE 1 mm rule.
- Switching from the earlier parallel-fed F-2 (`6.40 kPa` core) to `jetc` (`0.86–0.91 kPa` core; `4.7 kPa` total with the 3.8 kPa manifold reserve) cuts the inverter pressure drop in the shared loop by `5.5 kPa`.
- `A + E` (staggered circular pins on 3 mm Cu) stays as the conventional-manufacturing fallback; the Sung-type hybrid is rejected as thermally infeasible (T#sub[j] > 175 °C across all flows and meshes).

== Benchmark against production inverters (2026-11-26)
<inv-benchmark>
The weighted matrix ranks our own candidates under one set of assumptions; production parts are compared here instead of
being added to it. Their clogging, manufacturing and cost are proven in service while ours are estimates, and their data
are for WEG 50/50 at their own die area and flow. The comparison therefore uses two measured quantities only, on the
definition NREL uses for production inverters (Eq. 1 of #cite(<moreno2022jep>) and #cite(<moreno2025>)):

$ R''_(j"-"f) = (A_"die" (T_(j,max) - T_(f,"in"))) / Q_"die" quad ["mm"^2 "K/W"], quad quad "PP" = Delta p dot(V) quad ["W"] $

$R''_(j"-"f)$ normalises by die area, so a 25 mm² SiC die and a large IGBT compare directly; PP is the hydraulic power of
the whole inverter heat exchanger, inlet to outlet (`calc/phase1/inverter/benchmark_inverter.py` → `results/phase1/inverter/benchmark_inverter.json`).

#figure(table(columns: (1.35fr, 0.8fr, 0.75fr, 0.95fr, 1.25fr, 1.05fr, 1.25fr),
  [Design], [Coolant, T#sub[in]], [Flow (whole HX)], [$R''_(j"-"f)$ [mm²K/W]], [PP [W]], [Package], [Source / evidence],
  [*Ours: `jetc` gyroid, F-2 + E* (design point)], [AC-110, 65 °C], [10 L/min (3 × 3.33)], [*19.4*], [*0.78* = 0.14 core + 0.64 manifold budget (Δp 0.86 + 3.8 = 4.66 kPa)], [ceramic-free Cu, no TIM], [our module CFD, fine mesh `c24` (model)],
  [Ours: `A + E` pins (fallback, design point)], [AC-110, 65 °C], [10 L/min (3 × 3.33)], [20.3], [0.86 = 0.23 core + 0.64 manifold budget (Δp 1.38 + 3.8 = 5.18 kPa)], [same], [our module CFD `c24` (model)],
  [2012 Nissan LEAF], [WEG 50/50, 65 °C], [10 L/min], [≈ 124 (package ≈ 103)], [0.9], [cold plate, dielectric pad + 2 TIM], [NREL test + validated CFD; $R''$ read from Fig. 3 of #cite(<moreno2022jep>)],
  [2014 Honda Accord HEV], [WEG 50/50, 65 °C], [10 L/min], [≈ 69 (≈ 48)], [1.0], [Si#sub[3]N#sub[4] substrate on Al finned baseplate], [same #cite(<moreno2022jep>)],
  [2015 BMW i3], [WEG 50/50, 65 °C], [10 L/min], [≈ 49.7 (≈ 30)], [1.6], [Al#sub[2]O#sub[3] DBC on Cu pin-fin baseplate (HybridPACK 2)], [same #cite(<moreno2022jep>); also 17.4 / 0.35 from the text of #cite(<moreno2025>)],
  [Cree 400 A SiC module + Wieland CP3009 cold plate], [WEG 50/50, 65 °C], [10 L/min], [≈ 21.8], [≈ 1.5], [DBC module, grease, cold plate], [NREL; back-calculated from the stated −20 % / −80 % #cite(<moreno2025>) (17.4 / 0.80; PP 0.3 / 0.20)],
  [Infineon HybridPACK Drive SiC FS03MR12A6MA1B], [WEG 50/50, 60 °C], [10 L/min], [not computable: R#sub[thJF] 0.100 K/W per switch typ. (0.108 max), chip area not published], [1.07 (Δp 64 mbar)], [Si#sub[3]N#sub[4] DBC on Ni-Cu pin-fin baseplate], [datasheet rev. 1.00 #cite(<infineon_hpd_sic>)],
  [_NREL AC-110 prototype (research, not production)_#footnote[Microscale: 0.2 mm thick, 4 mm tall Cu fins at 0.43 mm channel spacing under slot jets #cite(<moreno2025>). The 0.43 mm passages are below the DOE 1 mm particle rule #cite(<doe2017>) that our designs keep (`jetc` F-2 gyroid, a = 2.5 mm), so its lower $R''$ is not available to us at that rule.]], [AC-110, 70 °C], [1–4 L/min (test), 6 (model)], [24.4 → 20.5 (test); 17.4 (model, 6 L/min)], [0.004–0.12; ≈ 0.3], [ceramic-free Cu, jets on fins], [Fig. 6 of #cite(<moreno2025>) (read from figure)],
), caption: [Our design points against production inverters and NREL's AC-110 prototype.]) <tab-benchmark>

Ratios `jetc` / theirs at the design point: $R''$ 0.16 (LEAF), 0.28 (Accord), 0.39 (i3), 0.89 (Cree); PP 0.86, 0.78,
0.49, 0.52. `A + E`: $R''$ 0.16, 0.29, 0.41, 0.93; PP 0.96, 0.86, 0.54, 0.58.

*How our pumping power is built up.* PP = Δp · V̇ with V̇ = 10 L/min = 1.67 × 10#super[−4] m³/s for the whole inverter.
Δp has two parts, and both designs get the same manifold:

+ _Heat sink (computed)._ The module CFD covers one module from its inlet to its outlet (slots, lattice or pins, outlet)
  at 3.33 L/min: Δp = 0.86 kPa for `jetc`, 1.38 kPa for `A + E`. The three modules are fed in parallel, so each sees the
  same Δp and the flows add to 10 L/min: PP = 0.86 kPa × 1.67 × 10#super[−4] m³/s = 0.14 W (`A + E` 0.23 W).
+ _Manifold (budget, not computed)._ The inlet header that splits the flow into the three modules, the module ports, the
  outlet header and the fittings are not designed yet (layout figure in the appendix: manifold = concept). Phase 1 split
  the DOE limit of 13.8 kPa (2 psi) #cite(<doe2017>) into 10 kPa for the heat sink and 3.8 kPa for the manifold and ports
  (`calc/phase1/inverter_deprecated/e3_e4_slots.py`, `DP_INV_MAN` in `calc/phase1/total_design_deprecated/phase2_loop.py`). The full 3.8 kPa is charged to both designs:
  3.8 kPa × 1.67 × 10#super[−4] m³/s = 0.64 W.

Totals: `jetc` 4.66 kPa → 0.78 W, `A + E` 5.18 kPa → 0.86 W. NREL's production values are measured inlet to outlet of the
whole heat exchanger, so they include each inverter's real manifold; comparing them with our core-only value (0.14 W) would
flatter us. The full budget is a ceiling, so the real value should be lower once the manifold is designed. The curves in
#ref(<fig-benchmark>) are core only (CFD sweeps); the stars are the design points with the budget added.

#figure(image("../../../figs/phase1/inverter/fig25_inverter_benchmark.png", width: 92%),
  caption: [Area-specific junction-to-fluid resistance vs pumping power per inverter heat exchanger
  (`tools/phase1/inverter/make_benchmark_fig.py`). Ours: `jetc` and `A + E` flow sweeps (5 / 10 / 20 L/min for the inverter, heat-sink
  Δp only); stars = design points at 10 L/min with the 3.8 kPa manifold budget added (blue `jetc`, green `A + E`).
  Production points: NREL measurements in WEG 50/50 at 10 L/min, 65 °C #cite(<moreno2022jep>) #cite(<moreno2025>). Grey:
  NREL's AC-110 ceramic-free prototype #cite(<moreno2025>).],
) <fig-benchmark>

*Reading.*
+ _Against production WEG systems the gain is real but comes from the package, not the coolant._ Our $R''$ is 0.16–0.39 ×
  LEAF / Accord / i3, at equal or lower pumping power. NREL attributes 64–83 % of those inverters' resistance to the package
  (ceramic, TIM, baseplate) #cite(<moreno2022jep>); the i3's convective part alone (≈ 20 mm²K/W) already equals our whole
  chain. Removing the ceramic and TIM (package E) is what closes the gap; AC-110 has ≈ 1/3 of WEG's $h$ at the same jet
  (Sung-type section above), so the fluid itself is a handicap that the package more than offsets.
+ _Against the best current SiC hardware the margin is small._ The Cree module on a Wieland cold plate reaches
  ≈ 21.8 mm²K/W #cite(<moreno2025>); `jetc` is 19.4 (−11 %) and `A + E` 20.3 (−7 %), each at a bit over half the pumping
  power. The difference is inside our CFD uncertainty (`c16` vs `c24` mesh: 21.0 vs 19.4 at 10 L/min, appendix R10), so
  "comparable, at lower pump power" is the defensible claim, not "better".
+ _We sit on NREL's AC-110 prototype curve._ The same fluid and the same ceramic-free idea give 20.5 (test, 4 L/min over
  12 devices) and 17.4 mm²K/W (model, 6 L/min) #cite(<moreno2025>). Ours lies between them on the $R''$–PP plane. This is
  an independent plausibility check of our CFD level (the Phase 1 model chain was already checked against the 17.4 point,
  `figs/phase1/inverter_deprecated/fig15_validation.png`), not a new validation: the geometries differ.
+ _Pumping power is small for everyone_ (≤ 1.6 W against a 100 kW drive). With the full 3.8 kPa manifold budget our points
  move from 0.14 to 0.78 W (`jetc`) and from 0.23 to 0.86 W (`A + E`); both still stay below every production point, so
  this conclusion does not depend on the manifold design. In turbo (20 L/min) a fitting-dominated manifold (Δp ∝ V̇²)
  would reach ≈ 15 kPa, which is why the manifold must stay ≤ 10.7 kPa at 20 L/min (@inv-basis).

*Limits of the comparison.*
- Ours is CFD (laminar, 500 iterations, energy balance within 2 %); the production values are NREL tests + validated CFD
  #cite(<moreno2022jep>); three are read from figures (±2 mm²K/W) or back-calculated from stated percentages.
- PP is per heat exchanger, not per watt of heat: the inverters have different power ratings and device counts (ours
  18 dies, the NREL prototype 12).
- Our $T_(j,max)$ is per die; NREL's is per IGBT with a 3:1 IGBT:diode heat split. T#sub[in] is 65 °C for all except
  Infineon (60 °C) and the NREL prototype (70 °C).
- Infineon cannot be placed on the chart until the chip area per switch is known (8 chips per switch in the 400 A
  version #cite(<eepower_hpd_sic>); area requested, `request.md` B11). At an assumed 200 mm² per switch (one unverified
  figure caption) it would be ≈ 20 mm²K/W.

== Switch losses from the Infineon data and $f_"sw"$ = 10 kHz (D77/D79, 2026-12-01)
<inv-losses-1201>
*Design parameter (user 12-01):* switching frequency 10 kHz (20 kHz as sensitivity). The loop no longer assumes
$eta_"inv"$ = 0.98: `calc/phase2/component_remodel/component_models.py` computes the switch losses from the FS03MR12A6MA1B datasheet
(`refs/datasheets/`) for each of the 6 switches (= 3 of our 18 dies): synchronous-rectified conduction $R_"DS(on)"(T_j, I) hat(I)^2 \/ 4$,
switching $f_"sw" (E_"on" + E_"off")(I)$ fitted to the 150 °C chart and scaled $(V_"dc"\/600)^1.3$, plus $E_"rec"$; modulation
0.9 and $cos phi$ 0.9 assumed. $T_j$ follows our `jetc` CFD point with the project's exponents, solved together with
$R_"DS(on)"(T_j)$. Package and cooler are unchanged.

#figure(
  table(columns: (1fr, 1fr, 1fr, 1fr, 1.2fr),
    [Point (10 kHz)], [Heat [kW] (old 0.98)], [$eta$ [%]], [Per die [W] (basis 113)], [$T_j$ [°C] in the rebuilt loop],
    [55 kW], [0.38 (1.12)], [99.32], [21], [48--50],
    [100 kW], [0.84 (2.04)], [99.16], [47], [73--75],
    [150 kW], [1.59 (3.06)], [98.95], [88], [100],
  ),
  caption: [Inverter heat and junction temperature (`results/phase2/total_design/loop_model.json`). At 20 kHz: 100 kW 1.48 kW, 150 kW 2.84 kW and $T_j$ 186 °C at a 65 °C inlet (> 175 °C), so $f_"sw"$ ≤ 12.1 kHz for the 150 °C design target (17.7 kHz for the 175 °C device max; 21.9 kHz at the 32.7 °C Phase 2 loop inlet; `component_models.json`).],
)

The old 2 % loss and the 150 kW $T_j$ of 154--162 °C were conservative by about a factor of two in heat; with the
datasheet losses the 150 °C target ([O16]) is met with ≈ 50 K margin ($T_j$ at the loop's own inverter inlet, 33--44 °C with the boost-fed battery flow).

== Turbo dropped: what it changes for the inverter (D99, 2026-12-03)
<inv-noturbo-1203>
*Change (user 12-03).* The system no longer has the 20 L/min turbo mode. 150 kW is the p150 peak point at the 10 L/min
DOE flow with the motor-branch boost pump (total design, "150 kW peak"). The inverter itself, its package and its CFD
basis are unchanged.
- *New numbers:* at 150 kW the inverter gets 10 L/min (3.33 L/min per module, the `q3.33` CFD point): $T_j$ 100 °C at 25 and
  40 °C ambient (87 °C at 20 L/min before), ≈ 126 °C with the pessimistic models at an inverter inlet of ≈ 33 °C (inverter
  evaluated alone: since the D103 motor refit the pessimistic loop has no steady state at 150 kW, @inv-sync-1203). The
  150 °C target holds; the 20 L/min manifold requirement (≤ 10.7 kPa) lapses, the 3.8 kPa reserve at 10 L/min stays.
- *Why the 2 s time constant no longer forces 20 L/min:* the 162 °C at 10 L/min of @inv-basis was the prototype loop with
  the 2 % loss basis and a 65 °C-class inlet. With the datasheet losses and the boost-fed loop the inverter inlet is
  33--39 °C, so 10 L/min is enough.
- *What it opens:* in @inv-basis the turbo (Δp-capped at 20 L/min) was the deciding argument for `jetc` (D59). Without it
  the operating point is flow-capped (DOE 10 L/min), where `par` is 9.1 K cooler than `jetc` and A + E leads the full
  weighted matrix (3.27 vs 3.02). `jetc` stays the selection for now: it still wins on equal Δp and equal pump power, it
  needs 32--38 % less pressure at equal flow, and every limit holds.
- *Decision (user 12-03, D101): keep `jetc`.* No change to the cooler, the package or the CFD basis. The record above
  stays as the reason why the flow-capped ranking would favour `par` / A + E.

== Sync with the final report (2026-12-03)
<inv-sync-1203>
No design change; four statements of this file are qualified as in the final report.
- *Selection overrides the weighted matrix (D101).* With the scores of #ref(<inv-app-history>) and the Decision section,
  A + E ranks first (3.19 vs 2.90 at equal flow, 3.27 vs 3.02 at 3 kPa, 3.38 vs 3.19 on `c24`; 73 % of the feasible random
  weight draws at 3 kPa). `jetc` is a team decision against that ranking; "unambiguously the best" holds only for the
  thermal metrics on a static-Δp basis.
- *Static, not total, Δp.* The module Δp is area-mean static pressure, inlet minus outlet patch. The slot-fed `jetc` gets
  its coolant at 1.89 m/s, so a hand estimate of the total drop at 3.33 L/min is ≈ 2.0 kPa (≈ 2.3--3.0 kPa without exit
  recovery and with slot-entry loss) against 1.4 kPa for A + E. On that basis the 3 kPa lead shrinks from 8 / 10 K
  (`c16` / `c24`) to about 1 / 2 K or vanishes. The core-Δp advantage ("32--38 % less") and the lead at equal Δp or pump
  power are therefore *not established on a total-pressure basis*; they need a modelled manifold. The absolute inverter
  Δp limit is not at risk (the slot head fits inside the 3.8 kPa reserve). Estimate stored in `cfd_finalists.json` (`total_dp_estimate`).
- *150 kW pessimistic.* $T_j$ ≈ 126 °C is the inverter alone with pessimistic models; since the D103 motor loss refit the
  whole pessimistic loop has no steady state at 150 kW (motor outlet at 100 °C).
- *Correlation-stage scores.* F-2 + E 3.17 and C1 2.99 are the 11-09 (D30) values; current: F-2 + E 2.98, C1 + E 3.23.

== Manifold network: slot-flow spread and worst-die penalty (D106, 2026-12-03)
<inv-manifold-1203>
*Change (examiner M6).* No design change. Flow uniformity over the 18 slots, not covered by the symmetric module CFD, is
now estimated with a 1-D flow network (`calc/phase2/total_design/inverter_manifold_model.py` →
`inverter_manifold_model.json`; mass conservation asserted in the code). *Assumed* passages, from the concept drawing
(`make_jetc_views_fig.py`): inlet / outlet riser 7 mm bore, 24 mm module pitch, both ports on one end; inlet fingers
4 × 4.5 mm under the two slot columns, three slots in series; outlet fingers 3 × 4.5 mm. Slot law: static core Δp of the
`jetc` `c24` sweep (fit within 1 %) + slot entry 1.5 ρu²/2; junction coefficients 0.5 (dividing), 1.0 (combining); worst-die
$T_j - T_"in" prop q^(-0.33)$ (same sweep). 10 L/min; sizing point 100 kW / 40 °C (inlet 37.6 °C, $T_j$ 73.4 °C with equal
flow) and 150 kW / 40 °C (32.7 °C, 99.7 °C).

#figure(
  table(columns: 6,
    [Passages [mm]], [Slot flow max/min], [CoV], [Manifold Δp [kPa]], [Worst $T_j$, 100 kW [°C]], [150 kW [°C]],
    [concept: riser 7, fingers 4.5 high], [2.18], [23 %], [13.8], [78.3 (+4.9 K)], [108.9 (+9.2 K)],
    [riser 10, fingers 4.5], [1.58], [15 %], [7.3], [76.2 (+2.8)], [104.9 (+5.2)],
    [riser 12, fingers 4.5], [1.49], [14 %], [6.4], [75.8 (+2.5)], [104.2 (+4.6)],
    [riser 16, fingers 4.5], [1.43], [14 %], [5.9], [75.6 (+2.2)], [103.8 (+4.2)],
    [riser 12, fingers 6], [1.31], [8.7 %], [4.8], [74.9 (+1.6)], [102.6 (+2.9)],
    [*riser 16, fingers 8*], [*1.15*], [*4.8 %*], [*3.5*], [74.2 (+0.8)], [101.2 (+1.5)],
    [concept, ports at opposite ends (Z)], [4.33], [47 %], [17.2], [84.9 (+11.6)], [121.4 (+21.7)],
  ),
  caption: [Slot-flow distribution of the assumed manifold. Manifold Δp = port to port minus the static core drop at equal flow (includes the slot entry); loop reserve 3.8 kPa.],
)

- Junction coefficients 0.3/0.8 to 0.7/1.3 and slot entry K 0.2--1.0 on the concept layout: max/min 2.0--2.5.
- *Status:* the concept passages are too small (13.8 kPa against the 3.8 kPa reserve; 14.8 kPa port to port, above the
  13.8 kPa component limit; flow max/min 2.2). The reserve is met in the table only by riser 16 mm with 8 mm fingers.
  $T_j$ stays far below 150 °C in every variant. Discussion: `inverter/manifold_draft.md` (draft, to be cross-checked).
- *Changes elsewhere:* none in the loop (it keeps the 3.8 kPa reserve and equal slot flow).
- *Opens:* envelope check of 16 mm risers / 8 mm fingers at the 24 mm pitch, 3-D CFD of the manifold. *Closes:* the
  "flow uniformity not evaluated" gap, at 1-D level only.

== $T_j$ law checked by CFD at the loop operating point (examiner M8, 2026-12-03)
<inv-tjcheck-1203>
*Change.* No design change. The loop's junction law $T_j = 65 + 87.5 (Q_"die"\/113.4)^0.968 + 1.053 (T_"in" - 65)$
(`component_models.Inverter`, anchored on `mod_jetc_q3.33_c24` at 113 W / 65 °C, constant properties) is used at 41 % of
that heat and a 27 K colder, ≈ 2× more viscous inlet, where its error was unknown. Two `jetc` module runs at the loop points
(default models, 40 °C ambient, `loop_model.json` `best`): 3.33 L/min per module, μ(T) tabulated, ρ, c#sub[p], k at the
inlet temperature; generator options `tin=`, `qdie=` added to `tools/phase1/inverter/cfd_case_module.py` (appendix, R12).

#figure(
  table(columns: 6,
    [Point], [Case], [$T_j$ CFD [°C]], [$T_j$ law [°C]], [CFD − law], [$R_"th,j-f"$ CFD / law [K/W]],
    [100 kW: 47.32 W/die, 37.6 °C], [`mod_jetc_q3.33_c24_qdie47.32_tin37.6_viscvar` (`c24`)], [75.39], [73.71], [+1.68 K (4.6 %)], [0.799 / 0.763],
    [150 kW: 88.81 W/die, 32.7 °C], [`mod_jetc_q3.33_qdie88.81_tin32.7_viscvar` (`c16`)], [107.03], [100.07], [+6.95 K], [0.837 / 0.759],
    [150 kW, `c24`-scaled (×0.918 on ΔT)], [], [101.2], [100.07], [+1.1 K], [0.771 / 0.759],
  ),
  caption: [$T_j = T_"Cu,max" + 3.63 "K" dot Q_"die"\/113 "W"$. Core Δp 0.96 kPa in both runs against 0.86 kPa in the loop model (+0.10 kPa).],
)

- *Result:* the law is optimistic by 1.7 K at the sizing point (direction as expected from the inlet slope > 1) and by
  ≈ 1 K at 150 kW on a like-for-like mesh; small against the 75 / 50 K margins to 150 °C. The law is *kept*. Not applied:
  an inlet slope of 1.0 instead of 1.053 reproduces both CFD points within 0.6 K (75.16 and 101.8 °C).
- *Changes elsewhere:* final report: error-budget row "Junction-temperature law" quantified (`10_error`), one sentence in
  `04_heat_loads`, pointers in `03a_inverter`, `F_component_models`, `15_conclusion`; set-up and results in appendix D
  (`app:inv-loopcheck`). Loop numbers unchanged.
- *Closes:* "error of the $T_j$ law not quantified". *Opens:* nothing new; the general CFD bias (8–17 % optimistic $R''$
  against measured pin/fin references) still applies on top.

== Review updates: DOE 10 L/min selection rationale (Chair C2) and manifold fix (Chair C3) (D107/D108, 2026-12-04)
<inv-c2c3-1204>
*1. User decision on `jetc` at the DOE 10 L/min cap (Chair C2, D108).* The equal-Δp (3 / 10 kPa) and equal-hydraulic-power
(0.3 W) rows of `results/phase1/inverter/inv_basis_check.json` where `jetc` shows a 7--10 K thermal lead require
*19.2 / 37.0 / 18.8 L/min* (`c16`; 19.8 / 38.2 / 19.1 L/min on `c24`), exceeding the DOE 10 L/min cap by 1.9--3.8 ×. At the
compliant DOE flow cap (3.33 L/min per module = 10 L/min total), all three finalists keep a large margin to the 150 °C
junction target in the Phase 2 loop, so the choice matters little thermally; *the team keeps `jetc` for its higher potential
(graded/tunable lattice, additive-manufacturing freedom, lowest core pressure drop), not for a thermal lead*, which exists
only above 10 L/min.

#figure(
  table(columns: 6,
    [Finalist (3.33 L/min/mod)], [Mesh], [$T_j$ CFD ref (65 °C, 113 W) [°C]], [Core Δp [kPa]], [Loop 100 kW / 40 °C $T_j$ (margin to 150 °C)], [Matrix score (3.33 L/min)],
    [*A + E* (pins)], [`c16` / `c24`], [162.7 / 156.9], [1.35 / 1.38], [78.0 / 75.3 °C (*72.0 / 74.7 K*)], [*3.19* (3.38 `c24` @ 3 kPa)],
    [`par` (parallel gyroid)], [`c16`], [150.9], [5.65], [72.7 °C (*77.3 K*)], [— (not in finalist matrix)],
    [*`jetc`* (jet-fed gyroid)], [`c16` / `c24`], [160.0 / 152.5], [*0.91 / 0.86*], [76.7 / 73.4 °C (*73.3 / 76.6 K*)], [2.90 (3.19 `c24` @ 3 kPa)],
  ),
  caption: [DOE-compliant 10 L/min comparison of the three finalists (`results/phase1/inverter/inv_basis_check.json`, `cfd_module.json`, `cfd_finalists.json`). At 150 kW / 40 °C (32.7 °C inlet) the margins to 150 °C remain 40.7--46.3 K (A + E), 51.8 K (`par`) and 43.3--50.3 K (`jetc`).],
) <tab-inv-c2>

*2. Manifold network Bajura--Jones fix and packaging check (Chair C3, D107).* `calc/phase2/total_design/inverter_manifold_model.py`
was corrected to include the $1\/2$ dynamic-head factor in every dividing and combining junction,
$Delta p_j = k thin (rho\/2) (V_1^2 - V_2^2)$, matching Bajura & Jones (1976) and the battery manifold (`batt_manifold.py`,
nominal $k_s = 1.0$, $k_c = 2.0$; the pre-12-04 script omitted $1\/2$ with $k_s = 0.5, k_c = 1.0$, which matched the baseline
numerically but made its $k_s = 0.7$ sensitivity impose an unphysical 140 % Bernoulli recovery).
- *Baseline and physical coefficient sweep* (concept 7 mm riser / 4.5 mm fingers, 100 kW / 40 °C, $T_"in"$ 37.6 °C, $T_j$ 73.4 °C):
  nominal ($k_s$ 1.0, $k_c$ 2.0): max/min 2.18, manifold Δp 13.8 kPa, worst $T_j$ +4.9 K (+9.2 K at 150 kW); low-loss
  ($k_s$ 0.5, $k_c$ 1.0): *1.59*, *10.5 kPa*, +2.7 K (+5.2 K); partial recovery ($k_s$ 0.8, $k_c$ 2.0): 2.26, 15.1 kPa, +5.2 K;
  high combining loss ($k_s$ 1.0, $k_c$ 2.6, capped at 100 % Bernoulli recovery): *2.71*, *17.8 kPa*, +6.6 K (+12.2 K).
- *24 mm pitch packaging check* (assumptions: 1.5 mm manifold floor, 8.6 mm module stack above fingers, 2.0 mm riser wall,
  2.5 mm/side O-ring gland if bolted stack; risers run vertically through the 36 mm wide front/back flanges, concept y-flange 9 mm):
  - *12 mm riser / 6 mm fingers* (max/min 1.31, manifold Δp 4.83 kPa, total 5.89 kPa < 13.8 kPa DOE cap, worst $T_j$ +1.6 / +2.9 K):
    vertical stack 16.1 mm → *7.9 mm* die/busbar clearance on 24 mm pitch (baseline 9.4 mm); riser boss OD 16 mm brazed /
    21 mm O-ring (fits 36 mm width and 24 mm pitch; extends y-flange +7 / +12 mm).
  - *16 mm riser / 8 mm fingers* (max/min 1.15, manifold Δp 3.45 kPa ≤ 3.8 kPa reserve, total 4.51 kPa, +0.8 / +1.5 K):
    vertical stack 18.1 mm → *5.9 mm* die/busbar clearance; riser boss OD 20 mm brazed / *25 mm* O-ring (fits 36 mm width as a
    vertical through-riser with +11 / +16 mm y-flange overhang, but *does not fit side-by-side with O-ring seals on a 24 mm pitch*).
- *Status:* the `(draft, to be cross-checked)` label is closed at the 1-D level; `12 / 6 mm` is the tighter packaging choice
  (5.9 kPa total ≪ 13.8 kPa cap) while `16 / 8 mm` meets the 3.8 kPa reserve only with brazed/printed risers or enlarged
  y-flanges. 3-D manifold CFD remains an open item.

== Review 1220: DOE-compliant comparison bases and the unscored criteria (B1--B3, 2026-12-20)
<inv-review-1220>
*Why.* Review 1220 (`report/team_brief/1220_agent_brief/out/summary.md`, B1--B3) found that the common-Δp and
equal-power bases of `tab:inv-common` were evaluated only at levels above the DOE 10 L/min cap, that the weighted matrix
leaves out three brief criteria and `par`, and that no computed `jetc` variant supports "development potential".
No design change: `jetc` stays selected, A + E the fallback.

*1. DOE-compliant common bases* (`calc/phase1/inverter/inv_basis_check.py`, new keys `eqdp_jetc_cap`, `eqPhyd_jetc_cap`
in `results/phase1/inverter/inv_basis_check.json`). Levels = `jetc`'s own values at the cap, same mesh, so every design
stays at or below 10 L/min. $theta_j = T_j - 65$ °C [K] (total inverter flow, L/min; \* extrapolated):

#figure(
  table(columns: 4,
    [Basis], [`par` (`c16`)], [`jetc`], [A + E],
    [core Δp 0.91 kPa (`c16`)], [100.2\* (3.2)], [95.0 (10.0)], [104.1 (7.7)],
    [core Δp 0.86 kPa (`c24`)], [--], [87.5 (10.0)], [101.2 (7.3)],
    [W#sub[hyd] 0.051 W/module (`c16`)], [94.5\* (5.0)], [95.0 (10.0)], [101.5 (8.5)],
    [W#sub[hyd] 0.048 W/module (`c24`)], [--], [87.5 (10.0)], [97.4 (8.3)],
  ),
  caption: [`jetc` leads A + E by 9.1 / 13.7 K (common Δp, `c16` / `c24`) and 6.5 / 9.9 K (equal power), all values
  interpolated. `par` is extrapolated below its sweep. At 3 kPa `jetc` would need 6.39 L/min per module, 3.55 m/s through
  its 30 mm² of slots, above the 2 m/s Phase 1 jet limit.],
) <tab-inv-1220-bases>

*2. Matrix at the DOE cap with `par` and pumping power* (`calc/phase1/inverter/inv_matrix_extended.py` →
`results/phase1/inverter/inv_matrix_extended.json`; rules and weights as `cfd_finalists_matrix.py`; `par` takes `jetc`'s
judgement scores 2/2/3/2, same printed lattice). 8 criteria: A + E 3.19, `jetc` 2.90, `par` 2.77; Dirichlet wins among the
three 70 / 29 / 2 %. With hydraulic pumping power as a 9th criterion (0 W → 5, the 0.25 W/module correlation-stage ceiling
→ 1, weight 0.085 like Δp, all rescaled): 3.23 / 3.00 / 2.63, wins 66 / 34 / 0 %. The order does not change.
$R_(t h,j-f)$ is not scored separately: at the common 65 °C inlet and 113 W per die it is $(T_(j,max) - 65)/113$, a linear
map of $T_(j,max)$ (A + E 0.864, `jetc` 0.840, `par` 0.760 K/W). Flow uniformity is not scored: the CFD imposes equal slot
flow and a manifold estimate exists for `jetc` only.

*3. Development potential.* Both computed `jetc` variants are worse than the baseline (three slots per die 169.0 °C vs
160.0 °C; open lattice 165.6 °C copper maximum vs 156.4 °C). Reason (ii) of the selection is therefore an untested
expectation, now stated so in App. C and §3.1.
- *Closes:* review 1220 B1--B3. *Opens:* nothing new (a computed `jetc` variant that improves on the baseline stays an open
  development item).

#pagebreak()
#counter(heading).update(0)
#set heading(numbering: "A.1")
= Appendix: Phase 1 candidates and why the gyroid (TPMS) was chosen
<inv-app-history>
This appendix restates the part of the decision that lives only in the first, correlation-based study
(`report/phase1/inverter_deprecated/`, not in the shared set). The CFD comparison and the final decision are in the
main text (Results, Decision); here they are only summarised. A *gyroid* is a triply periodic minimal surface (TPMS): a
lattice of two interwoven channel networks, here printed in copper.

== The candidates
All candidates use the dielectric coolant AC-110, six 5 × 5 mm SiC dies per module at 113 W each, and the DOE limits
(13.8 kPa, 10 L/min, passages ≥ 1 mm).

#figure(table(columns: (0.45fr, 1.6fr, 2.3fr),
  [Label], [Concept], [Outcome],
  [*E*], [Ceramic-free copper package (no Si#sub[3]N#sub[4] substrate, no thermal paste)], [*Adopted under every cooler*: −10 to −11 K for all candidates (D20).],
  [*A*], [Pin-fin channel: staggered Cu pins, d 0.75 mm, 6 mm tall, gaps ≥ 1 mm], [Phase 1 winner as A + E (correlation model, D30); CFD finalist; *kept as the conventional-manufacturing fallback*.],
  [B], [Jet impingement on a flat plate], [Rejected: T#sub[j] 231 °C even on package E (> 175 °C).],
  [C1, C2], [Jets on pins; slot manifold over pins], [C1 171 °C, C2 165 °C on package E (correlation). The correlation under-predicts jets on pins by 1.25–1.84 × (own CFD, Osman's data; D38, D43), so the idea was carried on as "jets feeding a lattice" (`jetc`).],
  [D, E2–E7], [Two-phase boiling (separate fluid, R-1336mzz(Z)); hybrid jets + subcooled boiling], [D was gated in the Phase 1 matrix (D30). The best two-phase option, E7, reached T#sub[j] 119 °C (correlation), but it needs its own fluid loop with pressure and temperature control, against the brief's one shared dielectric loop. *Dropped* (D44).],
  [*F*], [Gyroid lattice: F-1 as published (Kemerli 2025, cell 1.6 mm, passages 0.65 mm); F-2 scaled to a = 2.5 mm (passages 1.02 mm)], [F-1 breaks the 1 mm rule. *F-2 selected*, fed by jets (`jetc`, D59).],
  [Sung-type], [Jets into 1 mm channels (single phase)], [CFD finalist; rejected: T#sub[j] > 175 °C at every flow.],
), caption: [Candidates and their outcome (decisions in `steps.md`).]) <tab-inv-app-cand>

== From the correlation ranking to the gyroid
+ *Correlation stage (D30).* Textbook correlations for the coolant side on a 3-D conduction model of the package gave
  A + E 3.48, F-2 + E 3.17 (estimate, no correlation exists for the gyroid), E7 3.04 and C1 2.99 in the weighted matrix
  of 11-09 (D30); B, F-1 and D failed a gate. A + E was selected. These F-2 and C1 totals are superseded: the current
  matrix (D31 onward, with F-2 and C1 from CFD, `final_matrix.json`) gives A + E 3.48, C1 + E 3.23, E7 3.04, M2-Z 3.00,
  F-2 + E 2.98.
+ *Gyroid enters (D22, D44).* Kemerli's measured AC-110 gyroid converted to our geometry gave ≈ 1.9 × the pin bank's
  heat-transfer coefficient. Scaled to meet the 1 mm rule (F-2), it became the Phase 2 prototype inverter, and the
  two-phase options were dropped because they need a second fluid loop.
+ *CFD replaces the correlations.* The same A + E design gave T#sub[j] 144.8 °C by correlation and 156.9–162.7 °C by our
  conjugate CFD: 12–18 K apart, more than the few kelvin between the leading candidates (Introduction). From then on all
  finalists were compared in one CFD model.
+ *Feed and finalists (Results).* Feeding the lattice through a 1 mm slot over each die with the lattice cleared under
  the slot (`jetc`) is 7–8 K cooler than end feed at equal Δp. Among the finalists, `jetc` leads A + E by 8–12 K at equal
  Δp, at 32–38 % less pressure at equal flow; the Sung-type jets exceed 175 °C.
+ *Decision (D59).* A + E still leads the full weighted matrix (3.27 vs 3.02) on the manufacturing and cost scores of
  metal printing alone. The deciding argument is the turbo mode: with the flow cap lifted and the pressure limit kept,
  pressure is the limit, and there `jetc` is best (Comparison basis and the turbo mode). Against production inverters it
  reaches 19.4 mm²K/W, comparable to the best current SiC module on a commercial cold plate (≈ 21.8) at about half the
  pumping power (Benchmark).

#set heading(numbering: none)
#bibliography("inverter_refs.yml", style: "ieee", title: [References])
