# Analysis and coding manual


Build this manual as PDF (from the repository root): `.venv/bin/python manual/build_manual.py` (Korean edition: `.venv/bin/python manual/build_manual.py ko`)

This manual lets a reader go from opening the files to a finished analysis: set up the environment (§1), rerun the calculation chain (§2), rerun or inspect the CFD (§3), rebuild the report (§4) and know what the submitted archive holds (§5). All commands run from the repository root. For an overview first, open `manual/map/overview.html` (project map: what feeds what) and `manual/map/report_trace.md` (which script makes each number and figure a report section uses). Five notebooks in `manual/notebooks/` are the entry point to the analysis: each holds the model and CFD set-up (equations, tables), links the scripts, inputs, results, case dictionaries and figures of its step, and runs or loads them, with stored outputs (and an `.html` export) so they can be read without running anything.

## 1 Environment

On Windows, set up WSL2 first: see [windows_setup.md](windows_setup.md).

Everything runs in one container defined in `.devcontainer/`:

| Part | Content |
|---|---|
| `Dockerfile` | `FROM docker.io/opencfd/openfoam-default:2406` (OpenFOAM v2406), Python 3.14 installed with `uv`, TeX Live (`xelatex`, `latexmk`), the Korean fonts Noto Sans CJK KR (`fonts-noto-cjk`) and NanumMyeongjo (`fonts-nanum`), `poppler-utils` |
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

**Manual setup without a container** (the same steps as "Reproduce" in `README.md`):

```bash
sudo apt install -y git curl ca-certificates   # a bare Ubuntu 24.04 (minimal or container image) has neither git nor curl; as root drop sudo
# Python 3.14: python3.14 if the distribution has it; Ubuntu 24.04 ships 3.12, so take 3.14 from uv as the Dockerfile does
curl -LsSf https://astral.sh/uv/install.sh | sh && export PATH="$HOME/.local/bin:$PATH"
uv python install 3.14
$(uv python find 3.14) -m venv .venv            # developed with Python 3.14.8 (3.14.11 reproduces the results too)
.venv/bin/pip install -r requirements.txt -r manual/requirements-notebooks.txt    # the second file: Jupyter, for the notebooks (§2)
```

LaTeX, on Ubuntu 24.04 the packages of the Dockerfile: `sudo apt install texlive-xetex texlive-latex-extra texlive-pictures texlive-science texlive-lang-korean texlive-bibtex-extra biber latexmk fonts-noto-cjk fonts-nanum poppler-utils` (`poppler-utils` gives `pdfimages`, which the fits in §2 need). Notebook 02 (and `make_td_pid_fig.py`) also needs `xelatex` and `pdftoppm` to redraw the P&ID `fig27_td_loop_pid.png`; without them it prints "xelatex not found: keeping the stored …" and keeps the committed figure, so install TeX Live before running the notebooks if you want fig27 redrawn. CFD needs OpenFOAM v2406: the podman image `docker.io/opencfd/openfoam-default:2406`, or natively `curl -s https://dl.openfoam.com/add-debian-repo.sh | sudo bash && sudo apt install openfoam2406-default` (it installs to `/usr/lib/openfoam/openfoam2406`, where `Allrun` looks).

**Tested result.** In the container, `sh calc/phase2/run_all.sh` reproduces `results/phase2/*.json` to last-digit float noise (relative difference below 1e-6) when the stored component fits are used; `.venv/bin/python tools/compare_results.py` checks that (every result JSON against the committed one: largest relative difference per file, and any value that changed type or went missing; exit 1 beyond `--tol`, default 1e-6). The OpenFOAM `icoFoam` cavity tutorial runs. The stored outputs of the five notebooks were produced with `refs/` present (so the fitting steps ran) but without OpenFOAM: the notebook 04 §1 pipeline check shows "SKIPPED" there (reference numbers for it: §3); without `refs/datasheets`, as in the public release, the fitting steps are skipped with a message, and the CFD cells that need OpenFOAM or its solver output (notebooks 04 and 05) are skipped too.

Check the install:

```bash
.venv/bin/python -c "import numpy, scipy, CoolProp; print('python ok')"
source /usr/lib/openfoam/openfoam2406/etc/bashrc && icoFoam -help | head -3
```

## 2 Calculation chain

The Phase 2 chain is `calc/phase2/run_all.sh`. Each script reads the JSON written by the ones before it, so the order matters. Run it all, or one notebook per step group:

