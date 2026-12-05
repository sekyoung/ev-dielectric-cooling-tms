"""Layout check for slide PDFs: flags text that overlaps other text (e.g. an equation running into a table), text that
comes within 2 pt of the footline (e.g. a long footnote) and text outside the page.
Known false positive: an inline \\int is extracted as the letter 'R' with a tall box and may "overlap" the line above;
such pairs (an 'R' more than 1.2x taller than the other word) are skipped.
Uses poppler's `pdftotext -bbox-layout` word boxes. Images are not checked (look at the rendered pages for those).
Usage: .venv/bin/python tools/check_pdf_layout.py a.pdf [b.pdf ...]   (exit code 1 if anything is flagged)
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import re
import subprocess
import sys

WORD = re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>')
ALNUM = re.compile(r"[0-9A-Za-z가-힣]")
PAGE = re.compile(r'<page width="([\d.]+)" height="([\d.]+)">(.*?)</page>', re.S)


def check(pdf):
    xml = subprocess.run(["pdftotext", "-bbox-layout", pdf, "-"], capture_output=True, text=True, check=True).stdout
    issues = []
    for n, (W, H, body) in enumerate(PAGE.findall(xml), 1):
        W, H = float(W), float(H)
        words = [(float(a), float(b), float(c), float(d), t) for a, b, c, d, t in WORD.findall(body)]
        for x0, y0, x1, y1, t in words:
            if x0 < -0.5 or y0 < -0.5 or x1 > W + 0.5 or y1 > H + 0.5:
                issues.append(f"p{n}: outside page: {t!r}")
        if words:                                         # footline = the lowest text line; nothing may come within 2 pt of it
            ymax0 = max(w[1] for w in words)
            foot = [w for w in words if w[1] > ymax0 - 1.0]
            top = min(w[1] for w in foot)
            for w in words:
                if w not in foot and w[3] > top - 2.0:
                    issues.append(f"p{n}: touches footline: {w[4]!r}")
        for i in range(len(words)):
            a = words[i]
            for b in words[i + 1:]:
                ix = min(a[2], b[2]) - max(a[0], b[0])
                iy = min(a[3], b[3]) - max(a[1], b[1])
                if ix <= 0.3 or iy <= 0.3:
                    continue
                if not (ALNUM.search(a[4]) and ALNUM.search(b[4])):
                    continue                      # math pieces: braces, bars, primes, radicals
                ha, hb = a[3] - a[1], b[3] - b[1]
                if min(ha, hb) < 0.6 * max(ha, hb):
                    continue                      # sub/superscript against its base
                if any(w[4] == "R" and (w[3] - w[1]) > 1.2 * (o[3] - o[1]) for w, o in ((a, b), (b, a))):
                    continue                      # known false positive: inline \int extracted as a tall 'R'
                small = min((a[2] - a[0]) * (a[3] - a[1]), (b[2] - b[0]) * (b[3] - b[1]))
                if ix * iy > 0.25 * small:
                    issues.append(f"p{n}: overlap {a[4]!r} / {b[4]!r} at y={a[1]:.0f}")
    return issues


if __name__ == "__main__":
    bad = 0
    for pdf in sys.argv[1:]:
        iss = check(pdf)
        print(f"{pdf}: {len(iss)} issue(s)")
        for i in iss[:60]:
            print("  " + i)
        bad += len(iss)
    sys.exit(1 if bad else 0)
