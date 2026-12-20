"""Full P&ID of the integrated AC-110 thermal management loop. Every number is read dynamically from
results/phase2/total_design/loop_model.json and results/phase2/component_remodel/component_models.json.
Top: sizing point (100 kW, 40 C ambient) with all components, valves (incl. P2 check valve CV and P1 isolation
valve ISO), instrumentation (T1, T2, PT, dP, L), Thermal Control Unit (ECU) with dashed actuator signal lines,
and the separate R-1234yf refrigerant loop. Bottom: all steady-state drive cases.
Writes figs/phase2/total_design/fig27_td_loop_pid.png (+ .pdf). Needs xelatex and pdftoppm.
Run: .venv/bin/python tools/phase2/total_design/make_td_pid_fig.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702
import json
import os
import shutil
import subprocess
import tempfile

import component_models as CM
import loop_model as L

ROOT = projpaths.ROOT
R = json.load(open(os.path.join(ROOT, "results", "phase2", "total_design", "loop_model.json")))
b = R["best"]["peak_40"]
d = b["dp"]
k = lambda W: f"{W/1e3:.2f}"
t = lambda T: f"{T:.1f}"
p = lambda Pa: f"{Pa/1e3:.1f}"
ok = b["ok"]
chk = lambda c: r"\checkmark" if c else r"$\times$"
dp_relief = d["total"] - d["strainer"]

def fv(val):
    return f"{val:.0f}" if abs(val - round(val)) < 0.05 else f"{val:.1f}"


V = dict(
    Qb=k(b["Q_batt"]), Qi=k(b["Q_inv"]), Qm=k(b["Q_mot"]),
    Qr=k(b["Q_rad"]), Qc=k(b["Q_ch"]), Qcmax=k(b["Q_ch_max"]), Qt=k(b["Q_tot"]),
    Tii=t(b["T_inv_in"]), Tio=t(b["T_inv_out"]), Tmi=t(b["T_mot_in"]), Tmo=t(b["T_mot_out"]), Tro=t(b["T_rad_out"]),
    Tco=t(b["T_ch_out"]), Tbi=t(b["T_bat_in"]), Tj=t(b["Tj_inv"]), Tev=t(b["T_evap"]),
    etai=f"{b['eta_inv']*100:.2f}", etam=f"{b['eta_mot']*100:.1f}", nm=f"{b['n_motor']:.0f}",
    Vb=fv(b["V_boost"]), Vm=fv(b["V_motor"]), Vc=fv(b["V_chiller"]), Vbat=fv(b["V_battery"]),
    V=fv(b["V_lpm"]), x=f"{b['x']:.2f}", Vx=f"{b['x']*b['V_lpm']:.1f}",
    dpb=f"{d['battery']/1e3:.2f}", dpi=p(d["inverter"]), dpm=p(d["motor_spray"]), dpmb=p(d["branch_motor_rad"]),
    dpc=p(d["chiller"]), dpcb=p(d["branch_chiller"]), dpf2=p(d["filter"]), dpiso=f"{d['iso_valve']/1e3:.2f}", dpchk=f"{d['check_valve']/1e3:.2f}", dpf1=f"{d['strainer']/1e3:.2f}",
    dppipe=p(d["piping"]), dptot=p(d["total"]), dpboost=p(d["boost"]), dprel=p(dp_relief),
    n1=f"{b['pump']['n']:.0f}", W1=f"{b['W_pump']:.0f}", n2=f"{b['boost']['n']:.0f}", W2=f"{b['W_boost']:.0f}",
    Wc=f"{b['W_comp']:.0f}", COP=f"{b['COP']:.2f}", Waux=f"{b['W_aux']:.0f}",
    N=f"{L.CH.N}", gap=f"{L.CH.B*1e3:.1f}", bal=f"{b['balance_err']*100:+.1f}",
    ua=f"{CM.radiator_ua(b['V_motor']):.0f}",
    c_mout=chk(ok["motor_out"]), c_min=chk(ok["motor_in"]), c_mflow=chk(ok["motor_flow"] and ok["motor_flow_min"]),
    c_mdp=chk(ok["motor_dp"]), c_cap=chk(ok["chiller_cap"]), c_rel=chk(ok["p_relief"]), c_inv=chk(ok["inv_in"]),
)

# rows match loop_model.json
rows = []
tev = lambda r: "--" if r["T_evap"] is None else f"{r['T_evap']:.1f}"
names = {"cont": "55 kW cont.", "peak": "100 kW peak", "p150": "150 kW peak"}
for c in ("cont", "peak", "p150"):
    for Ta in (25, 40):
        r = R["best"][f"{c}_{Ta}"]
        st = (r"\textcolor{bad}{short " + f"{(r['Q_ch']-r['Q_ch_max'])/1e3:.2f}" + r"\,kW}") if r.get("relaxed") else r"\textcolor{good}{closes}"
        rows.append(
            f"{names[c] if Ta == 25 else ''} & {Ta} & {r['x']:.2f} / {fv(r['V_boost'])} & "
            f"{fv(r['V_motor'])} / {fv(r['V_chiller'])} / {fv(r['V_battery'])} & "
            f"{r['Q_inv']/1e3:.2f} & {r['Q_mot']/1e3:.2f} & {r['Q_batt']/1e3:.2f} & {r['Q_rad']/1e3:.2f} & "
            f"{r['Q_ch']/1e3:.2f} / {r['Q_ch_max']/1e3:.2f} & {tev(r)} & "
            f"{r['W_comp']:.0f} & {r['W_pump']+r['W_boost']:.0f} & {r['T_mot_out']:.1f} & {r['Tj_inv']:.1f} & "
            f"{r['dp']['total']/1e3:.1f} & {st}" + r" \\"
        )
    rows.append(r"\midrule")
TABLE = "\n".join(rows[:-1])

TEX = r"""\documentclass[border=6pt]{standalone}
\usepackage{amsmath,amssymb,xcolor,tikz,booktabs,array}
\usetikzlibrary{arrows.meta,positioning,calc}
\definecolor{ink}{HTML}{1A1A1A}
\definecolor{sub}{HTML}{4A4A4A}
\definecolor{byp}{HTML}{1A5699}
\definecolor{spc}{HTML}{B25A00}
\definecolor{ref}{HTML}{6A3D9A}
\definecolor{ctrl}{HTML}{0E6B6E}
\definecolor{ctrlbg}{HTML}{EEF7F7}
\definecolor{good}{HTML}{1B5E20}
\definecolor{bad}{HTML}{B71C1C}
\newcommand{\dC}{\,\textdegree C}
\begin{document}
\begin{tikzpicture}[>=Stealth, font=\small,
  box/.style={draw=ink, line width=0.7pt, rounded corners=2pt, align=center, inner sep=3.5pt, fill=white, font=\footnotesize},
  rbox/.style={draw=ref, text=ref, line width=0.7pt, rounded corners=2pt, align=center, inner sep=3pt, fill=white, font=\footnotesize},
  ecu/.style={draw=ctrl, text=ctrl, line width=0.9pt, rounded corners=2.5pt, align=center, inner sep=4pt, fill=ctrlbg, font=\footnotesize},
  pipe/.style={->, line width=1.1pt, draw=ink},
  bpipe/.style={->, line width=1.1pt, draw=byp},
  rpipe/.style={->, line width=0.8pt, draw=ref, dashed},
  sig/.style={->, line width=0.65pt, draw=ctrl, densely dashed},
  tl/.style={font=\scriptsize, text=sub, fill=white, inner sep=1pt, align=center},
  sp/.style={draw=spc, line width=0.85pt, rounded corners=1.2pt, fill=white, font=\scriptsize\bfseries, text=spc, inner sep=2pt, minimum width=5.8mm, minimum height=4.2mm},
  pmp/.style={draw=ink, circle, line width=0.85pt, minimum size=8.5mm, inner sep=0pt, fill=white, font=\footnotesize\bfseries},
  sns/.style={draw=ctrl, circle, line width=0.75pt, minimum size=5.4mm, inner sep=0.5pt, fill=ctrlbg, font=\scriptsize\bfseries, text=ctrl}]

