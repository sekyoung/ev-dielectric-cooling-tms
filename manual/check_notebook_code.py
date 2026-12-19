"""Check that the script walk-throughs in the notebooks are the scripts themselves.

A walk-through is a run of code cells whose metadata holds {"source_file": "<repo path of the .py>"}; read in notebook
order, their code must equal that file line by line (blank lines ignored, so cell boundaries may fall anywhere).
Untagged cells (explanations, set-up such as __file__ / sys.argv, result displays) are not compared.
Run: .venv/bin/python manual/check_notebook_code.py   (exit 1 on any mismatch)
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def lines(text):
    return [l.rstrip() for l in text.splitlines() if l.strip()]


def walkthroughs(nb_path):
    parts = {}
    for c in json.loads(Path(nb_path).read_text())["cells"]:
        f = c.get("metadata", {}).get("source_file")
        if c["cell_type"] == "code" and f:
            parts.setdefault(f, []).append("".join(c["source"]))
    return parts


def check(nb_path):
    bad = []
    for f, cells in walkthroughs(nb_path).items():
        want, got = lines((ROOT / f).read_text()), lines("\n".join(cells))
        if want != got:
            i = next((k for k, (a, b) in enumerate(zip(want, got)) if a != b), min(len(want), len(got)))
            bad.append(f"{Path(nb_path).name}: {f} differs at code line {i + 1}: "
                       f"file {want[i] if i < len(want) else '<end>'!r} / notebook {got[i] if i < len(got) else '<end>'!r}")
    return bad


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        import tempfile
        d = Path(tempfile.mkdtemp()); (d / "s.py").write_text("a = 1\n\n\ndef f():\n    return a\n")
        ROOT = d
        cell = lambda s: {"cell_type": "code", "metadata": {"source_file": "s.py"}, "source": s}
        for src, ok in [(["a = 1\n", "def f():\n    return a"], True), (["a = 1", "def f():\n    return 2"], False)]:
            (d / "n.ipynb").write_text(json.dumps({"cells": [cell(s) for s in src]}))
            assert (check(d / "n.ipynb") == []) == ok
        sys.exit(print("self-test ok"))
    nbs = sorted((ROOT / "manual" / "notebooks").glob("0*.ipynb"))
    problems = [p for nb in nbs for p in check(nb)]
    for nb in nbs:
        for f in walkthroughs(nb):
            print(f"{nb.name}: {f}")
    print("\n".join(problems) or "all walk-throughs identical to their scripts")
    sys.exit(1 if problems else 0)
