# Dielectric-fluid cooling of EV power semiconductors and an integrated thermal management loop

Term project, 열시스템 디자인 (Thermal System Design), Fall 2026.

One dielectric coolant (AmpCool AC-110) cools the SiC inverter switches, the traction motor (spray) and an immersion-cooled
battery in a single shared loop, compared against a separate-loop baseline.

- **Report (English):** `report/final_report/report.tex` + `sections/`
- **Report (Korean):** `report/final_report/report_ko.tex` + `sections_ko/`

The PDFs are not committed; build them with the last line under "Reproduce".

Main results (with the default component models, sizing point 100 kW / 40 °C ambient): junction temperature 73 °C
(conjugate CFD 75 °C), auxiliary power about 3.1 kW, chiller margin 14 %; all drive cases at 25 and 40 °C close.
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
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
sh calc/phase2/run_all.sh                       # whole Phase 2 chain, about 5 min; writes results/phase2/**
(cd report/final_report && latexmk -xelatex report.tex && latexmk -xelatex report_ko.tex)
```

LaTeX: TeX Live with `xelatex`, `latexmk`, `biber`; Korean font Noto Sans CJK KR.
CFD: OpenFOAM v2406 (`docker.io/opencfd/openfoam-default:2406`); each case runs with its `Allrun`.
Appendices D, E, G and H of the report give every CFD and system-model set-up.

## Not included

Papers, datasheets, the course brief, product photos and figure crops from third-party sources are not redistributed
(copyright of their owners); `THIRD_PARTY.md` lists them. The CFD image gallery of the Phase 1 working notes is also left out
for size (only the three images the report uses are kept), so those notes do not build here. All are cited in `report/final_report/refs.bib`. One script
reads a datasheet directly: `calc/phase2/component_remodel/digitise_concentric200.py` needs
`refs/datasheets/Concentric_200Series_eOP_Datasheet.pdf` (its digitised output is included in `results/`, so the chain
runs without it).

## Licences

Code: MIT (`LICENSE`). Report text and our own figures and results: CC BY 4.0 (`LICENSES.md`).