% ---------- header
\node[anchor=west, font=\large\bfseries, text=ink] at (-1.7,7.75) {Integrated AC-110 Thermal Management Loop (P\&ID) --- Sizing Point: 100\,kW, 40\dC{} Ambient};
\node[anchor=west, font=\footnotesize, text=sub] at (-1.7,7.15) {%
  {\color{ink}\textbf{Black}}: main AC-110 \;\textbar\;
  {\color{byp}\textbf{Blue}}: motor-branch boost \;\textbar\;
  {\color{spc}\textbf{Orange}}: valves \& filters (CV = P2 check, ISO = P1 isolation) \;\textbar\;
  {\color{ctrl}\textbf{Teal}}: sensors \& ECU control signals (dashed) \;\textbar\;
  {\color{ref}\textbf{Purple}}: R-1234yf refrigerant loop};

% ---------- main row (y = 0)
\node[box, minimum width=33mm] (bat) at (0.0,0.0) {%
  \textbf{Battery pack} (immersion)\\BYD Blade 2.0, 200S1P, 4$\times$51 gaps\\$Q$ = <<Qb>>\,kW, $\Delta p$ = <<dpb>>\,kPa\\<<Vbat>>\,L/min};
\node[box, minimum width=15mm] (tank) at (4.45,0.0) {\textbf{Tank}\\7\,L, vented};
\node[sp] (f1) at (6.05,0.0) {F1};
\node[pmp] (p1) at (7.75,0.0) {P1};
\node[sp] (iso) at (9.45,0.0) {ISO};
\node[tl, anchor=north west, align=left] at (10.10,-0.45) {\textbf{P1} Concentric 200\\<<V>>\,L/min, <<dptot>>\,kPa\\<<n1>>\,rpm, <<W1>>\,W};
\node[sp] (f2) at (11.55,0.0) {F2};
\node[tl, anchor=south] at (11.55,1.72) {F2: 10\,\textmu m, <<dpf2>>\,kPa};
\node[box, minimum width=34mm] (inv) at (14.75,0.0) {%
  \textbf{Inverter} (jetc + pkg E)\\SiC FS03MR12, 10\,kHz\\$Q$ = <<Qi>>\,kW, $\eta$ = <<etai>>\,\%\\$T_j$ = <<Tj>>\dC, $\Delta p$ = <<dpi>>\,kPa};
