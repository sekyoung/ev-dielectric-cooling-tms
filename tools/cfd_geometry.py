"""CFD geometry (STL surfaces) that the case set-ups need but git does not track (cfd/**/triSurface/ is ignored: 1.6 GB).
  manifest   scan every case's snappyHexMeshDict, hash the STLs it names (symlinks followed) -> cfd/geometry.json
  pack OUT   OUT (.tar.xz) with every available redistributable STL; identical files are stored once (hard links)
  restore T  unpack T into cfd/ and check every file against the manifest; T may also be the release asset cfd_logs.tar.xz
             (solver logs and postProcessing/ that the post scripts read; files already present are kept)
  status     one line per case: present / restorable / bypass
check(case) -> (state, message) is what manual/notebooks/cfd_run.py asks before starting a case:
  present     every STL the case needs is in place (or it needs none)
  restorable  missing here, but redistributable: restore from the release asset cfd_geometry.tar.xz
  bypass      missing and not redistributable (or unknown): the case is not run; its stored results are used
The same rule runs in every copy of the repo (private, public, a clone): it depends only on the files present.
Copyright (12-20): every STL is written by our own generator from our design or from dimensions published in a paper;
no third-party CAD or mesh file is read, so all are redistributable with the report (CC BY 4.0). A family set to False
in SOURCES is never packed, and its cases fall back to their stored results.
Run: .venv/bin/python tools/cfd_geometry.py manifest|pack OUT|restore T|status"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702
import hashlib
import json
import os
import re
import shutil
import sys
import tarfile
import tempfile
from pathlib import Path

ROOT = Path(projpaths.ROOT)
CFD = ROOT / "cfd"
MANIFEST = CFD / "geometry.json"
# case-name prefix -> (geometry basis, redistributable); first match wins
SOURCES = [
    ("mod_", "our module design (gyroid / jet / pin / fin variants), cfd_case_module.py", True),
    ("F1", "gyroid of Kemerli et al. 2025 from its published dimensions, cfd_case_F.py", True),
    ("F2", "our gyroid F-2, cfd_case_F.py", True),
    ("G_", "our gyroid F-2 in a paper's envelope, cfd_case_F.py", True),
    ("osman", "pins of Osman 2024 from its published dimensions, cfd_case_osman.py", True),
    ("leekim", "manifold micro-cooler of Lee & Kim 2024 from its published dimensions, cfd_case_leekim.py", True),
    ("you", "gyroid channel of You et al. 2024 from its published dimensions, cfd_case_you.py", True),
    ("A_", "our design A pin bank, cfd_case_A.py / cfd_case_A_cht.py", True),
    ("C1", "our design C1 jet on pins, cfd_case_C1.py", True),
    ("E3", "our design E3 slot flow over pins, cfd_case_E3.py", True),
]
LOGS = re.compile(r"cfd/[^/]+/[^/]+/(?:log\.[^/]+|postProcessing/.+)$")          # members of cfd_logs.tar.xz
GEOM = re.compile(r"([\w.-]+\.(?:stl|obj))\s*\{")


def _cases():
    return sorted(d.parent.parent for d in CFD.glob("*/*/system/snappyHexMeshDict"))


def _needs(d):
    """STL files the case's snappyHexMeshDict names."""
    return sorted(set(GEOM.findall((d / "system" / "snappyHexMeshDict").read_text())))


def _source(name):
    return next(((b, r) for p, b, r in SOURCES if name.startswith(p)), ("unknown", False))


def _sha(f):
    h = hashlib.sha256()
    with open(f, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load():
    return json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}


