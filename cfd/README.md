# cfd/: OpenFOAM cases, sorted by report part

Each sub-folder has the same name as the report part it serves (`report/<part>/`). A case's name prefix decides its
folder (`calc/cfdpaths.py`; register a new prefix there).

| Folder | Report it feeds | Cases |
|---|---|---|
| `inverter/` | `report/phase1/inverter/inverter_report.typ`, `appendix_cfd_notes.typ` | gyroid F, module comparison `mod_*`, gyroid in paper envelopes `G_*`, paper reproductions |
| `battery/` | `report/phase1/battery/battery_notes.typ` | immersion gap, cold-plate baseline, row manifold, SB 2.0 fast charge |
| `inverter_deprecated/` | `report/phase1/inverter_deprecated/` (Phase 1 TeX report) | design A pin bank, C1 jet on pins, E3 slots |

Motor, pump, cooling and total_design have no CFD (hand/1-D models in `calc/`).

## Top-level files (shared queue, not cases)

| File | What |
|---|---|
| `dispatch.sh`, `dispatch_any.sh`, `dispatch_w.sh` | workers that pop the shared pool and run one case per machine (`local` / `desktop`) |
| `dispatch_pending.txt` (+ `.lock`) | the pool: one bare case name per line. Edit only under `flock dispatch_pending.txt.lock` |
| `dispatch.log` | who started/ended what, plus `[manual]` notes. Read before queueing or stopping anything |
| `queueJ.sh`, `queueJ.log`, `queueJ.out`, `autostop.log` | older queue on the local server and its logs |

## Inside a case folder

| Item | Type | In git? |
|---|---|---|
| `case_meta.json` | geometry, fluid properties, BCs, generator: **read this first to see what the case is** | yes |
| `Allrun` / `Allsolve`, `run_podman.sh` / `solve_podman.sh` | run scripts (mesh + solve / solve only) in the OpenFOAM 2406 container | yes |
| `system/`, `constant/` (dictionaries), `0.orig/` | OpenFOAM set-up | yes |
| `log.*`, `run.out` | mesh and solver logs (`log.cht`, `log.simpleFoam`, `log.checkMesh.*`, …) | yes |
| `postProcessing/` | function-object output (T, Δp, heat flux, probes) that `calc/phase1/*/cfd_*_post.py` reads | yes (except figure VTKs) |
| `constant/polyMesh`, `constant/*/polyMesh` | mesh | no (large, regenerable by `Allrun`) |
| `constant/triSurface/*.stl` | geometry | no (1.6 GB): hashes in `cfd/geometry.json`, files in the release asset `cfd_geometry.tar.xz` (`tools/cfd_geometry.py restore`); a case without it is not run and its stored results are used |
| `0/`, `<time>/`, `processor*/` | field data and the decomposed run | no (large) |

Rebuild any case with its generator (`generator` in `case_meta.json`, or the table below). Results go to `results/phase1/*/cfd_*.json`. A generator refuses to write into a case that already has a set-up (`system/controlDict` or `constant/` content other than `triSurface`), because the committed set-up is what ran and some generators have changed since; set `CFD_OVERWRITE=1` to replace it (the results then no longer match the committed run).

## Case-name families

### inverter/

| Name | What | Generator |
|---|---|---|
| `F1`, `F1_val*`, `F2`, `F2f` | gyroid lattice F: `F1` as published (a 1.6 mm), `F1_val*` Kemerli validation (`18` = a 1.8 mm, `o` = variant), `F2` a 2.5 mm (meets 1 mm rule), `f` = flux BC | `tools/phase1/inverter/cfd_case_F.py` |
| `G_osman_*`, `G_moreno_*`, `G_sung0_*`, `G_sung20_*` | our gyroid F-2 placed in each paper's envelope (Osman, Moreno, Sung at 0 / −20 °C); `k` after the paper name (`G_osmank`) = k-ε | `tools/phase1/inverter/cfd_case_F.py` |
| `mod_<feed>_q<L/min>` | full module, same dies and flow: `par` parallel gyroid, `jet`, `jetc` (jet with cleared column, **selected**), `pins` (design A), `sung` (Sung-type slots) | `tools/phase1/inverter/cfd_case_module.py` |
| `leekim_<pins\|gyroid>_q<ml/min>` | Lee & Kim 2024 manifold micro-cooler reproduction | `tools/phase1/inverter/cfd_case_leekim.py` |
| `moreno_q<L/min>_<device\|ch1\|unitcell>` | Moreno 2022 TPEL slot jet on straight fins | `tools/phase1/inverter/cfd_case_moreno.py` |
| `osman_q<cm³/s ×100>_<sst\|keps\|lam>` | Osman 2024 jet on elliptic pins (617 = 6.17 cm³/s) | `tools/phase1/inverter/cfd_case_osman.py` |
| `sung_*`, `sungf_*`, `sungd1_*`, `sungd1n8_*` | Sung & Mudawar 2008 hybrid jet/microchannel; `f` = wall-refined mesh, `d1` = 1 mm jets, `n8` = 8 jets; `q50` = 50 W/cm², `re900` = Re_jet | `tools/phase1/inverter/cfd_case_sung.py` |
| `you_v<m/s>_*` | You 2024 gyroid channel (water) | `tools/phase1/inverter/cfd_case_you.py` |

