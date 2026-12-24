"""The test statistic of the paper, its thresholds, and the global significance (Sec. III.A of the paper).

The searches of the paper compare the number of events observed in each bin, :math:`n_i`, with the number
expected, :math:`\\mu_i`, which depends on the strength of the dark-matter signal, :math:`s`, and on nuisance
parameters, :math:`\\theta_p`. The statistic, Eq. (9), is

.. math::

   \\chi^2 = 2 \\sum_i \\left[ \\mu_i - n_i + n_i \\ln\\frac{n_i}{\\mu_i} \\right]
   + \\sum_p \\left( \\frac{\\theta_p - c_p}{w_p} \\right)^2 ,

and limits and significances come from its difference to the best fit, Eq. (10),

.. math::

   \\Delta\\chi^2(s) = \\min_{\\boldsymbol\\theta} \\chi^2(s, \\boldsymbol\\theta)
   - \\min_{s' \\geq 0,\\, \\boldsymbol\\theta} \\chi^2(s', \\boldsymbol\\theta) .

This module holds the parts of that procedure that do not need a model of a detector: the two sums of Eq. (9),
the values of :math:`\\Delta\\chi^2` at which limits are set, and the threshold for a discovery when the mass of
the dark matter is not known in advance.
"""
import math

import numpy as np

from . import constants as const


def poisson_chi2(observed, expected):
    """The first sum of Eq. (9): the comparison of observed and expected numbers of events.

    Taken: it is :math:`-2 \\ln` of the ratio between the Poisson likelihood of the observed numbers given the
    expected ones and its largest value, which is reached when both are equal :cite:`Cowan:2010js`.

    Parameters
    ----------
    observed : ndarray
        The numbers of events observed, :math:`n_i`.
    expected : ndarray
        The numbers of events expected, :math:`\\mu_i > 0`.

    Returns
    -------
    float
        :math:`2 \\sum_i [\\mu_i - n_i + n_i \\ln(n_i/\\mu_i)]`. A bin without events contributes
        :math:`2\\mu_i`.
    """
    n, mu = np.asarray(observed, float), np.asarray(expected, float)
    log_term = np.zeros_like(mu)
    pos = n > 0
    log_term[pos] = n[pos] * np.log(n[pos] / mu[pos])
    return float(2.0 * np.sum(mu - n + log_term))


def prior_chi2(values, centers, widths):
    """The second sum of Eq. (9): the Gaussian priors on the nuisance parameters.

    Parameters
    ----------
    values : ndarray
        The parameters :math:`\\theta_p`.
    centers, widths : ndarray
        The center :math:`c_p` and width :math:`w_p` of the prior of each parameter.

    Returns
    -------
    float
        :math:`\\sum_p [(\\theta_p - c_p)/w_p]^2`.
    """
    return float(np.sum(((np.asarray(values, float) - np.asarray(centers, float)) / np.asarray(widths, float)) ** 2))


def one_sided_threshold(confidence_level):
    """Value of :math:`\\Delta\\chi^2` at which a one-sided limit of a given confidence level is set.

    Taken: Sec. 3.6 of :cite:`Cowan:2010js`. The limit on the strength at confidence level :math:`1 - \\alpha` is
    where :math:`\\Delta\\chi^2 = [\\Phi^{-1}(1 - \\alpha)]^2`, with :math:`\\Phi` the cumulative distribution of
    a unit Gaussian: 1.64 at 90% C.L. and 2.71 at 95% C.L.

    Parameters
    ----------
    confidence_level : float
        The confidence level, between 0.5 and 1, such as 0.90.

    Returns
    -------
    float
    """
    from scipy import stats
    return float(stats.norm.ppf(confidence_level) ** 2)


def two_parameter_confidence_level(delta_chi2):
    """Confidence level of a region in two parameters bounded by a value of :math:`\\Delta\\chi^2`.

    Taken: Wilks' theorem for two parameters :cite:`Wilks:1938dza`. The paper draws the regions in mass and
    strength (Figs. 6 and 7) at :math:`\\Delta\\chi^2 = 2.30` and 6.18, which are :math:`1\\sigma` and
    :math:`2\\sigma`, that is, 68.3% and 95.4% C.L.

    Parameters
    ----------
    delta_chi2 : float
        The value of :math:`\\Delta\\chi^2` on the boundary of the region.

    Returns
    -------
    float
        :math:`1 - e^{-\\Delta\\chi^2/2}`.
    """
    from scipy import stats
    return float(stats.chi2.cdf(delta_chi2, 2))


