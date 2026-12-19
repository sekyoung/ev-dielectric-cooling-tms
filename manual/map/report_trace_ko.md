# 보고서 추적 (tools/make_project_map.py가 생성함, 직접 고치지 말 것)

report/final_report의 절마다, 그 절에서 언급하는 결과 파일과 수록한 그림, 이를 만드는 스크립트를 보인다.
이 스크립트나 입력이 바뀌면 해당 절은 최신 내용이 아니게 된다.

| 절 | 사용 | 생성 스크립트 |
|---|---|---|
| 03_architecture | `fig27_td_loop_pid.png` | `make_td_pid_fig.py` |
|  | `td_loop.png` | `make_td_loop_fig.py` |
|  | `loop_model.json` | `loop_model.py` |
| 03a_inverter | `fig23_jetc_views.png` | `make_jetc_views_fig.py` |
|  | `cfd_finalists.json` | `cfd_finalists_matrix.py` |
|  | `model_conservatism.json` | `model_conservatism.py` |
|  | `loop_model.json` | `loop_model.py` |
| 03b_battery | `fig26_battery_benchmark.png` | `make_batt_benchmark_fig.py` |
|  | `batt_inlet_compare.png` | `make_inlet_redesign_fig.py` |
|  | `batt_sb2_final_thermal.png` | `make_batt_sb2_figs.py` |
|  | `batt_sb2_p150_thermal.png` | `make_batt_sb2_figs.py` |
|  | `sb2_row_geometry.png` | `make_sb2_row_geometry_fig.py` |
|  | `batt_inlet_search.json` | `batt_inlet_search.py` |
|  | `batt_manifold_holes.json` | `batt_manifold_holes.py` |
|  | `batt_manifold_sb2.json` | `batt_manifold_sb2.py` |
|  | `cfd_batt_sb2.json` | `cfd_batt_sb2_post.py` |
|  | `cfd_batt_spread.json` | `cfd_batt_spread_post.py` |
|  | `loop_model.json` | `loop_model.py` |
| 04_heat_loads | `sens_AE_fd.json` | `sens_AE_fd.py` |
|  | `loop_model.json` | `loop_model.py` |
|  | `open_items_model.json` | `open_items_model.py` |
|  | `sensitivities_model.json` | `sensitivities_model.py` |
| 05_loop_model | `loop_model.json` | `loop_model.py` |
| 06_pressure_pumps | `model_conservatism.json` | `model_conservatism.py` |
|  | `loop_model.json` | `loop_model.py` |
| 08_p150 | `p150_duration_model.json` | `p150_duration_model.py` |
| 09_power_chain | `sensitivities_model.json` | `sensitivities_model.py` |
| 10_error | `model_conservatism.json` | `model_conservatism.py` |
|  | `p150_duration_model.json` | `p150_duration_model.py` |
| 11_cold_start | `coldstart_model.json` | `coldstart_model.py` |
| 12_materials | `reliability_model.json` | `reliability_model.py` |
| A_separate_loop | `td_separate.png` | `make_separate_pid_fig.py` |
|  | `flowpath_model.json` | `flowpath_model.py` |
|  | `separate_model.json` | `separate_model.py` |
| B_flow_paths | `flowpath_model.json` | `flowpath_model.py` |
|  | `flowpath_model_dT15.json` | 저장값 / 추적 안 됨 |
| C_inverter_selection | `fig24_pkgE_basis.png` | `make_pkgE_basis_fig.py` |
|  | `fig25_inverter_benchmark.png` | `make_benchmark_fig.py` |
|  | `fig2_candidates.png` | `make_figs.py` |
|  | `mod_jetc_q3.33_iso.png` | 저장값 / 추적 안 됨 |
|  | `ae_gap_check.json` | `ae_gap_check.py` |
|  | `benchmark_inverter.json` | `benchmark_inverter.py` |
|  | `cfd_finalists.json` | `cfd_finalists_matrix.py` |
|  | `cfd_module.json` | `cfd_module_post.py` |
|  | `inv_basis_check.json` | `inv_basis_check.py` |
|  | `final_matrix.json` | `final_matrix.py` |
|  | `phase15_twophase.json` | `phase15_twophase.py` |
| D_inverter_cfd | `mod_jetc_q3.33_die_xz.png` | 저장값 / 추적 안 됨 |
|  | `mod_pins_q3.33_die_xz.png` | 저장값 / 추적 안 됨 |
|  | `cfd_F.json` | `cfd_F_post.py` |
|  | `cfd_module.json` | `cfd_module_post.py` |
|  | `sens_AE_fd.json` | `sens_AE_fd.py` |
|  | `loop_model.json` | `loop_model.py` |
| E_battery_design | `gap_spread.png` | `make_gap_spread_fig.py` |
|  | `gap_spread_cfd.png` | `make_gap_spread_cfd_fig.py` |
|  | `inlet_redesign.png` | `make_inlet_redesign_fig.py` |
|  | `batt_inlet_search.json` | `batt_inlet_search.py` |
|  | `batt_manifold_costmfg.json` | `batt_manifold_costmfg.py` |
|  | `batt_manifold_holes.json` | `batt_manifold_holes.py` |
|  | `batt_manifold_sb2.json` | `batt_manifold_sb2.py` |
|  | `batt_return_collector.json` | `batt_return_collector.py` |
|  | `benchmark_battery.json` | `benchmark_battery.py` |
|  | `cfd_batt_spread.json` | `cfd_batt_spread_post.py` |
|  | `fastcharge_cells.json` | `fastcharge_cells.py` |
|  | `gap_spread_model.json` | `gap_spread_model.py` |
|  | `loop_model.json` | `loop_model.py` |
| F_component_models | `cm_validation.png` | `make_component_fit_figs.py` |
|  | `sens_AE_fd.json` | `sens_AE_fd.py` |
|  | `component_models.json` | `component_models.py` |
|  | `family_priors.json` | `family_priors.py` |
|  | `model_conservatism.json` | `model_conservatism.py` |
|  | `open_items_model.json` | `open_items_model.py` |
| H_system_models | `model_conservatism.json` | `model_conservatism.py` |
|  | `loop_model.json` | `loop_model.py` |
|  | `p150_duration_model.json` | `p150_duration_model.py` |
|  | `reliability_model.json` | `reliability_model.py` |
|  | `sensitivities_model.json` | `sensitivities_model.py` |