def check(case_dir):
    """(state, message) for one case folder (cfd/<topic>/<case>)."""
    d = Path(case_dir) if Path(case_dir).is_absolute() else ROOT / case_dir
    rel = os.path.relpath(d, CFD)
    if not (d / "system" / "snappyHexMeshDict").exists():
        return "present", f"{rel}: block mesh only, no STL needed"
    missing = [f for f in _needs(d) if not (d / "constant" / "triSurface" / f).is_file()]
    if not missing:
        return "present", f"{rel}: geometry present"
    e = load().get(rel, {})
    if e.get("redistributable") and all(e.get("files", {}).get(f) for f in missing):
        return "restorable", (f"{rel}: geometry {', '.join(missing)} not here (cfd/**/triSurface is not in git). Download the release asset "
                              f"cfd_geometry.tar.xz and run: .venv/bin/python tools/cfd_geometry.py restore cfd_geometry.tar.xz")
    why = "not redistributable" if e else "not in cfd/geometry.json"
    return "bypass", (f"{rel}: geometry {', '.join(missing)} {why}; the case is not run here. Its stored results are used "
                      "(results/phase1/*/cfd_*.json; postProcessing/ in the private copy).")


def manifest():
    out = {}
    for d in _cases():
        rel = str(d.relative_to(CFD)); basis, redis = _source(d.name)
        files = {f: (_sha(p) if (p := d / "constant" / "triSurface" / f).is_file() else None) for f in _needs(d)}
        out[rel] = {"files": files, "basis": basis, "redistributable": redis}
    MANIFEST.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    n = sum(1 for e in out.values() for h in e["files"].values() if h)
    print(f"{len(out)} cases, {n} STL files hashed, {len({h for e in out.values() for h in e['files'].values() if h})} unique -> {MANIFEST.relative_to(ROOT)}")


def pack(dst):
    first, n = {}, 0
    with tempfile.TemporaryDirectory() as tmp:
        for rel, e in load().items():
            if not e["redistributable"]:
                continue
            for f, h in e["files"].items():
                src = CFD / rel / "constant" / "triSurface" / f
                if not h or not src.is_file():
                    continue
                assert _sha(src) == h, f"{rel}/{f} changed since the manifest: rerun manifest"
                t = Path(tmp) / "cfd" / rel / "constant" / "triSurface" / f
                t.parent.mkdir(parents=True, exist_ok=True)
                os.link(first[h], t) if h in first else shutil.copyfile(src, t)
                first.setdefault(h, t); n += 1
        with tarfile.open(dst, "w:xz", preset=6) as tar:                                    # hard links stored once
            tar.add(Path(tmp) / "cfd", arcname="cfd")
    print(f"{n} STL files ({len(first)} unique) -> {dst} ({Path(dst).stat().st_size / 1e6:.0f} MB)")


def restore(src):
    man, n = load(), 0
    with tarfile.open(src, "r:xz") as tar:
        ms = [m for m in tar.getmembers() if m.isfile() or m.islnk()]
        if ms and all(LOGS.match(m.name) for m in ms):                                   # the solver-output asset
            new = [m for m in ms if not (ROOT / m.name).exists()]
            tar.extractall(ROOT, members=new, filter="data")
            print(f"restored {len(new)} solver log / postProcessing files under cfd/ ({len(ms) - len(new)} already here, kept)")
            return
        for m in tar.getmembers():
            if not (m.isfile() or m.islnk()):
                continue
            rel, f = m.name.removeprefix("cfd/").split("/constant/triSurface/")
            assert man.get(rel, {}).get("files", {}).get(f), f"{m.name}: not in cfd/geometry.json"
        tar.extractall(ROOT, filter="data")
    for rel, e in man.items():
        for f, h in e["files"].items():
            p = CFD / rel / "constant" / "triSurface" / f
            if h and p.is_file():
                assert _sha(p) == h, f"{p}: checksum differs from cfd/geometry.json"; n += 1
    print(f"restored and checked {n} STL files under cfd/")


def status():
    for d in _cases():
        print(check(d)[0].ljust(10), d.relative_to(CFD))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd == "manifest":
        manifest()
    elif cmd == "pack":
        pack(sys.argv[2])
    elif cmd == "restore":
        restore(sys.argv[2])
    else:
        status()
