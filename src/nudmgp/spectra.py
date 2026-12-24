"""Neutrino spectra per annihilation or decay of dark matter (Sec. II.C of the paper).

Dark matter of mass :math:`m` annihilates or decays into a pair of Standard Model particles. The paper considers
six channels:

=========  ==============================================================
Channel    Pair
=========  ==============================================================
``nue``    :math:`\\nu_e \\bar\\nu_e`
``numu``   :math:`\\nu_\\mu \\bar\\nu_\\mu`
``nutau``  :math:`\\nu_\\tau \\bar\\nu_\\tau`
``nu``     the three neutrino pairs in equal parts, called :math:`\\nu\\bar\\nu`
``tau``    :math:`\\tau^+ \\tau^-`
``b``      :math:`b \\bar{b}`
=========  ==============================================================

The spectra come from HDMSpectra :cite:`Bauer:2020jay`, which includes the electroweak corrections that matter for
heavy dark matter (see :mod:`nudmgp.hdmspectra` for how its table is obtained). HDMSpectra gives the spectrum in
the variable :math:`x = E/q`, where :math:`q` is the largest energy that a neutrino can have: :math:`q = m` for
annihilation and :math:`q = m/2` for decay. Therefore :math:`dN/dE = (dN/dx)/q`.

In the neutrino channels, the two neutrinos are emitted with :math:`E = q`, a line in the spectrum. Electroweak
corrections leave fewer than two neutrinos in the line and add a continuum at lower energies. The functions below
return the two parts separately: the continuum as a function of energy, and the number of neutrinos in the line.

Every spectrum is the sum of neutrinos and antineutrinos of one flavor. Energies and masses are in GeV.
"""
import functools

import numpy as np

from . import hdmspectra
from .oscillations import FLAVORS, flavor_transition_probability

CHANNELS = ("nue", "numu", "nutau", "nu", "tau", "b")
"""The six channels of the paper."""

KINDS = ("annihilation", "decay")
"""The two processes."""

# Final states of HDMSpectra that make up each flavor, and the initial states that make up each channel (with the
# share of each).
_FINAL = {"e": ("nue", "anue"), "mu": ("numu", "anumu"), "tau": ("nutau", "anutau")}
_SOURCE = {"b": (("b", 1.0),), "tau": (("tau", 1.0),),
           "nu": (("nue", 1.0 / 3.0), ("numu", 1.0 / 3.0), ("nutau", 1.0 / 3.0)),
           "nue": (("nue", 1.0),), "numu": (("numu", 1.0),), "nutau": (("nutau", 1.0),)}


def _check(kind, channel):
    if kind not in KINDS:
        raise ValueError(f"kind must be one of {KINDS}, not {kind!r}")
    if channel not in CHANNELS:
        raise ValueError(f"channel must be one of {CHANNELS}, not {channel!r}")


def largest_energy(kind, mass):
    """The largest energy that a neutrino can have, :math:`q`.

    Parameters
    ----------
    kind : {"annihilation", "decay"}
        The process.
    mass : float
        The dark-matter mass, in GeV.

    Returns
    -------
    float
        :math:`q = m` for annihilation and :math:`q = m/2` for decay, in GeV. It is the energy of the line.
    """
    return mass if kind == "annihilation" else mass / 2.0


def at_source(kind, channel, mass, energy):
    """Continuum of the neutrino spectrum at the source, per annihilation or decay.

    Taken: HDMSpectra :cite:`Bauer:2020jay`, with its cubic interpolation.

    Parameters
    ----------
    kind : {"annihilation", "decay"}
        The process.
    channel : str
        One of :data:`CHANNELS`.
    mass : float
        The dark-matter mass, in GeV.
    energy : ndarray
        Neutrino energies, in GeV. The spectrum is zero above the largest energy; below
        :math:`10^{-6}` times it, the value at :math:`10^{-6}` is used.

    Returns
    -------
    dict
        For each flavor of :data:`~nudmgp.oscillations.FLAVORS`, :math:`dN_\\beta/dE` of
        :math:`\\nu_\\beta + \\bar\\nu_\\beta`, in GeV\\ :sup:`-1`. The line is not included; see
        :func:`line_at_source`.
    """
    _check(kind, channel)
    energy = np.atleast_1d(np.asarray(energy, float))
    q = largest_energy(kind, mass)
    x = np.clip(energy / q, 1e-6, 1.0)
    out = {fl: np.zeros(energy.shape) for fl in FLAVORS}
    for initial, share in _SOURCE[channel]:
        for fl in FLAVORS:
            for final in _FINAL[fl]:
                d = hdmspectra.spec(final, initial, x.ravel(), mass, kind == "annihilation")
                out[fl] += share * d[:-1].reshape(energy.shape) / q
    for fl in FLAVORS:
        out[fl][energy > q] = 0.0
    return out


