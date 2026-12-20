"""Post-processing of the Sung & Mudawar 2008 reproduction (tools/phase1/inverter/cfd_case_sung.py -> cfd/sung_q*_re*, structure (2);
tools/phase1/inverter/cfd_case_F.py G_sung0 / G_sung20 -> cfd/G_sung*_q*, gyroid (3)) -> results/phase1/inverter/cfd_sung.json (appendix_cfd_notes.typ T21).

Thermocouple temperature (paper Fig. 4: 5.08 mm above the heated bottom of the 7.62 mm Cu base), both cases the same
way: T_th = T_heater - q_bottom x H_th / k_Cu (1-D conduction; q_bottom = q''_eff x 200/183). Reported: T_th - T_in
(paper Fig. 9) and R''_th = (T_th - T_in)/q''_eff [mm2K/W]. Means over the second half of each run.
Measured (Fig. 9): q''_eff 50 W/cm2, T_in 0 C: 40 / 20.5 / 16 K at Re_jet 900 / 2320 / 3610;
q''_eff 91 W/cm2, T_in -20 C: 77 / 42 / 33 K at Re_jet 890 / 1980 / 3050.
Pressure drop: (2) jet-plate top (inlet) to channel end (outlet); (3) inlet to outlet of the parallel-flow lattice.
cfd/sungf_* = jets cases on the wall-refined mesh (T23), *_keps with standard k-epsilon (T24); G_sung*k = gyroid with
k-epsilon (T25). Each gyroid is compared with the jets case of the same turbulence treatment family.
Usage: .venv/bin/python calc/phase1/inverter/cfd_sung_post.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import contextlib
import glob
import importlib.util
import io
import json
import os

ROOT = projpaths.ROOT
import sys as _sys; _sys.path.insert(0, os.path.join(projpaths.ROOT, "calc")); from cfdpaths import cfd_case  # noqa: E402,E702  (cfd/<topic>/<case>, 11-25)
import cfdpaths; cfdpaths.need_solver_output("results/phase1/inverter/cfd_sung.json", "inverter")   # public release: no solver output, keep the stored result  # noqa: E402,E702
spec = importlib.util.spec_from_file_location("repro", os.path.join(ROOT, "calc", "phase1", "inverter", "cfd_repro_post.py"))
repro = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(repro)
MEAS = {(50, 900): 40.0, (50, 2320): 20.5, (50, 3610): 16.0, (91, 890): 77.0, (91, 1980): 42.0, (91, 3050): 33.0}
H_TH, K_CU = 5.08e-3, 390.0


def one(case):
    m = json.load(open(os.path.join(cfd_case(case), "case_meta.json")))
    hT = "heaterT" if repro.last(case, "heaterT") else "heatedT"
    T_h = repro.last(case, hT)
    if T_h is None:
        return None
    T_h, it = T_h
    if "q_bottom" in m:                                   # structure (2)
        q_bot, qeff, re, T_in = m["q_bottom"], m["q_eff"], m["Re_jet"], m["T_in"]
    else:                                                 # gyroid (3): flow argument = Re_jet
        q_bot, T_in = m["q"], m["T_in"]
        qeff = q_bot * 183 / 200
        re = float(case.split("_q")[-1])
    dp = repro.last(case, "inletP")[0] - repro.last(case, "outletP")[0]
    T_th = T_h - q_bot * H_TH / K_CU
    key = (round(qeff / 1e4), round(re))
    kind = "gyroid" if case.startswith("G_") else "jets_d1mm" if case.startswith("sungd1") else "jets"
    r = dict(case=case, kind=kind, q_eff_Wcm2=qeff / 1e4, Re_jet=re,
             iterations=it, T_heater_C=T_h - 273.15, dT_th=T_th - T_in, R_th_mm2KW=(T_th - T_in) / qeff * 1e6, dp_kPa=dp / 1e3)
    if key in MEAS and kind == "jets":                   # 1 mm jets (T27) are a different design: no measurement
        r.update(dT_meas=MEAS[key], dT_vs_meas=(T_th - T_in) / MEAS[key] - 1)
    return r


res = {"measured_dT": {f"{q}_{re}": v for (q, re), v in MEAS.items()}, "runs": {}}
for d in sorted(glob.glob(os.path.join(cfd_case("sung_q*"))) + glob.glob(os.path.join(cfd_case("sungf_q*"))) + glob.glob(os.path.join(cfd_case("sungd1*_q*"))) + glob.glob(os.path.join(cfd_case("G_sung*_q*")))):
    r = one(os.path.basename(d))
    if r:
        res["runs"][r["case"]] = r
for c, r in res["runs"].items():                         # gyroid vs jets at the same q and Re
    if r["kind"] == "gyroid":
        q = round(r["q_eff_Wcm2"])
        tag = f"q{q}_re{round(r['Re_jet'])}"
        if c.split("_q")[0].endswith("k"):                # k-epsilon gyroid (T25) vs k-epsilon jets (T24): same model
            p = res["runs"].get(f"sungf_{tag}_keps")
        else:                                             # laminar gyroid vs SST jets, refined jets mesh (T23) first
            p = res["runs"].get(f"sungf_{tag}") or res["runs"].get(f"sung_{tag}")
        if p:
            r.update(dT_vs_jets=r["dT_th"] / p["dT_th"] - 1, dp_vs_jets=r["dp_kPa"] / p["dp_kPa"] - 1,
                     dT_corrected=r["dT_th"] * p.get("dT_meas", float("nan")) / p["dT_th"])
import math                                               # equal pumping power: P ~ dp x Re_jet (same flow per width
for q, g, j in ((50, "G_sung0k_q", "sungf_q50_re"), (91, "G_sung20k_q", "sungf_q91_re")):   # in (2) and (3) at one Re)
    G = sorted((r["Re_jet"] * r["dp_kPa"], r["dT_th"]) for c, r in res["runs"].items() if c.startswith(g))
    for c, r in res["runs"].items():
        if (c.startswith(j) or (c.startswith("sungd1") and c.split("_", 1)[1].startswith(j.split("_", 1)[1]))) and c.endswith(("_keps", "_lam")) and len(G) >= 2:
            P = r["Re_jet"] * r["dp_kPa"]
            i = 0 if P < G[1][0] else len(G) - 2 if P >= G[-2][0] else max(k for k in range(len(G) - 1) if G[k][0] <= P)
            (p0, t0), (p1, t1) = G[i], G[i + 1]           # log-log interpolation (extrapolation at the ends)
            tg = math.exp(math.log(t0) + (math.log(P) - math.log(p0)) / (math.log(p1) - math.log(p0)) * (math.log(t1) - math.log(t0)))
            r.update(gyroid_dT_equal_P=tg, gyroid_vs_jets_equal_P=tg / r["dT_th"] - 1)
            print(f"equal pumping power at {c}: gyroid {tg:.1f} K vs jets {r['dT_th']:.1f} K ({100 * (tg / r['dT_th'] - 1):+.0f} %)")
for c, r in res["runs"].items():                         # 1 mm jets (T27) vs the gyroid and the 0.39 mm jets, same flow
    if r["kind"] == "jets_d1mm":
        tag = f"q{round(r['q_eff_Wcm2'])}_re{round(r['Re_jet'])}"
        for nm, o in (("gyroid", res["runs"].get(f"G_sung{'0' if round(r['q_eff_Wcm2']) == 50 else '20'}k_q{round(r['Re_jet'])}")),
                      ("jets039", res["runs"].get(f"sungf_{tag}_keps"))):
            if o:
                r.update({f"dT_vs_{nm}": r["dT_th"] / o["dT_th"] - 1, f"dp_vs_{nm}": r["dp_kPa"] / o["dp_kPa"] - 1})
                print(f"{c} vs {nm}: dT {100 * r[f'dT_vs_{nm}']:+.0f} %, dp {100 * r[f'dp_vs_{nm}']:+.0f} %")
json.dump(res, open(os.path.join(ROOT, "results", "phase1", "inverter", "cfd_sung.json"), "w"), indent=1)
for c, r in res["runs"].items():
    print(f"{c}: dT_th {r['dT_th']:.1f} K" + (f" (meas {r['dT_meas']}, {100 * r['dT_vs_meas']:+.1f} %)" if r["kind"] == "jets" and "dT_meas" in r else "")
          + (f" vs jets {100 * r['dT_vs_jets']:+.1f} %, corrected {r['dT_corrected']:.1f} K" if "dT_vs_jets" in r else "")
          + f", dp {r['dp_kPa']:.2f} kPa" + (f" ({100 * r['dp_vs_jets']:+.0f} % vs jets)" if "dp_vs_jets" in r else "")
          + f", it {r['iterations']:.0f}")
