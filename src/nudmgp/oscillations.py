"""Neutrino flavors from the source to Earth (Sec. II.C of the paper).

Over Galactic and cosmological distances, neutrino oscillations average out
:cite:`Learned:1994wg,Bustamante:2015waa`. A neutrino produced with flavor :math:`\\beta` then arrives with flavor
:math:`\\alpha` with a probability that depends only on the lepton mixing matrix :math:`U`,

.. math::

   P_{\\beta\\alpha} = \\sum_{i=1}^{3} |U_{\\beta i}|^2\\, |U_{\\alpha i}|^2 .

The mixing parameters are the best-fit values of NuFIT 6.1 for normal mass ordering
:cite:`Esteban:2024eli,NuFIT61`; they are in :mod:`nudmgp.constants`.
"""
import numpy as np

from . import constants as const

FLAVORS = ("e", "mu", "tau")
"""The three neutrino flavors, in the order used by every array and dictionary of the package."""


def mixing_matrix(sin2_theta12=const.SIN2_THETA12, sin2_theta23=const.SIN2_THETA23,
                  sin2_theta13=const.SIN2_THETA13, delta_cp=const.DELTA_CP_DEG):
    """The lepton mixing matrix :math:`U`, in the standard parametrization :cite:`ParticleDataGroup:2024cfk`.

    Parameters
    ----------
    sin2_theta12, sin2_theta23, sin2_theta13 : float, optional
        The squared sines of the three mixing angles.
    delta_cp : float, optional
        The CP-violating phase, in degrees.

    Returns
    -------
    ndarray
        The complex 3 x 3 matrix. Its rows are the flavors :math:`e, \\mu, \\tau` and its columns the mass
        eigenstates 1, 2, 3.
    """
    t12, t23, t13 = np.arcsin(np.sqrt([sin2_theta12, sin2_theta23, sin2_theta13]))
    c12, c23, c13 = np.cos([t12, t23, t13])
    s12, s23, s13 = np.sin([t12, t23, t13])
    d = np.exp(1j * np.radians(delta_cp))
    return np.array([
        [c12 * c13, s12 * c13, s13 / d],
        [-s12 * c23 - c12 * s23 * s13 * d, c12 * c23 - s12 * s23 * s13 * d, s23 * c13],
        [s12 * s23 - c12 * c23 * s13 * d, -c12 * s23 - s12 * c23 * s13 * d, c23 * c13]])


def flavor_transition_probability(**mixing):
    """The probabilities :math:`P_{\\beta\\alpha}` that a neutrino changes flavor on its way to Earth.

    Taken: the standard average of the oscillation probability over many oscillation lengths
    :cite:`Learned:1994wg,Bustamante:2015waa`. For the mixing parameters of the paper, a :math:`\\nu_e`,
    :math:`\\nu_\\mu` or :math:`\\nu_\\tau` reaches Earth with its own flavor with probability 0.55, 0.41 or 0.39.

    Parameters
    ----------
    **mixing
        Mixing parameters, passed to :func:`mixing_matrix`. Without them, the values of the paper are used.

    Returns
    -------
    ndarray
        The 3 x 3 matrix ``P[beta, alpha]``, with the flavors in the order of :data:`FLAVORS`. It is symmetric,
        and each of its rows and columns adds up to 1.
    """
    u2 = np.abs(mixing_matrix(**mixing)) ** 2
    return u2 @ u2.T


def flavor_composition_at_earth(source, **mixing):
    """Flavor composition at Earth of neutrinos emitted with a given flavor composition.

    Parameters
    ----------
    source : sequence of float
        The fractions of :math:`\\nu_e`, :math:`\\nu_\\mu` and :math:`\\nu_\\tau` at the source. For example,
        (1/3, 2/3, 0) for the decay of pions, which arrives as (0.326, 0.343, 0.330).
    **mixing
        Mixing parameters, passed to :func:`mixing_matrix`.

    Returns
    -------
    ndarray
        The three fractions at Earth.
    """
    return np.asarray(source, float) @ flavor_transition_probability(**mixing)