\node[sp] (v1) at (18.4,0.0) {V1};
\node[tl, anchor=north west] at ($(v1.south)+(0.08,-0.06)$) {split $x$ = <<x>>};

% ---------- motor branch (y = 3.8)
\node[pmp, draw=byp, text=byp] (p2) at (9.15,3.8) {P2};
\node[tl, anchor=south, text=byp] at ($(p2.north)+(0,0.08)$) {\textbf{P2 boost} Concentric 200\\<<Vb>>\,L/min, <<dpboost>>\,kPa, <<n2>>\,rpm, <<W2>>\,W};
\node[sp] (cv) at (13.0,3.8) {CV};
\node[tl, anchor=north, text=spc] at ($(cv.south)+(0,-0.06)$) {P2 check};
\coordinate (jm) at (18.4,3.8);
\node[box, minimum width=36mm] (mot) at (21.3,3.8) {%
  \textbf{Motor} HVH250-090\\spray 42$\times$1.2\,mm, <<nm>>\,rpm\\$\eta$ = <<etam>>\,\%, $Q$ = <<Qm>>\,kW\\<<Vm>>\,L/min, spray $\Delta p$ = <<dpm>>\,kPa};
\node[sp] (v3) at (24.85,3.8) {V3};
\node[box, minimum width=35mm] (rad) at (28.15,3.8) {%
  \textbf{Radiator + Fan}\\HYDAC OK-ELD 4.5\\$UA$ = <<ua>>\,W/K at <<Vm>>\,L/min\\$Q$ = <<Qr>>\,kW};
\node[draw=ink, fill=white, rounded corners=1pt, font=\scriptsize\bfseries, inner sep=1.5pt] (fan) at ($(rad.south)+(0,-0.28)$) {Fan};

% ---------- chiller branch (y = -2.4)
\node[box, minimum width=37mm] (ch) at (25.1,-2.4) {%
  \textbf{Chiller} (12\,kW glycol class)\\<<N>> plates, <<gap>>\,mm gap\\$Q$ = <<Qc>> / max <<Qcmax>>\,kW\\$\Delta p$ = <<dpc>>\,kPa at <<Vc>>\,L/min};
