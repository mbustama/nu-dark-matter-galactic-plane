"""The fluxes from the Galaxy, Eqs. (1) and (2), and from the rest of the Universe, Eqs. (5) and (6), against the
printed equations integrated independently, and the numbers of Sec. II.B. These tests need HDMSpectra."""
import math

import numpy as np
import pytest
from scipy import integrate

from nudmgp import constants as const
from nudmgp import extragalactic, galactic, halo, spectra
from nudmgp.oscillations import FLAVORS

_trapz = getattr(np, "trapezoid", None) or np.trapz
SIGMA_V, TAU = 3e-25, 2e28                # a cross section [cm^3 s^-1] and a lifetime [s], not the reference ones

# x = E / q on a grid that is dense toward x = 1, where the spectrum of a neutrino channel has a narrow peak
X = np.unique(np.clip(np.r_[1 - np.geomspace(1e-8, 1.0, 5000), np.geomspace(1e-6, 1, 4000)], 1e-6, 1.0))


# -- constants ----------------------------------------------------------------------------------------------------

def test_cosmology_is_that_of_the_paper():
    """Sec. II.B: 'From Planck, we take Omega_m = 0.315, Omega_DM h^2 = 0.120, and h = 0.674.'"""
    assert (const.OMEGA_M, const.OMEGA_DM_H2, const.H_LITTLE) == (0.315, 0.120, 0.674)


def test_critical_density_and_hubble_length():
    G, c, mpc, gev = 6.6743e-8, 2.99792458e10, 3.0857e24, 1.78266192e-24     # cgs; GeV in g
    h100 = 1e7 / mpc                                                        # 100 km/s/Mpc in 1/s
    assert const.RHO_CRIT_H2 == pytest.approx(3 * h100 ** 2 / (8 * math.pi * G) / gev, rel=2e-4)
    assert const.HUBBLE_LENGTH_CM == pytest.approx(c / (const.H_LITTLE * h100), rel=2e-4)
    assert const.RHO_DM == pytest.approx(0.120 * const.RHO_CRIT_H2)


def test_age_of_the_universe():
    assert f"{extragalactic.age_of_universe():.3f}" == "0.951"


def test_clumping_printed_in_the_paper():
    """Sec. II.B: the cautious model 'has g(0) = 8.3 x 10^4'. Appendix D: 'a benchmark model, with g(0) = 4.4 x
    10^5, and a highest prediction, with g(0) = 1.1 x 10^6.'"""
    assert f"{float(extragalactic.clumping('min')(0.0)):.1e}" == "8.3e+04"
    assert f"{float(extragalactic.clumping('hm')(0.0)):.1e}" == "4.4e+05"
    assert f"{float(extragalactic.clumping('max')(0.0)):.1e}" == "1.1e+06"
    assert const.Z_MAX_CLUMPING == 6.0
    g = extragalactic.clumping("min")
    assert g(np.array([6.0]))[0] > 0 and g(np.array([6.01]))[0] == 0.0
    with pytest.raises(ValueError):
        extragalactic.clumping("largest")


# -- the Galaxy: Eqs. (1) and (2) -----------------------------------------------------------------------------------

def test_prefactors_are_those_of_eqs_1_and_2():
    assert galactic.prefactor("annihilation", 1e5, 1e22, sigma_v=SIGMA_V) == pytest.approx(
        SIGMA_V * 1e22 / (8 * math.pi * 1e5 ** 2))
    assert galactic.prefactor("decay", 1e5, 1e22, lifetime=TAU) == pytest.approx(1e22 / (4 * math.pi * 1e5 * TAU))


@pytest.mark.parametrize("kind, channel, mass", [("annihilation", "nu", 1e5), ("decay", "nu", 2e5),
                                                 ("annihilation", "b", 1e6), ("decay", "tau", 1e6),
                                                 ("annihilation", "nue", 3.16e4), ("decay", "numu", 1e7)])
