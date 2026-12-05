"""Stop converged chtMultiRegionSimpleFoam runs cleanly (stopAt writeNow), as done for cfd/A_cht_m0.
Usage: python3 autostop.py [case ...] (default: F2 F1 F2_c28 F1_val), run from the folder holding the cases.
Every 5 min, for each case whose log.cht is newer than its log.blockMesh and has no stop yet: rootT cases (wallQ) stop when
the total wall heat flow changes < 0.1 % over the last 500 iterations; the flux case (F1_val, heatedT) when the heated-surface
temperature changes < 0.01 K over 500 iterations. Never before iteration 1500. Logs to autostop.log."""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import glob, os, time, re
import sys
ROOT = os.getcwd()
import sys as _sys; _sys.path.insert(0, os.path.join(projpaths.ROOT, "calc")); from cfdpaths import cfd_case  # noqa: E402,E702  (cfd/<topic>/<case>, 11-25)
CASES = sys.argv[1:] or ["F2", "F1", "F2_c28", "F1_val"]
def series(case, fo, fname):
    rows = []
    for f in sorted(glob.glob(os.path.join(case, "postProcessing", "**", fo, "*", fname), recursive=True)):
        rows += [l.split() for l in open(f) if l.strip() and not l.startswith("#")]
    return rows
def log(msg):
    open(os.path.join(ROOT, "autostop.log"), "a").write(time.strftime("%F %T ") + msg + "\n")
while True:
    for case in CASES:
        c = cfd_case(case)
        cd, lc, lb = os.path.join(c, "system", "controlDict"), os.path.join(c, "log.cht"), os.path.join(c, "log.blockMesh")
        if not (os.path.exists(lc) and os.path.exists(lb) and os.path.getmtime(lc) > os.path.getmtime(lb)):
            continue
        txt = open(cd).read()
        if "stopAt writeNow" in txt or "FOAM FATAL" in open(lc, errors="ignore").read()[-5000:]:
            continue
        if case.startswith("F1_val"):
            rows = series(c, "heatedT", "surfaceFieldValue.dat")
            v = {int(float(r[0])): float(r[1]) for r in rows}
            tol, rel = 0.01, False
        else:
            rows = series(c, "wallQ", "wallHeatFlux.dat")
            v = {}
            for r in rows:
                v[int(float(r[0]))] = v.get(int(float(r[0])), 0.0) + abs(float(r[-1]))
            tol, rel = 1e-3, True
        if not v:
            continue
        it = max(v)
        old = [i for i in v if i <= it - 500]
        if it < 1500 or not old:
            continue
        a, b = v[it], v[max(old)]
        change = abs(a - b) / abs(a) if rel else abs(a - b)
        if change < tol:
            open(cd, "w").write(txt.replace("stopAt endTime", "stopAt writeNow"))
            log(f"{case}: stop at it {it}, value {a:.6g}, change over 500 it {change:.3g}")
    time.sleep(300)
