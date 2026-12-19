// 통합 설계 (폐기된 프로토타입 기록, 한국어판; 2026-12-01 report/phase1/total_design_deprecated/로 이동) -- report/phase1/total_design_deprecated/total_design_deprecated_notes.typ 의 한국어 번역 (user 11-30 요청).
// 영문판이 원본이다. 수치·라벨·그림·표 구조는 영문판과 같고, 영문판이 바뀌면 이 파일도 함께 고친다.
// Build: .venv/bin/python tools/build_notes.py report/phase1/total_design_deprecated/total_design_deprecated_notes_ko.typ
// 구성: 1-3 현황/문헌/비교, 4 부품별 최종 결정(조립도 관점), 5 통합 루프, 6 저온 시동, 7 기록; 부록 A 분리형 기준안.
#set document(title: "통합 설계 작업 노트")
#set page(paper: "a4", margin: (x: 1.6cm, y: 1.8cm), numbering: "1 / 1",
  header: context { if counter(page).get().first() > 1 [#text(size: 7.5pt, fill: gray)[통합 설계 작업 노트 -- total_design_deprecated_notes_ko]] })
#set text(size: 10.5pt, lang: "ko", region: "kr", font: ("Libertinus Serif", "Noto Serif CJK KR"))
#set par(justify: true, leading: 0.78em, spacing: 1.05em)
#set list(spacing: 0.75em)
#show figure: set block(spacing: 1.3em)
#show figure.caption: set text(size: 9pt)
#set heading(numbering: "1.1", supplement: [§])
#show heading: set text(font: ("Libertinus Serif", "Noto Sans CJK KR"))
#show heading.where(level: 1, outlined: true): it => { pagebreak(weak: true); set text(size: 15pt); it; v(0.3em) }
#show heading.where(level: 2): set text(size: 12pt)
#show heading.where(level: 3): set text(size: 10.5pt)
#show heading.where(level: 4): it => block(above: 1.1em, below: 0.5em, text(size: 10.5pt, weight: "bold", fill: rgb("#1a3a5a"), it.body))
#show table: set text(size: 8.5pt)
#show table.cell: set align(left)
#show figure.where(kind: table): set block(breakable: true)
#show table.cell.where(y: 0): set text(weight: "bold")
#show table: set par(justify: false, leading: 0.5em)
#set table(inset: (x: 4pt, y: 3.5pt), stroke: 0.3pt + luma(160), fill: (_, y) => if y == 0 { luma(230) })
#show raw.where(block: false): it => text(font: "DejaVu Sans Mono", size: 0.92em, it.text.clusters().join(sym.zws))
#show raw.where(block: true): set text(size: 6.5pt)
#show link: set text(fill: rgb("#1a4f8a"))
#let note(body) = block(fill: luma(245), inset: 6pt, radius: 2pt, width: 100%, body)
#let tbd(body) = block(fill: rgb("#fff4e0"), stroke: 0.5pt + rgb("#d08a00"), inset: 6pt, radius: 2pt, width: 100%,
  [#text(weight: "bold", fill: rgb("#a06000"))[미정 -- 아직 설계하지 않음.] #body])
#let done(body) = block(fill: rgb("#e8f4ea"), stroke: 0.5pt + rgb("#2e7d32"), inset: 6pt, radius: 2pt, width: 100%,
  [#text(weight: "bold", fill: rgb("#1b5e20"))[결정.] #body])
#align(center)[#text(size: 17pt, weight: "bold")[통합 설계 (폐기된 프로토타입 기록): 배터리·인버터·모터를 하나의 AC-110 루프로] \
  #text(size: 9pt, fill: gray)[`report/phase1/total_design_deprecated/total_design_deprecated_notes_ko.typ` (영문판 `total_design_deprecated_notes.typ`의 한국어판), `tools/build_notes.py`로 빌드. 최종 수정 2026-11-30 (V3·V2·V5 선정 D70--D72, 급속충전 2트랙 D73, 터보 지속시간 D74, 시제품 단계 종료 검토 D75).]]
#v(0.5em)
#outline(depth: 2, indent: auto, title: [목차])

= 통합 설계의 현재 상태
<total-status>
이 파일은 보고서의 시스템 수준 부분이다. 공용 루프, 그 안에 들어가는 부품, 그리고 분리형 기준안과의 비교를 다룬다.
CAD 조립도처럼 읽으면 된다.

- @total-components = 부품표 (부품마다 한 블록: 결정 또는 미정).
- @total-loop = 부품의 연결과 용량 산정 (열수지, 압력강하 Δp, 펌프, 급속충전·터보 모드).
- @total-cold = 저온 시동 (−20 °C)을 따로 다룬다: 냉각 대신 가열, 점도가 높은 냉각유.
- @app-separate = 과제에서 요구한 분리형 기준안 (통합형 대 분리형).
- #ref(<total-lit>)--#ref(<total-compare>) = 구조(아키텍처)에 대한 문헌 검토.

부품마다 상세 파일이 따로 있다 (`report/{inverter,battery,motor,pump,cooling}/`). 최종 조립 TeX는
`report/final_report/`이다.

#figure(
  table(columns: (1fr, 2.2fr),
    [항목], [현재 설계 (배터리 D58, 인버터 D59)],
    [루프 (주행 모드)], [배터리 → 펌프 → 인버터 → 분기: 모터(분사 냉각) → 라디에이터 / 바이패스 → 칠러 → 합류 → 배터리; AC-110, 10 L/min (@fig-pid)],
    [루프 (급속충전 모드)], [배터리 → 급속충전 열교환기(HX) → 배터리, 80--120 L/min, 차량 정차; 주행 루프는 밸브로 차단 (@total-sb2). *2트랙 (D73):* 트랙 1 = 차량 탑재 HX(B427형 판, 경량 프레임)를 충전소의 물-글리콜로 냉각, 충전 펌프 eP80, 상시 닫힘(NC) V2 2개; 트랙 2 = HX·펌프·유체 관리를 충전기 쪽에 두고 차량의 AC-110을 밖으로 순환 (`report/phase1/cooling/cooling_notes.typ`)],
    [루프 (터보 모드)], [150 kW 주행, 주행 루프 전체 20 L/min (DOE 유량 상한 해제, Δp 한계 유지); *60 s* = 모터의 정격 피크 시간 (냉각 계통만 보면 40 °C에서 ≈ 17 min, @total-turbo-time)],
    [인버터], [Cu 패키지 E 위의 제트 공급 자이로이드 `jetc` (@total-inv)],
    [배터리], [BYD Short Blade 2.0, 200S1P, `4 × 51` Z/U 액침 매니폴드 (@total-batt)],
    [열부하 (인버터 / 모터 / 배터리)], [55 kW에서 1.12 / 2.75 / 1.21 kW; 100 kW에서 2.04 / 5.00 / 4.00 kW; 150 kW에서 3.06 / 7.50 / 1.21 kW (배터리는 초기(BOL) DCIR의 1.25배, D65)],
    [설계점 (100 kW, 40 °C)], [라디에이터 4.83 kW, 칠러 6.29 kW (분기 없을 때보다 43 % 적음), 분기비 $x$ = 0.40; 라디에이터 $U A$는 자기 유량 4.0 L/min에서 179 W/K (D66)],
    [펌프 (주행)], [가변속: 10 L/min에서 39.4--51.3 kPa, 14.6--19.0 W; 터보 20 L/min에서 123.6--133.1 kPa, 92--99 W (필터·밸브 포함, D69); 저온 시동 6.2 L/min, 토출 140 kPa, 모터 분사 링 13.8 kPa 유지, 칠러 분기는 열되 칠러는 정지 (D75)],
    [인버터 $T_(j,"max")$], [129.9 °C (100 kW); 150 kW·10 L/min에서 162.0 °C: DOE 150 kW / 30 s 피크를 DOE 유량 상한에서 175 °C 절대 한계 안으로 만족 (인버터는 ≈ 2 s 안에 정상상태, [O17]), 우리 목표 150 °C는 초과 (@total-split) → 터보 유량 20 L/min에서 140.1 °C, DOE를 넘어선 우리 확장 (@total-turbo)],
    [동력 계통 (100 kW, 40 °C)], [배터리 $P_"elec"$ 104.9 kW (실내 공조 포함 106.4 kW) → 축 출력 $P_"mech"$ 95.0 kW: 0.906 (0.893) (@total-power)],
    [통합형 대 분리형 (D54, @app-separate)], [통합형: 부품 4개 적고 6.7 kg 가벼움 (D69/D70 부품표, 6 L 탱크), 40 °C에서 인버터 10.8--28.2 K 더 낮음; 보조동력은 40 °C에서 +0.57 ~ +1.76 kW, 25 °C에서 +0.05 / +0.06 kW (55 / 100 kW; 작음)],
  ),
  caption: [현재 루프 (`results/phase1/total_design_deprecated/phase2_loop.json`, `results/phase1/total_design_deprecated/separate_baseline.json`, D65/D66 반영 11-29 재계산).],
)
#figure(image("../../../figs/phase1/total_design_deprecated/fig20_loop_pid_bypass.png", width: 100%),
  caption: [통합 AC-110 루프 (P&ID). 실선: 설계점(100 kW를 정상상태로 간주, 외기 40 °C)의 주행 모드와 소형 부품 (주황: 탱크 T, 스트레이너 F1, 필터 F2, 릴리프 V4, 분기 밸브 V1, 라디에이터 바이패스 V3; D69/D70). 파란 점선: 정차 4.8 C 급속충전 트랙 1 (80--120 L/min): 충전소 물-글리콜로 냉각되는 전용 급속충전 HX, 상시 닫힘 V2 2개 (D67, D71, D73); 트랙 2(충전기 쪽 HX)는 본문에서 설명. 주행용 칠러는 급속충전 경로에 없다. `tools/make_tikz_figs.py`가 `results/phase1/total_design_deprecated/phase2_loop.json`으로 그림.],
) <fig-pid>

== 핵심 가정과 미결 항목
<total-key>
이 파일의 수치는 아래 가정 위에 서 있다. *굵은 글씨* = 용량 산정 결과를 움직이는 가정; 상태를 포함한 전체 목록은
@total-so-index.

#figure(
  table(columns: (1.1fr, 1.6fr, 1.7fr, 1fr),
    [가정 [라벨]], [사용한 값], [영향을 주는 결과], [해소 방법],
    [*라디에이터 $U A$* [S9]], [*10 L/min에서 300 W/K* (HYDAC 카탈로그), 그 아래는 ∝ $dot(V)^(0.565)$ (외삽, D66)], [*칠러 용량*: $U A_10$ 250 → 6.67 kW, 500 → 5.26 kW (기준 6.29 kW)], [AC-110 벤치 시험 (요청 B14)],
    [*모터 효율* [S3]], [*0.95*], [*설계점*: 0.93--0.94이면 냉각기 하나 더 필요 ([O8])], [모터 손실 맵],
    [*구동 방식* [S35]], [*후륜구동*: 모터 하나 + 인버터 하나가 구동 동력 전부를 담당], [*모터 분기*: 사륜구동이면 분기가 둘로 나뉘어 각각 유량이 ≈ 절반 ([O20] 악화), 인버터도 하나 더], [차량 선택],
    [*배터리 발열* (D65)], [*초기 DCIR의 1.25배* (0.65 mΩ), 모든 모드], [BOL 대비 칠러 +0.57 kW], [SB 2.0 노화 셀 데이터],
    [*칠러* [S11, S13, S15]], [*COP 2.5 / 3.5* (40 / 25 °C), 출구 ≥ 15 °C, *AC-110 쪽 Δp 10 L/min에서 30 kPa* (20 L/min에서 60)], [압축기 동력(보조동력); 이 Δp가 *터보 양정의 최대 항* (40 °C, 칠러 분기 15.8 L/min에서 133 kPa 중 ≈ 47)], [Valeo AC-110 정격 (B16); 냉매 사이클 모델],
    [*저온 배터리 저항* [S28]], [25 °C DCIR의 *×4.33* (Wu 2021, 다른 셀)], [예열 45 min (×1이면 85 min)], [SB 2.0 저온 펄스 데이터],
    [실내 부하 [S26, S27]], [40 °C 냉방 1.5 kW; −20 °C 난방 3.7 kW], [동력 계통, 저온 시동], [--],
    [펌프 효율 [S16]], [0.45], [펌프 동력 (압축기의 1--2 % 미만)], [펌프 성능곡선 (D62)],
    [배관 [S14]], [내경 16 mm, 6 m], [Δp 6--29 kPa], [배치 설계],
    [*급속충전 충전소 냉각수*], [*물-글리콜 ≤ 20 °C, 100 L/min* (트랙 1); 트랙 2는 충전기가 20 °C AC-110 공급], [*트랙 1 HX 크기*: 100 L/min에서 판 25장, 60 L/min이면 ≈ 65장 (D71)], [표준 없음 (B15)],
    [*트랙 1 HX 프레임*], [B427형 판 묶음에 *경량 프레임 2.5 kg* (≈ 17 kg; 산업용 B427은 45 kg)], [차량 탑재 질량, 주행 손실 (D73)], [SWEP / 자동차용 BPHE (B18)],
    [kg당 주행 손실], [2.6--4.2 W/kg (C#sub[rr] 0.010, WLTC PKE 0.35 m/s², 회생 60 % / 없음)], [V2와 급속충전 트랙 선택 (D71, D73)], [차량 질량과 주행 저항],
    [부품 질량 [S22]], [Rheinmetall 밸브 개당 0.5 kg (미공개); 나머지는 데이터시트], [D54 질량 (두 안 모두 동일)], [B17],
    [*실링 적합성*], [*FKM / HNBR* (V5는 플루오로실리콘)이 AC-110과 맞는다고 가정 (데이터시트 "적합", 목록 없음)], [모든 밸브·필터·커플링], [AmpCool 목록 또는 침지 시험],
  ),
  caption: [결과가 의존하는 가정.],
) <tab-key-assumptions>

#figure(
  table(columns: (1.3fr, 1.8fr, 1fr),
    [미결 항목], [막고 있는 것], [출처 / 담당],
    [*칠러의 AC-110 용량과 Δp* (6--16 L/min, 15--50 °C)], [오일 기준 칠러 정격 ≥ 6.5 kW; 터보 펌프 양정], [Valeo (B16)],
    [*AC-110 기준 라디에이터 $U A$* (1.5--10 L/min)], [설계점, 분기비 $x$], [벤치 (B14)],
    [*모터 손실 맵과 열적 한계*; 8 L/min 정격보다 낮은 분기 유량 ([O8], [O20])], [모터 효율, *터보 지속시간* (D60)], [모터 제조사 / 팀],
    [*급속충전 트랙 1 HX*: 경량 프레임, AC-110 기준 SWEP 선정; *120 L/min에서 eP80 성능곡선*], [탑재 질량; 200 kPa 예산], [SWEP, MAHLE (B18)],
    [*급속충전 트랙 2*: AC-110 수분 / 입자 / 전도도 한계; 충전기 인터페이스], [절연유가 차량 밖으로 나가도 되는지], [AmpCool; 표준 없음 (B15)],
    [밸브 질량, AC-110 실링, 고장 시 "라디에이터 통과" V3 부품번호], [D54 질량; 실링 선택], [Rheinmetall (B17)],
    [*저온 시동*: −20 °C LFP 출력 한계; 170 cSt 오일, 모듈당 2.07 L/min에서 인버터 $T_j$], [55 kW 저온 운전점], [셀 데이터; 모듈 CFD],
    [인버터 `jetc` 입구온도 기울기 ([O6])], [설계 외 입구온도에서의 $T_j$], [CFD (자체)],
    [혹서기 전략 ([O14])], [더운 날 분리형 대비 보조동력 차이], [자체],
    [충전·주행 펌프 확정 (D62 잠정; Concentric 200, 20 L/min·133 kPa)], [터보 모드], [Concentric],
    [*과제: 신뢰성과 단일 고장점* (펌프·누설·밸브·막힘·유체 열화 FMEA; 통합 루프는 펌프 하나·유체 하나가 세 부품을 모두 담당)], [과제 "신뢰성" 평가 기준; 통합형 대 분리형], [자체 (@total-review2)],
    [*과제: 유체 적합성과 고장 격리* (셀, 모터 권선·절연, 인버터 패키지·실링; 누설·수분·오염·열화)], [과제 항목 4], [자체 + AmpCool],
    [#strike[과제: 모드 / 제어 표] 11-30 완료 (@tab-modes, @tab-control); 남은 것: @fig-pid 수준의 *분리형 기준안 계통도*와 #ref(<tab-control>)의 [P] 항목], [과제 항목 1], [자체],
    [*과제: 비용과 부피*, 그리고 *온도 균일도*, 통합형 대 분리형 (부품 치수·질량·공개 가격은 11-30 수집, @tab-dims; 비교 자체는 미결)], [과제 항목 5], [자체; 공급사 견적],
    [정비성], [Das 평가 틀], [--],
    [교수님 질의: 30 s 피크를 과도 상태로 다뤄도 되는가?], [100 kW 설계점], [교수님],
  ),
  caption: [미결 항목, 영향이 큰 순서 (상세: @total-next, @total-cold-open).],
) <tab-key-open>

== 이 파일에서 쓰는 용어
<total-terms>
`steps.md`를 보지 못한 독자를 위한 자체 표기:

#figure(
  table(columns: (0.9fr, 3fr),
    [용어], [뜻],
    [D#sub[n] (예: D54)], [프로젝트 결정표(`steps.md`)의 결정 번호 _n_. 여기서 쓰는 것: *D44--D46* 2단계 시제품 루프 (구조, 배터리 우선, 인버터 F-2); *D51/D52* 실제 카탈로그에서 얻은 라디에이터 $U A$ = 300 W/K; *D53* 모터 분사 냉각, Δp 모델, 150 kW 경우; *D54* 분리형 기준안 (같은 부품을 두 루프로)과 통합 루프 비교; *D57* 리뷰 논문 다섯 편 검토, 수치는 가져오지 않음; *D58* 배터리 = BYD Short Blade 2.0 + 급속충전 바이패스; *D59* 인버터 = 제트 공급 자이로이드 `jetc`; *D65* 모든 모드에서 배터리 발열은 초기 DCIR의 1.25배; *D66* 라디에이터 $U A$를 분기 유량에 맞춰 보정 (카탈로그 경향); *D67* 급속충전 열은 충전기 쪽 외부 냉각기로.],
    [[S#sub[n]] / [O#sub[n]]], [2단계 과정 기록의 가정 / 관찰 번호 _n_. 상태를 포함한 전체 목록은 @total-so-index.],
    [AC-110], [AmpCool AC-110 #cite(<ampcool>), 루프 전체에 쓰는 절연(전기적으로 절연된) 냉각유.],
    [WEG], [물--에틸렌글리콜 50/50, 기존 냉각수 (비교용으로만).],
    [F-2], [단위 셀 2.5 mm의 자이로이드 격자 방열판 (삼중 주기 극소곡면)으로, 유로가 DOE 1 mm 입자 규칙을 만족 #cite(<doe2017>). "F-1" = 논문의 1.6 mm 셀 #cite(<kemerli2025>), 규칙 위반.],
    [`jetc`, `par`], [F-2 격자의 공급 방식. `jetc` = 제트 공급: 각 다이 위 덮개의 1 mm 슬롯에서 냉각유를 격자로 분사하고, 슬롯 아래 격자는 비움("c"). `par` = 병렬 공급: 한쪽 끝에서 들어가 모듈을 따라 흐름 (1단계 F-2). `jet` = 비우지 않은 슬롯.],
    [저온 시동], [−20 °C 시동. 라디에이터는 바이패스(V3), 칠러 분기는 열되 칠러는 정지 (D75); 주행 열과 배터리 열로 팩을 데움 (@total-cold).],
    [터보 모드], [우리 시나리오 (user 11-25): DOE 30 s 피크보다 긴 150 kW 주행 (60 s, 모터 정격 피크 시간, D74); DOE 냉각유 유량 상한 10 L/min만 풀고 (20 L/min), Δp 한계 13.8 kPa는 유지.],
    [유량 제한 / Δp 제한], [방열판을 비교할 때 운전점을 정하는 한계: 고정 유량 (DOE 10 L/min) 또는 고정 압력강하 / 펌프 동력. 최적의 인버터 공급 방식이 이에 따라 달라짐 (@total-turbo).],
    [E (패키지 E)], [세라믹 없는 패키지: SiC 다이를 3 mm Cu 확산판에 소결하고 냉각유가 확산판에 직접 닿음. 절연 냉각유에서만 가능.],
    [A + E], [패키지 E 위의 설계 A (엇갈린 원형 핀 휜); 인버터의 일반 가공 대안.],
    [c16 / c24], [CFD 격자 수준: 2.5 mm 자이로이드 셀당 16 또는 24 셀 (표준 / 정밀).],
    [SB 2.0, 200S1P], [BYD Short Blade 2.0 LFP 셀; 200 직렬, 1 병렬.],
    [Z/U 매니폴드, $a$, $A$], [배터리 냉각유 분배: U형 팩 (입·출구가 같은 쪽) 안의 Z형 열 (입·출구가 반대쪽). $a$ = 열 헤더 크기, $A$ = 주 헤더 크기.],
    [$x$ (분기비)], [루프 유량 10 L/min 중 모터 + 라디에이터로 보내는 비율; 나머지 $(1 - x)$는 칠러로 우회.],
    [경우 `peak` / `cont` / `p150`], [100 kW 주행을 정상상태로 간주 (DOE 2017 피크 #cite(<doe2017>)) / 55 kW 연속 / 150 kW 주행 (DOE 2024 피크 #cite(<doe2024>)), 배터리는 연속 발열.],
    [설계점], [외기 40 °C의 `peak`: 칠러 용량을 정하는 점.],
    [보조동력], [보조동력 = 압축기 + 펌프 + 라디에이터 팬 (0.3 kW); #ref(<total-power>)에서는 펌프·팬에 DC/DC 손실 포함.],
    [$P_"elec"$, $P_"mech"$, $P_"cab"$], [주행 + 열관리 보조동력을 위한 배터리 단자 출력; 모터 축 출력; 실내 공조 전력 (@total-power).],
    [FC, 4.8 C], [급속충전; 4.8 C = USABC 목표의 충전율: 30 °C에서 10 min 안에 가용 에너지 80 % #cite(<usabc2025>).],
    [PR1/PR2/PR3], [중간 발표 (11-10, 11-16, 11-24).],
  ),
  caption: [자체 용어.],
)

= 2026-11-20 추가 문헌: 시스템 수준 리뷰 두 편
<total-lit>
#figure(
  table(columns: (1.4fr, 0.6fr, 2fr, 0.8fr),
    [논문], [유형], [범위], [우리에게 중요도],
    [Esen & Shabaneh 2026 #cite(<esen2026>), 오픈 액세스], [시스템 수준 리뷰, 2015--2025년 연구 65편],
      [공기/액체/하이브리드/PCM BTMS, 냉매 기반·히트펌프 구조, 저GWP 냉매, PTC와 한랭지 예열, 폐열 회수, MPC; COP·주행거리 증가·PTC 비중·시험 조건 표], [높음 (배경, 구조, 한랭 기후)],
    [Das, Rawat & Saini 2026 #cite(<das2026>), 오픈 액세스], [서술형 리뷰 (소형 EV)],
      [BTMS 지표 (ΔT_max, 비냉각능, 에너지 소비 비율), 대표 $h$와 PCM 데이터, "통합 페널티"가 있는 가중 결정 행렬, 인증 표준], [중간 (평가 틀, 표준)],
  ),
  caption: [시스템 수준 리뷰 두 편. 배터리 리뷰 세 편은 `report/phase1/battery/battery_notes.typ`에서 검토. 약어: BTMS 배터리 열관리 시스템; ITMS 통합 열관리 시스템; PCM 상변화 물질; PTC 정온도계수 전기 히터; WHR 폐열 회수; MPC 모델 예측 제어; MT/LT 중온/저온 냉각 회로.],
)

#note[*얼마나 믿을 것인가.*
- 둘 다 리뷰이다. Esen의 수치는 다른 논문에서 모아 맞춘 것이다 (차량 시험, 시뮬레이션, 실험 장치가 섞임).
- Esen의 ITMS 이득 대부분은 추운 날씨의 _난방_ (실내 + 배터리)에 관한 것이다: 과제 범위(실내) 밖이고 우리 운전점
  (25/40 °C) 밖이다.
- Das의 결정 행렬과 페널티 표는 논문이 아니라 보충 스프레드시트에 있다.
- 쓰임: 구조, 평가 틀, 미결 항목. 설계 수치로는 쓰지 않는다.]

== 리뷰가 제기하는 아이디어
<total-ideas>
#figure(
  table(columns: (0.8fr, 2fr, 1.2fr),
    [아이디어], [리뷰의 내용 (리뷰의 수치)], [주의],
    [배터리 냉각 구조 네 가지 (Esen Fig. 12)], [(a) 실내 공기, (b) 칠러가 있는 2차 루프 액체, (c) 라디에이터 액체 루프, (d) 직접 냉매 2상 냉각판; 여기에 PCM, 히트파이프, TEC를 수동 또는 보조 수단으로], [분류일 뿐],
    [2차 루프 사전 냉각 (Esen, Chang)], [냉매 루프 (압축기, 응축기, 칠러) + 냉각수 루프 (펌프, 냉각판)를 3방 밸브로 연결; 최대 4 kW; 주행 전 계통 전력으로 사전 냉각], [배터리만],
    [MT/LT 다중 루프 ITMS (Esen Fig. 26)], [공조와 함께 쓰는 중온·저온 냉각 회로, 디스플레이·동력계·배터리·전력전자용], [개략도],
    [통합형 대 분리형 (Esen, Zhou)], [실내 + 배터리를 하나로 최적화: 분리형보다 에너지 효율 30 % 향상, 피크 동력 25 % 감소 (과도 주행)], [실내 포함; 제어 최적화],
    [폐열 회수 (WHR)], [모터/전력전자 열을 배터리나 실내로: 난방 능력 +28 %, 에너지 −14.7 ~ −22.5 %; 모터·제어기 WHR로 실내 PTC 에너지 36--69 %, 배터리 PTC 9--18 % 절감 (He); −10 °C에서 +720 W 열, COP +14 % (Ma)], [추운 날씨],
    [PTC 비중과 주행거리], [−10 °C에서 PTC 히터가 통합 시스템 에너지의 최대 40 % (Ma); 히트펌프로 주행거리 +4--33 %, −10 °C에서 +15--18 % (Chowdhury), 예열로 +17 % (Titov)], [차량 수준],
    [저GWP 냉매 (Esen Table 6)], [R1234yf (GWP < 1, R134a보다 냉방 능력 ≈ 10 % 낮음), R290 (GWP 3, 가연성, 판형 HX에서 R1234yf보다 $Delta p$ 15 % 낮음), R744 (한랭지에서 난방 능력·COP 25 % 높음), R152a (가연성)], [`report/phase1/cooling/cooling_notes.typ` 참조],
    [한랭지 유체 거동 (Das)], [영하에서 글리콜·절연 냉각유의 점도가 급격히 커짐: 펌프 동력 증가, 유량 균일도 악화, 차가운 입구의 국부 동결; 저점도 절연유나 예열이 대책], [정성적],
    [평가 지표 (Das)], [셀 편차 ΔT_max (< 5 K), 비냉각능 (W/kg), 에너지 소비 비율 (냉각에 쓰는 시스템 에너지 %)], [정의가 느슨함],
    [통합 페널티가 있는 결정 행렬 (Das)], [강제 공랭, 액냉, 직접 냉매, 액침, PCM 하이브리드를 비용·기후대·에너지 밀도로 정규화 점수; 질량·부피·기생 동력·복잡도·정비성 페널티; 가중치 편집 가능], [보충 자료에 있음],
    [인증 (Das Table 2)], [UNECE R100 (열 전파 > 5 min 지연), GB 38031-2020 (전파 없음), ISO 6469-3 (절연 내력, 냉각유/BTMS 절연), UL 2580 / SAE J2929], [배터리 중심],
    [제어 (두 리뷰)], [MPC와 학습 기반 제어기로 예열 시간 40--55 %, 보조 에너지 15--30 % 감소 (Esen 초록)], [제어, 용량 산정 아님],
  ),
  caption: [Esen 2026 #cite(<esen2026>)과 Das 2026 #cite(<das2026>)에서 통합 설계와 관련된 아이디어. 괄호 안 이름 (Chang, Zhou, He, Ma, Chowdhury, Titov)은 Esen이 검토한 연구로, 우리가 직접 읽지는 않았다.],
)

= 우리 루프와의 비교
<total-compare>
== 구조
<total-arch>
- 우리 루프 = Esen #cite(<esen2026>)의 (b) 칠러와 3방 밸브가 있는 2차 냉각 루프 + (c) 라디에이터 분기를, *인버터와
  모터까지 냉각하는 하나의 절연유*로 구현한 것이다.
- 냉매는 별도 루프에 둔다 (과제 요구; Esen Fig. 18--21도 같은 분리를 보여 줌).
- 분기 밸브 (뜨거운 모터 쪽 흐름 → 라디에이터, 나머지 → 칠러)가 한 유체 안에서 두 온도 수준을 만든다: 두 번째
  냉각 회로 없이 Esen의 MT/LT 개념에 가깝다.
- 하나의 절연유로 배터리 액침_과_ 구동계를 함께 냉각하는 리뷰는 없다. 이 단계는 우리 고유의 것이다.

== 통합형 대 분리형
<total-integrated-short>
분리형 기준안 (D54)과 그 결론이 리뷰와 다른 이유는 #ref(<app-separate>)에 있다. 요약하면: 통합 루프는 인버터를 10.8--28.2 K
더 낮게 유지하고 부품 4개와 6.7 kg을 줄이지만, 40 °C에서 보조동력이 0.57--1.76 kW 더 든다. 칠러가 배터리 열뿐 아니라
주행 열까지 퍼내기 때문이다. 리뷰의 30 % 이득 #cite(<esen2026>)은 추운 날씨에 주행 열을 활용하는 데서 오며, 우리의 따뜻한
운전점에는 그 효과가 없다.

== 바뀌는 것
<total-changes>
- *설계: 아직 없음.* 구조는 리뷰의 2차 루프 구조이며, 세 부품에 유체 하나를 쓴다.
- *보고서 본문:* 통합형 대 분리형 결과를 외기 온도별로 (150 kW / 25 °C 불리한 경우 포함) 쓰고, 문헌의 이득은 추운
  날씨의 열 활용에서 온다는 점을 설명한다.
- *새 미결 항목:* D54의 부피와 정비성; 2단계 가중 평가표. 리뷰가 제기한 저온 운전점은 이제 #ref(<total-cold>)에서 계산한다.
- *인용:* 구조 분류·WHR·한랭 기후는 Esen 2026 #cite(<esen2026>); 평가 지표와 인증은 Das 2026 #cite(<das2026>).
  리뷰의 수치 이득은 가져오지 않았다.

= 부품별 최종 결정
<total-components>
조립품의 부품마다 한 블록. *결정된* 부품은 최종 형상과 사양을 보여 주고, *미정* 부품은 루프가 요구하는 최소 조건
(#ref(<total-loop>)에서)과 용량 산정의 기준이 될 참조 모델을 보여 준다.

#figure(
  table(columns: (0.9fr, 0.6fr, 1.8fr, 1.6fr),
    [부품], [상태], [결정 / 참조 모델], [핵심 요구조건 또는 사양],
    [인버터 방열판], [*결정* (D59)], [패키지 E 위의 제트 공급 자이로이드 `jetc`; 대안 A + E], [65 °C 입구에서 $T_j$ 152.5 °C; 10 L/min에서 4.66 kPa; 20 L/min(터보)에서 코어 3.06 kPa],
    [배터리 팩 + 매니폴드], [*결정* (D58)], [BYD SB 2.0 200S1P, `4 × 51` Z/U 액침], [89.70 kWh; 10 L/min에서 0.27 kPa; 120 L/min에서 24.7 kPa],
    [모터 냉각], [*참조 모델 결정* (D64); 저유량 문제 미결 ([O20])], [BorgWarner HVH250-090 오일 냉각; 대안 YASA P400 R, 현대 E-GMP 168 kW; AC-110 엔드와인딩 분사 (D53)], [2.75/5.00/7.50 kW; 입구 ≤ 85 °C (모터 ≤ 90 °C); Δp ≤ 13.8 kPa; 모터 정격은 ≥ 8 L/min, 분기 유량은 1.5--5.9 L/min (주행), 4.2--5.8 L/min (터보)],
    [주행 펌프], [*결정* (D62)], [Concentric 200 Series e-OP (1.5 kg, 습식 로터, −30 ~ +120 °C); 예비 EMP OP80], [10 L/min에서 ≤ 51.3 kPa; 20 L/min에서 ≤ 133.1 kPa (터보, 사양 확인 필요); −20 °C 예열: 6.2 L/min, 토출 140 kPa (모터 분사 때문에 속도 제한, D75)],
    [충전 펌프], [잠정 (D62)], [MAHLE eP80 (1.3--1.6 kg, 액침유 대응); 예비 Concentric 600W], [80--120 L/min; 트랙 1 (D71/D73): 120 L/min에서 급속충전 HX를 뺀 Δp 108.3 kPa (배터리, 32 mm 배관, 상시 닫힘 V2 2개, 스트레이너) → HX ≤ 91.7 kPa (2-pass B427형 판 묶음은 78.9 필요). 트랙 2 (충전기 쪽 HX): 차량에 충전 펌프 없음],
    [라디에이터], [*기준안 결정* (D63)], [HYDAC OK-ELD 4.5 (오일 전용 바-플레이트, 22 kg, 팬 0.30 kW); 양산 개선안: 자동차용 바-플레이트 오일 코어 (≈ 5--8 kg)], [10 L/min에서 $U A$ 300 W/K, ∝ $dot(V)^(0.565)$ (D66: 1.5--5.9 L/min에서 103--223 W/K); 2.39--8.55 kW; 10 L/min에서 Δp ≤ 5 kPa],
    [칠러 (주행용)], [*결정* (D68)], [*Valeo 배터리 칠러*, R-1234yf, 플러그형 전자 팽창밸브, 글리콜 기준 ≈ 8--10 kW급 (제품군 4--20 kW); AC-110 정격은 Valeo에 요청; 탈락: eBTM 2.0 (자체 압축기)], [≥ 6.5 kW (설계점 6.29 kW, 짧은 터보 6.27 kW); 출구 ≥ 15 °C],
    [급속충전 냉각], [*결정, 2트랙* (D67, D71, D73)], [*트랙 1* (기준안): 차량 탑재 AC-110 / 충전소 물-글리콜 브레이징 판형 HX, SWEP B427형 판 묶음 (2-pass, 25장)을 경량 프레임 ≈ 17 kg에, + 드라이브레이크 커플링; *트랙 2* (고급안): HX·펌프·유체 관리를 충전기 쪽에, 차량의 AC-110을 밖으로 순환 (`report/phase1/cooling/cooling_notes.typ`, D73)], [평균 30--45 kW, 충전 말기 56--61 kW; 코어 62.6 °C (트랙 1, 입구 30 °C) / 52.7 °C (트랙 2, 입구 20 °C, CFD) ≤ 65 °C],
    [밸브, 탱크, 필터, 배관], [*결정* (D69, D70, D71)], [Rheinmetall 비례 냉각수 밸브 (분기); 급속충전 차단 (트랙 1): Rheinmetall 2방향 초고유량 포핏 밸브 2개, 상시 닫힘, 역지 밸브 V5 없음 (D71); 라디에이터 바이패스: 위치 피드백이 있는 Rheinmetall 3방향 전환 밸브, 고장 시 라디에이터 통과 (D70); 릴리프 1.7 bar; HYDAC LF 30 필터, 10 µm; 6 L 대기 개방 탱크 (D75); `report/phase1/small_parts/small_parts_notes.typ`], [분기 밸브 $x$ 0.15--0.59 (주행), 0.21--0.29 (터보); 급속충전 차단 밸브; 필터 10 L/min에서 12--13 kPa, 20 L/min에서 34 kPa; 짧은 20 mm 흡입관 (−20 °C에서 펌프 입구 ≥ −0.3 bar); 릴리프 ≤ 170 kPa (DOE 입구 ≤ 25 psi); 급속충전 배관 32 mm],
  ),
  caption: [통합 루프의 부품표.],
) <tab-parts>

#heading(level: 4, numbering: none, outlined: false)[치수, 질량과 가격 (11-30)]
표시: [DS] `refs/datasheets/`의 데이터시트; [N] 우리 노트/결과; [C] 여기서 계산; [A] 가정 (D54 모델,
`calc/phase1/total_design_deprecated/separate_baseline.py`); [E] 여기서 추정, 공급사 값이나 설계로 대체될 때까지 *TBD*; [W] 웹 가격 (소매 또는 대리점
정가, 1개 단가, USD, 2026-11-30 조회; OEM 대량 단가 아님). 가격 열은 과제 항목 5의 비용 비교를 향한 첫 단계이며,
통합형 대 분리형 비용 추정이 다음 단계다.

#figure(
  table(columns: (0.95fr, 1.05fr, 1.55fr, 1.15fr, 0.95fr, 1.2fr),
    [부품], [모델], [치수 [mm]], [질량 [kg]], [가격 (1개)], [출처 / 비고],
    [인버터 방열체 (모듈 3개)], [Cu 패키지 E 위의 `jetc`], [모듈당: Cu 확산판 30 × 34 × 3, 자이로이드 높이 4 → 코어 30 × 34 × 7], [Cu 모듈당 ≈ 0.040, 3개 ≈ 0.12 [C]], [*TBD*], [[N] 형상; [C] 확산판 27.4 g + 격자 4.08 cm³ × 평균 고체 분율 0.35 × 8.96 g/cm³ = 12.8 g],
    [인버터 덮개 + 매니폴드], [다이마다 1 mm 슬롯 하나가 있는 Al 덮개; 모듈 3개에 공급하는 매니폴드 (개념)], [덮개 모듈당 30 × 34 × 2; 매니폴드 외형 ≈ 120 × 60 × 25 [E, *TBD*]], [덮개 개당 0.006; 매니폴드 ≈ 0.29 [E, *TBD*] → 인버터 냉각부 ≈ 0.43 [E, *TBD*]], [*TBD*], [[E] Al 2.70 g/cm³; 내부 유로 40 % (가정)],
    [배터리 셀], [BYD Short Blade 2.0, 200S1P], [셀 429 × 126 × 20; 4열 × 50셀], [셀 2.48; *셀 합계 496.0*], [*TBD*], [[N] @total-batt],
    [배터리 외함 + 매니폴드], [Al 트레이, 덮개, 측벽; 내부 헤더], [외형 ≈ 1 130 × 1 830 × 175 (셀 126 + 열 헤더 2 × 20 + 슬롯판 1 + 벽) [E, *TBD*]], [외함 ≈ 46 [E, *TBD*]; 매니폴드 오일 8.06 L = 6.54 [N]], [*TBD*], [[E] Al 바닥 3 mm (16.5 kg) + 덮개 2 mm (11.0) + 측벽 3 mm (8.1) = 35.6 kg × 1.3 (프레임·보강재·헤더관); 벽은 약 30 kPa만 견디면 됨 (T3)],
    [모터], [BorgWarner (Remy) HVH250-090, 오일 냉각, 하우징형], [*높이 310.3 (커넥터 박스 포함) × 길이 276.5 (축 39.4 포함)*; 본체 206.0; 파일럿 Ø 180; 볼트 원 Ø 215], [*하우징형 48.3* (BorgWarner); 조립체 49 / 카트리지 34 (Remy)], [AM Racing AMR 250-90 (Remy 250-90 카트리지 기반) ≈ 2 199 [W]; HVH250은 견적], [[DS] `Remy_HVH250-090-SOM_DataSheet.pdf` 1쪽 도면; `BorgWarner_HVH250_ProductSheet.pdf`],
    [주행 펌프], [Concentric 200 Series e-OP], [127 (도면의 유일한 치수; 외형 *TBD*)], [*1.5*], [견적 → *TBD*], [[DS]],
    [충전 펌프 (트랙 1)], [MAHLE eP80], [미공개 → *TBD*], [*1.3--1.6*], [견적 → *TBD*], [[DS] 제품 페이지],
    [라디에이터 + 팬], [HYDAC OK-ELD 4.5], [*454 × 227 × 602* (A × B × C)], [*22.0* 건조; 오일 5.2 L], [≈ 2 137 [W] 정가 (ELD4.5 24 V 사양, motion.com; 품번 동일하지 않음)], [[DS] 카탈로그 E 5.805 8쪽],
    [주행용 칠러], [Valeo 배터리 칠러, R-1234yf, 글리콜 기준 8--10 kW 급], [*판 132.8 × 62* (Valeo); 적층 높이 ≈ 70--110 [E, *TBD*]#super[1]], [≈ 2.0--3.2 [E, *TBD*]#super[1]], [양산 배터리 판형 칠러 ≈ 542 [W] (Mopar BTMS, Fiat 500e; 등급 참고값) → *TBD*#super[1]], [[DS] Valeo 페이지; 8--15 kW 판형 칠러 팀 조사 (11-16)],
    [급속충전 HX (트랙 1)], [SWEP B427형, 2-pass, 판 25장], [산업용 B427 694 × 304; 판 묶음 깊이 36 + 2.29 × 25 = *93*], [산업용 프레임 30.52 + 0.59 × 25 = *45.3*; 경량 프레임 *≈ 17* (판 14.8 + 프레임 2.5 [A])], [견적 → *TBD*], [[DS] SWEP 데이터시트; [N] D73],
    [V1 분기 밸브], [Rheinmetall 비례 밸브], [미공개 → *TBD*], [0.5 [A]], [견적 → *TBD*], [요청 B17],
    [V2 (2개), 상시 닫힘], [Rheinmetall 2-way 초고유량 포핏], [포트 최대 Ø 30; 본체 *TBD*], [*TBD* (공통 부품)], [견적 → *TBD*], [[DS] 제품 페이지],
    [V3 라디에이터 바이패스], [Rheinmetall 3-way 전환 밸브, High Flow CSV], [미공개 → *TBD*], [0.5 [A]], [견적 → *TBD*], [D70],
    [V4 릴리프 / F1 스트레이너], [카트리지 1.7 bar / Concentric 지정], [--], [0.2 / 0.2 [A]], [*TBD*], [D54 모델],
    [F2 필터], [HYDAC LF 30, 10 µm], [외형 ≈ 69 × 123 × 156 (LF 30 행의 최대값; 열 대응은 도면으로 확인 필요)], [*0.82* 엘리먼트 포함], [≈ 342--408 [W] (LF 30 인라인 조립체, motion.com; 정가 393--490)], [[DS] E13쪽],
    [F3 급속충전 스트레이너, 커플링], [DN32 바스켓 ≈ 0.5 mm; ISO 16028형 DN25], [모델 미선정 → *TBD*], [*TBD*], [*TBD*], [--],
    [탱크], [6 L 맞춤형, 통기식], [형상 자유 (6 L)], [1.2 [A]], [*TBD*], [D54 모델; T1],
    [배관], [주행 16 mm ID 호스 6 m; 흡입 20 mm 0.5 m 이하; 급속충전 32 mm Al 약 3 m], [위와 같음], [주행 호스 2.4 [A]], [*TBD*], [[S14], T1],
    [냉각유 AC-110], [--], [주행 루프 39.3 L; + 급속충전 트랙 1 분기 7.8 L = 47.1 L], [*31.7* (주행 루프)], [*TBD* (리터당 가격)], [[N] `results/phase1/total_design_deprecated/separate_baseline.json`],
  ),
  caption: [부품별 치수, 질량과 가격. #super[1] 칠러의 높이, 질량, 가격은 판형 칠러 등급의 전형값이다 (Valeo는 판 크기만 공개): Valeo가 AC-110 기준 성능을 줄 때까지 *TBD* (요청 B16).],
) <tab-dims>

- *검산:* D54의 자체 루프 부품: 펌프 1.5 + V1 0.5 + V3 0.5 + V4 0.2 + F1 0.2 + F2 0.82 + 탱크 1.2 + 호스 2.4 = 7.32 kg;
  여기에 냉각유 31.7 kg = 39.0 kg = D54 통합형 합계 ✓ (@app-separate). 새 추정값 (팩 외함, 인버터 매니폴드)은 두 설계에 똑같이
  들어가므로 D54에 넣지 않았다.
- *모터 도면:* 전체 276.5, 본체 206.0, 축 끝 쪽 39.4와 4.0; 남은 27.1 mm의 구분은 읽을 수 없어 전체 길이만 쓴다. 도면에
  전체 폭은 없다.
- *질량 (큰 순):* 셀 496 (냉각 부품 아님) ≫ 모터 48 ≈ 배터리 외함 ≈ 46 (추정) > 냉각유 32 > 라디에이터 22 > 급속충전 HX 17
  (트랙 1만) > 밸브·펌프·필터·탱크·호스 ≈ 7 > 칠러 ≈ 2--3 > 인버터 냉각부 ≈ 0.4 (추정).
- *가격* (2026-11-30): HYDAC ELD4.5, LF 30은 motion.com; Mopar BTMS 판형 칠러는 finditparts.com; AM Racing AMR 250-90은
  ebay.com (item 127029504060). Concentric, MAHLE, SWEP, Rheinmetall, BorgWarner 부품은 견적으로만 판매.

== 인버터: 패키지 E 위의 제트 공급 자이로이드 (`jetc`)
<total-inv>
#done[D59 (user, 11-24). 상세: `report/phase1/inverter/inverter_report.typ` §4--§5와 CFD 부록. 배치도 (Osman식 등각도, 평면도, 단면): @total-inv-views.]

#figure(image("../inverter/figs/cfd_cases/mod_jetc_q3.33_iso.png", width: 62%),
  caption: [설계 유량 (모듈당 3.33 L/min, 입구 65 °C)에서 제트 공급 자이로이드 격자, 벽면 온도로 채색; 보기 쉽게 높이를 늘림. 다이 단면과 슬롯 그림: `report/phase1/inverter/inverter_report.typ` §4. 모듈 CFD, `results/phase1/inverter/cfd_module.json`.],
) <fig-inv>

#figure(
  table(columns: (1.2fr, 2fr),
    [항목], [사양],
    [격자], [자이로이드 F-2, 단위 셀 $a$ = 2.5 mm, 공극률 0.5 → 0.8 경사, 높이 4 mm; 적층 제조 Cu],
    [공급], [다이마다 덮개에 1 mm 슬롯 하나; 슬롯 아래 격자는 바닥 위 1 mm까지 비움; 출구는 모듈 양 끝],
    [패키지], [E: 3 mm Cu 확산판, SiC 다이 소결 (Ag, 50 µm), 세라믹 층 없음],
    [모듈], [5 × 5 mm SiC 다이 6개; 100 kW에서 각 113 W (150 kW에서 170 W)],
    [인버터], [모듈 3개 병렬, 각 3.33 L/min = 10 L/min (DOE 한계)],
    [65 °C 입구·100 kW에서 $T_(j,"max")$], [152.5 °C (정밀 격자 c24); 160.0 °C (표준 c16)],
    [루프 안에서 $T_(j,"max")$], [81.5 °C (55 kW), 129.9 °C (100 kW), 162.0 °C (150 kW·10 L/min, 목표 150 °C 초과); 터보 유량 20 L/min·150 kW에서 140.1 °C (`mod_jetc_q6.67_c24`)],
    [Δp], [코어 0.86 kPa + 매니폴드 여유 3.8 kPa = 10 L/min에서 4.66 kPa (DOE ≤ 13.8 kPa); 20 L/min에서 코어 3.06 kPa],
    [`par`가 아니라 `jetc`인 이유], [고정 10 L/min에서는 `par`가 ≈ 9 K 낮음 (c16); Δp나 펌프 동력이 한계일 때, 즉 터보 모드에서는 `jetc`가 우세 (@total-turbo)],
    [대안], [A + E (엇갈린 핀, 일반 가공), 3.33 L/min에서 162.7 °C / 1.35 kPa (c16)],
  ),
  caption: [인버터 사양 (`calc/phase1/total_design_deprecated/phase2_loop.py` 상수 `DP_INV_CORE`, `TJ_F2_65`).],
)

=== 배치도와 패키지 기준 (형상 참고)
<total-inv-views>
설계를 처음 보는 독자를 위해: 냉각유가 어디로 들어가고 나가는지, 모듈이 인버터 안에 어떻게 놓이는지. #ref(<fig-td-jetc-views>)는
Osman et al. 2024 #cite(<osman2024>), Fig. 2의 세 가지 그림을 따른다: 매니폴드 등각도, 평면도, 유체조 단면. 모듈
(Cu 30 × 34 × 3 mm, 5 × 5 mm 다이 6개, F-2 자이로이드 4 mm, 1 mm 슬롯, 출구 띠)은 `tools/phase1/inverter/cfd_case_module.py` (`jetc`)의
CFD 형상이고, 단면 (c)는 y = 17 mm에서 같은 자이로이드 등위면이다. 매니폴드 본체, 헤더, 상승관, 모듈 간격은 개념일 뿐이다
(설계 안 함; Δp 예산: 10 L/min에서 여유 3.8 kPa, 터보 20 L/min에서 ≤ 10.7 kPa). #ref(<fig-td-pkgE-basis>)는 우리 패키지의 기준이다
(1단계 Osman/DBC 기준 그림을 대체): 통합 루프 안의 인버터, 모듈 평면도, 세라믹 없는 Cu 적층 (패키지 E), 설계점의 다이별
열저항 사슬 (19.36 mm²K/W → T#sub[j] 152.5 °C, 모듈당 3.33 L/min·65 °C 정밀 격자 CFD).

#figure(image("../../../figs/phase1/inverter/fig23_jetc_views.png", width: 100%),
  caption: [선정 설계 `jetc` (F-2 + E), Osman et al. 2024, Fig. 2 방식: (a) 병렬 공급되는 모듈 3개의 등각도, (b) 모듈 한 층의
  평면도, (c) 가운데 다이를 지나는 단면 A--A. `tools/phase1/inverter/make_jetc_views_fig.py`.],
) <fig-td-jetc-views>

#figure(image("../../../figs/phase1/inverter/fig24_pkgE_basis.png", width: 100%),
  caption: [선정 패키지의 기준: (a) 통합 AC-110 루프 안의 인버터 경계와 설계 한계, (b) 슬롯과 출구 띠가 있는 모듈 평면도,
  (c) F-2 자이로이드가 붙은 세라믹 없는 Cu 적층 (패키지 E), (d) 다이별 열저항 사슬 (다이·소결층은 1차원, 나머지는 모듈 CFD
  `mod_jetc_q3.33_c24`). `tools/phase1/inverter/make_pkgE_basis_fig.py`.],
) <fig-td-pkgE-basis>

== 배터리: BYD Short Blade 2.0, 200S1P, `4 × 51` Z/U 액침 매니폴드
<total-batt>
#done[D58 (user, 11-23). 상세: `report/phase1/battery/battery_notes.typ` §1--§2.]

#figure(image("../battery/figs/sb2_row_geometry.png", width: 78%),
  caption: [팩의 한 열 (개략도, `tools/phase1/battery/make_sb2_row_geometry_fig.py`): 셀이 2 mm 간극을 두고 한 줄로 서 있고, 각 간극은 아래쪽 열 공급 헤더의 1.5 × 1.5 mm 슬롯 하나로 공급받아 위쪽 열 회수 헤더로 빠진다. 이런 열 네 개가 주 헤더를 공유한다.],
) <fig-batt-row>

#figure(
  table(columns: (1.2fr, 2fr),
    [항목], [사양],
    [셀], [BYD Short Blade 2.0 (LFP) #cite(<byd2026>) #cite(<batemo_blade2>), 429 × 126 × 20 mm, 3.25 V (보수적 데이터 등급), DCIR 0.65 mΩ (초기; 1.25배 적용)],
    [팩], [200S1P, 공칭 650 V, 89.70 kWh, 496 kg, 704.3 kJ/K],
    [배치], [4열 × 50셀, 2 mm 간극 204개; 바닥 점유 면적 1.12 × 1.82 m],
    [매니폴드], [Z 열 / U 팩; 열 헤더 $a$ = 20 mm, 주 헤더 $A$ = 35 mm (AC-110 8.06 L); 1 mm 판에 1.5 × 1.5 mm 슬롯],
    [주행 모드 (10 L/min)], [발열 1.21 / 4.00 / 9.01 kW (55 / 100 / 150 kW; 초기 DCIR의 1.25배, D65); Δp 0.27 kPa],
    [급속충전 (4.8 C, 10 min)], [발열 71.3 kW; Δp 11.2 kPa (80 L/min) / 24.7 kPa (120 L/min); 120 L/min·입구 30 °C에서 코어 최고 62.6 °C (한계 65 °C)],
    [공차], [슬롯 공차 ±0.05 mm에서 몬테카를로 수율 100 %],
  ),
  caption: [배터리 사양 (`results/phase1/battery/batt_manifold_sb2.json`, `results/phase1/battery/fastcharge_cells.json`, `results/phase1/battery/cfd_batt_sb2.json`).],
)

== 모터 냉각
<total-motor>
#done[D64 (user, 11-29): 참조 모터 BorgWarner HVH250-090, 오일 냉각. 냉각 방식 D53: 엔드와인딩에 AC-110 분사 (수냉식 재킷은 AC-110에서 실패: 층류, $h approx$ 43 대 WEG의 1 957 W/m²K). 상세와 후보 3종 표: `report/phase1/motor/motor_notes.typ` §4. *아직 미결, 논의 필요:* 모터 정격 8 L/min보다 낮은 분기 유량 ([O20]).]

#figure(
  table(columns: (1.2fr, 2fr),
    [최소 요구조건], [값 (출처)],
    [출력], [피크 150 kW / 연속 55 kW, 300 N m, 75 kW/L (DOE EDTT 2024 App. B #cite(<doe2024>))],
    [버스 전압], [공칭 650 V (팩 200S1P, 최대 735 V): 350--400 V급 모터 제외],
    [냉각유로 가는 열], [55 / 100 / 150 kW에서 2.75 / 5.00 / 7.50 kW ($eta_"mot"$ = 0.95 가정, [S3]; HVH250 효율 맵 #cite(<bw_hvh250_sheet>)을 눈으로 읽으면 운전 영역에서 ≈ 0.93--0.958, 따라서 0.92는 참고 경우로만 둠)],
    [냉각유 유량], [$x$ × 10 L/min = 1.5--5.9 L/min (분기 밸브가 결정); 터보 0.21--0.29 × 20 L/min = 4.2--5.8 L/min],
    [터보 지속시간], [*60 s*: 150 kW에서 HVH250 정격 피크 운전 시간 (연속 115--140 kW 초과); 냉각 루프만 보면 40 °C에서 ≈ 17 min (@total-turbo-time, D74). 더 길게 하려면 우리 분사 냉각의 모터 열 모델이 필요 (D60)],
    [온도], [입구 ≤ 85 °C (DOE; 루프에서는 37--48 °C); 냉각유 출구 ≤ 100 °C ([S12])],
    [Δp], [자기 유량에서 ≤ 13.8 kPa (DOE). 현재 25공 × 1.2 mm 링: 11-29부터 링이 ≤ 13.8 kPa에 머물도록 분기비를 제한 (0.9--13.6 kPa; 터보 6.9--13.0 kPa). 제한이 없으면 27 kPa (55 kW / 25 °C), 66 kPa (터보, 25 °C)까지 올라갔는데, 라디에이터 용량이 남는 25 °C에서만 그렇고 40 °C에서는 ≤ 10.5 kPa → 용량 산정 문제 아님. 저온 시동에서는 펌프 속도 제한으로 13.8 kPa 유지 (D75)],
    [참조 모델 (D64)], [*BorgWarner (Remy) HVH250-090 오일 냉각* #cite(<bw_hvh250_sheet>) #cite(<remy_hvh250_specs>): IPM 헤어핀, DC 최대 700 V, 피크 ≈ 310 N m, 600--700 V에서 피크 ≈ 150--180 kW·연속 ≈ 115--140 kW (직렬 고정자, 곡선에서 읽음), 최고 효율 95.8 %, 하우징 포함 48.3 kg (카트리지 ≈ 35 kg), Dexron VI, 입구 ≤ 90 °C, 일반 유량 5--30 L/min, *정격 조건 ≥ 8 L/min*. 이전의 외형 참조: 2016 BMW i3 (125 kW, WEG 재킷, 400 V; #cite(<doe2017>)).],
  ),
  caption: [모터: 루프가 요구하는 것.],
)

#figure(grid(columns: (1fr, 1fr), gutter: 8pt, align: horizon,
    image("../motor/photos/hvh250.png", width: 100%), image("../motor/photos/hvh250_map.png", width: 92%)),
  caption: [참조 모터 BorgWarner HVH250 (D64): 본체 (왼쪽)와 효율 맵 (오른쪽; 눈으로 읽으면 주행점에서 ≈ 0.93--0.958, [S3]는
  0.95 사용). 그림: `refs/datasheets/BorgWarner_HVH250_ProductSheet.pdf` pp. 1--2. 분사 링과 분기 유량은 우리 설계
  (`report/phase1/motor/motor_notes.typ`).]) <fig-comp-motor>

- *대안:* 출력 밀도를 위한 YASA P400 R #cite(<yasa_p400r>) (축방향 자속, 고정자 직접 오일 냉각, 700 V에서 160 kW, 370 N m,
  연속 최대 60 kW / 200 N m, 28.2 kg; 20 L/min 정격, 연속 입구 < 50 °C); 양산 벤치마크로 현대 E-GMP 168 kW 후륜 모터
  (800 V급, 오일 분사; 차량 수준 데이터만).
- *[O20] 낮은 분기 유량 (미결, 논의 필요; user 11-29).* Remy 정격표는 *최소* 냉각유 유량 8 L/min을, BorgWarner 자료는
  "일반 5--30 L/min"을 준다. 우리 분기는 설계점 (100 kW, 40 °C)에서 4.0 L/min, 55 kW / 40 °C에서 1.5 L/min, 40 °C 터보에서
  4.2--5.2 L/min을 보낸다: 40 °C의 모든 점에서 정격보다 낮다. 검토할 선택지: 최소 분기비 $x_min$ (40 °C 최적 $x$ =
  0.15--0.40과 충돌), 모터 내부 재순환, 또는 2.75--5.00 kW에서 저유량으로 충분함을 보이는 모터 열 모델.

== 펌프
<total-pump>
#done[D62 (user, 11-29); 저온 조건 기준을 11-29에 재확인. 상세, 후보 3종 표, 저온 조건 검토: `report/phase1/pump/pump_notes.typ` §3. 데이터시트: `refs/datasheets/pump_cooling_datasheets.bib`.]

#figure(
  table(columns: (1.2fr, 2fr),
    [항목], [사양 / 선정],
    [운전 조건], [평상시: 10 L/min에서 ≤ 51.3 kPa (55 kW / 40 °C), $eta$ = 0.45에서 전력 14.6--19.0 W ([S16]); 필터 F2와 밸브 포트 포함 (D69). 터보: 20 L/min에서 123.6--133.1 kPa, 92--99 W (@total-turbo). 저온 시동: −20 °C, 6.2 L/min, 토출 140 kPa, 모터 분사가 13.8 kPa에 머물도록 펌프 속도 제한 (@total-cold-pump, D75). 급속충전: 80--120 L/min, 별도 충전 펌프],
    [주행 펌프 (선정)], [*Concentric 200 Series e-OP* #cite(<concentric_200eop>): 습식 로터 BLDC 용적식 오일 펌프 (동적 축 실 없음), DC 9--32 V, CAN J1939, IP6K9K, 1.5 kg, *−30 ~ +120 °C*, 사양점 10 L/min·2 bar (Shell Spirax S6), 250--3 500 rpm, 입구 ≥ −0.3 bar. 제품군 페이지: 최대 21 L/min / 8 bar → 20 L/min 터보용 사양은 확인 필요],
    [OP80을 쓰지 않는 이유 (저온 조건)], [*EMP OP80* #cite(<emp_op80>) (30.3 L/min, 550 kPa, 4.3 kg)은 데이터시트상 여유로 터보를 감당하지만 오일 *≥ 0 °C* 정격 ("영하 사용은 용도에 따름"): 저장조 히터 없이는 −20 °C 설계 조건 밖. 예비이자 여과/원복 참조로 유지. Sanhua EOP (0.82 kg, 18--25 L/min, 500 kPa): OEM 질량 하한],
    [충전 펌프 (잠정)], [*MAHLE eP80* #cite(<mahle_ep80>) (1.3--1.6 kg, 12--48 V, CAN/LIN/PWM, −40 ~ +125 °C): 액침유에 기본 대응하는 유일한 후보; 플랫폼 50--235 L/min, ≤ 2 bar (AC-110 120 L/min 정확한 점은 확인 필요). 트랙 1: 120 L/min에서 HX를 뺀 루프 108.3 kPa → HX ≤ 91.7 kPa (78.9 필요; D71), 토출 ≈ 187 kPa],
    [충전 펌프 (예비)], [Concentric 600W #cite(<concentric_600w>) (100 L/min·240 kPa, 18--32 V / 고전압 옵션, WEG 전용 데이터시트); Pierburg CWA 400 #cite(<pierburg_cwa400>) (150 L/min·85 kPa, 12 V, LIN 2.2). EMP WP150 탈락 (7.0--7.25 kg, 50 mm 포트, 버스/트럭급)],
    [여과와 실링 (D9)], [기어/트로코이드 펌프는 1 mm 이물을 통과시키지 못함 → 거친 흡입 스트레이너 + ≤ 20 µm 토출측 필터 (D9에서 허용; D69부터 `calc/phase1/total_design_deprecated/phase2_loop.py`에 Δp 반영, 주행 시 필터 F2 12--13 kPa); AC-110용 FKM/HNBR 정적 실],
  ),
  caption: [펌프: 선정 (D62).],
)

#figure(image("../pump/photos/concentric_200_eop.png", width: 42%),
  caption: [주행 펌프: Concentric 200 시리즈 e-OP 기어 (용적식) 오일 펌프 (D62, 잠정): 주행 10 L/min에서 39.4--51.3 kPa, 터보
  20 L/min에서 133.1 kPa, −20 °C에서 6.20 L/min·140 kPa (저온 시동 규칙, D75). 그림:
  `refs/datasheets/Concentric_200Series_eOP_Datasheet.pdf` p. 1.]) <fig-comp-pump>

== 라디에이터
<total-rad>
#done[D63 (user, 11-29): 보수적이고 카탈로그로 검증된 기준안으로 HYDAC OK-ELD 4.5 확정; Porsche Taycan과 다른 WEG용 EV 라디에이터는 기준안에서 제외. 상세: `report/phase1/cooling/cooling_notes.typ` §3.]

#figure(
  table(columns: (1.2fr, 2fr),
    [항목], [사양 / 선정],
    [기준안 (선정)], [*HYDAC OK-ELD 4.5* 이동식 오일 쿨러 #cite(<hydac>) (E 5.805.3/08.16): 내부 오일 난류기가 있는 Al 바-플레이트 브레이징, DC 12/24 V 팬 0.30 kW, 건조 질량 22.0 kg (오일 5.2 L), 10--12 L/min에서 $U A$ = 300--360 W/K (D51/D52), 카탈로그 자체의 유량 경향으로 $U A = 300 (dot(V)_b \/ 10 "L/min")^(0.565)$ W/K 적용 (D66; 10 L/min 아래는 외삽), AC-110 10 L/min에서 Δp ≤ 5 kPa],
    [열량과 유량], [설계점 4.83 kW (100 kW / 40 °C, $x$ = 0.40 → 4.0 L/min, $U A$ 179 W/K); 주행점 전체 2.39--7.78 kW; 터보 5.52--8.55 kW],
    [Taycan / EV용 WEG 코어를 쓰지 않는 이유], [Porsche Taycan (추정 325--347 W/K)과 다른 양산 EV 라디에이터 (E-GMP, BYD ATTO 3, BMW i3, LEAF, Tesla 1077082-00-C, 120--150 W/K)는 기준안에서 제외: (1) 내부 유로 형상과 면적이 검증되지 않음 (D35/D39 증거 규칙), (2) WEG용으로 제작 (오일 난류기 없는 매끈한 납작관, EPDM 개스킷, ≈ 1.5--2 bar 플라스틱 탱크), (3) 보수적인 질량/팬 경계. ASA TT 11 (3.2 L/min에서 ≈ 75--91 W/K)과 AKG D 시리즈는 HYDAC보다 낫지 않음],
    [개선안과 벤치 확인], [양산 경로: Taycan/E-GMP 전면부 외형 안의 자동차용 Al 바-플레이트 오일 코어 (≈ 5--8 kg) 또는 적층 제조 Al 자이로이드 HX. 우선 시험: AC-110으로 1.5--10 L/min에서 HYDAC $U A$ 벤치 검증 ([S9]): 10 L/min 아래는 외삽 (D66); $U A_10$이 300 대신 250 W/K면 칠러 +0.38 kW],
  ),
  caption: [라디에이터: 선정 (D63).],
)

#figure(grid(columns: (1fr, 1.1fr), gutter: 8pt, align: horizon,
    image("../cooling/photos/hydac_ok_eld_photo.png", width: 100%), image("../cooling/photos/hydac_ok_eld_exploded.png", width: 100%)),
  caption: [라디에이터: HYDAC OK-ELD 공기/오일 쿨러, 단일 팬형 (D63; 4.5 크기 사용, 10 L/min에서 $U A$ 300 W/K, 팬 0.30 kW):
  본체와 분해도 (팬, 슈라우드, 오일 코어). 그림: HYDAC OK-ELD 카탈로그 E 5.805, `refs/datasheets/Hydac_OK-ELD_E5805-3-08-16.html`.]) <fig-comp-rad>

== 칠러와 냉매 루프
<total-chiller>
#note[주행용 칠러 선정 (D68, user 11-29); 열량은 보정된 기준 (D65, D66)에 따름. 급속충전 열은 이 칠러로 가지 않고 충전기로 나간다 (D67, user 11-29: 충전 중에는 차가 서 있으므로, 10분 쓰려고 30--60 kW 칠러를 싣고 다닐 가치가 없음). 2트랙 (D73): 충전소 물-글리콜로 냉각하는 차량 탑재 급속충전 HX (트랙 1) 또는 충전기 쪽 HX (트랙 2). 냉매 루프는 실내 공조와 공유 (user 11-25). 요구조건과 선정 전체: `report/phase1/cooling/cooling_notes.typ` ("칠러와 냉매 루프: 최소 요구조건", "칠러 선정" 장).]

#note[*선정 (D68, user 11-29; `report/phase1/cooling/cooling_notes.typ`):* *Valeo 배터리 칠러*, R-1234yf, 플러그형 전자 팽창밸브,
제품군의 글리콜 기준 ≈ 8--10 kW급 (제품군 "4 ~ 20 kW", 판 132.8 × 62 mm, 무플럭스 진공 브레이징). 이유: 바로 이 용도의 양산
부품 (배터리 냉각유 대 차량 냉매 루프, 실내 증발기와 병렬); 글리콜 정격이 AC-110에 그대로 옮겨지지 않으므로 6.5 kW보다 한
등급 위; 무플럭스 브레이징이 절연유를 깨끗하게 유지; 전자 밸브로 부분 부하 (1.5--6.3 kW) 대응. 미결: Valeo의 AC-110 용량과
Δp (그때까지 30 kPa, [S15]). 대안: Danfoss Micro Plate 칠러 시리즈 (2--15 kW, 데이터·소프트웨어; 벤치 참조), SWEP 오일용 판
(예비). 탈락: Rheinmetall eBTM 2.0 (자체 압축기가 있는 8 kW 완제품, 1006 × 694 × 303 mm). 급속충전 HX (트랙 1, D71): SWEP
B427형 판 묶음, 2-pass, 25장, 120 L/min에서 78.9 kPa (허용 ≤ 91.7 kPa), 경량 프레임 (≈ 17 kg); 충전소 물-글리콜은 ISO 16028형
드라이브레이크 커플링으로.]

#figure(
  table(columns: (1.2fr, 2fr),
    [최소 요구조건], [값 (출처)],
    [주행 열량], [≈ 6.5 kW (설계점 6.29 kW; 주행점 6개에서 1.49--6.29 kW; 40 °C 짧은 터보 6.27 kW, 배터리가 정상상태에 이를 만큼 길면 13.0 kW); 설계점에서 AC-110 6.0 L/min, 50.4 → 15.5 °C; 출구 ≥ 15 °C ([S11])],
    [급속충전 열량], [없음: 평균 30--45 kW, 충전 말기 56--61 kW (`results/phase1/battery/cfd_batt_sb2.json`)는 충전기 쪽으로 (D67, D73, @total-sb2)],
    [AC-110 쪽], [10 L/min에서 Δp 30 kPa 가정 ([S15]: WEG 판 10 kPa × 점도 보정 3); 40 °C 터보 양정 133.1 kPa 중 47 kPa를 차지하므로 AC-110 기준 공급사 수치가 필요],
    [냉매 루프], [AC-110과 분리 (과제); R1234yf (D68); 40 / 25 °C에서 COP 2.5 / 3.5 가정 ([S13]); 설계점에서 칠러만의 압축기 2.52 kW],
    [실내 공조와 공유], [냉매 루프 하나, 전동 압축기 하나: 실내 증발기와 배터리 칠러 병렬, 각각 EXV, 실내 대 배터리 우선순위는 제어로. 실내 부하 ([S26], @total-power): 40 °C 정상 1.5 kW 전력 ≈ COP 2.5에서 3.75 kW 열; 급속 냉방 3 kW ≈ 7 kW 열 #cite(<farrington1999>). → 냉매 용량 설계점 정상 ≈ 6.29 + 3.75 = 10.0 kW (급속 냉방 중 ≈ 13.3 kW; 긴 터보 16.8 kW); 압축기 2.52 + 1.5 ≈ 4.0 kW 전력. 두 증발기의 COP는 같다고 가정 (실제로는 실내 증발기가 더 높은 온도에서 운전). 급속충전 중 압축기는 실내만 담당 (D67).],
    [참조 모델 (주행)], [Hanon, MAHLE, Valeo 제품 팀 조사: 브레이징 판형 HX + 전자 팽창밸브; 표준급 3--7 kW, ≈ 180 × 80 × 70 mm, 1.0--1.8 kg, 5--15 kPa (WEG); 고출력급 8--15 kW, ≈ 220 × 90 × 110 mm, 2.0--3.2 kg (`report/team_brief/2026_11_16_discussion/` 칠러 시트). 오일 기준 6.5 kW → 표준급 상단 또는 고출력급 하단: WEG 정격은 AC-110에 그대로 옮겨지지 않음 (오일 쪽 $h$가 낮음)],
    [급속충전 냉각 (D67, D73)], [충전기로 열 방출, 2트랙: 트랙 1 차량 탑재 AC-110 / 충전소 물-글리콜 판형 HX (B427형 판 묶음, 2-pass, 25장, 경량 프레임 ≈ 17 kg, 120 L/min에서 78.9 kPa; D71); 트랙 2 충전기 쪽 HX·펌프·유체 관리 (`report/phase1/cooling/cooling_notes.typ`)],
  ),
  caption: [칠러와 급속충전 냉각: 루프가 요구하는 것.],
)

#figure(grid(columns: (0.8fr, 1.2fr), gutter: 8pt, align: horizon,
    image("../cooling/photos/valeo_chiller.png", width: 100%), image("../cooling/ch1_duty.png", width: 100%)),
  caption: [주행용 칠러: Valeo 배터리 칠러 (D68; 브레이징 판형, R-1234yf, 글리콜 기준 ≈ 8--10 kW급; 그림: Valeo 배터리 칠러
  페이지)와 AC-110에서 감당해야 할 열량 (≥ 6.5 kW; 긴 터보는 13.0 kW).]) <fig-comp-chiller>

#figure(image("../cooling/ch7_fc_two_track.png", width: 100%),
  caption: [급속충전 냉각, 2트랙 (D73): 트랙 1 차량 탑재 HX (경량 프레임의 SWEP B427형 판 묶음, 충전소 물-글리콜)와 트랙 2
  충전기 쪽 HX (AC-110을 밖으로 순환). 상세는 `report/phase1/cooling/cooling_notes.typ`.]) <fig-comp-fc>

== 밸브, 탱크, 필터, 배관
<total-bop>
#done[D69 (user 11-29), V3는 D70, V5 없는 상시 닫힘 V2는 D71 (user 11-30). 선정은 아래 표; 요구조건, 이유, 데이터시트 값은 `report/phase1/small_parts/small_parts_notes.typ`. D54는 이 부품과, 공개된 경우 데이터시트 질량으로 계산 (@app-separate).]

#figure(
  table(columns: (0.35fr, 1fr, 1.6fr),
    [태그], [기능], [선정안],
    [V1], [분기 밸브 (3방향, 비례)], [Rheinmetall 비례 냉각수 밸브: ≤ 60 L/min, 60 L/min에서 < 350 mbar (Kv ≈ 6.1 → 포트당 10 L/min에서 1.1 kPa, 20 L/min에서 4.6 kPa), −40 ~ +90 °C (인버터 출구 ≤ 50 °C에 위치 ✓), 유지 전류 없음; 부분 닫힘으로 균형 조정; $x$ 0.15--1.0],
    [V2], [급속충전 차단, 급속충전 분기에 밸브 2개], [Rheinmetall 2방향 초고유량 인라인 포핏 밸브, *상시 닫힘* (D71, 11-30): 85 L/min에서 140 mbar, ≤ 150 L/min → 120 L/min에서 개당 22.7 kPa; 직렬로 닫힌 두 밸브가 주행 중 차단벽, 주행 중 전력 불필요; 트랙 2는 V2 불필요 (`small_parts_notes.typ`, `cooling_notes.typ` D71/D73)],
    [V3], [라디에이터 바이패스 (저온 시동)], [위치 피드백이 있는 Rheinmetall 3방향 전환 밸브, High Flow CSV (D70, 11-30): ≤ 50 L/min, 25 L/min에서 < 200 mbar (Kv 3.35), −40 ~ +140 °C, 고장 시 위치 "라디에이터 통과", 예열 중에만 통전; 질량 ≈ 0.5 kg (가정). AMOT 왁스 밸브를 대체 (53.6--99.7 °C에 맞는 엘리먼트 없음, 7.5 kg)],
    [V4], [주행 펌프 토출 릴리프], [직동식 카트리지 1.7 bar 설정, 필터 상류 (DOE 인버터 입구 ≤ 25 psi)],
    [V5], [역지 밸브, 급속충전 분기], [*삭제* (D71): 상시 닫힘 V2 (트랙 1)나 차량 탑재 급속충전 장치가 없는 경우 (트랙 2)에는 불필요; V2가 상시 열림이라면: Circle Seal 264A1-10PP (D72)],
    [F1 / F2 / F3], [스트레이너 / 필터 / 급속충전 스트레이너], [Concentric 기준 흡입 메시; HYDAC LF 30, Betamicron BN4HC 10 µm, 바이패스, 막힘 표시기; DN32 바스켓 스트레이너 ≈ 0.5 mm],
    [T], [팽창 탱크], [*6 L* (급속충전 트랙 1 분기 포함 47.1 L의 팽창 + 여유 1 L; T1, 11-30), PA66-GF30 또는 Al, 탈기, *제습 브리더로 대기 개방* (압력 캡 없음: 팩을 대기압 근처로 유지, T3), 저수위 스위치, 주행 펌프 위쪽],
    [P], [배관], [주행 내경 16 mm PTFE 또는 FKM 내층 오일 호스 (SAE J30 R7급); 흡입 20 mm ≤ 0.5 m; 급속충전 32 mm Al 관],
    [C, S], [커플링, 센서], [ISO 16028형 드라이브레이크 DN25 (충전소 냉각수); NTC 6개, 압력 센서 1개, 수위 스위치, 급속충전 유량계],
  ),
  caption: [소형 부품: 선정 (D69). 실링은 FKM 또는 HNBR; AC-110 엘라스토머 목록은 아직 확인 필요.],
)


- *분기 밸브:* 3방향, 외기 온도에 따라 $x$ = 0.15--0.59 설정 (터보 0.21--0.29, @total-split); 균형용 압력강하 최대 24 kPa.
- *급속충전 차단 밸브 (트랙 1):* 80--120 L/min에서 배터리를 급속충전 HX로 연결한다. 120 L/min을 통과시키는 자동차용 3방향 냉각수 밸브는 없으므로 (Rheinmetall 3방향 제품군 ≤ 50 L/min), V2 = 급속충전 분기의 2방향 초고유량 포핏 밸브 2개, *상시 닫힘* (D71): 120 L/min에서 개당 22.7 kPa, 주행 중 전력 불필요, 직렬 차단벽 2개, 역지 밸브 V5 없음. 급속충전 중에는 정지한 용적식 주행 펌프가 주행 루프를 막는다 (D62). 충전 중 밸브가 닫힌 채로 남으면 급속충전 유량계와 끝단 위치 스위치가 충전 전류를 인터록한다. 트랙 2 (충전기 쪽 HX)는 V2도 V5도 필요 없다: 분리하면 드라이브레이크 커플링이 분기 끝을 막는다 (D73).
- *팩 압력 (T3, user 11-30: 가장 싼 안전한 선택):* 액침 팩의 셀 공간 (간극)을 대기압 근처로 유지하므로, 넓고 평평한 외함 벽은 ≈ 30 kPa 설계 (간극 Δp + 정수두 + 여유) 이상의 압력 정격이 필요 없다: 탱크는 제습 브리더로 대기 개방 (캡 없음), 팩 출구 헤더는 항상 탱크와 열려 있다 (그 사이에 밸브 없음; 급속충전 중에는 급속충전 흡입 분기, V2, 스트레이너가 그 노드 뒤에 있음). 저항 요소 (V2, 배관, HX)는 입구 헤더 상류에 있으므로 *공급 매니폴드와 헤더* (닫힌 덕트)가 압력을 받는다: eP80 최대 2 bar 정격 (막힘에도 견딤, 릴리프 밸브 불필요). 트랙 2: 충전기는 차량 탱크 압력으로 유량을 돌려보낸다 (충전기 펌프를 회수 쪽에 두거나 압력 조정기).
- *인버터 매니폴드:* 20 L/min에서 ≤ 10.7 kPa여야 터보에서 인버터가 ≤ 13.8 kPa에 머문다 (코어 3.06 kPa). 1단계의 3.8 kPa 여유를 $V^2$로 늘리면 15.2 kPa ✗ (@total-turbo).
- *필터:* 1 mm보다 큰 것은 통과시키지 않는다 (DOE 입자 규칙). 기어식 주행 펌프 (D62)에는 거친 흡입 스트레이너와 ≤ 20 µm
  토출측 필터가 필요하다 (D9에서 허용; D69부터 Δp 반영).
- *흡입관:* 펌프를 저장조와 같은 높이나 아래에, 내경 20 mm로 ≤ 0.5 m, 그래야 −20 °C에서 펌프 입구가 ≥ −0.3 bar (게이지)
  (16 mm 관은 10 L/min·170 cSt에서 14.6 kPa/m 손실; `report/phase1/pump/pump_notes.typ` §3).
- *배관:* 내경 16 mm, 6 m (임시값, [S14]); $"Re"$ 1 490--2 040 → 층류, 천이 근처.

#figure(image("../small_parts/sp1_layout.png", width: 100%),
  caption: [주행 루프와 급속충전 루프 (트랙 1)에서 소형 부품의 위치. `report/phase1/small_parts/small_parts_notes.typ`.]) <fig-comp-sp>

#figure(image("../small_parts/sp7_v3_final.png", width: 100%),
  caption: [라디에이터 바이패스 V3: 위치 피드백이 있는 Rheinmetall 3방향 전환 밸브 (D70); 고장 시 라디에이터 통과,
  예열 중에만 통전.]) <fig-comp-v3>

= 통합 루프 (2단계 보고서와 과정 기록 통합)
<total-loop>
2026-11-25에 예전 세 절을 합쳤다: 2단계 보고서와 과정 기록 (11-20에 `report/phase2/*.tex`에서 변환; 원본은 커밋
"report: split by part" 이전 git 기록)과 11-23의 급속충전 갱신. 수치는 이후 재계산 결과 (`jetc` 인버터, SB 2.0 배터리,
D65--D75). 배터리 간극 모델과 CFD: `report/phase1/battery/battery_notes.typ`; 모터 분사 대 재킷: `report/phase1/motor/motor_notes.typ`.

#note[*한 줄로 본 계산 흐름.* 운전점 → 열부하 (@total-loads) → 온도 사슬과 분기비 (@total-split) → 압력강하와 펌프
(@total-dp) → 급속충전 모드 (@total-sb2) → 터보 모드 (@total-turbo) → 모든 모드의 동력 계통 (@total-power). 분리형
기준안: @app-separate.

*재현:* `.venv/bin/python calc/phase1/total_design_deprecated/phase2_loop.py`, `calc/phase1/total_design_deprecated/separate_baseline.py`, `tools/phase1/total_design_deprecated/make_phase2_figs.py`,
`tools/make_tikz_figs.py`.]

== 기준과 한계
<total-basis>
#figure(
  table(columns: (0.9fr, 2.6fr, 0.9fr),
    [부품], [한계], [출처],
    [모터, 인버터], [피크 150 kW (2017판: 100 kW) / 연속 55 kW; 냉각유 ≤ 10 L/min, 입구 ≤ 85 °C, Δp ≤ 2 psi (13.8 kPa), 입구 압력 ≤ 25 psi, 입자 1 mm; DC 버스 650 V (525--775); 절연 3 kV], [DOE EDTT 2024 App. A, B #cite(<doe2024>)],
    [배터리], [운전 −30 ~ +65 °C, 보관 −40 ~ +75 °C; 최대 전압 제한 없음; 300 Wh/kg; 30 °C에서 10 min 안에 80 % 급속충전], [USABC EV 목표 2025-10-06 (셀) #cite(<usabc2025>)],
    [배터리 (문헌)], [셀 15--35/40 °C, 셀 간 편차 ≤ 5 K], [팀 자료, 배터리 리뷰],
    [구동 시스템], [\$4/kW, 50 kW/L (2025); 800 V에서 200 kW (2030)], [DOE EDTT 2024 Table 3 #cite(<doe2024>)],
    [우리 목표], [$T_(j,"max")$ ≤ 150 °C (절대 175 °C); 배터리 입구 30 °C ([S10]); 모터 냉각유 출구 ≤ 100 °C ([S12]); 배터리 셀 ≤ 65 °C (USABC 2025 운전 한계, user 11-30)], [1단계; 자체; USABC],
  ),
  caption: [2단계에서 쓰는 한계 (2026-11-17 확인).],
)

- *최신인가?* 2024년 EDTT 로드맵이 2017년판을 대체한다. 냉각 지침은 같고, 공칭 피크만 100에서 150 kW로 올랐다. USABC
  2025가 2020 목표를 대체한다: 420 V 상한은 없어졌고 ([O1], 해결), 10분 급속충전이 요구된다 ([O2], D58로 대응).
- *세 온도 영역이 나온다.* 배터리는 30 °C를 원하고, 인버터와 모터는 입구 85 °C까지 받아들인다. 그래서 배터리가 먼저
  오고 그 출구가 인버터를 공급한다.
- *1단계에서:* 유체 AC-110 (`calc/fluids.py`); 패키지 E 위의 인버터.

== 구조와 운전 모드
<total-arch-modes>
@fig-pid 참조.

- *주행 모드 (D46):* 배터리 → 펌프 → 인버터 → 분기: 분기 1 ($x$) 모터 → 라디에이터; 분기 2 ($1 - x$) 바이패스 →
  칠러; 합류 → 배터리. [S1] 배터리와 인버터를 직렬로 지나는 하나의 유량 10 L/min. [S2] 펌프와 배관에서는 열교환 없음.
- *급속충전 모드 (D58, D67, D73):* 배터리 → 급속충전 HX → 배터리, 80--120 L/min; 트랙 1은 차량 충전 펌프와 충전소 물-글리콜로 냉각되는 차량 탑재 HX, 트랙 2는 충전기 쪽 펌프와 HX; 주행 부품과 주행용 칠러는 밸브로 차단 (@total-sb2).
- *터보 모드 (user 11-25):* 주행 모드와 같은 배치, 주행이 150 kW일 때 주행 펌프 20 L/min (@total-turbo).
- *저온 시동 (D75):* 라디에이터 바이패스 (V3), 칠러 분기는 열되 칠러는 정지, 모터 분사 13.8 kPa에 맞춘 펌프 속도 제한 (@total-cold).

#heading(level: 4, numbering: none, outlined: false)[모드와 제어 표 (11-30)]
각 모드에서 부품이 하는 일 (@tab-modes)과 모드 사이를 옮기는 규칙 (@tab-control). 표시: [D] = 기록된 결정이나 이
노트에서 가져옴; [P] = 이 표와 함께 제안 (user 11-30), 아직 별도의 설계 결정은 아님.

#figure(
  table(columns: (1.05fr, 1fr, 0.8fr, 1.35fr, 0.85fr, 0.85fr, 1fr, 0.6fr, 0.7fr),
    [모드], [주행 펌프 P], [충전 펌프 CP], [V1 분기 (모터 + 라디에이터로 가는 $x$)], [V2 (2개, 급속충전)], [V3 라디에이터 바이패스], [칠러 / 압축기], [라디에이터 팬], [루프 유량],
    [주행, 55--150 kW (`cont`, `peak`, `p150`)], [작동, 가변 속도 [D]], [정지 [D]], [외기에 따라 $x$ = 0.15--0.59 (운전점별 최적), 모터 분사가 13.8 kPa 이하가 되도록 상한 [D, D46]], [닫힘, 무전원 (상시 닫힘) [D, D71]], [무전원 = 라디에이터 통과 [D, D70]], [작동; e-밸브가 칠러 출구 15 °C 이상 유지 [D, S11]], [작동 (0.30 kW) [D]], [10 L/min [D]],
    [터보, 150 kW (자체 확장)], [작동, 20 L/min [D, D60]], [정지], [$x$ = 0.21--0.29 [D]], [닫힘], [라디에이터 통과], [작동 (짧은 터보 6.27 kW) [D]], [작동], [20 L/min [D]],
    [저온 시동, −20 °C (예열)], [작동, 모터 분사 = 13.8 kPa가 되도록 속도 제한 [D, D75]], [정지], [모터 쪽 5.83 L/min ($x$ ≈ 0.94) + 정지한 칠러 분기 0.37 L/min [D, D75]], [닫힘], [전원 인가 = 바이패스 [D, D70]], [분기는 열림, 칠러·압축기 정지 [D, D75]], [정지 [D]], [6.2 L/min [D]],
    [급속충전, 트랙 1 (정차)], [정지; 정변위 펌프가 주행 루프를 막음 [D, D62]], [작동, 80--120 L/min (MAHLE eP80) [D]], [사용 안 함 (주행 유량 없음)], [둘 다 전원 인가 = 열림 [D, D71]], [무관 (유량 없음)], [주행용 칠러 정지; 열은 급속충전 HX를 거쳐 충전소 물-글리콜로 [D, D67]], [정지], [급속충전 분기 80--120 L/min [D]],
    [급속충전, 트랙 2], [정지], [미장착; 충전기가 펌핑 [D, D73]], [사용 안 함], [미장착 [D, D73]], [무관], [정지; HX는 충전기에], [정지], [충전기가 결정],
  ),
  caption: [운전 모드별 부품 상태 (과제 항목 1 "제어"; D46, D60, D62, D67, D70, D71, D73, D75에서).],
) <tab-modes>

#figure(
  table(columns: (0.9fr, 2.2fr, 0.9fr, 1.1fr),
    [항목], [규칙], [센서], [근거],
    [배터리 입구 온도], [목표 30 °C; 칠러 e-밸브와 분기비 $x$가 조절], [배터리 입구 NTC], [[D, S10]],
    [칠러 출구], [15 °C 이상 (결로 방지, 셀 한계)], [칠러 출구 NTC], [[D, S11]],
    [분기비 $x$], [외기 온도와 주행 출력에 따른 조회표 (`calc/phase1/total_design_deprecated/phase2_loop.py` 최적값 표), 모터 분사 13.8 kPa 상한으로 제한], [외기, 모터 출구 NTC, 펌프 출구 압력], [[D] 조회값; [P] 조회표 방식],
    [주행 펌프 속도], [주행 10 L/min, 터보 요청 시 20 L/min; 저온 시동에서는 펌프 출구가 분사부 13.8 kPa에 해당하는 140 kPa에 이를 때까지 속도 증가], [펌프 출구 압력], [[D] 유량; [P] 압력을 되먹임 신호로 사용],
    [저온 시동 → 주행], [모터 출구 NTC가 약 50 °C를 넘으면 V3 무전원 (히스테리시스 포함); 오일이 묽어지면 펌프 속도 제한을 풀어 루프가 10 L/min으로 복귀], [모터 출구 NTC, 펌프 출구 압력], [[D] V3 전환점 (D70); [P] 압력에 따른 속도 제한 해제],
    [터보 종료], [60 s 후 (모터 정격 피크 시간); 냉각 쪽은 약 17 min 허용], [타이머, 인버터 입구 NTC], [[D, D74]],
    [급속충전 진입 (트랙 1)], [정차 및 충전소 커플링 연결 → 주행 펌프 정지 → V2 열림 (끝단 스위치로 확인) → eP80 작동 → 급속충전 유량계에 유량이 있을 때만 충전 전류 허용], [V2 끝단 스위치, 급속충전 유량계], [[D] 인터록; [P] 단계 순서],
    [과압], [펌프 출구의 릴리프 V4 1.7 bar, 필터 상류 (DOE 입구 25 psi 이하)], [-- (수동)], [[D]],
    [고장 안전, 전원 상실], [V3 → 라디에이터 통과; V2 → 닫힘 (주행 루프를 급속충전 분기와 분리); V1은 그 자리에 유지 (유지 전류 없음)], [--], [[D, D70, D71]; V1은 Rheinmetall 자료],
    [냉각유 부족], [탱크 저수위 스위치 → 경고와 출력 제한], [수위 스위치], [[D] 스위치; [P] 대응],
    [필터], [F2 막힘 표시기 → 정비 경고; 3 bar 바이패스는 1.7 bar 릴리프 아래에서는 열리지 않음], [F2 Δp 표시기], [[D]],
  ),
  caption: [제어 변수, 모드 전환과 고장 안전. 미결 [P]: $x$의 조회표 방식; 저온 시동 되먹임으로 펌프 출구 압력 사용 (나머지 루프 저항을 알아야 함; 대안: 오일 온도에 따른 고정 속도 일정); 냉각유 부족 시 대응.],
) <tab-control>

#heading(level: 4, numbering: none, outlined: false)[라디에이터가 모터 분기에 있는 이유]
- 두 분기가 칠러 앞에서 그냥 다시 합쳐진다면 $x$로 칠러 열량을 바꿀 수 없다 (총 열량이 같음).
- 한쪽 분기가 먼저 라디에이터를 지날 때만 $x$가 칠러에서 라디에이터로 열을 옮긴다.
- 모터 분기는 가장 뜨거운 냉각유를 나르며, 공기 라디에이터는 거기서 가장 잘 작동한다.

== 열부하
<total-loads>
#figure(
  table(columns: (0.7fr, 1.6fr, 1.6fr),
    [부품], [모델], [55 / 100 / 150 kW에서 값],
    [인버터], [$Q_"inv" = P_"ac" (1 \/ eta_"inv" - 1)$, $eta_"inv"$ = 0.98 (1단계)], [1.12 / 2.04 / 3.06 kW],
    [모터], [$Q_"mot" = P_"ac" (1 - eta_"mot")$, $eta_"mot"$ = 0.95 ([S3], 팀 자료; 손실 맵 없음)], [2.75 / 5.00 / 7.50 kW],
    [배터리], [$Q_"batt" = 200 thin I^2 R_"cell"$, $I = P_"ac" \/ (eta_"inv" V_"nom")$, 모든 모드에서 $R_"cell"$ = 1.25 × 0.65 mΩ (D65; 11-29까지 코드는 주행 모드에 0.65 mΩ 사용) ([S4]: $I^2 R$만)], [1.21 / 4.00 / 9.01 kW],
    [합계], [], [5.08 / 11.05 / 11.77 kW (150 kW는 배터리 1.21 kW로)],
  ),
  caption: [열부하 (`calc/phase1/total_design_deprecated/phase2_loop.py`, `CASES`).],
)

