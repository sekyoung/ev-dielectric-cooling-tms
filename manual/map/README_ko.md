# 프로젝트 지도 (2026-12-18)

서로 연결된 대화형 다이어그램 네 개로, 무엇이 무엇을 입력으로 받는지 보여 준다. 먼저 `overview_ko.html`을 연다. 이 파일의 노드에서 나머지 다이어그램으로 이동할 수 있다.

| 파일 | 내용 |
|---|---|
| `overview_ko.html` | 프로젝트 전체를 한 화면에: refs/와 Phase 1 결과 → 부품 모델 → 통합 루프 → 후속 점검 → 결과 → 그림 → 최종 보고서(영문/한글)와 매뉴얼 노트북. Phase 1 기록과 팀 브리프 슬라이드는 RECORD로 표시한다. |
| `calc_chain_ko.html` | `calc/phase2/run_all.sh` 순서의 현행 Phase 2 체인: 입력에서 적합, `component_models.json`, `loop_model.json`, 후속 스크립트를 거쳐 그림까지. 비슷한 스크립트는 묶었다(모델 스크립트 8개, 보수성 + 요약, 그림 스크립트 5개). |
| `folders_ko.html` | 저장소 폴더 트리. 각 폴더를 LIVE, RECORD, DATA로 표시한다. 기록 가지는 접힌 채로 시작한다. |
| `report_map_ko.html` | 최종 보고서 00–15절과 부록 A–H를 질문별로 묶고, "바탕으로 함" 화살표와 읽기 경로 세 가지(10분, 30분, 전체)를 보인다. |

부록 문자는 보고서를 따른다: G = 시스템 모델(`H_system_models.tex`), H = 설계 이력(`G_history_repro.tex`).

## 다시 만들기

1. `.venv/bin/python tools/make_project_map.py`가 `project_graph.json`(사실 자료)을 다시 만든다.
2. 구조가 바뀌었으면 `manual/map/.archify/<type>-<name>-*/candidate.json`의 후보를 고친다. 한글판 후보는 `manual/map/.archify/<name>_ko-*/candidate.json`이다.
3. 각각에 대해: `node ~/.claude/skills/archify/bin/archify.mjs finalize <architecture|dataflow|tree|architecture> <candidate.json> manual/map/<name>.html --repo-root . --quality showcase --json`
   (overview: architecture, calc_chain: dataflow, folders: tree, report_map: architecture; 한글판은 출력 이름에 `_ko`를 붙인다). 소스 인용은 커밋 `7da82674`에 고정되어 있다. 이후 커밋이 있으면 `meta.repository.revision`과 줄 범위를 갱신한다.

후보는 그래프에서 생성하지 않고 직접 작성하므로 새 스크립트나 폴더는 후보에 직접 추가해야 한다. `report_trace_ko.md`는 1단계에서 생성한다(영문판 `report_trace.md`도 마찬가지이다). 브라우저 검사에는 Chrome이나 Chromium이 필요하다(`ARCHIFY_CHROME=<path>`).
