"""Post-processing of the gyroid optimisation in our module envelope (tools/phase1/inverter/cfd_case_module.py -> cfd/mod_*),
-> results/phase1/inverter/cfd_module.json (appendix_cfd_notes.typ, optimisation steps O1...).

Per case (means over the second half of the run, calc/cfd_repro_post.last):
  T_max   = hottest point on any die footprint (Cu under the die; die + solder not modelled), deg C
  R''_max = (T_max - T_in) A_die / Q_die  [mm2 K/W]  (base-to-fluid resistance of the hottest die, same basis as
            calc/fd_conduction.R_fd)
  dp      = inlet - outlet area-mean static p [kPa];  P_hyd = dp x Q_module [W] per module
  energy balance: (outlet - inlet enthalpy flux) / heat input of the domain's die footprints
Comparison at equal flow and at equal dp (log-log interpolation of T_max - T_in against dp along each feed's flow
sweep; DOE cap 13.8 kPa total, heat-sink share 10 kPa, calc/e3_e4_slots).
Usage: .venv/bin/python calc/phase1/inverter/cfd_module_post.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import contextlib
import glob
import importlib.util
import io
import json
import math
import os

ROOT = projpaths.ROOT
import sys as _sys; _sys.path.insert(0, os.path.join(projpaths.ROOT, "calc")); from cfdpaths import cfd_case  # noqa: E402,E702  (cfd/<topic>/<case>, 11-25)
import cfdpaths; cfdpaths.need_solver_output("results/phase1/inverter/cfd_module.json", "inverter")   # public release: no solver output, keep the stored result  # noqa: E402,E702
spec = importlib.util.spec_from_file_location("repro", os.path.join(ROOT, "calc", "phase1", "inverter", "cfd_repro_post.py"))
repro = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(repro)

res = {"runs": {}, "equal_dp": {}}
for d in sorted(glob.glob(os.path.join(cfd_case("mod_*")))):
    case = os.path.basename(d)
    m = json.load(open(os.path.join(d, "case_meta.json")))
    nd = len(m["dies"])
    tm = [repro.last(case, f"die{k}Tmax") for k in range(1, nd + 1)]
    ta = [repro.last(case, f"die{k}Tavg") for k in range(1, nd + 1)]
    pi, po = repro.last(case, "inletP"), repro.last(case, "outletP")
    if None in tm or None in ta or pi is None or po is None:
        continue
    it = tm[0][1]
    Tmax = max(t[0] for t in tm)
    dT = Tmax - m["T_in"]
    dp = pi[0] - po[0]
    q_in = sum((x1 - x0) * (y1 - y0) for (x0, x1, y0, y1) in m["dies"]) * m["Q_die"] / m["A_die"]
    fo, fi = repro.last(case, "outletFlux"), repro.last(case, "inletFlux")
    eb = None
    if fo and fi:
        eb = (abs(fo[0]) - abs(fi[0])) * m["fluid"]["cp"] / q_in - 1 if abs(fo[0]) > 1 else None
    var = m["feed"] + ("" if m.get("cells_per_a", 16) == 16 else f"_c{m['cells_per_a']}") + "".join(f"_{k}{v.replace(',', '-')}" for k, v in sorted(m.get("options", {}).items()))
    res["runs"][case] = dict(feed=m["feed"], variant=var, Q_lpm=m["Q_lpm_module"], iterations=it, T_max_C=Tmax - 273.15,
                             T_avg_dies_C=[t[0] - 273.15 for t in ta], dT_max=dT, R_max_mm2KW=dT * m["A_die"] / m["Q_die"] * 1e6,
                             dp_kPa=dp / 1e3, P_hyd_W=dp * m["Q_lpm_module"] / 60000, energy_balance=eb)
feeds = sorted({r["variant"] for r in res["runs"].values()})   # one flow sweep per feed + options (e.g. sung_jets3)
curves = {f: sorted((r["dp_kPa"], r["dT_max"]) for r in res["runs"].values() if r["variant"] == f) for f in feeds}


def at_dp(c, dp):
    """log-log interpolation (extrapolation at the ends) of dT_max at a given dp along a flow sweep."""
    if len(c) < 2:
        return None
    i = 0 if dp < c[1][0] else len(c) - 2 if dp >= c[-2][0] else max(k for k in range(len(c) - 1) if c[k][0] <= dp)
    (p0, t0), (p1, t1) = c[i], c[i + 1]
    return math.exp(math.log(t0) + (math.log(dp) - math.log(p0)) / (math.log(p1) - math.log(p0)) * (math.log(t1) - math.log(t0)))


for dp in (1.0, 3.0, 10.0):
    res["equal_dp"][f"{dp:g}kPa"] = {f: at_dp(curves[f], dp) for f in feeds}
if not res["runs"]:                       # no solver output (public release): the stored result stays
    raise SystemExit("no CFD post-processing output found: keeping stored results/phase1/inverter/cfd_module.json")
json.dump(res, open(os.path.join(ROOT, "results", "phase1", "inverter", "cfd_module.json"), "w"), indent=1)
for c, r in res["runs"].items():
    print(f"{c}: T_max {r['T_max_C']:.1f} C (dT {r['dT_max']:.1f} K, R'' {r['R_max_mm2KW']:.1f} mm2K/W), dp {r['dp_kPa']:.2f} kPa, "
          f"P_hyd {r['P_hyd_W']:.3f} W" + (f", energy {100 * r['energy_balance']:+.1f} %" if r["energy_balance"] is not None else "")
          + f", it {r['iterations']:.0f}")
for k, v in res["equal_dp"].items():
    print(f"equal dp {k}: " + ", ".join(f"{f} {t:.1f} K" for f, t in v.items() if t))