### battery/

| Name | What | Generator |
|---|---|---|
| `batt_P2`, `P4`, `R4`, `W4` (+ `g` gravity, `P2v` validation, `_coarse`) | one inter-cell gap, heat-flux walls: plain 2/4 mm, Zhao fins | `tools/phase1/battery/cfd_case_batt.py` |
| `batt_S2`, `batt_F2` | 2-D rippled wall (Suresh) and its flat reference | `tools/phase1/battery/cfd_case_batt_ripple.py` |
| `batt_cP2`, `cP4`, `cR4` | gap with the cell cores (anisotropic, same operating point) | `tools/phase1/battery/cfd_case_batt_cell.py` |
| `batt_CPA`, `batt_CPW` (`_f919` = FF 0.919) | cold-plate baseline, AC-110 / water-glycol | `tools/phase1/battery/cfd_case_batt_plate.py` |
| `batt_row2d` | 2-D row manifold, validates `calc/phase1/battery/batt_manifold.py` | `tools/phase1/battery/cfd_case_batt_row2d.py` |
| `batt_sb2_<gap\|plate\|row2d>_fc` | BYD Short Blade 2.0, 4.8 C fast charge (transient 600 s) | `tools/phase1/battery/cfd_case_batt_sb2.py` |

### inverter_deprecated/

| Name | What | Generator |
|---|---|---|
| `A_pinbank_m0`/`m1` (+ `_sst`, `_tr`), `A_ellip2/3_m0` | design A pin bank, isothermal pins (m0/m1 = mesh level; ellip = elliptic a/b) | `tools/phase1/inverter_deprecated/cfd_case_A.py`, `tools/phase1/inverter_deprecated/cfd_case_A_checks.py` |
| `A_cht_m0`, `A_cht_m0_iso` | design A conjugate: real Cu / isothermal pins | `tools/phase1/inverter_deprecated/cfd_case_A_cht.py` |
| `C1_cht_m0` | C1 round jet on Cu pins in AC-110 (D43) | `tools/phase1/inverter_deprecated/cfd_case_C1.py` |
| `E3_liq_H4`, `E3_liq_H6` | E3 slot flow, liquid side, 4 / 6 mm pins | `tools/phase1/inverter_deprecated/cfd_case_E3.py` |
| `*_run.log` | Phase 1 run logs | none |

## Common suffixes

`_c24`, `_c28`, `_c36` = cells per gyroid unit cell (mesh fineness) · `_dx067` = 0.067 mm base cell · `_sst` / `_keps` /
`_lam` = turbulence model · `_ti15` = 15 % inlet turbulence · `_jets3` = 3 jet slots · `_phi_off0.8-0.9` = more open
lattice away from the dies · `q…` = flow or heat flux as in the paper's own unit.

The remote machines (`~/thermocfd/` on the local server and the desktop) stay flat: same case names, no topic folders.
Desktop runs take the remote from the environment: `export CFD_REMOTE=user@host` (ssh login) and optionally
`CFD_REMOTE_DIR` (case folder there, default `thermocfd`); used by `dispatch*.sh` and the figure scripts below.
In the paths below, `<server>` is the project server (the host of the git remote) and `<user>` your login on it.

**12-05:** the desktop's `~/thermocfd/` (33 GB, full decomposed fields + figure VTK slices of the Phase 1 cases) was moved to
`<server>:/data/thermocfd_desktop/` (1 TB drive, checksum-verified) and deleted locally; on 12-16 it was merged into `<server>:/data/thermoproject/cfd_desktop/<topic>/<case>/` (queue scripts in `queue_scripts/`). The figure scripts that read
`$CFD_REMOTE_DIR/<case>` (`tools/phase1/inverter/make_case_figs.py`, `make_iso_fig.py`, `make_stack_fig.py`) need the case
copied back first: `rsync -a <user>@<server>:/data/thermoproject/cfd_desktop/<topic>/<case> ~/thermocfd/`. New desktop dispatches
recreate `~/thermocfd/` as before.

**12-05:** the untracked (git-ignored) part of this desktop's `cfd/` (6.2 GB: meshes, decomposed/time-step fields,
figure VTKs) was moved to `<server>:/data/thermoproject/cfd_desktop/` with the same `<topic>/<case>/` layout
(checksum-verified, 12 377 files) and removed locally with `git clean -fdX cfd`. Restore a case with
`rsync -a <user>@<server>:/data/thermoproject/cfd_desktop/<topic>/<case>/ cfd/<topic>/<case>/`; tracked set-up,
logs and postProcessing stayed in place.
