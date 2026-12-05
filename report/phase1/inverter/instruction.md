# Inverter: open questions for the user (final comparison, 2026-11-20)

Written by the Claude session running the CFD finalists. Each question has the assumption I proceed with; correct any
of them here or in chat and I will redo the affected part.

## Q1. What does "A+E (plus potential)" mean?
- **Assumed:** run design A exactly as selected in Phase 1 (D11: pins d 0.75 mm, S_T 1.75 × S_L 1.52 mm, 6 mm tall,
  parallel flow on the 3 mm Cu spreader) in the same module CFD as the other two finalists, at 1.67 / 3.33 / 6.67
  L/min per module; its "potential" = where its equal-Δp curve sits against the other two (no new A variant).
- Alternative: also an improved A (e.g. slot-fed pins with a cleared impingement strip, as the gyroid's jetc). Say so
  and I add it.

## Q2. Qualitative scores of the finalists in the weighted matrix
The matrix (calc/phase1/inverter_deprecated/final_matrix.py) needs clogging / manufacturing / insulation / cost scores (1–5). Existing values:
A + E 2 / 4 / 3 / 4, F-2 gyroid 2 / 2 / 3 / 2. The Sung-type hybrid had none (assumed below; still the values used
after the 11-21 jet-row re-run).
- **Assumed for the Sung-type hybrid:** 3 / 3 / 3 / 3 (1 mm slots and channels, open straight channels clog less than
  pin gaps; milled or skived fins plus a drilled/slotted cover plate, one more part than A; same live-Cu insulation).
- Because these scores are judgement, the decision is shown two ways: with these scores, and with Dirichlet random
  weights over all criteria (5000 draws), as you asked. If you want the qualitative terms left out entirely
  (thermal + Δp + uniformity only), say so.

## Q3. File layout
- **Assumed:** `report/phase1/inverter/inverter_report.typ` = the new report (introduction, method summary, results with
  figures, decision); `report/phase1/inverter/appendix_cfd_notes.typ` stays the appendix (set-up, validation, trial log,
  gallery) and gets the governing equations. Both build with `tools/build_notes.py`.

## Q4. Follow-up run if the hybrid jet wins
- **Assumed:** one extra case combining the hybrid with Lee & Kim's manifold idea: alternating inlet slots and outlet
  slots in the cover over each die (manifold), feeding the same 1 mm channels, so the coolant runs only half a
  manifold pitch along the channel instead of to the module ends. Written up as a "potential" section in the format of
  the final report.

## Q5. Final selection (finalist runs done 11-20; numbers in finalists_draft.md)
- **Updated 11-21 for the Sung-type correction:** the first Sung-type runs had one jet per channel per die (not Sung's
  jet row); they were re-run with Sung's jet rows (`mod_sung_q*_jets3`, 3 jets per channel per die). Values below are
  from those runs; the single-jet values (197–278 °C) are superseded.
- CFD-only (T_j, uniformity, Δp, Dirichlet): the jet-fed gyroid wins (56–75 % of draws; A + E 0 %). Sung-type hybrid is
  infeasible with either jet layout (jet rows: T_j 209–289 °C > 175 °C; +2.5 K against the single jet at 3.33 L/min).
- Fine-mesh check (24 cells per 2.5 mm, 3.33 L/min): all three move 6–9 K down, ranking unchanged; gyroid lead over
  A + E grows from 2.7 to 4.3 K; Sung-type still 225.6 °C. Fine-mesh matrix at 3 kPa (all three A + E fine points in):
  A + E 3.38 vs gyroid 3.19 (standard 3.27 / 3.02); the gyroid wins if manufacturing / cost are 3 / 3.
- Full matrix with judgment scores: A + E wins (3.27 vs 3.02 at 3 kPa; 71–73 % of feasible draws), entirely due to
  manufacturing and cost (gyroid 2/2 vs A + E 4/4). The gyroid ties if it gets 3/3.
- **No assumption made; your call:** (a) A + E, (b) gyroid (thermal-only matrix + argued 3/3), (c) other.

## Q6. Sung-type hybrid in the matrix
- **Assumed:** shown in the tables but marked infeasible; the head-to-head Dirichlet is among feasible finalists only.
  (11-21: the tables use the jet-row runs; the Sung-type wins 36–50 % of all-criteria draws only because the T_j score
  floors at 1 and its 0.5 K die spread scores high, hence the 175 °C gate.)
