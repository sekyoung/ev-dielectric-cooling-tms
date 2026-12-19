"""Where a CFD case lives.

cfd/<topic>/<case>, topic chosen by the case-name prefix below. New case families must be registered here.
  cfd_case(name)    -> absolute path of the case directory (exists or about to be created)
  cfd_glob(pattern) -> sorted case directories matching a name pattern in any topic folder
  remote_case(name) -> (user@host, absolute case directory) on the desktop worker, from CFD_REMOTE / CFD_REMOTE_DIR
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


def cfd_glob(pattern):
    return sorted(glob.glob(os.path.join(CFD, "*", pattern)))


def remote_case(name):
    host = os.environ.get("CFD_REMOTE") or sys.exit("set CFD_REMOTE=user@host for desktop runs")
    d = os.environ.get("CFD_REMOTE_DIR", "thermocfd")
    return host, os.path.join(d if d.startswith("/") else f"/home/{host.split('@')[0]}/{d}", name)