- *[O3] 피크를 정상상태로 간주.* 4.00 kW 배터리 피크는 30 s 동안이다. 정상상태로 보면 팩을 지나며 냉각유가 13.5 K
  오르지만, 30 s 동안 냉각되지 않는 셀은 0.17 K만 오른다. 100 kW 경우는 상한이며, 그래도 칠러는 이것으로 정한다.
- *150 kW:* 배터리 자체의 150 kW 펄스 (235 A, 9.01 kW)는 30 s에 셀을 0.38 K 데우므로, `p150` 경우는 배터리를 연속
  발열 1.21 kW로 둔다 (D53).
- *대체됨:* Samsung SDI 94 Ah 177S1P #cite(<sdi94>) (2단계 시제품): 1.30 / 4.30 / 9.68 kW.

== 루프 모델과 분기비
<total-split>
#heading(level: 4, numbering: none, outlined: false)[온도 사슬]
$C = rho c_p dot(V)$ (물성은 각 부품 온도에서):
$ T_("inv,in") = T_("bat,in") + Q_"batt" \/ C, quad T_("inv,out") = T_("inv,in") + Q_"inv" \/ C, quad
  T_("mot,out") = T_("inv,out") + Q_"mot" \/ (x C) $
$ T_("rad,out") = T_"amb" + (T_("mot,out") - T_"amb") e^(-U A \/ (x C)), quad
  T_("ch,out") = (T_("bat,in") - x T_("rad,out")) \/ (1 - x) $
