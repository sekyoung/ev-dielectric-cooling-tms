# Analysis and coding manual


Build this manual as PDF (from the repository root): `.venv/bin/python manual/build_manual.py`

This manual lets a reader go from opening the files to a finished analysis: set up the environment (§1), rerun the calculation chain (§2), rerun or inspect the CFD (§3), rebuild the report (§4) and know what the submitted archive holds (§5). All commands run from the repository root. For an overview first, open `manual/map/overview.html` (project map: what feeds what) and `manual/map/report_trace.md` (which script makes each number and figure a report section uses). Five notebooks in `manual/notebooks/` are the entry point to the analysis: each holds the model and CFD set-up (equations, tables), links the scripts, inputs, results, case dictionaries and figures of its step, and runs or loads them, with stored outputs (and an `.html` export) so they can be read without running anything.

## 1 Environment

On Windows, set up WSL2 first: see [windows_setup.md](windows_setup.md).

Everything runs in one container defined in `.devcontainer/`:

| Part | Content |
|---|---|
| `Dockerfile` | `FROM docker.io/opencfd/openfoam-default:2406` (OpenFOAM v2406), Python 3.14 installed with `uv`, TeX Live (`xelatex`, `latexmk`), Noto CJK and UnBatang fonts for the Korean text, `poppler-utils` |
| User | `sudofoam` (the user of the OpenFOAM image) |
| `devcontainer.json` | after creation it runs `python3.14 -m venv .venv` and installs `requirements.txt` and `manual/requirements-notebooks.txt` (Jupyter) into `.venv` |

**Open it.**

- VS Code: open the repository folder, then "Dev Containers: Reopen in Container".
- GitHub Codespaces: "Code → Codespaces → New codespace" on the repository.
- Coder: create a workspace from a template that uses this `.devcontainer`.
- Plain podman or docker, without an editor:

```bash
podman build -t thermoproject-dev .devcontainer
podman run --rm -it --entrypoint "" --security-opt label=disable --userns=keep-id:uid=1001,gid=1001 \
    -u sudofoam -v "$PWD":/w -w /w thermoproject-dev bash
python3.14 -m venv .venv && .venv/bin/pip install -r requirements.txt -r manual/requirements-notebooks.txt   # first time only
```

(`docker` works the same, without `--userns`.)

**Manual setup without a container** (from `README.md`, "Setup"; "Reproduce" in the public README):

```bash
python3.14 -m venv .venv            # developed with Python 3.14.8
.venv/bin/pip install -r requirements.txt
```

LaTeX needs TeX Live with `xelatex` and `latexmk` and the font Noto Sans CJK KR (Korean text). CFD needs OpenFOAM v2406 (podman image `docker.io/opencfd/openfoam-default:2406`). The fits in §2 also need `pdfimages` (poppler-utils).

**Tested result.** In the container, `bash calc/phase2/run_all.sh` reproduces `results/phase2/*.json` to last-digit float noise (relative difference below 1e-6) when the stored component fits are used. The OpenFOAM `icoFoam` cavity tutorial runs. The stored outputs of the five notebooks were produced with `refs/` present (so the fitting steps ran); without `refs/datasheets`, as in the public release, the fitting steps are skipped with a message, and the CFD cells that need OpenFOAM or its solver output (notebooks 04 and 05) are skipped too.

Check the install:

```bash
.venv/bin/python -c "import numpy, scipy, CoolProp; print('python ok')"
source /usr/lib/openfoam/openfoam2406/etc/bashrc && icoFoam -help | head -3
```

## 2 Calculation chain

The Phase 2 chain is `calc/phase2/run_all.sh`. Each script reads the JSON written by the ones before it, so the order matters. Run it all, or one notebook per step group:

```bash
bash calc/phase2/run_all.sh            # whole chain, about 2 minutes without the fits
```

`run_all.sh` ends with a check that every operating case of `loop_model.json` has a feasible design, and with `tools/check_report_numbers.py` (every number the report cites against the result files).

Paths: scripts in `calc/phase2/` (step 15 in `calc/phase1/`), results in `results/phase2/`, figure tools in `tools/phase2/`. NB = notebook.

