"""Neutrino flux from dark matter in the rest of the Universe, Eqs. (5) and (6) of the paper.

Dark matter outside the Milky Way adds a flux that is the same from every direction. The expansion of the Universe
lowers the energy of its neutrinos: a neutrino emitted at redshift :math:`z` with energy :math:`E'` arrives with
:math:`E = E'/(1+z)`. Neutrinos are not absorbed on the way.

For decay, the flux per unit energy and solid angle is

.. math::

   \\frac{d^2\\Phi^{\\rm EG}_\\alpha}{dE\\,d\\Omega} = \\frac{\\Omega_{\\rm DM}\\,\\rho_c\\, c}{4\\pi m \\tau H_0}
   \\int_0^\\infty \\frac{dz}{E_z(z)} \\sum_\\beta P_{\\beta\\alpha}
   \\left.\\frac{dN_\\beta}{dE'}\\right|_{E' = (1+z)E} ,

with :math:`E_z(z) = [\\Omega_m (1+z)^3 + 1 - \\Omega_m]^{1/2}`. For annihilation, it is

.. math::

   \\frac{d^2\\Phi^{\\rm EG}_\\alpha}{dE\\,d\\Omega} =
   \\frac{\\langle\\sigma v\\rangle\\,(\\Omega_{\\rm DM}\\,\\rho_c)^2\\, c}{8\\pi m^2 H_0}
   \\int_0^{z_{\\rm max}} dz\\; g(z) \\sum_\\beta P_{\\beta\\alpha}
   \\left.\\frac{dN_\\beta}{dE'}\\right|_{E' = (1+z)E} ,

with :math:`g(z) = (1+z)^3 \\zeta(z)/E_z(z)`, where :math:`\\zeta(z)` is the factor by which the clumping of dark
matter raises the mean rate of annihilation. The paper writes both with :math:`c = 1`. The first is taken, with
a change, from Eq. (1) of :cite:`IceCube:2018tkk`, and the second from Eq. (2.1) of :cite:`Fermi-LAT:2015qzw`;
the changes and the derivation are in :doc:`provenance`.

The functions compute both as one integral over the emitted energy :math:`E'` instead of over :math:`z`. With
:math:`q` the largest neutrino energy and :math:`n_\\beta` the number of neutrinos in the line,

.. math::

   \\frac{d^2\\Phi^{\\rm EG}}{dE\\,d\\Omega} = \\frac{K}{E} \\left[ \\int_E^q dE'\\,
   \\frac{dN}{dE'}\\, w\\!\\left(\\frac{E'}{E} - 1\\right) + n\\, w\\!\\left(\\frac{q}{E} - 1\\right) \\right] ,

where :math:`w = 1/E_z` and :math:`K = \\Omega_{\\rm DM}\\rho_c c/(4\\pi m\\tau H_0)` for decay, and :math:`w = g`
and :math:`K = \\langle\\sigma v\\rangle (\\Omega_{\\rm DM}\\rho_c)^2 c/(8\\pi m^2 H_0)` for annihilation. This
follows from :math:`dz = dE'/E`, and it places the line exactly.

Fluxes are in GeV\\ :sup:`-1` cm\\ :sup:`-2` s\\ :sup:`-1` sr\\ :sup:`-1`; integrated over energy, in
cm\\ :sup:`-2` s\\ :sup:`-1` sr\\ :sup:`-1`.
"""
import functools
import math
from importlib import resources

import numpy as np

from . import constants as const
from . import hdmspectra, spectra
from .oscillations import FLAVORS, flavor_transition_probability

_trapz = getattr(np, "trapezoid", None) or np.trapz

CLUMPING_MODELS = {"min": "PS_min", "hm": "HM_alpha2", "max": "PS_max"}
"""The three models of the clumping of dark matter, each with the name of its curve in the shipped table. They are
three of the curves of Fig. 1 of :cite:`Fermi-LAT:2015qzw`, for a smallest halo of :math:`10^{-6}\\,h^{-1}
M_\\odot`. ``"min"`` is the lowest extrapolation of the matter power spectrum, computed with the method of
:cite:`Sefusatti:2014vha`; the paper calls it the cautious model and uses it for its main results. ``"hm"`` is the
benchmark halo model of that work, and ``"max"`` its highest extrapolation."""


def hubble_function(z):
    """Expansion rate of a flat universe in units of its present value, :math:`E_z(z) = H(z)/H_0`.

    Parameters
    ----------
    z : float or ndarray
        Redshift.

    Returns
    -------
    float or ndarray
        :math:`[\\Omega_m (1+z)^3 + 1 - \\Omega_m]^{1/2}`, with :math:`\\Omega_m` of :cite:`Planck:2018vyg`.
    """
    return np.sqrt(const.OMEGA_M * (1.0 + z) ** 3 + (1.0 - const.OMEGA_M))


