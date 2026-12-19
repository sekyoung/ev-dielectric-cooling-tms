"""Design search for the battery gap inlet + manifold, thermal first (2026-12-15, inlet redesign step 2).

Layouts (4 x 51 rows, 2 mm gaps, main headers as a Z-row / U-pack network, batt_manifold_sb2):
  slot     today: one 20 mm square row header, one hole per gap                        (N = 1)
  each     one 20 mm row/return/main header set under each of the N hole positions, holes are the restrictor
  plenum   a supply plenum under each row's drilled plate and a return plenum above the cells (429 wide x h_p high),
           N holes per gap, holes are the restrictor; mains A x A
  chamber  today's row header, ONE calibrated square restrictor r per gap into a 10 x 10 mm foot chamber along the
           429 mm width, N exit holes from the chamber into the gap
Holes: side d (square) or diameter d (round), 1 mm plate, C_d 0.61 (law) or 0.70 (calibrated on the gap CFD).
Screens: pack dp(120 L/min, C_d 0.61) <= 24.7 kPa; jet penetration of the exit holes (no-entrainment estimate) below
the 126 mm gap height; weakest gap
(C_d 0.70) deterministic worst case, then Monte Carlo p5 on the Pareto set, not below today's design by the same method.
Chamber layout: "momentum_ratio" (restrictor-jet momentum head / exit dp) is reported, not screened: the gap CFD
(batt_spread_chamberoff/big) has the exits equal within 1 % up to a ratio near 1 when the restrictor sits between two
exits; directly under an exit it does not (batt_spread_chamber: middle exit 2.5 x).
Thermal: Hele-Shaw spread + model B (gap_spread_model) 600 s core in the weakest gap (its p5 flow) at 71.3 and
33.3 kW.  Hele-Shaw ignores jet inertia: confirm by CFD.
Output: results/phase1/battery/batt_inlet_search.json.  Run: .venv/bin/python calc/phase1/battery/batt_inlet_search.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import functools
import itertools
import math
import os
from multiprocessing import Pool

import numpy as np

import batt_manifold as M
import batt_manifold_sb2 as SB
import gap_spread_model as H

NR, NG, W, G = 4, 51, 0.429, 2e-3
T_PLATE, CHAMBER = 1e-3, (10e-3, 10e-3)
RHO, MU = SB.RHO, SB.MU
V_D, V_FC = 18.0, 120.0
DP_MAX = 24.7e3
F_REQ = {V_D: 0.909, V_FC: 0.929}   # today's design by this method at C_d 0.70 (0.922 / 0.939 at C_d 0.61, the report's)
_FRIC = SB.fric_smooth


def hole(q, d, shape, cd, b=None):
    """dp of one sharp hole through the 1 mm plate (orifice + laminar friction), report eq. bat-slot.  b = toleranced
    value of ONE dimension, as in the report's tolerance study (a diameter error on both would be twice the area)."""
    b = d if b is None else b
    if shape == "square":
        area, fre, dh = b * d, M.fre_rect(np.minimum(b, d) / np.maximum(b, d)), 2 * b * d / (b + d)
    else:
        area, fre, dh = math.pi / 4 * d * b, 64.0, d
    v = q / area
    return 0.5 * RHO * (v / cd) ** 2 * np.sign(v) + fre * MU * T_PLATE * v / (2 * dh ** 2)


def area_of(d, shape):
    return d * d if shape == "square" else math.pi / 4 * d * d


def set_design(c, cd):
    """Patch the network: branch restrictor law and row-header friction for this layout."""
    n, d, shape, lay = c["N"], c["d"] * 1e-3, c["shape"], c["layout"]
    r = c.get("r", 0) * 1e-3

    def law(q, slot, b=None, cd=cd):
        if lay == "chamber":                                  # b = restrictor width (toleranced)
            return hole(q, r, "square", cd, b) + hole(q / n, d, shape, cd)
        return hole(q / (1 if lay == "each" else n), d, shape, cd, b)

    M.slot_dp = law
    h = c.get("h", 0) * 1e-3
    M.fric = (lambda V, A, pitch: 12 * MU * pitch * V / h ** 2 if pitch == M.PITCH_G else _FRIC(V, A, pitch)) \
        if lay == "plenum" else _FRIC


def net_args(c):
    """Total-flow divisor, row header side [mm], main header side [mm], restrictor tuple."""
    lay = c["layout"]
    split = c["N"] if lay == "each" else 1
    a = math.sqrt(W * c["h"] * 1e-3) * 1e3 if lay == "plenum" else 20
    b = c["r"] if lay == "chamber" else c["d"]
    return split, a, c.get("A", 35), (b, b)


