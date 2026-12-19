"""Inverter cooling vs production hardware: area-specific junction-to-fluid resistance and pumping power (user, 11-26).

Metric (same definition as NREL, Moreno 2022 JEP Eq. 1 and Moreno 2025 Eq. 1):
    R''_j-f = A_die * (T_j,max - T_f,in) / Q_die              [mm2 K/W]
    PP      = dp * V_dot (inlet to outlet, hydraulic)         [W]
Ours: 3 modules x 6 SiC dies (5 x 5 mm, 113 W), AC-110 at 65 C, module CFD (results/phase1/inverter/cfd_module.json, c24 = fine mesh).
  R_max_mm2KW there is Cu-max to inlet; + die 0.18 mm SiC / 300 W/mK + Ag sinter 50 um / 247 W/mK = 3.63 K at 113 W
  (calc/phase1/inverter_deprecated/stack.py, inverter_report.typ) -> + 3.63 * 25 / 113 = 0.80 mm2K/W.
  PP per inverter = 3 x module PP (modules fed in parallel); design points (jetc and A + E) add the 3.8 kPa manifold
  budget = DOE 13.8 kPa - 10 kPa heat-sink share (Phase 1, calc/phase1/inverter_deprecated/e3_e4_slots.py): a ceiling, not a computed loss.
Production / reference points (all WEG 50/50 unless noted; values READ FROM FIGURES are marked 'fig', about +/-2 mm2K/W):
  Moreno 2022 JEP Fig. 3 (NREL, per IGBT, WEG 65 C, 10 L/min): 2012 Nissan LEAF ~124 (package ~103), 2014 Honda Accord
    ~69 (~48), 2015 BMW i3 ~49 (~30) [fig]; pumping power 0.9 / 1.0 / 1.6 W (text, Sec. 2.3-2.4 and Fig. 6).
  Moreno 2025 IEEE-EPS Fig. 6 + text: Cree WAB400M12BM3 SiC module on Wieland MicroCool CP3009 cold plate with grease,
    WEG 10 L/min 65 C. Text: NREL AC-110 design at 6 L/min (17.4 mm2K/W) is 20 % lower in R'' and 80 % lower in PP than
    Cree, 65 % / 80 % lower than BMW i3 -> Cree 17.4/0.80 = 21.8 mm2K/W; i3 17.4/0.35 = 49.7 (agrees with JEP ~49).
    PP of the 6 L/min point ~0.3 W [fig] -> Cree ~1.5 W (consistent with the star at ~1.5 W in Fig. 6).
  NREL AC-110 ceramic-free jet-on-fin prototype (Moreno 2025 Fig. 6, 70 C, 12 devices 5 x 5 mm; research, not production):
    experiments 1-4 L/min [fig].
  Infineon HybridPACK Drive FS03MR12A6MA1B (datasheet v1.00, 2021-03-23, refs/datasheets/): R_thJF 0.100 typ (0.108
    max, EoL) K/W per switch, WEG 10 L/min 60 C; dp 64 mbar at 10 L/min -> PP 1.07 W per module (one module = inverter).
    8 SiC chips per switch (trade press); chip area NOT published -> R'' not computed (request.md B11).
Writes results/phase1/inverter/benchmark_inverter.json.  Run: .venv/bin/python calc/phase1/inverter/benchmark_inverter.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os

ROOT = projpaths.ROOT
RUNS = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter", "cfd_module.json")))["runs"]
A_DIE, Q_DIE, DT_STACK = 25.0, 113.0, 3.63          # mm2, W, K (die + sinter, 1-D)
N_MOD = 3
DP_MANIFOLD = 3.8                                    # kPa reserve, inverter_report.typ
LPM = 1.0 / 60000.0                                  # L/min -> m3/s


def ours(feed, mesh="_c24"):
    pts = []
    for q in (1.67, 3.33, 6.67):
        r = RUNS[f"mod_{feed}_q{q}{mesh}"]
        pts.append(dict(flow_inv_lpm=round(N_MOD * q, 2), dp_core_kPa=r["dp_kPa"],
                        R_jf=r["R_max_mm2KW"] + DT_STACK * A_DIE / Q_DIE,
                        PP_inv_W=N_MOD * r["P_hyd_W"]))
    return pts


jetc, pins = ours("jetc"), ours("pins")


def design_point(sweep):
    """10 L/min point: CFD core dp + 3.8 kPa manifold budget (DOE 13.8 kPa - 10 kPa heat-sink share, calc/phase1/inverter_deprecated/e3_e4_slots.py)."""
    d = sweep[1]
    dp = d["dp_core_kPa"] + DP_MANIFOLD
    return dict(flow_inv_lpm=10.0, dp_core_kPa=d["dp_core_kPa"], dp_kPa=dp, R_jf=d["R_jf"],
                PP_core_W=d["PP_inv_W"], PP_inv_W=dp * 1e3 * 10.0 * LPM)


design, design_pins = design_point(jetc), design_point(pins)

ext = [  # name, coolant, T_in, flow per HX [L/min], R'' [mm2K/W], package share, PP [W], source, evidence, kind
    dict(name="2012 Nissan LEAF", coolant="WEG 50/50", T_in=65, flow=10, R_jf=124, R_pkg=103, PP=0.9,
         src="Moreno 2022 JEP Fig. 3, 6", evid="NREL test + validated CFD; R read from fig.", kind="production"),
    dict(name="2014 Honda Accord HEV", coolant="WEG 50/50", T_in=65, flow=10, R_jf=69, R_pkg=48, PP=1.0,
         src="Moreno 2022 JEP Fig. 3, 6", evid="NREL test + validated CFD; R read from fig.", kind="production"),
    dict(name="2015 BMW i3", coolant="WEG 50/50", T_in=65, flow=10, R_jf=49.7, R_pkg=30, PP=1.6,
         src="Moreno 2022 JEP Fig. 3; Moreno 2025 text", evid="NREL test + validated CFD", kind="production"),
    dict(name="Cree 400 A SiC + Wieland CP3009", coolant="WEG 50/50", T_in=65, flow=10, R_jf=17.4 / 0.80, R_pkg=None,
         PP=0.3 / 0.20, src="Moreno 2025 text + Fig. 6", evid="NREL; back-calculated from stated % reductions",
         kind="production"),
    dict(name="Infineon HPD SiC FS03MR12A6MA1B", coolant="WEG 50/50", T_in=60, flow=10, R_jf=None, R_pkg=None,
         PP=6.4e3 * 10 * LPM, Rth_switch=0.100, src="Infineon datasheet v1.00", evid="datasheet (typ.)",
         kind="production"),
]
proto = [dict(flow=f, R_jf=r, PP=p) for f, r, p in ((1, 24.4, 0.004), (2, 22.3, 0.02), (4, 20.5, 0.12))]

out = dict(definition="R''_j-f = A_die (T_j,max - T_in)/Q_die; PP = dp * V_dot per inverter heat exchanger",
           ours=dict(jetc_c24=jetc, pins_c24=pins, design_point_jetc=design, design_point_pins=design_pins),
           production=ext, nrel_ac110_prototype=dict(points=proto, model_6lpm=dict(R_jf=17.4, PP=0.3),
                                                     src="Moreno 2025 Fig. 6 (read from fig.)", T_in=70))
for e in ext:
    if e["R_jf"]:
        e["jetc_vs_this_R"] = design["R_jf"] / e["R_jf"]
        e["jetc_vs_this_PP"] = design["PP_inv_W"] / e["PP"]
json.dump(out, open(os.path.join(ROOT, "results", "phase1", "inverter", "benchmark_inverter.json"), "w"), indent=1)

for n, x in (("jetc", design), ("A + E", design_pins)):
    print(f"{n} design point: R''_j-f {x['R_jf']:.1f} mm2K/W, dp {x['dp_core_kPa']:.2f} + {DP_MANIFOLD} = {x['dp_kPa']:.2f} kPa,"
          f" PP {x['PP_core_W']:.2f} (core) / {x['PP_inv_W']:.2f} W")
for p in jetc + pins:
    print(f"  {p}")
for e in ext:
    r = f"{e['R_jf']:.1f}" if e["R_jf"] else "n/a"
    rat = f"R x{e['jetc_vs_this_R']:.2f}, PP x{e['jetc_vs_this_PP']:.2f}" if e["R_jf"] else ""
    print(f"{e['name']:34s} R'' {r:>6s}  PP {e['PP']:.2f} W  {rat}")
