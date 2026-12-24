"""Neutrino flux from dark matter in the halo of the Milky Way, Eqs. (1) and (2) of the paper.

For annihilation of particles that are their own antiparticles, with velocity-averaged cross section
:math:`\\langle\\sigma v\\rangle`, the flux of :math:`\\nu_\\alpha + \\bar\\nu_\\alpha` per unit energy and solid
angle from a direction at an angle :math:`\\psi` from the Galactic Center is

.. math::

   \\frac{d^2\\Phi_\\alpha}{dE\\,d\\Omega} = \\frac{\\langle\\sigma v\\rangle}{8\\pi m^2}\\, J(\\psi)
   \\sum_\\beta P_{\\beta\\alpha}\\, \\frac{dN_\\beta}{dE} .

For decay with lifetime :math:`\\tau`, it is

.. math::

   \\frac{d^2\\Phi_\\alpha}{dE\\,d\\Omega} = \\frac{1}{4\\pi m \\tau}\\, D(\\psi)
   \\sum_\\beta P_{\\beta\\alpha}\\, \\frac{dN_\\beta}{dE} .

Both are taken, with changes, from Eqs. (1) and (2) of :cite:`IceCube:2023ies`; the changes and the derivation
are in :doc:`provenance`. The factors :math:`J` and :math:`D` are in :mod:`nudmgp.halo`, the spectra
:math:`dN_\\beta/dE` in :mod:`nudmgp.spectra`, and the probabilities :math:`P_{\\beta\\alpha}` in
:mod:`nudmgp.oscillations`.

Fluxes are in GeV\\ :sup:`-1` cm\\ :sup:`-2` s\\ :sup:`-1` sr\\ :sup:`-1`; integrated over energy, in
cm\\ :sup:`-2` s\\ :sup:`-1` sr\\ :sup:`-1`.
"""
import functools
import math

import numpy as np

from . import constants as const
from . import halo, hdmspectra, spectra
from .oscillations import FLAVORS, flavor_transition_probability

_trapz = getattr(np, "trapezoid", None) or np.trapz


def prefactor(kind, mass, factor, sigma_v=const.SIGMA_V_REF, lifetime=const.TAU_REF):
    """The factor that multiplies the spectrum at Earth in Eqs. (1) and (2).

    Parameters
    ----------
    kind : {"annihilation", "decay"}
        The process.
    mass : float
        The dark-matter mass :math:`m`, in GeV.
    factor : float or ndarray
        :math:`J` in GeV\\ :sup:`2` cm\\ :sup:`-5` for annihilation, or :math:`D` in GeV cm\\ :sup:`-2` for
        decay, per unit solid angle.
    sigma_v : float, optional
        The cross section :math:`\\langle\\sigma v\\rangle`, in cm\\ :sup:`3` s\\ :sup:`-1` (annihilation only).
    lifetime : float, optional
        The lifetime :math:`\\tau`, in s (decay only).

    Returns
    -------
    float or ndarray
        :math:`\\langle\\sigma v\\rangle J / (8\\pi m^2)` for annihilation, or :math:`D / (4\\pi m \\tau)` for
        decay, in cm\\ :sup:`-2` s\\ :sup:`-1` sr\\ :sup:`-1`. The factor :math:`8\\pi` is :math:`4\\pi` times 2,
        because the two particles that annihilate are identical.
    """
    if kind == "annihilation":
        return sigma_v * factor / (8.0 * math.pi * mass ** 2)
    return factor / (4.0 * math.pi * mass * lifetime)


def _factor(kind, psi, factor, profile):
    """J or D from the arguments of the flux functions: given, at an angle, or averaged over the sky."""
    if factor is not None:
        return factor
    if psi is None:
        j_mean, d_mean = _sky_mean(profile)
        return j_mean if kind == "annihilation" else d_mean
    return (halo.j_factor if kind == "annihilation" else halo.d_factor)(psi, profile)[0]