1. `component_remodel/digitise_concentric200.py`: Reads the Concentric 200 pump flow-vs-Δp chart from the datasheet image. Writes `component_remodel/concentric200_chart.json`. Figure: none (read by step 2). NB 01.
2. `component_remodel/component_models.py`: Fits the equivalent models of the selected parts: motor, pumps, chiller, radiator, battery heat, inverter. Writes `component_remodel/component_models.json`. Figure: `tools/phase2/component_remodel/make_component_fit_figs.py` → `cm_validation.png`. NB 01.
3. `component_remodel/family_priors.py`: What the product family or physics predicts that one datasheet does not state; leave-one-out checks. Writes `component_remodel/family_priors.json`. Figure: `make_family_figs.py` → `fp_family.png`. NB 01.
4. `total_design/loop_model.py`: Integrated AC-110 loop (inverter, motor, battery, radiator, chiller) for 6 cases: heat balance, Δp, pump and chiller duty, split ratio. Writes `total_design/loop_model.json`. Figure: `tools/phase2/total_design/make_td_loop_fig.py` → `td_loop.png`; `make_td_pid_fig.py` → `fig27_td_loop_pid.png`. NB 02.
5. `total_design/separate_model.py`: Separate-loop baseline on the same models (aux power, parts, mass). Writes `total_design/separate_model.json`. Figure: `make_separate_pid_fig.py` → `td_separate.png`. NB 02.
6. `total_design/p150_duration_model.py`: Allowed time at 150 kW (two-node transient). Writes `total_design/p150_duration_model.json`. Figure: none. NB 03.
7. `total_design/coldstart_model.py`: Warm-up from −20 °C. Writes `total_design/coldstart_model.json`. Figure: none. NB 03.
8. `total_design/open_items_model.py`: Chiller gap variants, pump displacement, fast-charge heat, pipe routing. Writes `total_design/open_items_model.json`. Figure: none. NB 03.
9. `total_design/flowpath_model.py` (twice: default, and `DT_BAT_MAX=15`): Series, parallel and mixed flow paths. Writes `total_design/flowpath_model.json`, `flowpath_model_dT15.json`. Figure: none. NB 03.
10. `total_design/reliability_model.py`: Single-failure checks (chiller, fan, boost pump, split valve). Writes `total_design/reliability_model.json`. Figure: none. NB 03.
11. `total_design/inverter_manifold_model.py`: Flow spread over the 18 die slots and its T_j penalty. Writes `total_design/inverter_manifold_model.json`. Figure: none. NB 03.
12. `total_design/sensitivities_model.py`: Shaft power, condenser pre-heat, chiller viscosity law, motor speed, HV wiring. Writes `total_design/sensitivities_model.json`. Figure: none. NB 03.
13. `component_remodel/model_conservatism.py`: Is each model conservative; whole loop with every model pessimistic. Writes `component_remodel/model_conservatism.json`. Figure: read by `make_component_fit_figs.py`. NB 01.
14. `component_remodel/model_summary.py`: Thermal-path UA and fit scores (RMSE, NRMSE, max, R²) of every fitted parameter. Writes `component_remodel/model_summary.json`. Figure: none. NB 01.
15. `calc/phase1/battery/benchmark_battery.py`: Battery cooling vs an industry cold plate (reads `loop_model.json`). Writes `results/phase1/battery/benchmark_battery.json`. Figure: none. NB 03.

**About `refs/`.** The third-party papers and datasheets in `refs/` are not redistributed in the submitted archive. `run_all.sh` detects that (`refs/datasheets` missing) and skips steps 1–3, 13 and 14; the stored fits in `results/phase2/component_remodel/` are used instead, and steps 4–12 and 15 reproduce the stored results. The notebooks do the same. With `refs/` present, steps 1–3 refit the models; a refit gave results within about 0.2 to 1 % of the stored ones (battery fit parameters and the quantities that depend on them), not to the last digit.

**Model set-ups.** The equations, set-up tables and fit scores behind these steps are in the notebooks: component models and fits in notebook 01, the steady loop and small parts in 02, the transients, cold start, inverter manifold, open items and auxiliary checks in 03.