def significance(delta_chi2_at_zero):
    """Local significance of a signal, in standard deviations, at a fixed dark-matter mass.

    Taken: Eq. (53) of :cite:`Cowan:2010js`.

    Parameters
    ----------
    delta_chi2_at_zero : float or ndarray
        :math:`\\Delta\\chi^2(0)`, the value of Eq. (10) without a signal.

    Returns
    -------
    float or ndarray
        :math:`[\\Delta\\chi^2(0)]^{1/2}`.
    """
    return np.sqrt(delta_chi2_at_zero)


def global_p_value(c, range_decades, correlation_length):
    """Probability that, without dark matter, :math:`\\Delta\\chi^2(0)` exceeds ``c`` at any mass in a range.

    .. math::

       p_{\\rm global}(c) \\simeq \\left[1 - \\Phi(\\sqrt{c})\\right] + \\frac{L}{2\\pi\\ell}\\, e^{-c/2}

    Taken with changes: Eq. (1) of :cite:`Gross:2010qma`, which bounds this probability by the local one plus the
    expected number of times that the statistic rises above :math:`c` within the range. The changes: the strength
    of the signal cannot be negative, so the form is the one-sided one of footnote 2 of that work; and the
    expected number of crossings is computed, not counted in simulations, for significances whose correlation
    between two masses falls as :math:`e^{-\\Delta^2/(2\\ell^2)}`, where :math:`\\Delta` is their separation in
    :math:`\\log_{10} m`. :doc:`provenance` has the derivation. The expression holds for large :math:`c`, where
    two crossings are rare.

    Parameters
    ----------
    c : float
        The value of :math:`\\Delta\\chi^2(0)`.
    range_decades : float
        The range of masses searched, :math:`L`, in decades.
    correlation_length : float
        The correlation length :math:`\\ell`, in decades.

    Returns
    -------
    float
    """
    from scipy import stats
    n_up = range_decades / (2 * math.pi * correlation_length)
    return float(stats.norm.sf(math.sqrt(c)) + n_up * math.exp(-c / 2))


def global_threshold(n_sigma, range_decades, correlation_length):
    """Value of :math:`\\Delta\\chi^2(0)` needed for a discovery at a global significance.

    It is the value of :math:`c` at which :func:`global_p_value` equals the probability of a fluctuation of
    ``n_sigma`` standard deviations, :math:`1 - \\Phi(n_\\sigma)`. For the forecasts of the paper, a global
    :math:`3\\sigma` or :math:`5\\sigma` needs 17.1 to 17.8 or 34.0 to 34.7, against 9 or 25 at a fixed mass.

    Parameters
    ----------
    n_sigma : float
        The global significance wanted, in standard deviations.
    range_decades : float
        The range of masses searched, in decades; see :data:`~nudmgp.constants.MASS_RANGE_DECADES`.
    correlation_length : float
        The correlation length, in decades; see :data:`CORRELATION_LENGTHS`.

    Returns
    -------
    float
    """
    from scipy import optimize, stats
    p = stats.norm.sf(n_sigma)
    return float(optimize.brentq(lambda c: global_p_value(c, range_decades, correlation_length) - p, 1, 200))


CORRELATION_LENGTHS = {
    ("all8", "annihilation"): 0.07890084003136504,
    ("all8", "decay"): 0.06391146547167346,
    ("existing", "annihilation"): 0.09018866412983959,
    ("existing", "decay"): 0.07687270282045149,
    ("icecube", "annihilation"): 0.08450751912865788,
    ("icecube", "decay"): 0.0715553616742656,
}
"""Correlation lengths :math:`\\ell` of the forecasts of the paper, in decades of mass, for each set of telescopes
and process. They were measured from the fits of the forecasts at trial masses around a simulated signal, and
are results of the paper, not computed by this package. The sets are those of :mod:`nudmgp.limits`."""


def paper_global_thresholds(n_sigma):
    """The thresholds of the paper for a discovery at a global significance, for each set of telescopes.

    Parameters
    ----------
    n_sigma : float
        The global significance, in standard deviations: 3 or 5 in the paper.

    Returns
    -------
    dict
        For each key of :data:`CORRELATION_LENGTHS`, the value of :math:`\\Delta\\chi^2(0)` needed.
    """
    return {key: global_threshold(n_sigma, const.MASS_RANGE_DECADES[key[1]], ell)
            for key, ell in CORRELATION_LENGTHS.items()}
