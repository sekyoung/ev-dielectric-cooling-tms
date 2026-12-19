# Report folder: start here

Integrated dielectric-coolant (AC-110) thermal management of an EV drive: inverter, motor and battery in one loop.

## Read in this order

1. `phase2/total_design/total_design_notes.pdf`: the current design. It covers the loop, all operating cases, the
   safety check and the open items. §2 defines every label.
2. `phase2/component_remodel/component_remodel_notes.pdf`: how each part model is built from its data, and how
   conservative it is. Its section "Family checks" tests the models against their product families.
3. `phase1/<part>/`: one report per part (`inverter`, `battery`, `motor`, `pump`, `cooling`, `small_parts`). Each one
   opens with a dated "Current state" box. The inverter report's Appendix A explains why the cooler is a jet-fed
   gyroid; the CFD detail is in `inverter/appendix_cfd_notes.pdf`.

The decision table (D#) is in `../steps.md`, the dated Q&A in `../log.md`, and open data requests (B#) in `../request.md`.
Build any `.typ` with `.venv/bin/python tools/build_notes.py <file>`.

## Not part of the shared set

- `phase1/total_design_deprecated/`: the prototype loop with fixed component values, superseded by the Phase 2 total
  design.
- `phase1/inverter_deprecated/`: the first, correlation-based inverter study, summarised in Appendix A of the inverter
  report.
- `team_brief/`: the talk decks given on past dates.
- `final_report/`: the LaTeX assembly. It is written at the end, from the notes above.

The full text removed from the shared notes on 2026-12-02 is in git, at tag `pre-cleanup-2026-12-02`.