@functools.lru_cache(maxsize=None)
def _line(kind, channel, mass):
    out = {fl: 0.0 for fl in FLAVORS}
    for initial, share in _SOURCE[channel]:
        for fl in FLAVORS:
            for final in _FINAL[fl]:
                d = hdmspectra.spec(final, initial, np.array([0.5]), mass, kind == "annihilation")
                out[fl] += share * float(d[-1])
    return tuple(out[fl] for fl in FLAVORS)


def line_at_source(kind, channel, mass):
    """Number of neutrinos left in the line, per annihilation or decay, for each flavor at the source.

    Taken: the coefficient of :math:`\\delta(1 - x)` of HDMSpectra :cite:`Bauer:2020jay`. Without electroweak
    corrections, a neutrino channel would have two neutrinos in the line. With them, some of the neutrinos
    radiate :math:`W` and :math:`Z` bosons and leave the line, more so at higher masses.

    Parameters
    ----------
    kind : {"annihilation", "decay"}
        The process.
    channel : str
        One of :data:`CHANNELS`. The channels ``tau`` and ``b`` have no line.
    mass : float
        The dark-matter mass, in GeV.

    Returns
    -------
    dict
        For each flavor, the number of :math:`\\nu_\\beta + \\bar\\nu_\\beta` in the line. The energy of the
        line is :func:`largest_energy`.
    """
    _check(kind, channel)
    return dict(zip(FLAVORS, _line(kind, channel, float(mass))))


def neutrinos_in_line(kind, channel, mass):
    """Total number of neutrinos left in the line, of the two emitted.

    For annihilation into :math:`\\nu\\bar\\nu`, it is 1.92, 1.71, 1.40, and 1.06 at masses of 1 TeV, 10 TeV,
    100 TeV, and 1 PeV (Sec. II.C of the paper).

    Parameters
    ----------
    kind : {"annihilation", "decay"}
        The process.
    channel : str
        One of :data:`CHANNELS`.
    mass : float
        The dark-matter mass, in GeV.

    Returns
    -------
    float
    """
    return float(sum(line_at_source(kind, channel, mass).values()))


def _to_earth(per_flavor, mixing):
    P = flavor_transition_probability(**mixing)
    return {fb: sum(P[ia, ib] * per_flavor[fa] for ia, fa in enumerate(FLAVORS)) for ib, fb in enumerate(FLAVORS)}


def at_earth(kind, channel, mass, energy, **mixing):
    """Continuum of the neutrino spectrum at Earth, per annihilation or decay.

    This is the sum over flavors in Eqs. (1), (2), (5), and (6) of the paper,
    :math:`\\sum_\\beta P_{\\beta\\alpha}\\, dN_\\beta/dE`.

    Parameters
    ----------
    kind : {"annihilation", "decay"}
        The process.
    channel : str
        One of :data:`CHANNELS`.
    mass : float
        The dark-matter mass, in GeV.
    energy : ndarray
        Neutrino energies, in GeV.
    **mixing
        Mixing parameters, passed to :func:`~nudmgp.oscillations.mixing_matrix`.

    Returns
    -------
    dict
        For each flavor :math:`\\alpha` at Earth, the spectrum of :math:`\\nu_\\alpha + \\bar\\nu_\\alpha`, in
        GeV\\ :sup:`-1`, without the line.
    """
    return _to_earth(at_source(kind, channel, mass, energy), mixing)


def line_at_earth(kind, channel, mass, **mixing):
    """Number of neutrinos in the line for each flavor at Earth, per annihilation or decay.

    Parameters
    ----------
    kind : {"annihilation", "decay"}
        The process.
    channel : str
        One of :data:`CHANNELS`.
    mass : float
        The dark-matter mass, in GeV.
    **mixing
        Mixing parameters, passed to :func:`~nudmgp.oscillations.mixing_matrix`.

    Returns
    -------
    dict
        For each flavor :math:`\\alpha` at Earth, the number of :math:`\\nu_\\alpha + \\bar\\nu_\\alpha` in the
        line.
    """
    return _to_earth(line_at_source(kind, channel, mass), mixing)
