import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2])); import projpaths  # noqa: E402
"""Digitise the Concentric 200 Series e-OP flow chart (round-7 chair C1, D111).

Source: refs/datasheets/Concentric_200Series_eOP_Datasheet.pdf p. 1, chart "Flow vs deltaP, Shell Spirax S6 95 [°C]",
curves at 1000-3500 rpm.  The chart is the 7th embedded image of page 1 (`pdfimages -png -f 1 -l 1 <pdf> img` -> img-006.png).
Method: axes calibrated on the gridlines (x 0-6 bar every 0.5, y 0-14 L/min every 0.5, found as full-width dark rows/columns);
each curve's pixels selected by its line colour (nearest of six reference colours, saturated pixels only); the curve's
y is the median pixel row in each column, then a 15-column running median; values are read at 0.6-5.0 bar every 0.2 bar, inside every curve's range.
Writes results/phase2/component_remodel/concentric200_chart.json."""
import subprocess, tempfile
import numpy as np
from PIL import Image

PDF = pathlib.Path(projpaths.ROOT) / "refs/datasheets/Concentric_200Series_eOP_Datasheet.pdf"
# reference line colours (RGB, sampled from the legend markers) for 1000 ... 3500 rpm
COL = {1000: (112, 173, 71), 1500: (112, 48, 160), 2000: (75, 172, 198), 2500: (237, 125, 49), 3000: (157, 195, 230),
       3500: (0, 112, 192)}


def image():
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["pdfimages", "-png", "-f", "1", "-l", "1", str(PDF), f"{d}/img"], check=True)
        return np.asarray(Image.open(f"{d}/img-006.png").convert("RGB")).astype(int)


def grid(a):
    dark = a.sum(2) < 700
    rows = [y for y in range(a.shape[0]) if dark[y].sum() > 400]
    cols = [x for x in range(1, a.shape[1]) if dark[:, x].sum() > 250]
    assert len(rows) == 29 and len(cols) == 13, (len(rows), len(cols))
    return np.polyfit([rows[0], rows[-1]], [14.0, 0.0], 1), np.polyfit([cols[0], cols[-1]], [0.0, 6.0], 1), rows[0], rows[-1]


def main():
    if not PDF.exists():                                   # public release: datasheet not redistributed
        print(f"{PDF.name} not found: keeping the stored concentric200_chart.json")
        return
    a = image()
    fy, fx, top, bot = grid(a)
    sat = (a.max(2) - a.min(2)) > 40
    sat[:top] = sat[bot + 1:] = False                     # plot area only (legend and title outside)
    ref = np.array(list(COL.values()))
    lab = np.argmin(((a[:, :, None, :] - ref[None, None]) ** 2).sum(3), 2)
    dist = np.min(((a[:, :, None, :] - ref[None, None]) ** 2).sum(3), 2)
    ok = sat & (dist < 60 ** 2)
    xs = np.arange(a.shape[1]); bar = np.polyval(fx, xs)
    dp_grid = np.round(np.arange(0.6, 5.01, 0.2), 2)
    out = {}
    for i, rpm in enumerate(COL):
        m = ok & (lab == i)
        cx, cy = [], []
        for x in xs:
            ys = np.nonzero(m[:, x])[0]
            if len(ys) >= 2:
                cx.append(bar[x]); cy.append(np.polyval(fy, np.median(ys)))
        cx, cy = np.array(cx), np.array(cy)
        cy = np.array([np.median(cy[max(0, j - 7):j + 8]) for j in range(len(cy))])   # 15-column median: drops stray pixels
        assert cx.min() < 0.65 and cx.max() > 5.0, (rpm, cx.min(), cx.max())
        out[rpm] = [round(float(np.interp(p, cx, cy)), 3) for p in dp_grid]
    res = dict(source=str(PDF.relative_to(projpaths.ROOT)) + " p.1, chart 'Flow vs deltaP, Shell Spirax S6 95 [°C]'",
               method="gridline-calibrated axes; curve pixels by nearest line colour; median row per column, 15-column running median; read every 0.2 bar", dp_bar=dp_grid.tolist(),
               flow_lpm={str(k): v for k, v in out.items()}, oil="Shell Spirax S6 (ATF) at 95 C")
    projpaths.dump(res, f"{projpaths.ROOT}/results/phase2/component_remodel/concentric200_chart.json")
    for k, v in out.items():
        print(k, v[0], v[7], v[-1])


if __name__ == "__main__":
    main()