@functools.lru_cache(maxsize=None)
def _sky_mean(profile):
    return halo.sky_mean(profile)


def flux(kind, channel, mass, energy, psi=None, factor=None, profile="NFW", sigma_v=const.SIGMA_V_REF,
         lifetime=const.TAU_REF, **mixing):
    """Continuum of the Galactic flux at Earth, Eq. (1) for annihilation or Eq. (2) for decay.

    The flux of the line of a neutrino channel is not a function of energy; :func:`line_flux` gives it.

    Parameters
    ----------
    kind : {"annihilation", "decay"}
        The process.
    channel : str
        One of :data:`~nudmgp.spectra.CHANNELS`.
    mass : float
        The dark-matter mass, in GeV.
    energy : ndarray
        Neutrino energies, in GeV.
    psi : float, optional
        Angle between the line of sight and the Galactic Center, in degrees. Without it, and without ``factor``,
        the flux is averaged over the sky.
    factor : float, optional
        :math:`J` or :math:`D` to use, instead of computing it from ``psi`` and ``profile``.
    profile : str, optional
        The halo, as in :func:`~nudmgp.halo.shape`.
    sigma_v : float, optional
        The annihilation cross section, in cm\\ :sup:`3` s\\ :sup:`-1`.
    lifetime : float, optional
        The lifetime, in s.
    **mixing
        Mixing parameters, passed to :func:`~nudmgp.oscillations.mixing_matrix`.

    Returns
    -------
    dict
        For each flavor :math:`\\alpha` at Earth, :math:`d^2\\Phi_\\alpha/dE\\,d\\Omega` of
        :math:`\\nu_\\alpha + \\bar\\nu_\\alpha`, in GeV\\ :sup:`-1` cm\\ :sup:`-2` s\\ :sup:`-1` sr\\ :sup:`-1`.
    """
    pre = prefactor(kind, mass, _factor(kind, psi, factor, profile), sigma_v, lifetime)
    return {fl: pre * v for fl, v in spectra.at_earth(kind, channel, mass, energy, **mixing).items()}


def line_flux(kind, channel, mass, psi=None, factor=None, profile="NFW", sigma_v=const.SIGMA_V_REF,
              lifetime=const.TAU_REF, **mixing):
    """Flux of the line of a neutrino channel at Earth: Eq. (1) or (2) integrated over the line.

    Parameters
    ----------
    kind : {"annihilation", "decay"}
        The process.
    channel : str
        One of :data:`~nudmgp.spectra.CHANNELS`.
    mass : float
        The dark-matter mass, in GeV.
    psi, factor, profile, sigma_v, lifetime
        As in :func:`flux`.
    **mixing
        Mixing parameters, passed to :func:`~nudmgp.oscillations.mixing_matrix`.

    Returns
    -------
    dict
        For each flavor at Earth, the flux of the neutrinos of the line, in
        cm\\ :sup:`-2` s\\ :sup:`-1` sr\\ :sup:`-1`. Their energy is
        :func:`~nudmgp.spectra.largest_energy`. It is zero for the channels without a line.
    """
    pre = prefactor(kind, mass, _factor(kind, psi, factor, profile), sigma_v, lifetime)
    return {fl: pre * v for fl, v in spectra.line_at_earth(kind, channel, mass, **mixing).items()}