- 라디에이터: $C_"air" >> C_"oil"$이므로 $epsilon = 1 - e^(-"NTU")$ #cite(<incropera2011>), $"NTU" = U A \/ (x C)$,
  $U A = U A_10 (x dot(V) \/ 10 "L/min")^(0.565)$, $U A_10$ = 300 W/K: HYDAC 카탈로그 자체의 10--20 L/min 경향을 10 L/min
  아래로 외삽 (D66; 11-29까지 코드는 모든 분기 유량에서 300 W/K 유지).
- 칠러: 출구 온도는 합류 흐름이 배터리 목표 30 °C가 되도록 정해진다.
- 에너지 수지 $Q_"rad" + Q_"ch" = Q_"tot"$는 1 % 안에서 닫힌다 (코드에서 확인).
- 인버터 접합부: $T_j = 65 + (T_(j,65) - 65)(P \/ 100 "kW")^(0.97) + 1.05 (T_("inv,in") - 65)$, $T_(j,65)$ = 152.5 °C.
  [O6] 기울기 1.05와 지수 0.97은 `jetc`가 아니라 A + E (1단계 FD)의 값이다.

#heading(level: 4, numbering: none, outlined: false)[분기비]
각 점에서 $x$를 0.05--0.99로 훑는다. 실현 가능한 $x$ 중 칠러 열량이 가장 작은 것을 고른다. 실현 가능 = 칠러 출구
≥ 15 °C, 모터 출구 ≤ 100 °C, 모터 입구 ≤ 85 °C, 인버터 입구 ≤ 65 °C, 배터리 입구 목표 도달. 실현 가능한 $x$가 없으면
(D66 이후 150 kW / 40 °C, 10 L/min) 칠러 출구 한계만 완화한 분기를 보이고 표시한다.

