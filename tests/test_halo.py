"""The halo and its integrals along the line of sight: Eqs. (3), (4), (D1) to (D3), and the numbers of Sec. II.D."""
import math

import numpy as np
import pytest
from scipy import integrate

from nudmgp import constants as const
from nudmgp import halo

# The profiles typed from the paper, as rho / rho_s against x = r / r_s, with their scale radius in kpc
PRINTED = {
    "NFW": (lambda x: x ** -1 * (1 + x) ** -2, 20.0),
    "Burkert": (lambda x: 1.0 / ((1 + x) * (1 + x ** 2)), 12.67),
    "Einasto": (lambda x: np.exp(-(2.0 / 0.17) * (x ** 0.17 - 1.0)), 20.0),
    "gNFW:0.5": (lambda x: 1.0 / (x ** 0.5 * (1 + x) ** (3 - 0.5)), 20.0),
}


def quad_j_d(profile, psi_deg):
    """Eqs. (3) and (4) with scipy's adaptive integration, split around the point closest to the Galactic Center."""
    f, rs = PRINTED[profile]
    rho_s = 0.4 / f(8.277 / rs)
    psi = math.radians(psi_deg)
    r = lambda l: math.sqrt(8.277 ** 2 + l ** 2 - 2 * 8.277 * l * math.cos(psi))
    l0, b = 8.277 * math.cos(psi), 8.277 * abs(math.sin(psi))
    lmax = l0 + math.sqrt(200.0 ** 2 - b ** 2)
    cuts = sorted({0.0, lmax} | {x for k in (1, 10, 100, 1000) for x in (l0 - k * b, l0, l0 + k * b) if 0 < x < lmax})
    J = D = 0.0
    for a, c in zip(cuts[:-1], cuts[1:]):
        J += integrate.quad(lambda l: (rho_s * f(r(l) / rs)) ** 2, a, c, limit=200, epsrel=1e-10)[0]
        D += integrate.quad(lambda l: rho_s * f(r(l) / rs), a, c, limit=200, epsrel=1e-10)[0]
    return J * const.KPC_CM, D * const.KPC_CM


@pytest.mark.parametrize("profile", list(PRINTED))
def test_line_of_sight_against_printed_equations(profile):
    psi = [0.5, 2.0, 10.0, 45.0, 90.0, 135.0, 180.0]
    expected = np.array([quad_j_d(profile, p) for p in psi])
    assert np.allclose(halo.j_factor(psi, profile), expected[:, 0], rtol=1e-9)
    assert np.allclose(halo.d_factor(psi, profile), expected[:, 1], rtol=1e-9)


def test_inputs_of_the_paper():
    assert const.R_SUN_KPC == 8.277 and const.RHO_SUN == 0.4 and const.HALO_EDGE_KPC == 200.0
    assert const.NFW_SCALE_RADIUS_KPC == 20.0 and const.BURKERT_SCALE_RADIUS_KPC == 12.67
    assert const.EINASTO_ALPHA == 0.17


def test_density_at_the_sun():
    for profile in halo.PROFILES + ("gNFW:0.5", "gNFW:1.4"):
        assert halo.density(const.R_SUN_KPC, profile) == pytest.approx(0.4, rel=1e-14)
    assert f"{halo.scale_density('NFW'):.3f}" == "0.331"


def test_generalized_nfw_reduces_to_nfw():
    r = np.array([0.1, 1.0, 8.277, 50.0, 200.0])
    assert np.allclose(halo.generalized_nfw(r, 1.0), halo.nfw(r), rtol=1e-14)


def test_upper_limit_is_the_edge_of_the_halo():
    # Toward the anticenter the line of sight ends 200 kpc from the center, 200 - 8.277 kpc from the Sun: for a
    # density of 1 everywhere, D is that length.
    one = lambda r: np.ones_like(r)
    D = halo.line_of_sight(one, np.array([-1.0]), rho_sun=1.0)[1][0] / const.KPC_CM
    assert D == pytest.approx(200.0 - 8.277, rel=1e-12)
    D = halo.line_of_sight(one, np.array([1.0]), rho_sun=1.0)[1][0] / const.KPC_CM
    assert D == pytest.approx(200.0 + 8.277, rel=1e-12)


