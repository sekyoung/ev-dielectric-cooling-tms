# 해석 및 코딩 매뉴얼


이 매뉴얼을 PDF로 빌드하려면(저장소 루트에서): `.venv/bin/python manual/build_manual.py ko`

이 매뉴얼은 파일을 여는 단계부터 해석을 끝까지 재현하는 단계까지 순서대로 안내한다. 환경 구성(§1), 계산 체인 재실행(§2), CFD 재실행 또는 확인(§3), 보고서 재빌드(§4), 제출 압축 파일의 구성(§5)을 차례로 다룬다. 모든 명령은 저장소 루트에서 실행한다. 먼저 전체를 보려면 `manual/map/overview_ko.html`(프로젝트 지도: 무엇이 무엇을 입력으로 받는가)과 `manual/map/report_trace_ko.md`(보고서 각 절이 쓰는 수치와 그림을 어느 스크립트가 만드는가)를 연다. `manual/notebooks/`의 노트북 다섯 개가 해석의 출발점이다. 각 노트북은 해당 단계의 모델과 CFD 설정(식, 표)을 담고, 그 단계의 스크립트, 입력, 결과, 케이스 사전, 그림을 연결해 실행하거나 불러온다. 저장된 출력(과 `.html` 내보내기)이 있어 실행하지 않고도 읽을 수 있다.

## 1 환경

Windows에서는 먼저 WSL2를 구성한다: [windows_setup_ko.md](windows_setup_ko.md) 참조.

모든 작업은 `.devcontainer/`에 정의한 컨테이너 하나에서 실행한다.

| 구성 | 내용 |
|---|---|
| `Dockerfile` | `FROM docker.io/opencfd/openfoam-default:2406`(OpenFOAM v2406), `uv`로 설치한 Python 3.14, TeX Live(`xelatex`, `latexmk`), 한글 본문용 Noto CJK 및 UnBatang 글꼴, `poppler-utils` |
| 사용자 | `sudofoam`(OpenFOAM 이미지의 사용자) |
| `devcontainer.json` | 생성 후 `python3.14 -m venv .venv`를 실행하고 `requirements.txt`와 `manual/requirements-notebooks.txt`(Jupyter)를 `.venv`에 설치한다 |

**여는 방법.**

- VS Code: 저장소 폴더를 열고 "Dev Containers: Reopen in Container"를 선택한다.
- GitHub Codespaces: 저장소에서 "Code → Codespaces → New codespace"를 선택한다.
- Coder: 이 `.devcontainer`를 쓰는 템플릿으로 워크스페이스를 만든다.
- 편집기 없이 podman이나 docker만 쓸 때:

```bash
podman build -t thermoproject-dev .devcontainer
podman run --rm -it --entrypoint "" --security-opt label=disable --userns=keep-id:uid=1001,gid=1001 \
    -u sudofoam -v "$PWD":/w -w /w thermoproject-dev bash
python3.14 -m venv .venv && .venv/bin/pip install -r requirements.txt -r manual/requirements-notebooks.txt   # first time only
```

(`docker`도 같지만 `--userns`는 쓰지 않는다.)

**컨테이너 없이 직접 설치**(`README.md`의 "Setup"; 공개 README의 "Reproduce"):

```bash
python3.14 -m venv .venv            # developed with Python 3.14.8
.venv/bin/pip install -r requirements.txt
```

LaTeX에는 `xelatex`와 `latexmk`가 있는 TeX Live와 글꼴 Noto Sans CJK KR(한글 본문)이 필요하다. CFD에는 OpenFOAM v2406(podman 이미지 `docker.io/opencfd/openfoam-default:2406`)이 필요하다. §2의 맞춤에는 `pdfimages`(poppler-utils)도 필요하다.

**검증 결과.** 컨테이너에서 저장된 부품 적합값을 쓰면 `bash calc/phase2/run_all.sh`가 `results/phase2/*.json`을 부동소수점 끝자리 오차 수준(상대 차이 1e-6 미만)까지 재현한다. OpenFOAM `icoFoam` 캐비티 튜토리얼도 실행된다. 노트북 다섯 개의 저장된 출력은 `refs/`가 있는 상태에서 만들었으므로 적합 단계를 실행한 결과이다. 공개판처럼 `refs/datasheets`가 없으면 적합 단계는 안내 메시지를 출력하고 건너뛴다. OpenFOAM이나 솔버 출력이 필요한 CFD 셀(노트북 04, 05)도 건너뛴다.