#figure(image("../../../figs/phase1/total_design_deprecated/fig16_loop_split.png", width: 100%),
  caption: [분기비 $x$에 따른 칠러 열량 (실선: 실현 가능; 점: 선택). `tools/phase1/total_design_deprecated/make_phase2_figs.py`, 11-29 재생성 (D65, D66).],
) <fig-split>

#figure(
  table(columns: (1.5fr, 0.6fr, 0.6fr, 0.6fr, 0.6fr, 0.6fr, 0.6fr),
    [], [100 kW, 25 °C], [100 kW, 40 °C], [55 kW, 25 °C], [55 kW, 40 °C], [150 kW, 25 °C], [150 kW, 40 °C#super[r]],
    [발열 인버터 / 모터 / 배터리 [kW]], [2.04 / 5.00 / 4.00], [2.04 / 5.00 / 4.00], [1.12 / 2.75 / 1.21], [1.12 / 2.75 / 1.21], [3.06 / 7.50 / 1.21], [3.06 / 7.50 / 1.21],
    [합계 [kW]], [11.05], [11.05], [5.08], [5.08], [11.77], [11.77],
    [분기비 $x$], [0.59], [*0.40*], [0.59], [0.15], [0.54], [0.46],
    [라디에이터 유량 / $U A$ [L/min / W/K]], [5.9 / 223], [4.0 / 179], [5.9 / 223], [1.5 / 103], [5.4 / 212], [4.6 / 193],
    [배터리 입구 → 인버터 입구 [°C]], [30.0 → 43.5], [30.0 → 43.5], [30.0 → 34.1], [30.0 → 34.1], [30.0 → 34.1], [30.0 → 34.1],
    [인버터 출구 / 모터 출구 [°C]], [50.4 / 78.6], [50.4 / 91.9], [37.9 / 53.6], [37.9 / 99.7], [44.5 / 90.9], [44.5 / 99.0],
    [라디에이터 출구 / 칠러 출구 [°C]], [40.3 / 15.2], [51.7 / 15.5], [33.0 / 25.7], [45.9 / 27.2], [42.7 / 15.0], [54.4 / *9.2*],
    [라디에이터 / 칠러 열량 [kW]], [6.79 / 4.33], [4.83 / *6.29*], [3.60 / 1.49], [2.39 / 2.70], [7.78 / 4.04], [6.13 / 5.69],
    [압축기 [W]], [1 238], [2 516], [425], [1 080], [1 155], [2 277],
    [인버터 $T_(j,"max")$ [°C]], [129.9], [129.9], [81.5], [81.5], [*162.0*], [*162.0*],
    [펌프 양정 [kPa] / 동력 [W]], [40.7 / 15.1], [41.3 / 15.3], [43.1 / 16.0], [51.3 / 19.0], [39.4 / 14.6], [40.7 / 15.1],
    [에너지 수지 오차 [%]], [+0.72], [+0.72], [+0.16], [+0.16], [+0.39], [+0.39],
  ),
  caption: [선택한 분기비에서의 열수지 (`results/phase1/total_design_deprecated/phase2_loop.json`, D65/D66 반영 11-29 재계산). 굵게: 용량 산정값, 목표를 넘는 150 kW 접합부 온도, 15 °C 미만의 칠러 출구. #super[r] 실현 가능한 분기 없음: 칠러 출구 한계만 완화하여 표시 (D66).],
) <tab-balance>

#heading(level: 4, numbering: none, outlined: false)[읽는 법]
- *25 °C:* 더 많은 유량이 라디에이터를 지난다 ($x$ = 0.54--0.59, 모터 분사 링의 DOE 13.8 kPa로 제한); 칠러는 여전히
  돈다 (55 kW에서 1.49 kW).
- *40 °C:* 인버터 출구 (38--50 °C)가 외기와 가까워서 뜨거운 모터 쪽 흐름만 라디에이터를 쓸 수 있다. 최적 $x$ = 출구
  100 °C 한계가 허용하는 최소 모터 유량 (55 kW에서 0.15, 100 kW에서 0.40). 이런 작은 분기 유량에서 라디에이터 $U A$는
  103--179 W/K에 불과하다 (D66).
- *→ $x$는 외기 온도를 따라가야 한다.* 분기가 없으면 100 kW에서 칠러가 6.29 kW 대신 11.05 kW를 맡는다 (−43 %).
- *[O7] 10 L/min·40 °C의 150 kW: 실현 가능한 분기 없음.* 라디에이터 $U A$가 분기 유량과 함께 줄어들어, 5.69 kW를 맡으려면
  칠러 출구가 9.2 °C까지 내려가야 한다 (한계 15 °C, [S11]). 이것이 터보 모드가 해결하려는 150 kW 발열 문제다: 10 L/min
  상한을 20 L/min으로 풀면 (@total-turbo) 40 °C에서 150 kW가 6.27 kW (설계점과 같음)로 가능해지고, 접합부 온도는
  162.0에서 140.1 °C로 내려간다. 10 L/min 열은 문제를 기록하려고만 보인다.
- *[O16] 10 L/min에서 150 kW 접합부:* $T_(j,"max")$ = 162.0 °C, 목표 150 °C 초과 (절대 175 °C 미만). 예전의 139.8 °C는
  혼합 추정값이었다 (1단계 FD 모델에 F-2 레인 CFD 계수); 모듈 CFD는 `par`조차 158.9 °C를 준다. 분리형 루프는 더 나쁘다
  (190.2 °C). → 터보 유량으로 해결 (140.1 °C, @total-turbo).

#heading(level: 4, numbering: none, outlined: false)[설계점 (100 kW, 40 °C)의 민감도]
#figure(
  table(columns: (1.6fr, 0.5fr, 0.8fr),
    [변경], [$x$], [칠러 [kW]],
    [기준 ($U A_10$ 300 W/K ∝ $dot(V)^(0.565)$, $eta_"mot"$ 0.95, 배터리 입구 30 °C)], [0.40], [6.29],
    [$U A_10$ 250 W/K], [0.34], [6.67],
    [$U A_10$ 500 W/K], [0.50], [5.26],
    [배터리 입구 35 °C], [0.53], [5.69],
    [$eta_"mot"$ 0.94 (HVH250 맵, 운전 영역 아래쪽)], [0.41], [*실현 불가*: 칠러 출구 13.6 °C (6.52 kW)],
    [$eta_"mot"$ 0.93 (HVH250 맵, 가장 낮게 읽은 값)], [0.47], [*실현 불가*: 칠러 출구 7.8 °C (6.78 kW)],
    [$eta_"mot"$ 0.93--0.94 + 냉각기 2개 직렬 ($U A_10$ 600)], [0.51--0.52], [5.04--5.13],
    [$eta_"mot"$ 0.92 (참고용: HVH250 맵보다 낮음)], [--], [냉각기 2개로도 실현 불가],
  ),
  caption: [민감도 (`results/phase1/total_design_deprecated/phase2_loop.json`, `sens`).],
)
[O8] 모터 효율이 라디에이터가 얼마나 필요한지를 정한다. 참조 모터의 맵 (HVH250-090, 눈으로 읽음)은 운전 영역에서
≈ 0.93--0.958을 주므로 0.92는 모터보다 낮아 참고로만 둔다. 그러나 0.93--0.94에서 이미 100 kW / 40 °C 점은 칠러 출구
7.8--13.6 °C가 필요하다 (한계 15 °C, [S11]); 냉각기 하나를 직렬로 더하면 회복된다 (칠러 5.0--5.1 kW). 이 점은 30 s 피크를
정상상태로 본 것이므로 ([O3]) 실제 여유는 더 크지만, 0.95는 경계에 있다 (칠러 출구 15.5 °C): 우리 운전점의 손실 맵이
냉각기 하나로 충분한지를 결정한다.