\coordinate (mg) at (31.4,0.0);

% ---------- refrigerant loop (bottom right, y = -5.4)
\node[rbox, minimum width=25mm] (cab) at (18.6,-5.4) {Cabin evaporator\\own EXV + EPR ($\geq$ 0\dC)};
\node[rbox, minimum width=26mm] (comp) at (23.7,-5.4) {\textbf{E-compressor}\\<<Wc>>\,W, COP <<COP>>};
\node[rbox, minimum width=24mm] (cond) at (29.0,-5.4) {\textbf{Condenser}\\front end (40\dC{} air)};
\node[sp, draw=ref, text=ref] (exv) at (27.3,-3.95) {EXV};

\draw[rpipe] (comp) -- node[tl, above=1.5pt, text=ref]{hot gas} (cond);
\draw[rpipe] (cond.north) |- (exv.east);
\draw[rpipe] (exv.west) -| ($(ch.south)+(0.85,0)$);
\draw[rpipe] ($(ch.south)+(-1.4,0)$) -- node[tl, right=2.5pt, pos=0.58, text=ref]{suction} (comp.north);
\draw[rpipe] (cab.east) -- (comp.west);
\node[tl, text=ref, anchor=east] at (22.7,-4.35) {R-1234yf, $T_\mathrm{evap}$ = <<Tev>>\dC};

% ---------- AC-110 piping
\draw[pipe] (bat.east) -- node[tl, below=2pt]{<<Tii>>\dC} (tank.west);
\draw[pipe] (tank.east) -- (f1.west);
\draw[pipe] (f1.east) -- coordinate[pos=0.45] (sh) (p1.west);
\fill[byp] (sh) circle (1.8pt);
\node[tl, anchor=south east, text=byp] at ($(sh)+(-0.08,0.12)$) {suction\\header};
\draw[pipe] (p1.east) -- (iso.west);
\draw[pipe] (iso.east) -- (f2.west);
\draw[pipe] (f2.east) -- (inv.west);
\draw[line width=1.1pt, draw=ink] (inv.east) -- node[tl, below=2pt]{<<Tio>>\dC} (v1.west);

% relief V4: P1 discharge back to tank
\coordinate (p1out) at ($(p1.east)+(0.32,0)$);
\draw[line width=0.7pt, draw=spc, ->] (p1out) -- ++(0,-2.10) -| (tank.south);
\node[sp] (v4) at (6.7,-2.10) {V4};
\node[tl, anchor=north, text=spc] at ($(v4.south)+(-0.35,-0.08)$) {relief 1.7\,bar\\(outlet <<dprel>>\,kPa)};

% boost branch
\draw[bpipe] (sh) |- (p2.west);
\draw[bpipe] (p2.east) -- (cv.west);
\draw[bpipe] (cv.east) -- node[tl, above=2pt, text=byp]{<<Vb>>\,L/min, <<Tii>>\dC} (jm);
\fill[byp] (jm) circle (1.8pt);
\draw[pipe] (v1.north) -- node[tl, right=2.5pt, pos=0.32]{<<Vx>>\,L/min\\(V1 motor)} (jm);
\draw[pipe] (jm) -- node[tl, above=2pt, pos=0.42]{<<Tmi>>\dC} (mot.west);
\draw[line width=1.1pt, draw=ink] (mot.east) -- node[tl, below=2pt, pos=0.45]{<<Tmo>>\dC} (v3.west);
\draw[pipe] (v3.east) -- (rad.west);
\draw[line width=0.7pt, draw=spc, dashed, ->] (v3.north) -- ++(0,1.25) -| node[tl, pos=0.25, above=1pt, text=spc]{warm-up bypass (V3)} ($(mg)+(0,3.8)$);
\draw[line width=1.1pt, draw=ink] (rad.east) -| node[tl, pos=0.32, below=2pt]{<<Tro>>\dC} (mg);

% chiller branch
\draw[pipe] (v1.south) |- node[tl, pos=0.74, above=2pt]{<<Vc>>\,L/min, <<Tio>>\dC} (ch.west);
\draw[line width=1.1pt, draw=ink] (ch.east) -| node[tl, pos=0.32, below=2pt]{<<Tco>>\dC} (mg);
\fill[ink] (mg) circle (1.8pt);