설치를 확인한다:

```bash
.venv/bin/python -c "import numpy, scipy, CoolProp; print('python ok')"
source /usr/lib/openfoam/openfoam2406/etc/bashrc && icoFoam -help | head -3
```

## 2 계산 체인

Phase 2 체인은 `calc/phase2/run_all.sh`이다. 각 스크립트가 앞선 스크립트의 JSON을 읽으므로 순서를 지켜야 한다. 전체를 한 번에 실행하거나, 단계 묶음마다 노트북을 하나씩 실행한다.

```bash
bash calc/phase2/run_all.sh            # whole chain, about 2 minutes without the fits
```

`run_all.sh`는 `loop_model.json`의 모든 운전 케이스에 실현 가능한 설계가 있는지 확인한 뒤 마지막에 `tools/check_report_numbers.py`를 실행한다. 이 스크립트는 보고서가 인용하는 모든 수치를 결과 파일과 대조한다.

경로는 다음과 같다. 스크립트는 `calc/phase2/`(15단계는 `calc/phase1/`), 결과는 `results/phase2/`, 그림 도구는 `tools/phase2/`에 있다. NB는 노트북이다.

1. `component_remodel/digitise_concentric200.py`: 데이터시트 이미지에서 Concentric 200 펌프의 유량–Δp 선도를 읽는다. `component_remodel/concentric200_chart.json`을 쓴다. 그림: 없음(2단계가 읽는다). NB 01.
2. `component_remodel/component_models.py`: 선정 부품의 등가 모델(모터, 펌프, 칠러, 라디에이터, 배터리 발열, 인버터)을 적합한다. `component_remodel/component_models.json`을 쓴다. 그림: `tools/phase2/component_remodel/make_component_fit_figs.py` → `cm_validation.png`. NB 01.
3. `component_remodel/family_priors.py`: 데이터시트 하나가 밝히지 않는 값을 제품군이나 물리로 예측하고, 하나씩 빼고 검증(leave-one-out)한다. `component_remodel/family_priors.json`을 쓴다. 그림: `make_family_figs.py` → `fp_family.png`. NB 01.
4. `total_design/loop_model.py`: 케이스 6개에 대해 통합 AC-110 루프(인버터, 모터, 배터리, 라디에이터, 칠러)의 열수지, Δp, 펌프와 칠러 부하, 분배율을 계산한다. `total_design/loop_model.json`을 쓴다. 그림: `tools/phase2/total_design/make_td_loop_fig.py` → `td_loop.png`; `make_td_pid_fig.py` → `fig27_td_loop_pid.png`. NB 02.
5. `total_design/separate_model.py`: 같은 모델로 계산한 분리 루프 기준안(보조 동력, 부품, 질량). `total_design/separate_model.json`을 쓴다. 그림: `make_separate_pid_fig.py` → `td_separate.png`. NB 02.
6. `total_design/p150_duration_model.py`: 150 kW를 유지할 수 있는 시간(2절점 과도 해석). `total_design/p150_duration_model.json`을 쓴다. 그림: 없음. NB 03.
7. `total_design/coldstart_model.py`: −20 °C에서의 워밍업. `total_design/coldstart_model.json`을 쓴다. 그림: 없음. NB 03.
8. `total_design/open_items_model.py`: 칠러 간극 변형, 펌프 배제 용적, 급속 충전 열, 배관 경로. `total_design/open_items_model.json`을 쓴다. 그림: 없음. NB 03.
9. `total_design/flowpath_model.py`(기본값과 `DT_BAT_MAX=15`로 두 번 실행): 직렬, 병렬, 혼합 유로. `total_design/flowpath_model.json`, `flowpath_model_dT15.json`을 쓴다. 그림: 없음. NB 03.
10. `total_design/reliability_model.py`: 단일 고장 점검(칠러, 팬, 부스트 펌프, 분배 밸브). `total_design/reliability_model.json`을 쓴다. 그림: 없음. NB 03.
11. `total_design/inverter_manifold_model.py`: 다이 슬롯 18개의 유량 편차와 그에 따른 T_j 증가. `total_design/inverter_manifold_model.json`을 쓴다. 그림: 없음. NB 03.
12. `total_design/sensitivities_model.py`: 축 동력, 응축기 예열, 칠러 점도 법칙, 모터 속도, HV 배선. `total_design/sensitivities_model.json`을 쓴다. 그림: 없음. NB 03.
13. `component_remodel/model_conservatism.py`: 각 모델이 보수적인지 점검하고, 모든 모델을 비관적으로 둔 전체 루프를 계산한다. `component_remodel/model_conservatism.json`을 쓴다. 그림: `make_component_fit_figs.py`가 읽는다. NB 01.
14. `component_remodel/model_summary.py`: 열 경로 UA와 적합한 모든 매개변수의 적합 점수(RMSE, NRMSE, 최대 오차, R²). `component_remodel/model_summary.json`을 쓴다. 그림: 없음. NB 01.
15. `calc/phase1/battery/benchmark_battery.py`: 배터리 냉각과 산업용 냉각판 비교(`loop_model.json`을 읽는다). `results/phase1/battery/benchmark_battery.json`을 쓴다. 그림: 없음. NB 03.