def solve(c, V, cd, **kw):
    set_design(c, cd)
    split, a, A, sl = net_args(c)
    return SB.eval_at_flow(V / split, NR, NG, a, A, "Z", "U", sl, co=dict(M.NOM, cd=cd), **kw)


def screen(c):
    out = dict(c)
    q_gap = V_FC / 60000 / (NR * NG)
    v = q_gap / (c["N"] * area_of(c["d"] * 1e-3, c["shape"]))
    out["v_exit_m_s"] = v
    out["penetration_mm"] = H.jet_penetration(v, c["d"] * 1e-3, 0.0) * 1e3
    if c["layout"] == "chamber":
        vr = q_gap / (c["r"] * 1e-3) ** 2
        out["momentum_ratio"] = float(RHO * q_gap * vr / (CHAMBER[0] * CHAMBER[1]) /
                                      hole(q_gap / c["N"], c["d"] * 1e-3, c["shape"], 0.70))
    try:
        dp = solve(c, V_FC, 0.61)
        out["dp120_Pa"] = dp["dp"]
        for V in (V_D, V_FC):
            r = solve(c, V, 0.70)
            out[f"f_min_{V:g}"], out[f"f_wc_{V:g}"] = r["f_min"], r["f_wc"]
    except ValueError:
        out["failed"] = True
        return out
    out["oil_L"] = oil(c)
    out["ok"] = bool(out["dp120_Pa"] <= DP_MAX and out["penetration_mm"] < 126 and out[f"f_wc_{V_D:g}"] >= F_REQ[V_D] - 0.03 and out[f"f_wc_{V_FC:g}"] >= F_REQ[V_FC] - 0.03)
    return out


def oil(c):
    """Manifold oil volume [L] (headers, plenums, chambers; not the gaps)."""
    row_len, pitch_r = NG * M.PITCH_G, M.PITCH_R
    mains = 2 * NR * pitch_r * (c.get("A", 35) * 1e-3) ** 2
    heads = 2 * NR * row_len * 0.020 ** 2
    if c["layout"] == "plenum":
        return 1e3 * (2 * NR * row_len * W * c["h"] * 1e-3 + mains)
    if c["layout"] == "chamber":
        return 1e3 * (heads + mains + NR * NG * W * CHAMBER[0] * CHAMBER[1])
    return 1e3 * (heads + mains) * (c["N"] if c["layout"] == "each" else 1)


def monte_carlo(c, trials=100):
    rng = np.random.default_rng(2026)
    res = {V: [] for V in (V_D, V_FC)}
    nom = c["r"] if c["layout"] == "chamber" else c["d"]
    for _ in range(trials):
        co = dict(k_d=rng.uniform(0.5, 1.0), k_c=rng.uniform(1.0, 2.6), cd=rng.uniform(0.60, 0.80),
                  k_tee=rng.uniform(0.5, 1.5))
        g = M.G0 + rng.uniform(-0.2e-3, 0.2e-3, (NR, NG))
        b = nom * 1e-3 + rng.uniform(-0.03e-3, 0.03e-3, (NR, NG))       # one tool error per gap (conservative)
        for V in res:
            set_design(c, co["cd"])
            split, a, A, sl = net_args(c)
            res[V].append(SB.eval_at_flow(V / split, NR, NG, a, A, "Z", "U", sl, co=co, g=g, b=b)["f_min"])
    return {f"mc_p5_{V:g}": float(np.percentile(res[V], 5)) for V in res}


@functools.lru_cache(maxsize=None)
def core(n, d_mm, f, Q_pack):
    """600 s core of one gap with n holes (width d) at flow fraction f: Hele-Shaw + model B."""
    H.INLETS["x"] = [(W * (2 * i + 1) / (2 * n), d_mm * 1e-3, d_mm * 1e-3) for i in range(n)]
    g = H.Gap(H.INLETS["x"], f * V_FC / 60000 / (NR * NG), 1.0e-3)
    To, Ts = g.heat(g.flow(), Q_pack / (NR * NG), "cell", 600)
    return H.temps(g, Q_pack / (NR * NG), To, Ts)["core_max"]