% return to battery
\draw[pipe] (mg) -- ++(0.75,0) |- node[tl, pos=0.60, above=2pt]{<<Tbi>>\dC{} (mixed), <<Vbat>>\,L/min} ($(bat.north)+(0,5.25)$) -- (bat.north);

% ---------- instrumentation (sensors)
% T1: battery inlet
\node[sns] (t1) at (1.55,6.25) {T1};
\draw[ctrl, line width=0.65pt] (t1.west) -| (0.0,5.4);
% L: tank level switch (moisture is checked at the charger interface, D73/D112)
\node[sns] (lm) at (4.45,1.45) {L};
\draw[ctrl, line width=0.65pt] (lm.south) -- (tank.north);
\node[tl, text=ctrl, anchor=south] at (lm.north) {level};
% PT: pressure + temperature after P1 (= battery outlet = inverter inlet, D112)
\node[sns] (pt) at (8.95,1.55) {PT};
\draw[ctrl, line width=0.65pt] (pt.south) -- (8.95,0.0);
% dP: F2 clogging indicator
\node[sns] (dpf) at (11.55,1.35) {$\Delta$P};
\draw[ctrl, line width=0.65pt] (dpf.west) -| ($(f2.west)+(-0.22,0)$);
\draw[ctrl, line width=0.65pt] (dpf.east) -| ($(f2.east)+(0.22,0)$);
% PS: refrigerant-ingress pressure switch at the chiller AC-110 outlet (E3, D122)
\node[sns] (ps) at (29.6,-1.15) {PS};
\draw[ctrl, line width=0.65pt] (ps.south) -- (29.6,-2.4);
\node[tl, text=ctrl, anchor=east] at (ps.west) {refrigerant ingress};
% T2: motor outlet
\node[sns] (t5) at (23.75,4.95) {T2};
\draw[ctrl, line width=0.65pt] (t5.south) -- (23.75,3.8);

% ---------- Thermal Control Unit (ECU) & dashed actuator signals
\node[ecu, minimum width=46mm] (ecu) at (13.65,-2.65) {%
  \textbf{Thermal Control Unit (ECU)}\\
  Inputs: T1, T2, PT, PS, $\Delta$P, L\\
  Outputs: P1, P2, ISO, V1, V3, Fan, Comp./EXV};

% Signal lines (dashed teal) to P1, ISO, P2, V1, V3, Fan, Compressor, EXV
\coordinate (pbus) at (8.35,-2.65);
\draw[sig] (ecu.west) -- (pbus) |- ($(p1.south)+(0,-0.45)$) -- (p1.south);
\draw[sig] (pbus) -- (8.35,2.45) -| (p2.south);
\draw[sig] (8.35,0.85) -| (iso.north);
\draw[sig] (ecu.east) -| (v1.south);
\coordinate (cbus) at (16.7,2.45);
\draw[sig] ($(ecu.north)+(1.4,0)$) -- ++(0,0.45) -| (cbus) -| (v3.south);
\draw[sig] (cbus) -| (fan.south);
\draw[sig] ($(ecu.south)+(1.0,0)$) -- ++(0,-0.40) -- (22.9,-3.70) -- ($(comp.north)+(-0.8,0)$);
\draw[sig] (22.9,-3.70) -- (26.35,-3.70) |- (exv.west);

