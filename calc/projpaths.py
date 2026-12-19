"""Project paths for the calc/ + tools/ + results/ tree.

calc/, tools/ and results/ are sorted into the report-part folders (`phase1/<part>/`, `phase2/<part>/`,
tools also `team_brief/`); shared modules stay at the folder root. A script finds this module by walking up to
the folder that holds calc/projpaths.py (one-line header at the top of every script), so it works at any depth.
Importing it:
  - puts every calc/ and tools/ folder on sys.path, so modules import each other by bare name as before
    (`import fluids`, `import loop_model`, `import make_batt_cfd_figs`); basenames must stay unique;
  - gives ROOT (repo root) and res(name) -> path of a result file anywhere under results/ (for names built at
    run time; static names are written out as results/<phase>/<part>/<file>).
"""
import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

for _top in ("tools", "calc"):   # calc first on sys.path
    for _d in sorted(glob.glob(os.path.join(ROOT, _top, "**", ""), recursive=True), reverse=True):
        _d = os.path.normpath(_d)
        if "__pycache__" not in _d and _d not in sys.path:
            sys.path.insert(0, _d)


def res(name):
    """Path of results/**/<name>; raises if it does not exist or is not unique."""
    hits = glob.glob(os.path.join(ROOT, "results", "**", name), recursive=True)
    if len(hits) != 1:
        raise FileNotFoundError(f"results/**/{name}: {len(hits)} matches (expected 1)")
    return hits[0]


def dump(obj, path):
    """Write JSON through a temp file + os.replace, so another agent reading it never sees a half-written file."""
    tmp = f"{path}.{os.getpid()}.tmp"
    with open(tmp, "w") as f:
        json.dump(obj, f, indent=1, default=float)
    os.replace(tmp, path)


def has_res(name):
    """True if results/**/<name> exists."""
    return bool(glob.glob(os.path.join(ROOT, "results", "**", name), recursive=True))


def refs_missing(stored, *files):
    """True (after printing why) when a third-party input, not in the public release, is absent: the stored result stays."""
    missing = [f for f in files if not os.path.exists(os.path.join(ROOT, f))]
    if missing:
        print(f"{missing[0]} not found: keeping stored {stored}")
    return bool(missing)


def need_refs(stored, *files):
    """Exit 0 when refs_missing()."""
    if refs_missing(stored, *files):
        sys.exit(0)
