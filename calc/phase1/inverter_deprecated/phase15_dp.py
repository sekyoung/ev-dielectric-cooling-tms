"""Pressure-drop breakdown of the two-phase options and what it means for the saturation state and the condenser sink.
User question (2026-11-08): is it right that the low saturation temperature of R-1336mzz(Z) needs (more) chiller, so that
the vapour is condensed back to liquid? And add a pressure-drop table.

Same models as calc/phase1/inverter_deprecated/phase15_twophase.py (no new physics), split into terms:
  A2 (A cold plate, 30 mm lanes): homogeneous pin-bank friction (Gaddis-Gnielinski at mean quality) + acceleration
  M2 (manifold plate, 12 paths of 7.5 mm): inlet slot (K=1.5, liquid) + pin bank + acceleration + outlet slot (K=1.0, mixture)
The totals are checked against results/phase1/inverter_deprecated/phase15_twophase.json (must agree within 0.5 %).
Saturation: T_sat in phase15_twophase is the outlet state (p_sat = DOE limit for R-1336mzz(Z)); inlet p = p_sat + dp.
Condenser sink (assumptions, flagged): liquid leaving the condenser subcooled by 5 K so the pump does not cavitate
(NPSH margin; typical refrigerant-pump practice, to be confirmed with a pump datasheet), and a 10 K sink approach.
Single-phase reference: AC-110 returns at 65 C, so the radiator sink must be <= 65 - 10 = 55 C with the same approach.
Writes results/phase1/inverter_deprecated/phase15_dp.json. Run: .venv/bin/python calc/phase1/inverter_deprecated/phase15_dp.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import CoolProp.CoolProp as CP
import model as M
import correlations as co
from phase15_r1336 import P_DOE
from phase15_twophase import FLUIDS, G_A, G_M, sat

ROOT = projpaths.ROOT
DT_SUB, DT_APP = 5.0, 10.0                                   # assumed condenser subcooling and sink approach, K
Q_INV = M.N_DIE * M.BASIS["Q_die"] * 3                       # W per inverter (3 modules)


def terms(cp, fluid):
    g = G_A if cp == "A2" else G_M
    Ts = FLUIDS[fluid]["T"]
    tr = FLUIDS[fluid]["tr"](Ts)
    s = sat(fluid, Ts)
    x = g["x_out"]
    mdot = M.N_DIE * M.BASIS["Q_die"] / (x * s["hfg"])        # per module, saturated inlet (as phase15_twophase)
    Qvol = mdot / s["rl"]
    pin = M.circ_pin(g["d"])
    xm = x / 2
    rho_m = 1 / (xm / s["rv"] + (1 - xm) / s["rl"])
    mu_m = 1 / (xm / tr["mu_v"] + (1 - xm) / tr["mu_l"])
    out = dict(inlet=0.0, outlet=0.0)
    if cp == "A2":
        V = (Qvol * s["rl"] / rho_m) / (g["Hf"] * 34e-3)
        vmax = co.staggered_vmax(V, pin["w"], g["ST"], g["SL"])
        out["pins"] = co.gaddis_gnielinski_dp(vmax, pin["Dh"], g["ST"], g["SL"], 30e-3 / g["SL"], rho_m, mu_m, mu_m)
        G = mdot / (g["Hf"] * 34e-3 * (g["ST"] - pin["w"]) / g["ST"])
    else:
        ws, CW, Lp, n = 1e-3, M.CELL_W, 7.5e-3, 12
        m_path = mdot / n
        V = (m_path / rho_m) / (g["Hf"] * CW)
        vmax = co.staggered_vmax(V, pin["w"], g["ST"], g["SL"])
        out["pins"] = co.gaddis_gnielinski_dp(vmax, pin["Dh"], g["ST"], g["SL"], max(Lp / g["SL"], 1), rho_m, mu_m, mu_m)
        G = m_path / (g["Hf"] * CW * (g["ST"] - pin["w"]) / g["ST"])
        rho_out = 1 / (x / s["rv"] + (1 - x) / s["rl"])
        out["inlet"] = M.K_NOZ * s["rl"] * ((2 * m_path / s["rl"]) / (ws * CW)) ** 2 / 2
        out["outlet"] = M.K_OUT * rho_out * ((2 * m_path / rho_out) / (ws * CW)) ** 2 / 2
    out["acc"] = G ** 2 * ((x / s["rv"] + (1 - x) / s["rl"]) - 1 / s["rl"])
    dp = out["inlet"] + out["pins"] + out["acc"] + out["outlet"]
    p_in = s["p"] + dp
    Ts_in = CP.PropsSI("T", "P", p_in, "Q", 0, fluid) - 273.15
    return dict(key=f"{cp}-{fluid[0]}", label=FLUIDS[fluid]["label"], Tsat=Ts, p_out_bar=s["p"] / 1e5,
                Qmod_lpm=Qvol / M.LPM, terms_Pa=out, dp=dp, W_hyd=dp * Qvol, p_in_bar=p_in / 1e5,
                p_in_psig=(p_in - 101325) / 6894.76, meets_DOE_inlet=p_in <= P_DOE + 1, dTsat_in_out=Ts_in - Ts,
                sink_max=Ts - DT_SUB - DT_APP, mdot_inv=3 * mdot)


if __name__ == "__main__":
    ref = {o["key"]: o for o in json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase15_twophase.json")))["options"]}
    rows = [terms(cp, f) for cp in ("A2", "M2") for f in FLUIDS]
    for r in rows:
        r["key"] = r["key"].replace("-R", "-Z")
        err = abs(r["dp"] - ref[r["key"]]["dp"]) / ref[r["key"]]["dp"]
        assert err < 5e-3, (r["key"], r["dp"], ref[r["key"]]["dp"])
        t = r["terms_Pa"]
        print(f"{r['key']:5s} dp {r['dp']/1e3:6.2f} kPa (slot in {t['inlet']:6.0f}, pins {t['pins']:6.0f}, acc {t['acc']:5.0f},"
              f" slot out {t['outlet']:5.0f} Pa)  W {r['W_hyd']*1e3:6.1f} mW/module  p_in {r['p_in_bar']:.3f} bar"
              f" ({r['p_in_psig']:.1f} psig, DOE ok {r['meets_DOE_inlet']})  Tsat in-out {r['dTsat_in_out']:+.2f} K"
              f"  sink <= {r['sink_max']:.1f} C   [check vs phase15_twophase {err*100:.2f} %]")
    p1 = ref["P1"]
    sp = dict(dp=p1["dp"], Qmod_lpm=p1["Qmod_lpm"], W_hyd=p1["dp"] * p1["Qmod_lpm"] * M.LPM, sink_max=65.0 - DT_APP)
    print(f"P1 single-phase AC-110: dp {sp['dp']/1e3:.2f} kPa, {sp['Qmod_lpm']:.2f} L/min, W {sp['W_hyd']*1e3:.1f} mW/module,"
          f" radiator sink <= {sp['sink_max']:.0f} C")
    json.dump(dict(rows=rows, P1=sp, DT_SUB=DT_SUB, DT_APP=DT_APP, Q_inv=Q_INV, p_DOE_bar=P_DOE / 1e5),
              open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase15_dp.json"), "w"), indent=1, default=float)