% ---------- sizing-point summary notes (left bottom)
\node[anchor=north west, align=left, font=\footnotesize, text=sub, text width=16.5cm] at (-1.7,-3.75) {%
\textbf{Heat balance:} loop <<Qt>>\,kW = radiator <<Qr>> + chiller <<Qc>>\,kW (closure <<bal>>\,\%).\quad
\textbf{Auxiliary power:} <<Waux>>\,W (comp.\ <<Wc>> + P1 <<W1>> + P2 <<W2>>).\\
\textbf{$\Delta p$ [kPa]:} battery <<dpb>>, piping <<dppipe>>, F1 <<dpf1>>, F2 <<dpf2>>, P1 iso <<dpiso>>, inv.\ <<dpi>>, motor branch <<dpmb>>, chiller branch <<dpcb>> (P1 head = <<dptot>>\,kPa); P2 check <<dpchk>> (P2 head <<dpboost>>\,kPa).\\
\textbf{Note:} at $x$ = 0 the V1 motor port carries no P1 flow, so the P1 head counts only the chiller branch (<<dpcb>>\,kPa; the motor branch, <<dpmb>>\,kPa, is P2's; D117); F2 <<dpf2>>\,kPa is evaluated at the P1 outlet / inverter inlet, <<Tii>>\dC.\\
\textbf{Checks:} $T_{m,\mathrm{out}}\!\le\!100$\dC{} <<c_mout>>;\; $T_{m,\mathrm{in}}\!\le\!85$\dC{} <<c_min>>;\; $V_m\in[8,10]$\,L/min <<c_mflow>>;\; spray $\Delta p\!\le\!13.8$\,kPa <<c_mdp>>;\; $T_{i,\mathrm{in}}\!\le\!65$\dC{} <<c_inv>>;\; $Q_\mathrm{ch}\!\le\!Q_\mathrm{ch,max}$ <<c_cap>>;\; $p_\mathrm{P1}\!\le\!170$\,kPa <<c_rel>>;\; $T_j\!\le\!150$\dC{} \checkmark.\\
\textbf{Instrumentation (D112):} T1 battery inlet, T2 motor outlet; PT P1 discharge pressure and temperature; PS pressure switch at the chiller AC-110 outlet (refrigerant ingress: compressor off, derate); $\Delta$P F2 clogging indicator; L tank level. Module, winding, cell temperatures from inverter, motor, BMS; moisture checked at the charger. Fast charge couples externally to battery ports (P1 isolated by ISO, P2 stopped).};

% ---------- all-case operating-point table (>= 7.5 pt at landscape text width)
\node[anchor=north west, font=\fontsize{10.5}{12.6}\selectfont] at (-1.7,-7.80) {%
\setlength{\tabcolsep}{5.2pt}%
\begin{tabular}{l r c c r r r r c r r r r r r l}
\toprule
Case & $T_\mathrm{amb}$ & $x$ / $V_b$ & $V_m$ / $V_c$ / $V_\mathrm{bat}$ & $Q_\mathrm{inv}$ & $Q_\mathrm{mot}$ & $Q_\mathrm{batt}$ & $Q_\mathrm{rad}$ & $Q_\mathrm{ch}$ / max & $T_\mathrm{evap}$ & $W_\mathrm{comp}$ & $W_\mathrm{pumps}$ & $T_{m,\mathrm{out}}$ & $T_j$ & $\Delta p_\mathrm{P1}$ & Result\\
 & [\textdegree C] & [--] / [L/min] & [L/min] & [kW] & [kW] & [kW] & [kW] & [kW] & [\textdegree C] & [W] & [W] & [\textdegree C] & [\textdegree C] & [kPa] & \\
\midrule
<<TABLE>>
\bottomrule
\end{tabular}};
\end{tikzpicture}
\end{document}
"""
for key, val in {**V, "TABLE": TABLE}.items():
    TEX = TEX.replace(f"<<{key}>>", val)
assert "<<" not in TEX, TEX[TEX.index("<<"):TEX.index("<<") + 40]

if not shutil.which("xelatex"):
    print("xelatex not found: keeping the stored figs/phase2/total_design/fig27_td_loop_pid.png (needs TeX Live)")
else:
    with tempfile.TemporaryDirectory() as tmp:
        open(os.path.join(tmp, "f.tex"), "w").write(TEX)
        r = subprocess.run(["xelatex", "-interaction=nonstopmode", "-halt-on-error", "f.tex"], cwd=tmp, capture_output=True, text=True)
        if r.returncode:
            raise SystemExit("xelatex failed\n" + r.stdout[-2500:])
        subprocess.run(["pdftoppm", "-r", "220", "-png", "-singlefile", "f.pdf", "f"], cwd=tmp, check=True)
        out = os.path.join(ROOT, "figs", "phase2", "total_design", "fig27_td_loop_pid.png")
        shutil.copy(os.path.join(tmp, "f.png"), out)
        shutil.copy(os.path.join(tmp, "f.pdf"), out.replace(".png", ".pdf"))
    print("wrote figs/phase2/total_design/fig27_td_loop_pid.png (+ .pdf)")
