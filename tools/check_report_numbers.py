"""Check the key numbers of the final report against the result JSON they come from.

Registry: report/final_report/numbers.toml, one [[n]] entry per number:
  id     = "sizing.W_aux"                     unique name
  json   = "loop_model.json"                  result file (found anywhere under results/)
  path   = "best.peak_40.W_aux"               dotted key path; list items by index ("cases.0.T")
  scale  = 0.001                              optional factor (W -> kW, fraction -> %)
  offset = 0.0                                optional, added after scale (e.g. 150 - T for a margin: scale=-1, offset=150)
  digits = 2                                  decimals as printed in the report
  files  = ["00_abstract", "15_conclusion"]   section stems; checked in sections/ (EN) and sections_ko/ (KO)
  ko     = false                              optional: skip the Korean edition for this entry
  near    = "T_j"                             required when the printed text has <= 2 significant digits (such a number
                                              occurs by accident): a short literal (or a list of alternatives) that must
                                              occur within 80 characters of the number in every listed file
  near_ko = "모터 출구"                        optional: `near` for the Korean edition when the literal is language-bound
Two checks per entry: (1) the JSON value rounds to the printed text, (2) that text still appears in every listed
file (as a whole number: not part of a longer number, and next to `near` if given). A failure names the entry, the JSON
value and the file.
Usage: .venv/bin/python tools/check_report_numbers.py [registry]   (exit 1 on any failure)
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(projpaths.ROOT)
REPORT = ROOT / "report" / "final_report"


def lookup(data, path):
    for key in path.split("."):
        data = data[int(key)] if isinstance(data, list) else data[key]
    return data


NEAR = 80      # characters before and after the number in which `near` must occur


def sig_digits(text):
    """Significant digits of a printed number: leading zeros never count, trailing zeros of an integer neither ("100" -> 1)."""
    d = text.lstrip("-").replace(".", "").lstrip("0")
    return len(d if "." in text else d.rstrip("0"))


def present(text, src, near=None):
    """`text` appears in `src` as a whole number, and (if given) with `near` within NEAR characters of it."""
    near = [near] if isinstance(near, str) else near
    return any(near is None or any(n in src[max(0, m.start() - NEAR):m.end() + NEAR] for n in near)
               for m in re.finditer(r"(?<![\d.])" + re.escape(text) + r"(?![\d]|\.\d)", src))


def check(registry):
    entries = tomllib.loads(Path(registry).read_text())["n"]
    ids = [e["id"] for e in entries]
    assert len(ids) == len(set(ids)), "duplicate ids in the registry"
    cache, fails = {}, []
    for e in entries:
        if e["json"] not in cache:
            cache[e["json"]] = json.load(open(projpaths.res(e["json"])))
        try:
            v = lookup(cache[e["json"]], e["path"]) * e.get("scale", 1) + e.get("offset", 0)
        except (KeyError, IndexError, TypeError) as err:
            fails.append(f"{e['id']}: {e['json']}:{e['path']} not found ({err!r})")
            continue
        text = f"{v:.{e['digits']}f}"
        if sig_digits(text) <= 2 and "near" not in e:
            fails.append(f"{e['id']}: prints {text} (<= 2 significant digits): add a `near` field to the registry entry")
            continue
        for stem in e["files"]:
            for folder in [d for d in ("sections",) + (("sections_ko",) if e.get("ko", True) else ()) if (REPORT / d).is_dir()]:   # a language branch of the public repo has one
                f = REPORT / folder / f"{stem}.tex"
                near = e.get("near_ko", e.get("near")) if folder == "sections_ko" else e.get("near")
                if not present(text, f.read_text(), near):
                    fails.append(f"{e['id']}: JSON gives {text} ({e['json']}:{e['path']}), not found"
                                 + (f" within {NEAR} characters of {near!r}" if near else "") + f" in {folder}/{stem}.tex")
    return len(entries), fails


if __name__ == "__main__":
    n, fails = check(sys.argv[1] if len(sys.argv) > 1 else REPORT / "numbers.toml")
    for f in fails:
        print("STALE", f)
    print(f"{n} numbers checked, {len(fails)} failures")
    sys.exit(1 if fails else 0)