```bash
sh calc/phase2/run_all.sh              # whole chain, about 2.5 min without the fits (public release), about 5 min with refs/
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

Notebooks (`manual/notebooks/`): `01_component_models.ipynb` (steps 1–3, 13, 14), `02_loop_model.ipynb` (4–5), `03_checks_and_transients.ipynb` (6–12, 15 and the feasibility check). The key scripts (`component_models.py`, `loop_model.py`, `gap_spread_model.py` and the scripts that draw every figure shown) appear in the notebooks as step-by-step walk-throughs: their code split into cells, identical to the `.py` file, with the explanation and equations between the cells; running the cells runs the script. `.venv/bin/python manual/check_notebook_code.py` confirms the cells still match the files. Open them in VS Code (Jupyter extension) or run `.venv/bin/jupyter nbconvert --to notebook --execute --inplace manual/notebooks/0*.ipynb` (with several files nbconvert stops at the first failing one; run them one by one to see every result). Run times under nbconvert (stage 6a2, 12-20): 01, 02 and 04 a few seconds each, 03 about 2.5 min, 05 about 7 min, all ten (EN and KO) about 18 min; 04 takes about 4 min when OpenFOAM and the CFD assets are present (§1 mesh check). The long cells print nothing until they finish. They rewrite the result JSON and figures they depend on; to check them without touching the stored notebooks, use `--output-dir /tmp/nbout` instead of `--inplace`, then `tools/compare_results.py` and `git status`.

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

In the public release (GitHub) the `log.*` and `postProcessing/` rows are not in git: they are the release asset `cfd_logs.tar.xz` (§5, "Public release"). `run.out` is in git.

**Run a case.** `Allrun` works natively in the container (it sources OpenFOAM 2406 itself). The notebook helper `cfd_run()` only reports a case that was never run; it starts `Allrun` only when `CFD_START=1` is set and OpenFOAM (or podman with the image) is available. It builds the mesh and solves:

```bash
cd cfd/inverter/mod_jetc_q3.33_c24_qdie47.32_tin37.6_viscvar     # loop-point case, about 5100 s on 6 ranks
NP=16 ./Allrun        # NP = number of cores
```

Resources: `snappyHexMesh` meshes this case serially to 4.4 M cells (NP does not speed up the mesh stage); it did not fit in a 6 GB container, so give it more memory than that. To check the solver chain cheaply, run `cfd/battery/batt_sb2_gap_fc` (69 300 cells, steady flow then a 600 s transient, about 3 min on 4 cores, under 1 GB): its post-processing reproduces `results/phase1/battery/cfd_batt_sb2.json`. Run as root (a bare container), `mpirun` needs `OMPI_ALLOW_RUN_AS_ROOT=1 OMPI_ALLOW_RUN_AS_ROOT_CONFIRM=1`. `Allrun` writes NP into the tracked `system/decomposeParDict` (and `system/*/decomposeParDict`), so `git status` shows them changed afterwards (`git checkout -- cfd/<topic>/<case>/system` restores them); the two-stage battery cases (`batt_sb2_*`) swap `system/` with `system_s1/`/`system_s2/` and leave the set-up broken if interrupted, so run them on a copy and compare the copy with the stored result:

```bash
cp -r cfd/battery/batt_sb2_gap_fc /tmp/ && (cd /tmp/batt_sb2_gap_fc && NP=4 ./Allrun)
.venv/bin/python calc/phase1/battery/cfd_batt_sb2_post.py --check-case /tmp/batt_sb2_gap_fc
```

`--check-case` post-processes the copy (`post_gap_fc()` plus the energy audit, key `energy`, that the full run adds) and compares every number with `batt_sb2_gap_fc` in `results/phase1/battery/cfd_batt_sb2.json`; it writes nothing, prints the largest relative difference and exits 1 beyond 1e-5 (stage 6a2, 4 cores, 180 s: 1.7e-7). It needs no git history, so it also works in the public release, where the full script keeps the stored file (table below).


The mesh is regenerated from the case dictionaries; the Python generator named in `case_meta.json` (`tools/phase1/*/cfd_case_*.py`) writes a case folder from scratch. A generator refuses to overwrite a case that already has a set-up (the committed one is what ran, and some generators have changed since); set `CFD_OVERWRITE=1` to replace it, knowing the stored results then no longer match. One case takes hours on 16 cores; the whole study is about 160 h of CFD over about 168 logs, so a reader should rerun one case, not all. Do not run `cfd/dispatch*.sh` (the authors' multi-machine queue).

**Post-processing.** The scripts read `postProcessing/` and the logs and write `results/phase1/<part>/cfd_*.json`, from which the report tables are made. No solver run is needed, but the solver output must be there (public release: restore `cfd_logs.tar.xz` first). Without it a script prints "no CFD solver output under cfd/<topic>/ … keeping stored …" and exits 0 without writing:

```bash
ls calc/phase1/*/cfd_*post*.py
.venv/bin/python calc/phase1/inverter/cfd_module_post.py     # example: module comparison → results/phase1/inverter/cfd_module.json
```

| Script (`calc/phase1/…`) | Result (`results/phase1/…`) |
|---|---|
| `battery/cfd_batt_post.py` | `battery/cfd_batt.json` |
| `battery/cfd_batt_plate_post.py` | `battery/cfd_batt_plate.json` |
| `battery/cfd_batt_sameop_post.py` | `battery/cfd_batt_sameop.json` |
| `battery/cfd_batt_sb2_post.py` | `battery/cfd_batt_sb2.json` (compares with an earlier git commit, `1712aa2~1`: without that history, as in the public release, it prints "no git commit … keeping stored …" and exits 0; the check case runs with `--check-case`, above) |
| `battery/cfd_batt_spread_post.py` | `battery/cfd_batt_spread.json` (needs the field data `<time>/C, T, U`, which no copy holds: prints "no field data … keeping stored …" and exits 0) |
| `inverter/cfd_F_post.py` (about 2 min) | `inverter/cfd_F.json` |
| `inverter/cfd_leekim_post.py`, `cfd_module_post.py`, `cfd_repro_post.py`, `cfd_sung_post.py`, `cfd_you_post.py` | `inverter/cfd_leekim.json`, `cfd_module.json`, `cfd_repro.json`, `cfd_sung.json`, `cfd_you.json` |
| `inverter_deprecated/cfd_C1_post.py`, `cfd_E3_post.py` | `inverter_deprecated/cfd_C1.json`, `cfd_E3.json` |

Notebooks `04_inverter_cfd.ipynb` (§10) and `05_battery.ipynb` (§10) run them (11 of 13 run from the archive or with `cfd_logs.tar.xz` restored) and print the key numbers. Set-up tables of the stored cases (cells, non-orthogonality, boundary conditions, properties, solver, run time) are generated from the case files by `tools/cfd_case_cards.py` (`--md <case>` for one case, `--json` → `results/cfd_case_cards.json`, `--check` self-test; they read the git-tracked logs, so where no log is tracked, as in the public release, the stored `results/cfd_case_cards.json` is used and `--json` leaves it unchanged; logs restored from `cfd_logs.tar.xz` are not tracked, so restoring them does not change this); notebooks 04 §11 and 05 §11 show them. The case-status cell of notebook 04 §10 lists 142 inverter case folders: 96 finished, 4 incomplete and 42 "not run". The 42 are set-ups that were generated but never solved (F1 has its mesh logs only); they have no solver log in any copy, so the release asset does not lack them.

The set-up (governing equations, geometry, meshes, boundary conditions, numerics, convergence, trial log) is in notebook 04 for the inverter and notebook 05 for the battery, which also runs the battery network, 2-D transient and Hele-Shaw models. Notebook 04 §1 regenerates and checks one mesh as a pipeline test. Its stored output shows "SKIPPED" (the stored notebooks were run without OpenFOAM); a run with OpenFOAM v2406 on 4 cores (stage 6a2, 12-20) gave: generator 12 s, `Allrun mesh` 121 s (`snappyHexMesh` about 1.4 GB), fluid 157 874 cells with "Failed 1 mesh checks" (max skewness 7.26 on 10 faces), solid 135 729 cells "Mesh OK". The committed full-size (c16) logs `cfd/inverter/mod_jetc_q3.33/log.checkMesh.{fluid,solid}` (807 399 and 865 297 cells) fail the same skewness check (max 6.25 and 4.54 on 3 and 2 faces).

## 4 Building the report

In `report/final_report/`:

```bash
cd report/final_report
latexmk -xelatex report.tex          # English report
latexmk -xelatex report_ko.tex       # Korean edition
```

The Korean edition's serif Hangul font is NanumMyeongjo (`fonts-nanum`, installed in the container) if present, else HCR Batang, else UnBatang (TeX Live); the sans Hangul font is Noto Sans CJK KR (`fonts-noto-cjk`). The warning `Font shape TU/UnDotum.ttf(0)/m/it undefined` is harmless (an upright shape is used).

Part notes (Typst, one working file per component under `report/phase1/` and `report/phase2/`):

```bash
.venv/bin/python tools/build_notes.py                                   # all
.venv/bin/python tools/build_notes.py report/phase2/total_design/total_design_notes.typ   # one file
```

With no argument every note is tried and failures are listed at the end; a note that needs a file not in the public release is reported as skipped, and the exit code is 1 only for other failures (public release: 7 of 11 build, §5).

Figures are regenerated from `results/` by the `tools/**/make_*.py` scripts (§2) into `figs/` and `report/phase2/`; the ones the notebooks show are run there. There is no runner for all of them, and some need files the public release does not have (§5, "Public release"). `tools/phase1/inverter_deprecated/make_process_numbers.py` (Phase 1 record) needs more than 6 GB of memory.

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

**Public release.** The GitHub repository is this archive minus the items below. Two release assets restore the CFD part (download into the repository root, where git ignores them, then `.venv/bin/python tools/cfd_geometry.py restore <file>`); files already present are kept.

| Not in the public repository | Needed by | Without it | Get it |
|---|---|---|---|
| CFD geometry `cfd/**/constant/triSurface/*.stl` (not in git anywhere) | running or meshing a case (§3, notebook 04 §1) | the case is not run; its stored results are used | release asset `cfd_geometry.tar.xz` (about 200 MB; 120 STL files, 37 distinct) |
| CFD solver logs `cfd/*/*/log.*` and `postProcessing/` | the 13 post scripts (§3); the log cells of notebooks 04–05; figure scripts `make_ripple_fig.py`, `make_wavy_fin_fig.py`, `make_batt_final_fig.py` (battery) | post scripts and `make_ripple_fig.py` print "no CFD solver output … keeping stored …" and exit 0; the other two figure scripts stop with an error before writing; `cfd_case_cards.py` uses the stored cards | release asset `cfd_logs.tar.xz` (about 56 MB; 3047 files, 495 MB unpacked; host names and paths removed); `.gitignore` ignores the restored files, so `git status` still shows only what you changed |
| CFD fields and the planes sampled from them (`<time>/`, `postProcessing/fig*/`; not in git in any copy) | `make_case_figs.py`, `make_iso_fig.py`, `make_stack_fig.py` (inverter gallery), `make_cfd_fig.py` (inverter_deprecated) | they stop with an error before writing | rerun the case with OpenFOAM (§3) |
| `refs/` papers and datasheets, `md/` | §2 steps 1–3, 13, 14 (fits) and the fit cells of notebooks 01–02 | the fits are skipped with "not found: keeping the stored …"; the stored fits are used | publisher or vendor (`THIRD_PARTY.md`, `report/final_report/refs.bib`) |
| product photos, paper figure crops, the CFD image gallery | Typst notes `inverter_report.typ`, `appendix_cfd_notes.typ` (gallery), the two `total_design_deprecated_notes` files, EN and KO (motor photo); `make_chiller_figs.py`, `make_small_parts_figs.py`, `make_project_map.py`, `make_fig_gallery.py` | `build_notes.py` lists the notes as skipped; `make_fig_gallery.py` leaves `appendix_cfd_notes.typ` unchanged; the others stop before writing | not redistributed |
| `report/team_brief/` (meeting decks), `report/phase1/inverter_deprecated/` (old Phase 1 record) | `tools/make_tikz_figs.py` (reads deck TikZ), `make_sens_AE_table.py`, `make_validation_fig.py`, `make_process_numbers.py`, `tools/team_brief/*` | they fail | not published |

Run in a public clone, a script never overwrites a committed result with empty values; after any run, `tools/compare_results.py` and `git status` show what changed.

**CAD files.** The repository holds none (`git ls-files | grep -iE '\.(step|stp|stl|iges|igs|f3d|sldprt|dxf)$'` returns nothing). Geometry is generated from parameters by the case generators in `tools/phase1/*/cfd_case_*.py`, so the generators are the design files for the CFD geometry; the meshes they produce are excluded as above. The STL surfaces are the release asset `cfd_geometry.tar.xz` (`.venv/bin/python tools/cfd_geometry.py restore cfd_geometry.tar.xz`; checksums in `cfd/geometry.json`). `cfd_run()` in notebooks 04–05 starts a case only when its geometry is present; otherwise it prints how to restore it, or that the case falls back to its stored results.