@functools.lru_cache(maxsize=None)
def _clumping_table(model):
    text = resources.files("nudmgp").joinpath("data", "clumping_fermi2015_fig1.csv").read_text()
    rows = [line.split(",") for line in text.split("\n") if line and not line.startswith("#")][1:]
    z = np.array([float(r[1]) for r in rows if r[0] == CLUMPING_MODELS[model]])
    v = np.array([float(r[2]) for r in rows if r[0] == CLUMPING_MODELS[model]])
    return z, np.log(v)


def clumping(model="min"):
    """The function :math:`g(z) = (1+z)^3 \\zeta(z)/E_z(z)` of a model of the clumping of dark matter.

    Taken: Fig. 1 of :cite:`Fermi-LAT:2015qzw`, which plots this quantity. The values were read from the curves
    of the figure and are in ``data/clumping_fermi2015_fig1.csv``. Between them, :math:`\\ln g` is interpolated
    linearly in :math:`z`. The figure ends at :math:`z = 6`, and :math:`g` is set to zero beyond.

    Parameters
    ----------
    model : {"min", "hm", "max"}, optional
        The model; see :data:`CLUMPING_MODELS`. The cautious model, ``"min"``, has :math:`g(0) = 8.3 \\times
        10^4`.

    Returns
    -------
    callable
        The function :math:`g(z)`.
    """
    if model not in CLUMPING_MODELS:
        raise ValueError(f"model must be one of {tuple(CLUMPING_MODELS)}, not {model!r}")
    z, lv = _clumping_table(model)
    return lambda x: np.where((x >= 0) & (x <= const.Z_MAX_CLUMPING),
                              np.exp(np.interp(np.clip(x, 0, z[-1]), z, lv)), 0.0)


def _weight_and_factor(kind, mass, model, sigma_v, lifetime):
    """The function w(z) and the factor K of the module's docstring."""
    if kind == "annihilation":
        return clumping(model), sigma_v * const.RHO_DM ** 2 * const.HUBBLE_LENGTH_CM / (8.0 * math.pi * mass ** 2)
    return (lambda z: 1.0 / hubble_function(z)), const.RHO_DM * const.HUBBLE_LENGTH_CM / (4.0 * math.pi * mass * lifetime)


@functools.lru_cache(maxsize=None)
def _emitted(kind, channel, mass, lowest, n_grid):
    """Spectrum at the source on a grid of emitted energies from ``lowest`` to the largest energy, and the line."""
    q = spectra.largest_energy(kind, mass)
    ep = np.geomspace(lowest, q, n_grid)
    dn = {fl: np.zeros(n_grid) for fl in FLAVORS}
    line = {fl: 0.0 for fl in FLAVORS}
    for initial, share in spectra._SOURCE[channel]:
        for fl in FLAVORS:
            for final in spectra._FINAL[fl]:
                d = hdmspectra.spec(final, initial, np.clip(ep / q, 1e-6, 1.0), mass, kind == "annihilation")
                dn[fl] += share * d[:-1] / q
                line[fl] += share * d[-1]
    return ep, dn, line


def _at_source(kind, channel, mass, energies, lowest, model, sigma_v, lifetime, n_grid):
    """The flux at the given energies for each flavor at the source (before the flavors mix)."""
    q = spectra.largest_energy(kind, mass)
    w, K = _weight_and_factor(kind, mass, model, sigma_v, lifetime)
    ep, dn, line = _emitted(kind, channel, float(mass), float(lowest), int(n_grid))
    out = {fl: np.empty(len(energies)) for fl in FLAVORS}
    for fl in FLAVORS:
        for k, ek in enumerate(energies):
            sel = ep >= ek
            cont = _trapz(dn[fl][sel] * w(ep[sel] / ek - 1.0), ep[sel]) if sel.sum() > 1 else 0.0
            out[fl][k] = K / ek * (cont + line[fl] * float(w(q / ek - 1.0)))
    return out