Notebooks (`manual/notebooks/`): `01_component_models.ipynb` (steps 1–3, 13, 14), `02_loop_model.ipynb` (4–5), `03_checks_and_transients.ipynb` (6–12, 15 and the feasibility check). The key scripts (`component_models.py`, `loop_model.py`, `gap_spread_model.py` and the scripts that draw every figure shown) appear in the notebooks as step-by-step walk-throughs: their code split into cells, identical to the `.py` file, with the explanation and equations between the cells; running the cells runs the script. `.venv/bin/python manual/check_notebook_code.py` confirms the cells still match the files. Open them in VS Code (Jupyter extension) or run `.venv/bin/jupyter nbconvert --to notebook --execute --inplace manual/notebooks/0*.ipynb`. They rewrite the result JSON and figures they depend on.

## 3 CFD cases

Cases are in `cfd/<topic>/<case>/`; the folder is chosen by the case-name prefix (`cfd/README.md` lists every case family with its generator).

| Folder | Feeds | Cases |
|---|---|---|
| `cfd/inverter/` | inverter report, notebook 04 | gyroid F, module comparison `mod_*` (selected `mod_jetc_*`), gyroid in paper envelopes `G_*`, paper reproductions |
| `cfd/battery/` | battery notes, notebook 05 | immersion gap, cold-plate baseline, row manifold, SB 2.0 fast charge |
| `cfd/inverter_deprecated/` | Phase 1 inverter record | design A pin bank, C1 jet on pins, E3 slots |

Motor, pump, cooling and total design have no CFD (1-D models in `calc/`).

**What is in the archive and what is not.**

| In the archive | Not in the archive (large, regenerable) |
|---|---|
| `case_meta.json` (geometry, fluid properties, boundary conditions, generator; **read it first**) | `constant/polyMesh`, `constant/*/polyMesh`, `*.stl` (meshes) |
| `Allrun` / `Allsolve`, `run_podman.sh` / `solve_podman.sh` | `0/`, `<time>/`, `processor*/` (fields and decomposed runs) |
| `system/`, `constant/` dictionaries, `0.orig/` | |
| `log.*`, `run.out` (mesh and solver logs) | |
| `postProcessing/` (T, Δp, heat flux, probes) | |

**Run a case.** `Allrun` works natively in the container (it sources OpenFOAM 2406 itself). The notebook helper `cfd_run()` only reports a case that was never run; it starts `Allrun` only when `CFD_START=1` is set and OpenFOAM (or podman with the image) is available. It builds the mesh and solves:

```bash
cd cfd/inverter/mod_jetc_q3.33_c24_qdie47.32_tin37.6_viscvar     # loop-point case, about 5100 s on 6 ranks
NP=16 ./Allrun        # NP = number of cores
```

