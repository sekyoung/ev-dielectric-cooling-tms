"""Post-processing of the reproduction runs (report §3.4; plan in report/phase1/inverter/appendix_cfd_notes.typ, 2026-11-19).

Per paper: (1) the paper's value, (2) the paper's structure in our CFD set-up, (3) our gyroid F-2 in the same envelope.
Corrected gyroid = (3) x (1)/(2), separately for the thermal resistance and the pressure drop; raw (3) is reported too.

Reference values (1), digitised 2026-11-19 from 300 dpi crops (report/phase1/inverter/figs/crosscheck/):
  Osman 2024 JEP Fig. 18, case D_h 1 mm a/b 3, WEG 65 C, unit-cell flows 6.17 / 9.25 / 13.8 cm3/s:
    measured R''_b-f 13.55 / 11.60 / 10.33 mm2K/W (+-0.1 reading, 5.3-6.5 % test uncertainty);
    Osman's CFD with k_Cu 383.5 (our value) 12.45 / 10.68 / 9.42;
    measured pumping power 0.0089 / 0.0286 / 0.0921 W -> dp = P/V 1.45 / 3.09 / 6.68 kPa.
    (Phase 1, calc/phase1/inverter_deprecated/osman_unitcell_check.py, used 13.1 / 11.2 / 10.3: mostly the k_Cu 350 CFD points, not the test.)
    Thesis Fig. 78a (inlet tap upstream of the 2.38 mm jet hole to the slot exit 'P port'): 1.81 / 3.56 / 7.20 kPa.
  Moreno 2022 TPEL Fig. 16, fluid B (AC-100) 70 C, total flows 1 / 2 / 4.1 L/min (12 devices):
    measured R''_th,c-f 31.9 / 25.3 / 20.2 mm2K/W; Moreno's model 27.7 / 22.3 / 18.3;
    measured system pumping power 0.0022 / 0.0113 / 0.0911 W (includes the manifolds: not used for the dp ratio).
  Moreno unit-cell CFD (Sec. III-A, fluid A 70 C, 1.75 mm slot at 0.325 m/s): HTC ~17,300 W/m2K, pumping power
    ~1.17e-4 W for one channel pitch with half the slot -> dp = 1.17e-4 / (0.325 x 0.875 mm x 0.625 mm) = 658 Pa.
Data reduction (2)/(3): R'' = (T_heater,avg - T_in) / q'' (heater patch = device/heater area); unit cell
  HTC = q'' / (T_fin-base,avg - T_in); dp = p_inlet,avg - p_outlet,avg (static). Osman (2) also reports the total-pressure
  drop from the jet plane (static + 0.5 rho v_j^2: the jet's dynamic pressure is dissipated in the cell). The measured dp
  starts upstream of the jet hole, so it also contains the hole entry loss K 0.5 rho v_j^2 (K = 0.5, sharp entry), which
  our domain (inlet = jet-hole exit) does not: (1) heat-sink only = measured - K 0.5 rho v_j^2, compared with (2) total.
Energy balance: Q_out = c_p (sum(phi T)_out - sum(phi)_out T_in) vs Q_in = q'' A_heater (A from areaIntegrate / areaAverage).
Writes results/phase1/inverter/cfd_repro.json. Run: .venv/bin/python calc/phase1/inverter/cfd_repro_post.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os

ROOT = projpaths.ROOT
import sys as _sys; _sys.path.insert(0, os.path.join(projpaths.ROOT, "calc")); from cfdpaths import cfd_case  # noqa: E402,E702  (cfd/<topic>/<case>, 11-25)
import cfdpaths; cfdpaths.need_solver_output("results/phase1/inverter/cfd_repro.json", "inverter")   # public release: no solver output, keep the stored result  # noqa: E402,E702
CFD = os.path.join(ROOT, "cfd")

REF = {
    "osman": dict(flows=[6.17, 9.25, 13.8], unit="cm3/s unit cell", R_meas=[13.55, 11.60, 10.33],
                  R_cfd_paper=[12.45, 10.68, 9.42], dp_meas_kPa=[1.45, 3.09, 6.68], dp_fig78_kPa=[1.81, 3.56, 7.20]),
    "moreno": dict(flows=[1.0, 2.0, 4.1], unit="L/min total (12 devices)", R_meas=[31.9, 25.3, 20.2],
                   R_model_paper=[27.7, 22.3, 18.3], P_sys_W=[0.0022, 0.0113, 0.0911],
                   unitcell=dict(flow=4.1, HTC=17300.0, dp_Pa=1.17e-4 / (0.325 * 0.875e-3 * 0.625e-3))),
}


def last(case, fo, col=1):
    """Mean of a surfaceFieldValue output over the second half of the run (column col), and the last time; None if
    absent. 11-19: was the last sample only; the solutions oscillate about a steady mean (e.g. Osman SST inlet p +-7 %,
    heater T +-0.1 K), so the mean of the second half is used. Restart files (surfaceFieldValue_0.dat) are merged."""
    ds = [os.path.join(cfd_case(case), "postProcessing", r, fo) for r in ("fluid", "solid")]
    ds = [d for d in ds if os.path.isdir(d)]
    if not ds:
        return None
    rows = {}
    for t in os.listdir(ds[0]):
        for f in os.listdir(os.path.join(ds[0], t)):
            if f.startswith("surfaceFieldValue") and f.endswith(".dat"):
                for l in open(os.path.join(ds[0], t, f)):
                    if l.strip() and not l.startswith("#"):
                        v = l.split()
                        rows[float(v[0])] = float(v[col])
    if not rows:
        return None
    t_end = max(rows)
    vals = [v for t, v in rows.items() if t >= t_end / 2]
    return sum(vals) / len(vals), t_end


def reduce(case):
    meta_p = os.path.join(cfd_case(case), "case_meta.json")
    if not os.path.exists(meta_p) or last(case, "outletPhi") is None:
        return None
    m = json.load(open(meta_p))
    cp = m["cp"] if "cp" in m else m["fluid"]["cp"]
    T_in, q = m["T_in"], m["q"]
    phi, it = last(case, "outletPhi")
    phiT = last(case, "outletFlux")[0]
    hT_key = "heaterT" if last(case, "heaterT") else "heatedT"
    hA_key = "heaterA" if last(case, "heaterA") else "heatedA"
    T_h = last(case, hT_key)[0]
    A_h = last(case, hA_key)[0] / T_h
    p_in, p_out = last(case, "inletP")[0], last(case, "outletP")[0]
    Q_in = q * A_h
    Q_out = cp * (phiT - phi * T_in)
    out = dict(case=case, iterations=it, T_heater=T_h, A_heater_mm2=A_h * 1e6, Q_in=Q_in, Q_out=Q_out,
               energy_balance=Q_out / Q_in - 1, R_mm2KW=(T_h - T_in) / q * 1e6, dp_kPa=(p_in - p_out) / 1e3)
    if last(case, "finBaseT"):
        out["HTC"] = q / (last(case, "finBaseT")[0] - T_in)
    if m.get("paper", "").startswith("Osman"):
        rho, v = m["rho"], m["V_jet"]
        out["dp_total_kPa"] = out["dp_kPa"] + 0.5 * rho * v ** 2 / 1e3
        out["jet_hole_entry_loss_kPa"] = 0.5 * 0.5 * rho * v ** 2 / 1e3
    return out


CASES = {
    "osman": {"2": {6.17: "osman_q617_sst", 9.25: "osman_q925_sst", 13.8: "osman_q1380_sst"},
              "2_laminar": {9.25: "osman_q925_lam"},
              "2_fine": {6.17: "osman_q617_sst_dx067", 9.25: "osman_q925_sst_dx067", 13.8: "osman_q1380_sst_dx067"},
              "2_keps_fine": {6.17: "osman_q617_keps_dx067", 9.25: "osman_q925_keps_dx067", 13.8: "osman_q1380_keps_dx067"},            # 11-20 trial T26
              "3_fine": {6.17: "G_osman_q6.17_c28", 9.25: "G_osman_q9.25_c28", 13.8: "G_osman_q13.8_c28"},
              "3_keps_fine": {6.17: "G_osmank_q6.17_c28", 9.25: "G_osmank_q9.25_c28", 13.8: "G_osmank_q13.8_c28"},
              "3": {6.17: "G_osman_q6.17", 9.25: "G_osman_q9.25", 13.8: "G_osman_q13.8"}},
    "moreno": {"2": {1.0: "moreno_q1_device", 2.0: "moreno_q2_device", 4.1: "moreno_q4.1_device"},
               "2_ch1": {2.0: "moreno_q2_ch1", 4.1: "moreno_q4.1_ch1", 21.7: "moreno_q21.7_ch1"},
               "2_unitcell": {4.1: "moreno_q4.1_unitcell"},
               "3": {1.0: "G_moreno_q1", 2.0: "G_moreno_q2", 4.1: "G_moreno_q4.1"}},
}

res = {"reference": REF, "runs": {}, "comparison": {}}
for paper, groups in CASES.items():
    res["runs"][paper] = {g: {str(f): reduce(c) for f, c in d.items()} for g, d in groups.items()}
    rows = []
    ref = REF[paper]
    for i, f in enumerate(ref["flows"]):
        r2, r3 = res["runs"][paper]["2"].get(str(f)), res["runs"][paper]["3"].get(str(f))
        row = dict(flow=f, R_paper=ref["R_meas"][i], R_2=r2 and r2["R_mm2KW"], R_3=r3 and r3["R_mm2KW"])
        if r2 and r3:
            row["R_3_corrected"] = r3["R_mm2KW"] * ref["R_meas"][i] / r2["R_mm2KW"]
        if paper == "osman":
            row.update(dp_paper=ref["dp_meas_kPa"][i], dp_2=r2 and r2["dp_kPa"], dp_3=r3 and r3["dp_kPa"])
            if r2 and r3:
                # the measured dp includes the jet-hole entry loss (our domain starts after the hole): remove it first
                dp1_hs = ref["dp_meas_kPa"][i] - r2["jet_hole_entry_loss_kPa"]
                row.update(dp_paper_heat_sink_only=dp1_hs, dp_3_corrected=r3["dp_kPa"] * dp1_hs / r2["dp_total_kPa"])
        else:
            uc = res["runs"]["moreno"]["2_unitcell"].get("4.1")
            row.update(dp_2=r2 and r2["dp_kPa"], dp_3=r3 and r3["dp_kPa"])
            if uc and r3:
                row["dp_ratio_unitcell"] = ref["unitcell"]["dp_Pa"] / 1e3 / uc["dp_kPa"]
                row["dp_3_corrected"] = r3["dp_kPa"] * row["dp_ratio_unitcell"]
        rows.append(row)
    res["comparison"][paper] = rows

# Moreno 1 mm channel (particle rule) comparison against F-2 gyroid at 4.1 L/min (equal flow, equal pumping power, equal dp)
ch1_runs = res["runs"]["moreno"].get("2_ch1", {})
g_runs = res["runs"]["moreno"].get("3", {})
if all(ch1_runs.get(k) for k in ("2.0", "4.1", "21.7")) and g_runs.get("4.1"):
    import math
    ch_q = [2.0, 4.1, 21.7]
    ch_R = [ch1_runs[str(q)]["R_mm2KW"] for q in ch_q]
    ch_dp = [ch1_runs[str(q)]["dp_kPa"] for q in ch_q]
    ch_P = [q * dp for q, dp in zip(ch_q, ch_dp)]
    g4 = g_runs["4.1"]
    g_R4, g_dp4, g_P4 = g4["R_mm2KW"], g4["dp_kPa"], 4.1 * g4["dp_kPa"]

    def _log_interp(x, xs, ys):
        for i in range(len(xs) - 1):
            if xs[i] <= x <= xs[i + 1]:
                t = (math.log(x) - math.log(xs[i])) / (math.log(xs[i + 1]) - math.log(xs[i]))
                return math.exp(math.log(ys[i]) + t * (math.log(ys[i + 1]) - math.log(ys[i])))
        raise ValueError(f"{x} outside {xs}")

    R_ch1_eqP = _log_interp(g_P4, ch_P, ch_R)
    R_ch1_eqdp = _log_interp(g_dp4, ch_dp, ch_R)
    res["comparison"]["moreno_ch1_vs_gyroid_4p1"] = dict(
        gyroid_R=g_R4, gyroid_dp_kPa=g_dp4,
        ch1_R_equal_flow=ch1_runs["4.1"]["R_mm2KW"],
        gyroid_vs_ch1_equal_flow=g_R4 / ch1_runs["4.1"]["R_mm2KW"] - 1.0,
        ch1_R_equal_power=R_ch1_eqP,
        gyroid_vs_ch1_equal_power=g_R4 / R_ch1_eqP - 1.0,
        ch1_R_equal_dp=R_ch1_eqdp,
        ch1_vs_gyroid_equal_dp=R_ch1_eqdp / g_R4 - 1.0,
    )

json.dump(res, open(os.path.join(ROOT, "results", "phase1", "inverter", "cfd_repro.json"), "w"), indent=1)
for paper, rows in res["comparison"].items():
    print(paper)
    if isinstance(rows, dict):
        print("  " + ", ".join(f"{k} {v:.3g}" if isinstance(v, float) else f"{k} {v}" for k, v in rows.items() if v is not None))
        continue
    for r in rows:
        print("  " + ", ".join(f"{k} {v:.3g}" if isinstance(v, float) else f"{k} {v}" for k, v in r.items() if v is not None))
for paper, groups in res["runs"].items():
    for g, d in groups.items():
        for f, r in d.items():
            if r:
                print(f"{paper} {g} {f}: it {r['iterations']:.0f}, R'' {r['R_mm2KW']:.2f}, dp {r['dp_kPa']:.3f} kPa, "
                      f"energy {100 * r['energy_balance']:+.2f} %" + (f", HTC {r['HTC']:.0f}" if "HTC" in r else ""))
