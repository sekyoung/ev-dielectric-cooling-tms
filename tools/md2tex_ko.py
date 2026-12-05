"""Convert the Korean team brief (simple Markdown) to a XeLaTeX/kotex document.
Handles: '# ' title, '## ' sections, paragraphs, '- ' bullets (2-space nesting), '1. ' lists, '|' tables, **bold**,
and figure lines '![caption](path)'. Nothing else.
Usage: .venv/bin/python tools/md2tex_ko.py <in.md> <out.tex>
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import re
import sys

PRE = r"""\documentclass[10pt,a4paper]{article}
\usepackage{kotex}
\setmainfont{Noto Sans CJK KR}
\setmainhangulfont{Noto Sans CJK KR}
\usepackage[margin=20mm]{geometry}
\usepackage{graphicx,booktabs,tabularx,float,enumitem,xcolor}
\usepackage[font=small]{caption}
\setlength{\parindent}{0pt}\setlength{\parskip}{5pt}
\linespread{1.25}
\setlist{itemsep=1pt,topsep=2pt}
\renewcommand{\arraystretch}{1.25}
\graphicspath{{../../../}}
\begin{document}
"""


def esc(s):
    s = s.replace("\\", r"\textbackslash{}")
    for a, b in (("&", r"\&"), ("%", r"\%"), ("#", r"\#"), ("_", r"\_"), ("$", r"\$")):
        s = s.replace(a, b)
    s = s.replace("Si₃N₄", r"Si\textsubscript{3}N\textsubscript{4}").replace("~", r"\textasciitilde{}")
    return re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", s)


def table(rows):
    cells = [[esc(c.strip()) for c in r.strip().strip("|").split("|")] for r in rows if not re.match(r"^\|[-\s|:]+\|$", r.strip())]
    n = len(cells[0])
    spec = "l" + "X" * (n - 1) if n > 2 else "lX"
    out = [r"\begin{center}\small\begin{tabularx}{\textwidth}{" + spec + "}", r"\toprule",
           " & ".join(r"\textbf{" + c + "}" for c in cells[0]) + r" \\", r"\midrule"]
    out += [" & ".join(r) + r" \\" for r in cells[1:]]
    return out + [r"\bottomrule", r"\end{tabularx}\end{center}"]


def convert(md):
    out, lines, i, stack = [PRE], md.splitlines(), 0, []

    def close_lists(level=0):
        while len(stack) > level:
            out.append(r"\end{" + stack.pop() + "}")

    while i < len(lines):
        l = lines[i]
        if l.startswith("|"):
            close_lists()
            j = i
            while j < len(lines) and lines[j].startswith("|"):
                j += 1
            out += table(lines[i:j])
            i = j
            continue
        m = re.match(r"^(\s*)(- |\d+\. )(.*)", l)
        if m:
            level = len(m.group(1)) // 2 + 1
            kind = "itemize" if m.group(2) == "- " else "enumerate"
            close_lists(level)
            if len(stack) < level:
                out.append(r"\begin{" + kind + "}")
                stack.append(kind)
            out.append(r"\item " + esc(m.group(3)))
            i += 1
            continue
        close_lists()
        f = re.match(r"^!\[(.*)\]\((.*)\)", l)
        if l.startswith("# "):
            out.append(r"{\LARGE\bfseries " + esc(l[2:]) + r"\par}\vspace{2pt}")
        elif l.startswith("## "):
            out.append(r"\section*{" + esc(l[3:]) + "}")
        elif f:
            out.append(r"\begin{figure}[H]\centering\includegraphics[width=0.92\textwidth]{" + f.group(2) + r"}"
                       + r"\caption*{" + esc(f.group(1)) + r"}\end{figure}")
        elif l.strip():
            out.append(esc(l))
        else:
            out.append("")
        i += 1
    close_lists()
    return "\n".join(out) + "\n\\end{document}\n"


if __name__ == "__main__":
    open(sys.argv[2], "w").write(convert(open(sys.argv[1], encoding="utf-8").read()))