@functools.lru_cache(maxsize=None)
def _bins(kind, channel, mass, edges_bytes, n_sub):
    """Per unit prefactor: the continuum per bin and the line, both per flavor at Earth, and the bin of the line."""
    lgt = np.frombuffer(edges_bytes, dtype=float)
    q = spectra.largest_energy(kind, mass)
    kq = int(np.searchsorted(lgt, math.log10(q), side="right")) - 1
    inside = 0 <= kq < len(lgt) - 1                   # bins that all lie above the largest energy hold no line
    use = [i for i in range(len(lgt) - 1) if 10 ** lgt[i] < q]
    cont = {fl: np.zeros(len(lgt) - 1) for fl in FLAVORS}
    lsrc = {fl: 0.0 for fl in FLAVORS}
    if use:
        E = np.array([np.logspace(lgt[i], min(lgt[i + 1], math.log10(q)), n_sub + 1) for i in use])
        x = np.clip(E / q, 1e-6, 1.0)
        for initial, share in spectra._SOURCE[channel]:
            for fl in FLAVORS:
                for final in spectra._FINAL[fl]:
                    d = hdmspectra.spec(final, initial, x.ravel(), mass, kind == "annihilation")
                    cont[fl][use] += share * _trapz(d[:-1].reshape(E.shape) / q, E, axis=1)
                    if d[-1] != 0.0 and inside:
                        lsrc[fl] += share * d[-1]
        P = flavor_transition_probability()
        cont = {fb: sum(P[ia, ib] * cont[fa] for ia, fa in enumerate(FLAVORS)) for ib, fb in enumerate(FLAVORS)}
        lsrc = {fb: sum(P[ia, ib] * lsrc[fa] for ia, fa in enumerate(FLAVORS)) for ib, fb in enumerate(FLAVORS)}
    return cont, lsrc, kq if inside else None


def bin_integrals(kind, channel, mass, log10_edges, factor=None, psi=None, profile="NFW",
                  sigma_v=const.SIGMA_V_REF, lifetime=const.TAU_REF, n_sub=24, split_line=False):
    """Galactic flux integrated over bins of neutrino energy, with the line.

    This is the form in which the analysis of the paper uses Eqs. (1) and (2): the detector responses are stored
    in bins of neutrino energy, so the flux is integrated over each bin. The continuum is integrated with the
    trapezoid rule on ``n_sub`` intervals per bin, equal in :math:`\\log E`. The line adds its neutrinos to the
    bin that holds its energy.

    With 24 intervals, the narrow peak that the continuum of a neutrino channel has just below the line is not
    fully resolved: the bin that holds the line is low by 1% at masses of 0.1 PeV and by 5% for decay at 10 PeV,
    for bins of 0.1 in :math:`\\log_{10} E` (see :doc:`provenance`). The other bins are exact to two parts in
    :math:`10^4`. Raise ``n_sub`` to resolve the peak.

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
    factor : float, optional
        :math:`J` or :math:`D`. Without it, it is computed from ``psi`` and ``profile``, or averaged over the sky
        if ``psi`` is not given either.
    psi, profile, sigma_v, lifetime
        As in :func:`flux`.
    n_sub : int, optional
        Number of intervals of the trapezoid rule in each bin.
    split_line : bool, optional
        If True, return the continuum and the line separately.

    Returns
    -------
    dict or tuple
        For each flavor at Earth, the flux in each bin, in cm\\ :sup:`-2` s\\ :sup:`-1` sr\\ :sup:`-1`. With
        ``split_line``, a tuple: that dictionary for the continuum alone, and a dictionary for the line with
        ``"log10_energy"`` and ``"flux"`` (per flavor), or None if the channel has no line or the line lies
        outside the bins.
    """
    spectra._check(kind, channel)
    lgt = np.asarray(log10_edges, float)
    pre = prefactor(kind, mass, _factor(kind, psi, factor, profile), sigma_v, lifetime)
    cont, lsrc, kq = _bins(kind, channel, float(mass), lgt.tobytes(), int(n_sub))
    if split_line:
        has = kq is not None and any(v != 0.0 for v in lsrc.values())
        return ({fl: pre * v for fl, v in cont.items()},
                dict(log10_energy=math.log10(spectra.largest_energy(kind, mass)),
                     flux={fl: pre * v for fl, v in lsrc.items()}) if has else None)
    out = {fl: pre * v.copy() for fl, v in cont.items()}
    if kq is not None:
        for fl in FLAVORS:
            out[fl][kq] += pre * lsrc[fl]
    return out
