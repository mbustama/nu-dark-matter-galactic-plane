"""The limits of the paper and the published limits that it compares with.

The package ships two files, in its folder ``data/``:

- ``limits.json``: every limit of the paper, mass by mass;
- ``published_limits.json``: the published limits drawn in Figs. 1, 8, and 9 of the paper.

For decay, a limit is the lowest lifetime allowed, :math:`\\tau`, in s. For annihilation, it is the highest
velocity-averaged cross section allowed, :math:`\\langle\\sigma v\\rangle`, in cm\\ :sup:`3` s\\ :sup:`-1`.
Masses are in GeV. The limits of the paper are one-sided, at 90% and 95% C.L.

The functions of this module return the limits as arrays. They also compute two reference values that the paper
compares its limits on annihilation with: the bound from unitarity and the cross section of a thermal relic.
"""
import functools
import json
import math
from importlib import resources

import numpy as np

from . import constants as const

HALOS = ("NFW", "Burkert", "Einasto")
"""The halos for which the paper gives limits. NFW is the halo of the main results."""

TELESCOPE_SETS = ("icecube", "existing", "all8")
"""The sets of telescopes of the forecasts. ``"icecube"`` is IceCube alone, with 15 years of data;
``"existing"`` is IceCube, KM3NeT/ARCA, and Baikal-GVD; and ``"all8"`` is these three plus P-ONE, TRIDENT, NEON,
HUNT, and IceCube-Gen2. Telescopes other than IceCube have 10 years of data each at full size."""

THERMAL_RELIC_CROSS_SECTION = 2.2e-26
"""Annihilation cross section, in cm\\ :sup:`3` s\\ :sup:`-1`, that gives a thermal relic the observed abundance
of dark matter, for masses above 10 GeV :cite:`Steigman:2012nb`."""


def data_file(name):
    """Path of a file of the folder ``data/`` of the package.

    Parameters
    ----------
    name : str
        The name of the file, such as ``"limits.json"``.

    Returns
    -------
    pathlib.Path
    """
    return resources.files("nudmgp").joinpath("data", name)


@functools.lru_cache(maxsize=None)
def load():
    """The file ``limits.json``, as it is written.

    Returns
    -------
    dict
        The content of the file. Its entries ``"how_to_read"``, ``"channels"``, ``"halos"``, and
        ``"telescope_sets"`` explain its keys; :func:`present` and :func:`projected` read its limits.
    """
    return json.loads(data_file("limits.json").read_text())


@functools.lru_cache(maxsize=None)
def load_published():
    """The file ``published_limits.json``, as it is written.

    Returns
    -------
    dict
        The content of the file. Its entry ``"sources"`` lists each published work, with its arXiv number, its
        confidence level, its halo, and its limits.
    """
    return json.loads(data_file("published_limits.json").read_text())


def _pick(entry, confidence_level):
    key = {90: "limit_90cl", 95: "limit_95cl"}.get(confidence_level)
    if key is None or key not in entry:
        raise KeyError(f"no limit at {confidence_level}% C.L. for this case; it holds {sorted(entry)}")
    return np.array(entry["mass_GeV"], float), np.array(entry[key], float)


def present(kind, channel, halo="NFW", confidence_level=90):
    """Present limits of the paper, from IceCube's public showers and tracks (Sec. III).

    Parameters
    ----------
    kind : {"decay", "annihilation"}
        The process.
    channel : str
        One of :data:`~nudmgp.spectra.CHANNELS`.
    halo : {"NFW", "Burkert", "Einasto"}, optional
        The halo.
    confidence_level : {90, 95}, optional
        The confidence level, in percent.

    Returns
    -------
    mass : ndarray
        The dark-matter masses, in GeV.
    limit : ndarray
        The lowest lifetime allowed, in s, for decay; the highest cross section allowed, in
        cm\\ :sup:`3` s\\ :sup:`-1`, for annihilation.
    """
    return _pick(load()["present"]["limits"][halo][kind][channel], confidence_level)


def projected(telescopes, kind, channel, halo="NFW", confidence_level=95):
    """Median projected limits of future neutrino telescopes (Sec. IV), with the Galactic plane fitted.

    Parameters
    ----------
    telescopes : {"icecube", "existing", "all8"}
        The set of telescopes; see :data:`TELESCOPE_SETS`.
    kind : {"decay", "annihilation"}
        The process.
    channel : str
        One of :data:`~nudmgp.spectra.CHANNELS`.
    halo : {"NFW", "Burkert", "Einasto"}, optional
        The halo.
    confidence_level : {90, 95}, optional
        The confidence level, in percent. The limits at 90% C.L. exist for the NFW halo and the sets
        ``"existing"`` and ``"all8"``.

    Returns
    -------
    mass : ndarray
        The dark-matter masses, in GeV.
    limit : ndarray
        The limits, as in :func:`present`.
    """
    return _pick(load()["projected"]["limits"][telescopes][halo][kind][channel], confidence_level)


def published(kind=None, channel=None):
    """The published limits that the paper compares with.

    They were read from the figures of the works named in the file, each at its own confidence level and for its
    own halo. Cite those works when you use these curves.

    Parameters
    ----------
    kind : {"decay", "annihilation"}, optional
        Keep only the limits on this process.
    channel : str, optional
        Keep only the limits in this channel.

    Returns
    -------
    list of dict
        One entry per curve, with ``"source"``, ``"arxiv"``, ``"messenger"``, ``"confidence_level"``,
        ``"halo"``, ``"kind"``, ``"channel"``, and the arrays ``"mass_GeV"`` and ``"limit"``.
    """
    out = []
    for source in load_published()["sources"]:
        for curve in source["limits"]:
            if (kind is None or curve["kind"] == kind) and (channel is None or curve["channel"] == channel):
                entry = {k: source[k] for k in ("source", "arxiv", "messenger", "confidence_level", "halo")}
                entry.update(kind=curve["kind"], channel=curve["channel"],
                             mass_GeV=np.array(curve["mass_GeV"], float), limit=np.array(curve["limit"], float))
                out.append(entry)
    return out


def unitarity_bound(mass, relative_velocity=1e-3, angular_momentum=0):
    """Largest annihilation cross section that unitarity allows.

    .. math::

       \\langle\\sigma v\\rangle < \\frac{4\\pi (2J + 1)}{m^2 v_{\\rm rel}}

    Taken: Eq. (6) of :cite:`Smirnov:2019ngs`, after :cite:`Griest:1989wd`, in units with :math:`\\hbar = c = 1`.
    For :math:`J = 0`, a mass of 1 TeV, and :math:`v_{\\rm rel} = 10^{-3}`, typical of galaxies today, it is
    :math:`1.5 \\times 10^{-19}` cm\\ :sup:`3` s\\ :sup:`-1`, and it falls as :math:`1/m^2` (Sec. V of the paper).

    Parameters
    ----------
    mass : float or ndarray
        The dark-matter mass, in GeV.
    relative_velocity : float, optional
        The relative velocity of the two particles, in units of the speed of light.
    angular_momentum : int, optional
        The total angular momentum :math:`J` of the partial wave.

    Returns
    -------
    float or ndarray
        The bound, in cm\\ :sup:`3` s\\ :sup:`-1`.
    """
    natural = 4.0 * math.pi * (2 * angular_momentum + 1) / (np.asarray(mass, float) ** 2 * relative_velocity)
    return natural * const.HBARC2_GEV2_CM2 * const.C_CM_S
