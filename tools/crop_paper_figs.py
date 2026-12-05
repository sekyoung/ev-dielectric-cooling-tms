"""Crop published figures from refs/*.pdf for the final report's cross-check list (report/final_report, §3.4).

Boxes are (x0, top, x1, bottom) in PDF points, read off a 50-pt grid overlay of each page (2026-11-19) and include the
caption. Rendered at 300 dpi with pdftoppm. These are third-party figures, for the team's cross-check; reuse in the report
needs a credit line (and permission unless the paper is open access).
Output: report/phase1/inverter/figs/crosscheck/<key>.png and index.json (paper, page, figure, box).
Run: .venv/bin/python tools/crop_paper_figs.py [key ...]
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(next(q for q in _p.Path(__file__).resolve().parents if (q / "calc" / "projpaths.py").is_file()) / "calc")); import projpaths  # noqa: E401,E402,E702  (tree 12-02: all calc/ + tools/ folders on sys.path, projpaths.ROOT)
import glob
import json
import os
import subprocess
import sys

ROOT = projpaths.ROOT
OUT = os.path.join(ROOT, "report", "phase1", "inverter", "figs", "crosscheck")

# key: (pdf prefix in refs/, page (1-based), figure label, box in pt)
TARGETS = {
    "kemerli_fig3_module":     ("Kemerli-Moreno_2025", 3, "Fig. 3", (55, 40, 305, 202)),
    "kemerli_fig4_flowconfigs": ("Kemerli-Moreno_2025", 3, "Fig. 4", (55, 624, 556, 746)),
    "kemerli_fig7_nu_re":      ("Kemerli-Moreno_2025", 5, "Fig. 7", (318, 358, 562, 510)),
    "kemerli_fig8_nu_pump":    ("Kemerli-Moreno_2025", 5, "Fig. 8", (308, 580, 562, 746)),
    "leekim_fig1_mmc":         ("Lee-Kim_2024", 3, "Fig. 1", (34, 42, 294, 222)),
    "leekim_fig9_rth_h_pump":  ("Lee-Kim_2024", 9, "Fig. 9", (18, 46, 550, 486)),
    "leekim_fig10_rth_parts":  ("Lee-Kim_2024", 10, "Fig. 10", (34, 46, 294, 514)),
    "osman_fig1_module":       ("Osman_2024_JEP", 2, "Fig. 1", (42, 598, 302, 746)),
    "osman_fig17_unitcell_T":  ("Osman_2024_JEP", 8, "Fig. 17", (54, 530, 306, 742)),
    "osman_fig18_unitcell_R":  ("Osman_2024_JEP", 8, "Fig. 18", (306, 530, 554, 742)),
    "osman_fig22_module_R":    ("Osman_2024_JEP", 10, "Fig. 22", (50, 522, 302, 746)),
    "moreno22_fig4_concept":   ("Moreno_2022_TPEL", 4, "Fig. 4", (294, 60, 558, 298)),
    "moreno22_fig15_fluidA":   ("Moreno_2022_TPEL", 9, "Fig. 15", (14, 60, 302, 340)),
    "moreno22_fig16_fluidB":   ("Moreno_2022_TPEL", 9, "Fig. 16", (14, 348, 302, 618)),
    "sung08_fig4_unitcell":    ("Sung-Mudawar_2008_IJHMT_single", 6, "Fig. 4", (110, 70, 482, 540)),
    "sung08_fig9_tc_vs_re":    ("Sung-Mudawar_2008_IJHMT_single", 9, "Fig. 9", (10, 394, 270, 582)),
    "waye_fig1_heatsink":      ("Waye_2014", 2, "Fig. 1", (308, 260, 567, 438)),
    "waye_fig13_reduction":    ("Waye_2014", 8, "Fig. 13", (306, 146, 562, 352)),
    "jung_fig1_concept":       ("Jung_2019", 3, "Fig. 1", (30, 530, 558, 750)),
    "jung_fig6_T_dp":          ("Jung_2019", 8, "Fig. 6", (18, 62, 550, 286)),
    "jung_fig7_rth":           ("Jung_2019", 8, "Fig. 7", (18, 562, 550, 758)),
}


def main(keys):
    os.makedirs(OUT, exist_ok=True)
    idx_path = os.path.join(OUT, "index.json")
    index = json.load(open(idx_path)) if os.path.exists(idx_path) else {}
    s = 300 / 72.0
    for key in keys:
        pref, pno, label, (x0, t, x1, b) = TARGETS[key]
        pdf = sorted(glob.glob(os.path.join(ROOT, "refs", pref + "*.pdf")))[0]
        subprocess.run(["pdftoppm", "-r", "300", "-png", "-singlefile", "-f", str(pno), "-l", str(pno),
                        "-x", str(int(x0 * s)), "-y", str(int(t * s)), "-W", str(int((x1 - x0) * s)),
                        "-H", str(int((b - t) * s)), pdf, os.path.join(OUT, key)], check=True)
        index[key] = dict(paper=os.path.basename(pdf), page=pno, figure=label, box_pt=[x0, t, x1, b])
        print(f"{key}: {os.path.basename(pdf)[:40]} p{pno} {label}")
    json.dump(index, open(idx_path, "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1:] or list(TARGETS))
