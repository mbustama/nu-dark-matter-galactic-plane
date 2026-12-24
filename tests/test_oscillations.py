"""The flavors of the neutrinos from the source to Earth: the numbers of Secs. II.C and V and of Appendix B."""
import numpy as np
import pytest

from nudmgp import oscillations as osc


def test_mixing_parameters_are_those_of_nufit_6_1():
    from nudmgp import constants as const
    assert (const.SIN2_THETA12, const.SIN2_THETA23, const.SIN2_THETA13, const.DELTA_CP_DEG) \
        == (0.3088, 0.470, 0.02248, 212.0)


def test_mixing_matrix_is_unitary():
    U = osc.mixing_matrix()
    assert np.allclose(U @ U.conj().T, np.eye(3), atol=1e-15)


def test_probabilities_printed_in_the_paper():
    P = osc.flavor_transition_probability()
    # Sec. II.C: "A nu_e, nu_mu, or nu_tau reaches Earth with its own flavor with probability 0.55, 0.41, or 0.39."
    assert [f"{P[i, i]:.2f}" for i in range(3)] == ["0.55", "0.41", "0.39"]
    # Sec. V: "... while a nu_mu or a nu_tau does so [reaches Earth as a nu_e] with probability 0.22 or 0.24."
    assert [f"{P[1, 0]:.2f}", f"{P[2, 0]:.2f}"] == ["0.22", "0.24"]


def test_pion_decay_composition_printed_in_appendix_b():
    f = osc.flavor_composition_at_earth([1 / 3, 2 / 3, 0])
    assert [f"{x:.3f}" for x in f] == ["0.326", "0.343", "0.330"]


def test_rows_and_columns_add_up_to_one():
    P = osc.flavor_transition_probability()
    assert np.allclose(P.sum(axis=0), 1.0, atol=1e-15) and np.allclose(P.sum(axis=1), 1.0, atol=1e-15)
    assert np.allclose(P, P.T, atol=1e-15)


def test_equal_parts_stay_equal_for_any_mixing():
    """Sec. II.C: 'For the three flavors in equal parts, the fractions stay equal for any mixing parameters.'"""
    rng = np.random.default_rng(1)
    for _ in range(20):
        s12, s23, s13 = rng.uniform(0, 1, 3)
        f = osc.flavor_composition_at_earth([1 / 3, 1 / 3, 1 / 3], sin2_theta12=s12, sin2_theta23=s23,
                                            sin2_theta13=s13, delta_cp=rng.uniform(0, 360))
        assert f == pytest.approx([1 / 3, 1 / 3, 1 / 3], abs=1e-14)