def test_sky_means():
    j_mean, d_mean = halo.sky_mean("NFW")
    assert f"{j_mean / 1e22:.2f}" == "1.21"
    assert f"{d_mean / 1e22:.2f}" == "2.17"
    # the same from twice as many rings
    fine = np.radians(np.concatenate((np.geomspace(1e-6, 1.0, 1200), np.linspace(1.0, 180.0, 7161)[1:])))
    mid, width = 0.5 * (fine[1:] + fine[:-1]), np.diff(fine)
    w = np.sin(mid) * np.sin(0.5 * width)
    J, D = halo.line_of_sight("NFW", np.cos(mid), sin_psi=np.sin(mid))
    assert j_mean == pytest.approx((J * w).sum() / w.sum(), rel=2e-4)
    assert d_mean == pytest.approx((D * w).sum() / w.sum(), rel=2e-5)


@pytest.fixture(scope="module")
def shares():
    return halo.sky_shares("NFW")


def test_sky_shares_printed_in_the_paper(shares):
    """Sec. II.D: 'The band covers 14% of the sky, but it holds 41% of the Galactic signal of annihilation and 18%
    of that of decay. The inner segment alone covers 3% of the sky and holds 37% and 9% of them. The two lobes
    cover 7% of the sky and hold 47% and 17%.'"""
    pct = lambda region, what: f"{100 * shares[region][what]:.0f}"
    assert (pct("band", "sky"), pct("band", "annihilation"), pct("band", "decay")) == ("14", "41", "18")
    assert (pct("inner segment", "sky"), pct("inner segment", "annihilation"), pct("inner segment", "decay")) \
        == ("3", "37", "9")
    assert (pct("lobes", "sky"), pct("lobes", "decay")) == ("7", "17")
    # The lobes touch the Galactic Center, where the signal of annihilation peaks. On a fine grid they hold 48.5%
    # of it. The paper prints 47%, the value on the 0.9-degree pixels of its analysis: see the next test.
    assert f"{100 * shares['lobes']['annihilation']:.1f}" == "48.5"


def test_band_covers_sin_8_degrees_of_the_sky(shares):
    assert shares["band"]["sky"] == pytest.approx(math.sin(math.radians(8.0)), rel=1e-3)


def test_lobes_on_the_pixels_of_the_analysis():
    """The 47% of Sec. II.D is the share on the sky map of the analysis (Fig. 2: HEALPix, N_side = 64, pixels 0.9
    degrees wide). The lobes touch the Galactic Center, where one pixel holds much of the signal of annihilation,
    so the pixels give 47% where the fine grid of the previous test gives 48.5%."""
    pytest.importorskip("pandas")
    from nudmgp.figures import data
    sky = data.load("fig2_sky")["sky"]
    lon, lat = halo.healpix_centers(64)
    inside = halo.in_lobes(lon, lat)
    assert f"{100 * sky['J_NFW'][inside].sum() / sky['J_NFW'].sum():.0f}" == "47"
    assert f"{100 * sky['D_NFW'][inside].sum() / sky['D_NFW'].sum():.0f}" == "17"
    assert f"{100 * inside.mean():.0f}" == "7"
    # the same map gives the band of the paper
    band = halo.in_band(lon, lat)
    assert f"{100 * band.mean():.0f}" == "14"
    assert f"{100 * sky['J_NFW'][band].sum() / sky['J_NFW'].sum():.0f}" == "41"
    assert f"{100 * sky['D_NFW'][band].sum() / sky['D_NFW'].sum():.0f}" == "18"


def test_healpix_centers():
    lon, lat = halo.healpix_centers(1)
    assert len(lon) == 12
    assert lat[0] == pytest.approx(math.degrees(math.asin(2.0 / 3.0))) and lon[0] == pytest.approx(45.0)
    lon, lat = halo.healpix_centers(16)                 # equal-area pixels: the mean of sin(latitude) is zero,
    assert len(lon) == 12 * 16 ** 2                     # and that of its square is 1/3
    assert np.sin(np.radians(lat)).mean() == pytest.approx(0.0, abs=1e-12)
    assert (np.sin(np.radians(lat)) ** 2).mean() == pytest.approx(1.0 / 3.0, rel=1e-3)


def test_angle_from_center():
    assert halo.angle_from_center(0.0, 0.0) == pytest.approx(0.0)
    assert halo.angle_from_center(180.0, 0.0) == pytest.approx(180.0)
    assert halo.angle_from_center(40.0, 90.0) == pytest.approx(90.0)
    assert halo.angle_from_center(30.0, 0.0) == pytest.approx(30.0)
