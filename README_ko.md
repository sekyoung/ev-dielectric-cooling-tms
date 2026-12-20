# 전기차 전력반도체의 절연 냉각유체 직접 냉각과 통합 열관리 루프

[English](README.md) · **한국어**

열시스템 디자인 기말 프로젝트, 2026년 가을학기.

절연 냉각유체 하나(AmpCool AC-110)로 SiC 인버터 스위치, 구동 모터(분사 냉각), 침지 냉각 배터리를 공유 루프 하나에서
냉각하고, 분리 루프 기준안과 비교한다.

- **보고서:** `report/final_report/report_ko.tex` + `sections_ko/`
- **English edition:** [`README.md`](README.md). 한국어 파일은 모두 영어 파일 옆에 `_ko`를 붙여 두었다
  (보고서 `report_ko.tex` + `sections_ko/`, 설계 기록, 용어집, 매뉴얼, 노트북, 프로젝트 지도). 코드와 결과는 두 언어가 함께 쓴다
- **PDF:** [한국어](https://github.com/sekyoung/ev-dielectric-cooling-tms/releases/latest/download/report_ko.pdf) ·
  [English](https://github.com/sekyoung/ev-dielectric-cooling-tms/releases/latest/download/report.pdf)

PDF는 저장소에 넣지 않았다. 위 링크에서 내려받거나 "재현"의 마지막 줄로 빌드한다.

주요 결과(기본 부품 모델, 사이징점 100 kW / 외기 40 °C): 접합 온도 77 °C(모델값), 보조 동력 약 3.7 kW,
칠러 여유 8 %. 외기 25 °C와 40 °C의 모든 주행 케이스가 성립한다. 한계, 비관적 검사, 분리 루프 비교는 보고서에 있다.

읽는 순서: 보고서 → 재현 매뉴얼 `manual/manual_ko.md` → 계산 노트북 `manual/notebooks/0N_*_ko.ipynb`(HTML판 포함)
→ 프로젝트 지도 `manual/map/overview_ko.html`(계산 사슬, 폴더 구성, 보고서 지도로 이어짐).
코드와 코드 주석, `steps.md`, 부품별 작업 노트(Typst)는 영어로만 되어 있다.

## 구성

| 폴더 | 내용 |
|---|---|
| `calc/` | 계산 모듈 (`phase2/` = 최종 모델 기반 설계, `phase1/` = 부품 검토와 CFD 후처리) |
| `tools/` | 그림, 표, CFD 케이스 생성 스크립트 |
| `results/` | 보고서의 모든 표와 그림을 만드는 JSON 결과 |
| `cfd/` | OpenFOAM 케이스 설정 (`Allrun`, `system/`, 사전 파일, `case_meta.json`). 솔버 로그와 필드는 넣지 않았다 |
| `figs/`, `report/phase*/` | 그림과 부품별 작업 노트(Typst) |
| `report/final_report/` | 보고서 소스 |

## 재현

```bash
git clone https://github.com/sekyoung/ev-dielectric-cooling-tms && cd ev-dielectric-cooling-tms
python3.14 -m venv .venv && .venv/bin/pip install -r requirements.txt     # Python 3.14 (3.14.8에서 개발)
sh calc/phase2/run_all.sh                       # Phase 2 계산 전체, 데이터시트 기반 맞춤 없이 약 2분; results/phase2/**에 기록
(cd report/final_report && latexmk -xelatex report_ko.tex)
```

LaTeX: TeX Live(`xelatex`, `latexmk`, `biber`), 한글 글꼴 Noto Sans CJK KR.
CFD: OpenFOAM v2406 (`docker.io/opencfd/openfoam-default:2406`). 각 케이스는 `Allrun`으로 실행한다.
CFD와 시스템 모델 설정은 모두 보고서 부록 D, E, G, H에 있다.

## 포함하지 않은 것

CFD 형상: CFD 케이스의 STL 표면(1.6 GB, 서로 다른 형상 26개)은 git에 넣지 않고 릴리스 첨부 파일
[`cfd_geometry.tar.xz`](https://github.com/sekyoung/ev-dielectric-cooling-tms/releases/latest/download/cfd_geometry.tar.xz)(약 200 MB)로
배포한다. `.venv/bin/python tools/cfd_geometry.py restore cfd_geometry.tar.xz`로 복원한다. 모두 우리 케이스 생성기가 만든 것이다.
형상이 없는 케이스는 실행하지 않고(`tools/cfd_geometry.py status`) 저장된 결과를 쓴다.

논문, 데이터시트, 과제 안내문, 제품 사진, 제3자 자료에서 잘라 낸 그림은 저작권 때문에 재배포하지 않으며
`THIRD_PARTY_ko.md`에 목록이 있다. Phase 1 작업 노트의 CFD 이미지 갤러리도 용량 때문에 뺐다(보고서가 쓰는 세 장만 남김).
그래서 그 노트는 여기서 빌드되지 않는다. 모든 자료는 `report/final_report/refs.bib`에 인용되어 있다.
스크립트 다섯 개(`calc/phase2/component_remodel/`의 `digitise_concentric200.py`, `component_models.py`, `family_priors.py`,
`model_conservatism.py`, `model_summary.py`)는 데이터시트, 논문 또는 사진을 직접 읽는다. `refs/` 없이 실행하면
"not found: keeping the stored ….json"을 출력하고 끝나며, `run_all.sh`도 같은 방식으로 건너뛴다(결과는 `results/`에 있으므로
계산 사슬은 이들 없이 돈다). 노트북 04와 05는 OpenFOAM과 CFD 솔버 출력이 필요하지만 공개판에는 넣지 않았다.
해당 OpenFOAM 셀은 메시지를 출력하고 건너뛴다.

## 라이선스

코드: MIT (`LICENSE`). 보고서 본문과 자체 그림 및 결과: CC BY 4.0 (`LICENSES_ko.md`).
