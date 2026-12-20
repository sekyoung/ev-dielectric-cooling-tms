"""Compare the result JSONs in the working tree with the committed ones (git HEAD), after run_all.sh or a notebook.
Per changed file: the largest relative difference of any number and where it is; values that changed type (a number that
became None, a key or list item that appeared or went away) and deleted files are listed as structural changes.
Usage: .venv/bin/python tools/compare_results.py [--tol 1e-6] [path ...]      (default path: results/)
Exit 1 if a number differs by more than tol, or anything changed structurally.
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702
import argparse
import json
import math
import subprocess
import sys


def diff(a, b, path, num, struct):
    """Walk two JSON values: num gets (rel. difference, path) of every differing number, struct every other change."""
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(a.keys() | b.keys()):
            if k in a and k in b:
                diff(a[k], b[k], f"{path}/{k}", num, struct)
            else:
                struct.append(f"{path}/{k}: {'removed' if k in a else 'added'}")
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            struct.append(f"{path}: {len(a)} -> {len(b)} items")
        for i, (x, y) in enumerate(zip(a, b)):
            diff(x, y, f"{path}[{i}]", num, struct)
    elif all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in (a, b)):
        if a != b and not (math.isnan(a) and math.isnan(b)):
            num.append((abs(a - b) / max(abs(a), abs(b)), path))
    elif a != b:
        struct.append(f"{path}: {str(a)[:40]} -> {str(b)[:40]}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tol", type=float, default=1e-6)
    ap.add_argument("paths", nargs="*", default=["results"])
    a = ap.parse_args()
    git = lambda *c: subprocess.run(["git", "-C", projpaths.ROOT, *c], capture_output=True, text=True, check=True).stdout
    changed = [f for f in git("diff", "--name-only", "HEAD", "--", *a.paths).split("\n") if f.endswith(".json")]
    bad = 0
    for f in changed:
        p = _p.Path(projpaths.ROOT) / f
        if not p.exists():
            print(f"DELETED  {f}"); bad += 1
            continue
        num, struct = [], []
        diff(json.loads(git("show", f"HEAD:{f}")), json.loads(p.read_text()), "", num, struct)
        rel, where = max(num, default=(0.0, ""))
        ok = rel <= a.tol and not struct
        bad += not ok
        print(f"{'ok      ' if ok else 'DIFFERS '} {f}: max rel. difference {rel:.1e}{f' at {where}' if where else ''}"
              + (f", {len(struct)} structural changes, e.g. {struct[0]}" if struct else ""))
    print(f"{len(changed)} result files changed against HEAD, {bad} beyond tol {a.tol:g}"
          + ("" if changed else " (all byte-identical)"))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
