"""Project dependency graph from the sources, for the archify map in manual/map/.

Static scan, no code is run:
  - Python (calc/, tools/, manual/): project imports by bare module name (projpaths puts every calc/ and tools/ folder on
    sys.path), result files read (`res("X.json")`, `results/.../X.json` literals, `open(...)`) and written (`dump(...)`,
    `open(..., "w")`), figures written (.png/.svg/.pdf literals in a script that calls savefig/save/write_image).
  - LaTeX (report/final_report/sections/*.tex): figures included (\\includegraphics) and result files named (\\code{X.json}).
  - Notebooks (manual/notebooks/*.ipynb): walk-through scripts (cell metadata source_file) and result files named.
Names built at run time (`res(n + ".json")`) are not resolved; the map notes them per script.
Output: manual/map/project_graph.json  {nodes: {id: {kind, path, ...}}, edges: [[from, to, kind]], unresolved: {...}}
        manual/map/report_trace.md   per report section: the results and figures it uses and the scripts that make them
        manual/map/report_trace_ko.md  same, Korean headers; sections read from sections_ko/
Usage: .venv/bin/python tools/make_project_map.py
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702
import ast
import json
import re
from pathlib import Path

ROOT = Path(projpaths.ROOT)
PY_DIRS = ("calc", "tools", "manual")
RESULT = re.compile(r"([\w\-]+\.json)")
FIGURE = re.compile(r"([\w\-]+\.(?:png|svg|pdf))")
WRITERS = ("savefig", "write_image", ".save(", "export-svg", "pdftoppm")


def rel(p):
    return str(Path(p).relative_to(ROOT))


def index(pattern, top):
    """basename -> repo-relative path for every file under `top` matching `pattern` (first hit wins on duplicates)."""
    out = {}
    for p in sorted((ROOT / top).rglob(pattern)):
        out.setdefault(p.name, rel(p))
    return out


RESULTS = index("*.json", "results")
FIGS = {**index("*.png", "report"), **index("*.png", "figs")}
MODULES = {p.stem: rel(p) for d in PY_DIRS for p in (ROOT / d).rglob("*.py")}
SOURCES = {p.name: rel(p) for p in sorted((ROOT / "refs").rglob("*")) if p.suffix in (".pdf", ".html")}
# Reads by names built at run time in the live chain.
RUNTIME_READS = {"calc/phase2/component_remodel/component_models.py": [
    "results/phase2/component_remodel/component_models.json", "results/phase1/inverter/cfd_module.json",
    "results/phase1/cooling/radiator_catalogue.json", "results/phase1/battery/batt_manifold_sb2.json",
    "report/phase1/motor/photos/hvh250_map.png"]}

nodes, edges, unresolved = {}, set(), {}


def node(path, kind):
    nodes.setdefault(path, {"kind": kind})
    return path


def strings(tree):
    return [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)]


def written_names(tree):
    """String constants that appear inside dump(...)/savefig(...)/open(..., 'w') calls or in OUT-like assignments."""
    out = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Call):
            f = n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", "")
            mode_w = f == "open" and any(isinstance(a, ast.Constant) and str(a.value).startswith(("w", "a"))
                                         for a in n.args[1:])
            if f in ("dump", "savefig", "write_image", "write_text", "save") or mode_w:
                out |= {s for a in n.args[:1] + n.args[1:2] for s in strings(a)}
        elif isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id.upper().startswith("OUT") for t in n.targets):
            out |= set(strings(n.value))
    return out


strong_draw = set()    # (script, figure) where the file name sits inside a savefig/dump/open-for-write call


def scan_py(path):
    src = path.read_text(errors="replace")
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return
    me = node(rel(path), "script")
    for n in ast.walk(tree):
        names = [a.name.split(".")[0] for a in n.names] if isinstance(n, ast.Import) else \
                [n.module.split(".")[0]] if isinstance(n, ast.ImportFrom) and n.module else []
        for m in names:
            if m in MODULES and MODULES[m] != rel(path) and m != "projpaths":
                edges.add((node(MODULES[m], "script"), me, "imports"))
    wr = " ".join(written_names(tree))
    writes_figs = any(w in src for w in WRITERS)
    for s in strings(tree):
        for name in RESULT.findall(s):
            if name in RESULTS:
                r = node(RESULTS[name], "result")
                own = Path(name).stem.startswith(path.stem)   # convention: a script writes results named after it
                edges.add((me, r, "writes") if name in wr or own else (r, me, "reads"))
        for name in FIGURE.findall(s) + [m + "png" for m in re.findall(r"([\w\-]+\.)$", s)]:   # f"name.{ext}" -> name.png
            if writes_figs and name in FIGS:
                edges.add((me, node(FIGS[name], "figure"), "draws"))
                if name in wr or name.rsplit(".", 1)[0] + "." in wr.replace(".png", ".").replace(".svg", "."):
                    strong_draw.add((me, node(FIGS[name], "figure")))
    for s in strings(tree):
        for name in re.findall(r"([\w\-.]+\.(?:pdf|html))", s):
            if name in SOURCES:
                edges.add((node(SOURCES[name], "source"), me, "fitted from"))
    for r in RUNTIME_READS.get(rel(path), []):
        edges.add((node(r, "result" if r.endswith(".json") else "source"), me, "reads"))
    if re.search(r"res\([^\"')]*\+", src) and rel(path) not in RUNTIME_READS:
        unresolved[rel(path)] = "result names built at run time"


def scan_tex(path):
    src = path.read_text(errors="replace")
    me = node(rel(path), "section")
    for name in re.findall(r"\\includegraphics(?:\[[^]]*\])?\{([^}]+)\}", src):
        base = Path(name).name if Path(name).suffix else Path(name).name + ".png"
        if base in FIGS:
            edges.add((node(FIGS[base], "figure"), me, "shown in"))
    for name in set(RESULT.findall(src.replace("\\_", "_"))):
        if name in RESULTS:
            edges.add((node(RESULTS[name], "result"), me, "cited in"))


def scan_nb(path):
    nb = json.loads(path.read_text())
    me = node(rel(path), "notebook")
    text = ""
    for c in nb["cells"]:
        sf = c.get("metadata", {}).get("source_file")
        if sf:
            edges.add((node(sf, "script"), me, "walked through in"))
        if c["cell_type"] == "code":
            text += "".join(c["source"])
    for name in set(RESULT.findall(text)):
        if name in RESULTS:
            edges.add((node(RESULTS[name], "result"), me, "loaded in"))


for d in PY_DIRS:
    for p in sorted((ROOT / d).rglob("*.py")):
        if "__pycache__" not in p.parts:
            scan_py(p)
# a figure named in a writing call of one script is made by that script; scripts that only read it (savefig elsewhere) drop out
for fig in {f for _, f in strong_draw}:
    edges -= {e for e in edges if e[1] == fig and e[2] == "draws" and (e[0], fig) not in strong_draw}
for p in sorted((ROOT / "report/final_report/sections").glob("*.tex")):
    scan_tex(p)
for p in sorted(q for q in (ROOT / "manual/notebooks").glob("*.ipynb") if not q.stem.endswith("_ko")):   # Korean editions: same cells
    scan_nb(p)

for path, n in nodes.items():
    n["exists"] = (ROOT / path).exists()
    n["area"] = "/".join(Path(path).parts[:3])
graph = {"nodes": nodes, "edges": sorted(edges), "unresolved": unresolved}
assert all(n["exists"] for n in nodes.values()), [p for p, n in nodes.items() if not n["exists"]]
out = ROOT / "manual" / "map" / "project_graph.json"
out.parent.mkdir(exist_ok=True)
projpaths.dump(graph, str(out))
kinds = {}
for n in nodes.values():
    kinds[n["kind"]] = kinds.get(n["kind"], 0) + 1
print(f"{len(nodes)} nodes {kinds}, {len(edges)} edges, {len(unresolved)} scripts with run-time names -> {rel(out)}")


# Korean sections only feed report_trace_ko.md, not project_graph.json (scanned after the graph is written).
for p in sorted((ROOT / "report/final_report/sections_ko").glob("*.tex")):
    scan_tex(p)

# Report trace: section <- result/figure <- producing script (answers "if I change X, which sections go stale?").
maker = {b: a for a, b, k in edges if k in ("writes", "draws")}
EN = ["# Report trace (generated by tools/make_project_map.py; do not edit)", "",
      "For each section of report/final_report: the result files it names and the figures it shows, with the script",
      "that writes each one. A section goes stale when one of these scripts or its inputs changes.", "",
      "| Section | Uses | Made by |", "|---|---|---|"]
KO = ["# 보고서 추적 (tools/make_project_map.py가 생성함, 직접 고치지 말 것)", "",
      "report/final_report의 절마다, 그 절에서 언급하는 결과 파일과 수록한 그림, 이를 만드는 스크립트를 보인다.",
      "이 스크립트나 입력이 바뀌면 해당 절은 최신 내용이 아니게 된다.", "",
      "| 절 | 사용 | 생성 스크립트 |", "|---|---|---|"]
for folder, head, none, out_name in (("sections", EN, "stored / not traced", "report_trace.md"),
                                     ("sections_ko", KO, "저장값 / 추적 안 됨", "report_trace_ko.md")):
    lines = list(head)
    for sec in sorted(p for p, n in nodes.items() if n["kind"] == "section" and f"/{folder}/" in p):
        used = sorted(a for a, b, k in edges if b == sec and k in ("cited in", "shown in"))
        for i, u in enumerate(used):
            lines.append(f"| {Path(sec).stem if i == 0 else ''} | `{Path(u).name}` | {('`' + Path(maker[u]).name + '`') if u in maker else none} |")
    (ROOT / "manual" / "map" / out_name).write_text("\n".join(lines) + "\n")
