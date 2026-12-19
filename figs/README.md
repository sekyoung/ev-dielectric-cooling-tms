# figs/: 공용 보고서 그림

폴더 규칙: `figs/`는 `calc/`, `tools/`, `results/`처럼 보고서 트리를 따른다: `phase1/<part>/`,
`phase2/total_design/`, `team_brief/`(슬라이드 전용 그림). 그림은 그것을 쓰는 스크립트의 폴더에 두며,
`tools/<같은 경로>/make_*.py`로 다시 만든다(`fig20`–`fig22`: `tools/make_tikz_figs.py`). LaTeX가 `\graphicspath`로
그림을 찾으므로 기본 파일명은 유일해야 한다.

`external/`: 제3자 논문에서 잘라낸 그림(Wang 2025, `ext_wang2025_*`)으로, 우리 작업이 아니며 생성 스크립트도 없다.
공개 전에 출처를 밝히고 재사용 권한을 확인한다.
