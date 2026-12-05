"""Convert a project Markdown draft (level 1) to Typst markup (level 2) (2026-11-21; CLAUDE.md: Markdown -> Typst -> LaTeX).

Covers the subset the drafts use: headings (# -> =), **bold** / *italic*, `code`, - and 1. lists, pipe tables, images
followed by a caption paragraph "*Fig. X1. ...* ...", references "Fig. X1" / "Figs. X1/X2" / "Figs. X1–X5", inline $...$
and display $$...$$ LaTeX math (translated to Typst math, see latex2typ). Not a general Markdown converter: check the
output by compiling it (tools/build_notes.py).
Usage: .venv/bin/python tools/md2typ.py in.md [out.typ]     (as a module: convert(md_text, fig_labels={}) -> str)
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import re
import sys

GREEK = {"alpha", "beta", "gamma", "delta", "Delta", "epsilon", "eta", "theta", "lambda", "mu", "nu", "xi", "pi", "rho",
         "sigma", "tau", "phi", "psi", "omega", "Omega", "Gamma", "Lambda", "Phi", "Psi", "Sigma", "Theta"}
SIMPLE = {"approx": "approx", "ge": ">=", "geq": ">=", "le": "<=", "leq": "<=", "times": "times", "Rightarrow": "=>",
          "rightarrow": "->", "to": "->", "dots": "dots", "ldots": "dots", "cdots": "dots.c", "sum": "sum", "propto": "prop",
          "ll": "<<", "gg": ">>", "cdot": "dot", "infty": "infinity", "min": "min", "max": "max", "pm": "plus.minus",
          "qquad": "quad quad", "quad": "quad", ",": "thin", ";": "med", " ": "thin", "!": "", "partial": "partial",
          "circ": "degree", "int": "integral", "neq": "!=", "sim": "tilde.op", "%": "%"}
DROP = {"Big", "big", "Bigg", "bigg", "left", "right", "displaystyle"}


class _P:
    def __init__(self, s):
        self.s, self.i = s, 0

    def peek(self):
        return self.s[self.i] if self.i < len(self.s) else ""

    def group(self):
        """Read a {...} group (returns inner LaTeX) or a single token."""
        while self.peek() == " ":
            self.i += 1
        c = self.peek()
        if c == "{":
            depth, j = 0, self.i
            while j < len(self.s):
                if self.s[j] == "{":
                    depth += 1
                elif self.s[j] == "}":
                    depth -= 1
                    if depth == 0:
                        break
                j += 1
            inner = self.s[self.i + 1:j]
            self.i = j + 1
            return inner
        if c == "\\":
            m = re.match(r"\\([A-Za-z]+|.)", self.s[self.i:])
            self.i += len(m.group(0))
            return m.group(0)
        self.i += 1
        return c


UPRIGHT = {"Re", "Nu", "Pr", "Gr", "Ri", "Ra", "Pe", "St", "Bi", "Fo"}     # dimensionless groups stay upright


def _word(w):
    """A run of letters in math: a dimensionless group stays upright ("Re"); anything else is a product of single
    italic variables (dp -> d p, bs -> b s); a product ending in a group keeps the group (fRe -> f "Re")."""
    if len(w) == 1:
        return w
    if w in UPRIGHT:
        return f' "{w}" '
    for g in UPRIGHT:
        if w.endswith(g) and len(w) > len(g):
            return " " + " ".join(w[:-len(g)]) + f' "{g}" '
    return " " + " ".join(w) + " "


def _script(inner):
    """Sub/superscript content: plain words become quoted text, the rest is converted."""
    if re.fullmatch(r"[A-Za-z0-9,.\- ]+", inner) and len(re.findall(r"[A-Za-z]", inner)) >= 2:
        return '"' + inner + '"'
    conv = latex2typ(inner).strip()
    return conv if re.fullmatch(r"[A-Za-z0-9]", conv) else "(" + conv + ")"


def latex2typ(s):
    """Translate the LaTeX math subset used in the drafts to Typst math."""
    s = s.replace(r"{}^{\circ}", "°").replace(r"^{\circ}", "°").replace(r"^\circ", "°")
    p, out = _P(s), []
    while p.i < len(s):
        c = p.peek()
        if c == "\\":
            m = re.match(r"\\([A-Za-z]+|.)", s[p.i:])
            name = m.group(1)
            p.i += len(m.group(0))
            if name in ("frac", "tfrac", "dfrac"):
                a, b = p.group(), p.group()
                out.append(f" frac({latex2typ(a)}, {latex2typ(b)}) ")
            elif name == "sqrt":
                out.append(f" sqrt({latex2typ(p.group())}) ")
            elif name in ("text", "mathrm", "textrm", "operatorname"):
                out.append(' "' + p.group().replace('"', '\\"') + '" ')
            elif name == "mathbf":
                out.append(f" bold({latex2typ(p.group())}) ")
            elif name in ("bar", "overline"):
                out.append(f" overline({latex2typ(p.group())}) ")
            elif name == "hat":
                out.append(f" hat({latex2typ(p.group())}) ")
            elif name == "dot":
                out.append(f" dot({latex2typ(p.group())}) ")
            elif name == "underbrace":
                a = p.group()
                while p.peek() == " ":
                    p.i += 1
                b = ""
                if p.peek() == "_":
                    p.i += 1
                    b = p.group()
                out.append(f" underbrace({latex2typ(a)}, {latex2typ(b)}) ")
            elif name == "begin":
                env = p.group()
                end = s.index(r"\end{" + env + "}", p.i)
                body = s[p.i:end]
                p.i = end + len(r"\end{" + env + "}")
                rows = [r for r in re.split(r"\\\\", body) if r.strip()]
                out.append(" cases(" + ", ".join(latex2typ(r).replace("&", " & ") for r in rows) + ") ")
            elif name in GREEK:
                out.append(f" {name} ")
            elif name in SIMPLE:
                out.append(f" {SIMPLE[name]} ")
            elif name in DROP:
                pass
            elif name == "\\":
                out.append(" \\ ")
            else:
                raise ValueError(f"latex2typ: unknown command \\{name} in {s!r}")
        elif c in "_^":
            p.i += 1
            out.append(c + _script(p.group()) + " ")                    # space: '(...)' after a script is not a call
        elif c == "{":
            out.append(latex2typ(p.group()))
        elif c.isalpha() and c.isascii():
            m = re.match(r"[A-Za-z]+", s[p.i:])
            w = m.group(0)
            p.i += len(w)
            out.append(_word(w))
        elif c == "/":
            p.i += 1
            out.append(" \\/ ")
        else:
            p.i += 1
            out.append(c)
    return re.sub(r" {2,}", " ", "".join(out))


def _fig_refs(t, fig_labels):
    def lab(x):
        return fig_labels.get(x, "fig-" + x.lower())

    def rep(m):
        items = m.group(2)
        rng = re.fullmatch(r"([A-Z])(\d+)[–-]([A-Z])?(\d+)", items)
        if rng:
            return f"#ref(<{lab(rng.group(1) + rng.group(2))}>) to #ref(<{lab((rng.group(3) or rng.group(1)) + rng.group(4))}>)"
        parts = re.split(r"\s*(?:/|,|and)\s*", items)
        refs = [f"#ref(<{lab(x)}>)" for x in parts if x]
        return refs[0] if len(refs) == 1 else ", ".join(refs[:-1]) + " and " + refs[-1]
    return re.sub(r"\b(Figs?)\.\s*([A-Z]\d+(?:\s*(?:[–/,-]|and)\s*[A-Z]?\d+)*)", rep, t)


def inline(t, fig_labels=None):
    """Convert one line / cell of Markdown text (with inline math and code) to Typst markup."""
    fig_labels = fig_labels or {}
    keep = []

    def stash(m):                                   # protect code and math, so emphasis may span them
        x = m.group(0)
        keep.append(x if x.startswith("`") else "$" + latex2typ(x[1:-1]).strip() + "$")
        return f"\x10{len(keep) - 1}\x11"
    t = re.sub(r"`[^`]*`|\$[^$]+\$", stash, t)
    t = re.sub(r"\*\*(.+?)\*\*", "\x01\\1\x02", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", "\x03\\1\x04", t)
    for ch in "\\#@*_~$":
        t = t.replace(ch, "\\" + ch)
    t = re.sub(r"<(?=[A-Za-z])", r"\\<", t)
    t = t.replace("\x01", "*").replace("\x02", "*").replace("\x03", "_").replace("\x04", "_")
    t = _fig_refs(t, fig_labels)
    return re.sub(r"\x10(\d+)\x11", lambda m: keep[int(m.group(1))], t)


def _join_paragraphs(lines):
    """Join soft-wrapped paragraph and list-item lines, so emphasis that wraps across a line break is kept."""
    out, inmath = [], False
    block = re.compile(r"\s*(#|\||\$\$|!\[|- |\d+\. )")
    for ln in lines:
        if ln.count("$$") % 2 == 1:                     # opens or closes a multi-line display equation
            inmath = not inmath
            out.append(ln)
            continue
        if inmath or "$$" in ln:
            out.append(ln)
            continue
        prev = out[-1] if out else ""
        if (not inmath and ln.strip() and not block.match(ln) and prev.strip() and not prev.lstrip().startswith(("#", "|", "$$", "!["))
                and not prev.rstrip().endswith("$$")):
            out[-1] = prev.rstrip() + " " + ln.strip()
        else:
            out.append(ln)
    return out


def convert(md, fig_labels=None, skip_figs=()):
    """Markdown text -> Typst markup. fig_labels maps draft figure ids (e.g. 'S1') to existing Typst labels;
    skip_figs lists draft figure ids whose image block is dropped (already present in the Typst file)."""
    fig_labels = fig_labels or {}
    lines, out, i = _join_paragraphs(md.split("\n")), [], 0
    while i < len(lines):
        ln = lines[i]
        if ln.strip().startswith("$$"):                                  # display math (may span lines)
            buf = ln.strip()[2:]
            while not buf.rstrip().endswith("$$"):
                i += 1
                buf += "\n" + lines[i]
            out.append("$ " + latex2typ(buf.rstrip()[:-2].replace("\n", " ")).strip() + " $")
            i += 1
            continue
        m = re.match(r"(#+)\s+(.*)", ln)
        if m:
            out.append("=" * len(m.group(1)) + " " + inline(m.group(2), fig_labels))
            i += 1
            continue
        if ln.startswith("|"):                                           # pipe table
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                if not re.fullmatch(r"\|[\s:|-]+\|?", lines[i].strip()):
                    rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            n = max(len(r) for r in rows)
            cells = ", ".join("[" + inline(c, fig_labels) + "]" for r in rows for c in r + [""] * (n - len(r)))
            out.append(f"#table(columns: {n},\n  {cells},\n)")
            continue
        m = re.match(r"!\[([^\]]*)\]\(([^)]+)\)", ln.strip())
        if m:                                                            # figure + caption paragraph
            i += 1
            while i < len(lines) and not lines[i].strip():
                i += 1
            cap = []
            while i < len(lines) and lines[i].strip():
                cap.append(lines[i])
                i += 1
            cap = " ".join(x.strip() for x in cap)
            fm = re.match(r"\*Fig\.\s*([A-Z]\d+)\.\s*(.*)", cap)
            fid, captxt = (fm.group(1), fm.group(2)) if fm else (None, cap)
            captxt = captxt.replace("*", "", 1) if fm else captxt                        # drop the closing italic marker
            if fid in skip_figs:
                continue
            label = f" <{fig_labels.get(fid, 'fig-' + fid.lower())}>" if fid else ""
            out.append(f'#figure(image("{m.group(2)}", width: 100%),\n  caption: [{inline(captxt, fig_labels)}],\n){label}')
            continue
        lm = re.match(r"(\s*)(- |\d+\. )(.*)", ln)
        if lm:
            out.append(lm.group(1) + lm.group(2) + inline(lm.group(3), fig_labels))
        else:
            out.append(inline(ln, fig_labels))
        i += 1
    return "\n".join(out)


if __name__ == "__main__":
    src = open(sys.argv[1]).read()
    typ = convert(src)
    if len(sys.argv) > 2:
        open(sys.argv[2], "w").write(typ)
    else:
        print(typ)
