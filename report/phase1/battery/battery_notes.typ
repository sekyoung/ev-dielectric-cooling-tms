// Battery working notes -- the single working file of report/phase1/battery/ (user rule 11-20: one Typst file per part folder).
// Build: .venv/bin/python tools/build_notes.py report/phase1/battery/battery_notes.typ  (-> battery_notes.pdf)
#set document(title: "Battery working notes")
#set page(paper: "a4", margin: (x: 1.6cm, y: 1.8cm), numbering: "1 / 1", header: context {
  if counter(page).get().first() > 1 [#text(size: 7.5pt, fill: gray)[Battery working notes -- battery_notes]]
})
#set text(size: 10.5pt, lang: "en")
#set par(justify: true, leading: 0.68em, spacing: 1.0em)
#set list(spacing: 0.75em)
#show figure: set block(spacing: 1.3em)
#show figure.caption: set text(size: 9pt)
#set heading(numbering: "1.1")
#show heading.where(level: 1, outlined: true): it => {
  pagebreak(weak: true)
  set text(size: 15pt)
  it
  v(0.3em)
}
#show heading.where(level: 2): set text(size: 12pt)
#show heading.where(level: 3): set text(size: 10.5pt)
#show heading.where(level: 4): it => block(above: 1.1em, below: 0.5em, text(
  size: 10.5pt,
  weight: "bold",
  fill: rgb("#1a3a5a"),
  it.body,
))
#show table: set text(size: 8.5pt)
#show table.cell: set align(left)
#show figure.where(kind: table): set block(breakable: true)
#show table.cell.where(y: 0): set text(weight: "bold")
#show table: set par(justify: false, leading: 0.4em)
#set table(inset: (x: 4pt, y: 3.5pt), stroke: 0.3pt + luma(160), fill: (_, y) => if y == 0 { luma(230) })
#show raw.where(block: false): it => text(font: "DejaVu Sans Mono", size: 0.92em, it.text.clusters().join(sym.zws))
#show link: set text(fill: rgb("#1a4f8a"))
#let note(body) = block(fill: luma(245), inset: 6pt, radius: 2pt, width: 100%, body)
#align(center)[#text(size: 17pt, weight: "bold")[Battery: immersion cooling in AC-110 -- working notes] \
  #text(
    size: 9pt,
    fill: gray,
  )[`report/phase1/battery/battery_notes.typ`, built with `tools/build_notes.py`. Last change 2026-12-19 (D119: 150 kW pack heat 8.11 → 10.52 kW, stored CFD scaled ×1.30, @battery-p150). Previous: 2026-12-04 (benchmark 55 kW row at the current 1.42 kW heat, D109, @battery-benchmark; 150 kW drive CFD and figure, @battery-p150; 4.8 C CFD rerun with 20 outer correctors, @battery-fc-oc20). Previous: 2026-12-03 (sync with the final report: fast-charge flow fraction 0.955 is the Monte Carlo median, p5 0.940; Pareto front is 2-objective; on-board chiller bypass superseded by fast charge at the charger only, D100; fast-charge heat basis).]]
#v(0.5em)
#outline(depth: 2, indent: auto)

= Where the battery stands
<battery-status>
#note[*Current state (2026-12-02):* BYD Short Blade 2.0 `200S1P`, immersion in 4 × 51 plain 2 mm gaps (D58). In the Phase 2
loop the cell model (Batemo data) gives *1.42 / 4.05 kW* at 55 / 100 kW and *33--37 kW* at the 4.8 C fast charge (the
prototype basis gave 71 kW; charge-direction data still needed, B21); battery $Delta p$ 0.77 kPa at 18 L/min (details in
`report/phase2/total_design/total_design_notes.typ`). Loop figures in this file are the prototype state.

*Update 2026-12-03 (sync with the final report):*
- *Flow fraction.* The `FF = 0.955` of the 4.8 C CFD and 2-D FD is the Monte Carlo *median* (p50) of the weakest gap at `±0.03 mm`; the p5 is *0.940* (#ref(<tab-sb2-mc>)). Earlier "p5" / "worst-gap" wording was wrong; no result changes.
- *Pareto front.* `batt_manifold_sb2.py` builds it from two objectives only (header volume, $Delta p_120$); flow uniformity enters through the feasibility limits.
- *Fast charge only at the charger (D100).* The on-board `80--120 L/min` direct chiller--battery bypass named below is superseded: the charger pumps, cools and checks the vehicle's AC-110 through two DN32 couplings. Below, "chiller bypass" with `20 °C` inlet reads as "`20 °C` supply from the charger" (an assumed charger capability).
- *Heat basis.* The CFD and FD use `71.3 kW` (`1.25 ×` DCIR); the Phase 2 cell model gives `33.3 kW` (`33.3--37.4 kW`, no charge-direction data), so these core temperatures are likely high.
- *`54.0 °C` core* (updated 12-04) assumes `20 °C` supply from the charger *and* cells pre-chilled to `20 °C`; from `30 °C` post-drive cells the `600 s` peak is about `55.5 °C` (final report estimate).

References in this file to `total_design_deprecated`, `inverter_deprecated` or `phase2_loop.py` point to the prototype records, which are not in the shared set; tables and figures marked *prototype* keep their dated values for traceability.]

