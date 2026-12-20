"""Build the Typst working notes of the report part folders (one .typ per folder) with the typst Python
compiler in .venv (root = repository, so ../../figs paths resolve).
Usage: .venv/bin/python tools/build_notes.py [report/phase<n>/<part>/<file>.typ ...]   (no argument: every report/phase*/*/*.typ)
Every file is tried; failures are listed at the end. Exit 1 only for a failure other than a missing file that the public
release does not redistribute (NOT_PUBLIC: in the public copy the inverter notes lack the CFD gallery, total_design_deprecated
lacks the motor photo; these are reported as skipped).
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702
import glob
import os
import sys

import typst

ROOT = projpaths.ROOT
files = [os.path.abspath(f) for f in sys.argv[1:]] or sorted(glob.glob(os.path.join(ROOT, "report", "phase*", "*", "*.typ")))
NOT_PUBLIC = ("/photos/", "/figs/cfd_cases/", "/figs/crosscheck/", "/figs/external/", "/refs/")   # left out of the public release
failed, skipped = [], []
for typ in files:
    pdf = typ[:-4] + ".pdf"
    try:
        typst.compile(typ, output=pdf, root=ROOT)
    except typst.TypstError as e:
        msg = str(e).splitlines()[0]
        (skipped if "file not found" in msg and any(k in msg for k in NOT_PUBLIC) else failed).append((typ, msg))
        continue
    print("wrote", os.path.relpath(pdf, ROOT), f"({os.path.getsize(pdf) / 1e6:.1f} MB)")
for typ, msg in skipped:
    print("skipped", os.path.relpath(typ, ROOT), "- needs a file not in the public release:", msg.replace(ROOT + os.sep, ""))
for typ, msg in failed:
    print("FAILED ", os.path.relpath(typ, ROOT), "-", msg.replace(ROOT + os.sep, ""))
sys.exit(1 if failed else 0)