The mesh is regenerated from the case dictionaries; the Python generator named in `case_meta.json` (`tools/phase1/*/cfd_case_*.py`) writes a case folder from scratch. A generator refuses to overwrite a case that already has a set-up (the committed one is what ran, and some generators have changed since); set `CFD_OVERWRITE=1` to replace it, knowing the stored results then no longer match. One case takes hours on 16 cores; the whole study is about 160 h of CFD over about 168 logs, so a reader should rerun one case, not all. Do not run `cfd/dispatch*.sh` (the authors' multi-machine queue).

**Post-processing.** The scripts read `postProcessing/` and the logs and write `results/phase1/<part>/cfd_*.json`, from which the report tables are made. No solver run is needed:

```bash
ls calc/phase1/*/cfd_*post*.py
.venv/bin/python calc/phase1/inverter/cfd_module_post.py     # example: module comparison → results/phase1/inverter/cfd_module.json
```

| Script (`calc/phase1/…`) | Result (`results/phase1/…`) |
|---|---|
| `battery/cfd_batt_post.py` | `battery/cfd_batt.json` |
| `battery/cfd_batt_plate_post.py` | `battery/cfd_batt_plate.json` |
| `battery/cfd_batt_sameop_post.py` | `battery/cfd_batt_sameop.json` |
| `battery/cfd_batt_sb2_post.py` | `battery/cfd_batt_sb2.json` (compares with an earlier git commit: needs the git history, skipped in the archive) |
| `battery/cfd_batt_spread_post.py` | `battery/cfd_batt_spread.json` (needs field data, not in the archive; stored JSON used) |
| `inverter/cfd_F_post.py` (about 2 min) | `inverter/cfd_F.json` |
| `inverter/cfd_leekim_post.py`, `cfd_module_post.py`, `cfd_repro_post.py`, `cfd_sung_post.py`, `cfd_you_post.py` | `inverter/cfd_leekim.json`, `cfd_module.json`, `cfd_repro.json`, `cfd_sung.json`, `cfd_you.json` |
| `inverter_deprecated/cfd_C1_post.py`, `cfd_E3_post.py` | `inverter_deprecated/cfd_C1.json`, `cfd_E3.json` |

Notebooks `04_inverter_cfd.ipynb` (§10) and `05_battery.ipynb` (§10) run them (11 of 13 run from the archive) and print the key numbers. Set-up tables of the stored cases (cells, non-orthogonality, boundary conditions, properties, solver, run time) are generated from the case files by `tools/cfd_case_cards.py` (`--md <case>` for one case, `--json` → `results/cfd_case_cards.json`, `--check` self-test); notebooks 04 §11 and 05 §11 show them.

The set-up (governing equations, geometry, meshes, boundary conditions, numerics, convergence, trial log) is in notebook 04 for the inverter and notebook 05 for the battery, which also runs the battery network, 2-D transient and Hele-Shaw models. Notebook 04 §1 regenerates and checks one mesh as a pipeline test.

## 4 Building the report

In `report/final_report/`:

```bash
cd report/final_report
latexmk -xelatex report.tex          # English report
latexmk -xelatex report_ko.tex       # Korean edition
```

The Korean edition uses the font HCR Batang if installed, otherwise UnBatang (installed in the container).

Part notes (Typst, one working file per component under `report/phase1/` and `report/phase2/`):

```bash
.venv/bin/python tools/build_notes.py                                   # all
.venv/bin/python tools/build_notes.py report/phase2/total_design/total_design_notes.typ   # one file
```

Figures are regenerated from `results/` by the `tools/**/make_*.py` scripts (§2) into `figs/` and `report/phase2/`.

## 5 Submitted files

Item 2 (all original analysis and design files) is one zip with the repository content below.

| Folder | Content |
|---|---|
| `calc/` | Python calculation modules (Phase 2 chain in `calc/phase2/`, `run_all.sh`; Phase 1 scripts and CFD post-processing in `calc/phase1/`) |
| `tools/` | figure, case-generator and build scripts (`make_*.py`, `cfd_case_*.py`, `build_notes.py`) |
| `results/` | every result JSON and run log written by `calc/` |
| `cfd/` | case dictionaries (`system/`, `constant/`, `0.orig/`), run scripts, `case_meta.json`, solver and mesh logs, `postProcessing/` |
| `report/` | report sources: LaTeX in `report/final_report/`, Typst notes per part, figure crops |
| `figs/` | report figures as PNG |
| `md/` | Markdown text of the papers and datasheets used |
| `.devcontainer/`, `requirements.txt` | the environment (§1) |
| `manual/` | this manual (`manual.md`, `manual.pdf`) and the five notebooks with stored outputs and HTML exports |
| top level | `README.md`, `steps.md` (decision log), (`log.md`, `todo.md` and `request.md` are internal records, not published) |

**Excluded, and why.**

| Excluded | Why |
|---|---|
| CFD meshes and fields (`polyMesh`, `<time>/`, `processor*/`, `*.stl`, figure VTKs) | tens of GB; regenerated by `Allrun` and the generators (§3) |
| Built PDFs (report, notes) and LaTeX build files | regenerated by §4; the final PDFs are submitted separately |
| `refs/` third-party papers and datasheets | copyright; `md/` keeps the text extracts and `refs_priority.md` lists them |
| SVG copies of figures, `.venv/` | regenerable |

**CAD files.** The repository holds none (`git ls-files | grep -iE '\.(step|stp|stl|iges|igs|f3d|sldprt|dxf)$'` returns nothing). Geometry is generated from parameters by the case generators in `tools/phase1/*/cfd_case_*.py`, so the generators are the design files for the CFD geometry; the meshes they produce are excluded as above. The STL surfaces are the release asset `cfd_geometry.tar.xz` (`.venv/bin/python tools/cfd_geometry.py restore cfd_geometry.tar.xz`; checksums in `cfd/geometry.json`). `cfd_run()` in notebooks 04–05 starts a case only when its geometry is present; otherwise it prints how to restore it, or that the case falls back to its stored results.