def finish(c):
    c = dict(c, **monte_carlo(c))
    f = round(c[f"mc_p5_{V_FC:g}"], 3)
    c["core71"], c["core33"] = core(c["N"], c["d"], f, 71.3e3), core(c["N"], c["d"], f, 33.3e3)
    c["drive_ok"] = bool(c[f"mc_p5_{V_D:g}"] >= F_REQ[V_D])
    c["meets"] = bool(c["drive_ok"] and c[f"mc_p5_{V_FC:g}"] >= F_REQ[V_FC]
                      and (c["layout"] == "slot" or (c["dp120_Pa"] <= DP_MAX and c["penetration_mm"] < 126)))
    return c


def designs():
    ds = (1.0, 1.2, 1.5, 2.0)
    yield dict(layout="slot", N=1, d=1.5, shape="square")
    for n, d, s in itertools.product((2, 3, 4, 5), ds, ("square", "round")):
        yield dict(layout="each", N=n, d=d, shape=s)
    for n, d, s, h, A in itertools.product((3, 4, 5), ds, ("square", "round"), (8, 10, 15), (35, 50)):
        yield dict(layout="plenum", N=n, d=d, shape=s, h=h, A=A)
    for n, d, s, r in itertools.product((3, 4, 5), ds, ("square", "round"), (1.5, 1.55, 1.6, 1.7, 2.0)):
        yield dict(layout="chamber", N=n, d=d, shape=s, r=r)


def main():
    with Pool(6) as pool:
        rows = pool.map(screen, list(designs()), chunksize=1)
    ok = [r for r in rows if r.get("ok")]
    # Pareto before Monte Carlo on (more holes is better, weakest gap, oil, dp)
    key = lambda r: (-r["N"], -r[f"f_wc_{V_FC:g}"], -r[f"f_wc_{V_D:g}"], r["oil_L"], r["dp120_Pa"])
    dom = lambda a, b: all(x <= y + 1e-9 for x, y in zip(key(a), key(b))) and any(x < y - 1e-9 for x, y in zip(key(a), key(b)))
    par = [r for r in ok if not any(dom(o, r) for o in ok if o["layout"] == r["layout"])]
    # keep a manageable set per layout: per (layout, N) the lowest oil and the best weakest gap
    keep = {}
    for r in par:
        for tag, val in (("oil", r["oil_L"]), ("f", -r[f"f_wc_{V_FC:g}"]), ("dp", r["dp120_Pa"])):
            k = (r["layout"], r["N"], tag)
            if k not in keep or val < keep[k][0]:
                keep[k] = (val, r)
    fin = list({id(r): r for _, r in keep.values()}.values())
    fin += [r for r in rows if r["layout"] == "slot" and r not in fin]
    fin += [r for r in rows if r["layout"] == "each" and r["N"] == 3 and r["d"] == 1.0 and r["shape"] == "square" and r not in fin]
    # the designs taken to CFD
    fin += [r for r in rows if r["layout"] == "chamber" and r["N"] == 5 and r["shape"] == "round"
            and (r["d"], r["r"]) in ((2.0, 1.5), (1.2, 1.6)) and r not in fin]
    print(f"{len(rows)} designs, {len(ok)} pass the screens, {len(fin)} to Monte Carlo", flush=True)
    with Pool(6) as pool:
        fin = pool.map(finish, fin, chunksize=1)
    ref = next(r for r in fin if r["layout"] == "slot")
    assert abs(ref[f"mc_p5_{V_D:g}"] - F_REQ[V_D]) < 0.006 and abs(ref[f"mc_p5_{V_FC:g}"] - F_REQ[V_FC]) < 0.006, ref
    meets = [r for r in fin if r["meets"]]
    k2 = lambda r: (r["core71"], r["oil_L"], r["dp120_Pa"])
    pareto = sorted((r for r in meets if not any(all(x <= y for x, y in zip(k2(o), k2(r))) and k2(o) != k2(r) for o in meets)),
                    key=k2)
    for r in sorted(fin, key=k2):
        print(("P " if r in pareto else "  ") + " ".join(f"{k}={v:.3g}" if isinstance(v, float) else f"{k}={v}"
              for k, v in r.items() if k not in ("ok", "f_min_18", "f_min_120", "drive_ok", "v_exit_m_s")))
    projpaths.dump(dict(screened=rows, evaluated=fin, pareto=pareto,
                        uniform=dict(core71=core(429, 1.0, 1.0, 71.3e3), core33=core(429, 1.0, 1.0, 33.3e3))),
                   os.path.join(projpaths.ROOT, "results", "phase1", "battery", "batt_inlet_search.json"))


if __name__ == "__main__":
    main()
