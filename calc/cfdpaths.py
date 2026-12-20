"""Where a CFD case lives.

cfd/<topic>/<case>, topic chosen by the case-name prefix below. New case families must be registered here.
  cfd_case(name)    -> absolute path of the case directory (exists or about to be created)
  guard_case(case)  -> exit unless the case folder has no set-up yet (or CFD_OVERWRITE=1); generators call it before writing
  cfd_glob(pattern) -> sorted case directories matching a name pattern in any topic folder
  remote_case(name) -> (user@host, absolute case directory) on the desktop worker, from CFD_REMOTE / CFD_REMOTE_DIR
  need_solver_output(stored, topic) -> exit 0 (stored result kept) when cfd/<topic>/ has no log.* or postProcessing/
  keep_stored(stored, missing, how) -> exit 0 (stored result kept) for any other missing input (field data, git history)
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702
import glob
import os
import sys

ROOT = projpaths.ROOT
CFD = os.path.join(ROOT, "cfd")

# prefix -> topic folder (same names as report/<part>/)
TOPICS = [
    ("batt_", "battery"),                                   # battery gap, manifold row, SB 2.0 fast-charge CFD
    ("A_", "inverter_deprecated"), ("C1_", "inverter_deprecated"), ("E3_", "inverter_deprecated"),   # Phase 1 report
    ("mod_", "inverter"), ("F1", "inverter"), ("F2", "inverter"), ("G_", "inverter"),               # gyroid, module
    ("leekim_", "inverter"), ("moreno_", "inverter"), ("osman_", "inverter"),                       # paper reproductions
    ("sung", "inverter"), ("you_", "inverter"),
]


def topic_of(name):
    for prefix, topic in TOPICS:
        if name.startswith(prefix):
            return topic
    raise KeyError(f"no topic registered for CFD case '{name}' (add its prefix to calc/cfdpaths.py)")


def cfd_case(name):
    return os.path.join(CFD, topic_of(name), name)


def guard_case(case):
    """Generators call this right before writing a case: refuse to replace a committed set-up (the one that ran).
    Free: missing/empty folder, or only constant/triSurface (what tools/cfd_geometry.py restore creates)."""
    d = os.path.abspath(case)
    const = os.path.join(d, "constant")
    has = os.path.isfile(os.path.join(d, "system", "controlDict")) or (
        os.path.isdir(const) and any(e != "triSurface" for e in os.listdir(const)))
    if has and os.environ.get("CFD_OVERWRITE") != "1":
        sys.exit(f"{d} already has a case set-up, and that set-up is what ran. Set CFD_OVERWRITE=1 to replace it "
                 "(the results then no longer match the committed run).")


def cfd_glob(pattern):
    return sorted(glob.glob(os.path.join(CFD, "*", pattern)))


def remote_case(name):
    host = os.environ.get("CFD_REMOTE") or sys.exit("set CFD_REMOTE=user@host for desktop runs")
    d = os.environ.get("CFD_REMOTE_DIR", "thermocfd")
    return host, os.path.join(d if d.startswith("/") else f"/home/{host.split('@')[0]}/{d}", name)


LOGS_HINT = ("download the release asset cfd_logs.tar.xz and run: .venv/bin/python tools/cfd_geometry.py restore cfd_logs.tar.xz "
             "(or run the cases with OpenFOAM)")


def need_solver_output(stored, topic):
    """Post scripts call this first: the public release has no solver logs or postProcessing/ (release asset cfd_logs.tar.xz),
    and a script run without them would overwrite `stored` with empty values. Exit 0 and keep it."""
    d = os.path.join(CFD, topic)
    if glob.glob(os.path.join(d, "*", "postProcessing")) or glob.glob(os.path.join(d, "*", "log.*")):
        return
    keep_stored(stored, f"CFD solver output under cfd/{topic}/ (log.*, postProcessing/)", LOGS_HINT)


def keep_stored(stored, missing, how):
    """An input the release does not ship is missing (field data, older git commits): print what and exit 0 without writing."""
    print(f"no {missing}: keeping stored {stored}. To get it: {how}")
    sys.exit(0)


if __name__ == "__main__":  # self-check: python calc/cfdpaths.py
    import tempfile
    t = tempfile.mkdtemp()
    def refused(c):
        try:
            guard_case(c)
        except SystemExit:
            return True
        return False
    os.environ.pop("CFD_OVERWRITE", None)
    c = os.path.join(t, "new"); assert not refused(c)                                   # missing
    os.makedirs(c); assert not refused(c)                                               # empty
    os.makedirs(os.path.join(c, "constant", "triSurface")); assert not refused(c)       # restored geometry only
    os.makedirs(os.path.join(c, "system")); open(os.path.join(c, "system", "controlDict"), "w").close()
    assert refused(c)                                                                   # committed set-up
    os.environ["CFD_OVERWRITE"] = "1"; assert not refused(c)                            # explicit overwrite
    print("cfdpaths guard self-check ok")
    CFD = t                                                                               # no solver output under t/new
    try:
        need_solver_output("x.json", "new"); raise AssertionError("need_solver_output did not exit")
    except SystemExit as e:
        assert e.code in (0, None)
    open(os.path.join(c, "system", "log.cht"), "w").close(); need_solver_output("x.json", "new")  # present: returns
    print("cfdpaths solver-output self-check ok")
