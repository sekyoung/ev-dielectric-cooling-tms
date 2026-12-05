"""Render the TikZ diagrams of the PR2 deck to PNG for the Typst part notes (Typst cannot run TikZ).
Source: report/team_brief/2026_11_16_PR2/PR2_talk.tex (tikzpicture blocks, in order) with the Phase 2 macros
(report/team_brief/2026_11_16_PR2/tables/p2_macros.tex), so the numbers stay those of results/phase1/total_design_deprecated/phase2_loop.json.
Output: figs/phase1/total_design_deprecated/fig20_loop_pid.png (integrated loop P&ID, 100 kW at 40 degC), figs/phase1/total_design_deprecated/fig21_integrated_vs_separate.png,
figs/phase1/total_design_deprecated/fig22_i3_separate.png (BMW i3 baseline).  Needs xelatex (TeX Live) and pdftoppm.
Run: .venv/bin/python tools/make_tikz_figs.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import os, re, shutil, subprocess, tempfile

ROOT = projpaths.ROOT
DECK = os.path.join(ROOT, "report", "team_brief", "2026_11_16_PR2")
NAMES = ["fig20_loop_pid", "fig21_integrated_vs_separate", "fig22_i3_separate"]

src = open(os.path.join(DECK, "PR2_talk.tex"), encoding="utf-8").read()
pics = re.findall(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}", src, flags=re.S)
assert len(pics) == len(NAMES), f"expected {len(NAMES)} tikzpictures, found {len(pics)}"

PRE = r"""\documentclass[border=4pt]{standalone}
\usepackage{kotex}
\usepackage{amsmath,amssymb,xcolor,tikz}
\usetikzlibrary{arrows.meta,positioning,calc}
\definecolor{ink}{HTML}{1A1A1A}\definecolor{sub}{HTML}{5A5A5A}\definecolor{rulec}{HTML}{9A9A9A}\definecolor{byp}{HTML}{1A5699}
\newcommand{\dC}{\,\textdegree C}
\newcommand{\key}[1]{#1}
\input{%s}
\begin{document}
%s
\end{document}
"""
# English labels for the (English) part notes; the deck itself keeps its Korean labels.
EN = [("배터리 팩 (바닥)", "Battery pack (floor)"), ("AC-110 강제 액침", "AC-110 immersion"), ("자이로이드 F-2", "gyroid F-2"),
      ("라디에이터 (공기)", "Radiator (air)"), ("칠러 (판형 HX)", "Chiller (plate HX)"), ("냉매 루프 (별도)", "Refrigerant loop (separate)"),
      ("압축기 약 ", "compressor approx. "), ("바이패스", "bypass"), ("(혼합)", "(mixed)"), ("유량 10", "Flow 10"), ("(DOE 상한)", "(DOE limit)"),
      ("배터리 상승 14.5", "Battery rise 14.5"), ("(피크를 정상상태로 본 보수적 값)", "(peak taken as steady, conservative)"),
      ("3방 밸브, 외기 온도로 제어", "three-way valve, set by ambient temperature"), ("분리형 1: 구동계 (AC-110)", "Separate loop 1: drive (AC-110)"),
      ("분리형 2: 배터리 (AC-110)", "Separate loop 2: battery (AC-110)"), ("루프 1: 물-글리콜(WEG) --- 구동계", "Loop 1: water-glycol (WEG) --- drive"),
      ("루프 2: 냉매(R134a) --- 실내 + 배터리", "Loop 2: refrigerant (R134a) --- cabin + battery"), ("라디에이터 + 팬", "Radiator + fan"),
      ("인버터(Si IGBT)", "Inverter (Si IGBT)"), ("충전기", "charger"), ("나선형 냉각 재킷", "helical cooling jacket"), ("전동 압축기", "E-compressor"),
      ("응축기(전면)", "Condenser (front)"), ("실내 증발기", "Cabin evaporator"), ("배터리 팩 바닥 냉매 관", "Refrigerant tubes under the pack"),
      ("직접 팽창", "direct expansion"), ("팽창밸브", "EXV"), ("라디에이터", "Radiator"), ("인버터", "Inverter"), ("모터", "Motor"),
      ("배터리", "Battery"), ("액침", "immersion"), ("분사", "spray"), ("칠러", "Chiller")]

PID_TIKZ = r"""\begin{tikzpicture}[>=Stealth, font=\footnotesize,
  box/.style={draw=ink, line width=0.6pt, rounded corners=2pt, align=center, minimum height=10mm, inner sep=3pt, fill=white},
  pipe/.style={->, line width=1.0pt, draw=ink},
  tl/.style={font=\scriptsize, text=sub, fill=white, inner sep=1pt},
  sp/.style={draw=orange!80!black, line width=0.8pt, rounded corners=1pt, fill=white, font=\tiny\bfseries, inner sep=1.5pt, minimum width=5mm, minimum height=3.6mm}]
\node[box, minimum width=36mm] (bat) at (0,0) {Battery pack (floor)\\BYD SB 2.0 (200S1P), AC-110\\$Q$ \QbattPkB\,kW \;|\; $\Delta p$ \battDp\,kPa};
\node[box, circle, minimum height=9mm, inner sep=1pt] (pump) at (3.35,0) {P};
\node[tl, anchor=south, align=center] at ($(pump.north)+(0,2pt)$) {$\Delta p$ \dptotalPkB\,kPa\\(\WpumpPkB\,W)};
\node[box, minimum width=34mm] (inv) at (6.2,0) {Inverter\\jet-fed gyroid F-2 (jetc) + E\\$Q$ \QinvPkB\,kW \;|\; $\Delta p$ \dpinverterPkB\,kPa\\{\scriptsize (core \dpinvertercorePkB{} + man.\ 3.8\,kPa)}};
\coordinate (split) at (9.1,0);
\node[box, minimum width=28mm] (mot) at (11.3,1.6) {Motor (spray)\\$Q$ \QmotPkB\,kW \;|\; $\Delta p$ \dpmotorsprayPkB\,kPa};
\node[box, minimum width=28mm] (rad) at (15.5,1.6) {Radiator (air)\\$Q$ \QradPkB\,kW \;|\; $\Delta p$ \dpradiatorPkB\,kPa};
\node[box, minimum width=28mm] (ch) at (15.5,-1.6) {Chiller (plate HX)\\$Q$ \QchPkB\,kW \;|\; $\Delta p$ \dpbranchchillerPkB\,kPa};
\node[box, dashed, minimum width=28mm, font=\scriptsize] (ref) at (15.5,-3.25) {Refrigerant loop (separate)\\compressor approx.\ \WcompPkB\,W};
\coordinate (merge) at (18.2,0);
\draw[pipe] (bat) -- (pump);
\node[tl, anchor=north] at (2.25,-0.22) {\TinvinPkB\dC};
\node[sp] at (2.35,0) {T\,F1};
\draw[pipe] (pump) -- (inv);
\node[sp, minimum width=4mm] at (4.1,0) {F2};
\draw[line width=0.6pt, draw=orange!80!black, ->] (3.85,0) -- (3.85,-0.75) -- (2.95,-0.75) -- (2.95,-0.1);
\node[sp] at (3.4,-0.75) {V4};
\draw[line width=1.0pt, draw=ink] (inv) -- node[tl, above=3pt]{\TinvoutPkB\dC} (split);
\fill[ink] (split) circle (1.3pt);
\node[sp] at (split) {V1};
\draw[pipe] (split) |- (mot);
\node[tl, anchor=east, align=right] at (9.0,1.6) {$x$=\xPkB\\\flowRadPkB\,L/min};
\draw[pipe] (mot) -- node[tl, above=5pt, pos=0.25]{\TmotoutPkB\dC} (rad);
\node[sp] (v3) at (13.45,1.6) {V3};
\draw[line width=0.6pt, draw=orange!80!black, dashed, ->] (v3.south) -- (13.45,0.75) -- (18.2,0.75);
\node[tl, anchor=north] at (15.8,0.72) {warm-up bypass (V3)};
\draw[pipe] (split) |- (ch);
\node[tl, anchor=east, align=right] at (9.0,-1.6) {bypass\\\flowChPkB\,L/min};
\draw[line width=1.0pt, draw=ink] (rad) -| node[tl, pos=0.35, above=2pt]{\TradoutPkB\dC} (merge);
\draw[line width=1.0pt, draw=ink] (ch) -| node[tl, pos=0.35, below=2pt]{\TchoutPkB\dC} (merge);
\fill[ink] (merge) circle (1.3pt);
\draw[pipe] (merge) -- (18.9,0) |- node[tl, pos=0.6, below=2pt]{\TbatinPkB\dC{} (mixed)} ($(bat.south)+(0,-3.45)$) -- (bat.south);
\draw[line width=0.6pt, draw=sub, dashed, <->] (ch) -- (ref);
\node[font=\scriptsize, text=sub, align=left, anchor=north west] at (2.0,-2.05) {Flow 10\,L/min (DOE limit);\; piping $\Delta p$ \dppipingPkB\,kPa,\; balancing valve \dpvalvePkB\,kPa (motor/rad.\ branch)\\Battery rise \battRisePk\,K (peak taken as steady, conservative)\\$x$: split valve V1, set by ambient temperature\\{\color{orange!80!black}small parts:} T tank 6\,L, F1 suction strainer, F2 filter 10\,\textmu m,\\V4 relief 1.7\,bar, V3 radiator bypass (D69/D70)};
\end{tikzpicture}"""

macros = os.path.join(DECK, "tables", "p2_macros.tex").replace("\\", "/")
with tempfile.TemporaryDirectory() as tmp:
    for name, pic in zip(NAMES, [PID_TIKZ, pics[1], pics[2]]):
        for ko, en in EN:
            pic = pic.replace(ko, en)
        assert not re.search("[\uac00-\ud7a3]", pic), name + ": untranslated Korean label"
        tex = os.path.join(tmp, name + ".tex")
        open(tex, "w", encoding="utf-8").write(PRE % (macros, pic))
        r = subprocess.run(["xelatex", "-interaction=nonstopmode", "-halt-on-error", name + ".tex"],
                           cwd=tmp, capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(f"{name}: xelatex failed\n" + r.stdout[-1500:])
        subprocess.run(["pdftoppm", "-r", "220", "-png", "-singlefile", name + ".pdf", name], cwd=tmp, check=True)
        shutil.copy(os.path.join(tmp, name + ".png"), os.path.join(ROOT, "figs", "phase1", "total_design_deprecated", name + ".png"))
        print("wrote figs/phase1/total_design_deprecated/" + name + ".png")

    # Extended AC-110 loop P&ID with the stationary fast-charge loop (D58), since D67 (user 11-29) through its own
    # fast-charge HX cooled by the charger (external cooler; vehicle stationary), not through the drive chiller.
    pic_byp = PID_TIKZ
    bypass_tikz = (
        r"\node[box, draw=byp, text=byp, minimum width=30mm, font=\scriptsize] (fchx) at (6.2,-4.6) {Fast-charge HX (Track 1, on board)\\AC-110 / station water-glycol\\$\geq$ 61\,kW, 78.9\,kPa at 120\,L/min ($\leq$ 91.7)};" "\n"
        r"\node[box, dashed, draw=byp, text=byp, minimum width=30mm, font=\scriptsize] (ext) at (11.6,-4.6) {External cooler (charger)\\station coolant $\leq$ 20\dC};" "\n"
        r"\draw[line width=0.6pt, draw=byp, dashed, <->] (fchx) -- node[tl, above=2pt, text=byp]{coupling} (ext);" "\n"
        r"\node[box, circle, draw=byp, text=byp, minimum height=7mm, inner sep=1pt, font=\scriptsize] (cp) at (2.6,-4.6) {CP};" "\n"
        r"\draw[->, line width=1.15pt, dashed, draw=byp] ($(bat.south)+(1.0,0)$) |- (cp.north);" "\n"
        r"\fill[byp] ($(bat.south)+(1.0,0)$) circle (1.5pt);" "\n"
        r"\draw[->, line width=1.15pt, dashed, draw=byp] (cp) -- (fchx);" "\n"
        r"\node[sp, draw=byp, text=byp] at ($(bat.south)+(1.0,-2.6)$) {V2};" "\n"
        r"\node[sp, draw=byp, text=byp] at ($(bat.south)+(-1.2,-2.6)$) {V2};" "\n"
        r"\draw[->, line width=1.15pt, dashed, draw=byp] (fchx.south) -- ++(0,-0.35) -| ($(bat.south)+(-1.2,0)$);" "\n"
        r"\node[tl, anchor=north west, align=left, text=byp] at (0.2,-5.65) {Dashed blue: stationary 4.8\,C fast charge, Track 1 (D67/D71/D73): battery $\rightarrow$ charging pump CP (80--120\,L/min) $\rightarrow$ fast-charge HX $\rightarrow$ battery;\\$Q$ 71.3\,kW; V2 = two normally-closed valves (no check valve); drive parts and drive chiller valved off.\\Track 2 (not drawn): HX, pump and fluid conditioning at the charger; the vehicle's AC-110 loops out through dry-break couplings.};" "\n"
        r"\end{tikzpicture}"
    )
    pic_byp = pic_byp.replace(r"\end{tikzpicture}", bypass_tikz)
    byp_name = "fig20_loop_pid_bypass"
    open(os.path.join(tmp, byp_name + ".tex"), "w", encoding="utf-8").write(PRE % (macros, pic_byp))
    r = subprocess.run(["xelatex", "-interaction=nonstopmode", "-halt-on-error", byp_name + ".tex"],
                       cwd=tmp, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"{byp_name}: xelatex failed\n" + r.stdout[-1500:])
    subprocess.run(["pdftoppm", "-r", "220", "-png", "-singlefile", byp_name + ".pdf", byp_name], cwd=tmp, check=True)
    shutil.copy(os.path.join(tmp, byp_name + ".png"), os.path.join(ROOT, "figs", "phase1", "total_design_deprecated", byp_name + ".png"))
    print("wrote figs/phase1/total_design_deprecated/" + byp_name + ".png")
