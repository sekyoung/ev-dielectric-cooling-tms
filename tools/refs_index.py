"""Index of refs/: where each paper or datasheet is used, so refs_priority.md stays complete (user 12-02).

For every file in refs/ and refs/datasheets/ (pdf, html) it counts mentions of the file stem and citations of its
bibliography keys (Hayagriva *.yml whose `note` names the refs/ file; cited as #cite(<key>) or @key) in four areas:
  shared   report/phase2/**, report/phase1/<part>/** (not *_deprecated), report/README.md   -> the documents we share
  code     calc/**/*.py, tools/**/*.py
  deprec   report/phase1/*_deprecated/**, report/team_brief/**, report/phase1/README.md     -> records not shared
  listed   refs_priority.md
and flags files that are not listed, listed but missing, or used nowhere.  A second, approximate count ("alias") matches the
way the notes usually name a source: "Surname 2024" / "Surname et al. 2024" / "Surname (2024)" for papers, the model number
(a token with letters and digits, e.g. CAB400M12XM3, CWA400, B427) for datasheets.  Name matches in deprecated records count toward "deprec".
Run: .venv/bin/python tools/refs_index.py [--all]   (default prints only the flagged files and a summary)
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import glob
import os
import re
import sys

ROOT = projpaths.ROOT


def files_of(patterns):
    out = []
    for p in patterns:
        out += glob.glob(os.path.join(ROOT, p), recursive=True)
    return sorted(set(out))


def area_of(path):
    rel = os.path.relpath(path, ROOT)
    if rel.startswith(("calc/", "tools/")):
        return "code"
    if "_deprecated" in rel or rel.startswith("report/team_brief/") or rel == "report/phase1/README.md":   # README = paper-history log
        return "deprec"
    return "shared"


def aliases(stem):
    base = stem.split("/")[-1]
    if stem.startswith("datasheets/"):
        toks = [t for t in re.split(r"[_\-]", base) if len(t) >= 4 and re.search(r"\d", t) and re.search(r"[A-Za-z]", t)
                and not re.fullmatch(r"\d{4}|rev\d+|E\d+|\d+[A-Za-z]{0,2}", t)]
        return [re.escape(t) for t in toks]
    m = re.match(r"([A-Za-z]+)[A-Za-z\-]*_(\d{4})_", base)
    if not m:
        return []
    a, y = m.group(1), m.group(2)
    return [rf"{a}[\w\-]*(?: et al\.?)?,? \(?{y}", rf"{a} & \w+,? \(?{y}"]   # [\w-]*: "Kaur-Singh 2021"


def main(show_all=False):
    refs = [f for f in files_of(["refs/*", "refs/datasheets/*"]) if f.endswith((".pdf", ".html"))]
    stems = {os.path.relpath(f, os.path.join(ROOT, "refs"))[:-len(os.path.splitext(f)[1])]: f for f in refs}
    texts = {f: open(f, errors="ignore").read() for f in
             files_of(["report/**/*.typ", "report/**/*.md", "report/**/*.tex", "calc/**/*.py", "tools/**/*.py"])
             if os.path.basename(f) != "refs_index.py"}
    keys = {}                                                   # bib key -> stem
    for y in files_of(["report/**/*.yml"]):
        cur = None
        for line in open(y, errors="ignore"):
            m = re.match(r"^([A-Za-z0-9_\-:]+):\s*$", line)
            if m:
                cur = m.group(1)
            for s in re.findall(r"refs/((?:datasheets/)?[^\s\"';,)]+)\.(?:pdf|html)", line):
                if cur and s in stems:
                    keys.setdefault(cur, set()).add(s)
    listing = open(os.path.join(ROOT, "refs_priority.md"), errors="ignore").read()
    rows = []
    for s in stems:
        base = s.split("/")[-1]
        cnt = dict(shared=0, code=0, deprec=0)
        al = aliases(s)
        alias = 0
        for f, t in texts.items():
            a_n = sum(len(re.findall(a, t)) for a in al)
            n = t.count(base) + (a_n if area_of(f) == "deprec" else 0)
            alias += a_n if area_of(f) != "deprec" else 0
            n += sum(len(re.findall(rf"(#cite\(<{re.escape(k)}>\)|@{re.escape(k)}\b)", t)) for k, v in keys.items() if s in v)
            cnt[area_of(f)] += n
        rows.append(dict(stem=s, listed=base in listing, alias=alias, **cnt))
    listed_names = set(re.findall(r"((?:datasheets/)?[A-Z][A-Za-z0-9\-]+_\d{4}_[A-Za-z0-9_\-\.]+|datasheets/[A-Za-z0-9_\-\.]+)", listing))
    missing = sorted(n for n in listed_names if n.split("/")[-1] not in {r["stem"].split("/")[-1] for r in rows})
    for r in rows:
        r["flag"] = "; ".join(x for x, c in (("NOT LISTED", not r["listed"]),
                                             ("used nowhere", r["shared"] + r["code"] + r["deprec"] + r["alias"] == 0),
                                             ("only in deprecated records", r["shared"] + r["code"] + r["alias"] == 0 and r["deprec"] > 0)) if c)
    print(f"{len(rows)} files in refs/; {sum(r['listed'] for r in rows)} listed in refs_priority.md")
    print(f"{'file':72s} {'shared':>6s} {'code':>5s} {'alias':>5s} {'deprec':>6s}  flag")
    for r in sorted(rows, key=lambda r: (-(r["shared"] + r["code"] + r["alias"]), r["stem"])):
        if show_all or r["flag"]:
            print(f"{r['stem'][:72]:72s} {r['shared']:6d} {r['code']:5d} {r['alias']:5d} {r['deprec']:6d}  {r['flag']}")
    if missing:
        print("listed in refs_priority.md but not in refs/: " + ", ".join(missing))
    return rows


if __name__ == "__main__":
    main("--all" in sys.argv)