def test_galactic_bins_against_eqs_1_and_2(hdm, kind, channel, mass):
    """Eq. (1) or (2), typed here and integrated on a dense grid, against bin_integrals, in the bins below the one
    that holds the top of the spectrum. There, the 24 intervals per bin of bin_integrals miss part of a narrow
    peak, by up to 17% of the continuum of that bin; with more intervals, the difference goes away."""
    psi = 10.0
    q = spectra.largest_energy(kind, mass)
    if kind == "annihilation":
        pre = SIGMA_V / (8 * math.pi * mass ** 2) * halo.j_factor(psi)[0]
    else:
        pre = 1.0 / (4 * math.pi * mass * TAU) * halo.d_factor(psi)[0]
    at_earth = spectra.at_earth(kind, channel, mass, X * q)
    edges = np.arange(3.0, 7.0001, 0.1)
    top = int(np.searchsorted(edges, math.log10(q), side="right")) - 1
    cont, line = galactic.bin_integrals(kind, channel, mass, edges, psi=psi, sigma_v=SIGMA_V, lifetime=TAU,
                                        split_line=True)
    fine, _ = galactic.bin_integrals(kind, channel, mass, edges, psi=psi, sigma_v=SIGMA_V, lifetime=TAU, n_sub=4000,
                                     split_line=True)
    for flavor in FLAVORS:
        cumulative = np.r_[0.0, np.cumsum(0.5 * (at_earth[flavor][1:] + at_earth[flavor][:-1]) * np.diff(X * q))]
        expected = pre * np.diff(np.interp(np.clip(10 ** edges, X[0] * q, q), X * q, cumulative))
        below = (np.arange(len(expected)) < top) & (expected > 1e-6 * expected.max())
        assert np.allclose(cont[flavor][below], expected[below], rtol=5e-4)
        assert fine[flavor][top] == pytest.approx(expected[top], rel=5e-3)
        assert 0.8 < cont[flavor][top] / expected[top] <= 1.001
    if channel in ("nu", "nue", "numu", "nutau"):
        for flavor, number in spectra.line_at_earth(kind, channel, mass).items():
            assert line["flux"][flavor] == pytest.approx(pre * number, rel=1e-12)
        assert line["log10_energy"] == pytest.approx(math.log10(q))
    else:
        assert line is None


def test_flux_is_the_prefactor_times_the_spectrum(hdm):
    energy = np.array([1e3, 1e4, 3e4])
    flux = galactic.flux("decay", "b", 1e5, energy, psi=10.0, lifetime=TAU)
    spectrum = spectra.at_earth("decay", "b", 1e5, energy)
    pre = halo.d_factor(10.0)[0] / (4 * math.pi * 1e5 * TAU)
    for flavor in FLAVORS:
        assert np.allclose(flux[flavor], pre * spectrum[flavor], rtol=1e-12)
    # twice the lifetime, half the flux; without an angle, the mean of the sky
    half = galactic.flux("decay", "b", 1e5, energy, psi=10.0, lifetime=2 * TAU)
    assert np.allclose(half["mu"], 0.5 * flux["mu"], rtol=1e-12)
    mean = galactic.flux("decay", "b", 1e5, energy, lifetime=TAU)
    assert np.allclose(mean["mu"] / flux["mu"], halo.sky_mean()[1] / halo.d_factor(10.0)[0], rtol=1e-12)


def test_line_goes_into_the_bin_that_holds_it(hdm):
    edges = np.arange(3.0, 6.0001, 0.1)
    total = galactic.bin_integrals("annihilation", "nu", 1e5, edges, factor=1e22)
    cont, line = galactic.bin_integrals("annihilation", "nu", 1e5, edges, factor=1e22, split_line=True)
    k = int(np.searchsorted(edges, 5.0, side="right")) - 1
    for flavor in FLAVORS:
        assert total[flavor][k] == pytest.approx(cont[flavor][k] + line["flux"][flavor], rel=1e-12)
        assert np.array_equal(np.delete(total[flavor], k), np.delete(cont[flavor], k))
        assert np.all(total[flavor][k + 1:] == 0.0)


# -- the rest of the Universe: Eqs. (5) and (6) ---------------------------------------------------------------------

def eq_5_or_6(kind, channel, mass, energies, flavor):
    """Eq. (5) or (6) as printed, with c restored: the integral over redshift, on a grid dense at both of its ends
    (z = 0, and the redshift at which the emitted energy reaches the top of the spectrum)."""
    q = spectra.largest_energy(kind, mass)
    c, mpc = 2.99792458e10, 3.0857e24
    H0 = const.H_LITTLE * 1e7 / mpc
    rho_dm = const.OMEGA_DM_H2 / const.H_LITTLE ** 2 * (const.RHO_CRIT_H2 * const.H_LITTLE ** 2)
    Ez = lambda z: np.sqrt(const.OMEGA_M * (1 + z) ** 3 + 1 - const.OMEGA_M)
    if kind == "decay":
        K, w, zmax = rho_dm * c / (4 * math.pi * mass * TAU * H0), (lambda z: 1.0 / Ez(z)), np.inf
    else:
        K = SIGMA_V * rho_dm ** 2 * c / (8 * math.pi * mass ** 2 * H0)
        w, zmax = extragalactic.clumping("min"), 6.0
    continuum = spectra.at_earth(kind, channel, mass, X * q)[flavor]
    line = spectra.line_at_earth(kind, channel, mass)[flavor]
    u = np.geomspace(1e-7, 1.0, 2500)
    out = np.zeros(len(energies))
    for k, energy in enumerate(energies):
        z_line = q / energy - 1.0                        # where E' = (1 + z) E reaches the top of the spectrum
        z_top = min(z_line, zmax)
        z = np.unique(np.r_[0.0, z_top * u, z_top * (1 - u)])
        value = _trapz(np.interp(energy * (1 + z) / q, X, continuum) * w(z), z)
        if z_line <= zmax:
            value += line * float(w(np.array(z_line))) / energy
        out[k] = K * value
    return out


