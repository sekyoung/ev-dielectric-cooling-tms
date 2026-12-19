"""Run-or-resume helper for the CFD cells of notebooks 04 and 05: cfd_run(case) reports or starts one case.

States: finished (solver log ends with "End" and results exist) -> say so; running (live process or container, or a log
written in the last 2 min) -> show progress; not run (no solver log) -> start Allrun in the background; anything else
-> "incomplete", started only with force=True so a half-finished run is never overwritten silently.
Project rules (CLAUDE.md, cfd/README.md): read cfd/dispatch.log and the pool first, never start a case queued in the
pool, log every start as a [manual] line in cfd/dispatch.log (under the pool lock), never stop anything.
"""
import datetime, fcntl, os, re, shutil, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import cfd_geometry  # noqa: E402
CFD = ROOT / "cfd"
# Utilities whose logs are not the solver log.
_UTIL = re.compile(r"log\.(blockMesh|snappyHexMesh|surfaceFeature\w*|topoSet|splitMeshRegions|checkMesh.*|createPatch|"
                   r"decomposePar|reconstructPar\w*|extrudeMesh|setFields|foamToVTK|mirrorMesh|transformPoints|"
                   r"renumberMesh|changeDictionary|potentialFoam|mapFields|createBaffles|refineMesh|setExprFields|"
                   r"fig[\w.]*|stack[\w.]*|reconstructFig)$")  # post-processing logs


def case_dir(case):
    hits = [d for d in CFD.glob(f"*/{case}") if d.is_dir()]
    if len(hits) != 1:
        raise ValueError(f"case {case!r}: {len(hits)} folders under cfd/*/ (expected 1)")
    return hits[0]


def _solver_log(d):
    if (d / "log.cht").exists():  # the solver log; mtimes are arbitrary after a checkout
        return d / "log.cht"
    logs = [p for p in d.glob("log.*") if not _UTIL.match(p.name)]
    return max(logs, key=lambda p: p.stat().st_mtime) if logs else None


def _tail(p, n=200):
    with open(p, "rb") as f:
        f.seek(0, 2); f.seek(max(0, f.tell() - 64 * 1024))
        return f.read().decode(errors="replace").splitlines()[-n:]


def _alive(d):
    if subprocess.run(["pgrep", "-f", str(d)], capture_output=True).returncode == 0:
        return True
    if shutil.which("podman"):
        out = subprocess.run(["podman", "ps", "--format", "{{.Mounts}}"], capture_output=True, text=True).stdout
        return str(d) in out
    return False


def _has_results(d):
    times = [p for p in d.iterdir() if p.is_dir() and re.fullmatch(r"[0-9.e+-]+", p.name) and float(p.name) > 0]
    return bool(times) or (d / "postProcessing").is_dir() or any(d.glob("processor*/[1-9]*"))


def _progress(log):
    lines = _tail(log)
    t = next((l for l in reversed(lines) if l.startswith("Time = ")), "Time = ?")
    ex = next((l for l in reversed(lines) if "ExecutionTime" in l), "")
    co = next((l for l in reversed(lines) if l.startswith("Courant Number")), "")
    res = {}
    for l in lines:
        m = re.search(r"Solving for (\w+), Initial residual = ([\d.eE+-]+)", l)
        if m:
            res[m.group(1)] = m.group(2)
    return t, ex.strip(), co.strip(), res


def _dispatch_lines(case):
    log = CFD / "dispatch.log"
    return [l for l in log.read_text().splitlines() if f"/{case} " in l or f"/{case}:" in l or l.endswith(f"/{case}")] if log.exists() else []


def _queued(case):
    pool = CFD / "dispatch_pending.txt"
    return pool.exists() and case in pool.read_text().split()


def _log_manual(text):
    with open(CFD / "dispatch_pending.txt.lock", "a") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        with open(CFD / "dispatch.log", "a") as f:
            f.write(f"{datetime.datetime.now(datetime.timezone.utc):%Y-%m-%dT%H:%M:%SZ} [manual] {text}\n")


def status(case):
    d = case_dir(case)
    log = _solver_log(d)
    if _alive(d):
        return "running", d, log
    if log is None:
        return "not run", d, None
    if any(l.strip() == "End" for l in _tail(log, 20)) and _has_results(d):
        return "finished", d, log
    # A fresh clone also gives recent mtimes, hence checked only after "End".
    return ("running" if time.time() - log.stat().st_mtime < 120 else "incomplete"), d, log


