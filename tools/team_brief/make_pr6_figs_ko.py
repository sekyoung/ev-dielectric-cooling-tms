"""Korean copies of the PR6 main-slide figures (slides 2-11) for PR6_talk_ko.tex: figs/pr6_sXX_*_ko.png.
Runs the English generators (make_pr6_figs.py, make_pr6_hero.py) unchanged, with every drawn string passed through
TR (exact match) and Noto Sans CJK KR as the first font. Strings not in TR stay English (numbers, units, part names).
Run: /home/<user>/Desktop/thermoproject/.venv/bin/python tools/team_brief/make_pr6_figs_ko.py [--harvest]
  --harvest: print every drawn string not yet in TR (to extend the table after an EN figure changes).
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.text as mtext  # noqa: E402
import matplotlib.figure as mfig  # noqa: E402

import make_pr6_figs as M  # noqa: E402
import make_pr6_hero as H  # noqa: E402
from pr6_figs_ko_table import TR  # noqa: E402

plt.rcParams["font.family"] = ["Noto Sans CJK KR", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
HARVEST = "--harvest" in sys.argv
missing = []

_set_text = mtext.Text.set_text


def _tr_set_text(self, s):
    if isinstance(s, str) and s.strip():
        if s in TR:
            s = TR[s]
        elif s not in missing:
            missing.append(s)
    _set_text(self, s)


mtext.Text.set_text = _tr_set_text

_savefig = mfig.Figure.savefig


def _ko_savefig(self, fname, *a, **k):
    if HARVEST:
        return None
    fname = str(fname)
    assert fname.endswith(".png") and "2026_12_16_PR6" in fname, fname
    return _savefig(self, fname[:-4] + "_ko.png", *a, **k)


mfig.Figure.savefig = _ko_savefig

MAIN = [M.make_s02_journey, M.make_s03_fluid, M.make_s04_matrix, M.make_s05_battery, H.make_s06_loop_temp,
        M.make_s07_sankey, M.make_s08_tradeoff, M.make_s09_evidence, M.make_s10_materials, H.make_s11_conclusion]

if __name__ == "__main__":
    for f in MAIN:
        f()
        plt.close("all")
    if HARVEST:
        for s in missing:
            print(repr(s))
    else:
        print(f"{len(missing)} drawn strings kept as-is (not in TR)")
