# Inverter manifold: what the 1-D network says (draft, to be cross-checked, 2026-12-03)

Numbers: `results/phase2/total_design/inverter_manifold_model.json`; table in `inverter_report.typ` (12-03 manifold section).

- The riser bore sets the split between the three modules (max/min 1.55 at 7 mm, 1.02 at 16 mm); the finger cross-section
  sets the split between the three slots along a finger (momentum recovery pushes flow to the far slot).
- A larger finger alone does not help while the riser is 7 mm.
- The ports must be on the same end of the stack (U): opposite ends (Z) give max/min 4.3.
- To keep the 3.8 kPa reserve, the cover needs about a 16 mm riser and 8 mm high fingers. This may not fit the 24 mm module
  pitch of the concept drawing; the alternative is to raise the reserve (pump P1 speed margin is already small, B19).
- Limits of the estimate: assumed junction and entry coefficients, uniform per-slot law from a symmetric CFD, no tolerances,
  no 3-D effects at the 4 mm wide fingers (the Δp of short fingers with side outflow is the weakest part).
