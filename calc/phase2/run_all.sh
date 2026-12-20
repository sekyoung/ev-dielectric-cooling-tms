#!/bin/sh
# Rerun the Phase 2 chain in dependency order (each script reads the JSON of the ones before it:
# loop_model takes the component fits from component_models.json; separate/open_items/model_conservatism read loop_model.json).
# Run from the repo root: sh calc/phase2/run_all.sh
set -e
unset V_MOT_MIN DT_BAT_MAX            # shell leftovers would change the default results; flowpath_model sets DT_BAT_MAX below
dup=$(find calc tools -name '*.py' -not -path '*/__pycache__/*' -printf '%f\n' | sort | uniq -d)
[ -z "$dup" ] || { echo "duplicate script basenames (modules import each other by bare name): $dup"; exit 1; }
# The first three steps fit the component models to third-party datasheets/papers in refs/ (not redistributed in the
# public release); without refs/ they and the two validation steps are skipped and the stored results are used.
FIT="component_remodel/digitise_concentric200 component_remodel/component_models component_remodel/family_priors"
CHECK="component_remodel/model_conservatism component_remodel/model_summary"
[ -d refs/datasheets ] || { echo "== refs/datasheets not found: using the stored component fits and checks (results/phase2/component_remodel)"; FIT=""; CHECK=""; }
for f in $FIT total_design/loop_model \
         total_design/separate_model total_design/p150_duration_model total_design/coldstart_model \
         total_design/open_items_model total_design/flowpath_model total_design/reliability_model total_design/inverter_manifold_model \
         total_design/sensitivities_model $CHECK; do
    echo "== $f"
    .venv/bin/python "calc/phase2/$f.py" > /dev/null
done
echo "== total_design/separate_model --pessimistic (D86 check of the separate baseline, own process)"
.venv/bin/python calc/phase2/total_design/separate_model.py --pessimistic > /dev/null
echo "== total_design/flowpath_model (DT_BAT_MAX=15, cited in total design Appendix B, flow-path alternatives)"
DT_BAT_MAX=15 .venv/bin/python calc/phase2/total_design/flowpath_model.py > /dev/null
echo "== phase1/battery/benchmark_battery (reads loop_model.json best.cont_25.Q_batt)"
.venv/bin/python calc/phase1/battery/benchmark_battery.py > /dev/null
# loop_model itself checks the heat balance; this fails the run if a case lost its feasible design (none, or chiller capacity relaxed)
echo "== check: every loop_model case feasible on the default models"
.venv/bin/python -c "import json; b = json.load(open('results/phase2/total_design/loop_model.json'))['best']; bad = [k for k, v in b.items() if not v or not v['feasible'] or v.get('relaxed')]; assert not bad, f'no feasible design: {bad}'; print('ok,', len(b), 'cases')"
# Report numbers registered in report/final_report/numbers.toml: a model change lists every printed number it made stale
# (warning only: the results are valid, the listed sections need editing; manual/map/report_trace.md shows which ones).
echo "== check: report numbers against the results"
.venv/bin/python tools/check_report_numbers.py || echo "WARNING: report numbers stale (see STALE lines); edit the listed sections (EN and KO)"
