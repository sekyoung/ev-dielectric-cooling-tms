"""Single-failure checks of the integrated loop on the component models (brief Phase 2 item 4 / reliability criterion; user 12-02).

For each failure the loop is re-optimised (loop_model.best, same constraints) and, if it no longer closes at the 30 C battery
inlet, the lowest battery inlet it can hold is searched (30 ... 52 C in 0.5 K steps, as model_conservatism).  Cases: 55 kW and
100 kW at 25 / 40 C.  Failures (one at a time):
  chiller   compressor / chiller lost: capacity 0
  fan       radiator fan lost at low vehicle speed: radiator UA x 0.3 (ASSUMED natural + low ram-air convection)
  boost     motor-branch boost pump P2 lost (no V_b; the motor needs >= 8 L/min from the split alone)
  v1_x0     split valve V1 stuck at x = 0 (all inverter flow to the chiller; motor only on the boost pump)
Cell core (D106): p150_duration_model.cell_core (pack mean, outlet-end cell, weakest gap) stored for every case, and per
failure the largest drive power that keeps the weakest-gap core <= 52 C (sustain).
Not computed (stated in the notes): main pump P1 lost (inverter without flow: drive must stop), leaks, filter clogging.
Run: .venv/bin/python calc/phase2/total_design/reliability_model.py -> results/phase2/total_design/reliability_model.json
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import contextlib
import os

import component_models as CM
import loop_model as L
import phase2_loop as P2

ROOT = projpaths.ROOT
CORE_MAX = 52.0                                # cell core continuous limit (USABC operating, as the safe-use check)


def held(case, Ta, name=None, kw={}):
    """Lowest battery inlet (30 ... 52 C, 0.5 K steps) at which the loop (failed state `name`, None = intact) closes."""
    for i in range(45):
        t = 30.0 + 0.5 * i
        r = at_inlet(name, case, Ta, t, kw)
        if r is not None:
            return t, r
    return None, None


@contextlib.contextmanager
def failure(name):
    """Patch the loop's modules for one failure, restore afterwards; yields the extra keyword arguments of L.best."""
    keep = (L.chiller, CM.radiator_ua)
    try:
        if name == "chiller":
            orig = L.chiller

            def no_chiller(T_in, v_b, Q_req, T_amb):
                r = dict(orig(T_in, v_b, Q_req, T_amb))
                r["Q_max"], r["ok"] = 0.0, Q_req <= 0
                return r
            L.chiller = no_chiller
        elif name == "fan":
            ua = CM.radiator_ua
            CM.radiator_ua = lambda v: 0.3 * ua(v)
        yield dict(boost=False) if name == "boost" else {}
    finally:
        L.chiller, CM.radiator_ua = keep


def at_inlet(name, case, Ta, t, kw):
    """Best feasible loop row of one failed state at battery inlet t, or None."""
    if name == "v1_x0":
        feas = [r for r in (L.loop(case, 0.0, Ta, vb=vb / 2, t_bin=t,
                                   H=L.heat_loads(case, t, 10.0, vbat=10.0 + vb / 2)) for vb in range(16, 21)) if r["feasible"]]
        return min(feas, key=lambda r: r["W_aux"]) if feas else None
    b = L.best(case, Ta, t_bin=t, **kw)[0]
    return None if b is None or b.get("relaxed") else b


def sustain(name, Ta, kw):
    """Largest continuous drive power (bisection to 0.5 kW, 5 ... 100 kW) at which the failed loop holds the weakest-gap cell
    core <= 52 C: the battery inlet is put where that core is 52 C (a warmer inlet only eases the cooling) and the loop must
    close there.  The oil rise depends on the boost flow the loop picks, so four battery flows 10-20 L/min are tried.
    ASSUMED vehicle speed while derated: 90 km/h up to 55 kW, linear to 120 km/h at 100 kW (the two loop cases)."""
    import p150_duration_model as PD                          # local: it evaluates heat loads at import (safe-use rule)
    def row(P):
        L.CASES["derate"] = dict(P=P, v_kmh=90 + 30 * min(max((P - 55e3) / 45e3, 0.0), 1.0), P_bat=P)
        for v in (10.0, 14.0, 18.0, 20.0):
            t = 45.0
            for _ in range(5):                      # battery heat (Arrhenius) depends on the inlet being solved for
                Qb = L.heat_loads("derate", t, 10.0, vbat=v)["Q_batt"]
                t = CORE_MAX - Qb / PD.UA_C - PD.core_ofs(Qb) - Qb / P2.C(t, v)[0] / PD.f_wc(v)
            r = at_inlet(name, "derate", Ta, t, kw) if t >= 30.0 else None
            if r is not None and PD.cell_core(r, t)["T_core_wg"] <= CORE_MAX + 0.05:
                return dict(P=P, t_bin=t, **{k: r[k] for k in ("Tj_inv", "T_mot_out", "W_aux")}, **PD.cell_core(r, t))
        return None
    try:
        best = row(100e3)
        if best is None:
            best, hi = row(5e3), 100e3
            while best is not None and hi - best["P"] > 500:
                mid = 0.5 * (best["P"] + hi)
                r = row(mid)
                best, hi = (r, hi) if r else (best, mid)
        return best
    finally:
        L.CASES.pop("derate", None)


def run_failure(name):
    import p150_duration_model as PD
    out = {}
    with failure(name) as kw:
        for case in ("cont", "peak"):
            for Ta in (25.0, 40.0):
                t, b = held(case, Ta, name=name, kw=kw)
                out[f"{case}_{int(Ta)}"] = None if b is None else dict(
                    t_bin=t, W_aux=b["W_aux"], Tj=b["Tj_inv"], T_mot_out=b["T_mot_out"], Q_rad=b["Q_rad"], Q_ch=b["Q_ch"],
                    x=b["x"], V_boost=b["V_boost"], **PD.cell_core(b, t))
        out["sustain"] = {str(int(Ta)): sustain(name, Ta, kw) for Ta in (25.0, 40.0)}
    return out


def main():
    res = {}
    for f in ("chiller", "fan", "boost", "v1_x0"):
        res[f] = run_failure(f)
        print(f"{f:8s} " + " | ".join(f"{k}: " + ("no steady state <= 52 C" if v is None else
                                                  f"battery inlet {v['t_bin']:.1f} C, core {v['T_core']:.1f}/{v['T_core_hot']:.1f}/{v['T_core_wg']:.1f}, "
                                                  f"Tj {v['Tj']:.0f}, motor out {v['T_mot_out']:.0f}, aux {v['W_aux']:.0f} W")
                                      for k, v in res[f].items() if k != "sustain"))
        print("         sustain core <= 52 C: " + " | ".join(f"{k} C: " + ("not even 5 kW" if v is None else
              f"{v['P']/1e3:.1f} kW (inlet {v['t_bin']:.1f} C)") for k, v in res[f]["sustain"].items()))
    projpaths.dump(res, os.path.join(ROOT, "results", "phase2", "total_design", "reliability_model.json"))
    print("-> results/phase2/total_design/reliability_model.json")


if __name__ == "__main__":
    main()
