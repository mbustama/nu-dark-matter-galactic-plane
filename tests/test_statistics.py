"""The statistic, its thresholds, and the global significance: the numbers of Sec. III.A."""
import math

import numpy as np
import pytest
from scipy import stats

from nudmgp import constants as const
from nudmgp import statistics as st


def test_one_sided_thresholds_printed_in_the_paper():
    assert f"{st.one_sided_threshold(0.90):.2f}" == "1.64"
    assert f"{st.one_sided_threshold(0.95):.2f}" == "2.71"
    assert const.DELTA_CHI2_90 == pytest.approx(st.one_sided_threshold(0.90), abs=5e-5)
    assert const.DELTA_CHI2_95 == pytest.approx(st.one_sided_threshold(0.95), abs=5e-3)


def test_two_parameter_regions_printed_in_the_paper():
    """Sec. III.A: 'Delta chi^2 < 2.30 (1 sigma, 68% C.L.) or 6.18 (2 sigma, 95% C.L.), for two parameters.'"""
    assert f"{100 * st.two_parameter_confidence_level(2.30):.0f}" == "68"
    assert f"{100 * st.two_parameter_confidence_level(6.18):.0f}" == "95"
    # they are 1 and 2 standard deviations of a Gaussian, 68.27% and 95.45%, to the digits of 2.30 and 6.18
    assert st.two_parameter_confidence_level(2.30) == pytest.approx(stats.norm.cdf(1) - stats.norm.cdf(-1), abs=1e-3)
    assert st.two_parameter_confidence_level(6.18) == pytest.approx(stats.norm.cdf(2) - stats.norm.cdf(-2), abs=1e-4)


def test_poisson_chi2_is_minus_twice_the_log_likelihood_ratio():
    rng = np.random.default_rng(3)
    mu = rng.uniform(0.2, 50, 40)
    n = rng.poisson(mu)
    assert (n == 0).any()
    expected = -2 * np.sum(stats.poisson.logpmf(n, mu) - stats.poisson.logpmf(n, np.where(n > 0, n, 1e-300)))
    assert st.poisson_chi2(n, mu) == pytest.approx(expected, rel=1e-10)
    assert st.poisson_chi2(n, n + 1e-300) == pytest.approx(0.0, abs=1e-9)


def test_prior_chi2():
    assert st.prior_chi2([1.1, 0.0], [1.0, 0.0], [0.05, 1.0]) == pytest.approx(4.0)


def test_global_thresholds_printed_in_the_paper():
    """Sec. III.A: 'Our shortest estimate of it [...] is 0.06--0.09 decades [...]. A discovery at a global 3 sigma
    or 5 sigma then needs Delta chi^2(0) > 17.1--17.8 or 34.0--34.7, against 9 or 25 at a fixed mass.'"""
    ell = list(st.CORRELATION_LENGTHS.values())
    assert (f"{min(ell):.2f}", f"{max(ell):.2f}") == ("0.06", "0.09")
    three, five = st.paper_global_thresholds(3), st.paper_global_thresholds(5)
    assert (f"{min(three.values()):.1f}", f"{max(three.values()):.1f}") == ("17.1", "17.8")
    assert (f"{min(five.values()):.1f}", f"{max(five.values()):.1f}") == ("34.0", "34.7")
    assert const.MASS_RANGE_DECADES["decay"] == 4.0
    assert f"{const.MASS_RANGE_DECADES['annihilation']:.1f}" == "3.8"


def test_global_threshold_inverts_the_p_value():
    c = st.global_threshold(5, 4.0, 0.08)
    assert st.global_p_value(c, 4.0, 0.08) == pytest.approx(stats.norm.sf(5), rel=1e-9)
    # without a range to search, the threshold is the local one
    assert st.global_threshold(3, 0.0, 0.08) == pytest.approx(9.0, rel=1e-9)


def test_global_p_value_against_simulated_searches():
    """The formula against Gaussian fields with the correlation that it assumes, exp(-D^2 / (2 ell^2))."""
    ell, L, n = 0.08, 4.0, 40000
    rng = np.random.default_rng(1)
    x = np.arange(0, L, ell / 8)
    C = np.exp(-(x[:, None] - x[None, :]) ** 2 / (2 * ell ** 2)) + 1e-9 * np.eye(len(x))
    w, V = np.linalg.eigh(C)
    A = V * np.sqrt(np.clip(w, 0, None))
    largest = np.concatenate([np.max(np.clip(rng.standard_normal((2000, len(x))) @ A.T, 0, None), axis=1) ** 2
                              for _ in range(n // 2000)])
    for c in (12.0, 16.0):
        simulated, formula = np.mean(largest > c), st.global_p_value(c, L, ell)
        error = math.sqrt(formula / n)
        assert abs(simulated - formula) < 4 * error + 0.03 * formula


def test_significance():
    assert st.significance(25.0) == 5.0