@pytest.mark.parametrize("kind, channel, mass", [("decay", "nu", 2e5), ("annihilation", "nu", 1e5),
                                                 ("decay", "b", 1e6)])
def test_extragalactic_flux_against_eqs_5_and_6(hdm, kind, channel, mass):
    q = spectra.largest_energy(kind, mass)
    energies = np.geomspace(1e3, 0.7 * q, 12)
    if kind == "annihilation":                           # away from the step at z = 6, where the flux jumps
        energies = energies[np.abs(np.log(energies * 7.0 / q)) > 0.05]
    flux = extragalactic.flux(kind, channel, mass, energies, sigma_v=SIGMA_V, lifetime=TAU)
    for flavor in ("e", "mu"):
        assert np.allclose(flux[flavor], eq_5_or_6(kind, channel, mass, energies, flavor), rtol=1e-2)


def test_extragalactic_bins_are_the_integral_of_the_flux(hdm):
    edges = np.arange(3.0, 5.0001, 0.1)
    bins = extragalactic.bin_integrals("decay", "nu", 2e5, edges, lifetime=TAU)
    for k in (0, 7, 15):
        energy = np.logspace(edges[k], edges[k + 1], 13)
        flux = extragalactic.flux("decay", "nu", 2e5, energy, lifetime=TAU)["mu"]
        assert bins["mu"][k] == pytest.approx(_trapz(flux, energy), rel=2e-3)


def test_annihilation_is_cut_at_redshift_six(hdm):
    """Below a seventh of the largest energy, the line does not arrive: it would have to come from z > 6. The flux
    steps there by the term of the line, K n g(6) / E."""
    mass = 1e5
    cut = mass / 7.0
    below, above = extragalactic.flux("annihilation", "nu", mass, cut * np.array([1 - 1e-3, 1 + 1e-3]))["mu"]
    K = const.SIGMA_V_REF * const.RHO_DM ** 2 * const.HUBBLE_LENGTH_CM / (8 * math.pi * mass ** 2)
    line = spectra.line_at_earth("annihilation", "nu", mass)["mu"]
    step = K * line * float(extragalactic.clumping("min")(6.0)) / cut
    assert above - below == pytest.approx(step, rel=0.05)
    assert step > 0.2 * below


def ratio_to_galaxy(kind, mass):
    """Number flux above 1 TeV from the rest of the Universe over that of the Galaxy averaged over the sky."""
    edges = np.arange(3.0, 7.0001, 0.05)
    gal = galactic.bin_integrals(kind, "nu", mass, edges, n_sub=48)
    eg = extragalactic.bin_integrals(kind, "nu", mass, edges)
    return sum(v.sum() for v in eg.values()) / sum(v.sum() for v in gal.values())


def test_rest_of_the_universe_over_the_galaxy_printed_in_the_paper(hdm):
    """Sec. II.B: 'For decay into nu nubar, masses of 10 TeV--10 PeV, and energies above 1 TeV, this flux is
    0.54--0.71 times the Galactic flux [...] averaged over the sky'; for annihilation, 0.16--0.22. The smallest and
    largest ratios are at the masses tested here; the test marked slow goes through every mass."""
    masses = const.MASSES_GEV
    assert f"{ratio_to_galaxy('decay', masses[21]):.2f}" == "0.54"            # 3.16 PeV
    assert f"{ratio_to_galaxy('decay', masses[9]):.2f}" == "0.71"             # 31.6 TeV
    assert f"{ratio_to_galaxy('annihilation', masses[19]):.2f}" == "0.16"     # 1.47 PeV
    assert f"{ratio_to_galaxy('annihilation', masses[6]):.2f}" == "0.22"      # 10 TeV


@pytest.mark.slow
def test_rest_of_the_universe_over_the_galaxy_at_every_mass(hdm):
    decay = [ratio_to_galaxy("decay", m) for m in const.MASSES_GEV[6:]]
    annihilation = [ratio_to_galaxy("annihilation", m) for m in const.MASSES_GEV[6:24]]
    assert (f"{min(decay):.2f}", f"{max(decay):.2f}") == ("0.54", "0.71")
    assert (f"{min(annihilation):.2f}", f"{max(annihilation):.2f}") == ("0.16", "0.22")
