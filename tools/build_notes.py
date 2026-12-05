"""Build the Typst working notes of the report part folders (one .typ per folder, user rule 11-20) with the typst Python
compiler in .venv (root = repository, so ../../figs paths resolve).
Usage: .venv/bin/python tools/build_notes.py [report/phase<n>/<part>/<file>.typ ...]   (no argument: every report/phase*/*/*.typ)
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import glob
import os
import sys

import typst

ROOT = projpaths.ROOT
files = [os.path.abspath(f) for f in sys.argv[1:]] or sorted(glob.glob(os.path.join(ROOT, "report", "phase*", "*", "*.typ")))
for typ in files:
    pdf = typ[:-4] + ".pdf"
    typst.compile(typ, output=pdf, root=ROOT)
    print("wrote", os.path.relpath(pdf, ROOT), f"({os.path.getsize(pdf) / 1e6:.1f} MB)")