This file is the battery part of the report ("part" folder; the assembly is `report/final_report/`). It presents the
selected *BYD Short Blade 2.0 (`200S1P`)* fast-charge battery design (this section and #ref(<battery-new-sb2>)),
benchmarking against an industry-typical cold plate (#ref(<battery-benchmark>)), and the literature review and design
comparison (#ref(<battery-lit>), #ref(<battery-compare>)). The earlier *Samsung SDI 94 Ah (`177S1P`)* baseline is
deprecated (it fails the DOE 2024 peak and the USABC 4.8 C charge); the results of it that still apply (gap width and
shape, immersion vs cold plate, manifold requirements) are summarised in the appendix (#ref(<battery-phase2>)). Numbers come from `calc/phase1/battery/fastcharge_cells.py`,
`calc/phase1/battery/batt_manifold_sb2.py`, `calc/phase1/battery/cfd_batt_sb2_post.py`, `calc/phase1/battery/benchmark_battery.py`, `calc/phase1/total_design_deprecated/phase2_loop.py`, and
`calc/phase1/total_design_deprecated/review_checks.py`.

#figure(
  table(
    columns: (0.95fr, 2fr, 0.95fr),
    [Quantity], [Value], [Source / note],
    [Pack],
    [200S1P BYD Short Blade 2.0 prismatic (`429 × 126 × 20 mm`), 650 V nominal (730 V max), 89.70 kWh, 496.0 kg of cells (conservative LFP-base `3.25 V` tier)],
    [D58; Batemo #cite(<batemo_blade2>); #ref(<battery-cell>), #ref(<battery-new-sb2>)],

    [Cooling concept],
    [forced immersion in AmpCool AC-110 through 204 parallel 2 mm plain gaps (`4 rows × 51 gaps`, 50 cells/row), upward flow along the 126 mm cell height],
    [D47--D48, D58],

    [Coolant inlet & flow],
    [30 °C target, 10 L/min shared drive loop (DOE limit); 4.8 C fast charge at the charger only (D100): 80--120 L/min (20--30 °C) pumped and cooled off board],
    [[S10], DOE #cite(<doe2017>), D58],

    [Gap flow],
    [drive (`10 L/min`): 0.95 mm/s, $"Re" = 0.36$; fast charge (`120 L/min`, `FF = 0.955`): 11.4 mm/s (`FF = 1`), $"Re" = 4.16$ (laminar)],
    [`batt_manifold_sb2.json`, #ref(<tab-sb2-op>)],

    [Heat to coolant],
    [1.21 kW at 55 kW cont. drive; 4.00 kW (100 kW, 30 s) and 9.01 kW (150 kW, 30 s, DOE 2024); 71.30 kW at 4.8 C fast charge (all at `1.25×` DCIR, D65; 10 min)],
    [$I^2 R$ heat, #ref(<battery-cell>), `phase2_loop.py`],

    [Coolant rise across the pack],
    [3.29 K (55 kW drive, 10 L/min); 16.88 K at $t = 600$ s (4.8 C fast charge, 120 L/min, CHT CFD)],
    [$Q\/(dot(m) c_p)$; `cfd_batt_sb2.json`],

    [Wall-to-coolant difference],
    [0.16 K (55 kW, $h = 280.7$ W/m²K); ~11.4 K (4.8 C 2-D FD, $h = 290.4$ W/m²K)],
    [laminar $"Nu" approx 8.235$, #ref(<tab-sb2-op>)],

    [Hottest cell face / core (drive, 55 kW)],
    [at 1.42 kW (D109): face 5.4 K above inlet (`≈ 35.4 °C`), core 5.7 K (`≈ 35.7 °C`), nominal worst gap $f = 0.9351$, MC p50 $f = 0.920$ (`±0.03 mm`); earlier 969 W basis: 3.67 / 3.87 K],
    [`batt_manifold_sb2.json`, #ref(<tab-batt-benchmark>)],

    [Hottest cell core (4.8 C fast charge, $t = 600$ s)],
    [63.94 °C (`+33.94 K` above 30 °C inlet, `< 65 °C` USABC 2025; 82.5 % / 58.86 kW captured) vs 88.08 °C bottom cold plate; 54.0 °C (CFD) with 20 °C charger supply and 20 °C initial cells],
    [3-D transient CHT CFD (`FF = 0.955`), #ref(<tab-sb2-cfd>)],

    [Battery pressure drop & pump power],
    [drive (`10 L/min`): 268.6 Pa (gaps 3.06 Pa; 0.045 W hydr., 0.09 W at $eta = 0.5$); fast charge (`120 L/min`): 24.74 kPa (gaps 35.0 Pa; 49.5 W hydr., 98.9 W at $eta = 0.5$); `80 L/min`: 11.19 kPa (29.8 W)],
    [manifold `4 × 51 Z/U`, #ref(<tab-sb2-pareto>)],

    [Manifold & header inventory],
    [`4 × 51 Z/U`, $a = 20$ mm row / $A = 35$ mm main headers (`8.06 L` / `6.54 kg` AC-110), `1.5 × 1.5 mm` slots (`100 %` MC yield at `±0.05 mm`), `1.12 × 1.82 m` (`2.04 m²`) footprint],
    [#ref(<battery-new-sb2>), #ref(<tab-sb2-mc>)],

    [Fins / surface features],
    [plain 2 mm gap kept (no fins or ripples; confirmed by `g = 1.0/1.5/2.0 mm` fast-charge sweep and deprecated SDI gap CFD)],
    [D47--D48, #ref(<tab-sb2-2dfd>), #ref(<battery-sameop>)],
  ),
  caption: [Current battery design point: BYD Short Blade 2.0 (`200S1P`) with dual-mode `4 × 51 Z/U` immersion manifold (D58, updated 2026-11-29).],
) <tab-batt-status>

== Cell, pack and heat generation
<battery-cell>
The selected pack uses *200 BYD Short Blade 2.0* prismatic cells in series (`200S1P`) to match the 650 V class inverter
while meeting both the DOE 2024 `150 kW` peak (`153.1 kW` battery output at 98 % inverter efficiency) and the USABC 2025
`4.8 C` fast-charge target (80 % usable energy in 10 min) #cite(<doe2024>) #cite(<usabc2025>). Its maximum charge
voltage (`730 V`) stays well inside the DOE `775 V` operating limit #cite(<doe2017>).

Two public datasets exist for
Blade 2.0 (`200S1P` LFP-base `3.25 V` vs `171S1P` LMFP `3.80 V`); all thermal and manifold sizing adopts the
conservative higher-heat `200S1P` tier (decision D58; full candidate screening in #ref(<battery-new-sb2>)). The
deprecated Samsung SDI 94 Ah (`177S1P`) cell data are in the git-tagged record (#ref(<battery-phase2>)).

#figure(
  table(
    columns: (1.1fr, 1.6fr),
    [Item], [BYD Short Blade 2.0 cell and project pack (`200S1P`)],
    [Cell type and chemistry], [prismatic Short Blade Li-ion; conservative LFP-base tier (`3.25 V` nom; LMFP `3.80 V` sensitivity)],
    [Cell capacity, nominal voltage], [138 Ah, 3.25 V (Batemo lab measurement: 140.88 Ah, 3.24 V #cite(<batemo_blade2>))],
    [Cell maximum voltage, discharge cut-off], [3.65 V, 2.50 V],
    [Cell body size, mass], [429 × 126 × 20 mm, 2.48 kg (`180.8 Wh/kg`, `414.9 Wh/L`)],
    [Cell thermal properties], [$c_p = 1420$ J/(kg·K), $k_parallel = 21.0$ W/(m·K), $k_perp = 1.15$ W/(m·K), BOL DCIR $0.65$ m$Omega$, TR onset 270 °C],
    [Pack], [200S1P (`4 rows × 50 cells`): 200 cells, 138 Ah, 89.70 kWh, 496.0 kg of cells, $C_"pack" = 704.3$ kJ/K],
    [Pack nominal / maximum charge voltage], [650.0 V / 730.0 V (minimum discharge 500.0 V)],
  ),
  caption: [Selected cell and pack data (BYD Short Blade 2.0 `200S1P`, D58; `results/phase1/battery/fastcharge_cells.json`).],
) <tab-sb2-cell>

$
  V_"nom" = 200 times 3.25 = 650.0 "V", quad V_"max" = 200 times 3.65 = 730.0 "V", quad E = 650.0 "V" times 138 "Ah" = 89.70 "kWh"
$

*Heat generation.* Drive heat is the Joule heat of the cell BOL DCIR ($R = 0.65$ m$Omega$) at inverter efficiency
$eta_"inv" = 0.98$; with one string, cell current equals pack current. Fast-charge heat (`4.8 C`, 10 min) applies a
`1.25×` average DCIR multiplier ($0.8125$ m$Omega$) for concentration polarization across the SOC window
(`calc/phase1/battery/fastcharge_cells.py`, `calc/phase1/total_design_deprecated/phase2_loop.py`).

$ I_"cell,drive" = frac(P, eta_"inv" V_"nom"), quad I_"cell,FC" = 4.8 "h"^(-1) times "Cap"_"cell", quad dot(Q)_"pack" = 200 thin I_"cell"^2 R $

#figure(
  table(
    columns: 6,
    [Condition], [Cell current], [Resistance], [Heat / cell], [Heat / pack], [Adiabatic pulse $Delta T$],
    [55 kW continuous drive], [86.3 A], [0.8125 m$Omega$ (`1.25×`)], [6.06 W], [1.21 kW], [-- (steady)],
    [100 kW peak drive, 30 s], [157.0 A], [0.8125 m$Omega$ (`1.25×`)], [20.0 W], [4.00 kW], [+0.17 K (`120.1 kJ`)],
    [150 kW peak drive, 30 s (DOE 2024)], [235.5 A], [0.8125 m$Omega$ (`1.25×`)], [45.1 W], [9.01 kW], [+0.38 K (`270.3 kJ`)],
    [4.8 C fast charge, 10 min (USABC 2025)], [662.4 A], [0.8125 m$Omega$ (`1.25×`)], [356.5 W], [71.30 kW], [+60.7 K (`42.8 MJ`, uncooled)],
  ),
  caption: [Battery heat generation for BYD Short Blade 2.0 `200S1P` ($eta_"inv" = 0.98$, $V_"nom" = 650.0$ V, $C_"pack" = 704.3$ kJ/K).],
) <tab-sb2-heat>

Not included: reversible (entropic) heat and busbar/contact losses. Since D65 (user, 11-29) every mode uses `1.25×` the
begin-of-life DCIR; the drive-mode manifold and gap results in this file were computed with the begin-of-life `0.97 kW`
(heat-proportional quantities such as the coolant rise scale by `1.25`; the drive temperatures stay small).

The 55 kW
continuous case (`1.21 kW`, `6.06 W/cell`) is the steady drive design point; the 100 kW and 150 kW 30 s drive peaks are
absorbed cleanly by the pack's `704.3 kJ/K` thermal capacitance (`+0.17 K` and `+0.38 K`, #ref(<battery-pcm>)).

The sizing thermal load (prototype basis, 1.25 × DCIR; the Phase 2 cell model gives 33--37 kW) is `4.8 C` fast charging
(`71.30 kW`, `356.5 W/cell`), which drives the dual-mode `4 × 51 Z/U` manifold (fast-charge flow supplied by the charger, D100)
(#ref(<battery-new-sb2>)).

Where the battery sits in the integrated loop: #ref(<fig-pid-b>); the chosen `4 × 51 Z/U` manifold geometry: #ref(<fig-sb2-geom>).

#figure(
  image("../../../figs/phase2/total_design/fig27_td_loop_pid.png", width: 100%),
  caption: [Current integrated AC-110 loop after the Phase 2 calculation: P&ID at the sizing point (100 kW, 40 °C) and all cases (`tools/phase2/total_design/make_td_pid_fig.py`, `results/phase2/total_design/loop_model.json`). Replaces the prototype P&ID on 12-02.],
) <fig-pid-b>

#figure(
  image("figs/sb2_row_geometry.png", width: 100%),
  caption: [Selected BYD Short Blade 2.0 `4 × 51 Z/U` immersion manifold (isometric schematic): cells `429 × 126 × 20 mm` at `22 mm` pitch (`g = 2 mm` plain gaps, 50 cells / 51 gaps per row), `a = 20 mm` row supply/return headers (Z-type), `A = 35 mm` main headers (U-type pack), and `1.5 × 1.5 mm` inlet slots in a `1 mm` distribution plate.],
) <fig-sb2-geom>

Labels [S\#] (assumption) and [O\#] (observation) come from the Phase 2 process record; all of them are listed with their
meaning and status in `report/phase1/total_design_deprecated/total_design_deprecated_notes.typ` ("Index of assumptions and observations").

Temperature limits used for the cells (our design assumption: USABC gives these values as operating-environment maxima,
not as cell-core limits): `65 °C` from the USABC 2025 EV targets #cite(<usabc2025>) (met at
`4.8 C` even at `30 °C` inlet: `63.94 °C` CHT CFD), with the earlier USABC 2020 `52 °C` limit #cite(<usabc2020>) noted as
the stricter conservative benchmark (exceeded by `2.0 K`, `54.0 °C`, with a `20 °C` supply from the charger and `20 °C` initial cells; `50.1 °C` at `160 L/min`, 2-D FD).

Settled items: fast-charge cell selection, dual-mode manifold, and `4.8 C` CHT CFD (#ref(<battery-new-sb2>), D58);
gap width and surface-feature decision (D47--D48, #ref(<battery-final>) and #ref(<battery-sameop>));
cold-plate benchmark (#ref(<battery-benchmark>)). Remaining open items: charger-side duty and coupling for fast charge (D100), thermal propagation
as a qualitative compliance paragraph targeting GB 38031-2025 (#ref(<battery-safety>)), and cold-start system transient
(#ref(<battery-cold>)).

= Fast-charge cell selection, dual-mode manifold & 4.8 C CFD (BYD Short Blade 2.0)
<battery-new-sb2>

This section merges the post-PR3 fast-charge cell screening (`calc/phase1/battery/fastcharge_cells.py`), dual-mode manifold optimization (`calc/phase1/battery/batt_manifold_sb2.py`), and 4.8 C fast-charge CFD validation (`tools/phase1/battery/cfd_case_batt_sb2.py`, `calc/phase1/battery/cfd_batt_sb2_post.py`) into the battery record, superseding the deprecated Samsung SDI 94 Ah Phase 2 baseline (results that carry over: #ref(<battery-phase2>)).

== Fast-charge cell screening & selection

=== Purpose and sources
To satisfy the *USABC 2025 fast-charge target* #cite(<usabc2025>) (80 % of usable energy in 10 min at 30 °C, corresponding to an average charge rate of *4.8 C*#footnote[*C* stands for C-rate, indicating charging speed.]) while preserving our *2 mm AC-110 immersion gap architecture* (prismatic cells cooled on both large faces along the ~125 mm side, 650 V class pack, D45--D48), five candidate EV cells from the team discussion workbook (`report/team_brief/2026_11_22_discussion/EV_Battery_Cell_Specs_Thermal_Properties.xlsx`) are evaluated against the Samsung SDI 94 Ah baseline (`calc/phase1/battery/fastcharge_cells.py` → `results/phase1/battery/fastcharge_cells.json`).

- *Workbook inputs & scripts:* `cell_specs.csv`, `chemistry_specs.csv`, `calc/phase1/battery/fastcharge_cells.py`. Sheet 2's fast-charge $I^2 R$ method is adopted verbatim.
- *Coolant properties:* AmpCool AC-110 #cite(<ampcool>) at 32.0 °C (`calc/fluids.py`: $rho = 811.1$ kg/m$""^3$, $c_p = 2181.8$ J/(kg·K), $k = 0.1364$ W/(m·K), $dot(m) c_p = 294.9$ W/K at 10 L/min).

=== Assumptions justification & open-data verification
Parameters not printed in the team workbook were checked against public manufacturer datasheets, official launch specs, and Batemo / BatteryDesign lab characterizations (saved in `refs/datasheets/`):

#figure(
  text(size: 7.5pt)[#table(
    columns: (1.05fr, 1.5fr, 2.25fr, 0.9fr),
    [Parameter], [Assumption & Justification], [Open / Marketed Data Found (Source)], [Value Used],
    [SDI 94 Ah $V_max \/ V_"cut"$ & specs],
    [4.15 / 2.70 V from D45; 2.08 kg & $c_p = 945$ from workbook (vs 2.1 kg & 1000 earlier).],
    [SDI datasheet #cite(<sdi94>) confirms 4.15 / 2.70 V, 2.0--2.1 kg bare cell, 0.75--0.99 m$Omega$ DCIR, ~0.5 C cont. chg / 1.6 C cont. dis (4.3 C 5 s peak); BatteryDesign NMC $c_p approx 850$--$1040$ J/(kg·K) #cite(<batdesign_therm>).],
    [4.15 / 2.70 V (verified); workbook 2.08 kg / 945 kept],

    [4680 & 21700 $V_max \/ V_"cut"$ & DCIR],
    [Standard high-Ni NMC/NCA graphite-Si window 4.20 / 2.50 V.],
    [BatteryDesign #cite(<batdesign_4680>) & datasheets confirm 4.20 / 2.50 V; Batemo 4680 #cite(<batemo_4680>): 22.5 Ah, 233 Wh/kg, 835 W/kg pk, ~88.7 A pk (xlsx 5.5 m$Omega$ reasonable); Panasonic NCR21700A #cite(<ncr21700>) / Samsung INR21700-50E #cite(<inr21700>): 4.8--5.0 Ah, 3.60 V, 4.20 / 2.50 V cutoffs, DCIR $approx 14$ m$Omega$.],
    [4.20 / 2.50 V (verified); workbook DCIR kept],

    [LGES E63 $V_max \/ V_"cut"$],
    [Standard NCM/graphite window 4.20 / 2.50 V.],
    [LG Chem E63 specification #cite(<lge63>) confirms 4.20 V std chg, 2.50 V ref. cutoff (2.00 V abs. min, 4.30--4.45 V OV); Batemo E63B #cite(<batemo_e63b>): 61.08 Ah, 3.69 V mean, 887.8 g, 254 Wh/kg.],
    [4.20 / 2.50 V (verified)],

    [BYD Blade C102F $V_max \/ V_"cut"$],
    [Initially 3.65 / 2.50 V LFP plateau.],
    [C102F spec summaries #cite(<byd_c102f>) report 3.80 V chg cutoff (3.65 V typical op.) and 2.00 V dis cutoff (1.5 C chg, 2.0 C dis, $3.0 plus.minus 0.2$ m$Omega$). Batemo #cite(<batemo_c102f>): $945 times 90.5 times 13.9$ mm, 2536.3 g, 140.19 Ah, 3.24 V mean, 179 Wh/kg.],
    [3.80 / 2.00 V (ref.)],

    [BYD Short Blade 2.0 chemistry, C-rate & TR],
    [Workbook lists 3.25 V despite LMFP label; needed verification that 8 C holds across 80 % SOC.],
    [Batemo lab data (`BYD Blade 2.0`) #cite(<batemo_blade2>): $430 times 126 times 20.5$ mm, 2.50 kg, 140.88 Ah, mean 3.24 V (LFP-base), 183 Wh/kg, 409 Wh/L, 1182 W/kg pk (1002 A), 1229 W cont. BYD Mar 2026 launch #cite(<byd2026>): 10--70 % in 5 min (7.2 C avg), 10--97 % in 9 min (5.8 C avg), 8--10 C pk Flash Charging, 16 C dis, ~50 % lower DCIR vs Gen 1, passes 4-cell simultaneous short-circuit test. LMFP ~3.80 / 4.30 V tier also reported.],
    [3.65 / 2.50 V (LFP-base); 4.8 C & 270 °C TR verified; LMFP 171S1P modeled as sensitivity],

    [Fast-charge DCIR multiplier (1.25×)],
    [Sheet 2 average factor above 25 °C BOL DCIR for concentration polarization/SOC wings without cold-soak (2--4×).],
    [Workbook Sheet 2 simulator convention.],
    [1.25× kept],

    [Usable ≈ Nominal energy],
    [80 % usable energy in 10 min ≈ 4.8 C.],
    [Standard first-pass sizing (~5 % SOC reserve shifts rate to ~4.56 C, inside Short Blade 2.0's 5.8 C sustained rating).],
    [4.8 C kept],

    [AC-110 @ 32.0 °C; 5 K target rise],
    [Mean film temp near 30 °C inlet `[S10]`; 5 K rise matches 55 kW baseline (4.4 K).],
    [`calc/fluids.py` AC-110 TDS; Phase 2 baseline continuity.],
    [32.0 °C & 5 K kept],

    [Steady 1-D core $Delta T$ bound],
    [Slab $q''' t^2 \/ (8 k_perp)$ / cylinder $q''' D^2 \/ (16 k_perp)$ bound.],
    [Diffusion time $tau = (t\/2)^2 \/ alpha approx 280$ s $< 600$ s for 20 mm cell, so core approaches steady gradient in 10 min (conservative for 45--46 mm cells).],
    [Steady bound kept],
  )],
  caption: [Assumptions justification and open-data verification for fast-charge cell screening (`calc/phase1/battery/fastcharge_cells.py`, `refs/datasheets/`).],
  kind: table,
) <tab-fc-assumptions>

=== Cell specification comparison
Inputs are from `cell_specs.csv` and `chemistry_specs.csv`#footnote[From sheets 1 and 3 of `EV_Battery_Cell_Specs_Thermal_Properties.xlsx`.] (TR onset temperatures from Esen & Shabaneh 2026 #cite(<esen2026>) / Wankhede et al. 2022), cross-checked against public datasheets and lab data (#cite(<sdi94>), #cite(<batemo_4680>), #cite(<batdesign_4680>), #cite(<inr21700>), #cite(<ncr21700>), #cite(<byd_c102f>), #cite(<batemo_c102f>), #cite(<batemo_blade2>), #cite(<byd2026>), #cite(<lge63>), #cite(<batemo_e63b>), #cite(<batdesign_therm>)). Deltas are relative to Samsung SDI 94 Ah:

#figure(
  text(size: 6.7pt)[#table(
    columns: (1.55fr, 1.0fr, 1.0fr, 1.0fr, 1.05fr, 1.2fr, 0.95fr),
    [Parameter],
    [SDI 94 Ah (Baseline)],
    [Tesla 4680],
    [Tesla / Pan. 21700],
    [BYD Blade C102F],
    [*BYD Short Blade 2.0*],
    [LGES E63 / Bolt],

    [Format], [Prismatic], [Cylindrical], [Cylindrical], [Prismatic (Blade)], [*Prismatic (Short Blade)*], [Pouch],
    [Chemistry], [NMC / Gr], [NCM811 / Gr-Si], [NCA / Gr-Si], [LFP / Gr], [*LMFP / Gr* (3.24 V LFP-base)], [NCM / Gr],
    [Dimensions (mm)],
    [173 × 125 × 45],
    [Ø46 × 80],
    [Ø21 × 70],
    [945 × 90.5 × 13.9],
    [*429 × 126 × 20*],
    [300 × 110 × 15],

    [Cell mass (kg)], [2.08], [0.355 (−83 %)], [0.069 (−97 %)], [2.54 (+22 %)], [*2.48 (+19 %)*], [0.88 (−58 %)],
    [Capacity (Ah) / $V_"nom"$ (V)],
    [94 / 3.68],
    [23 / 3.70],
    [4.9 / 3.65],
    [140 / 3.24],
    [*138 / 3.25* (LMFP 3.80)],
    [61 / 3.70],

    [$V_max \/ V_"cut"$ (V)],
    [4.15 / 2.70 #cite(<sdi94>)],
    [4.20 / 2.50 #cite(<batdesign_4680>)],
    [4.20 / 2.50 #cite(<ncr21700>) #cite(<inr21700>)],
    [3.80 / 2.00 #cite(<byd_c102f>)],
    [*3.65 / 2.50* (LMFP 4.30) #cite(<batemo_blade2>)],
    [4.20 / 2.50 #cite(<lge63>)],

    [Cell energy (Wh)], [345.9], [85.1 (−75 %)], [17.9 (−95 %)], [453.6 (+31 %)], [*448.5 (+30 %)*], [225.7 (−35 %)],
    [Wh/kg / Wh/L],
    [166.3 / 355.5],
    [239.7 / 640.1],
    [259.2 / 737.7],
    [178.6 / 381.6],
    [*180.8 / 414.9*],
    [256.5 / 456.0],

    [Max charge / disch (C)],
    [1.5 / 2.0],
    [2.5 / 3.5],
    [2.0 / 3.0],
    [1.5 / 2.0],
    [*8.0 / 16.0* (5.8C avg)],
    [1.5 / 2.0],

    [DCIR @ 25 °C (m$Omega$)],
    [0.99],
    [5.50 (+4.51)],
    [14.0 (+13.01)],
    [1.35 (+0.36)],
    [*0.65 (−0.34)*],
    [1.25 (+0.26)],

    [$c_p$ (J/(kg·K)) / $m c_p$ (J/K)],
    [945 / 1966],
    [975 / 346],
    [910 / 63],
    [1450 / 3683],
    [*1420 / 3522*],
    [1132 / 996],

    [$k_parallel \/ k_perp$ (W/(m·K))],
    [22.0 / 1.15 (19.1×)],
    [25.0 / 0.85 (29.4×)],
    [25.0 / 0.75 (33.3×)],
    [19.3 / 1.10 (17.5×)],
    [*21.0 / 1.15 (18.3×)*],
    [22.0 / 1.00 (22.0×)],

    [TR onset (°C)], [210 (NMC)], [210 (NMC)], [175 (NCA)], [270 (LFP)], [*270* (LFP-class)], [210 (NMC)],
  )],
  caption: [Candidate cell specifications vs Samsung SDI 94 Ah baseline (`cell_specs.csv`, `chemistry_specs.csv`).],
  kind: table,
) <tab-fc-cells>

=== Pack sizing & DOE / USABC constraint matrix
Packs are sized by:#footnote[$N_s$ is the number of cells wired in series per string (setting pack nominal/maximum voltage $N_s V_"nom"$ and $N_s V_max$); $N_p$ is the number of parallel strings required to reach at least the `61.2 kWh` pack energy floor (`200S1P` denotes $N_s = 200$, $N_p = 1$); $"Cap"_"cell"$ is nominal cell charge capacity in `Ah` (not heat $Q$).]
$ N_s = min("round"(650 / V_"nom"), floor(775 / V_max)), quad N_p = ceil(61.2 "kWh" / (N_s V_"nom" "Cap"_"cell")) $
Fast-charge heating follows Sheet 2 with a *1.25× average DCIR multiplier*:#footnote[$T_"lim"$ is the allowable cell temperature ceiling (`52 °C` for USABC 2020 #cite(<usabc2020>); `65 °C` for USABC 2025 #cite(<usabc2025>)). $dot(Q)_"rem"(T_"lim")$ is the required average cooling heat removal rate over the 10-min (`600 s`) fast charge from `30 °C` to hold the pack's lumped bulk temperature at or below $T_"lim"$: total pack heat generation $dot(Q)_"pack"$ minus the sensible heat absorbed by the pack's total thermal capacitance $C_"pack" = N_"cells" m_"cell" c_p$.]
$
  I_"cell" thin ["A"] = (4.8 "h"^(-1)) thin "Cap"_"cell" thin ["Ah"], quad dot(Q)_"cell" thin ["W"] = I_"cell"^2 (1.25 thin "DCIR"), quad dot(Q)_"rem"(T_"lim") = max(0, thin dot(Q)_"pack" - C_"pack" (T_"lim" - 30) / (600 "s"))
$

#figure(
  text(size: 6.5pt)[#table(
    columns: (1.55fr, 1.0fr, 1.0fr, 1.0fr, 1.05fr, 1.2fr, 0.95fr),
    [Constraint / Metric],
    [SDI 94 Ah],
    [Tesla 4680],
    [Tesla 21700],
    [BYD Blade C102F],
    [*BYD Short Blade 2.0*],
    [LGES E63],

    [Config $N_s times N_p$ ($N$)],
    [177S1P (177)],
    [176S5P (880)],
    [178S20P (3560)],
    [201S1P (201)],
    [*200S1P (200)*],
    [176S2P (352)],

    [$V_"nom" \/ V_max \/ V_min$ (V)],
    [651 / 735 / 478],
    [651 / 739 / 440],
    [650 / 748 / 445],
    [651 / 764 / 402],
    [*650 / 730 / 500*],
    [651 / 739 / 440],

    [Pack $E$ (kWh) / Mass (kg)],
    [61.23 / 368.2],
    [74.89 / 312.4],
    [63.67 / 245.6],
    [91.17 / 510.5],
    [*89.70 / 496.0*],
    [79.45 / 309.8],

    [Cell Vol (L) / Peak kW (req 153.1)],
    [172.2 / 122.5 ✗],
    [117.0 / 262.1 ✓],
    [86.3 / 191.0 ✓],
    [238.9 / 182.3 ✓],
    [*216.2 / 1435.2* (Batemo 594) ✓],
    [174.2 / 158.9 ✓],

    [Fast chg ≥ 4.8 C / $P_"chg"$ (kW)],
    [1.5 C ✗ / 293.9],
    [2.5 C ✗ / 359.5],
    [2.0 C ✗ / 305.6],
    [1.5 C ✗ / 437.6],
    [*8.0 C ✓ / 430.6*],
    [1.5 C ✗ / 381.3],

    [$I_"cell"$ (A) / $Q_"cell"$ (W)],
    [451.2 / 251.9],
    [110.4 / 83.8],
    [23.5 / 9.7],
    [672.0 / 762.0],
    [*662.4 / 356.5*],
    [292.8 / 134.0],

    [Pack heat $Q_"pack"$ (kW)], [44.59], [73.74], [34.46], [153.17], [*71.30*], [47.15],
    [10-min adiabatic $Delta T$ (K)], [76.9], [145.3], [92.5], [124.1], [*60.7*], [80.7],
    [1-D steady core $Delta T$ (K)], [57.0], [98.1], [14.7], [14.1], [*14.3*], [7.6],
    [Req. $Q_"rem"$ (52 / 65 °C, kW)],
    [31.84 / 24.30],
    [62.57 / 55.97],
    [26.27 / 21.42],
    [126.03 / 109.99],
    [*45.48 / 30.22*],
    [34.30 / 26.70],

    [AC-110 $Delta T$ @ 10 L/min (K)],
    [107.9 / 82.4 ✗],
    [212.1 / 189.8 ✗],
    [89.1 / 72.6 ✗],
    [427.3 / 372.9 ✗],
    [*154.2 / 102.4 ✗*],
    [116.3 / 90.5 ✗],

    [Flow for 5 K rise (L/min)],
    [215.9 / 164.8],
    [424.3 / 379.5],
    [178.1 / 145.3],
    [854.6 / 745.8],
    [*308.4 / 204.9*],
    [232.6 / 181.0],

    [Cell Wh/kg, Wh/L, pk W/kg],
    [166, 356, 333],
    [240, 640, 839],
    [259, 738, 778],
    [179, 382, 357],
    [*181, 415, 2894* (Batemo 1182)],
    [257, 456, 513],

    [Immersion 2 mm fit],
    [✓ 178 gaps, 125 mm],
    [✗ cylindrical],
    [✗ cylindrical],
    [✓ 202 gaps, 90.5 mm],
    [*✓ 201 gaps, 126 mm*],
    [✓ 353 gaps, 110 mm],
  )],
  caption: [Pack sizing and DOE 2024 #cite(<doe2024>) / USABC 2020--2025 #cite(<usabc2020>) #cite(<usabc2025>) constraint matrix (`calc/phase1/battery/fastcharge_cells.py` → `results/phase1/battery/fastcharge_cells.json`).],
  kind: table,
) <tab-fc-matrix>

- *Sensitivities & 10 L/min limit:* Two public datasets exist for Blade 2.0 (`200S1P` LFP-base `3.25 V`, `496.0 kg`, `71.30 kW` #cite(<batemo_blade2>) vs an LMFP `3.80 / 4.30 V` tier giving `171S1P`, `424.1 kg`, `60.96 kW`); the more conservative (higher-heat) `200S1P` dataset is adopted.
- *Batemo measurement:* Batemo's `140.88 Ah` measurement #cite(<batemo_blade2>) gives `201S1P`, `91.75 kWh`, `594.0 kW` peak (`3.88×` DOE's `153.1 kW` requirement).
- *Fast charge needs its own flow path:* because 10 L/min drive flow yields a `73--427 K` oil rise across every candidate, 4.8 C charging requires its own stationary high-flow circuit (since D100 at the charger, not on board).
- *Workbook Sheet 1 thermal notes:* Cylindrical $c_p$ 840--1,000, Al-can NMC 850--1,040 #cite(<batdesign_therm>), Pouch NMC 1,120--1,150, LFP/Blade 1,350--1,700 J/(kg·K); Cu/Al current collectors give $k_parallel = 19$--$30$ W/(m·K) while stacked separators restrict $k_perp = 0.75$--$1.15$ W/(m·K) (~18--33× lower #cite(<batdesign_therm>)), demanding bilateral large-face cooling; cold fast-charge DCIR can reach 2--4× room-temperature BOL.

=== Selected fast-charge cell & candidate ranking
*BYD Short Blade 2.0* is selected (confirmed 2026-11-23, D58) as the only candidate meeting ≥ 4.8 C (`5.8 C` avg 10--97 %, `8 C` peak Flash Charging #cite(<byd2026>)), while preserving the `2 mm` prismatic immersion geometry (`126 mm` flow height vs SDI's `125 mm`), halving through-thickness half-path (`10 mm` vs `22.5 mm`, reducing 1-D core $Delta T$ from `57.0 K` to `14.3 K`), giving the lowest 10-min adiabatic rise (`60.7 K`), providing `270 °C` LFP-class thermal stability #cite(<esen2026>), and clearing `153.1 kW` peak power #cite(<batemo_blade2>).

Rejected candidates, in rank order:
2. LGES E63: fails `1.5 C` charge, pouch clamping #cite(<lge63>).
3. Tesla 4680 & 21700: fail 4.8 C, cylindrical redesign, `98.1 K` core $Delta T$ in 4680 #cite(<batdesign_4680>).
4. BYD Blade C102F: `1.5 C`, `153.17 kW` heat, `945 mm` length #cite(<batemo_c102f>).
5. SDI 94 Ah: fails both the `153.1 kW` peak and 4.8 C #cite(<sdi94>).

== Manifold optimization changes for dual-mode operation

Keeping the `2 mm` gap and `126 mm` cell height preserves the hydraulic network physics of `calc/phase1/battery/batt_manifold.py` (#ref(<battery-manifold>)), but two code adjustments in `calc/phase1/battery/batt_manifold_sb2.py` are required for dual-mode operation (`10 L/min` drive + `120 L/min` fast charge):

1. *Smooth logistic header friction across `Re = 2300`:* While drive headers stay laminar ($"Re" <= 530$), `120 L/min` row headers enter the transition zone ($"Re"_r approx 1,900$--$4,200$). In `batt_manifold.py`, switching abruptly from laminar $56.91 \/ "Re"$ to Blasius $0.316 thin "Re"^"-0.25"$ at `"Re" = 2300` introduces an `+85 %` friction step discontinuity that stalls `scipy.optimize.root(method="hybr")`. Replacing the step with a logistic blend,
  $ w("Re") = [1 + exp(-("Re" - 2300) / 250)]^(-1), quad f = (1 - w) f_"lam" + w f_"turb", $
  reproduces exact laminar drive behavior while converging cleanly across all fast-charge flows.
2. *Simultaneous dual-mode constraints:* Designing solely at `10 L/min` picks tight `1.5 × 1.0 mm` slots (`650 Pa`), whose $Q^2$ orifice loss ($144 times$ at `120 L/min`) spikes fast-charge pack pressure drop to `58.3 kPa` (`233 W` pump power). The optimizer therefore enforces:
  - *Drive (`10 L/min`, `55 kW`):* $Q_55 = 969$ W (coolant rise `3.29 K`), $f_"wc,10" >= 3.29 / (3.29 + 0.5) = 0.868$, and $Delta p_10 <= 1$ kPa.
  - *Fast charge (`120 L/min`, `4.8 C`):* $Q_"fc" = 71.30$ kW, $f_"wc,120" >= 0.900$, and bounded fast-charge pumping power ($W_"pump,120" <= 100$ W, $Delta p_120 <= 25$ kPa).

#figure(
  text(size: 8pt)[#table(
    columns: (1.5fr, 1.1fr, 1.1fr, 1.2fr),
    [Quantity], [SDI 94 Ah Drive (`10 L/min`)], [SB 2.0 Drive (`10 L/min`)], [SB 2.0 Fast Charge (`120 L/min`)],
    [Cell / Gap geometry], [173 × 125 × 45 mm, g = 2 mm], [429 × 126 × 20 mm, g = 2 mm], [429 × 126 × 20 mm, g = 2 mm],
    [Pack heat load], [1.30 kW (55 kW cont.)], [0.97 kW (55 kW cont., BOL; 1.21 kW at 1.25× since D65)], [71.30 kW (4.8 C, 1.25× DCIR)],
    [Mean gap velocity / $"Re"_"gap"$],
    [2.7 mm/s, Re = 1.1],
    [0.95 mm/s, Re = 0.36],
    [11.4 mm/s (FF=1), Re = 4.16 (FF=0.955)],

    [Single-gap $Delta p_"gap"$], [~8.6 Pa], [3.06 Pa], [35.1 Pa],
    [Mean heat flux $q''$], [~170 W/m²], [44.8 W/m²], [3,298 W/m²],
    [Wall-to-coolant $Delta T_"wf"$], [~0.66 K ($h approx 281$)], [0.16 K ($h = 280.7$)], [~11.4 K ($h = 290.4$)],
    [Uniformity floor $f_"wc"$], [0.898 (4.41 K rise)], [0.868 (3.29 K rise)], [0.900 (hold $T_"core" < 65$ °C)],
  )],
  caption: [Operating-point shift from Samsung SDI 94 Ah drive to BYD Short Blade 2.0 dual-mode operation.],
  kind: table,
) <tab-sb2-op>

#note[*Note on header transition treatment & sensitivity:* Transition enters *only* in the headers via `fric_smooth` (`batt_manifold_sb2.py`); the `2 mm` cell gaps remain purely laminar ($"Re"_"gap" = 0.36$--$4.16$), and slots retain the same sharp-edged orifice + laminar friction model ($C_d = 0.61$, MC `0.5--0.7`). Because the `1.5 × 1.5 mm` slots provide ~24 kPa of the ~24.7 kPa branch resistance at `120 L/min`, the selected `4 × 51 Z/U` optimum is insensitive to the transition curve:
  - at `10 L/min` ($"Re"_r = 198$, $"Re"_m = 454$), blend, pure laminar, and step are identical ($f_min = 0.9351$, $Delta p = 268.6$ Pa);
  - at `80 L/min` ($"Re"_r = 1,588$, $"Re"_m = 3,629$), $f_min = 0.9682$ / $11,186$ Pa vs laminar $0.9698$ / $11,083$ Pa vs step $0.9680$ / $11,202$ Pa;
  - at `120 L/min` ($"Re"_r = 2,381$, $"Re"_m = 5,443$), blend gives $0.9674$ / $24,735$ Pa vs laminar $0.9698$ / $24,280$ Pa vs step $0.9664$ / $24,728$ Pa ($plus.minus 0.002$ in $f_min$, $< 2 %$ in $Delta p$).

  Caveat: `fric_smooth` is a numerical smoother rather than an empirical transitional correlation, and header $(k_d, k_c)$ uncertainties are bounded via Monte Carlo.]

== EV floor packaging, Pareto optimization & final manifold decision

Because each cell is `429 mm` long (`PITCH_R = 456 mm`) and `20 mm` thick (`PITCH_G = 22 mm`), multi-row pack options cover ~`2.04--2.06 m²` of floor area:

#figure(
  text(size: 8pt)[#table(
    columns: (0.8fr, 0.7fr, 1.0fr, 1.1fr, 0.7fr, 2.0fr),
    [Layout ($N_r times n$)], [Gaps], [Cell Split], [Footprint ($L_"row" times W_"pack"$)], [Area], [Packaging Fit],
    [3 × 68], [204], [67 + 67 + 66], [1.50 × 1.37 m], [2.06 m²], [Uneven cell count per row; wider modules],
    [*4 × 51*],
    [*204*],
    [*Exact 4 × 50*],
    [*1.12 × 1.82 m*],
    [*2.04 m²*],
    [*Best EV skateboard floor fit (symmetric modules)*],

    [5 × 41], [205], [Exact 5 × 40], [0.90 × 2.28 m], [2.05 m²], [Long wheelbase required (2.28 m)],
    [6 × 34], [204], [33×4 + 34×2], [0.75 × 2.74 m], [2.06 m²], [Too long (2.74 m), uneven rows],
  )],
  caption: [Multi-row EV skateboard floor packaging trade-off for 200 BYD Short Blade 2.0 cells.],
  kind: table,
) <tab-sb2-pkg>

Evaluating `4,339` combinations yielded `1,297` dual-mode feasible designs and a `24`-point two-objective Pareto front#footnote[A *Pareto front* (Pareto-optimal set) is the set of feasible designs for which no objective -- here header volume $V_h$ and fast-charge pressure drop $Delta p_120$, both minimised -- can be improved without degrading the other. Worst-gap flow uniformity $f_"wc"$ is a feasibility limit, not a third objective.]:

#figure(
  text(size: 7.2pt)[#table(
    columns: (1.5fr, 0.85fr, 0.75fr, 0.85fr, 0.7fr, 0.95fr, 0.65fr, 0.95fr, 0.75fr, 0.7fr),
    [Design / Role],
    [Layout (R/P)],
    [$a \/ A$ (mm)],
    [Slot (mm)],
    [$V_h$ (L)],
    [Drive $f_min$ ($f_"wc"$)],
    [$Delta p_10$ (Pa)],
    [FC $f_min$ ($f_"wc"$)],
    [$Delta p_120$ (kPa)],
    [$W_120$ (W)],

    [Best no-slot (fails)],
    [6×34 (Z/U)],
    [30 / 50],
    [None],
    [21.76],
    [0.446 (0.325 ✗)],
    [16],
    [0.377 (0.275 ✗)],
    [0.59],
    [2.4],

    [SDI-style tight slot],
    [4×51 (Z/U)],
    [15 / 30],
    [1.5 × 1.0],
    [5.30],
    [0.937 (0.902)],
    [650],
    [0.967 (0.934)],
    [58.29],
    [233.1],

    [Min-volume Pareto],
    [3×68 (Z/U)],
    [15 / 25],
    [1.5 × 1.0],
    [3.73],
    [0.905 (0.871)],
    [812],
    [0.946 (0.914)],
    [68.09],
    [272.4],

    [Pareto balanced (low Δp)],
    [4×51 (Z/Z)],
    [20 / 35],
    [2.0 × 1.5],
    [8.06],
    [0.938 (0.907)],
    [190],
    [0.928 (0.904)],
    [15.55],
    [62.2],

    [Pareto low-Δp (Z/U)],
    [3×68 (Z/U)],
    [25 / 40],
    [2.0 × 2.0],
    [9.99],
    [0.905 (0.871)],
    [113],
    [0.943 (0.918)],
    [8.98],
    [35.9],

    [*Selected optimum*],
    [*4×51 (Z/U)*],
    [*20 / 35*],
    [*1.5 × 1.5*],
    [*8.06*],
    [*0.935 (0.897)*],
    [*269*],
    [*0.967 (0.935)*],
    [*24.74*],
    [*98.9*],
  )],
  caption: [Dual-mode grid search (`4,339` solved → `1,297` feasible → `24` Pareto) and selected `4 × 51 Z/U` manifold.],
  kind: table,
) <tab-sb2-pareto>

#figure(
  text(size: 7.5pt)[#table(
    columns: (1.2fr, 0.9fr, 0.9fr, 1.1fr, 0.9fr, 1.1fr, 0.9fr),
    [Slot Tolerance (both sides)],
    [Drive Yield ($f_min >= 0.868$)],
    [FC Yield ($f_min >= 0.900$)],
    [Drive $f_min$ (p5/p50/p95)],
    [Drive $Delta p$ (Pa)],
    [FC $f_min$ (p5/p50/p95)],
    [FC $Delta p_120$ (kPa)],

    [*±0.03 mm* (D1 spec)],
    [*100.0 %*],
    [*100.0 %*],
    [0.901 / 0.920 / 0.935],
    [235 / 275 / 332],
    [0.940 / 0.955 / 0.967],
    [19.8 / 25.7 / 33.8],

    [*±0.05 mm* (relaxed)],
    [*100.0 %*],
    [*100.0 %*],
    [0.889 / 0.908 / 0.924],
    [235 / 275 / 332],
    [0.928 / 0.944 / 0.954],
    [19.8 / 25.7 / 33.9],
  )],
  caption: [200-trial Monte Carlo manufacturing robustness for the selected `4 × 51 Z/U (1.5 × 1.5 mm)` manifold.],
  kind: table,
) <tab-sb2-mc>

*Final decision for the new fast-charge cell:* The revised battery architecture pairs *200 BYD Short Blade 2.0 cells (`200S1P`, `89.70 kWh`, `496.0 kg`, conservative `3.25 V` LFP-base tier)* with a symmetric *`4 × 51 Z/U` immersion manifold (`4 × 50 = 200` cells, `1.12 × 1.82 m` floor footprint)*, *`a = 20 mm` row headers*, *`A = 35 mm` main headers (`8.06 L` / `6.54 kg` AC-110)*, and *`1.5 × 1.5 mm` square inlet slots* feeding plain `g = 2.0 mm` cell gaps.

Enlarging the slot by `+50 %` (`1.5 × 1.0 → 1.5 × 1.5 mm`) and headers to `20/35 mm` cuts 120 L/min fast-charge pressure drop by `−58 %` (`58.3 → 24.7 kPa`, `98.9 W`; at `80 L/min` chilled bypass, $Delta p_80 = 11.2$ kPa / `29.8 W`) while keeping drive-mode pressure drop low (`269 Pa`) and resolving D1's tight `±0.03 mm` stamping bottleneck with *100 % Monte Carlo yield even at `±0.05 mm`*.

(If opposite-corner chassis ports are acceptable, `4 × 51 Z/Z a=20 A=35 slot=2.0 × 1.5 mm` lowers $Delta p_120$ further to `15.6 kPa` at the same `8.06 L` volume.)

== 10-minute fast-charge thermal performance (2-D transient sweep)
<battery-sb2-2dfd>

A 2-D transient finite-difference model across cell half-thickness (`10 mm`, $k_perp = 1.15$ W/(m·K)) and flow height (`126 mm`, $k_parallel = 21.0$ W/(m·K)) over `600 s` at weakest-gap flow (`FF = 0.955`, Monte Carlo median) justifies keeping `g = 2 mm` and quantifies the chiller-bypass benefit against a bottom cold plate (`h_eff = 500` W/(m²·K) including TIM):

#figure(
  text(size: 7.0pt)[#table(
    columns: (1.55fr, 0.55fr, 0.45fr, 0.45fr, 0.5fr, 0.65fr, 0.55fr, 0.6fr, 0.65fr, 0.7fr, 0.6fr, 0.65fr, 1.15fr),
    [Case],
    [$V_"fc"$ (L/min)],
    [$T_"in"$ (°C)],
    [$g$ (mm)],
    [$"Re"_"gap"$],
    [$h$ (W/m²K)],
    [$"Ri"$],
    [$T_"bulk"$ (°C)],
    [$T_"face,max"$ (°C)],
    [*$T_"core,max"$* (°C)],
    [$T_"out"$ (°C)],
    [$Q_"cool,end"$ (kW)],
    [USABC 2025 (≤65) / 2020 (≤52)],

    [Immersion (std inlet)],
    [120],
    [30],
    [2.0],
    [4.16],
    [290.4],
    [2.51],
    [55.0],
    [53.2],
    [*61.2*],
    [47.1],
    [56.6],
    [✓ / ✗],

    [Narrow gap check],
    [120],
    [30],
    [1.5],
    [4.16],
    [384.0],
    [0.80],
    [53.4],
    [52.0],
    [*60.0*],
    [47.5],
    [58.0],
    [✓ / ✗ (-1.2 K, 2.4× Δp)],

    [Narrow gap check],
    [120],
    [30],
    [1.0],
    [4.16],
    [571.3],
    [0.16],
    [51.7],
    [50.7],
    [*58.7*],
    [47.9],
    [59.2],
    [✓ / ✗ (-2.5 K, 8× Δp, limit)],

    [Chiller bypass (low)],
    [80],
    [20],
    [2.0],
    [2.77],
    [287.2],
    [5.70],
    [50.3],
    [50.7],
    [*57.9*],
    [45.6],
    [56.5],
    [✓ / ✗ (Δp 11.2 kPa, 30 W)],

    [Chiller bypass (nom)],
    [120],
    [20],
    [2.0],
    [4.16],
    [290.4],
    [2.51],
    [46.1],
    [44.4],
    [*52.8*],
    [37.9],
    [59.3],
    [✓ / ~⚠ (+0.8 K over 52)],

    [Chiller bypass (high)],
    [160],
    [20],
    [2.0],
    [5.54],
    [293.4],
    [1.40],
    [43.9],
    [40.9],
    [*50.1*],
    [33.7],
    [60.5],
    [*✓ / ✓*],

    [Bottom cold plate (1-D)],
    [--],
    [30],
    [--],
    [--],
    [500],
    [--],
    [78.5],
    [57.6 (bot)],
    [*87.4* (top)],
    [--],
    [--],
    [*✗ / ✗* (steady +124.7 K)],
  )],
  caption: [10-minute 4.8 C transient FD sweep (`FF = 0.955`) justifying plain `g = 2 mm` and direct chiller bypass.],
  kind: table,
) <tab-sb2-2dfd>

Narrowing $g$ from `2.0` to `1.5 / 1.0 mm` saves only `1.2 / 2.5 K` while hurting swelling clearance and hitting the DOE `1 mm` particle limit, so *plain `g = 2.0 mm` (D48) remains optimal*.

== 4.8 C fast-charge CFD setup differences, results & 2-D row validation

*How the 4.8 C CFD set-up differs from the 55 kW baseline (#ref(<battery-sameop>)):*
1. *Geometry, operating point & stretched core:* `tools/phase1/battery/cfd_case_batt_sb2.py` builds the Short Blade 2.0 cell (`429 × 126 × 20 mm`, $k_parallel = 21.0$, $k_perp = 1.15$ W/(m·K), $c_p = 1420$ J/(kg·K); stretching factor `4.273`, isotropic model `k_iso = 4.914` W/(m·K), model density scaled inversely by `4.273` so thermal capacitance $rho c_p V$ is exact in stretched space) at `120 L/min` AC-110 @ `30.0 °C`, weakest-gap flow `FF = 0.955` (MC median at `±0.03 mm`; p5 `0.940`; vs SDI `55 kW` at `FF = 0.919`, `10 L/min`), and volumetric core heating corresponding to `356.5 W/cell` (`71.30 kW` pack).
2. *Two-stage transient solver (`SIMPLE` → `PIMPLE frozenFlow`) instead of steady `SIMPLE`:* Unlike continuous `55 kW` drive heat, 4.8 C fast charging is a *600 s transient*. Fully coupled buoyancy-driven transient `chtMultiRegionFoam` (`Boussinesq`, $g = -9.81$ m/s²) diverged at $t = 18$ s due to buoyancy Courant spikes.

   Therefore both `batt_sb2_gap_fc` (`69,300` cells) and `batt_sb2_plate_fc` (`205,920` cells) run *(Stage 1)* steady isothermal flow with `chtMultiRegionSimpleFoam` (*SIMPLE* algorithm), followed by *(Stage 2)* `600 s` transient heat conduction and fluid energy transport with `chtMultiRegionFoam` (*PIMPLE* algorithm with `frozenFlow true`, $g = 0$, $Delta t = 1.0$ s), using the same `compressible::turbulentTemperatureCoupledBaffleMixed` conjugate interface BC.

   Because mixed convection at $"Ri" = 2.51$ aids upward wall flow, omitting buoyancy yields a *conservative* immersion peak core temperature.
3. *2-D row manifold CFD (`batt_sb2_row2d_fc`):* Updated to `51` gaps (`P = 22 mm`), `W = 0.429 m`, `1.5 × 1.5 mm` square porous slots (`DarcyForchheimer` zone calibrated to rectangular-duct `fRe = 56.91` and $C_d = 0.61$), `a2 = 5.0 mm`, at `120 L/min` (`106,488` cells, `Re_2D = 222`, steady `simpleFoam` converged in `323` iterations on the desktop host).

#figure(
  text(size: 7.4pt)[#table(
    columns: (1.5fr, 0.7fr, 0.65fr, 0.7fr, 0.75fr, 0.8fr, 0.95fr, 0.7fr, 1.15fr, 1.15fr),
    [OpenFOAM CHT Case (`t = 600 s`)],
    [Cells],
    [$Delta p$ (Pa)],
    [$T_"out"$ (°C)],
    [$T_"can,max"$ (°C)],
    [$T_"core,min/avg"$ (°C)],
    [*$T_"core,max"$* (°C)],
    [Spread (K)],
    [Coolant Capture ($Q_"cool" \/ 71.3$ kW)],
    [Reduced-Order Check (#ref(<battery-sb2-2dfd>))],

    [*Immersion 1-gap (`batt_sb2_gap_fc`)*],
    [69.3k],
    [*35.04*],
    [47.76 (+17.76)],
    [54.21],
    [42.73 / 57.39],
    [*63.94* ✓],
    [21.21],
    [*58.86 kW (82.5 %)* (12.45 kW stored)],
    [2-D FD: 61.2 °C, 56.6 kW (+2.7 K)],

    [*Bottom cold plate (`batt_sb2_plate_fc`)*],
    [205.9k],
    [6,925.6],
    [36.80 (+6.80)],
    [61.17 (TIM 60.6)],
    [52.95 / 79.15],
    [*88.08* ✗],
    [35.13],
    [22.98 kW (32.2 %) (48.32 kW stored)],
    [1-D FD: 87.4 °C (+0.7 K)],

    [Plate penalty vs Immersion],
    [--],
    [+6,890.6],
    [−10.96],
    [+6.96],
    [+10.21 / +21.76],
    [*+24.14 K*],
    [+13.92],
    [−35.88 kW (−50.3 pp)],
    [+26.2 K],
  )],
  caption: [3-D transient CHT results (`t = 600 s`, `120 L/min` AC-110 @ `30.0 °C`, `FF = 0.955`, `calc/phase1/battery/cfd_batt_sb2_post.py` → `results/phase1/battery/cfd_batt_sb2.json`).],
  kind: table,
) <tab-sb2-cfd>

- *CHT confirmation:* Even without the `20 °C` chiller bypass and under conservative forced convection (`g = 0`), `2 mm` immersion holds $T_"core,max" = 63.94$ °C ($< 65$ °C USABC 2025, effective wall $h = 256.5$ W/(m²·K) on actual coolant flux at $t = 600$ s, or $310.7$ W/(m²·K) on total generated heat in `cfd_batt_sb2.json`), rejecting `82.5 %` (`58.86 kW`) of fast-charge heat into AC-110 by `t = 600 s`.

  Conversely, the bottom cold plate pushes `356.5 W/cell` through the `126 mm` cell height, rejecting only `32.2 %` (`22.98 kW`), trapping `48.32 kW` in cell heat capacity, crossing `65 °C` around `t = 350 s`, and reaching `88.08 °C` (`+24.14 K` hotter than immersion).
- *20 °C inlet, CHT CFD (11-30; fast-charge Track 2, `cooling_notes.typ` D73):* the same case with a `20 °C` inlet and AC-110 properties at `22 °C` (`batt_sb2_gap_fc_T20`, `tools/phase1/battery/cfd_case_batt_sb2.py gap_fc_T20`) gives $T_"core,max" = 54.01$ °C (min/avg `32.77 / 47.45 °C`, outlet `37.93 °C`). The inlet-to-core rise is `34.01 K` against `33.94 K` at `30 °C`: in-cell conduction ($k_perp$ = 1.15 W/(m·K)) sets the core, so the more viscous oil (μ 12.4 vs 8.5 mPa·s) hardly matters. The 2-D FD pack map (`51.79--52.71 °C`, cells starting at `30 °C`) lies `1.3 K` below at its hottest gap and is not conservative.
- *2-D row validation (`batt_sb2_row2d_fc`):* Mass closure is `−1.15 × 10⁻⁶` (using per-gap `mean(U_y) × g` across cell-boundary sample duplicates); CFD per-gap flow fractions (`f_min = 0.9976`, `f_max = 1.0056`) match the planar `batt_manifold_sb2.py` network (`0.9978`, `1.0049`) to `max |Δf| = 0.0008` (`100 %` inside the `(k_d, k_c)` band), with `Δp_CFD = 19.75 kPa` vs model `21.90 kPa` (`+10.9 %` conservative).
- *Figure guide (all CHT views are at `120 L/min`, `FF = 0.955`, `t = 600 s`):* #ref(<fig-sb2-final>) puts immersion and cold plate on ONE *shared* `30--88.1 °C` color scale alongside the `4 × 51` nominal pack map to show the absolute margin; #ref(<fig-sb2-gap-fc>) and #ref(<fig-sb2-plate-fc>) show the same runs on their *own* (`0` to case max) scales together with `x-y` / `y-z` mesh zooms so internal cell gradients remain visible.
#figure(
  image("figs/batt_sb2_final_thermal.png", width: 100%),
  caption: [Short Blade 2.0 4.8 C decision figure (`t = 600 s`, `120 L/min` @ `30 °C`, `FF = 0.955`, shared temperature scale): (a) plain `2 mm` immersion (`T_core,max = 63.9 °C` < `65 °C` USABC 2025), (b) bottom cold plate (`88.1 °C`, `35.1 K` spread), and (c) `4 × 51 Z/U` nominal pack core-max map (`60.29--61.11 °C` at `30 °C` inlet; `51.79--52.71 °C` with `20 °C` direct chiller bypass; cyan circles mark the hottest, lowest-flow gap of each row -- gap position index 1 at the Z-row inlet end, still with `2 mm` gap width). Panel (c) comes from the 2-D model, which reads about `2.7 K` below the 3-D CFD, so it is not conservative.],
) <fig-sb2-final>

#note[*Why `10 L/min` CFD is skipped & why #ref(<fig-sb2-final>) (panel c) / #ref(<fig-sb2-row2d>) (panel a) differ from #ref(<fig-f2>):*
- *`10 L/min` drive equivalence:* With `126 mm` vs `125 mm` gap height (`ΔT_wf = 0.16 K`) and `Re_r = 198` viscous-dominated headers, running the chosen `4 × 51 Z/U` manifold at `10 L/min` reproduces the exact parabolic `Z`-row pattern of #ref(<fig-f2>) (mid-row hottest gaps at `gap 21--22`, `f = 0.9351--1.1175`, `T_face = 33.10--33.67 °C`, `Δp = 268.6 Pa`), so additional `10 L/min` CFD is unnecessary.
- *Why `120 L/min` (#ref(<fig-sb2-final>), panel c) shifts to `gap 1` while 2-D CFD (#ref(<fig-sb2-row2d>), panel a) stays mid-row:* At `120 L/min` (`Re_r = 2,381`, `144×` dynamic head), supply deceleration recovery (`+0.09 Pa`) and return acceleration (`−0.67 Pa`) raise `p_s − p_r` monotonically downstream, moving the slight minimum from mid-row to `gap 1` (`f = 0.9674` in row 4, flattened by `~24 kPa` slot loss). In contrast, the 2-D planar slice (`a2 = 5 mm` per `W = 0.429 m`, `Re_2D = 222`) remains viscous-dominated and therefore keeps a shallow `−0.24 %` mid-row dip (`gap 24`).]

#figure(
  image("figs/batt_sb2_sameop_gap_fc.png", width: 100%),
  caption: [Immersion `batt_sb2_gap_fc` (`69,300` cells, `600 s` `frozenFlow` CHT, own `T − T_in` scale): (a) x-y mesh zoom at outlet in true coordinates, (b) y-z mesh at `x = 0.9 L`, (c) x-y and (d) y-z temperature rise (`T_core,max = 63.94 °C`, `T_out = 47.76 °C`, `Δp = 35.0 Pa`).],
) <fig-sb2-gap-fc>

#figure(
  image("figs/batt_sb2_sameop_plate_fc.png", width: 100%),
  caption: [Bottom cold plate `batt_sb2_plate_fc` (`205,920` cells, `600 s` `frozenFlow` CHT, own `T − T_in` scale): (a) x-y mesh zoom on plate/channel/TIM/can/core, (b) y-z mesh showing both half-channels, (c) x-y and (d) y-z temperature rise (`T_core,max = 88.08 °C`, `T_out = 36.80 °C`, `Δp = 6,925.6 Pa`).],
) <fig-sb2-plate-fc>

#figure(
  image("figs/batt_sb2_row2d.png", width: 100%),
  caption: [Fast-charge validation & transient curves: (a) 2-D row manifold `batt_sb2_row2d_fc` (`51` gaps, `1.5 × 1.5 mm` slots, `120 L/min`, `max |Δf| = 0.0008`, `Δp_CFD = 19.75 kPa` vs `21.90 kPa`), and (b) `600 s` transient core/can/outlet temperatures vs USABC `52 / 65 °C` limits.],
) <fig-sb2-row2d>


== 150 kW drive on the selected pack (2026-12-04)
<battery-p150>
Fast-charge figure layout repeated at the 150 kW drive: full discharge heat `8.11 kW` (`40.56 W`/cell, `261 A`), battery flow `18 L/min` (loop optimum), inlet held at `30 °C`, AC-110 at `30 °C`, from uniform `30 °C` to `1800 s`. Weakest gap: Monte Carlo median `f = 0.937` (p5 `0.921`); nominal network `0.952--1.089`, `727 Pa`. Script `calc/phase1/battery/batt_p150.py`, cases `batt_sb2_{gap,plate}_p150` (`cfd_case_batt_sb2.py p150`, meshes as at fast charge, *20* outer correctors); full set-up in the final report, Appendix E.

#table(
  columns: 3,
  [`1800 s`], [immersed gap], [bottom cold plate],
  [Core max / min / mean [°C]], [42.4 / 37.3 / 41.0], [47.6 / 36.9 / 44.7],
  [Core spread [K]], [5.1], [10.7],
  [Oil outlet [°C]], [41.7], [38.2],
  [Δp (gap or channels) [Pa]], [5.5], [1076],
  [Heat into the oil [kW]], [5.71 (70 %)], [4.05 (50 %)],
  [Energy audit], [−2.0 %], [−1.3 % (plate-side storage not counted)],
  [Core max at `30 s` [°C]], [30.34], [30.35],
)

#figure(
  image("figs/batt_sb2_p150_thermal.png", width: 100%),
  caption: [150 kW drive, `t = 1800 s`; (a) and (b) share one scale from `36 °C` (colder coolant saturates), (c) has its own scale: (a) immersed gap, (b) bottom cold plate, (c) core maximum over the `4 × 51` pack (network flows + 2-D transient model, `41.5--42.5 °C`).],
) <fig-sb2-p150>

- Immersion stays below `52 °C`; cores are still warming at `1800 s` (2-D gap model `45.9 °C` at `7200 s`; 1-D plate model top `44.7 → 51.9 °C`, no coolant rise). The loop transient lets the inlet drift to `31.6 °C` in `30 min` at `40 °C` ambient (up to about `+1.6 K`).
- *Heat basis update 2026-12-19 (D119):* the battery model no longer credits warm-cell Arrhenius heat above 25 °C, so the 150 kW pack heat is now `10.52 kW` (`52.6 W`/cell, `248 A`) against the `8.11 kW` of these runs. The CFD was not rerun; the final report scales the stored core rise by `10.52/8.11 ≈ 1.30`, and `batt_p150.py` recomputes the network + 2-D map at the new heat (core maximum `46.2 °C` at `1800 s`, below `52 °C`). The figure labels the CFD panels with the `8.11 kW` basis.
- *Solver finding:* 3 outer correctors do not close the energy balance (the 3-corrector 150 kW run was not archived, so its figures are not quoted). The 4.8 C cases were rerun for this reason (below).

== 4.8 C cases rerun with 20 outer correctors (2026-12-04)
<battery-fc-oc20>
`batt_sb2_gap_fc`, `_T20` and `batt_sb2_plate_fc` rerun with only `nOuterCorrectors 3 → 20` (same case files; generator default now 20; `NP = 6`, logged in `cfd/dispatch.log`). #ref(<tab-sb2-cfd>), the figures and the benchmark table above carry the new values.

#table(
  columns: 4,
  [3 → 20 correctors, `600 s`], [immersion `30 °C`], [immersion `20 °C`], [cold plate `30 °C`],
  [Energy audit], [−7.3 → −0.6 %], [−7.4 → −0.6 %], [−2.7 → −1.1 % (core storage only)],
  [Core max [°C]], [62.6 → 63.9], [52.7 → 54.0], [87.8 → 88.1],
  [Oil outlet [°C]], [46.9 → 47.8], [37.0 → 37.9], [36.6 → 36.8],
  [Heat into the oil [kW]], [55.95 → 58.86], [55.87 → 58.78], [22.28 → 22.98],
)

- Margin to `65 °C` at `30 °C` inlet: `2.4 → 1.1 K` (about `0.7 K` at the worst-case flow fraction). With `20 °C` supply: `12.3 → 11.0 K`; from `30 °C` post-drive cells about `55.5 °C` (was `54.3`).
- *Requirement:* the charger must supply the oil at `30 °C` or lower. At about `32 °C` (e.g. the dropped on-board exchanger's return) the hottest core would reach about `65.9 °C`, above `65 °C` (the `30 °C` result shifted by `2 K`; not run).
- The 2-D FD (`61.2 °C`) is now `2.7 K` below the 3-D CFD (was `1.4 K`); the pack map of panel (c) is 2-D and unchanged.

= Benchmark against an industry-typical cold plate (2026-11-26)
<battery-benchmark>
*Why this reference, and what it is not.* Unlike the inverter (NREL measured the LEAF, Accord and i3 inverters), no
measured thermal data of a production battery pack is public: the search found only supplier claims without numbers
(immersion packs) and simulations of production packs. The reference used here is a cold-plate study by a cooling
supplier #cite(<boyd2022>): a "typical" aluminium EV cold plate, 250 × 500 × 10 mm, 1 kW on both faces (≈ 100
cylindrical cells at 5 C), 30/70 EG-water at 5 L/min and 20 °C, FloTHERM CFD.

It is *industry-typical, not a
measured production pack* (measured pack data requested, `request.md` B12). Its value is the set of metrics a cooling
supplier uses to rate battery cold plates #cite(<boyd2022>):

$ epsilon = (T_"out" - T_"in") / (T_"surf,max" - T_"in"), quad
R = (T_"surf,max" - T_"in") / Q, quad
Delta T_"surf" = T_"surf,max" - T_"surf,min", quad
P = Delta p dot(V) $

$epsilon$ is the cold-plate *effectiveness*: how much of the coolant's capacity is used (1 = the outlet leaves at the
hottest surface temperature). With $Q = dot(m) c_p (T_"out" - T_"in")$ it is $epsilon = 1 \/ (dot(m) c_p R)$, the same
form as the NTU effectiveness of a heat exchanger. One column is added that the plate study cannot have: the hottest
*cell core*, which is what the cell sees (`calc/phase1/battery/benchmark_battery.py` → `results/phase1/battery/benchmark_battery.json`).

#figure(
  text(size: 7.6pt)[#table(
    columns: (1.45fr, 0.85fr, 0.55fr, 0.6fr, 0.45fr, 0.75fr, 0.7fr, 0.6fr, 0.95fr, 0.8fr, 1.0fr),
    [Case], [Coolant, $T_"in"$], [Flow (L/min)], [$Q$ (W)], [$epsilon$], [$T_"surf,max" - T_"in"$ (K)], [$R$ (K/W)], [$Delta T_"surf"$ (K)], [$P$ (W)], [Hottest core $-$ $T_"in"$ (K)], [Source / evidence],
    [Typical Al plate, baseline], [EG/water 30/70, 20 °C], [5], [1000], [0.44], [7.0], [7.0 × 10#super[−3]#footnote[The paper states R = 0.07 °C/W, which contradicts its own numbers: (27 − 20) K / 1000 W = 0.007 K/W, and its ε = 0.44 = 3.1/7 agrees with the temperatures #cite(<boyd2022>). 0.007 is used.]], [5.4], [0.19], [—], [supplier CFD #cite(<boyd2022>)],
    [Typical Al plate, fins 5 mm pitch], [same], [5], [1000], [0.58#footnote[Computed from its T#sub[max] = 25.3 °C and the unchanged 3.1 K fluid rise; the paper gives 0.60 #cite(<boyd2022>).]], [5.3], [5.3 × 10#super[−3]], [4.1], [0.25], [—], [supplier CFD #cite(<boyd2022>)],
    [*Ours: immersion, drive 55 kW*], [AC-110, 30 °C], [10], [1424], [*0.89*], [*5.39*], [3.8 × 10#super[−3]], [*5.2*#footnote[Estimate: hottest face (35.4 °C, nominal 4 × 51 manifold; the 969 W network result 33.67 °C scaled linearly with the heat) minus the coolest face (gap inlet, T#sub[in] + 0.24 K, 1-D gap model).]], [*0.045* (gaps alone 0.001)], [*5.7*], [network model + 1-D gap, scaled to the `loop_model.json` 55 kW heat (D109)],
    [*Ours: immersion, 4.8 C fast charge* ($t$ = 600 s)], [AC-110, 30 °C], [120], [58 860], [*0.73*], [24.2], [4.1 × 10#super[−4]], [—#footnote[Surface minimum not sampled in the transient runs; the cell-core spread is 21.2 K (immersion) vs 35.1 K (plate).]], [49.5 (gaps alone 0.07)], [*33.9* (63.9 °C)], [3-D transient CHT CFD (#ref(<tab-sb2-cfd>))],
    [Our cold-plate baseline, 4.8 C ($t$ = 600 s)], [AC-110, 30 °C], [120], [22 980], [0.22], [30.6 (TIM top)], [1.3 × 10#super[−3]], [—], [13.9 (plate channels only)], [58.1 (88.1 °C)], [3-D transient CHT CFD (#ref(<tab-sb2-cfd>))],
  )],
  caption: [Our battery design against an industry-typical Al cold plate on the supplier's metrics #cite(<boyd2022>). Limits: hottest cell 52 °C (USABC 2020 #cite(<usabc2020>)) / 65 °C (USABC 2025 #cite(<usabc2025>)); uniformity < 5 K (typical requirement #cite(<boyd2022>)).],
  kind: table,
) <tab-batt-benchmark>

#figure(
  image("../../../figs/phase1/battery/fig26_battery_benchmark.png", width: 88%),
  caption: [Effectiveness vs cooling power (`tools/phase1/battery/make_batt_benchmark_fig.py`). Orange: industry-typical Al cold plate (supplier CFD #cite(<boyd2022>)). Blue: our immersion design (drive and 4.8 C). Green: our own cold-plate CFD baseline at 4.8 C. $P$ is for the whole pack including manifold and slots for ours, for the plate alone for the plates.],
) <fig-batt-benchmark>

*Reading.*
+ _Drive (our 55 kW, 1.42 kW heat since D109; the plate at 1 kW)._ Immersion keeps the higher ε (0.89 vs 0.44–0.58) and the
  lower resistance (3.8 vs 5.3–7.0 × 10#super[−3] K/W) at a quarter of the cooling power (0.045 vs 0.19–0.25 W). At 1.4 times
  the plate's heat its hottest surface (5.4 K above inlet) and surface spread (5.2 K) are about equal to the plate's
  (5.3–7.0 K, 4.1–5.4 K), and the spread is just over the 5 K target at 10 L/min (the 40 °C loop case runs 18 L/min,
  so less). The reason for the low resistance is area: 21.6 m² of wetted cell faces vs the plate's 0.25 m², so the
  wall-to-fluid step is only 0.24 K and almost all of the surface rise is the coolant's own warming.

  The plate numbers also stop at the
  plate surface; a cell on a plate adds the TIM and the conduction up the cell (same-operating-point CFD with the SDI
  cell: core 9.38 K on a plate vs 7.26 K immersed, #ref(<battery-sameop>)).
+ _Per square metre our gap is a poor heat exchanger, and that is fine._ The laminar AC-110 gap gives $h$ ≈ 281 W/m²K,
  far below a finned WEG plate; the design wins by wetting both large faces of every cell, not by a high $h$. A per-area
  resistance would invert the ranking and is not used, because the heat fluxes differ by ~100× (45 W/m² in drive vs
  4 kW/m² on the plate).
+ _Fast charge is where the difference matters._ At 4.8 C both cases are transient; at $t$ = 600 s the immersion pack
  puts 82.5 % of the heat into the coolant (ε 0.73) and holds the hottest core at 63.9 °C (< 65 °C, USABC 2025
  #cite(<usabc2025>)), while the bottom plate takes 32 % (ε 0.22) and reaches 88.1 °C. The plate's ε is low because the
  heat must climb 126 mm through the cell before it meets the coolant.
+ _The price is pump power at fast charge._ 49.5 W for the pack vs 13.9 W for the plate channels, almost all of it in
  the 1.5 × 1.5 mm inlet slots that keep the 204 gaps uniform (the gaps alone need 0.07 W). The plate figure has no
  manifold in it, so the real gap is smaller. Both are small next to the 71.3 kW of heat the cells make at 4.8 C (the
  extra 35.6 W is 0.05 %).

*Limits of the comparison.*
- The reference is a supplier CFD of a generic plate, not a measured production pack; its ε and $P$ are for 1 kW at
  5 L/min EG-water, ours for AC-110 at our own flows. ε and $R$ depend on flow and heat; the drive case (1.42 vs 1 kW) is
  the closest operating point, not a like-for-like one.
- Our drive values come from the manifold network model and a 1-D gap (the network was validated against 2-D CFD at
  120 L/min); the fast-charge values are transient CFD at $t$ = 600 s, so ε and $R$ there are instantaneous.
- Cooling power is hydraulic ($Delta p dot(V)$), pack-level for ours, plate-only for the plates.


*Update 2026-12-04 (D109).* The 55 kW row used the old constant-resistance heat (969 W). It is now computed at the current
cell-model heat, 1.42 kW (`loop_model.json` `best.cont_25.Q_batt`): coolant rise 3.29 → 4.81 K ($Q\/dot(C)$ at 10 L/min),
hottest face 3.67 → 5.39 K, surface spread 3.5 → 5.2 K, core 3.9 → 5.7 K, ε 0.896 → 0.892 (`benchmark_battery.json`,
`cases[2]`). Face, spread and core are scaled linearly with the heat from the 969 W network result (laminar gaps, same flow).
Other sections of this file that quote the 969 W drive case keep it as the dated manifold-design basis.

= Literature: three battery-cooling reviews (added 2026-11-20)
<battery-lit>
The user added five review papers on 2026-11-20. Three are battery-thermal-management (BTMS) reviews and are read here;
the two system-level reviews (Esen #cite(<esen2026>), Das #cite(<das2026>)) are read in `report/phase1/total_design_deprecated/total_design_deprecated_notes.typ`, and only their
battery-specific numbers are used below.

#figure(
  table(
    columns: (1.4fr, 0.7fr, 2fr, 0.7fr),
    [Paper], [Type], [Scope], [Weight for us],
    [Rallabandi & Issac Selvaraj 2024 #cite(<rallabandi2024>), _Energy Technol._ 12:2301404 (doi 10.1002/ente.202301404)],
    [narrative review, 28 pp.],
    [factors that set cell temperature, direct/indirect cooling, PCM, honeycomb-structured air/liquid/PCM systems, heating for winter, a 40-row literature table (Table 4) with OEM attributions],
    [context only],

    [Khalaf & Tarish 2025 #cite(<khalaf2025>), _J. Therm. Anal. Calorim._ 150:12135 (doi 10.1007/s10973-025-14524-x)],
    [narrative review],
    [air, liquid, PCM, heat pipe, TEC, hybrid; OEM practice (Tesla, VW, BYD, BMW, Hyundai, Nissan); cost/mass table],
    [context; OEM table useful],

    [Priyadi et al. 2025 #cite(<priyadi2025>), _Mech. Eng. Soc. Ind._ 5(2):434 (doi 10.31603/mesi.14070)],
    [short "systematic" review],
    [air, liquid, PCM, TEC, hybrid; nanofluids, graphene, AI control; qualitative comparison table],
    [lowest],
  ),
  caption: [The three battery reviews.],
)

#note[*How much to trust them.* None of the three reports new measurements. Their numbers are quoted from other papers,
  usually without the cell, C-rate, coolant flow, ambient or baseline, and they are not always consistent with each other
  (e.g. liquid cooling "ΔT ≈ 15--20 °C" in Priyadi #cite(<priyadi2025>) Table 1 against "ΔT < 5 °C" in Khalaf #cite(<khalaf2025>) and Das #cite(<das2026>)). Several headline gains are
  relative to an uncooled baseline (Priyadi #cite(<priyadi2025>): paraffin PCM lowers $T_"max"$ "from 113 to 65 °C", i.e. against no cooling).

  Rallabandi's Table 4 labels each row with car makers (e.g. "Tesla Model 3" for natural-convection air cooling, "BMW i3" for
  a paraffin PCM) that do not match those vehicles' production systems, and its "ΔT" column equals $T_"max" - T_"amb"$
  in every row, so it is a temperature rise, not the cell-to-cell spread we limit to 5 K.

  These papers are therefore used as a
  map of ideas and as a check that our design sits inside the usual envelope, never as design inputs (CLAUDE.md: published
  gains are not assumed to carry over; check them by calculation).]

== Ideas the reviews raise
<battery-ideas>
#figure(
  table(
    columns: (0.75fr, 2fr, 1.2fr),
    [Idea], [What the reviews say (their numbers)], [Conditions / caveats],
    [Air cooling],
    [cheapest, lightest; $h$ 5--70 W/m²K; spread 8--12 K (Das #cite(<das2026>)), "ΔT ≈ 8 °C" for the Leaf (Khalaf #cite(<khalaf2025>)); Z-type ducts, staggered cells and 1.5--3 mm cell gaps help (Khalaf #cite(<khalaf2025>): Saechan, Fan, Zhang)],
    [only for small or low-C packs; fails in hot climates (all three)],

    [Indirect liquid (cold plate, side/bottom tube)],
    [dominant in production (Tesla 50/50 glycol, BMW, BYD, VW); spread 2--4 K (Das #cite(<das2026>)), "< 5 K at 5C" (Khalaf #cite(<khalaf2025>)); bionic/serpentine/honeycomb channel shapes lower $T_"max"$ a few K or $Delta p$ by ≈ 40 %],
    [leak risk, pump, mass; most studies are lab modules at fixed flow (Priyadi #cite(<priyadi2025>))],

    [Flow limit],
    [beyond a coolant flow limit, cooling stops improving and only pump energy rises (Khalaf #cite(<khalaf2025>), citing Wang)],
    [cold-plate studies],

    [Direct (immersion) liquid],
    [dielectric fluid in contact with the cells; "28 % lower peak temperature" (Khalaf #cite(<khalaf2025>) abstract), "50 % higher cooling rate than air" (Khalaf #cite(<khalaf2025>), Liu), "25 % better cooling efficiency" (Rallabandi #cite(<rallabandi2024>) Table 3); 4-cell immersion with 1.2 K spread in two-phase natural convection (Khalaf #cite(<khalaf2025>), Williams); HFE spray lowers $T_"max"$ 6 K vs dry air (Priyadi #cite(<priyadi2025>))],
    [baselines are air or unstated; fluids HFE-7100, Novec, mineral oil],

    [Dielectric oil $h$],
    [100--300 W/m²K for dielectric oil, 200--500 W/m²K for water-glycol (Das #cite(<das2026>), Table "typical h")],
    [regime not stated],

    [Refrigerant direct cooling],
    [BMW i3 cools its pack with R134a evaporating in the plate (Khalaf #cite(<khalaf2025>) OEM table); R1234yf/R290 alternatives],
    [needs the refrigerant at the battery; see #ref(<battery-tec>)],

    [PCM (paraffin, salt hydrate, composites)],
    [buffers peaks passively; latent heat 180--300 kJ/kg; loses 20--40 % capacity after 1 000 cycles unless encapsulated (Das #cite(<das2026>)); saturates in ≈ 30 min of continuous load (Priyadi #cite(<priyadi2025>)); metal foam / expanded graphite fix the low $k$],
    [all PCM gains quoted against no or weak cooling],

    [Hybrid PCM + liquid],
    [spread < 3 K, "20--35 % better" than PCM--air (Priyadi #cite(<priyadi2025>)); 46.8 °C at 40 °C ambient and 5C (Khalaf #cite(<khalaf2025>), Liu)],
    ["still lab-scale" (Priyadi #cite(<priyadi2025>) Table 1); 30--50 % cost premium (Khalaf #cite(<khalaf2025>))],

    [Heat pipes, micro heat-pipe arrays],
    [move heat with small ΔT; MHPA with fins ≈ 5 K spread (Khalaf #cite(<khalaf2025>), Ye)],
    [mass and cost; still need a sink],

    [Thermoelectric (Peltier)],
    [precise, no moving parts; COP ≤ 1.3 (Priyadi #cite(<priyadi2025>)), 2--3× the energy of PCM],
    [see #ref(<battery-tec>)],

    [Nanofluids],
    [+20--30 % heat transfer; MXene in ester oil "−50 % cell temperature" vs water at the same flow (Priyadi #cite(<priyadi2025>))],
    [settling, agglomeration, higher viscosity (Priyadi #cite(<priyadi2025>))],

    [Honeycomb structures],
    [hexagonal cell holders with air, liquid or PCM channels (Rallabandi #cite(<rallabandi2024>) §3.4--3.5)],
    [made for cylindrical cells],

    [Heating for cold weather],
    [self-heating, PTC/film heaters, liquid heating; low temperature raises internal resistance and heat (Rallabandi #cite(<rallabandi2024>) §4)],
    [see #ref(<battery-cold>)],

    [Smart / AI / MPC control],
    [predictive cooling, leak and sensor-fault detection (Priyadi #cite(<priyadi2025>) §5.3--5.4, Khalaf #cite(<khalaf2025>))],
    [control, not hardware],
  ),
  caption: [Ideas in the three battery reviews (plus Das #cite(<das2026>) where it gives battery numbers).],
)

The reviews agree on a few points that matter for us: a cell window of about 15/20--35/40 °C, a cell-to-cell limit of
about 5 K (Rallabandi #cite(<rallabandi2024>) §2.2.3: 20--40 °C and 5 K; Das #cite(<das2026>): 15--35 °C and 5 K), liquid cooling as the only option for large
high-power packs, and immersion in a dielectric fluid as the emerging option.


= How our design compares
<battery-compare>
== Where our numbers sit
<battery-envelope>
#figure(
  table(
    columns: (0.9fr, 1fr, 1.3fr, 1.7fr),
    [Quantity], [Reviews], [Ours (BYD Short Blade 2.0 `200S1P`)], [Reading],
    [Cell window],
    [15/20--35/40 °C],
    [inlet 30 °C; drive face ≤ 35.4 °C (`35.7 °C` core) at 55 kW (1.42 kW, 10 L/min, D109); 4.8 C fast-charge core 63.94 °C at 30 °C inlet (`54.0 °C` with 20 °C charger supply and 20 °C initial cells)],
    [inside the 20--40 °C window in drive; fast charge meets the USABC 2025 #cite(<usabc2025>) 65 °C limit even without sub-30 °C chilling],

    [Cell-to-cell / face spread],
    [≤ 5 K target; liquid 2--4 K (Das #cite(<das2026>))],
    [drive (`55 kW`, 1.42 kW, 10 L/min): ~5.2 K face spread nominal (estimate, D109); 4.8 C core spread 21.2 K (vs 35.1 K cold plate)],
    [at the 5 K target in drive at 10 L/min (0.2 K over); 4.8 C spread is 13.9 K tighter than a bottom cold plate (#ref(<tab-sb2-cfd>))],

    [$h$ of a dielectric oil],
    [100--300 W/m²K (Das #cite(<das2026>))],
    [280.7 W/m²K in drive ($"Nu" = 8.235$, 2 mm gap); 290.4 W/m²K (2-D FD) / 256 W/m²K (CHT flux basis) at 4.8 C],
    [consistent; in a laminar gap $h$ is set by the gap ($"Nu" k\/D_h$), not by "the medium", so the range says little about design],

    [AC-110 static immersion (same fluid)],
    [38--117 W/m²K (Dhamodharan #cite(<dhamo2026>), natural convection)],
    [281 W/m²K forced],
    [forced flow through narrow gaps gives 2.4--7× the static value],

    [Pump energy],
    [liquid systems "consume a lot of energy" (Khalaf #cite(<khalaf2025>))],
    [drive loop pump 12--20 W at 10 L/min (battery `268.6 Pa` = `0.045 W` hydr.); 4.8 C at `120 L/min` (charger pump, D100) battery `24.74 kPa` (`49.5 W` hydr., `98.9 W` at $eta = 0.5$)],
    [negligible in drive; at 4.8 C the extra pump power is `0.14 %` of the `71.3 kW` heat load],
  ),
  caption: [Our BYD Short Blade 2.0 battery design against the review envelope.],
) <tab-batt-envelope>

== Immersion claims vs what sets our cell temperature
<battery-immersion>
The reviews present immersion as better than cold plates because the coolant touches the cells ("28 %", "25 %",
"50 %"). Our analysis shows two distinct regimes:
- *Drive (`55 kW`, `10 L/min`, $"Re" = 0.36$):* the wall-to-coolant step is only `0.16 K` against a `3.29 K` coolant rise across the `204` gaps. As the deprecated SDI gap CFD showed (#ref(<battery-sameop>)), surface fins or ripples act only on that tiny convective step and do not pay off. What sets drive temperature is the coolant's capacity rate ($dot(m) c_p$) and its even split across the `204` gaps --- the same "flow limit" that Khalaf #cite(<khalaf2025>) notes for cold plates.
- *Fast charge (`4.8 C`, `120 L/min`, $"Re" = 4.16$):* here bilateral large-face immersion (`21.6 m²` wetted area, `10 mm` half-thickness conduction path) is decisive. At `t = 600 s` immersion captures `82.5 %` (`58.86 kW`) of the `71.30 kW` heat load and holds the hottest core at `63.94 °C`, whereas a bottom cold plate must pull `356.5 W/cell` up `126 mm` of cell height, capturing only `32.2 %` (`22.98 kW`) and reaching `88.08 °C` (#ref(<tab-sb2-cfd>)).

== Thermoelectric and refrigerant direct cooling (closed, not pursued)
<battery-tec>
A Peltier cooler with COP ≤ 1.3 (Priyadi #cite(<priyadi2025>)) would need at least `0.93 kW` of electric power to pump
the battery's `1.21 kW` at 55 kW drive (`3.08 kW` for the `4.00 kW` 100 kW peak), against `0.48 kW` (`1.60 kW`) for the
vapour-compression chiller at COP 2.5 ([S13]; same ratio as `review_checks.json`). At `4.8 C` fast charge (`71.30 kW`),
TEC is completely impractical (`> 50 kW` electric). TEC is therefore not a candidate for the pack; at best it is a local
trim device.

Refrigerant evaporating in the battery plate (BMW i3, Khalaf #cite(<khalaf2025>)) removes the separate
coolant loop but puts refrigerant inside the pack. The brief requires the refrigerant loop to stay separate from the
dielectric loop, and our cells are immersed, so this option is out by the brief, not by performance. The i3 cooler for
the earlier SDI cell is summarised in #ref(<battery-sameop>).

== PCM and hybrid PCM-liquid (closed, not pursued)
<battery-pcm>
The 30 s battery peak at 100 kW releases $3.20 "kW" times 30 "s" = 96.1$ kJ. The pack's own heat capacity (200 cells ×
2.48 kg × 1.42 kJ/(kg·K), `results/phase1/battery/batt_manifold_sb2.json`) is `704.3 kJ/K`, so even with no cooling at all the cells
warm by only `0.14 K`. The 150 kW peak of the 2024 DOE roadmap ($7.21 "kW" times 30 "s" = 216.3$ kJ) gives `+0.31 K`
(even smaller than the deprecated SDI pack's `+0.35 K` / `+0.78 K`). The cells are already the thermal buffer a PCM
would provide; paraffin in the gaps would block coolant flow and suffer 20--40 % capacity fade (Das #cite(<das2026>)).

During 10-min `4.8 C` fast charging, total heat is `42.8 MJ` (`71.30 kW × 600 s`), which would require `> 170 kg` of
paraffin (`250 kJ/kg`) and cannot fit inside the `2 mm` gaps; instead, `120 L/min` of AC-110 supplied by the charger (D100)
handles fast charge. *Not pursued.*

== Cold start
<battery-cold>
Moved to the total design (decided 11-21): a system case once the battery, inverter and motor are complete. Warm-up by
drive heat is tracked in `report/phase1/total_design_deprecated/total_design_deprecated_notes.typ`; AC-110 at about `170 cSt` (`−20 °C`) and the
positive-displacement drive pump (Concentric 200 Series e-OP, D62) in `report/phase1/pump/pump_notes.typ`. The battery gaps
themselves are not the problem (`3.1 Pa × 15 ≈ 46 Pa`); the slots (laminar part) and headers are, and they are included
in the manifold model.

== Safety and certification
<battery-safety>
Corrected 11-21 against the standards (the first version followed Das #cite(<das2026>) Table 2, which is outdated or
simplified). Dielectric side: AC-110 withstands > 60 kV over 2 mm, flash point 193 °C (datasheet #cite(<ampcool>)).
Switching to BYD Short Blade 2.0 adds substantial intrinsic safety margin over the deprecated NMC baseline: LFP-class
thermal runaway onset rises from `210 °C` to `270 °C` #cite(<esen2026>), and BYD's Blade 2.0 passes a 4-cell
simultaneous short-circuit test #cite(<byd2026>).

#block(breakable: false)[What the notes say (from Das #cite(<das2026>) Table 2) against what the standards say:

  #table(
    columns: 4,
    [Rule], [Notes say], [Checked], [Consequence for us],
    [UN R100 #cite(<unr100>) (03/04 series, thermal propagation, §5.4.12 area)],
    [propagation delayed > 5 min],
    [*Partly wrong.* It is a _warning_ requirement: occupants warned ≥ 5 min before a hazardous situation (fire, explosion, smoke) reaches the cabin. 03/04-series approvals accepted until 1 Sep 2030; the 05 series (in force 26 Sep 2025) revises it],
    [Needs a thermal-event detection signal (BMS: T, V, gas/pressure), not a cooling number],

    [GB 38031-2020 #cite(<gb38031a>)],
    ["no propagation"],
    [*Wrong for 2020.* 2020: no fire or explosion within 5 min after the single-cell thermal-runaway alarm],
    [superseded, see next row],

    [GB 38031-2025 #cite(<gb38031b>) (new type approvals from 1 Jul 2026; all vehicles from 1 Jul 2027)],
    [–],
    [*No fire, no explosion* after a single-cell runaway, observed for 2 h (AVL white paper), no smoke in the cabin],
    [The strictest rule. An immersed pack must stop propagation through 2 mm of AC-110],

    [ISO 6469-3 #cite(<iso6469>)],
    [dielectric strength / isolation],
    [Correct in substance. Isolation resistance (cl. 6.3.2) is commonly cited as ≥ 100 Ω/V DC and ≥ 500 Ω/V AC; *figures not verified from the standard text*. No coolant-specific clause found],
    [In a direct-contact pack the coolant is part of the isolation path, so its volume resistivity and its ageing/water uptake matter. Check the AC-110 datasheet value],

    [UL 2580 / SAE J2929],
    [propagation + abuse tests],
    [not checked further (US test standards, not type approval)],
    [–],
  )]

*What this means for the design (qualitative, no calculation yet):*
- The 2 mm AC-110 gap is the only thing between two cells. Whether it stops propagation depends on the vent gas and flame path, the fluid's flash point (193 °C), and whether the pump keeps running after the event. Immersion is claimed to help (heat capacity, no oxygen at the cell face), and Blade 2.0's `270 °C` LFP-class chemistry further raises the runaway threshold, though we have no experimental propagation data for AC-110 at our gap.
- Possible measures, none sized: a mica/aerogel sheet on one face per cell (costs part of the gap, or 0.5–1 mm of pack length per cell), keeping the pump running after an alarm, and directed venting to the top.
- For the report: a qualitative compliance paragraph that targets GB 38031-2025, plus one sentence that the Das table is outdated or simplified. No numbers.

Sources for the standards: #cite(<unr100>), #cite(<gb38031a>), #cite(<gb38031b>), #cite(<iso6469>) (summaries by TÜV SÜD, AVL, batterydesign.net, UNECE GRSP documents, globalautoregs.com and the iteh.ai ISO preview; see the reference list).

== What changes
<battery-changes>
- *Design:* `200S1P` BYD Short Blade 2.0 cells with plain `2 mm` gaps in forced AC-110 immersion, fed by a dual-mode
  `4 × 51 Z/U` manifold (`a = 20 mm` row headers, `A = 35 mm` main headers, `1.5 × 1.5 mm` inlet slots, `8.06 L`
  headers), with `4.8 C` fast charging (`80--120 L/min`) done at the charger only (D100; #ref(<battery-new-sb2>)).
- *Requirements found:* enlarging the slots to `1.5 × 1.5 mm` relaxes the stamping tolerance bottleneck of the
  deprecated SDI design (`100 %` Monte Carlo yield even at `±0.05 mm`); clean coolant (fine filtration, fluid changes)
  remains necessary because uneven slot fouling still governs long-term uniformity (#ref(<battery-manifold>)).
- *Open:* charger-side duty, coupling standard and charge-direction heat data for fast charge (D100); thermal propagation as a qualitative compliance paragraph targeting GB 38031-2025.
- *Citations:* if a review is cited in the final report, cite Khalaf #cite(<khalaf2025>) for OEM practice and Das
  #cite(<das2026>) for the certification frame; do not cite numeric gains from any of the three.

#set heading(numbering: "A.1", supplement: [Appendix])
#counter(heading).update(0)

= Results carried over from the deprecated Samsung SDI 94 Ah baseline
<battery-phase2>
The first Phase 2 pack (Samsung SDI 94 Ah prismatic NMC, 173 × 125 × 45 mm, `177S1P`, 651 V, 61.2 kWh, 178 gaps) was
dropped as the pack baseline because it fails the DOE 2024 `153.1 kW` peak and the USABC 2025 `4.8 C` fast charge (D58).
Its full record (cell data, gap model, gap CFD, manifold network derivation and Monte Carlo, ageing and manufacturing
study) was removed from these notes on 2026-12-02 for readability; it is kept in git (tag `pre-cleanup-2026-12-02`) and
its code stays in `calc/phase1/battery/` (`batt_manifold.py`, `batt_manifold_ageing.py`, `batt_manifold_costmfg.py`,
`cfd_batt_post.py`, `cfd_batt_sameop_post.py`). The results below did not depend on the cell and carry over to the BYD
design.

== Decisions that carry over
<battery-final>
#table(
  columns: 4,
  [Decision], [Chosen], [Rejected], [Deciding reason (SDI pack, 55 kW, 10 L/min, 30 °C inlet)],
  [Cooling concept], [immersion in AC-110], [bottom cold plate (AC-110)], [cell core 7.26 vs 9.38 K above inlet, ≈ 9× less coolant-side Δp, no thermal pad, one shared loop],
  [Gap shape], [plain 2 mm], [plain 4 mm, straight fins, wavy fins, rippled walls], [at Re ≈ 1 the best shape gains 0.22 K on the face and 0.01 K on the core; fins cost pack length, Δp and parts; wavy-fin clearance breaks the 1 mm particle rule],
  [Gap width], [2 mm], [1 mm], [1 mm saves 0.3 K but makes the split far more sensitive to tolerance (±0.2 mm → −49 / +73 % flow) (D47--D48)],
  [Flow split], [one inlet slot per gap], [large, slow headers only], [without slots the worst gap gets 0.74 × the mean flow even with 20 L of headers],
  [Manifold layout], [Z-type rows in a U-type pack (ports at one end)], [Z rows in a Z pack], [better uniformity, longer fouling life, looser slot tolerance (decision matrix 0.98 vs 0.86)],
)

*Requirements that follow* (still valid for the `4 × 51` BYD manifold): inlet slots held to about ±0.03 mm (fine
blanking, precision stamping or EDM) or flow-calibrated slot plates; clean coolant, because uneven slot deposits of about
0.03 mm use up the 0.5 K uniformity budget (the 1 mm particle rule only prevents blockage).

== Immersion vs a bottom cold plate at the same operating point
<battery-sameop>
Steady 55 kW drive, 1.30 kW to the coolant: coolant rise 4.4 K across the pack; worst gap 0.922 × the mean flow (Monte
Carlo, p5 0.908); hottest face 5.14 K and hottest core 7.26 K above the inlet. A conventional bottom cold plate at the same
flow reaches 9.38 K at the core, because the heat must travel up the 125 mm cell height. In the gaps the wall-to-coolant
step is only ≈ 0.16 K, so surface features cannot pay off; what sets the cell temperature is the coolant capacity rate
and an even split.

#figure(
  image("figs/batt_final_thermal.png", width: 100%),
  caption: [Thermal distribution at 55 kW, inlet 30 °C. (a) Chosen design, worst gap: the coolant warms along the gap, and each cell is hottest at its mid-plane near the outlet (37.3 °C). (b) Conventional bottom cold plate at the same flow and on the same colour scale: the heat must travel up the 125 mm cell height, so the cell top reaches 39.4 °C. (c) Pack map from the nominal manifold: the hottest face of every gap lies between 34.2 and 34.9 °C (an even split would give 34.6 °C everywhere). The middle of each row and the rows far from the main supply run slightly warmer. Build tolerances raise the worst gap to about 35.1 °C (Monte Carlo median).],
) <fig-f2>

== Manifold network model
<battery-manifold>
`calc/phase1/battery/batt_manifold.py` solves the two-level network (main headers → row headers → one slot per gap → gap →
return headers) with laminar header friction and slot orifice losses, and runs a Monte Carlo over slot and gap
tolerances; `batt_manifold_sb2.py` extends it to the BYD `4 × 51` layout and the 120 L/min fast-charge flow
(@battery-new-sb2). The derivation is in the git-tagged record.


#set heading(numbering: none)
#bibliography("battery_refs.yml", style: "ieee", title: [References])
