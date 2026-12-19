"""Build manual/manual.pdf from manual/manual.md. Run from the repo root: .venv/bin/python manual/build_manual.py
tools/md2typ.py converts everything except fenced code blocks, so those are cut out here and written as Typst raw blocks.
manual/manual.typ is a build intermediate (not worth committing); manual.pdf is gitignored."""
import re, sys, pathlib
import typst
here = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "tools"))
import md2typ

parts = re.split(r"^```\w*\n(.*?)^```\n", (here / "manual.md").read_text(), flags=re.S | re.M)
typ = '#set page(margin: 2cm)\n#set text(size: 10pt)\n\n'
for k, p in enumerate(parts):          # odd entries are the code blocks
    typ += f"#block(fill: luma(240), inset: 6pt, width: 100%, ```\n{p.rstrip()}\n```)\n\n" if k % 2 else md2typ.convert(p) + "\n\n"
(here / "manual.typ").write_text(typ)
typst.compile(str(here / "manual.typ"), output=str(here / "manual.pdf"))
print("wrote", here / "manual.pdf")