**`refs/`에 대해.** `refs/`의 제3자 논문과 데이터시트는 제출 압축 파일에 재배포하지 않는다. `run_all.sh`는 `refs/datasheets`가 없는 것을 감지해 1–3, 13, 14단계를 건너뛴다. 이때 `results/phase2/component_remodel/`에 저장된 적합값을 쓰고, 4–12단계와 15단계는 저장된 결과를 재현한다. 노트북도 같게 동작한다. `refs/`가 있으면 1–3단계가 모델을 다시 적합한다. 다시 적합한 결과는 저장된 값과 약 0.2–1 % 이내로 일치하지만(배터리 적합 매개변수와 이에 의존하는 양 기준), 끝자리까지 같지는 않다.

**모델 설정.** 이 단계들의 식, 설정 표, 적합 점수는 노트북에 있다. 부품 모델과 적합은 노트북 01, 정상 상태 루프와 소형 부품은 02, 과도 해석, 냉간 시동, 인버터 매니폴드, 미결 항목, 보조 점검은 03에서 다룬다.

노트북(`manual/notebooks/`): `01_component_models_ko.ipynb`(1–3, 13, 14단계), `02_loop_model_ko.ipynb`(4–5), `03_checks_and_transients_ko.ipynb`(6–12, 15와 실현 가능성 점검). 핵심 스크립트(`component_models.py`, `loop_model.py`, `gap_spread_model.py`와 보여 주는 모든 그림을 그리는 스크립트)는 노트북에 단계별 풀이로 들어 있다. 코드는 셀로 나누되 `.py` 파일과 같게 두고, 셀 사이에 설명과 식을 넣었다. 셀을 실행하면 스크립트가 실행된다. `.venv/bin/python manual/check_notebook_code.py`로 셀이 파일과 여전히 일치하는지 확인한다. VS Code(Jupyter 확장)에서 열거나 `.venv/bin/jupyter nbconvert --to notebook --execute --inplace manual/notebooks/0*_ko.ipynb`로 실행한다. 노트북을 실행하면 그 노트북이 의존하는 결과 JSON과 그림을 다시 쓴다.

## 3 CFD 케이스

케이스는 `cfd/<topic>/<case>/`에 있으며, 폴더는 케이스 이름의 접두어로 정한다(`cfd/README.md`가 모든 케이스군과 그 생성기를 나열한다).

| 폴더 | 입력처 | 케이스 |
|---|---|---|
| `cfd/inverter/` | 인버터 보고서, 노트북 04 | 자이로이드 F, 모듈 비교 `mod_*`(선정 `mod_jetc_*`), 논문 형상 안의 자이로이드 `G_*`, 논문 재현 |
| `cfd/battery/` | 배터리 노트, 노트북 05 | 침지 간극, 냉각판 기준안, 열 매니폴드, SB 2.0 급속 충전 |
| `cfd/inverter_deprecated/` | Phase 1 인버터 기록 | 설계 A 핀 뱅크, C1 핀 위 제트, E3 슬롯 |

모터, 펌프, 냉각, 총괄 설계에는 CFD가 없다(`calc/`의 1-D 모델).

**압축 파일에 있는 것과 없는 것.**

