# Dark matter or the Galactic plane? Present and future high-energy neutrino limits on dark matter decay and annihilation

Code and data for the paper *Dark matter or the Galactic plane? Present and future high-energy neutrino limits on dark matter decay and annihilation*, by Mauricio Bustamante. arXiv: to be added.

<p align="center">
  <img src="figures/fig1_limits.png" width="420" alt="Limits on the lifetime and annihilation cross section of heavy dark matter that decays or annihilates into neutrinos: present limits from IceCube's public events, the projected limits of future telescopes, and the earlier limits of neutrino collaborations.">
</p>

*Limits on heavy dark matter that decays or annihilates into neutrinos (Fig. 1 of the paper).*

Dark matter heavier than about 1 TeV that decays or annihilates would produce high-energy neutrinos. From the halo of
the Milky Way, they would be brightest toward the Galactic Center, where the neutrinos of the Galactic plane are
brightest too. The paper searches for them in IceCube's public showers and tracks, for dark-matter masses between
1 TeV and 10 PeV and for decay and annihilation into neutrinos, tau leptons, or bottom quarks. It models the detector
with public information and includes the systematic uncertainties that IceCube states.
These events already set limits stronger than all published neutrino limits at
every mass tested, typically by an order of magnitude for decay and a few times for annihilation, both into neutrinos
(90% C.L.). Future neutrino telescopes combined would strengthen these limits about threefold, but only if the analysis
fits the neutrinos of the Galactic plane; otherwise, it would report a false detection of dark matter of up to 19
sigma. With the plane fitted, these telescopes could make a 5-sigma discovery of dark matter still allowed by present
limits, at several masses between 1.5 and 500 TeV, and measure its mass to about 5% and its lifetime or cross section
to about 30%.

## What this repository holds

The repository is a Python package, `nudmgp`, with its documentation, tests, and example notebooks.

| What | In the paper | Where |
|---|---|---|
| The dark-matter halo of the Milky Way and its integrals along the line of sight | Eqs. (3), (4), (D1) to (D3) | `nudmgp.halo` |
| The flavors of the neutrinos from the source to Earth | Sec. II.C | `nudmgp.oscillations` |
| The neutrino spectra per annihilation or decay, from HDMSpectra | Sec. II.C | `nudmgp.spectra` |
| The neutrino flux from the halo of the Milky Way | Eqs. (1), (2) | `nudmgp.galactic` |
| The neutrino flux from the rest of the Universe | Eqs. (5), (6) | `nudmgp.extragalactic` |
| The test statistic, its thresholds, and the global significance | Eqs. (9), (10) | `nudmgp.statistics` |
| Every limit of the paper, and the published limits it compares with | Figs. 1, 8, 9 | `nudmgp.limits`, [`src/nudmgp/data/limits.json`](src/nudmgp/data/limits.json) |
| Every figure of the paper, redrawn from its numbers | Figs. 1 to E.1 | `nudmgp.figures` |

The package does not contain the fits of the paper to IceCube's events or the forecasts for future telescopes. They
need the model of the detectors of the earlier paper *Measuring the flavor composition of high-energy neutrinos from
the Milky Way* (arXiv:2611.34797) and were run on a computing cluster. Their results are here: the limits, and the
numbers behind every figure. The documentation gives the provenance and the derivation of every equation of the
paper, including those of the fits.

## Installation

Python 3.10 or later. From the top of this repository:

```bash
pip install .
```

It needs NumPy, SciPy, h5py, and six. For the figures, the tests, the notebooks, or the documentation, add the matching
option:

```bash
pip install ".[plot]"         # matplotlib and pandas; the figures of the paper also need a LaTeX installation
pip install ".[test]"         # pytest
pip install ".[notebooks]"    # what the notebooks need
pip install ".[docs]"         # Sphinx and its extensions
```

