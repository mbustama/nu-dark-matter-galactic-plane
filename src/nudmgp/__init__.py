"""nudmgp: high-energy neutrinos from dark matter and from the Galactic plane.

Code and data behind the paper "Dark matter or the Galactic plane? Present and future high-energy neutrino limits
on dark matter decay and annihilation" (M. Bustamante). The modules follow the paper:

- :mod:`nudmgp.halo`: the dark-matter halo of the Milky Way and its integrals along the line of sight, Eqs. (3),
  (4), and (D1) to (D3);
- :mod:`nudmgp.oscillations`: the flavors of the neutrinos from the source to Earth;
- :mod:`nudmgp.spectra`: the neutrino spectra per annihilation or decay, from HDMSpectra;
- :mod:`nudmgp.galactic`: the flux from the halo of the Milky Way, Eqs. (1) and (2);
- :mod:`nudmgp.extragalactic`: the flux from the rest of the Universe, Eqs. (5) and (6);
- :mod:`nudmgp.statistics`: the test statistic, its thresholds, and the global significance, Eqs. (9) and (10);
- :mod:`nudmgp.limits`: the limits of the paper and the published limits it compares with;
- :mod:`nudmgp.hdmspectra`: how the table of HDMSpectra is obtained;
- :mod:`nudmgp.constants`: every input, with its source;
- :mod:`nudmgp.figures`: the figures of the paper, redrawn from the data in the package.

The most used functions are available from the package itself.
"""
from . import constants, extragalactic, galactic, halo, hdmspectra, limits, oscillations, spectra, statistics
from .halo import d_factor, j_factor, line_of_sight, sky_mean, sky_shares
from .oscillations import flavor_transition_probability
from .spectra import neutrinos_in_line

__version__ = "0.1.0"

__all__ = ["constants", "extragalactic", "galactic", "halo", "hdmspectra", "limits", "oscillations", "spectra",
           "statistics", "d_factor", "j_factor", "line_of_sight", "sky_mean", "sky_shares",
           "flavor_transition_probability", "neutrinos_in_line", "__version__"]