== 압력강하와 펌프
<total-dp>
두 분기는 병렬이다: 낮은 쪽에 균형 밸브를 두고, 펌프는 높은 쪽을 본다.

#figure(
  table(columns: (1.6fr, 0.6fr, 0.6fr, 0.6fr, 0.6fr, 0.6fr, 0.6fr),
    [항목 [kPa]], [100 kW, 25 °C], [100 kW, 40 °C], [55 kW, 25 °C], [55 kW, 40 °C], [150 kW, 25 °C], [150 kW, 40 °C],
    [배터리 (매니폴드 + 간극)], [0.27], [0.27], [0.27], [0.27], [0.27], [0.27],
    [인버터 `jetc` + 매니폴드], [4.7], [4.7], [4.7], [4.7], [4.7], [4.7],
    [배관 6 m, 내경 16 mm, 피팅], [5.8], [5.8], [7.1], [7.1], [6.3], [6.3],
    [필터 F2 (HYDAC LF 30, 10 µm) + 흡입 스트레이너 F1], [12.2], [12.2], [13.0], [13.0], [13.0], [13.0],
    [분기 1: 모터 분사 + 라디에이터 5 kPa × $x$ + V1, V3 포트], [17.8], [8.8], [18.1], [1.7], [15.2], [11.3],
    [#h(1em) 그중 모터 분사 (DOE ≤ 13.8)], [13.5], [6.2], [13.6], [0.9], [11.3], [8.2],
    [분기 2: 칠러 30 kPa × $(1 - x)$ + V1 포트], [12.5], [18.4], [12.5], [26.3], [14.0], [16.5],
    [균형 밸브], [5.3], [9.6], [5.6], [24.6], [1.1], [5.2],
    [*펌프 양정*], [*40.7*], [*41.3*], [*43.1*], [*51.3*], [*39.4*], [*40.7*],
  ),
  caption: [10 L/min에서의 압력강하 (`results/phase1/total_design_deprecated/phase2_loop.json`, `dp`).],
) <tab-dp>

- *[O9] 펌프:* 39.4--51.3 kPa, 14.6--19.0 W (필터·밸브 포트 이전 25.3--37.6 kPa, D69: 필터가 12--13 kPa를 더하며 대부분은 하우징). 55 kW / 40 °C에서 가장 높다 (유량 대부분이 칠러 분기로 감). 펌프 토출 ≤ 51 kPa로 릴리프 170 kPa보다 훨씬 낮다. 펌프 동력은 압축기의 1--2 % 미만 → 남은 Δp 가정은 용량 산정을 바꾸지 않는다.
- *DOE 확인:* 인버터 4.7 kPa ≤ 13.8 ✓. 분기비를 DOE 한계로 제한한 뒤 (11-29) 모터 분사 ≤ 13.6 kPa ✓. 제한이 없으면
  25 °C의 최적값이 링에 27 kPa (터보 66 kPa)까지 밀어 넣었다; 제한의 대가는 25 °C의 칠러 열량뿐이고 (55 kW: 1.15 →
  1.49 kW), 이때 압축기는 40 °C 용량보다 훨씬 작게 돈다 → 설계에 결정적이지 않다.
- *[S14] 배관*은 임시값이다; $"Re"$ 2 040까지 층류 $f = 64 \/ "Re"$ #cite(<shah1978>) (난류 $f$라면 ≈ 30 % 높음).
- *[S15]* 분사 링 25 × 1.2 mm, $C_d$ 0.6; 라디에이터 5 kPa (HYDAC #cite(<hydac>), 점도 보정); 칠러 30 kPa (가정).
- *[O15] 고정 유량에서의 `jetc`.* 10 L/min에서 `jetc` 코어의 절감 (0.9 대 5.7 kPa)은 펌프 동력 ≈ 1.8 W 가치인 반면
  `par`는 ≈ 9 K 낮다. Δp가 한계일 때, 즉 터보 모드에서 이기므로 `jetc`를 유지한다 (@total-turbo).

== 급속충전 모드 (D58, D67, D73)
<total-sb2>
#heading(level: 4, numbering: none, outlined: false)[별도 급속충전 루프가 필요한 이유]
- 4.8 C 급속충전: 팩 발열 71.3 kW (셀당 356.5 W, DCIR 1.25배).
- 주행 루프의 10 L/min이면 AC-110이 팩을 지나며 100 K 넘게 오른다 (목표 평균 온도에 따라 102--154 K) → 주행 루프로는
  감당 못 한다.
- 그래서: 밸브로 인버터·모터·라디에이터·주행용 칠러를 차단하고, AC-110은 배터리 → 급속충전 HX → 배터리로
  80--120 L/min 흐른다 (트랙 1: 차량 충전 펌프와 차량 탑재 HX; 트랙 2: 충전기 쪽 펌프와 HX).

#figure(
  table(columns: (1.3fr, 1.2fr, 1.4fr, 1.2fr),
    [항목], [2단계 시제품 (SDI 94 Ah)], [현재 (SB 2.0 200S1P)], [출처],
    [팩 질량 / 열용량], [368--372 kg / 348--372 kJ/K], [496.0 kg / 704.3 kJ/K], [`calc/phase1/battery/fastcharge_cells.py`],
    [주행 배터리 발열 (55 / 100 / 150 kW)], [1.30 / 4.30 / 9.68 kW], [1.21 / 4.00 / 9.01 kW (초기 DCIR 1.25배, D65)], [`results/phase1/total_design_deprecated/phase2_loop.json`],
    [주행 매니폴드 Δp (10 L/min)], [865 Pa (`4 × 45`, 1.5 × 1.0 슬롯, 5.25 L)], [269 Pa (`4 × 51`, 1.5 × 1.5 슬롯, 8.06 L)], [같음],
    [급속충전 발열 (4.8 C, 600 s)], [-- (셀이 1.5 C로 제한)], [71.30 kW], [`results/phase1/battery/fastcharge_cells.json`],
    [급속충전 Δp / 유체 동력], [--], [11.2 kPa / 29.8 W (80 L/min); 24.7 kPa / 98.9 W (120 L/min)], [`results/phase1/battery/batt_manifold_sb2.json`],
    [급속충전 냉각 부하 (충전기 쪽으로, D67)], [--], [평균 30.2--45.5 kW; 충전 말기 56.0--60.5 kW], [`results/phase1/battery/cfd_batt_sb2.json`],
    [셀 코어 최고 온도 (4.8 C, 600 s)], [--], [62.6 °C (120 L/min, 입구 30 °C, 3차원 CFD); 52.7 °C (입구 20 °C, 3차원 CFD, D73)], [같음],
  ),
  caption: [배터리 입력: 2단계 시제품 대 현재 설계.],
) <tab-total-sb2>

#heading(level: 4, numbering: none, outlined: false)[열은 어디로 가는가: 충전기 쪽 외부 냉각기 (D67)]
- *결정 (user 11-29):* 급속충전 열은 차량 탑재 AC-110 / 충전소 냉각수 판형 HX를 거쳐 충전기의 냉각기로 나간다. 충전 중에는
  차가 서 있고, 30--60 kW용 차량 탑재 칠러 (압축기 17--24 kW)는 10분 쓰려고 싣고 다니는 셈이 된다. 주행용 칠러는 주행만으로
  용량을 정한다 (@total-chiller).
- *충전 펌프의 압력 예산, 트랙 1* (MAHLE eP80, ≤ 200 kPa; `results/phase1/total_design_deprecated/phase2_loop.json`, `fastcharge_external`,
  `hx_allowance_track1`): 배터리 24.7 + 내경 32 mm 배관 3 m와 속도 수두 10개 33.2 (Re 7073) + V2 밸브 2개 45.4 (Rheinmetall
  2방향 초고유량, 상시 닫힘, D71) + 스트레이너 5 = 120 L/min에서 108.3 kPa → 급속충전 HX에 91.7 kPa 허용; 2-pass B427형 판
  묶음은 78.9 kPa 사용 (D71, SWEP B427 데이터로 Martin 1996 계산; 마찰 +30 %이면 81.2 kPa). 주행용 칠러 (10 L/min에서 30 kPa,
  층류)는 120 L/min에서 ≈ 360 kPa를 먹으므로 이 경로에 둘 수 없다.
- *2트랙 (D73, 11-30):* 트랙 1은 이 차량 탑재 HX를 유지 (경량 프레임 ≈ 17 kg, 차량의 급속충전 부품 20.4 kg); 트랙 2는 HX·
  펌프·유체 관리를 충전기로 옮기고 차량의 AC-110을 밖으로 순환 (차량 1.8 kg, 배터리 입구 20 °C → CFD 코어 52.7 °C); 상세는
  `report/phase1/cooling/cooling_notes.typ`.
- *급속충전 HX 사양 (트랙 1):* 피크 ≥ 61 kW, 평균 45 kW; AC-110 80--120 L/min, 공급 20--30 °C (CFD: 입구 30 °C에서 코어
  62.6 °C, 20 °C에서 52.7 °C); 충전소 냉각수 ≤ 20 °C; 절연유는 차량 안에 머묾. 표준 차량--충전기 냉각수 인터페이스는 알려진
  것이 없다 (request.md B15).
- *충전기 냉각이 없을 때의 대안:* 차량 칠러만으로는 6.3--10 kW에서 ≈ 2.5--2.9 C, 0--80 %에 ≈ 17--19 min (검증된 4.8 C
  경우의 저장 열을 쓴 집중 상수 경계; `report/phase1/cooling/cooling_notes.typ`).

== 터보 모드: DOE 유량 상한을 푼 150 kW (user 11-25)
<total-turbo>
#heading(level: 4, numbering: none, outlined: false)[터보 모드가 필요한 이유]
- *150 kW는 순항 출력이 아니다.* 중형 EV의 주행 저항 ($C_d A$ 0.6 m², 2000 kg, $C_"rr"$ 0.010, 구동 효율 0.90; 가정):
  100 km/h에서 15 kW, 120 km/h에서 22 kW, 180 km/h에서 61 kW, 6 % 경사 100 km/h에서 51 kW. DOE는 150 kW를 "30 s 피크
  출력"으로, 55 kW를 연속으로 정의한다 #cite(<doe2024>).
- *지속적인 150 kW* (서킷, 긴 오르막 견인)는 별도의 성능 시나리오다: *터보 모드*.
- *정의 (user):* DOE 냉각유 유량 상한 (10 L/min)만 풀어 주행 루프 전체를 20 L/min으로 돌린다 (인버터 모듈당
  6.67 L/min, CFD 점). Δp 한계 13.8 kPa는 유지. 지속시간: 60 s, 모터가 정함 (@total-turbo-time).
- *[O17] 모든 150 kW 상황에 필요.* 인버터 모듈 시상수 $tau = C_"th" R approx$ 15 J/K × 0.13 K/W ≈ 2 s (Cu 3 mm + 격자,
  고체 분율 0.35 가정)이므로 인버터는 ≈ 10 s 안에 정상상태가 되고, DOE 30 s 피크도 마찬가지다. 10 L/min에서 그 피크는
  162.0 °C ([O16]); 따라서 유량 증대는 150 kW 요구와 동시에 시작해야 한다.

#heading(level: 4, numbering: none, outlined: false)[`jetc`가 맞는 이유: 비교 기준]
#figure(
  table(columns: (1.6fr, 0.9fr, 0.9fr, 0.9fr, 0.6fr),
    [기준 (100 kW에서 $theta_j = T_j - T_"in"$, c16 격자)], [`par`], [`jetc`], [A + E], [최적],
    [같은 유량 10 L/min (DOE 유량 상한이 걸림)], [*85.9 K*], [95.0 K], [97.7 K], [`par` −9.1 K],
    [같은 코어 Δp 3 kPa], [90.6 K\* (6.8 L/min)], [*83.7 K* (19.2 L/min)], [91.6 K (16.4 L/min)], [`jetc` −6.9 K],
    [같은 코어 Δp 10 kPa (DOE 13.8 − 매니폴드 3.8)], [81.9 K (14.2 L/min)], [*73.6 K\** (37 L/min)], [83.2 K\* (34.7 L/min)], [`jetc` −8.3 K],
    [같은 펌프 동력 모듈당 0.3 W], [86.1 K\* (9.8 L/min)], [*84.0 K* (18.7 L/min)], [91.2 K (17.0 L/min)], [`jetc` −2.1 K],
  ),
  caption: [비교 기준별 인버터 공급 방식 (`calc/phase1/inverter/inv_basis_check.py`; 괄호 안은 인버터 유량; \* 외삽: `par`는 1.67 L/min 계산과 c24 계산이 없음).],
)
- 유량 제한 (평상 주행) → `par`가 최적; Δp 또는 동력 제한 → `jetc`가 최적. 3 kPa로 제한하면 `par`는 6.8 L/min밖에 못
  받으므로 최적이 *아니다*.
- 터보에서는 유량 상한이 풀리고 Δp가 한계 → `jetc` (D59 유지, user 11-25). 20 L/min에서 코어는 3.06 kPa가 필요하고,
  `par`는 ≈ 17 kPa가 필요해 DOE 한계를 넘는다.

#heading(level: 4, numbering: none, outlined: false)[루프 결과]
#figure(
  table(columns: (1.5fr, 0.8fr, 0.8fr, 0.8fr, 0.8fr),
    [], [짧은 터보, 25 °C], [짧은 터보, 40 °C], [긴 터보, 25 °C], [긴 터보, 40 °C],
    [냉각유로 가는 배터리 열 [kW]], [1.21], [1.21], [9.01], [9.01],
    [총 열량 [kW]], [11.77], [11.77], [19.57], [19.57],
    [분기비 $x$ (20 L/min) / 라디에이터 $U A$ [W/K]], [0.21 / 184], [0.21 / 184], [0.29 / 221], [0.26 / 207],
    [인버터 입구 / 출구 [°C]], [32.0 / 37.2], [32.0 / 37.2], [45.2 / 50.3], [45.2 / 50.3],
    [모터 출구 [°C] / 분사 Δp [kPa]], [97.4 / 6.9], [97.4 / 6.9], [93.4 / 13.0], [98.3 / 10.5],
    [라디에이터 / 칠러 열량 [kW]], [6.96 / 4.83], [5.52 / *6.27*], [8.55 / 11.18], [6.70 / *13.04*],
    [압축기 [W]], [1 381], [2 509], [3 194], [5 215],
    [인버터 $T_(j,"max")$ [°C]], [*140.1*], [*140.1*], [*154.0*], [*154.0*],
    [인버터 Δp: 코어 + 매니폴드 [kPa]], [3.06 + 15.2#super[a]], [3.06 + 15.2#super[a]], [3.06 + 15.2#super[a]], [3.06 + 15.2#super[a]],
    [필터 F2 + 스트레이너 F1 [kPa]], [34.9], [34.9], [32.7], [32.7],
    [펌프 양정 [kPa] / 동력 [W]], [133.1 / 98.6], [133.1 / 98.6], [123.6 / 91.6], [125.6 / 93.0],
  ),
  caption: [통합 루프의 터보 모드 (`results/phase1/total_design_deprecated/phase2_loop.json`, 키 `turbo`; 에너지 수지 0.9 % 이내; D65/D66 반영 11-29 재계산). 짧은 = 배터리 열을 팩에 저장, 배터리는 연속 1.21 kW; 긴 = 배터리 150 kW 열을 정상상태로 (상한). #super[a] 매니폴드 여유 3.8 kPa를 $V^2$로 늘림 ([S23]): DOE 13.8 kPa 초과 → 매니폴드는 20 L/min에서 ≤ 10.7 kPa로 설계해야 함 (모델의 인버터 합계 18.3 kPa), 따라서 펌프 양정은 ≈ 4.5 kPa 보수적 (검토 T5).],
) <tab-turbo>

#heading(level: 4, numbering: none, outlined: false)[읽는 법]
- *인버터:* 짧은 터보에서 140.1 °C (≤ 150 °C ✓). 5 min마다 팩에 ≈ 3.3 K가 쌓이고 ((9.01 − 1.21) kW × 300 s ÷ 704 kJ/K),
  접합부는 +3.5 K (5 min 뒤 ≈ 143.6 °C). 배터리가 정상상태인 상한은 154.0 °C: 우리 목표 150 °C를 넘지만 1단계부터 써 온 SiC
  한계 175 °C보다 21 K 낮아 안전하다 (기록만, 변경 없음). 20 L/min에서 팩 시상수 ≈ 704 kJ/K ÷ 592 W/K ≈ 20 min이므로, 몇 분의
  터보는 짧은 경우에 가깝다.
- *칠러:* 40 °C 짧은 터보에서 6.27 kW, 설계점 6.29 kW와 같다; 긴 터보는 13.0 kW (주행용 칠러의 2.1배). 모터의 60 s 한계
  (D74)로 짧은 터보 값이 적용되므로 6.5 kW 칠러로 충분하다.
- *펌프:* 20 L/min에서 123.6--133.1 kPa, 92--99 W. 가정한 칠러 Δp (40 °C에서 44--47 kPa, ∝ $V$), 필터 (≈ 34 kPa, 그중
  하우징 25 kPa, D69), 배관 (27--29 kPa, Re ≈ 3 000--4 400)이 지배적이다; 펌프 토출 ≤ 132 kPa < 릴리프 170 kPa ✓. 급속충전
  펌프 (80--120 L/min)는 충전 루프에 있어 여기서는 쓰지 않는다.
- *모터:* 모터를 지나는 유량 4.2--5.8 L/min; 출구 93--98 °C (한계 100 °C); 분사 링 6.9--13.0 kPa (≤ 13.8 ✓).
- *지속시간:* @total-turbo-time 참조: 모터의 정격 피크 시간 (60 s)이 터보를 끝낸다; 냉각 루프만으로는 40 °C에서
  ≈ 17 min 지속된다.

=== 허용 터보 시간 (D74, 2026-11-30)
<total-turbo-time>
11-30 사용자 확인 (`turbo_duration_draft.md`에서 통합). `calc/phase1/total_design_deprecated/turbo_duration.py` → `results/phase1/total_design_deprecated/turbo_duration.json`.

터보를 끝낼 수 있는 것은 네 가지다:

#figure(
  table(columns: (0.7fr, 2fr, 1.4fr),
    [한계], [값], [출처],
    [모터], [피크 출력에서 *정격 피크 운전 시간 60 s*#footnote[60 s는 제조사 냉각 조건 (≥ 8 L/min, 냉각유 ≤ 90 °C, Dexron VI)에서의 BorgWarner 정격이다. 우리 분사 분기는 4--6 L/min이므로 ([O20]) 우리 분사 냉각이 60 s보다 더 길지 짧을지는 알 수 없고, 모터 열 모델이 필요하다 (D60).]; 150 kW는 600--700 V에서 HVH250-090의 연속 ≈ 115--140 kW를 넘음], [BorgWarner HVH250 제품 자료; `report/phase1/motor/motor_notes.typ`],
    [인버터], [$T_j$ ≤ 150 °C (우리 목표), 절대 175 °C], [1단계],
    [배터리 셀], [코어 ≤ 65 °C: 프로젝트의 셀 설계 한계 (user 11-30, T6), USABC 2025 운전 환경 상한에서 가져온 우리의 가정], [USABC 2025; 배터리 노트],
    [루프], [모터 출구 ≤ 100 °C ([S12]), 모터 입구 ≤ 85 °C, 인버터 입구 ≤ 65 °C; 모터 분사 ≤ 13.8 kPa], [루프 모델],
  ),
  caption: [터보를 끝낼 수 있는 것 (150 kW, 20 L/min).],
)

*냉각 쪽이 왜 바닥나는가.* 150 kW에서 배터리 발열은 9.0 kW이다 (초기 DCIR 1.25배, D65). 긴 터보라면 40 °C에서 13.0 kW
칠러가 필요한데 정격은 6.5 kW이다 (D68). 배터리 열은 셀의 열 시상수를 거쳐서만 냉각유에 도달하며, 모델은 이를 따른다.

*모델:* 준정상 루프 모델 위에 열 노드 두 개 (같은 열부하, 분기 밸브, 분기 유량에 비례하는 라디에이터 $U A$, 20 L/min
`jetc` CFD 점과 1단계 입구 기울기로 구한 인버터 $T_j$):
- *셀:* $C_"pack"$ = 200 × 2.48 kg × 1420 J/kgK = 704.3 kJ/K; 냉각유로 가는 열 $Q_"bc" = U A_c (T_"cell" - T_"fluid,mean")$,
  $U A_c$ = 3.18 kW/K는 층류 간극 막 (Nu 7.54)과 판 전도 $L \/ (3 k_perp)$ ($L$ = 10 mm, $k_perp$ = 1.15 W/mK)를 직렬로,
  셀 면 21.6 m²에 대해 구함; 시상수 221 s.
- *냉각유:* AC-110 39.3 L (인버터·모터·라디에이터의 금속은 제외: 보수적).
- *칠러:* 맡을 열이 ≤ 6.5 kW인 동안 배터리 입구를 30 °C로 유지하고, 그 이상이면 6.5 kW로 돌며#footnote[칠러는 정격 6.5 kW에 정확히 고정했다. 루프가 더 따뜻하면 조금 더 낼 수 있으므로 냉각 쪽 시간은 보수적이다. 압축기를 공유하는 실내 공조는 빼지 않았다.] 루프가 데워진다.
- *분기비 $x$:* 2 s마다, 모터 출구 ≤ 100 °C와 분사 ≤ 13.8 kPa 조건에서 칠러 열량이 가장 작게 다시 고름.
- *시작:* 정상 주행, 배터리 입구 30 °C, 셀은 55 kW 연속 발열 상태.

#figure(image("td_turbo_duration.png", width: 100%),
  caption: [150 kW / 20 L/min 터보 동안의 온도, 25 °C (왼쪽)와 40 °C (오른쪽); 점선 = 한계, 세로선 = 모터 정격 피크 시간
  (`tools/phase1/total_design_deprecated/make_turbo_duration_fig.py`).]) <fig-turbo-time>

