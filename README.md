# Dielectric-fluid cooling of EV power semiconductors and an integrated thermal management loop

Term project, 열시스템 디자인 (Thermal System Design), Fall 2026.

One dielectric coolant (AmpCool AC-110) cools the SiC inverter switches, the traction motor (spray) and an immersion-cooled
battery in a single shared loop, compared against a separate-loop baseline.

- **Report:** `report/final_report/report.tex` + `sections/`
- **한국어판 (Korean edition):** branch [`ko`](https://github.com/sekyoung/ev-dielectric-cooling-tms/tree/ko)
  (report, design record and glossary in Korean; code and results identical)
- **PDFs:** [English](https://github.com/sekyoung/ev-dielectric-cooling-tms/releases/latest/download/report.pdf) ·
  [한국어](https://github.com/sekyoung/ev-dielectric-cooling-tms/releases/latest/download/report_ko.pdf)

The PDFs are not committed; download them above or build them with the last line under "Reproduce".

Reading order: report → reproduction manual `manual/manual.md` → calculation notebooks `manual/notebooks/0N_*.ipynb`
(with HTML copies) → project map `manual/map/overview.html` (links to the calc chain, folder map and report map).

Main results (with the default component models, sizing point 100 kW / 40 °C ambient): junction temperature 77 °C
(model value), auxiliary power about 3.7 kW, chiller margin 8 %; all drive cases at 25 and 40 °C close.
Limits, the pessimistic check and the separate-loop comparison are in the report.

## Layout

| Folder | Content |
|---|---|
| `calc/` | Calculation modules (`phase2/` = the final model-based design; `phase1/` = component studies and CFD post-processing) |
| `tools/` | Figure, table and CFD-case generators |
| `results/` | JSON outputs that every table and figure of the report is built from |
| `cfd/` | OpenFOAM case set-ups (`Allrun`, `system/`, dictionaries, `case_meta.json`); solver logs and fields are not included |
| `figs/`, `report/phase*/` | Figures and the per-part working notes (Typst) |
| `report/final_report/` | The report sources |

## Reproduce

```bash
git clone https://github.com/sekyoung/ev-dielectric-cooling-tms && cd ev-dielectric-cooling-tms
python3.14 -m venv .venv && .venv/bin/pip install -r requirements.txt     # Python 3.14 (developed with 3.14.8)
sh calc/phase2/run_all.sh                       # whole Phase 2 chain, about 2 min without the datasheet-based fits; writes results/phase2/**
(cd report/final_report && latexmk -xelatex report.tex)
```

LaTeX: TeX Live with `xelatex`, `latexmk`, `biber`.
CFD: OpenFOAM v2406 (`docker.io/opencfd/openfoam-default:2406`); each case runs with its `Allrun`.
Appendices D, E, G and H of the report give every CFD and system-model set-up.

## Not included

Papers, datasheets, the course brief, product photos and figure crops from third-party sources are not redistributed
(copyright of their owners); `THIRD_PARTY.md` lists them. The CFD image gallery of the Phase 1 working notes is also left out
for size (only the three images the report uses are kept), so those notes do not build here. All are cited in `report/final_report/refs.bib`. Five
scripts read a datasheet, paper or photo directly (`digitise_concentric200.py`, `component_models.py`, `family_priors.py`,
`model_conservatism.py`, `model_summary.py` in `calc/phase2/component_remodel/`); run directly without `refs/` they print
"not found: keeping the stored ….json" and exit, and `run_all.sh` skips them the same way (their outputs are included in
`results/`, so the chain runs without them). Notebooks 04 and 05 need OpenFOAM and the CFD solver output, which is not included;
their OpenFOAM cells print a message and skip.

## Licences

Code: MIT (`LICENSE`). Report text and our own figures and results: CC BY 4.0 (`LICENSES.md`).