**The spectra come from HDMSpectra, which this package does not ship.** The first time a spectrum is needed, the
package downloads the table of HDMSpectra (3.4 MB) and the two Python files that read it from the
[HDMSpectra repository](https://github.com/nickrodd/HDMSpectra), at a fixed commit, checks them against stored
checksums, and keeps them in your cache folder. To work without a connection, set the environment variable
`NUDMGP_HDMSPECTRA` to a clone of that repository. HDMSpectra has the MIT licence; if you use the spectra, cite
C. W. Bauer, N. L. Rodd, and B. R. Webber, JHEP **06** (2021) 121, arXiv:2007.15001. The halo, the mixing, the
statistics, the limits, and the figures need no download.

## A first calculation

```python
import numpy as np
import nudmgp as dm

# Where the signal is on the sky: the integrals along the line of sight, 10 degrees from the Galactic Center
dm.j_factor(10.0)                 # 1.71e23 GeV^2 cm^-5 (annihilation), Eq. (3)
dm.d_factor(10.0)                 # 8.50e22 GeV cm^-2 (decay), Eq. (4)

# Neutrinos left in the line, of the two emitted, for annihilation into nu nubar at 100 TeV (Sec. II.C)
dm.neutrinos_in_line("annihilation", "nu", 1e5)       # 1.40

# Flux of nu_mu + anti-nu_mu from decay into b bbar, for a mass of 100 TeV and a lifetime of 1e28 s,
# 10 degrees from the Galactic Center, Eq. (2)
energy = np.array([1e3, 1e4, 3e4])                    # GeV
dm.galactic.flux("decay", "b", 1e5, energy, psi=10.0, lifetime=1e28)["mu"]    # GeV^-1 cm^-2 s^-1 sr^-1

# The limits of the paper: present limits on the lifetime for decay into nu nubar, at 90% C.L.
mass, lifetime = dm.limits.present("decay", "nu")     # GeV, s
```

## The limits

[`src/nudmgp/data/limits.json`](src/nudmgp/data/limits.json) holds every limit of the paper, mass by mass. For decay, a limit is the lowest
lifetime allowed, $\tau$ in s; for annihilation, the highest velocity-averaged cross section allowed,
$\langle\sigma v\rangle$ in cm$^3$ s$^{-1}$. Masses are in GeV. The limits are one-sided, at 90% and 95% C.L.
($\Delta\chi^2 = 1.64$ and 2.71).

| Key | What it holds |
|---|---|
| `present` | Present limits from IceCube's public showers and tracks, at 90% and 95% C.L., for three halos (NFW, Burkert, Einasto) and six channels |
| `present_expected` | The median and the 68% and 95% bands of the present 95% C.L. limits in 200 pseudo-experiments without dark matter (NFW) |
| `present_inner_slope_free` | Present 95% C.L. limits with the inner slope of the halo left free |
| `projected` | The median projected limits of three sets of telescopes, for three halos and six channels, at 95% C.L., and at 90% C.L. for the NFW halo and the two larger sets |
| `projected_band_kept` | The projected limits with the band of the Galactic plane kept in the fit (NFW, 95% C.L.) |

The channels are `nue`, `numu`, `nutau` (one neutrino flavor), `nu` (the three flavors in equal parts), `tau`
($\tau^+\tau^-$) and `b` ($b\bar b$). The sets of telescopes are `icecube` (IceCube alone, 15 yr), `existing`
(IceCube, KM3NeT/ARCA, and Baikal-GVD) and `all8` (IceCube, KM3NeT/ARCA, Baikal-GVD, P-ONE, TRIDENT, NEON, HUNT, and
IceCube-Gen2; 10 yr each at full size, IceCube 15 yr). The file's `how_to_read`, `channels`, `halos` and
`telescope_sets` fields explain every key.

The file is plain JSON, so it can be read without this package, with Python's standard library only:

```python
import json

limits = json.load(open("src/nudmgp/data/limits.json"))
present = limits["present"]["limits"]["NFW"]["decay"]["nu"]
for m, tau in zip(present["mass_GeV"], present["limit_90cl"]):
    print(f"m = {m:.3g} GeV: lifetime > {tau:.3g} s (90% C.L.)")
```

The published limits drawn in the figures are in [`src/nudmgp/data/published_limits.json`](src/nudmgp/data/published_limits.json), each with
the arXiv number of its source.

## Examples

The folder [`notebooks/`](notebooks) holds four notebooks:

1. [`01_halo_and_sky.ipynb`](notebooks/01_halo_and_sky.ipynb): the halos, the integrals along the line of sight, and
   how much of the signal comes from where the neutrinos of the Galactic plane are (Sec. II.A and II.D).
2. [`02_spectra_and_fluxes.ipynb`](notebooks/02_spectra_and_fluxes.ipynb): the spectra, the line, the mixing of
   flavors, and the fluxes from the Galaxy and from the rest of the Universe (Sec. II.A to II.C).
3. [`03_limits_and_statistics.ipynb`](notebooks/03_limits_and_statistics.ipynb): the limits of the paper next to
   the published ones, the thresholds of the statistic, and the global significance (Secs. III to V).
4. [`paper_figures.ipynb`](notebooks/paper_figures.ipynb): every figure of the paper, each explained. GitHub shows
   it with its figures, without running it.

## Reproducing the paper

```bash
python scripts/reproduce.py numbers      # the numbers of the text that the package computes, next to the printed ones
python scripts/reproduce.py figures      # every figure of the paper, into figures/
python scripts/reproduce.py all
```

Everything runs on one core, in under two minutes. Each figure module holds the paper's own drawing code. On the
system that drew the paper's figures, the figures it draws are identical to the paper's, pixel by pixel; on another
system, details such as the placement of hatching can differ by a pixel, because they depend on the versions of
matplotlib and of LaTeX. The figures set their text with LaTeX in Palatino, so a LaTeX installation with the psnfss
fonts is needed (for example, TeX Live).

| Figure in the paper | What it shows | File | Code |
|---|---|---|---|
| Fig. 1 | Limits on heavy dark matter that decays or annihilates into neutrinos, present and projected. | `figures/fig1_limits.pdf` | `nudmgp.figures.fig1_limits` |
| Fig. 1 | Limits on heavy dark matter that decays or annihilates into neutrinos, present and projected. | `figures/fig1_limits_each_published.pdf` | `nudmgp.figures.fig1_limits` |
| Fig. 2 | Where on the sky the neutrino signal of dark matter in the Galaxy comes from. | `figures/fig2_sky.pdf` | `nudmgp.figures.fig2_sky` |
| Fig. 3 | Neutrino fluxes averaged over the sky: dark matter at present limits and other high-energy fluxes. | `figures/fig3_spectra.pdf` | `nudmgp.figures.fig3_spectra` |
| Fig. 4 | False detection of dark matter in simulated data without it, for each treatment of the Galactic plane in the fit. | `figures/fig4_false_detection.pdf` | `nudmgp.figures.fig4_false_detection` |
| Fig. 5 | Discovery reach of future neutrino telescopes. | `figures/fig5_discovery.pdf` | `nudmgp.figures.fig5_discovery` |
| Fig. 6 | Mass and lifetime or cross section of dark matter measured by future neutrino telescopes. | `figures/fig6_measurement.pdf` | `nudmgp.figures.fig6_measurement` |
| Fig. 7 | Neutrino flux from dark matter inferred by future neutrino telescopes. | `figures/fig7_inferred_flux.pdf` | `nudmgp.figures.fig7_inferred_flux` |
| Figs. 8 and 9 | Limits on the lifetime (Fig. 8) and on the annihilation cross section (Fig. 9) in every channel. | `figures/fig8_channels_decay.pdf` | `nudmgp.figures.fig8_9_channels` |
| Figs. 8 and 9 | Limits on the lifetime (Fig. 8) and on the annihilation cross section (Fig. 9) in every channel. | `figures/fig9_channels_annihilation.pdf` | `nudmgp.figures.fig8_9_channels` |
| Fig. A.1 | IceCube's public showers against the model without dark matter. | `figures/figA1_showers.pdf` | `nudmgp.figures.figA1_showers` |
| Fig. A.2 | The tracks of IceTracks-DR2 against their expectation from exchanged times. | `figures/figA2_tracks.pdf` | `nudmgp.figures.figA2_tracks` |
| Fig. A.3 | Present limits against pseudo-experiments without dark matter. | `figures/figA3_pseudoexperiments.pdf` | `nudmgp.figures.figA3_pseudoexperiments` |
| Fig. B.1 | The 16 terms of the Galactic plane in the fit of our forecasts. | `figures/figB1_plane_terms.pdf` | `nudmgp.figures.figB1_plane_terms` |
| Fig. C.1 | Lifetime and cross section that a fit without a model of the Galactic plane would report as detected. | `figures/figC1_false_detection_parameters.pdf` | `nudmgp.figures.figC1_false_detection_parameters` |
| Fig. D.1 | Limits for other choices of the halo and of the treatment of the plane, relative to the main result. | `figures/figD1_choices.pdf` | `nudmgp.figures.figD1_choices` |
| Fig. E.1 | Our limits at two statistical thresholds. | `figures/figE1_confidence_levels.pdf` | `nudmgp.figures.figE1_confidence_levels` |

The numbers of each figure are in `src/nudmgp/data/figures/<figure>.json`, which lists the objects that the figure module draws,
each with a description. Arrays, tables, tuples and dictionaries are written with the markers that
`nudmgp.figures.data` explains, so that they read back exactly as the paper's code made them.

## Tests

```bash
pip install ".[test]"
pytest
```

The tests compare the output of the code with the numbers as they are printed in the paper, and with independent
integrations of its formulas. A change of the code that moves a printed number makes a test fail. The tests of the
spectra and fluxes need the table of HDMSpectra; they are skipped if it cannot be obtained.

## Documentation

The documentation is online at <https://mbustama.github.io/nu-dark-matter-galactic-plane/>. It has a manual that
explains the calculation in the order of the paper, a page that traces every equation of the paper to its source and
gives the derivations made for it, a guide to reproducing the paper, and a reference of every function. Its source is
in [`docs/`](docs), and each push to the `main` branch rebuilds the online pages. To build it on your computer:

```bash
pip install -e ".[docs]"
cd docs
make html            # open docs/build/html/index.html
```

All pages and docstrings cite from one list of references, [`docs/source/refs.bib`](docs/source/refs.bib).

## Layout

```
src/nudmgp/          the package
src/nudmgp/data/     the limits, the published limits, the numbers of each figure, and the clumping table
src/nudmgp/figures/  the paper's drawing code, one module per figure
tests/               tests, pinned to the numbers of the paper
scripts/             reproduce.py: prints the numbers of the text and redraws the figures
notebooks/           examples, and the figures of the paper
results/, figures/   the outputs behind the paper
docs/                the documentation
tools/               the scripts that made the shipped clumping table and the example notebooks
```

## Sources

* IceCube's Galactic-plane cascade sample (the showers): IceCube Collaboration, *Observation of high-energy neutrinos
  from the Galactic plane*, Science **380**, 1338 (2023), arXiv:2307.04427; data release, doi:10.21234/8V5D-RN16.
* IceCube's tracks: IceCube Collaboration, *IceCube second track data release IceTracks-DR2: data from 2008 to 2022
  for neutrino source searches*, Astrophys. J. Suppl. **287**, 55 (2026), arXiv:2605.19040; data release, Harvard Dataverse,
  doi:10.7910/DVN/MMIIZA.
* The detector responses and the model of the cascade sample: M. Bustamante, *Measuring the flavor composition of
  high-energy neutrinos from the Milky Way*, arXiv:2611.34797.
* The neutrino spectra from dark matter: HDMSpectra, C. W. Bauer, N. L. Rodd, and B. R. Webber, JHEP **06** (2021)
  121, arXiv:2007.15001.
* The clumping of dark matter in the rest of the Universe: Fermi-LAT Collaboration, JCAP **09** (2015) 008,
  arXiv:1501.05464, Fig. 1.
* Neutrino mixing: NuFIT 6.1, www.nu-fit.org; I. Esteban et al., JHEP **12** (2024) 216, arXiv:2410.05380.
* The published limits: listed with their arXiv numbers in `src/nudmgp/data/published_limits.json`.

## How to cite

If you use this code or these data, please cite the paper:

Mauricio Bustamante, *Dark matter or the Galactic plane? Present and future high-energy neutrino limits on dark matter decay and annihilation*, arXiv: to be added.

## License

The code is MIT-licensed; the data and the figures are CC BY 4.0. See `LICENSE`.