| 압축 파일에 있음 | 압축 파일에 없음(크고 재생성 가능) |
|---|---|
| `case_meta.json`(형상, 유체 물성, 경계 조건, 생성기; **먼저 읽을 것**) | `constant/polyMesh`, `constant/*/polyMesh`, `*.stl`(격자) |
| `Allrun` / `Allsolve`, `run_podman.sh` / `solve_podman.sh` | `0/`, `<time>/`, `processor*/`(장과 분해 실행) |
| `system/`, `constant/` 사전, `0.orig/` | |
| `log.*`, `run.out`(격자와 솔버 로그) | |
| `postProcessing/`(T, Δp, 열유속, 프로브) | |

**케이스 실행.** `Allrun`은 컨테이너에서 그대로 동작하며 OpenFOAM 2406을 스스로 불러온다. 노트북 도우미 `cfd_run()`은 아직 실행하지 않은 케이스를 알리기만 한다. `CFD_START=1`을 설정하고 OpenFOAM(또는 이미지가 있는 podman)을 쓸 수 있을 때만 `Allrun`을 시작한다. 격자를 만들고 해석하는 명령은 다음과 같다:

```bash
cd cfd/inverter/mod_jetc_q3.33_c24_qdie47.32_tin37.6_viscvar     # loop-point case, about 5100 s on 6 ranks
NP=16 ./Allrun        # NP = number of cores
```

격자는 케이스 사전에서 다시 만든다. `case_meta.json`에 적힌 Python 생성기(`tools/phase1/*/cfd_case_*.py`)가 케이스 폴더를 처음부터 쓴다. 이미 설정이 있는 케이스에는 생성기가 쓰기를 거부한다. 저장된 설정이 실제로 실행된 것이고 그 뒤 일부 생성기가 바뀌었기 때문이다. 덮어쓰려면 `CFD_OVERWRITE=1`을 설정한다. 이 경우 저장된 결과는 새 설정과 더 이상 일치하지 않는다. 케이스 하나가 코어 16개에서 몇 시간 걸리고 연구 전체는 약 168개 로그, 약 160 h의 CFD이므로, 전부 다시 돌리지 말고 케이스 하나만 돌리는 것이 좋다. `cfd/dispatch*.sh`(저자들의 다중 머신 대기열)는 실행하지 않는다.

**후처리.** 스크립트가 `postProcessing/`과 로그를 읽어 `results/phase1/<part>/cfd_*.json`을 쓰고, 보고서 표는 이 결과로 만든다. 솔버를 실행할 필요는 없다:

```bash
ls calc/phase1/*/cfd_*post*.py
.venv/bin/python calc/phase1/inverter/cfd_module_post.py     # example: module comparison → results/phase1/inverter/cfd_module.json
```

| 스크립트(`calc/phase1/…`) | 결과(`results/phase1/…`) |
|---|---|
| `battery/cfd_batt_post.py` | `battery/cfd_batt.json` |
| `battery/cfd_batt_plate_post.py` | `battery/cfd_batt_plate.json` |
| `battery/cfd_batt_sameop_post.py` | `battery/cfd_batt_sameop.json` |
| `battery/cfd_batt_sb2_post.py` | `battery/cfd_batt_sb2.json`(이전 git 커밋과 비교하므로 git 이력이 필요하며, 압축 파일에서는 건너뜀) |
| `battery/cfd_batt_spread_post.py` | `battery/cfd_batt_spread.json`(장 데이터가 필요하나 압축 파일에는 없음; 저장된 JSON을 사용) |
| `inverter/cfd_F_post.py`(약 2 min) | `inverter/cfd_F.json` |
| `inverter/cfd_leekim_post.py`, `cfd_module_post.py`, `cfd_repro_post.py`, `cfd_sung_post.py`, `cfd_you_post.py` | `inverter/cfd_leekim.json`, `cfd_module.json`, `cfd_repro.json`, `cfd_sung.json`, `cfd_you.json` |
| `inverter_deprecated/cfd_C1_post.py`, `cfd_E3_post.py` | `inverter_deprecated/cfd_C1.json`, `cfd_E3.json` |

노트북 `04_inverter_cfd_ko.ipynb`(§10)와 `05_battery_ko.ipynb`(§10)가 이 스크립트를 실행해 핵심 수치를 출력한다(13개 중 11개는 압축 파일에서 실행된다). 저장된 케이스의 설정 표(셀 수, 비직교성, 경계 조건, 물성, 솔버, 해석 시간)는 `tools/cfd_case_cards.py`가 케이스 파일에서 생성한다(한 케이스는 `--md <case>`, `--json` → `results/cfd_case_cards.json`, 자체 점검 `--check`). 노트북 04 §11과 05 §11이 이를 보여 준다.

