# figs/: shared report figures

Folder rule: `figs/` mirrors the report tree, like `calc/`, `tools/` and `results/`: `phase1/<part>/`,
`phase2/total_design/`, `team_brief/` (deck-only figures). A figure sits in the folder of the script that writes it;
regenerate with `tools/<same path>/make_*.py` (`fig20`–`fig22`: `tools/make_tikz_figs.py`). Basenames stay unique,
because LaTeX finds them through `\graphicspath`.

`external/`: crops from third-party papers (Wang 2025, `ext_wang2025_*`), not our work and with no generator script;
cite the source and check reuse rights before publishing.