#figure(
  table(columns: (1.6fr, 0.8fr, 0.8fr),
    [한계 도달 시점], [외기 25 °C], [외기 40 °C],
    [*모터, 정격 피크 시간*], [*60 s*], [*60 s*],
    [인버터 $T_j$ 150 °C (목표)], [18.2 min], [16.6 min],
    [셀 코어 65 °C (USABC, 설계 한계)], [60 min 안에 도달 안 함], [60 min 안에 도달 안 함],
    [#h(1em) 참고: 셀 코어 45 °C], [32.5 min], [25.2 min],
    [모터 출구 100 °C (분사 13.8 kPa, 남은 분기 없음)], [48.2 min], [37.8 min],
    [인버터 $T_j$ 175 °C, 인버터 입구 65 °C], [60 min 안에 도달 안 함], [60 min 안에 도달 안 함],
  ),
  caption: [한계별 허용 터보 시간 (`results/phase1/total_design_deprecated/turbo_duration.json`).],
) <tab-turbo-time>

- *60 s 시점에 냉각 쪽은 어느 한계에도 가깝지 않다:* $T_j$ 139.7 °C, 배터리 입구 여전히 30.0 °C, 셀 코어 31.7 °C;
  배터리 9.0 kW 중 0.9 kW만 냉각유에 도달했다.
- *답:* *터보는 모터의 정격 피크 시간 60 s로 제한된다.* 냉각 계통만으로는 40 °C에서 ≈ 17 min (25 °C에서 18 min)
  150 kW를 감당한다. 그 시점에 인버터가 목표 150 °C에 이르는데, 인버터가 배터리 바로 뒤에 있어 배터리 열이 인버터
  입구를 올리기 때문이다. 셀은 한 시간 내내 65 °C 한계 아래에 머문다 (45 °C라면 ≈ 25 / 33 min에 도달).
- *설계에 주는 의미:* 터보의 병목은 냉각 루프가 아니라 모터다. 모터의 연속 정격 (600--700 V에서 ≈ 115--140 kW) 아래에서는
  모터 한계가 없으므로, 그 범위의 터보는 냉각 쪽이 허용하는 만큼 (> 16 min) 지속할 수 있다 (제조사 연속 정격이 우리
  4--6 L/min 분기 유량에서도 유지된다면, [O20]). 15 min 넘게 인버터 150 °C 한계가 중요해진다면: 터보 유량 증대, 절대 한계
  175 °C 적용 (60 min 안에 도달 안 함), 또는 칠러 용량 증대.
- *주의:* 셀 시상수 (221 s)는 층류 막과 판 전도로 구했다; 4.8 C 간극 CFD에서 가정대로 셀 내부 전도가 지배함을 확인했다.
  150 kW 과도 배터리 CFD로 검증할 수 있다.

== 동력 계통: 배터리 출력 $P_"elec"$ → 축 출력 $P_"mech"$
<total-power>
고전압 버스의 정상 에너지 수지 (`calc/phase1/total_design_deprecated/power_chain.py` → `results/phase1/total_design_deprecated/power_chain.json`; 루프 결과를 읽으며 루프 모델은 그대로).
$P_"ac"$ = 경우의 출력 (100 / 55 / 150 kW) = 인버터 AC 출력 = 모터 입력.
$ P_"elec" = P_"ac" / eta_"inv" + P_"aux", quad P_"mech" = eta_"mot" P_"ac" = P_"elec" - P_"aux" - Q_"inv" - Q_"mot" $
$ P_"aux" = W_"comp" + (W_"pump" + W_"fan") / eta_"DC/DC", quad P_("elec,tot") = P_"elec" + P_"cab", quad
  P_"wheel" = eta_"gear" P_"mech" $
- $eta_"inv"$ 0.98 (1단계), $eta_"mot"$ 0.95 ([S3]); 압축기 $W_"comp" = Q_"ch" \/ "COP"$는 고전압 버스에서 ([S13]); 펌프 전력은
  0.45로 ([S16]); 팬 0.30 kW #cite(<hydac>). 펌프와 팬은 DC/DC 변환기 뒤의 12/24 V 부품, $eta_"DC/DC"$ = 0.93 ([S24]). 기어
  0.97 ([S25]): 3 % 손실이 모든 열관리 보조동력보다 커서 표시.
