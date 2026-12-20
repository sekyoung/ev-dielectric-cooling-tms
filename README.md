# Dielectric-fluid cooling of EV power semiconductors and an integrated thermal management loop

**English** · [한국어](README_ko.md)

Term project, 열시스템 디자인 (Thermal System Design), Fall 2026.

One dielectric coolant (AmpCool AC-110) cools the SiC inverter switches, the traction motor (spray) and an immersion-cooled
battery in a single shared loop, compared against a separate-loop baseline.

- **Report:** `report/final_report/report.tex` + `sections/`
- **한국어판 (Korean edition):** [`README_ko.md`](README_ko.md); every Korean file sits next to its English one with a `_ko` suffix
  (report `report_ko.tex` + `sections_ko/`, design record, glossary, manual, notebooks, project map; code and results are shared)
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
sudo apt install -y git curl ca-certificates      # bare Ubuntu 24.04 has neither git nor curl (as root: without sudo)
git clone https://github.com/sekyoung/ev-dielectric-cooling-tms && cd ev-dielectric-cooling-tms
# Python 3.14 (developed with 3.14.8): python3.14 if the distribution has it; Ubuntu 24.04 has 3.12, so take it from uv
curl -LsSf https://astral.sh/uv/install.sh | sh && ~/.local/bin/uv python install 3.14
$(~/.local/bin/uv python find 3.14) -m venv .venv
.venv/bin/pip install -r requirements.txt -r manual/requirements-notebooks.txt   # the second file: Jupyter, for the notebooks
sh calc/phase2/run_all.sh                       # whole Phase 2 chain, about 2.5 min without the datasheet-based fits; writes results/phase2/**
.venv/bin/python tools/compare_results.py       # regenerated results against the committed ones (relative difference <= 1e-6)
(cd report/final_report && latexmk -xelatex report.tex)
```

Windows: use WSL2 with Ubuntu 24.04 and clone inside the Linux home (`~`), not under `/mnt/c` or with Git for Windows; see `manual/windows_setup.md`.
LaTeX (Ubuntu packages, as in `.devcontainer/Dockerfile`): `texlive-xetex texlive-latex-extra texlive-pictures texlive-science
texlive-lang-korean texlive-bibtex-extra biber latexmk fonts-noto-cjk fonts-nanum poppler-utils`. Notebook 02 also uses `xelatex` to redraw the P&ID fig27; without TeX Live it keeps the stored figure.
CFD: OpenFOAM v2406 (`docker.io/opencfd/openfoam-default:2406`, or natively `openfoam2406-default` from openfoam.com's Debian
repository); each case runs with its `Allrun` (memory, cores and a 3-minute check case: `manual/manual.md` §3).
Appendices D, E, G and H of the report give every CFD and system-model set-up.

## Not included

Two release assets hold what git does not; download them into the repository root (git ignores them there) and restore:

```bash
curl -LO https://github.com/sekyoung/ev-dielectric-cooling-tms/releases/latest/download/cfd_geometry.tar.xz   # about 200 MB
curl -LO https://github.com/sekyoung/ev-dielectric-cooling-tms/releases/latest/download/cfd_logs.tar.xz       # about 56 MB
.venv/bin/python tools/cfd_geometry.py restore cfd_geometry.tar.xz
.venv/bin/python tools/cfd_geometry.py restore cfd_logs.tar.xz
```

- `cfd_geometry.tar.xz`: the STL surfaces of the CFD cases (1.6 GB unpacked: 120 STL files for 120 of the 126 snappyHexMesh
  cases, 37 distinct files, shared cases stored once), all written by our own case generators. A case whose geometry is missing
  is not run (`tools/cfd_geometry.py status`); its stored results are used.
- `cfd_logs.tar.xz`: the solver and mesh logs (`log.*`) and `postProcessing/` of the CFD cases (3047 files, 495 MB unpacked;
  host names and paths removed). The CFD post-processing scripts and the log cells of notebooks 04–05 read them; without them
  the scripts print "no CFD solver output ... keeping stored ..." and leave `results/` unchanged. Git ignores the restored files, so
  `git status` still shows only your own changes. Not every case has logs: 42 of the 142 inverter case folders were generated but
  never solved, and `tools/cfd_case_cards.py` reads only git-tracked logs, so it keeps the stored case cards (`manual/manual.md` §3).

Papers, datasheets, the course brief, product photos and figure crops from third-party sources are not redistributed
(copyright of their owners); `THIRD_PARTY.md` lists them. The CFD image gallery of the Phase 1 working notes is also left out
for size (only the three images the report uses are kept). `tools/build_notes.py` therefore builds 7 of the 11 Typst notes here
and lists the other 4 as skipped (the two inverter notes: gallery; `total_design_deprecated_notes` EN/KO: motor photo). All are cited in `report/final_report/refs.bib`. Five
scripts read a datasheet, paper or photo directly (`digitise_concentric200.py`, `component_models.py`, `family_priors.py`,
`model_conservatism.py`, `model_summary.py` in `calc/phase2/component_remodel/`); run directly without `refs/` they print
"not found: keeping the stored ….json" and exit, and `run_all.sh` skips them the same way (their outputs are included in
`results/`, so the chain runs without them). Notebooks 04 and 05 run their OpenFOAM cells only with OpenFOAM, and their log
cells only with `cfd_logs.tar.xz` restored; otherwise they print a message and skip. Which step needs which missing file, and
what each figure script needs: `manual/manual.md` §5, "Public release".

## Licences

Code: MIT (`LICENSE`). Report text and our own figures and results: CC BY 4.0 (`LICENSES.md`).
