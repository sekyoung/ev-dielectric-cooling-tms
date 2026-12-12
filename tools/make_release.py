import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "calc")); import projpaths  # noqa: E402,E401
"""Build the two release folders from the committed tree (user, 2026-12-04, step 4):
  ~/Desktop/thermoproject_release/private/  every tracked file (papers, datasheets, notes, records) + the built report PDFs
  ~/Desktop/thermoproject_release/public/   the same minus third-party material and internal records, student IDs removed from
                                            the title block, MIT (code) + CC BY 4.0 (report, own figures) licences; the report
                                            PDFs are rebuilt there so they carry no IDs.
Third-party material left out of public/: papers and datasheets (refs/), their text conversions (md/), the course brief,
paper/datasheet figure crops and product photos, team meeting decks and spreadsheets.  CFD solver logs and post-processing
fields are left out for size only (case set-ups stay; the values used are in results/); private/ keeps them.  The list of left-out files goes to
public/THIRD_PARTY.md so a reader knows what to fetch (scripts that read a datasheet, e.g. digitise_concentric200.py, need it).
Run: .venv/bin/python tools/make_release.py [--no-build]"""
import fnmatch, os, re, shutil, subprocess

ROOT = pathlib.Path(projpaths.ROOT)
OUT = pathlib.Path.home() / "Desktop" / "thermoproject_release"
BUILT = ["report/final_report/report.pdf", "report/final_report/report_ko.pdf"]          # untracked build outputs (private copy)
PUBLIC_EXCLUDE = [
    "refs/*", "md/*", "hsystemdesign_finalterm.pdf", "literature_summary.pdf",           # papers, conversions, course brief
    "figs/external/*", "*/photos/*", "report/phase1/inverter/figs/crosscheck/*",         # third-party figure crops, photos
    "report/team_brief/*", "figs/team_brief/*", "report/phase1/inverter_deprecated/*",  # meeting decks, xlsx, old record with IDs
    "CLAUDE.md", "GEMINI.md", "log.md", "log_archive.md", "todo.md", "request.md",      # agent / internal records
    "report/final_report/review_*.md", "report/final_report/candidates_*.md", "report/final_report/overview.md", "report/final_report/instruction.md", "tools/release_README_public.md",              # internal reviews; README template
    "cfd/*/log.*", "cfd/*/postProcessing/*", "cfd/*.vtk", "cfd/*.raw",                  # solver logs and fields: size only;
]                                                                                        # results/ holds the post-processed values
ID_RE = re.compile(r"\(C\d{6}\)")                                                       # student IDs in the title block
MIT = """MIT License\n\nCopyright (c) 2026 {who}\n\nPermission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:\n\nThe above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.\n\nTHE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.\n"""
LICENSE_MD = """# Licences

- Code (`calc/`, `tools/`, `cfd/` case scripts): MIT, see `LICENSE`.
- Report text and our own figures (`report/`, `figs/`, `results/`): Creative Commons Attribution 4.0 International
  (CC BY 4.0, https://creativecommons.org/licenses/by/4.0/).
- Third-party papers, datasheets, photos and figure crops are not included; see `THIRD_PARTY.md`.
"""


def tracked():
    out = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z"], capture_output=True, check=True).stdout
    return [p for p in out.decode().split("\0") if p]


GALLERY = "report/phase1/inverter/figs/cfd_cases/"                                     # CFD trial gallery (~60 MB): public keeps
USED = set(re.findall(r"includegraphics(?:\[[^]]*\])?\{([^}]*)\}",                    # only the images the report includes
                      "".join(f.read_text() for f in (ROOT / "report/final_report").rglob("*.tex"))))


def excluded(p):
    if p.startswith(GALLERY) and not any(p.endswith(u) or p.endswith(u + ".png") for u in USED):
        return True
    return any(fnmatch.fnmatch(p, pat) for pat in PUBLIC_EXCLUDE)


def copy(files, dst):
    for old in (dst.iterdir() if dst.exists() else []):                                  # keep the publish repo's .git
        if old.name != ".git":
            shutil.rmtree(old) if old.is_dir() else old.unlink()
    for p in files:
        src = ROOT / p
        if src.is_file():
            (dst / p).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst / p)


def build(dst):
    d = dst / "report/final_report"
    for tex in ("report.tex", "report_ko.tex"):
        if (d / tex).exists():
            subprocess.run(["latexmk", "-xelatex", "-quiet", tex], cwd=d, capture_output=True)
            for junk in d.glob(tex[:-4] + ".*"):
                if junk.suffix not in (".tex", ".pdf"):
                    junk.unlink()


def main():
    files = tracked()
    priv = OUT / "private"
    copy(files + [b for b in BUILT if (ROOT / b).exists()], priv)
    pub_files = [p for p in files if not excluded(p)]
    left_out = sorted(set(files) - set(pub_files))
    pub = OUT / "public"
    copy(pub_files, pub)
    for tex in pub.glob("report/final_report/report*.tex"):
        txt = tex.read_text()
        tex.write_text(re.sub(r"% Writing rules: instruction\.md[^\n]*\n", "", ID_RE.sub("", txt).replace(" ,", ",")))
    for f in pub.rglob("*"):                                                             # local paths and logins (private infra)
        if f.is_file() and f.suffix in (".md", ".typ", ".py", ".sh", ".tex"):
            t = f.read_text(errors="ignore")
            u = t.replace("file:///home/sek" "_kim/Desktop/thermoproject/", "../../../").replace("sek" "_kim@jinjuserver", "<user>@<host>")
            if u != t:
                f.write_text(u)
    names = re.search(r"\\author\{[^\\]*\\\\\s*([^\\]*)\\\\", (pub / "report/final_report/report.tex").read_text())
    shutil.copy2(ROOT / "tools/release_README_public.md", pub / "README.md")
    (pub / "LICENSE").write_text(MIT.format(who=names.group(1).strip() if names else "the authors"))
    (pub / "LICENSES.md").write_text(LICENSE_MD)
    (pub / "THIRD_PARTY.md").write_text(
        "# Third-party material not included\n\nThese files were used in the project but are not redistributed (copyright of their "
        "owners). Papers and datasheets are cited in `report/final_report/refs.bib`; fetch them from the publisher or vendor "
        "and place them at the same paths to rerun the scripts that read them.\n\n"
        + "\n".join(f"- `{p}`" for p in left_out if p.startswith(("refs/", "hsystem"))) + "\n")
    if "--no-build" not in sys.argv:
        build(pub)
    bad = [p for p in pub.rglob("*") if p.is_file() and ID_RE.search(p.read_text(errors="ignore") if p.suffix in (".tex", ".md", ".typ", ".py") else "")]
    assert not bad, f"student IDs left in public: {bad[:5]}"
    assert not [p for p in pub.rglob("*") if p.is_file() and "sek" "_kim" in p.read_text(errors="ignore")], "login left in public"
    assert not any(excluded(str(p.relative_to(pub))) for p in pub.rglob("*") if p.is_file()), "excluded file in public"
    print(f"private: {len(files)} tracked + built PDFs -> {priv}")
    print(f"public:  {len(pub_files)} files ({len(left_out)} left out) -> {pub}")


if __name__ == "__main__":
    main()
