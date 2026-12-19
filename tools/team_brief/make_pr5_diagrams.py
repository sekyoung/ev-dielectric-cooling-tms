"""PR5 talk diagrams (TikZ -> standalone xelatex -> PNG 300 dpi) in report/team_brief/2026_12_8_PR5/figs/; spec: PR5_contents.md.
Needs xelatex (TeX Live, Noto Sans CJK KR) and pdftoppm.  Run: .venv/bin/python tools/team_brief/make_pr5_diagrams.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import glob, json, os, re, shutil, subprocess, tempfile
import fluids

ROOT = projpaths.ROOT
OUT = os.path.join(ROOT, "report", "team_brief", "2026_12_8_PR5", "figs")
J = lambda f: json.load(open(projpaths.res(f)))
LM = J("loop_model.json")["best"]["peak_40"]
N_REV = len(glob.glob(os.path.join(ROOT, "report", "final_report", "review_*.md")))
assert N_REV == 22, N_REV  # PR5_contents.md: 3 + 12 + 7 review files (final opus + chairman 1-6)
# same candidate filter as loop_model.best() at V = 10 L/min
N_PAIRS = sum(1 for i in range(21) for x in range(100) if 0 < x * 10 / 100 + i * 0.5 <= 10 + 1e-9)
assert N_PAIRS == 1069, N_PAIRS
# hard limits = keys of the ok = dict(...) in loop_model.loop()
_src = open(os.path.join(ROOT, "calc", "phase2", "total_design", "loop_model.py"), encoding="utf-8").read()
N_LIM = len(re.findall(r"(\w+)=(?!=)", re.search(r"ok = dict\((.*?)\)\n    Qtot", _src, re.S).group(1)))
assert N_LIM == 11, N_LIM

PRE = r"""\documentclass[border=3pt]{standalone}
\usepackage{fontspec}\setmainfont{Noto Sans CJK KR}
\usepackage{amsmath,xcolor,tikz}
\usetikzlibrary{arrows.meta,positioning,calc,fit}
\definecolor{ink}{HTML}{1A1A1A}\definecolor{sub}{HTML}{5A5A5A}\definecolor{rulec}{HTML}{9A9A9A}
\definecolor{accent}{HTML}{1A4F8A}\definecolor{okc}{HTML}{0A8A23}\definecolor{warnc}{HTML}{C25A1A}\definecolor{revc}{HTML}{C0282A}
\definecolor{oil}{HTML}{B8860B}
\newcommand{\dC}{\,\textdegree C}
\newcommand{\hd}[1]{{\Large\bfseries #1}}\newcommand{\sm}[1]{{\normalsize\color{sub}#1}}
\begin{document}
%s
\end{document}
"""


def s02_problem():
    """Slide 2: selected M0 topology with the four hard constraints. Data: loop_model.json best.peak_40 (heat),
    calc/fluids.py at 65 degC (AC-110 / WEG ratios), fr/02_basis.tex tab:basis (DOE caps, 30 degC target)."""
    a, w = fluids.ac110(65.0), fluids.weg(65.0)
    r_cap, r_mu, r_k = a["rho"] * a["cp"] / (w["rho"] * w["cp"]), a["mu"] / w["mu"], a["k"] / w["k"]
    kw = lambda q: f"{q / 1000:.2f}"
    return r"""\begin{tikzpicture}[>=Stealth, font=\large,
  box/.style={draw=ink, line width=0.9pt, rounded corners=3pt, align=center, minimum height=13mm, minimum width=27mm, inner sep=3pt, fill=white},
  pmp/.style={draw=ink, line width=0.9pt, circle, minimum size=10mm, inner sep=0pt, fill=white, font=\large\bfseries},
  pipe/.style={->, line width=1.6pt, draw=oil},
  q/.style={font=\normalsize, text=sub},
  tag/.style={draw=revc, line width=0.9pt, rounded corners=2pt, text=revc, fill=white, font=\normalsize, align=center, inner sep=3pt},
  lead/.style={draw=revc, line width=0.7pt}]
% parts
\node[box] (bat) at (0,0) {\textbf{Battery}\\[-1pt]{\normalsize\color{sub}""" + kw(LM["Q_batt"]) + r"""\,kW}};
\node[pmp] (p1) at (3.4,0) {P1};
\node[box] (inv) at (6.6,0) {\textbf{Inverter}\\[-1pt]{\normalsize\color{sub}""" + kw(LM["Q_inv"]) + r"""\,kW}};
\coordinate (v1) at (9.6,0);
\node[box] (mot) at (12.0,2.6) {\textbf{Motor}\\[-1pt]{\normalsize\color{sub}""" + kw(LM["Q_mot"]) + r"""\,kW}};
\node[box] (rad) at (15.6,2.6) {\textbf{Radiator}};
\node[box] (ch) at (13.8,-2.0) {\textbf{Chiller}};
\node[box, dashed, draw=accent, text=accent, minimum height=11mm, font=\normalsize] (ref) at (13.8,-4.4) {R-1234yf loop, separate\\[-1pt](chiller plates)};
\node[pmp, draw=accent, text=accent] (p2) at (4.6,2.6) {P2};
\coordinate (mix) at (17.9,0);
\coordinate (hdr) at (1.7,0);
\coordinate (tee) at (9.6,2.6);
% oil lines
\draw[pipe] (bat) -- (p1);
\draw[pipe] (p1) -- (inv);
\draw[line width=1.6pt, draw=oil] (inv) -- (v1);
\draw[line width=1.6pt, draw=oil] (v1) -- (tee);
\draw[pipe] (tee) -- (mot);
\draw[pipe] (mot) -- (rad);
\draw[pipe] (v1) |- (ch);
\draw[line width=1.6pt, draw=oil] (rad) -| (mix);
\draw[line width=1.6pt, draw=oil] (ch) -| (mix);
\draw[pipe] (mix) -- (19.0,0) -- (19.0,-6.1) -| (bat.south);
\draw[pipe, draw=accent] (hdr) |- (p2);
\draw[line width=1.6pt, draw=accent] (p2) -- (tee);
\fill[oil] (v1) circle (2.4pt); \fill[oil] (mix) circle (2.4pt); \fill[accent] (hdr) circle (2.4pt); \fill[oil] (tee) circle (2.4pt);
\node[font=\normalsize\bfseries, text=sub, anchor=east] at ($(v1)+(-0.15,-0.4)$) {V1};
\node[q, text=accent, anchor=south] at ($(p2.north)+(0,1pt)$) {boost};
\draw[dashed, line width=0.9pt, draw=accent, <->] (ch) -- (ref);
% constraint tags (red)
\node[tag] (t1) at (6.3,-4.7) {AC-110 vs WEG at 65\dC:\\$\rho c_p$ """ + f"{r_cap:.2f}" + r"""$\times$, $\mu$ """ + f"{r_mu:.1f}" + r"""$\times$, $k$ """ + f"{r_k:.2f}" + r"""$\times$};
\draw[lead] (t1.south) -- ++(0,-0.82);
\node[tag, font=\small] (t2) at (7.3,1.55) {DOE, per part:\\$\le$ 10\,L/min, $\le$ 2\,psi\\inlet $\le$ 85\dC};
\draw[lead] (t2.south -| inv.north) -- (inv.north);
\draw[lead] (t2.east) -- (11.0,1.55) -- (11.0,1.95);
\node[tag] (t3) at (6.6,-2.0) {live 650\,V copper};
\draw[lead] (t3) -- (inv.south);
\node[tag] (t4) at (19.0,-3.4) {min.\ passage 1\,mm};
\node[draw=okc, line width=0.9pt, rounded corners=2pt, text=okc, fill=white, font=\normalsize, align=center, inner sep=3pt] (t5)
  at (2.4,-3.2) {30\dC{} inlet\\at 40\dC{} ambient};
\draw[draw=okc, line width=0.7pt] (t5.west) -| ($(bat.south)+(0,-0.45)$);
\end{tikzpicture}"""


def s03_strategy():
    """Slide 3: the four tools and the fix/rerun loop. Data: counts from PR5_contents.md slide 3 (review files counted
    from report/final_report/review_*.md, search grid from loop_model.best())."""
    return r"""\begin{tikzpicture}[>=Stealth, font=\large,
  st/.style={draw=#1, line width=1.2pt, rounded corners=4pt, align=center, text width=46mm, minimum height=34mm, inner sep=4pt, fill=#1!7},
  arr/.style={->, line width=1.6pt, draw=ink}]
\node[st=gray] (b1) at (0,0) {\hd{1\enspace CFD}\\[2pt]\sm{OpenFOAM v2406}\\[6pt]inverter: 3 finalists\\battery: 4.8\,C charge};
\node[st=accent] (b2) at (5.6,0) {\hd{2\enspace Fitted models}\\[2pt]\sm{component\_models.py}\\[6pt]6 parts + AC-110\\+ pessimistic set};
\node[st=accent] (b3) at (11.2,0) {\hd{3\enspace Loop search}\\[2pt]\sm{loop\_model.best()}\\[6pt]$x$ 0--0.99, $V_b$ 0--10\,L/min\\min.\ auxiliary power};
\node[st=warnc] (b4) at (16.8,0) {\hd{4\enspace Agent review}\\[2pt]\sm{6 roles}\\[6pt]""" + str(N_REV) + r""" reviews\\7 rounds + 7 final};
\draw[arr] (b1) -- (b2); \draw[arr] (b2) -- (b3); \draw[arr] (b3) -- (b4);
\draw[->, line width=1.6pt, draw=warnc] (b4.south) -- ++(0,-0.7) -| node[pos=0.25, below=3pt, text=warnc, font=\large]{fix $\rightarrow$ rerun \texttt{run\_all.sh}} (b2.south);
\end{tikzpicture}"""


def s09_opt_review():
    """Slide 9: loop_model.best() search, review loop and three bugs before -> after. Data: candidate count recomputed
    from loop_model.best(); 'after' values from loop_model.json, model_conservatism.json, coldstart_model.json,
    p150_duration_model.json; 'before' values from steps.md D109/D110/D111 (history, no JSON key)."""
    p1 = LM["pump"]["n"]
    p1_pess = J("model_conservatism.json")["pessimistic_hold"]["peak_40"]["P1_rpm"]
    cold = J("coldstart_model.json")["cold_point"]
    sat = J("p150_duration_model.json")["cases"]["40"]["chiller_sat_s"] / 60
    assert (round(p1), round(p1_pess), round(cold["V_lpm"], 2), round(sat, 1)) == (2906, 2967, 8.54, 5.5)  # PR5_contents slide 9
    rows = [(r"150\,kW transient start\\{\normalsize\color{sub}r2 code C1 $\rightarrow$ D109}",
             r"started at 30.45\dC\\chiller sat.\ 7.6\,min",
             r"true 55\,kW start\\chiller sat.\ \textbf{" + f"{sat:.1f}" + r"\,min}"),
            (r"Pump chart, 250\,rpm floor\\{\normalsize\color{sub}r7 chair, final major 1 $\rightarrow$ D111}",
             r"1 spec point; P1 3373\,rpm\\pessimistic 3527\,rpm $>$ 3500",
             r"138-point chart; P1 \textbf{" + f"{p1:.0f}" + r"}\,rpm\\pessimistic \textbf{" + f"{p1_pess:.0f}" + r"}\,rpm"),
            (r"Cold-start chiller viscosity\\{\normalsize\color{sub}r4 chair/numbers major 1 $\rightarrow$ D110}",
             r"chiller oil at $-$15\dC\\8.60\,L/min (chiller 2.06)",
             r"$-$20\dC, relief-limited\\\textbf{" + f"{cold['V_lpm']:.2f}" + r"}\,L/min (chiller " + f"{cold['V_chiller']:.2f}" + r")")]
    body = r"\\[3pt]\hline\rule{0pt}{14pt}".join(
        r"\begin{tabular}[t]{@{}l@{}}" + a + r"\end{tabular} & \begin{tabular}[t]{@{}l@{}}" + b
        + r"\end{tabular} & \begin{tabular}[t]{@{}l@{}}" + c + r"\end{tabular}" for a, b, c in rows)
    return r"""\begin{tikzpicture}[>=Stealth, font=\large,
  st/.style={draw=#1, line width=1.2pt, rounded corners=4pt, align=center, minimum height=24mm, inner sep=4pt, fill=#1!7},
  arr/.style={->, line width=1.6pt, draw=ink}]
\node[st=accent, text width=62mm] (b1) at (0,0) {\hd{loop\_model.best()}\\[3pt]""" + f"{N_PAIRS:,} of 2,100" + r""" pairs $(x, V_b)$ flow-valid\\min.\ $W_\mathrm{aux}$, """ + str(N_LIM) + r""" hard limits};
\node[st=gray, text width=40mm] (b2) at (6.4,0) {\hd{Outputs}\\[3pt]results JSON\\report (109 pp)};
\node[st=warnc, text width=52mm] (b3) at (12.2,0) {\hd{Agent review}\\[3pt]""" + str(N_REV) + r""" reviews\\6 roles};
\draw[arr] (b1) -- (b2); \draw[arr] (b2) -- (b3);
\draw[->, line width=1.6pt, draw=warnc] (b3.north) -- ++(0,0.6) -| node[pos=0.25, above=2pt, text=warnc]{fix $\rightarrow$ rerun \texttt{run\_all.sh}} (b1.north);
\node[anchor=north, inner sep=0pt] at (6.1,-2.0) {\renewcommand{\arraystretch}{1.1}\setlength{\tabcolsep}{8pt}%
\begin{tabular}{lll}
\textbf{Bug found by review} & \textbf{Before} & \textbf{After (fixed, rerun)}\\[2pt]\hline\rule{0pt}{14pt}""" + body + r"""\\[3pt]\hline
\end{tabular}};
\end{tikzpicture}"""


FIGS = [("pr5_s02_problem", s02_problem), ("pr5_s03_strategy", s03_strategy), ("pr5_s09_opt_review", s09_opt_review)]

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for name, fn in FIGS:
            open(os.path.join(tmp, name + ".tex"), "w", encoding="utf-8").write(PRE % fn())
            r = subprocess.run(["xelatex", "-interaction=nonstopmode", "-halt-on-error", name + ".tex"], cwd=tmp, capture_output=True, text=True)
            if r.returncode:
                raise SystemExit(f"{name}: xelatex failed\n" + r.stdout[-2000:])
            subprocess.run(["pdftoppm", "-r", "300", "-png", "-singlefile", name + ".pdf", name], cwd=tmp, check=True)
            shutil.copy(os.path.join(tmp, name + ".png"), os.path.join(OUT, name + ".png"))
            print("wrote", os.path.relpath(os.path.join(OUT, name + ".png"), ROOT))
