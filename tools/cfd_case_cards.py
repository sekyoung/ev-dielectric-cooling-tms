"""Case cards of the stored OpenFOAM cases (cfd/{inverter,battery,inverter_deprecated}): set-up tables from the committed files.
A case = a git-tracked directory with system/controlDict. Only tracked text files are read; missing fields stay None / "?".
Without tracked solver logs (public release: they are the cfd_logs.tar.xz asset, untracked once restored) build() returns
the stored results/cfd_case_cards.json and --json does not rewrite it.
  .venv/bin/python tools/cfd_case_cards.py --json            -> results/cfd_case_cards.json
  .venv/bin/python tools/cfd_case_cards.py --md [id|glob ..]  -> Markdown table (id = path below cfd/, e.g. inverter/F2f_c28)
  .venv/bin/python tools/cfd_case_cards.py --check            -> assert-based self-check against the report's mesh table
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702
import argparse
import fnmatch
import json
import re
import subprocess
from collections import defaultdict
from pathlib import Path

ROOT = Path(projpaths.ROOT)
CFD = ROOT / "cfd"
TOPS = ("inverter", "battery", "inverter_deprecated")
FIELDS = ("U", "p_rgh", "p", "T", "k", "epsilon", "omega")


# ---- tolerant OpenFOAM dictionary parser (shortcut: no #calc/#codeStream, $vars resolved one level only) ----
def tokens(text):
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    text = re.sub(r"//[^\n]*", "", text)
    return re.findall(r'"[^"]*"|[{}();]|[^\s{}();"]+', text)


def parse(t, i=0):
    d = {}
    while i < len(t):
        k = t[i]
        if k == "}":
            return d, i + 1
        if k in (";", "(", ")"):
            i += 1
            continue
        if k.startswith("#"):  # #include / #includeEtc "file"
            i += 2
            continue
        i += 1
        if i < len(t) and t[i] == "{":
            d[k.strip('"')], i = parse(t, i + 1)
            continue
        vals, depth = [], 0
        while i < len(t):
            u = t[i]
            if u in ("(", "{"):
                depth += 1
            elif u in (")", "}"):
                if depth == 0:
                    break  # enclosing dict ends without ';'
                depth -= 1
            elif u == ";" and depth == 0:
                i += 1
                break
            vals.append(u)
            i += 1
        d[k.strip('"')] = " ".join(vals)
    return d, i


def load(path):
    try:
        return parse(tokens(Path(path).read_text(errors="replace")))[0]
    except Exception:
        return {}


def find(d, key):
    """First value of `key` anywhere in the nested dict (depth first)."""
    if not isinstance(d, dict):
        return None
    if key in d:
        return d[key]
    for v in d.values():
        r = find(v, key)
        if r is not None:
            return r
    return None


def num(d, key, top=None):
    v = find(d, key)
    if isinstance(v, str) and v.startswith("$") and top is not None:
        v = find(top, v[1:])
    if not isinstance(v, str):
        return None
    try:
        return float(v.split()[-1])  # "constant 4.08e-06" / "uniform 5" -> last token
    except ValueError:
        return v if v and not v.startswith("$") else None


# ---- per-case extraction ----
def tail(path, n=65536):
    with open(path, "rb") as f:
        f.seek(0, 2)
        f.seek(max(0, f.tell() - n))
        return f.read().decode(errors="replace")


def mesh_block(files, case):
    out = {}
    p = case / "system/blockMeshDict"
    if "system/blockMeshDict" in files:
        d = load(p)
        s = d.get("blocks", "")
        blocks = [list(map(int, m)) for m in re.findall(r"hex\s*\([^)]*\)\s*(?:[A-Za-z_]\w*\s*)?\(\s*(\d+)\s+(\d+)\s+(\d+)\s*\)", s)]
        out["blocks"] = blocks
        out["cells_background"] = sum(a * b * c for a, b, c in blocks) or None
        out["graded"] = len(re.findall(r"Grading\s*\(\s*1\s+1\s+1\s*\)", s)) < len(blocks) if blocks else None
        if len(blocks) == 1 and out["graded"] is False:  # uniform single block: cell size from the hex corners
            try:
                v = [tuple(map(float, m)) for m in re.findall(r"\(\s*(-?[\d.eE+-]+)\s+(-?[\d.eE+-]+)\s+(-?[\d.eE+-]+)\s*\)", d["vertices"])]
                h = [int(x) for x in re.search(r"hex\s*\(([^)]*)\)", s).group(1).split()]
                sc = float(d.get("convertToMeters", 1))
                ext = [abs(v[h[j]][ax] - v[h[0]][ax]) * sc for ax, j in ((0, 1), (1, 3), (2, 4))]
                out["dx_mm"] = [round(e / n * 1e3, 4) for e, n in zip(ext, blocks[0])]
            except Exception:
                out["dx_mm"] = None
    if "system/snappyHexMeshDict" in files:
        d = load(case / "system/snappyHexMeshDict")
        cc = d.get("castellatedMeshControls", {})
        out["snappy_surface_levels"] = {k: v.get("level") for k, v in cc.get("refinementSurfaces", {}).items() if isinstance(v, dict)}
        out["snappy_region_levels"] = {k: v.get("levels") for k, v in cc.get("refinementRegions", {}).items() if isinstance(v, dict)}
    return out


def check_mesh(files, case):
    out = {}
    for f in sorted(files, key=lambda f: (not f.endswith("fluid"), f)):
        m = re.fullmatch(r"log\.checkMesh(?:\.(\w+))?", f)
        if not m:
            continue
        txt = (case / f).read_text(errors="replace")
        cells = re.findall(r"^\s*cells:\s+(\d+)", txt, re.M)
        no = re.findall(r"non-orthogonality Max:\s*([\d.eE+-]+)", txt)
        out[m.group(1) or ""] = {"cells": int(cells[-1]) if cells else None,
                                 "max_nonorth": float(no[-1]) if no else None,
                                 "mesh_ok": ("Mesh OK." in txt) if cells else None}
    return out


def bcs(files, case, regions):
    bc, inlet = {}, {}
    for r in regions:
        for zero in ("0.orig", "0"):
            pre = f"{zero}/{r}/" if r else f"{zero}/"
            fs = {f: f[len(pre):] for f in files if f.startswith(pre) and "/" not in f[len(pre):]}
            if fs:
                break
        for path, name in fs.items():
            if name not in FIELDS:
                continue
            bf = load(case / path).get("boundaryField", {})
            bc.setdefault(r, {})[name] = {p: v.get("type") for p, v in bf.items() if isinstance(v, dict)}
            ip = bf.get("inlet")
            if isinstance(ip, dict) and name in ("U", "k", "epsilon", "omega"):
                for key in ("volumetricFlowRate", "massFlowRate", "inletValue", "value"):
                    if key in ip:
                        inlet.setdefault(r, {})[name] = f"{key} {ip[key]}"
                        break
    return bc, inlet


def properties(files, case, regions):
    out = {}
    for r in regions:
        pre = f"constant/{r}/" if r else "constant/"
        d = {}
        for n in ("thermophysicalProperties", "transportProperties"):
            if pre + n in files:
                d.update(load(case / (pre + n)))
        if not d:
            continue
        p = {"kind": find(d, "type"), "rho": num(d, "rho", d), "Cp": num(d, "Cp", d), "mu": num(d, "mu", d), "nu": num(d, "nu", d),
             "Pr": num(d, "Pr", d), "kappa": num(d, "kappa", d)}
        if all(isinstance(p[k], float) for k in ("mu", "Cp", "Pr")):
            p["kappa_from_Pr"] = p["mu"] * p["Cp"] / p["Pr"]  # k = mu*Cp/Pr, derived
        out[r] = {k: v for k, v in p.items() if v is not None}
    return out


def solver(files, case):
    d = load(case / "system/controlDict")
    out = {"application": d.get("application"), "endTime": num(d, "endTime"), "deltaT": num(d, "deltaT")}
    best = None
    for f in files:
        if re.match(r"log\.(cht|flow|solve|\w*Foam)", f):
            t = tail(case / f)
            times = re.findall(r"^Time = (\S+)", t, re.M)
            ex = re.findall(r"ExecutionTime = ([\d.]+) s", t)
            if times:
                key = (float(times[-1]) if re.fullmatch(r"[\d.eE+-]+", times[-1]) else -1, float(ex[-1]) if ex else 0)
                if best is None or key > best[0]:
                    best = (key, f, times[-1], float(ex[-1]) if ex else None)
    if best:
        out.update(log=best[1], last_time=best[2], execution_time_s=best[3])
    return out


def card(cid, files, geom):
    case = CFD / cid
    gaps = []
    sub = {f.split("/")[1] for f in files if f.startswith("constant/") and f.count("/") >= 2 and f.split("/")[1] != "polyMesh"}
    regions = sorted(sub, key=lambda r: (r != "fluid", r)) or [""]
    c = {"id": cid, "regions": [r for r in regions if r]}
    c["mesh"] = mesh_block(files, case)
    cm = check_mesh(files, case)
    if not cm and c["mesh"].get("cells_background") and "system/snappyHexMeshDict" not in files and regions == [""]:
        cm = {"": {"cells": c["mesh"]["cells_background"], "max_nonorth": None, "mesh_ok": None, "source": "blockMeshDict"}}  # single-region blockMesh-only case
    c["checkMesh"] = cm
    c["cells_total"] = sum(v["cells"] for v in cm.values() if v["cells"]) or None
    c["bc"], c["inlet_values"] = bcs(files, case, regions)
    c["props"] = properties(files, case, regions)
    c["solver"] = solver(files, case)
    if cid in geom:
        c["geometry"] = geom[cid]
    for name, ok in (("mesh", c["mesh"]), ("checkMesh", cm), ("bc", c["bc"]), ("props", c["props"]), ("solver_log", c["solver"].get("log"))):
        if not ok:
            gaps.append(name)
    c["gaps"] = gaps
    return c


STORED = ROOT / "results" / "cfd_case_cards.json"


def _ls():
    return subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z", "cfd"], capture_output=True, text=True, check=True).stdout.split("\0")


def logs_tracked(ls=None):
    return any(f.rsplit("/", 1)[-1].startswith("log.") for f in (ls if ls is not None else _ls()))


def build():
    ls = _ls()
    if not logs_tracked(ls):
        print(f"no solver logs tracked under cfd/ (public release): using the stored {STORED.relative_to(ROOT)}")
        return json.loads(STORED.read_text())
    by = defaultdict(set)
    for f in ls:
        parts = f.split("/")
        if len(parts) > 3 and parts[1] in TOPS:
            by["/".join(parts[1:3])].add("/".join(parts[3:]))
    gj = CFD / "geometry.json"
    geom = json.loads(gj.read_text()) if gj.is_file() else {}
    cards = {}
    for cid in sorted(by):
        if "system/controlDict" not in by[cid]:
            continue
        try:
            cards[cid] = card(cid, sorted(by[cid]), geom)
        except Exception as e:  # one bad case must not stop the run
            cards[cid] = {"id": cid, "error": repr(e), "gaps": ["error"]}
    return cards


# ---- Markdown ----
def g(x, f="{:.4g}"):
    return f.format(x) if isinstance(x, (int, float)) else "?"


def md_row(c):
    if "error" in c:
        return f"| {c['id']} | error: {c['error']} |" + " |" * 8
    cm, ms = c["checkMesh"], c["mesh"]
    cells = " / ".join(g(v["cells"] / 1e3, "{:.0f}") if v["cells"] else "?" for v in cm.values()) or "?"
    non = " / ".join(g(v["max_nonorth"], "{:.1f}") for v in cm.values()) or "?"
    res = []
    if ms.get("blocks"):
        res.append("blockMesh " + "+".join("x".join(map(str, b)) for b in ms["blocks"][:3]) + ("…" if len(ms["blocks"]) > 3 else "")
                   + (" graded" if ms.get("graded") else f" dx {ms.get('dx_mm')} mm" if ms.get("dx_mm") else ""))
    if ms.get("snappy_surface_levels"):
        res.append("snappy " + ", ".join(f"{k} {v}" for k, v in ms["snappy_surface_levels"].items()))
    bcs_ = []
    for r, flds in c["bc"].items():
        if "U" in flds or not bcs_:
            for f, pt in flds.items():
                if f in ("U", "T", "p_rgh", "p", "k", "epsilon", "omega"):
                    show = {p: t for p, t in pt.items() if p in ("inlet", "outlet")} or {"*": ",".join(sorted({t for t in pt.values() if t}))}
                    bcs_.append(f"{f}: " + ", ".join(f"{p}={t}" for p, t in show.items()))
            break
    iv = next((v for v in c["inlet_values"].values() if v), {})
    if iv:
        bcs_.append("inlet " + "; ".join(f"{f} {v}" for f, v in iv.items()))
    fl = []
    for r, p in c["props"].items():
        if "kappa" in p and "mu" not in p and "nu" not in p:
            fl.append(f"{r or 'solid'}: κ {g(p['kappa'])}")
        else:
            fl.append(f"{r or 'fluid'}: ρ {g(p.get('rho'))}, Cp {g(p.get('Cp'))}, μ {g(p.get('mu'))}, Pr {g(p.get('Pr'))}")
    s = c["solver"]
    sol = f"{s.get('application') or '?'}, end {g(s.get('endTime'))}, dt {g(s.get('deltaT'))}"
    if s.get("last_time"):
        sol += f"; last {s['last_time']} ({s['log']})"
    rt = f"{s['execution_time_s'] / 3600:.2f} h" if s.get("execution_time_s") else "?"
    row = [c["id"], ",".join(c["regions"]) or "-", cells, non, "; ".join(res) or "?", "; ".join(bcs_) or "?", "; ".join(fl) or "?", sol, rt]
    return "| " + " | ".join(x.replace("|", "/") for x in row) + " |"


def md(cards, pats):
    ids = [i for i in cards if not pats or any(fnmatch.fnmatch(i, p.removeprefix("cfd/")) for p in pats)]
    head = "| case | regions | cells [k] (fluid/solid) | max non-orth [°] | mesh resolution | key BCs | fluid / solid props | solver | run time |\n|" + "---|" * 9
    return "\n".join([head] + [md_row(cards[i]) for i in ids])


def check(cards):
    for cid, cells, nonorth in (("inverter/sungf_q91_re3050_keps", (343, 550), 0.0), ("inverter/F2f_c28", (441, 404), 64.6),
                                ("inverter/you_v0.2_keps_dx06", (1450, 1840), 64.2)):
        cm = cards[cid]["checkMesh"]
        got = (cm["fluid"]["cells"] / 1e3, cm["solid"]["cells"] / 1e3)
        assert all(abs(g_ - c_) / c_ < 0.01 for g_, c_ in zip(got, cells)), (cid, got, cells)  # report rounds (You: 1454/1844 printed 1450/1840)
        assert round(cm["fluid"]["max_nonorth"], 1) == nonorth, (cid, cm["fluid"]["max_nonorth"])
    c = cards["inverter/F2f_c28"]
    assert c["regions"] == ["fluid", "solid"] and abs(c["props"]["fluid"]["rho"] - 793.729) < 1e-6 and c["props"]["solid"]["kappa"] == 383.5
    assert c["bc"]["fluid"]["U"]["inlet"] == "flowRateInletVelocity"
    print("check OK: 3 report mesh rows (cells fluid/solid, max non-orth) + F2f_c28 props/BC match")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--md", nargs="*", metavar="id")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    cards = build()
    if a.json and not logs_tracked():
        print(f"{STORED.relative_to(ROOT)} kept (it is built from tracked solver logs)")
    elif a.json:
        projpaths.dump(cards, str(STORED))
        gap = sum(1 for c in cards.values() if c["gaps"])
        print(f"{len(cards)} cases, {gap} with gaps, {sum('error' in c for c in cards.values())} errors")
    if a.md is not None:
        print(md(cards, a.md))
    if a.check:
        check(cards)