설정(지배 방정식, 형상, 격자, 경계 조건, 수치 기법, 수렴, 시행 기록)은 인버터는 노트북 04, 배터리는 노트북 05에 있다. 노트북 05는 배터리 네트워크, 2-D 과도, Hele-Shaw 모델도 실행한다. 노트북 04 §1은 격자 하나를 다시 만들어 검사하는 것으로 파이프라인을 시험한다.

## 4 보고서 빌드

`report/final_report/`에서:

```bash
cd report/final_report
latexmk -xelatex report_ko.tex       # Korean edition
latexmk -xelatex report.tex          # English report
```

한글판은 HCR Batang 글꼴이 설치되어 있으면 이를 쓰고, 없으면 UnBatang(컨테이너에 설치됨)을 쓴다.

부품 노트(Typst, `report/phase1/`과 `report/phase2/` 아래 구성품마다 작업 파일 하나):

```bash
.venv/bin/python tools/build_notes.py                                   # all
.venv/bin/python tools/build_notes.py report/phase2/total_design/total_design_notes.typ   # one file
```

그림은 `tools/**/make_*.py` 스크립트가 `results/`에서 다시 만들어 `figs/`와 `report/phase2/`에 둔다(§2).

## 5 제출 파일

항목 2(원본 해석 및 설계 파일 전부)는 아래 저장소 내용을 담은 zip 하나다.

| 폴더 | 내용 |
|---|---|
| `calc/` | Python 계산 모듈(Phase 2 체인은 `calc/phase2/`의 `run_all.sh`; Phase 1 스크립트와 CFD 후처리는 `calc/phase1/`) |
| `tools/` | 그림, 케이스 생성기, 빌드 스크립트(`make_*.py`, `cfd_case_*.py`, `build_notes.py`) |
| `results/` | `calc/`가 쓴 모든 결과 JSON과 실행 로그 |
| `cfd/` | 케이스 사전(`system/`, `constant/`, `0.orig/`), 실행 스크립트, `case_meta.json`, 솔버와 격자 로그, `postProcessing/` |
| `report/` | 보고서 원본: `report/final_report/`의 LaTeX, 부품별 Typst 노트, 그림 잘라낸 것 |
| `figs/` | PNG 형식의 보고서 그림 |
| `md/` | 사용한 논문과 데이터시트의 Markdown 텍스트 |
| `.devcontainer/`, `requirements.txt` | 환경(§1) |
| `manual/` | 이 매뉴얼(`manual_ko.md`, `manual_ko.pdf`)과 저장된 출력 및 HTML 내보내기가 있는 노트북 다섯 개 |
| 최상위 | `README.md`, `steps.md`(결정 기록), (`log.md`, `todo.md`, `request.md`는 내부 기록이라 공개하지 않음) |

**제외한 것과 이유.**

| 제외 | 이유 |
|---|---|
| CFD 격자와 장(`polyMesh`, `<time>/`, `processor*/`, `*.stl`, 그림용 VTK) | 수십 GB; `Allrun`과 생성기로 다시 만든다(§3) |
| 빌드된 PDF(보고서, 노트)와 LaTeX 빌드 파일 | §4로 다시 만든다; 최종 PDF는 따로 제출한다 |
| `refs/`의 제3자 논문과 데이터시트 | 저작권; `md/`에 텍스트 추출본이 있고 `refs_priority.md`가 목록을 준다 |
| 그림의 SVG 사본, `.venv/` | 다시 만들 수 있음 |

**CAD 파일.** 저장소에는 CAD 파일이 없다(`git ls-files | grep -iE '\.(step|stp|stl|iges|igs|f3d|sldprt|dxf)$'`가 아무것도 반환하지 않는다). 형상은 `tools/phase1/*/cfd_case_*.py`의 케이스 생성기가 매개변수에서 만든다. 따라서 생성기가 CFD 형상의 설계 파일이며, 생성기가 만든 격자는 위 표와 같이 제외했다. STL 표면은 릴리스 첨부 파일 `cfd_geometry.tar.xz`로 배포한다(`.venv/bin/python tools/cfd_geometry.py restore cfd_geometry.tar.xz`, 체크섬은 `cfd/geometry.json`). 노트북 04–05의 `cfd_run()`은 형상이 있을 때만 케이스를 시작하고, 없으면 복원 방법을 알려 주거나 저장된 결과를 쓴다고 출력한다.