- *실내 공조* $P_"cab"$ ([S26]): 40 °C에서 1.5 kW 전력 (ADAC, Tesla Model Y, 외부 35 °C / 내부 20 °C, 정상: 1.3--1.5 kW
  #cite(<adac2024>); 소형 세단 정상 ≈ 1 kW #cite(<farrington1999>)), 25 °C에서 0 (송풍기만). 뙤약볕 주차 뒤 급속 냉방: 3 kW
  (순 COP 2.33에서 열 7 kW #cite(<farrington1999>)), 민감도로 사용. 배터리와 공유 전동 압축기 (@total-chiller)에 부하를 주며
  AC-110 루프와는 무관.
- 무시 (작음, user 11-25): 디스플레이, ECU, 조명, BMS, 게이트 드라이버, 밸브 액추에이터 (각각 ≪ 0.1 kW). 실내 난방은 저온
  점에서만 중요 (@total-cold).
- 손 계산 확인 (100 kW, 40 °C): $P_"dc"$ = 100 / 0.98 = 102.04 kW; 보조 = 2 516 + (10.6 + 300) / 0.93 = 2 850 W →
  $P_"elec"$ = 104.89 kW; 104.89 − 2.85 − 2.04 − 5.00 = 95.00 kW = 0.95 × 100 ✓.

#figure(
  table(columns: (1.3fr, 0.6fr, 0.55fr, 0.55fr, 0.55fr, 0.6fr, 0.6fr, 0.45fr, 0.65fr, 0.95fr, 0.6fr),
    [운전점], [$P_"elec"$ [kW]], [$P_"aux"$ [kW]], [$Q_"inv"$ [kW]], [$Q_"mot"$ [kW]], [$P_"mech"$ [kW]], [$P_"mech" \/ P_"elec"$], [$P_"cab"$ [kW]], [$P_("elec,tot")$ [kW]], [$P_"mech" \/ P_("elec,tot")$ (급속 냉방 3 kW)], [$P_"wheel"$ [kW]],
    [55 kW, 25 °C], [56.89], [0.77], [1.12], [2.75], [52.25], [0.918], [0], [56.89], [0.918 (0.873)], [50.68],
    [55 kW, 40 °C], [57.55], [1.42], [1.12], [2.75], [52.25], [0.908], [1.5], [59.05], [0.885 (0.863)], [50.68],
    [100 kW, 25 °C], [103.62], [1.58], [2.04], [5.00], [95.00], [0.917], [0], [103.62], [0.917 (0.891)], [92.15],
    [100 kW, 40 °C], [104.90], [2.86], [2.04], [5.00], [95.00], [0.906], [1.5], [*106.40*], [*0.893* (0.880)], [92.15],
    [150 kW, 25 °C (10 L/min)], [154.55], [1.49], [3.06], [7.50], [142.50], [0.922], [0], [154.55], [0.922 (0.904)], [138.22],
    [150 kW, 40 °C (10 L/min)#super[r]], [155.68], [2.62], [3.06], [7.50], [142.50], [0.915], [1.5], [157.18], [0.907 (0.898)], [138.22],
    [짧은 터보, 25 °C], [154.87], [1.81], [3.06], [7.50], [142.50], [0.920], [0], [154.87], [0.920 (0.903)], [138.22],
    [짧은 터보, 40 °C], [156.00], [2.94], [3.06], [7.50], [142.50], [0.913], [1.5], [157.50], [0.905 (0.896)], [138.22],
    [긴 터보, 40 °C], [158.70], [5.64], [3.06], [7.50], [142.50], [0.898], [1.5], [160.20], [0.890 (0.881)], [138.22],
  ),
  caption: [통합 루프의 동력 계통 (`results/phase1/total_design_deprecated/power_chain.json`, 11-29 재계산). #super[r] 칠러 출구 한계 완화 (@tab-balance). 급속 냉방: 두 외기 모두 $P_"cab"$ = 3 kW (뙤약볕 주차 직후 몇 분; 25 °C에서는 상한).],
) <tab-power>

#heading(level: 4, numbering: none, outlined: false)[읽는 법]
- *동력이 가는 곳 (100 kW, 40 °C):* 배터리에서 나온 104.9 kW 중 모터 손실 5.0 kW (4.8 %), 보조 2.85 kW (2.7 %), 인버터
  손실 2.04 kW (1.9 %); 축에 95.0 kW (90.6 %), 바퀴에 ≈ 92 kW.
- *보조동력은 세 손실 중 가장 작지만, 루프 설계가 바꿀 수 있는 유일한 손실이다.* 압축기가 지배하고 (2.85 kW 중 2.52),
  펌프 + 팬 + DC/DC ≈ 0.33 kW.
- *더운 날 실내 공조는 열관리 보조동력의 약 절반이다* (100 kW에서 1.5 대 2.85 kW; 55 kW에서 1.5 대 1.42 kW):
  $P_"mech" \/ P_("elec,tot")$ 0.906 → 0.893 (100 kW), 0.908 → 0.885 (55 kW). 두 루프에서 같으므로 → D54는 그대로.
- *통합형 대 분리형* (같은 계통, @app-separate): 분리형 $P_"mech" \/ P_"elec"$ 0.913--0.927; 100 kW / 40 °C에서 통합 루프가
  배터리 출력을 0.89 kW 더 쓰고, 25 °C에서는 0.07 kW 더.
- *[O18] 보조 전류가 배터리를 데운다.* 루프 모델은 $I = P_"ac" \/ (eta_"inv" V)$를 쓰고 보조 전류를 무시한다. 포함하면
  $Q_"batt"$가 $(P_"elec" \/ P_"dc")^2 - 1$ = +5.7 % 오르고 (100 kW / 40 °C, +227 W; 압축기 ≤ +91 W), 실내 공조 1.5 kW가
  ≈ +122 W를 더한다. 2차 효과: 루프로 되먹이지 않음.
- *150 kW / 터보:* 순간 $I^2 R$은 9.2--9.7 kW지만 짧은 경우는 팩에 저장된다; 긴 터보 (배터리 정상상태)가 경계: 보조
  5.61 kW, $P_"mech" \/ P_"elec"$ 0.898.
- *저온 시동*이 전체에서 가장 낮은 점이다: 55 kW·−20 °C에서 $P_"mech" \/ P_("elec,tot")$ 0.873, 실내 난방이 원인
  (@total-cold).

== 오차 예산
<total-errors>
#figure(
  table(columns: (1fr, 2fr),
    [구분], [항목],
    [계산], [명시한 효율과 셀 저항으로 구한 열부하; 온도 사슬과 에너지 수지 (≤ 1 %); 배터리 매니폴드와 간극 (네트워크 + CFD); 인버터 접합부 (모듈 CFD, 1단계 기울기로 이동); 배관 마찰],
    [가정], [실내 공조 [S26]와 난방 [S27], 저온 DCIR [S28], DC/DC와 기어 효율 [S24, S25]; 모터 효율 [S3]; 라디에이터 $U A$ [S9]; 칠러 COP [S13]와 최소 출구 [S11]; 분사와 칠러 Δp [S15]; 배관 길이 [S14]; 펌프 효율 [S16]; 부품 질량 [S22]],
    [용량 산정을 가장 많이 움직이는 것], [라디에이터 $U A$ ($U A_10$ 250 → 칠러 6.67 kW, 500 → 5.26 kW; 10 L/min 아래는 외삽, D66)와 모터 효율 (0.93--0.94면 설계점에 냉각기 하나 더; 0.92는 참고용); 배터리 DCIR 기준 (BOL → 1.25배: +0.57 kW, D65)],
  ),
  caption: [계산한 것과 가정한 것.],
)

== 미결 항목과 다음 단계
<total-next>
+ *급속충전 모드:* 2트랙 결정 (D73); V5 없는 상시 닫힘 V2 (D71). *미결:* 트랙 1 경량 프레임 HX와 AC-110 기준 SWEP 선정;
  *120 L/min에서 eP80 운전점*; 트랙 2 절연유 품질 한계 (AmpCool)와 충전기 인터페이스 (표준 없음, B15).
+ *D54:* 11-30에 D69/D70 부품표와 6 L 탱크로 재계산 (@app-separate). *미결:* Rheinmetall 밸브와 칠러 질량, 비용.
+ *터보 모드 (@total-turbo):* 모터 정격 피크로 지속시간 60 s (D74); 더 길 수 있는지 보려면 *우리 분사 냉각의 모터 열 모델
  (D60)*; 20 L/min에서 인버터 매니폴드 ≤ 10.7 kPa; 20 L/min·≈ 133 kPa용 Concentric 200 사양 확인 (대안: OP80 + 저장조
  히터); 20 L/min에서 칠러 AC-110 Δp (분기 유량 15.8 L/min에서 ≈ 47 kPa 가정, 양정의 최대 항).
+ *인버터:* A + E 기울기를 대체할 `jetc` 입구온도 민감도 계산 ([O6]); 격자가 일관된 `par` 비교를 위해 선택적으로
  `mod_par_q3.33_c24`와 `mod_par_q1.67`.
+ *혹서기 전략* (배터리 입구 35 °C, 두 번째 냉각기)으로 보조동력 차이 줄이기 ([O14]).
+ *모터 (참조 모델 결정, D64):* 8 L/min 정격보다 낮은 분기 유량 ([O20]), *논의 필요*; 손실 맵을 쓴 분사 열저항
  ($eta_"mot"$ 대체).
+ *라디에이터와 칠러:* *AC-110으로 1.5--10 L/min에서 HYDAC $U A$ 벤치 검증* (D63, D66: 10 L/min 아래는 지금 외삽);
  *칠러 오일 쪽 Δp (30 kPa 가정)*와 AC-110 정격 (B16); 냉매 선택과 사이클 COP.
+ *저온 시동* (@total-cold): *−20 °C LFP 출력 한계*, SB 2.0 저온 DCIR 데이터, *저온 시동 유량에서의 인버터*, 온도에
  따른 펌프 곡선 × 루프 저항.
+ *아직 없는 과제 항목* (시제품 단계 종료 검토, @total-review2): *신뢰성과 단일 고장점* (FMEA); *유체 적합성과 고장 격리*;
  *모드 / 제어 표*와 *분리형 기준안 계통도*; *비용과 부피*; 통합형 대 분리형 *온도 균일도*. 정비성 (Das 틀).
+ *교수님 질의:* 30 s 피크를 과도 상태로 다뤄도 되는가?

= 저온 시동 (−20 °C): 다른 운전 영역
<total-cold>
따로 다루는 이유는 (user 11-25) #ref(<total-loop>)의 따뜻한 운전점과 거의 모든 것이 반대로 돌기 때문이다: 루프가 배터리에서 열을
빼는 대신 _더해야_ 하고, 라디에이터는 바이패스되고 칠러는 정지하며, 압축기와 팬이 꺼지고, 냉각유 점도는 15배이며, 가장 큰
전기 부하는 실내 난방이다. 코드: `calc/phase1/total_design_deprecated/power_chain.py`, `results/phase1/total_design_deprecated/power_chain.json`의 키 `cold_m20`.

== 냉각유 점도와 펌프
<total-cold-pump>
#figure(
  table(columns: 7, [T [°C]], [−30], [−20], [−10], [0], [30], [40],
    [$nu$ [cSt]], [423], [170], [80], [43 (데이터시트 41.1)], [11.3], [8.1]),
  caption: [AC-110 동점도: 0/40/100 °C 데이터시트 #cite(<ampcool>), 0 °C 아래는 Walther 식으로 외삽 (`calc/fluids.py`, `results/phase1/total_design_deprecated/review_checks.json`; 유동점 −57 °C).],
)
- −20 °C에서 $nu$는 30 °C 값의 15배다. 층류 손실 (자이로이드, 배터리 매니폴드, 배관, 판형 칠러, 라디에이터)은 고정
  유량에서 $nu$에 비례하고, 분사 오리피스는 그렇지 않다.
- 예열 경로 (배터리 + 인버터 + 모터 분사 + 배관, 따뜻할 때 대부분 점성인 손실 ≈ 20 kPa): ≈ 50 kPa로 고른 원심 펌프는
  유체가 데워질 때까지 ≈ 2 L/min밖에 못 돌린다 (인버터 모듈당 ≈ 0.67 L/min; D62 이전 추정, `report/phase1/pump/pump_notes.typ`).
- −20 °C·10 L/min 예열 경로 계산 ($"Re"_"pipe"$ = 78, 전 유량이 모터로, 라디에이터 바이패스): 배관 88.7 + 피팅 2.9 +
  모터 분사 40.5 + 인버터 코어 36.5 + 인버터 매니폴드 4.0 + 배터리 매니폴드 4.2 = 소형 부품 전에 *176.9 kPa*. 소형 부품
  포함 (D69, `calc/phase1/small_parts/small_parts.py`): 필터 F2 67.9 (엘리먼트 59.1, 점성) + 분기 밸브 포트 2.0 + 바이패스 밸브 4.6 → 10 L/min에서
  251 kPa, 릴리프 V4 170 kPa 초과 (DOE 인버터 입구 ≤ 25 psi). 전 유량을 모터로 보내면 (x = 1) 펌프는 릴리프 제한 유량
  7.20 L/min으로 돌겠지만, 그러면 분사 링이 21.0 kPa를 먹어 DOE 13.8 kPa를 넘는다 (검토 T2).
- *저온 시동 규칙 (D75, user 11-30):* V1이 칠러 분기도 열고 칠러와 압축기는 정지; 라디에이터는 바이패스 유지 (V3); 분사가
  13.8 kPa에 머물도록 펌프 속도 제한. 분사 Δp는 난류 ($prop rho u^2$)이므로 모터는 어떤 온도에서도 최대 5.83 L/min을
  받는다; 칠러 분기는 층류 (10 L/min·30 °C에서 30 kPa를 점도로 보정, × 15.1 → −20 °C에서 453 kPa)라 차가울 때 0.37 L/min,
  오일이 데워질수록 더 받아 루프가 10 L/min으로 돌아온다. −20 °C에서: *6.20 L/min* (인버터 모듈당 2.07 L/min), 토출 140 kPa,
  흡입 스트레이너 포함 양정 143.5 kPa, $eta$ = 0.45에서 전력 ≈ 33.0 W (`calc/phase1/total_design_deprecated/power_chain.py`). 예열은 그대로다: 정지한 칠러는
  열을 빼지 않는다.
- *D62로 해결, 그리고 저온 조건이 펌프를 골랐다:* 용적식 오일 펌프가 ≈ 2 L/min 부족 문제를 없앤다. 두 후보 중 Concentric
  200 e-OP만 −20 °C 정격이다 (−30 ~ +120 °C; 2 bar 사양점 안에서 ≤ 174 kPa; D75 규칙에서는 143.5 kPa); EMP OP80은 오일 ≥ 0 °C
  정격이라 저장조 히터가 필요하다. 새 제약: 펌프 입구 ≥ −0.3 bar, 따라서 흡입관은 짧고 내경 20 mm (@total-bop). 아직 미결:
  −20 °C에서 스트레이너의 실제 Δp (예산 5 kPa)와 −20 °C 펌프 벤치 확인.
- Das #cite(<das2026>)도 글리콜과 절연 냉각유에서 같은 효과를 든다 (펌프 동력 증가, 균일도 악화, 차가운 입구의 국부 동결).

== 운전점과 가정
<total-cold-point>
- 외기 −20 °C; 팩과 냉각유가 −20 °C로 식은 상태; 55 kW 연속 주행.
- 예열 밸브 설정 (D75): 라디에이터 바이패스 (V3), 칠러 분기는 열되 칠러와 압축기 정지, 모터 분사에 맞춘 펌프 속도 제한 →
  압축기·팬 없음. 주행 열과 배터리 열이 루프에 남아 팩을 데운다 (폐열 활용, 리뷰가 말하는 통합 루프의 주된 이득
  #cite(<esen2026>)).
- *실내 난방 [S27]: 전력 3.7 kW*, 저항 히터 (우리 루프에는 히트펌프도 히터 코어도 없음). DOE/ANL #cite(<doe2024cold>),
  Fig. 6: 22 °C 실내 기준 0 °F (−18 °C)와 20 °F (−7 °C)에서 배터리 열관리 포함 공조 1.8--3.7 kW; 3.7 kW = 0 °F에서 저항
  히터만 쓰는 BEV. 같은 자료: 대류식 공조 "보통 2,000 ~ 4,000 W", 20 °F에서 히트펌프는 −38 %. 우리 배터리는 주행 열로
  데우므로 3.7 kW는 실내만의 상한이다.
- *−20 °C 배터리 저항 [S28]: 25 °C 설계 DCIR (1.25 × 0.65 mΩ, D65)의 ×4.33*, 각형 40 Ah LFP 셀에서 임피던스 분광법으로
  *측정* (Wu et al. #cite(<wu2021>), Table 2, SOC 100 %): −20 °C에서 $R_Omega + R_"ct"$ = 4.92 + 34.08 = 39.00 mΩ, 25 °C에서
  4.40 + 4.61 = 9.00 mΩ. 옴 저항은 거의 그대로 (×1.12)이고 전하 이동 저항이 증가를 정한다 (×7.4). 범위 ×3--×5는 P3 백서
  #cite(<p3_2024>) (리튬이온 셀 일반 ≈ 5배, 그래프는 "예시"; LFP 양극 전하 이동 3배, Ma et al. 2018 인용). 적용 주의: 소신호
  EIS (주행 전류에서는 전하 이동 저항이 더 낮음 → ×4.33은 $I^2 R$에 대해 높은 쪽), SOC 100 %만, 10 mHz 아래 확산 제외 (DC
  저항을 높임), 다른 셀. ×1은 느린 쪽 경계로 둔다.
- −20 → +15 °C 예열 시간:
  $ t = (C_"pack" + C_"coolant") Delta T \/ dot(Q)_"in", quad dot(Q)_"in" = Q_"inv" + Q_"mot" + Q_"batt" $
  팩 704.3 kJ/K (SB 2.0); 순환 AC-110 34.1 L (39.3 L에서 라디에이터 5.2 L 제외; −2.5 °C에서 $rho$ 830 kg/m³, $c_p$
  2051 J/kgK → 58.1 kJ/K); 외기로의 손실 없음; 열 발생률은 −20 °C 값으로 고정.

== 동력 계통과 예열
<total-cold-result>
#figure(
  table(columns: (1fr, 0.7fr, 0.6fr, 0.8fr, 0.7fr, 0.8fr, 0.7fr, 0.9fr, 0.9fr),
    [−20 °C 배터리 R], [$P_"elec"$ [kW]], [$P_"cab"$ [kW]], [$P_("elec,tot")$ [kW]], [$P_"mech"$ [kW]], [$P_"mech" \/ P_("elec,tot")$], [$Q_"batt"$ [kW]], [팩 + 냉각유로 가는 열 [kW]], [예열 −20 → +15 °C [min]],
    [×1 (느린 쪽 경계)], [56.16], [3.7], [59.86], [52.25], [*0.873*], [1.38], [5.25], [85],
    [×3], [56.16], [3.7], [59.86], [52.25], [0.873], [4.13], [8.01], [56],
    [*×4.33 (Wu 2021, 설계값)*], [56.16], [3.7], [59.86], [52.25], [0.873], [*5.97*], [*9.84*], [*45*],
    [×5], [56.16], [3.7], [59.86], [52.25], [0.873], [6.89], [10.76], [41],
  ),
  caption: [55 kW·−20 °C 저온 시동 (`results/phase1/total_design_deprecated/power_chain.json`, `cold_m20`). 계통은 #ref(<total-power>)와 같음; 펌프 33.0 W (D62 용적식 펌프, 6.20 L/min·양정 143.5 kPa, 저온 시동 규칙 D75, D69) ÷ DC/DC 0.93, 압축기·팬 0.],
) <tab-cold>
손 계산 확인 (×1): 1.12 (인버터) + 2.75 (모터) + 1.38 (배터리) = 5.25 kW; (704.3 + 58.1) kJ/K × 35 K / 5.25 kW =
5 081 s = 84.7 min ✓.

#heading(level: 4, numbering: none, outlined: false)[읽는 법]
- *동력 계통의 최저점:* $P_"mech" \/ P_("elec,tot")$ 0.873, 40 °C의 0.885--0.893 대비 (@tab-power). 차이는 전부 실내 난방
  (3.7 kW)이고, 열관리 보조동력은 거의 사라진다 (DC/DC 포함 펌프 35 W).
- *통합 루프의 이점이 여기서 드러난다:* 주행 열 (3.87 kW)이 배터리 히터 없이 팩을 데운다. 분리형 루프는 히터가 필요하다
  (DOE/ANL은 배터리 열관리를 1.8--3.7 kW 안에 포함). 이것이 따뜻한 조건만 다뤘던 D54 비교 (@app-separate)의 추운 쪽 절반이다.
- *차가운 배터리는 스스로 데워진다:* 측정값 ×4.33에서 팩 자체의 $I^2 R$ (5.97 kW)이 주행 열 (3.87 kW)보다 커서 예열을
  85에서 *45 min*으로 줄인다 (×5에서 41 min). 팩이 데워지며 저항이 줄어드므로 실제 시간은 45와 85 min 사이다.
- *대체됨:* 예전의 106 min (55 kW) / 58 min (100 kW)은 주행 열만, 팩만 셈한 값이었다.
- *주의:* (1) ×5에서 92 A일 때 팩 전압이 650 V 중 ≈ 60 V 떨어진다; −20 °C LFP 팩이 55 kW를 낼 수 있는지 (출력 저감)는
  확인하지 않았다. (2) 170 cSt 오일, 모듈당 2.07 L/min에서의 인버터는 모델링하지 않았다. (3) 외기로의 열손실이 없으므로
  예열 시간은 하한이다.

== 저온 시동의 미결 항목
<total-cold-open>
+ *−20 °C LFP 방전 출력 한계* (55 kW 점은 출력 저감이 필요할 수 있음).
+ [S28]의 Wu 비율을 대체할 *SB 2.0 저온 DC 펄스 저항*.
+ *저온 시동 유량에서의 인버터 $T_j$* (모듈당 2.07 L/min, 170 cSt), 또는 사전 예열 전략.
+ *−20 °C 펌프:* Concentric 200 벤치 확인과 흡입 스트레이너 Δp (저온 정격으로 고른 펌프, D62; `report/phase1/pump/pump_notes.typ` §3).
+ *루프에서 실내 난방열 공급* (AC-110 루프의 히터 코어나 히트펌프), 3.7 kW 저항 히터 대신.

= 기록
<total-records>
== 가정 [S\#]과 관찰 [O\#] 목록
<total-so-index>
정의는 이 파일, `report/phase1/battery/battery_notes.typ`, `report/phase1/motor/motor_notes.typ`에 있다 (2026-11-22 정리, 11-30 상태 갱신;
*굵은* 라벨 = 용량 산정 결과를 움직이는 가정과 아직 미결인 관찰). 1단계 기록 (`report/phase1/inverter_deprecated/process.pdf`)은
번호 체계가 따로 있다.

#figure(
  table(columns: (0.45fr, 2.6fr, 1.5fr, 1.6fr),
    [라벨], [뜻], [정의 위치], [상태],
    [S1], [배터리와 인버터를 직렬로 지나는 루프 유량 하나, 10 L/min (DOE 인버터 한계)], [@total-arch-modes], [유효 (주행 모드)],
    [S2], [펌프·배관에서 열교환 없음; 배터리 출구 = 인버터 입구], [@total-arch-modes], [유효],
    [*S3*], [모터 효율 0.95 (배터리 노트는 0.92 사용)], [@total-loads], [가정; HVH250 맵 ≈ 0.93--0.958 (눈으로 읽음), 0.92 = 참고용 (11-29)],
    [S4], [배터리 발열은 $I^2 R$만 (가역 열, 버스바·접촉 손실 없음)], [@total-loads], [유효],
    [S5], [셀 형상과 적층; 간극에 고른 유량 분배], [배터리: 간극 모델], [매니폴드로 대체 (배터리 §3, §8)],
    [S6], [간극 공차 ±0.2 mm], [배터리: 간극 모델], [유효],
    [S7], [배터리 포트를 12 mm 포트의 $K = 3$으로 (2.64 kPa)], [배터리: 간극 모델], [대체: SB 2.0 매니폴드 269 Pa],
    [S8], [셀은 세워 두고 냉각유는 위로 흐름], [배터리: 간극 모델], [유효],
    [*S9*], [HYDAC 카탈로그의 10 L/min 라디에이터 오일 쪽 $U A$ = 300 W/K를 분기 유량에 대해 ∝ $dot(V)^(0.565)$로 보정 (D66)], [@total-rad, @total-split], [≥ 10 L/min은 카탈로그; 그 아래는 외삽 (11-29)],
    [S10], [배터리 입구 목표 30 °C], [@total-basis], [유효],
    [*S11*], [칠러 출구 ≥ 15 °C (증발 ≈ 5 °C, 접근 온도차 10 K)], [@total-chiller], [유효],
    [S12], [모터 냉각유 출구 ≤ 100 °C], [@total-basis], [유효],
    [*S13*], [칠러 COP: 외기 40 °C에서 2.5, 25 °C에서 3.5], [@total-chiller], [가정],
    [S14], [배관: 내경 16 mm, 6 m], [@total-dp], [임시값],
    [*S15*], [모터 분사 링 25 × 1.2 mm, $C_d$ 0.6; 칠러 Δp 모델], [@total-dp], [가정],
    [*S16*], [펌프 전기 효율 0.45], [@total-pump], [가정 (팀 자료)],
    [S17], [모터 재킷 형상 (평균 지름 0.26 m, 4.4회전, 3.59 m)], [모터: 분사 대 재킷], [유효],
    [S18], [Suresh 식 5를 주기 2λ = 2 mm로 해석], [배터리: 첫 간극 CFD], [유효],
    [S19], [4 mm 간극의 Zhao 핀 (Al, 1 mm, 피치 5 mm, 3 mm)], [배터리: 첫 간극 CFD], [유효],
    [S20], [비대칭 물결 핀 가장자리 (주기 10 mm, +0.2/−2.0 mm)], [배터리: 첫 간극 CFD], [유효],
    [S21], [셀을 0.5 mm Al 캔만으로 표현], [배터리: 첫 간극 CFD], [대체: 이방성 코어 CFD],
    [S22], [분리형 기준안: 루프당 배관 6 m, 같은 분사 링과 칠러 모델; 부품 질량], [@total-separate], [유효],
    [S23], [터보 유량 보정: 인버터 매니폴드 ∝ $V^2$, 라디에이터/칠러 Δp ∝ $V$, 배터리 매니폴드 10--80 L/min 로그-로그, Re 2300 위에서 배관 Blasius, 라디에이터 $U A$ ∝ 분기 유량#super[0.565] (D66)], [@total-turbo], [가정 (11-25 신규)],
    [S24], [12/24 V 펌프·팬용 DC/DC 변환기 효율 0.93], [@total-power], [가정],
    [S25], [기어 (1단 감속기) 효율 0.97], [@total-power], [가정],
    [*S26*], [실내 공조: 40 °C에서 전력 1.5 kW, 25 °C에서 0; 급속 냉방 3 kW (ADAC 2024, NREL 1999); 칠러와 전동 압축기 공유], [@total-power, @total-chiller], [가정 (11-25 신규)],
    [*S27*], [−20 °C 실내 난방 전력 3.7 kW (저항 히터, DOE/ANL 2024)], [@total-cold-point], [가정 (11-25 신규)],
    [*S28*], [−20 °C 배터리 저항 = 25 °C 값의 ×4.33 (Wu 2021, 40 Ah LFP의 EIS); 범위 ×3--×5 (P3 2022)], [@total-cold-point], [측정 비율, 다른 셀 (11-25)],
    [*S29*], [모든 모드에서 배터리 발열은 초기 DCIR (0.65 mΩ)의 1.25배 (D65)], [@total-loads], [*가정* (11-29)],
    [*S30*], [급속충전 충전소 냉각수: 물-글리콜 ≤ 20 °C, 100 L/min (트랙 1); 트랙 2는 충전기가 20 °C AC-110 공급], [냉각: D71, D73], [*가정* (11-30), 표준 없음 (B15)],
    [*S31*], [B427형 판 묶음에 트랙 1 HX 경량 프레임 2.5 kg (≈ 17 kg)], [냉각: D73], [*가정* (11-30)],
    [S32], [싣고 다니는 kg당 주행 손실 2.6--4.2 W/kg (C#sub[rr] 0.010, WLTC PKE 0.35 m/s², 회생 60 % / 없음, 구동계 0.85)], [냉각: D71], [가정 (11-30)],
    [S33], [Rheinmetall 밸브 질량 개당 0.5 kg (V1, V2, V3; 미공개)], [소형 부품: D70], [가정 (11-30)],
    [*S34*], [FKM / HNBR (V5는 플루오로실리콘)이 AC-110과 적합 (데이터시트 "적합", 엘라스토머 목록 없음)], [소형 부품 §2], [*가정*; AmpCool 또는 침지 시험],
    [*S35*], [후륜구동(RWD): 모터 하나(HVH250-090)와 인버터 하나가 구동 동력 전부(55 / 100 / 150 kW)를 담당; 전륜 모터 없음], [@total-loads; 모터: D64], [*가정* (사용자, 11-30, D76)],
    [O1], [배터리 전압과 예전 USABC 420 V 상한], [@total-basis], [11-17 해결],
    [*O2*], [급속충전: 10 min에 80 %], [@total-basis, @total-sb2], [D58로 대응; 열은 외부 냉각기로 (D67); 2트랙 (D73), 트랙 1 HX 산정 (D71); *경량 프레임 HX, eP80 곡선, 충전기 인터페이스 미결*],
    [O3], [100 kW 피크를 정상상태로 보는 것은 상한 (SB 2.0: 30 s에 셀당 +0.17 K)], [@total-loads], [유효],
    [O4], [코드의 Nu 7.54 대 8.235: $h$가 약 8 % 보수적], [배터리: 간극 모델], [유효],
    [O5], [Zhao의 핀 이득이 우리 간극에도 옮겨지는가?], [배터리: 간극 모델], [CFD 답: 아니오],
    [*O6*], [인버터 $T_j$ 기울기를 선정된 `jetc`가 아니라 A + E에서 가져옴], [@total-split], [주의],
    [O7], [150 kW에서도 칠러 열량이 100 kW 설계점보다 작다], [@total-split], [11-29 변경 (D66): 10 L/min·150 kW / 40 °C 실현 불가 (칠러 출구 9.2 °C); 터보 유량이면 6.27 ≈ 6.29 kW],
    [*O8*], [0.93--0.94 (HVH250 맵 아래쪽)에서 100 kW / 40 °C 점은 냉각기가 하나 더 필요; 0.92 = 참고용], [@total-split], [*미결*: 모터 손실 맵 (11-29)],
    [O9], [필터·밸브 포트 포함 펌프 양정 39.4--51.3 kPa (D69), 55 kW / 40 °C에서 최대], [@total-dp], [유효],
    [O10], [AC-110에서 모터 재킷은 층류 → 분사 냉각], [모터: 분사 대 재킷], [유효 (D53)],
    [O11], [S2 수치: 기울어진 격자, 열손실 5 %], [배터리: 첫 간극 CFD], [유효],
    [O12], [에너지 부족 0.6--1.7 % (입구 면을 통한 전도)], [배터리: 첫 간극 CFD], [유효],
    [O13], [간극 CFD에서 고른 분배 가정], [배터리: 첫 간극 CFD], [해결: 매니폴드],
    [*O14*], [통합 루프는 인버터에 유리, 더운 날 압축기에 불리], [@total-separate], [*미결* (혹서기 전략)],
    [O15], [최적 인버터 공급은 걸리는 한계에 따름: 고정 유량 → `par` ≈ 9 K 낮음; Δp/펌프 동력 → `jetc`], [@total-dp, @total-turbo], [11-25 해결: 터보 때문에 `jetc` 유지 (user)],
    [O16], [150 kW·10 L/min에서 $T_(j,"max")$ 162.0 °C, 목표 150 °C 초과], [@total-split, @total-turbo], [11-25 터보 유량으로 해결: 140.1 °C (11-29)],
    [O17], [인버터는 ≈ 2 s 안에 정상상태 → 모든 150 kW 상황 (DOE 30 s 피크 포함)에 터보 유량 필요], [@total-turbo], [유효 (추정)],
    [O18], [보조·실내 전류가 배터리 $I^2 R$을 높임 (100 kW / 40 °C에서 보조로 +5.7 %), 루프로 되먹이지 않음], [@total-power], [유효 (2차)],
    [O19], [저온 시동이 $P_"mech" \/ P_("elec,tot")$ 최저 (0.873); 배터리 자가 발열 (×4.33, Wu 2021)이 예열을 85에서 45 min으로 줄임], [@total-cold-result], [유효 (외기 손실 없음)],
    [*O20*], [모터 분기 유량 (40 °C와 터보에서 1.5--5.2 L/min)이 참조 모터의 정격 조건 8 L/min (HVH250-090)보다 낮음], [@total-motor], [*미결*, 논의 필요 (11-29)],
    [O21], [차량 탑재 급속충전 HX가 무거움: 산업용 SWEP B427 프레임 45 kg (주행 중 115--190 W)], [냉각: D71], [2트랙으로 대응 (D73): 경량 프레임 ≈ 17 kg / 충전기 쪽 HX],
    [O22], [입구 20 °C에서 4.8 C 코어-입구 온도 상승이 그대로 (32.69 대 32.63 K): 셀 내부 전도가 지배], [배터리 §4.8 C CFD], [유효 (11-30 CFD)],
    [O23], [터보는 모터 정격 피크 시간 (60 s)에서 끝남; 냉각 루프만으로는 40 °C에서 ≈ 17 min (인버터 $T_j$ 150 °C)], [@total-turbo-time], [유효 (D74; 제조사 냉각 조건의 모터)],
    [*O24*], [아직 다루지 않은 과제 항목: 신뢰성과 단일 고장점, 유체 적합성과 고장 격리, 분리형 기준안 계통도, 비용과 부피, 통합형 대 분리형 온도 균일도 (모드/제어 표는 11-30 완료, @tab-modes; 치수·질량·가격 @tab-dims)], [@total-review2, @tab-key-open], [*미결* (11-30)],
  ),
  caption: [2단계 가정과 관찰.],
  kind: table,
)

== 결정된 부품의 일관성 검토 (2026-11-29)
<total-consistency>
칠러와 소형 부품을 고르기 전에, 결정된 부품 (인버터 D59, 배터리 D58, 모터 참조 D64, 펌프 D62, 라디에이터 D63)을 서로,
그리고 코드와 대조했다 (user, 11-29; 11-29 사용자 확인 뒤 `consistency_bop_draft.md`에서 통합). 발견 사항과 처리:

#figure(
  table(columns: (0.3fr, 2.2fr, 1.6fr, 1.5fr),
    [\#], [발견 사항], [영향], [처리],
    [C1], [`phase2_loop.py`는 주행 배터리 열에 0.65 mΩ (초기)을 썼고, 노트와 급속충전 경우는 1.25 × 0.65 mΩ을 씀: 한 팩에 두 기준], [배터리 0.97 / 3.20 / 7.21 kW 대신 1.21 / 4.00 / 9.01 kW (55 / 100 / 150 kW); 칠러만 4.82 → 5.39 kW], [*D65*: 모든 모드 1.25배],
    [C2], [라디에이터 $U A$ 300 W/K는 10 L/min 카탈로그 점인데, 라디에이터는 모터 분기 유량 (1.5--5.9 L/min)만 받음; 카탈로그 경향은 $U A prop dot(V)^(0.565)$], [칠러만 4.82 → 5.69 kW; C1과 함께 6.29 kW; 10 L/min·150 kW / 40 °C 실현 불가; 예전 "UA 250" 민감도는 이를 과소평가 (고정 $x$)], [*D66*: 모델에 $U A(dot(V))$; 10 L/min 아래 HYDAC 시험이 최우선 (request.md B14)],
    [C3], [DOE 입구 압력 한계 (≤ 25 psi = 172 kPa)를 적어 두고 확인하지 않음; 펌프 토출이 곧 인버터 입구], [저온 시동은 필터 없이도 10 L/min·−20 °C에서 이미 176.9 kPa; D69 필터·밸브 포함 251 kPa], [필터 상류에 1.7 bar 릴리프 V4, 필터 자체 바이패스 (*D69*, `small_parts_notes.typ`); 저온 유량 릴리프 제한 7.24 L/min (11-29; D75 이후 6.20 L/min, 토출 140 kPa)],
    [C4], [두 모드에 칠러 하나를 그림; 주행용 칠러 Δp 법칙 (10 L/min에서 30 kPa, 층류)이면 80--120 L/min에서 240--360 kPa로 eP80의 200 kPa 초과], [급속충전 경로가 닫히지 않음], [*D67*: 외부 냉각기로 가는 전용 급속충전 HX; P&ID 다시 그림],
    [C5], [급속충전 배관 크기 미정; 16 mm는 80 / 120 L/min에서 286 / 620 kPa 손실], [--], [내경 32 mm (*D69*)],
    [C6], [저온 시동 서술이 예전 원심 펌프 (≈ 2 L/min) 기준], [옛 내용], [D62 용적식 펌프로 다시 씀 (10 L/min에서 65.5 W; D69 부품 이후 릴리프 제한 7.20 L/min에서 46.3 W; D75 이후 6.20 L/min에서 33.0 W); `power_chain.py` 재계산],
    [C7], [저온 시동 "라디에이터와 칠러 닫힘"이면 모터 분기가 라디에이터를 우회할 길이 없음], [부품 누락], [라디에이터 바이패스 V3 (*D69*; D70부터 전동 3방향 밸브); V1 $x$ = 1로 칠러 분기 차단 (D75부터: 칠러 분기 열고 칠러 정지, 펌프 속도 제한)],
    [C8], [D54 탱크 기준 0.6 kg + 1 L인데, 39.3 L 냉각유가 3.7 L 팽창 (−40 → 100 °C)], [탱크 부족], [5 L 탱크 (*D69*); 11-30부터 6 L (검토 T1, 급속충전 트랙 1 용적); D54 재계산 완료],
    [C9], [`separate_baseline.py` 설명문의 "배터리 간극 7.7 L" (SDI 시절); 코드는 22.1 L 계산], [주석만], [수정],
    [C10], [용어표 "FC (10→80 %)"; USABC는 10 min에 가용 에너지 80 %], [표현], [수정],
    [C11], [steps.md D62 터보 양정 95.6 kPa 대 결과 95.5 kPa], [반올림], [기록],
    [C12], [`cooling_notes.typ` 상태 표가 D65/D66 이전의 칠러와 $U A$를 담고 있었음], [옛 내용], [수정],
  ),
  caption: [11-29 일관성 검토: 발견 사항 C1--C12.],
)

확인하여 일관됨: 열부하 (인버터 $P(1\/eta - 1)$, 모터 $P(1 - eta)$, 에너지 수지 ≤ 0.6 %); 급속충전 열 71.3 kW = 200 × (4.8 ×
138 A)² × 1.25 × 0.65 mΩ; 루프 $T_j$와 65 °C 입구 사양 (기울기 1.05 K/K는 아직 차용, [O6]); 터보 양정 95.5 kPa = 칠러 60 + 배관
29 + 나머지 (D69 필터·밸브 포함 133.1 kPa); `fluids.py`의 AC-110 팽창 계수 = 데이터시트. 아직 어느 부품도 다루지 않음: −10 °C에서
30 min USABC 급속충전 (가열).

== 시제품 단계 종료 검토 (2026-11-30)
<total-review2>
11-30 사용자 확인 (`project_review_draft.md`에서 통합); 위 C1--C12에 이은 두 번째 검토.

=== 검토하면서 고친 것 (11-30, 결정 불필요)

#table(columns: 4,
  [\#], [위치], [이전], [현재],
  [F1], [그림 1 P&ID (`figs/phase1/total_design_deprecated/fig20_loop_pid*.png`)], [소형 부품 없음; 급속충전 HX "≤ 100 kPa"; 트랙 하나], [탱크, 스트레이너 F1, 필터 F2, 릴리프 V4, 분기 밸브 V1, 바이패스 V3 표시; 트랙 1에 상시 닫힘 V2 2개, HX 78.9 kPa (≤ 91.7); 트랙 2 주기],
  [F2], [소형 부품 배치도 (`sp1_layout.png`)], [역지 밸브 V5 표시], [V5 제거; V2에 NC 표시],
  [F3], [통합 설계, 칠러 절], [급속충전 HX "SWEP B25T/B220/B320T급, ≤ 100 kPa"], [B427형 판 묶음, 2-pass, 25장, 경량 프레임 (D71, D73)],
  [F4], [냉각 노트, 급속충전 HX 표와 상태 표], [같음, 급속충전 행 없음], [갱신; 2트랙 행 추가],
  [F5], [펌프 노트], [급속충전 "HX ≤ 100 kPa", 운전 범위 표의 "미정", "급속충전 칠러"용 미결 항목], [트랙 1 수치 (≈ 187 kPa, η 0.45에서 ≈ 830 W); 옛 미결 항목 종결],
  [F6], [모터 노트, 냉각 노트], [터보 지속시간 "모터가 정함, 미정"], [정격 피크 60 s; 냉각 쪽 ≈ 17 min (D74)],
)

=== 과제 요구 충족도 (2단계 항목 1–5와 평가 기준)

#table(columns: 3,
  [과제 항목], [상태], [빠진 것],
  [1) 분리형과 통합형 계통도, 펌프·저장조·필터·분배부·밸브·HX·*센서와 제어부* 표시], [통합형: 그림 1 + 소형 부품 배치도 (센서 포함) ✓], [*분리형 기준안 (그림 21)은 펌프–부품–HX만*: 탱크·필터·밸브·센서 없음; *제어 (모드별 각 밸브의 동작)가 본문에 흩어져 있고 하나의 제어 표가 없음*],
  [2) 출처를 단 열부하와 온도 한계; 민감도를 포함한 가정], [✓ (열부하, DOE/USABC 한계, [S] 목록, 오차 예산, 핵심 가정 표)], [셀 한계가 세 가지로 적혀 있었음: USABC 65 °C (배터리 노트), 문헌 35/40 °C, 45 °C (D74 가정). 설계값 하나를 고를 것 (→ T6에서 결정)],
  [3) 직렬 / 병렬 / 혼합 유로; 입구 온도, 유량, 총 열량, 온도 상승, Δp, 펌프와 HX 용량], [✓], [--],
  [4) 셀, 모터 권선·절연재, 인버터 패키지·실링과 유체의 적합성; 누설, 수분, 오염, 열화, *고장 격리*], [부분: 엘라스토머 가정 (FKM/HNBR, [S34]); 수분 영향 미정량; 배터리 오염 검토; 밸브 고장 시 동작], [*적합성과 고장 격리를 모은 절이 없음*],
  [5) 같은 조건에서 분리형 대 통합형: 부품 수, *비용*, 질량, *부피*, 보조동력, 최고 온도, *온도 균일도*], [부품 수, 질량, 보조동력, T\_j ✓ (D54)], [*비용과 부피 추정 없음*; 두 설계의 온도 균일도 비교 없음],
  [신뢰성: 유량 분배 이상, 막힘, 누설, 유체 열화, *단일 고장점*], [부분적으로 있음 (매니폴드 몬테카를로, 슬롯 오염, 노화; 밸브 고장 시 동작)], [*신뢰성 절이 없고, 통합 루프의 단일 고장점을 다루지 않음*: 주행 펌프 하나와 유체 하나가 인버터·모터·배터리를 모두 담당. 펌프나 누설 고장이 셋을 모두 멈추지만, 분리형은 한 루프가 살아남는다],
)

=== 기술적 발견 사항 (결정이나 수정이 필요했던 것)

#table(columns: 4,
  [\#], [발견 사항], [수치], [제안],
  [T1], [*급속충전 트랙 1 루프까지 세면 팽창 탱크가 작음.* 5 L 탱크 (C8)는 주행 냉각유 39.3 L로 산정; 급속충전 분기 (HX 4.9 L, 32 mm 배관 3 m 2.4 L, 펌프/스트레이너 ≈ 0.5 L)가 탱크를 공유], [0.094 × 47.1 L + 1 L = *5.4 L* > 5 L], [트랙 1용 6 L 탱크 (트랙 2: 충전기가 수위 관리)],
  [T2], [*저온 시동에서 전 유량이 모터 분사 링을 지나 DOE 모터 Δp를 넘음.* 주행에서는 분기비가 13.8 kPa로 제한되지만, −20 °C에서는 V1이 전부를 (x = 1) 모터로 보냄], [7.20 L/min에서 21.0 kPa (10 L/min에서 40.5 kPa) > 13.8 kPa], [예열용 작은 분사 링 바이패스 (고정 오리피스나 V3형 밸브), 또는 DOE 한계는 정격 온도에서만 적용한다고 명시],
  [T3], [*액침 팩의 압력 정격이 없음.* 주행: 팩은 펌프 흡입 쪽 (탱크 압력 근처). 급속충전 트랙 1: 배터리 입구 게이지 ≈ 64 kPa, eP80 토출 ≈ 187 kPa; 트랙 2: 충전기 펌프가 정함], [트랙 1에서 팩 ≈ 0.6 bar], [요구조건: 팩 외함 ≥ 1.5 bar 설계 (2 × 0.64 + 여유) 또는 급속충전 펌프 압력 제한; 트랙 2 충전기는 압력 조정 필요],
  [T4], [*터보뿐 아니라 DOE 준수도 명시해야 함.* DOE 유량 상한 (10 L/min)에서 150 kW / 30 s 피크는 T\_j 162.0 °C: 우리 목표 150 °C 초과, 절대 한계 175 °C 미만. 인버터는 ≈ 2 s 안에 정상상태 ([O17])이므로 30 s 피크는 정상 운전점], [162.0 °C < 175 °C], [상태 표에 한 문장: DOE 150 kW 피크는 10 L/min에서 175 °C 안으로 만족; 터보 (20 L/min)는 DOE를 넘어선 우리 확장이며 150 °C를 유지],
  [T5], [터보에서 모델의 인버터 Δp는 18.3 kPa (코어 3.06 + 매니폴드 여유 15.2, ∝ V²) > DOE 13.8 kPa. 매니폴드 요구조건 (20 L/min에서 ≤ 10.7 kPa)으로 이미 적혀 있지만 펌프 양정 (133 kPa)은 15.2를 포함], [18.3 kPa], [요구조건으로 유지; 터보 표에 양정이 ≈ 4.5 kPa 보수적이라고 명시],
  [T6], [*설계점의 배터리 셀 온도 대 셀 한계.* 100 kW를 정상상태로 보면 배터리 30 → 43.5 °C, 가장 뜨거운 셀 면 ≈ 44 °C. USABC 65 °C 안이지만 D74의 45 °C 경계에 있고 문헌 35/40 °C보다 높음], [≈ 44 °C], [§2 항목 2와 같음: 셀 설계 한계 하나로; 100 kW 정상상태는 상한임을 명시],
  [T7], [급속충전 막힌 분기: 트랙 2 (V2 없음)와 트랙 1의 티와 닫힌 V2 사이에 정체된 AC-110과 갇힌 공기], [--], [두 급속충전 티에 블리드 (V6); 짧은 분기],
  [T8], [최종 보고서 LaTeX (`report/final_report/report.tex`, 마지막 변경 11-22)가 D60–D74 이전 상태], [--], [예상대로: 최종 개정 때 조립; 옮길 결정 목록 정리],
)

=== 통과한 논리 점검

- *루프 순서와 온도 영역:* 배터리 (30 °C) → 펌프 → 인버터 (입구 = 배터리 출구, 설계점 43.5 °C, ≤ 65 °C) → 모터/라디에이터 대 칠러. 주행점 6개 모두에서 모든 부품 입구가 DOE/USABC 한계 안이며, 에너지 수지는 1 % 안에서 닫힌다.
- *주행 중 부품별 Δp는 DOE 13.8 kPa 이내:* 인버터 4.7, 모터 분사 ≤ 13.8 (제한). 펌프 토출 주행 ≤ 51 kPa / 터보 ≤ 132 kPa < 릴리프 170 kPa < DOE 입구 압력 172 kPa; −20 °C에서는 D75 규칙으로 토출 140 kPa.
- *급속충전:* 4.8 C에서 71.3 kW, 코어 62.6 °C (입구 30 °C) / 52.7 °C (20 °C), 모두 < 65 °C; 트랙 1 양정 187 kPa < eP80의 2 bar (eP80 범위 50–235 L/min); 필터 바이패스 3 bar는 1.7 bar 릴리프 아래에서 열리지 않음.
- *터보:* 60 s에서 모터가 제한; 냉각 쪽은 ≈ 17 min 전에는 제한하지 않음 (D74).
- *DOE 1 mm 입자 규칙:* 자이로이드 유로 (F-2, 2.5 mm 셀), 배터리 슬롯 1.5 × 1.5 mm, B427 (1 mm) ✓.
- *냉매는 절연유 루프와 분리* (과제) ✓. 칠러 정격 6.5 kW가 주행과 짧은 터보를 감당.
- *통합형 대 분리형:* 부품 14 대 18개, 39.0 대 45.7 kg (6 L 탱크, T1), 인버터 10.8–28.2 K 낮음, 40 °C에서 보조동력 +0.57 ~ +1.76 kW. 장단점을 솔직하게 적었다: 통합은 인버터와 질량에 유리하고, 더운 날 압축기 동력이 든다.
- *1단계 요구:* 절연유 기준 후보 ≥ 3개, 같은 Δp / 같은 펌프 동력 기준, Dirichlet 민감도를 포함한 가중 평가표, 핀 휜 이득은 가정하지 않고 CFD로 확인 ✓.

=== 결정 (user, 11-30)

#table(columns: 2,
  [\#], [결정],
  [T1], [*6 L 탱크* (급속충전 트랙 1 분기 포함 47.1 L의 팽창 + 여유 1 L). 반영: 소형 부품, 통합 설계, D54 (통합형 39.0 kg, 차이 6.7 kg)],
  [T2], [사용자 아이디어: 예열 중 *칠러는 끈 채 칠러 분기를 연다*. 이것만으로는 부족하다: 칠러 오일 쪽은 층류이고 −20 °C AC-110은 30 °C보다 점도가 15.1배 (10 L/min에서 ≈ 453 kPa)라 0.5 L/min만 받고 분사는 18.9 kPa에 머문다. *펌프 속도 제한과 합치면* 된다: 모터 5.83 L/min에서 정확히 13.8 kPa + 정지한 칠러로 0.37 L/min = 6.2 L/min (인버터 모듈당 2.07 L/min, 펌프 토출 140 kPa). 분사 Δp는 난류 (∝ ρu², ν와 무관)이므로 5.8 L/min이 어떤 온도에서나 모터의 상한이다; 오일이 데워지면 칠러 분기가 더 받아 루프가 10 L/min으로 돌아온다. *11-30 반영* (`calc/phase1/total_design_deprecated/power_chain.py`: 6.20 L/min, 토출 140 kPa, 33.0 W; 예열 시간 그대로)],
  [T3], [*비용과 안전을 위해 팩을 대기압 근처로:* 대기 개방 탱크 (제습 브리더, 캡 없음), 팩 출구 헤더는 항상 탱크와 열림, 저항 요소는 입구 헤더 상류. 셀 외함 ≈ 30 kPa 설계; 공급 매니폴드와 헤더 2 bar (eP80 최대, 막힘에도 견딤, 릴리프 밸브 불필요). 트랙 2: 충전기는 차량 탱크 압력으로 돌려보냄],
  [T4, T5], [제안대로 (서술 추가)],
  [T6], [*셀 설계 한계 = USABC 65 °C.* 반영: 기준 표, 터보 시간 (셀은 한 시간 내내 65 °C 아래; 45 °C는 참고선으로만)],
  [T7], [급속충전 분기: 연결할 때마다 *충전기 쪽 외부 루프가 공기를 뺌*; 급속충전 티에 차량 블리드 없음],
  [T8], [LaTeX 조립: 지금은 하지 않음],
)

=== 제안한 다음 단계 (순서대로)

1. #strike[T2 저온 시동 규칙] 11-30 반영.
2. 과제가 요구하는데 빠진 2단계 절 작성:
   - 신뢰성과 단일 고장점, 펌프·누설·밸브·막힘·유체 열화의 간단한 FMEA;
   - 유체 적합성과 고장 격리;
   - #strike[모드 / 제어 표] 11-30 완료 (@tab-modes, @tab-control);
   - 그림 1과 같은 수준의 분리형 기준안 계통도.
3. 통합형 대 분리형의 대략적인 *비용과 부피* (공개된 곳은 카탈로그 가격, 아니면 범위)로 과제 항목 5 완성. 부품 치수·질량·공개 가격은 @tab-dims (11-30); 펌프, B427, 밸브는 견적 필요.
4. 그다음 LaTeX 조립 (T8).

== 파일 지도
<total-files>
#figure(
  table(columns: (1.1fr, 1.6fr, 1.4fr),
    [파일], [계산 내용], [출력 / 쓰이는 곳],
    [`calc/fluids.py`], [AC-110 물성 (1단계)], [모든 모듈],
    [`calc/phase1/total_design_deprecated/phase2_loop.py`], [열부하, 배터리 간극, 루프 사슬, 분기비, Δp, 펌프, 민감도], [`results/phase1/total_design_deprecated/phase2_loop.json`; #ref(<total-loads>)--#ref(<total-dp>)],
    [`calc/phase1/total_design_deprecated/separate_baseline.py`], [분리형 기준안: 보조동력, $T_j$, 부품 수, 질량], [`results/phase1/total_design_deprecated/separate_baseline.json`; @total-separate],
    [`calc/phase1/cooling/radiator_catalogue.py`], [HYDAC 카탈로그에서 라디에이터 $U A$], [`results/phase1/cooling/radiator_catalogue.json`; @total-rad],
    [`calc/phase1/motor/motor_jacket_check.py`], [WEG 대 AC-110의 i3형 재킷], [`results/phase1/motor/motor_jacket_check.json`; @total-motor],
    [`calc/phase1/battery/fastcharge_cells.py`, `calc/phase1/battery/batt_manifold_sb2.py`], [급속충전 셀 선별; SB 2.0 이중 모드 매니폴드], [`results/phase1/battery/fastcharge_cells.json`, `batt_manifold_sb2.json`; @total-batt, @total-sb2],
    [`calc/phase1/inverter/cfd_module_post.py`], [인버터 모듈 CFD (`jetc`, A + E, Sung형)], [`results/phase1/inverter/cfd_module.json`; @total-inv],
    [`calc/phase1/total_design_deprecated/review_checks.py`], [@total-compare 뒤의 손 계산], [`results/phase1/total_design_deprecated/review_checks.json`],
    [`calc/phase1/inverter/inv_basis_check.py`], [비교 기준별 인버터 공급 방식; 150 kW에서 유량에 따른 $T_j$], [`results/phase1/inverter/inv_basis_check.json`; @total-turbo],
    [`calc/phase1/total_design_deprecated/power_chain.py`], [배터리 출력 → 축 출력: 보조동력, 실내 공조, 인버터·모터 손실; D75 규칙의 저온 시동], [`results/phase1/total_design_deprecated/power_chain.json`; @total-power, @total-cold],
    [`calc/phase1/small_parts/small_parts.py`], [데이터시트 기반 소형 부품 Δp와 질량 (필터, 밸브, 스트레이너)], [`phase2_loop.py`, `power_chain.py`, `separate_baseline.py`가 가져다 씀; @total-bop],
    [`calc/phase1/small_parts/v3_selection.py`, `calc/phase1/small_parts/v5_selection.py`], [밸브 후보 평가 행렬 (D70, D72)], [`results/phase1/small_parts/v3_selection.json`, `v5_selection.json`; `small_parts_notes.typ`],
    [`calc/phase1/total_design_deprecated/fc_hx_sizing.py`, `calc/phase1/total_design_deprecated/fc_cooling_options.py`], [급속충전 HX (Martin 1996, SWEP B427), V2 선택지; 2트랙 비교 (D71, D73)], [`results/phase1/total_design_deprecated/fc_hx_sizing.json`, `fc_cooling_options.json`; @total-sb2],
    [`calc/phase1/total_design_deprecated/turbo_duration.py`], [허용 터보 시간: 루프 모델 위 2노드 과도 해석 (D74)], [`results/phase1/total_design_deprecated/turbo_duration.json`; @total-turbo-time],
    [`tools/phase1/total_design_deprecated/make_phase2_figs.py`], [분기비에 따른 칠러 열량], [`figs/phase1/total_design_deprecated/fig16_loop_split.png`],
    [`tools/make_tikz_figs.py`], [P&ID, 분리형 루프, i3 도식], [`figs/phase1/total_design_deprecated/fig20_*`, `fig21_*`, `fig22_*`],
    [`tools/team_brief/make_phase2_tables.py`], [PR2 표와 매크로], [`report/team_brief/2026_11_16_PR2/tables/`],
  ),
  caption: [어떤 코드가 어떤 결과를 냈는가.],
)

// ---------------------------------------------------------------- 부록
#counter(heading).update(0)
#set heading(numbering: "A.1", supplement: [부록])
= 분리형 기준안 (D54)
<app-separate>
과제는 통합 루프를 분리형 기준안과 비교하도록 요구한다. 이 부록에 모두 담았다: 기준안의 배치와 모델, 통합 루프 대비 결과,
문헌이 반대 결론에 이르는 이유, 평가 틀. 코드: `calc/phase1/total_design_deprecated/separate_baseline.py` → `results/phase1/total_design_deprecated/separate_baseline.json`.

== 배치와 모델
<total-separate>
#figure(image("../../../figs/phase1/total_design_deprecated/fig21_integrated_vs_separate.png", width: 62%),
  caption: [D54의 분리형 기준안: 주행 루프 (펌프, 인버터, 모터 분사, 라디에이터)와 배터리 루프 (펌프, 액침 팩, 칠러), 둘 다 AC-110. #ref(<fig-pid>)의 통합 루프와 비교.],
) <fig-sep>

- 같은 부품을 AC-110 루프 둘로 나눔, 각 10 L/min, 분기 밸브 없음.
- *주행 루프:* 펌프 → 인버터 → 모터 분사 → 라디에이터 → 펌프. 주행 열은 전부 공기로; 인버터 입구 = 라디에이터 출구.
- *배터리 루프:* 펌프 → 배터리 → 칠러 → 펌프. 칠러가 배터리 열을 전부 맡고 입구 30 °C 유지 (i3와 같음, @fig-i3).
- 주행 루프에 WEG는 불가: 인버터가 세라믹 없는 패키지를 직접 냉각한다.
- [S22] 루프당 배관 6 m; 같은 분사 링과 칠러 Δp 모델; 두 설계 모두 0.30 kW 팬 하나.

정상상태의 주행 루프 ($Q_d = Q_"inv" + Q_"mot"$):
$ T_("mot,out") = T_"amb" + Q_d \/ (C (1 - e^(-U A \/ C))), quad T_("inv,in") = T_("mot,out") - Q_d \/ C $

== 결과
<total-sep-result>
#figure(
  table(columns: (1fr, 0.6fr, 0.6fr, 0.6fr, 0.6fr, 0.6fr, 0.6fr),
    [운전점], [통합 칠러 [kW]], [통합 보조 [W]], [통합 $T_(j,"max")$ [°C]], [분리 칠러 [kW]], [분리 보조 [W]], [분리 $T_(j,"max")$ [°C]],
    [100 kW, 25 °C], [4.33], [1 553], [129.9], [4.00], [1 489], [124.8],
    [100 kW, 40 °C], [6.29], [2 831], [129.9], [4.00], [1 946], [140.7],
    [55 kW, 25 °C], [1.49], [741], [81.5], [1.21], [692], [79.8],
    [55 kW, 40 °C], [2.70], [1 399], [81.5], [1.21], [829], [95.7],
    [150 kW, 25 °C], [4.04], [1 470], [162.0#super[!]], [1.21], [691], [174.2#super[!]],
    [150 kW, 40 °C], [5.69], [2 592], [162.0#super[!]], [1.21], [829], [190.2#super[!]],
  ),
  caption: [통합형 대 분리형 (`results/phase1/total_design_deprecated/separate_baseline.json`). #super[!] 목표 150 °C 초과.],
) <tab-sep>

#figure(
  table(columns: (1fr, 1fr, 1fr),
    [], [통합형], [분리형],
    [자체 루프 부품 (D69, D70)], [7: 펌프, 분기 밸브 V1, 바이패스 밸브 V3, 릴리프 V4, 스트레이너 F1, 필터 F2, 탱크 6 L], [11: 펌프 2, V3, V4 × 2, F1 × 2, F2 × 2, 탱크 1.7 + 4.0 L],
    [공통 부품 (개수만, 질량 제외)], [7 (급속충전 트랙 1): 라디에이터, 칠러, 충전 펌프, V2 × 2 (NC), 스트레이너 F3, 급속충전 HX, 커플링], [같은 7],
    [총 부품 / 센서], [14 / 7], [18 / 8],
    [부품 질량 (자체 부품, 호스)], [7.3 kg (호스 6 m 2.4 kg)], [12.2 kg (호스 12 m 4.8 kg)],
    [냉각유], [39.3 L (31.7 kg)], [41.5 L (33.5 kg)],
    [합계 (차이 기준)], [39.0 kg], [45.7 kg],
  ),
  caption: [부품과 질량 (`results/phase1/total_design_deprecated/separate_baseline.json`, 11-30에 D69 부품표, 6 L 탱크, D70 바이패스 밸브, V5 없는 급속충전 트랙 1로 재계산). 데이터시트 질량: 펌프 1.5 kg (Concentric 200 e-OP), 필터 0.82 kg (HYDAC LF 30). 가정: 바이패스 밸브 0.5 kg (Rheinmetall 3방향 전환 밸브, D70; 질량 미공개; 두 설계에 하나씩), 분기 밸브 0.5, 릴리프 0.2, 스트레이너 0.2 kg, 탱크 0.3 kg + 0.15 kg/L, 호스 0.40 kg/m. 냉각유: 배터리 30.1 L (간극 22.1 L + 헤더 8.06 L), 라디에이터 5.2 L, 배관 루프당 1.2 L, 모터 1 L, 칠러 0.5 L, 인버터 0.3 L, 탱크 여유 루프당 1 L. 11-29 이전 (일반 부품): 부품 6 대 8개, 34.1 대 37.3 kg.],
)

#heading(level: 4, numbering: none, outlined: false)[읽는 법]
- *[O14] 통합형 = 인버터에 유리, 더운 날 압축기에 불리.*
- 인버터: 분리형 주행 루프는 라디에이터 출구 (150 kW/40 °C에서 60.8 °C)로 인버터를 공급 → 190.2 °C; 통합 루프는 배터리
  출구로 공급 → 162.0 °C (28.2 K 낮음; 100 kW/40 °C에서 10.8 K).
- 40 °C 보조동력: +885 W (100 kW), +570 W (55 kW), +1 763 W (150 kW). 25 °C: +64 W (100 kW), +50 W (55 kW), 150 kW에서
  +779 W (두 설계 모두 필터와 스트레이너 포함; 분리형은 두 번 부담, 통합형에 −5 W). D65/D66과 분사 제한 이후 통합 루프는
  25 °C에서도 보조동력을 아끼지 못한다 (예전 −115 / −61 W): 작은 분기 유량에서 약해진 라디에이터가 열을 칠러로 넘긴다.
  작음: 주행 출력의 ≈ 0.1 %, 인버터 온도 이득에 비하면 작다.
- 개선 수단: 더운 날 배터리 입구 35 °C → 칠러 6.29 → 5.69 kW.
- 질량: 통합 루프는 펌프, 릴리프, 스트레이너, 필터, 탱크 하나씩과 호스 6 m를 줄인다 (−6.7 kg, 차이 기준의 ≈ 15 %).
  급속충전 장치는 두 설계에서 같다. D70 바이패스 밸브 (7.5 kg AMOT 왁스 밸브 대신 ≈ 0.5 kg)로 두 합계가 모두 7.0 kg
  줄었고, 차이는 그대로다.
- 비용: 추정 안 함 (공급사 가격 없음). 터보용 펌프 속도 범위는 양쪽 모두 셈에 넣지 않았다.

#figure(image("../../../figs/phase1/total_design_deprecated/fig22_i3_separate.png", width: 80%),
  caption: [분리형 루프의 양산 사례: 2015 BMW i3 #cite(<nrel17>) (인버터, DC/DC, 충전기, 모터 재킷용 WEG 루프; 실내와 배터리 바닥용 R134a 루프, 직접 팽창). PR2 예비 슬라이드 (`tools/make_tikz_figs.py`).],
) <fig-i3>

== 리뷰와 D54가 다른 이유
<total-integrated>
Esen #cite(<esen2026>): 통합 시스템이 분리형보다 30 % 효율적이다. D54 (우리 분리형 기준안): 통합 루프는 40 °C에서 보조동력이
_더_ 든다. 둘 다 맞을 수 있다: 비교하는 대상이 다르다. 두 설계는 같은 부품을 쓴다 (@fig-sep, @fig-pid).

#figure(
  table(columns: (1fr, 0.8fr, 0.8fr, 0.8fr, 0.8fr),
    [운전점], [통합 보조 [W]], [분리 보조 [W]], [통합 [주행 출력 대비 %]], [분리 [주행 출력 대비 %]],
    [55 kW, 25 °C], [741], [692], [1.35], [1.26],
    [55 kW, 40 °C], [1 399], [829], [2.54], [1.51],
    [100 kW, 25 °C], [1 553], [1 489], [1.55], [1.49],
    [100 kW, 40 °C], [2 831], [1 946], [2.83], [1.95],
    [150 kW, 25 °C], [1 470], [691], [0.98], [0.46],
    [150 kW, 40 °C], [2 592], [829], [1.73], [0.55],
  ),
  caption: [두 루프의 보조동력과 Das의 에너지 소비 비율 #cite(<das2026>) (보조동력 / 주행 출력) (`results/phase1/total_design_deprecated/separate_baseline.json`, D65/D66·소형 부품·6 L 탱크 반영 11-30 재계산). 150 kW 경우는 배터리 연속 부하.],
)

- *우리 불이익의 원인.* 공용 루프에서는 주행 열을 배터리 입구 30 °C까지 낮춰야 한다. 더운 날 라디에이터가 거기까지
  못 내리므로 칠러가 배터리 열뿐 아니라 주행 열까지 퍼낸다. 분리형 기준안에서는 주행 루프가 더 높은 온도에서 열을 공기로
  버리고, 칠러는 배터리만 본다.
- *25 °C.* D65/D66 이후 통합 루프는 모든 점에서 보조동력이 조금 더 든다, 25 °C에서도 (55 / 100 kW에서 +0.05 / +0.06 kW,
  150 kW에서 +0.78 kW).
- *리뷰 이득의 원인.* Esen의 통합 시스템은 주로 추운 날씨에 주행 열을 _활용_해서 (WHR이 PTC 에너지를 대체, −10 °C에서
  시스템 에너지의 최대 40 %) 그리고 협조 제어로 이긴다. 우리 운전점은 모두 따뜻하므로 이 이점은 구조적으로 D54에 없다.
- *우리 자체의 한랭 기후 추정 (@total-cold).* 라디에이터 바이패스, 칠러 정지: 주행 열과 차가운 배터리 자체의 $I^2 R$이
  55 kW에서 배터리 히터 없이 팩을 −20에서 +15 °C까지 ≈ 45 min (41--85 min)에 데운다. 분리형 기준안은 이를 위해 히터가
  필요하다.
- *에너지 비율.* 우리 보조동력은 주행 출력의 0.5--2.8 % (Das의 비교 수치).

*결론:* 통합형 대 분리형 판정은 기후에 따라 다르다. 운전점별로 적고, 결론 전에 저온 점 (−10 또는 −20 °C)을 더해야 한다.
D54는 지금 따뜻한 절반만 보여 준다.

== 평가 틀
<total-eval>
Das의 "통합 페널티" #cite(<das2026>)는 과제의 2단계 항목과 맞아떨어진다:

#figure(
  table(columns: (1.3fr, 1.4fr, 1.6fr),
    [Das 페널티 / 과제 항목], [D54에서 다뤘나?], [값 (통합형 대 분리형)],
    [부품 수], [예], [14 대 18 (그중 7개 공통)],
    [질량 (루프 부품 + 냉각유)], [예], [39.0 대 45.7 kg (차이 기준)],
    [보조동력], [예], [위 표],
    [비냉각능 (55 kW)], [도출], [5.08 kW / 39.0 kg = 0.130 대 5.08 / 45.7 = 0.111 kW/kg],
    [부피, 정비성, 비용], [*아니오*], [미결],
  ),
  caption: [D54에 대한 Das의 평가 틀.],
)

2단계 가중 평가표 (1단계처럼: 가중치 명시, 민감도 확인)가 있으면 이것들을 한 쪽에 모을 수 있다. Das의 행렬은 기준의
틀로만 쓰고, 가중치로는 쓰지 않는다.

#bibliography("total_design_deprecated_refs.yml", style: "ieee", title: [참고문헌])
