# Dark matter or the Galactic plane? Present and future high-energy neutrino limits on dark matter decay and annihilation

Data and code for the paper *Dark matter or the Galactic plane? Present and future high-energy neutrino limits on dark matter decay and annihilation*, by Mauricio Bustamante. arXiv: to be added.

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

This repository holds every limit of the paper, the published limits it compares with, and the numbers and code that
redraw every figure of the paper.

## How to use it

* **The limits:** `data/limits.json`; see [The limits](#the-limits).
* **The published limits** drawn in the figures: `data/published_limits.json`.
* **The figures:** `figures/`, as PDF files, and `notebooks/figures.ipynb`, which redraws each one from `data/`.
  GitHub shows the notebook with its figures, without running it.

## The repository

```
README.md                this file
LICENSE                  MIT for the code; CC BY 4.0 for data/ and figures/
requirements.txt         what the code needs
make_figures.py          draws every figure: python make_figures.py
data/
  limits.json            every limit of the paper, mass by mass
  published_limits.json  the published limits drawn in Figs. 1, 8 and 9
  figures/<figure>.json  the numbers of each figure
figures/                 every figure of the paper, as PDF; Fig. 1 also as PNG, for this page
notebooks/
  figures.ipynb          redraws every figure from data/
plotting/
  common.py              the paper's figure style and the helpers shared by the figures
  data.py                reads data/
  matplotlibrc           the paper's figure style
  <figure>.py            the paper's plotting code, one module per figure
```

## The limits

`data/limits.json` holds every limit of the paper, mass by mass. For decay, a limit is the lowest lifetime allowed,
$\tau$ in s; for annihilation, the highest velocity-averaged cross section allowed, $\langle\sigma v\rangle$ in
cm$^3$ s$^{-1}$. Masses are in GeV. The limits are one-sided, at 90% and 95% C.L. ($\Delta\chi^2 = 1.64$ and 2.71).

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

With Python's standard library only:

```python
import json

limits = json.load(open("data/limits.json"))
present = limits["present"]["limits"]["NFW"]["decay"]["nu"]
for m, tau in zip(present["mass_GeV"], present["limit_90cl"]):
    print(f"m = {m:.3g} GeV: lifetime > {tau:.3g} s (90% C.L.)")
```

## Redrawing the figures

```
pip install -r requirements.txt
python make_figures.py
```

or open `notebooks/figures.ipynb` and run every cell. The code reads only `data/`; it needs none of the code that
computed the results. Each figure's plotting module holds the paper's own drawing code, and the figures it draws are
identical to the paper's. The figures set their text with LaTeX in Palatino, so a LaTeX installation with the psnfss
fonts is needed (for example, TeX Live).

## Figures

| Figure in the paper | What it shows | File | Data | Code |
|---|---|---|---|---|
| Fig. 1 | Limits on heavy dark matter that decays or annihilates into neutrinos, present and projected. | `figures/fig1_limits.pdf` | `data/figures/fig1_limits.json` | `plotting/fig1_limits.py` |
| Fig. 1 | Limits on heavy dark matter that decays or annihilates into neutrinos, present and projected. | `figures/fig1_limits_each_published.pdf` | `data/figures/fig1_limits.json` | `plotting/fig1_limits.py` |
| Fig. 2 | Where on the sky the neutrino signal of dark matter in the Galaxy comes from. | `figures/fig2_sky.pdf` | `data/figures/fig2_sky.json` | `plotting/fig2_sky.py` |
| Fig. 3 | Neutrino fluxes averaged over the sky: dark matter at present limits and other high-energy fluxes. | `figures/fig3_spectra.pdf` | `data/figures/fig3_spectra.json` | `plotting/fig3_spectra.py` |
| Fig. 4 | False detection of dark matter in simulated data without it, for each treatment of the Galactic plane in the fit. | `figures/fig4_false_detection.pdf` | `data/figures/fig4_false_detection.json` | `plotting/fig4_false_detection.py` |
| Fig. 5 | Discovery reach of future neutrino telescopes. | `figures/fig5_discovery.pdf` | `data/figures/fig5_discovery.json` | `plotting/fig5_discovery.py` |
| Fig. 6 | Mass and lifetime or cross section of dark matter measured by future neutrino telescopes. | `figures/fig6_measurement.pdf` | `data/figures/fig6_measurement.json` | `plotting/fig6_measurement.py` |
| Fig. 7 | Neutrino flux from dark matter inferred by future neutrino telescopes. | `figures/fig7_inferred_flux.pdf` | `data/figures/fig7_inferred_flux.json` | `plotting/fig7_inferred_flux.py` |
| Figs. 8 and 9 | Limits on the lifetime (Fig. 8) and on the annihilation cross section (Fig. 9) in every channel. | `figures/fig8_channels_decay.pdf` | `data/figures/fig8_9_channels.json` | `plotting/fig8_9_channels.py` |
| Figs. 8 and 9 | Limits on the lifetime (Fig. 8) and on the annihilation cross section (Fig. 9) in every channel. | `figures/fig9_channels_annihilation.pdf` | `data/figures/fig8_9_channels.json` | `plotting/fig8_9_channels.py` |
| Fig. A.1 | IceCube's public showers against the model without dark matter. | `figures/figA1_showers.pdf` | `data/figures/figA1_showers.json` | `plotting/figA1_showers.py` |
| Fig. A.2 | The tracks of IceTracks-DR2 against their expectation from exchanged times. | `figures/figA2_tracks.pdf` | `data/figures/figA2_tracks.json` | `plotting/figA2_tracks.py` |
| Fig. A.3 | Present limits against pseudo-experiments without dark matter. | `figures/figA3_pseudoexperiments.pdf` | `data/figures/figA3_pseudoexperiments.json` | `plotting/figA3_pseudoexperiments.py` |
| Fig. B.1 | The 16 terms of the Galactic plane in the fit of our forecasts. | `figures/figB1_plane_terms.pdf` | `data/figures/figB1_plane_terms.json` | `plotting/figB1_plane_terms.py` |
| Fig. C.1 | Lifetime and cross section that a fit without a model of the Galactic plane would report as detected. | `figures/figC1_false_detection_parameters.pdf` | `data/figures/figC1_false_detection_parameters.json` | `plotting/figC1_false_detection_parameters.py` |
| Fig. D.1 | Limits for other choices of the halo and of the treatment of the plane, relative to the main result. | `figures/figD1_choices.pdf` | `data/figures/figD1_choices.json` | `plotting/figD1_choices.py` |
| Fig. E.1 | Our limits at two statistical thresholds. | `figures/figE1_confidence_levels.pdf` | `data/figures/figE1_confidence_levels.json` | `plotting/figE1_confidence_levels.py` |

## Data

The files written for readers, `data/limits.json` and `data/published_limits.json`, are plain JSON. The numbers of
each figure, `data/figures/<figure>.json`, list the objects that its plotting module draws, each with a description;
arrays, tables, tuples and dictionaries are written with the markers that `plotting/data.py` explains, so that they
read back exactly as the paper's code made them.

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
* Neutrino mixing: NuFIT 6.1, www.nu-fit.org; I. Esteban et al., JHEP **12** (2024) 216, arXiv:2410.05380.
* The published limits: listed with their arXiv numbers in `data/published_limits.json`.

## How to cite

If you use these data or this code, please cite the paper:

Mauricio Bustamante, *Dark matter or the Galactic plane? Present and future high-energy neutrino limits on dark matter decay and annihilation*, arXiv: to be added.

## License

The code is MIT-licensed; the data and the figures are CC BY 4.0. See `LICENSE`.