def cfd_run(case, np=4, expected=None, force=False):
    """Report the state of `case`; start it if it was never run (or force=True and it is not running).
    `expected`: wall time to quote when starting, e.g. "5134 s on 6 ranks" (from the trial log)."""
    st, d, log = status(case)
    rel = d.relative_to(ROOT)
    for l in _dispatch_lines(case)[-3:]:
        print("dispatch.log:", l)
    if st == "finished" and not force:
        t, ex, _, _ = _progress(log)
        print(f"{rel}: already finished ({t}, {ex or 'no ExecutionTime'}; {log.name}). Go on to the post-processing.")
        return st
    if st == "running":
        t, ex, co, res = _progress(log) if log else ("?", "", "", {})
        print(f"{rel}: running. {t}  {ex}\n  {co}\n  initial residuals: {res}\n  log: {log}. Rerun this cell or watch('{case}') to refresh.")
        return st
    if st == "incomplete" and not force:
        print(f"{rel}: incomplete ({log.name} has no 'End' and no live process). Rerun with force=True to start it again "
              "from scratch (Allrun regenerates the mesh and 0/).")
        return st
    if _queued(case):
        print(f"{rel}: queued in cfd/dispatch_pending.txt (a dispatch worker will run it); not started here.")
        return "queued"
    geo, msg = cfd_geometry.check(d)  # STLs are not in git: run only with the geometry in place, else bypass
    if geo != "present":
        print(msg)
        return "no geometry" if geo == "restorable" else "bypass"
    script = d / "Allrun"
    if not script.exists():
        print(f"{rel}: no Allrun; generate the case first with the generator named in case_meta.json.")
        return st
    if os.environ.get("CFD_DRY_RUN"):  # set while the stored notebook outputs are generated
        print(f"{rel}: not run; would start Allrun with NP={np} (CFD_DRY_RUN set)."
              + (f" Expected wall time: {expected}." if expected else ""))
        return "dry run"
    if not os.environ.get("CFD_START"):  # executing a notebook must never launch hours of CFD by itself
        print(f"{rel}: not run; not started (set CFD_START=1 in the environment to let this cell start Allrun with NP={np})."
              + (f" Expected wall time: {expected}." if expected else ""))
        return "not started"
    native = Path("/usr/lib/openfoam/openfoam2406").is_dir()
    if not native and not (shutil.which("podman") and subprocess.run(["podman", "image", "exists", "docker.io/opencfd/openfoam-default:2406"]).returncode == 0):
        print(f"{rel}: not run, and OpenFOAM v2406 (devcontainer) or podman with docker.io/opencfd/openfoam-default:2406 is not available here; "
              "not started. The solver output is not in the public release, so the cells that read it are skipped.")
        return "no solver"
    # Native OpenFOAM in the devcontainer; otherwise the case's podman wrapper.
    cmd = ["bash", str(script)] if native else ["bash", str(d / "run_podman.sh")]
    out = open(d / "run.out", "a")
    p = subprocess.Popen(cmd, cwd=d, env={**os.environ, "NP": str(np)}, stdout=out, stderr=subprocess.STDOUT,
                         start_new_session=True)
    _log_manual(f"start {rel.relative_to('cfd')} (notebook cfd_run, NP={np}, pid {p.pid}{', force' if force else ''})")
    print(f"{rel}: started, PID {p.pid}, NP={np}; output {d / 'run.out'}, solver log {d}/log.<solver>."
          + (f" Expected wall time: {expected}." if expected else "") + f" Track it with cfd_run('{case}') or watch('{case}').")
    return "started"


def watch(case, every=60, timeout=600):
    """Refresh the progress every `every` s for at most `timeout` s, then return control."""
    end = time.time() + timeout
    while status(case)[0] == "running":
        cfd_run(case)
        if time.time() + every > end:
            return "running"
        time.sleep(every)
    return cfd_run(case) if status(case)[0] != "not run" else "not run"


if __name__ == "__main__":  # self-check on a throw-away tree: python manual/notebooks/cfd_run.py
    import tempfile
    ROOT = Path(tempfile.mkdtemp()); CFD = ROOT / "cfd"
    for name, log, res in [("a_done", "Time = 5\nEnd\n", True), ("a_half", "Time = 5\n", True), ("a_new", None, False)]:
        d = CFD / "t" / name; d.mkdir(parents=True)
        if log:
            (d / "log.blockMesh").write_text("End\n"); (d / "log.cht").write_text(log)
            os.utime(d / "log.cht", (0, 0))  # old log: not "running"
        if res:
            (d / "postProcessing").mkdir()
    (CFD / "t" / "a_half" / "log.figPlanes.fluid").write_text("End\n")  # newer post-processing log must not count
    assert status("a_done")[0] == "finished" and status("a_half")[0] == "incomplete" and status("a_new")[0] == "not run"
    assert cfd_run("a_half") == "incomplete" and cfd_run("a_new") == "not run"
    g = CFD / "t" / "a_geo" / "system"; g.mkdir(parents=True)  # names an STL that is neither here nor in the manifest
    (g / "snappyHexMeshDict").write_text("geometry { part.stl { type triSurfaceMesh; name part; } }\n")
    assert cfd_run("a_geo") == "bypass"
    print("cfd_run self-check ok")
