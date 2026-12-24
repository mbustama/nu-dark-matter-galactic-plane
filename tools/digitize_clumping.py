"""Rebuild the clumping table that the package ships, src/nudmgp/data/clumping_fermi2015_fig1.csv.

The table holds the curves of Fig. 1 of the Fermi-LAT Collaboration, JCAP 09 (2015) 008, arXiv:1501.05464: the
quantity (1 + z)^3 zeta(z) H_0 / H(z) against redshift z from 0 to 6, where zeta is the flux multiplier of that
work's Eq. (2.1), for a smallest halo of 1e-6 solar masses / h:

    PS (min), PS (max):  the lowest and highest extrapolations of the non-linear matter power spectrum
    HM, alpha = 2:       the benchmark halo model
    HM, alpha = 1.9:     the same with less substructure

No table of these curves is published, so this script reads them from the figure in the PDF of the arXiv version 2,
where each curve is drawn as lines between points. It takes the coordinates of those points and converts them with
the tick marks of the figure's own axes: z = 0, 1, ..., 6 on the bottom axis, and 1e4, 1e5, 1e6 at the three long
ticks of the left axis.

Usage:
    python tools/digitize_clumping.py 1501.05464v2.pdf src/nudmgp/data/clumping_fermi2015_fig1.csv

It needs the program pdftocairo (part of Poppler).
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

PAGE = 13                                  # of the PDF (the page numbered 9 in the paper)
# How each curve is told apart in the PDF: (number of points, dashed or dotted, colour)
CURVES = {(15, True, "grey"): "PS_min", (25, True, "grey"): "PS_max", (8, False, "red"): "HM_alpha2",
          (8, True, "red"): "HM_alpha1.9"}


def main(pdf, out):
    with tempfile.TemporaryDirectory() as tmp:
        svg = Path(tmp) / "page.svg"
        subprocess.run(["pdftocairo", "-f", str(PAGE), "-l", str(PAGE), "-svg", str(pdf), str(svg)], check=True)
        s = svg.read_text()
    curves, xt, yt = {}, [], []
    for p in re.findall(r"<path[^>]*?/>", s):
        if "matrix(0.938259" not in p:                      # the figure's own coordinate frame
            continue
        d = re.search(r' d="([^"]*)"', p).group(1)
        pts = np.array([(float(a), float(b)) for a, b in re.findall(r"[ML] ([-\d.]+) ([-\d.]+)", d)])
        if len(pts) == 2:
            (x0, y0), (x1, y1) = pts
            if y0 == y1 and abs(x0 - 102.0) < 0.01 and abs(x1 - x0 - 3.9) < 0.05:
                yt.append(y0)                               # long ticks of the left axis: the decades
            if x0 == x1 and abs(abs(y1 - y0) - 3.9) < 0.05 and max(y0, y1) > 248:
                xt.append(x0)                               # long ticks of the bottom axis: z = 0, 1, ..., 6
        elif len(pts) >= 8:
            key = (len(pts), "stroke-dasharray" in p, "red" if "rgb(100%, 0%, 0%)" in p else "grey")
            curves[CURVES[key]] = pts
    xt, yt = sorted(set(np.round(xt, 3))), sorted(set(np.round(yt, 3)))
    assert len(xt) == 7 and len(yt) == 3, (xt, yt)
    z_of = lambda x: (x - xt[0]) / (xt[-1] - xt[0]) * 6.0
    lg_of = lambda y: 6.0 - (y - yt[0]) / (yt[2] - yt[0]) * 2.0
    assert abs(lg_of(yt[1]) - 5.0) < 2e-3 and max(abs(z_of(x) - k) for k, x in enumerate(xt)) < 2e-3
    rows = ["# (1+z)^3 zeta(z) H0/H(z) of Fig. 1 of arXiv:1501.05464v2, from the vector paths of the PDF "
            "(tools/digitize_clumping.py)", "curve,z,value"]
    for name in ("PS_min", "HM_alpha1.9", "HM_alpha2", "PS_max"):
        pts = curves[name]
        z, lg = z_of(pts[:, 0]), lg_of(pts[:, 1])
        keep = z <= 6.0 + 1e-3                               # inside the frame: what the figure shows
        for zz, ll in zip(z[keep], lg[keep]):
            rows.append(f"{name},{zz:.3f},{10 ** ll:.4e}")
        print(name, "z", np.round(z[keep], 2).tolist(), "value", [f"{10 ** v:.3g}" for v in lg[keep]])
    Path(out).write_text("\n".join(rows) + "\n")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
