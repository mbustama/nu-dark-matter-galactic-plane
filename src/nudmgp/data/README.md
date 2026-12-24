# Data shipped with the package

## The results of the paper

- `limits.json`: every limit of the paper, mass by mass. Its entries `how_to_read`, `channels`, `halos`, and
  `telescope_sets` explain its keys. Read it with `nudmgp.limits`, or as plain JSON.
- `published_limits.json`: the published limits drawn in Figs. 1, 8, and 9 of the paper, read from the figures of
  the works named in the file, each at its own confidence level and for its own halo. Cite those works when you use
  these curves.
- `figures/<figure>.json`: the numbers behind each figure of the paper. Each file lists the objects that the
  figure module of the same name draws, with a description of each. `nudmgp.figures.data` reads them back as NumPy
  arrays and pandas tables.

These files are licensed under CC BY 4.0.

## The clumping of dark matter: `clumping_fermi2015_fig1.csv`

**What it is.** The function g(z) = (1 + z)^3 zeta(z) H_0 / H(z) of Eq. (6) of the paper, where zeta(z) is the
factor by which the clumping of dark matter raises the mean rate of annihilation at redshift z. The file holds four
curves, each as rows of `curve, z, value`, for redshifts from 0 to 6:

| Curve | What it is | Name in `nudmgp.extragalactic` |
|---|---|---|
| `PS_min` | lowest extrapolation of the non-linear matter power spectrum; the cautious model of the paper | `"min"` |
| `HM_alpha2` | benchmark halo model | `"hm"` |
| `PS_max` | highest extrapolation of the power spectrum | `"max"` |
| `HM_alpha1.9` | halo model with less substructure | not used |

All are for a smallest halo of 10^-6 solar masses / h.

**Origin.** Figure 1 of M. Ackermann et al. (Fermi-LAT Collaboration), *Limits on dark matter annihilation signals
from the Fermi LAT 4-year measurement of the isotropic gamma-ray background*, JCAP 09 (2015) 008, arXiv:1501.05464.
That work publishes no table of these curves, so the values were read from the figure.

**How it was made.** The curves are drawn in the PDF of the arXiv version 2 as lines between points. The script
`tools/digitize_clumping.py` of this repository reads the coordinates of those points from page 13 of the PDF and
converts them to redshift and value with the tick marks of the figure's own axes. Nothing is read by eye. To make
the file again:

```bash
python tools/digitize_clumping.py 1501.05464v2.pdf src/nudmgp/data/clumping_fermi2015_fig1.csv
```

It needs the program `pdftocairo` (part of Poppler).

**Checksum.** SHA-256 of the file:
`0b4926c84fb48b6ea6281001e7c21dd93b3f07e8693e44935fd3fa59c847e08c`.

**What to cite.** The Fermi-LAT work above; for the curve `PS_min`, also the method that it rests on,
E. Sefusatti, G. Zaharijas, P. D. Serpico, D. Theurel, and M. Gustafsson, Mon. Not. Roy. Astron. Soc. 441, 1861
(2014), arXiv:1401.2117.

## What is not here: HDMSpectra

The neutrino spectra come from HDMSpectra (C. W. Bauer, N. L. Rodd, and B. R. Webber, JHEP 06 (2021) 121,
arXiv:2007.15001). This package ships none of its files. `nudmgp.hdmspectra` downloads its table and its reader
from https://github.com/nickrodd/HDMSpectra the first time a spectrum is computed.