def flux(kind, channel, mass, energy, model="min", sigma_v=const.SIGMA_V_REF, lifetime=const.TAU_REF,
         n_grid=1500, **mixing):
    """Flux at Earth from dark matter in the rest of the Universe, Eq. (5) for decay or Eq. (6) for annihilation.

    Unlike the Galactic flux, this one has no line: the neutrinos of the line arrive with every energy below it,
    each from the redshift that brings the line down to that energy. The function includes them.

    Parameters
    ----------
    kind : {"annihilation", "decay"}
        The process.
    channel : str
        One of :data:`~nudmgp.spectra.CHANNELS`.
    mass : float
        The dark-matter mass, in GeV.
    energy : ndarray
        Neutrino energies at Earth, in GeV, below the largest energy.
    model : {"min", "hm", "max"}, optional
        The model of the clumping of dark matter (annihilation only); see :data:`CLUMPING_MODELS`.
    sigma_v : float, optional
        The annihilation cross section, in cm\\ :sup:`3` s\\ :sup:`-1`.
    lifetime : float, optional
        The lifetime, in s.
    n_grid : int, optional
        Number of emitted energies on which the spectrum at the source is tabulated.
    **mixing
        Mixing parameters, passed to :func:`~nudmgp.oscillations.mixing_matrix`.

    Returns
    -------
    dict
        For each flavor :math:`\\alpha` at Earth, the flux of :math:`\\nu_\\alpha + \\bar\\nu_\\alpha`, in
        GeV\\ :sup:`-1` cm\\ :sup:`-2` s\\ :sup:`-1` sr\\ :sup:`-1`. It is zero above the largest energy.
    """
    spectra._check(kind, channel)
    energy = np.atleast_1d(np.asarray(energy, float))
    q = spectra.largest_energy(kind, mass)
    below = energy < q
    src = {fl: np.zeros(energy.shape) for fl in FLAVORS}
    if below.any():
        lowest = max(energy[below].min() * 0.999, q * 1e-6)
        part = _at_source(kind, channel, mass, energy[below], lowest, model, sigma_v, lifetime, n_grid)
        for fl in FLAVORS:
            src[fl][below] = part[fl]
    P = flavor_transition_probability(**mixing)
    return {fb: sum(P[ia, ib] * src[fa] for ia, fa in enumerate(FLAVORS)) for ib, fb in enumerate(FLAVORS)}


def bin_integrals(kind, channel, mass, log10_edges, model="min", sigma_v=const.SIGMA_V_REF,
                  lifetime=const.TAU_REF, n_sub=12, n_grid=1500):
    """Flux from the rest of the Universe integrated over bins of neutrino energy.

    This is the form in which the analysis of the paper uses Eqs. (5) and (6). In each bin, the flux is integrated
    with the trapezoid rule on ``n_sub`` intervals, equal in :math:`\\log E`.

    Parameters
    ----------
    kind : {"annihilation", "decay"}
        The process.
    channel : str
        One of :data:`~nudmgp.spectra.CHANNELS`.
    mass : float
        The dark-matter mass, in GeV.
    log10_edges : ndarray
        Edges of the bins, as :math:`\\log_{10}(E/{\\rm GeV})`.
    model, sigma_v, lifetime, n_grid
        As in :func:`flux`.
    n_sub : int, optional
        Number of intervals of the trapezoid rule in each bin.

    Returns
    -------
    dict
        For each flavor at Earth, the flux in each bin, in cm\\ :sup:`-2` s\\ :sup:`-1` sr\\ :sup:`-1`.
    """
    spectra._check(kind, channel)
    lgt = np.asarray(log10_edges, float)
    q = spectra.largest_energy(kind, mass)
    lowest = max(10 ** lgt[0] * 0.999, q * 1e-6)
    out = {fl: np.zeros(len(lgt) - 1) for fl in FLAVORS}
    if lowest < q:
        src = {fl: np.zeros(len(lgt) - 1) for fl in FLAVORS}
        for i, (a, b) in enumerate(zip(lgt[:-1], lgt[1:])):
            if 10 ** a >= q:
                continue
            e = np.logspace(a, min(b, math.log10(q)), n_sub + 1)
            f = _at_source(kind, channel, mass, e, lowest, model, sigma_v, lifetime, n_grid)
            for fl in FLAVORS:
                src[fl][i] = _trapz(f[fl], e)
        P = flavor_transition_probability()
        out = {fb: sum(P[ia, ib] * src[fa] for ia, fa in enumerate(FLAVORS)) for ib, fb in enumerate(FLAVORS)}
    return out


def age_of_universe():
    """Age of the Universe in units of the Hubble time, :math:`H_0 t_0 = \\int_0^\\infty dz/[(1+z) E_z(z)]`.

    For the cosmology of the paper it is 0.951. It sets the total number of neutrinos that the decays of dark
    matter in the rest of the Universe have sent toward Earth; see :doc:`provenance`.

    Returns
    -------
    float
    """
    from scipy import integrate
    return integrate.quad(lambda z: 1.0 / ((1.0 + z) * hubble_function(z)), 0.0, np.inf)[0]
