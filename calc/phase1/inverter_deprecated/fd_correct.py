"""Apply the 3-D FD conduction solve (real 6-die layout) to every candidate's effective base h (h_b) and re-rank.
T_j,max(FD) = T_in + coolant-heating term (from the lumped model) + Q_die * R''_FD / A_die.
Also does the same for the ceramic-free variant of the winner. Writes results/phase1/inverter_deprecated/phase1_fd.json.
Run: .venv/bin/python calc/phase1/inverter_deprecated/fd_correct.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import json
import os
import fd_conduction as FD

ROOT = projpaths.ROOT
r = json.load(open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase1.json")))
Q, A = 113.0, 25e-6
out = {}
print("| cand | h_b [W/m2K] | R'' lumped | R'' FD (max die) | FD/lumped | fluid term [K] | Tj,max lumped | Tj,max FD |")
print("|---|---|---|---|---|---|---|---|")
for c, b in r["best"].items():
    if b is None:
        continue
    s = FD.solve(b["hb"], 0.5, 4)
    T_in = 65.0
    R_l = b["Rcond"] + b["Rconv"]
    fluid = b["Tjmax"] - T_in - Q * R_l * 1e-6 / A
    Tj_fd = T_in + fluid + Q * s["R_fd"] * 1e-6 / A
    out[c] = dict(hb=b["hb"], R_lumped=R_l, R_fd=s["R_fd"], R_fd_min=s["R_fd_min"], fluid_K=fluid,
                  Tj_lumped=b["Tjmax"], Tj_fd=Tj_fd, R_brief_fd=(Tj_fd - T_in) * A / Q * 1e6)
    print(f"| {c} | {b['hb']:.0f} | {R_l:.2f} | {s['R_fd']:.2f} | {s['R_fd'] / R_l:.2f} | {fluid:.1f} | {b['Tjmax']:.1f} | {Tj_fd:.1f} |")
json.dump(out, open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase1_fd.json"), "w"), indent=1)

# ---------------- ceramic-free variant of the winner (FD with split Cu spreaders, same h_b)
print("\nCeramic-free variant of A (FD, split spreaders with 2 mm gap at x = 14-16 mm):")
cf = []
b = r["best"]["A"]
fluid = out["A"]["fluid_K"]
for ts in (1.0, 2.0, 3.0, 4.0):
    s = FD.solve(b["hb"], 0.5, 4, layers=FD.ceramic_free_layers(ts), split_gap=(14.0, 16.0))
    Tj = 65.0 + fluid + Q * s["R_fd"] * 1e-6 / A
    cf.append(dict(t_s=ts, R_fd=s["R_fd"], Tj_fd=Tj))
    print(f"  t_s = {ts} mm: R''_FD = {s['R_fd']:.2f} mm2K/W, Tj,max = {Tj:.1f} C")
out["A_ceramic_free"] = cf
json.dump(out, open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase1_fd.json"), "w"), indent=1)

# ---------------- final decision matrix with FD-corrected temperatures
import run_phase1 as RP
best_fd = {}
for c in ("A", "B", "C1", "C2", "D"):
    b, f = r["best"][c], out[c]
    spread = (f["R_fd"] - f["R_fd_min"]) * Q / A * 1e-6 + b["dT_dies"]       # conduction (centre vs edge) + coolant
    best_fd[c] = dict(Tjmax=f["Tj_fd"], dT_dies=spread, dp=b["dp"])
    out[c]["dT_dies_fd"] = spread
S, tot = RP.decision(best_fd)
print("\n## Final decision matrix (FD-corrected T_j,max and die spread)")
print("| criterion | weight | " + " | ".join(RP.CANDS) + " |")
print("|---|---|" + "---|" * len(RP.CANDS))
for k, w in RP.WEIGHTS.items():
    if k in S:
        print(f"| {k} | {w:.2f} | " + " | ".join(f"{S[k][c]:.2f}" for c in RP.CANDS) + " |")
print("| **total** | 1.00 | " + " | ".join(f"**{tot[c]:.2f}**" for c in RP.CANDS) + " |")
wins, scen = RP.weight_sensitivity(best_fd)
print("Random-weight win share:", {c: f"{100 * v:.0f}%" for c, v in wins.items()})
for name, t in scen.items():
    print(f"Scenario {name}: " + ", ".join(f"{c} {v:.2f}" for c, v in t.items()))
out["decision_fd"] = dict(scores=S, total=tot, random_wins=wins, scenarios=scen, spread=
                          {c: best_fd[c]["dT_dies"] for c in best_fd})
json.dump(out, open(os.path.join(ROOT, "results", "phase1", "inverter_deprecated", "phase1_fd.json"), "w"), indent=1)
