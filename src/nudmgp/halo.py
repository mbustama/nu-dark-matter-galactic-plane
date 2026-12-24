"""The dark-matter halo of the Milky Way and its integrals along the line of sight.

This module holds the density profiles of the paper, Eqs. (D1) to (D3) and the NFW profile of Sec. II.A, and the
two integrals that set where on the sky the signal comes from, Eqs. (3) and (4):

.. math::

   J(\\psi) = \\int_0^{\\ell_{\\rm max}} d\\ell\\; \\rho^2(r)

for annihilation, and

.. math::

   D(\\psi) = \\int_0^{\\ell_{\\rm max}} d\\ell\\; \\rho(r)

for decay. Here :math:`\\psi` is the angle between the line of sight and the Galactic Center, :math:`\\ell` is
the distance from Earth, and :math:`r = (R_\\odot^2 + \\ell^2 - 2 R_\\odot \\ell \\cos\\psi)^{1/2}` is the distance
from the Galactic Center. It also computes the share of the signal that comes from the regions of the sky where
the neutrinos of the Galactic plane are (Sec. II.D).

All distances are in kpc and all angles in degrees. :math:`J` is in GeV\\ :sup:`2` cm\\ :sup:`-5` and :math:`D`
in GeV cm\\ :sup:`-2`, both per unit solid angle.
"""
import functools

import numpy as np

from . import constants as const

PROFILES = ("NFW", "Burkert", "Einasto")
"""Names of the three halos of the paper. NFW is the halo of the main results."""


# -- Density profiles -------------------------------------------------------------------------------------------------
# Each function returns the shape of the profile, rho / rho_s. density() normalizes it to the density at the Sun.

def nfw(r, scale_radius=const.NFW_SCALE_RADIUS_KPC):
    """Shape of the Navarro-Frenk-White profile, :math:`\\rho/\\rho_s`.

    .. math::

       \\frac{\\rho(r)}{\\rho_s} = \\left(\\frac{r}{r_s}\\right)^{-1} \\left(1 + \\frac{r}{r_s}\\right)^{-2}

    Taken: Eq. (1) of :cite:`Navarro:1996gj`. It is Eq. (D1) of the paper with :math:`\\gamma = 1`.

    Parameters
    ----------
    r : float or ndarray
        Distance from the Galactic Center, in kpc.
    scale_radius : float, optional
        The scale radius :math:`r_s`, in kpc.

    Returns
    -------
    float or ndarray
        The density in units of :math:`\\rho_s`.
    """
    x = r / scale_radius
    return 1.0 / (x * (1 + x) ** 2)


def generalized_nfw(r, inner_slope, scale_radius=const.NFW_SCALE_RADIUS_KPC):
    """Shape of the generalized NFW profile, Eq. (D1) of the paper.

    .. math::

       \\frac{\\rho(r)}{\\rho_s} = \\left(\\frac{r}{r_s}\\right)^{-\\gamma}
       \\left(1 + \\frac{r}{r_s}\\right)^{\\gamma - 3}

    Taken: the standard generalization of the NFW profile; :math:`\\gamma = 1` gives it back. The paper leaves
    the inner slope :math:`\\gamma` free between 0 and 1.4 in one of its checks (Appendix D).

    Parameters
    ----------
    r : float or ndarray
        Distance from the Galactic Center, in kpc.
    inner_slope : float
        The inner slope :math:`\\gamma`.
    scale_radius : float, optional
        The scale radius :math:`r_s`, in kpc.

    Returns
    -------
    float or ndarray
        The density in units of :math:`\\rho_s`.
    """
    x = r / scale_radius
    return 1.0 / (x ** inner_slope * (1 + x) ** (3 - inner_slope))


def burkert(r, scale_radius=const.BURKERT_SCALE_RADIUS_KPC):
    """Shape of the Burkert profile, Eq. (D2) of the paper.

    .. math::

       \\frac{\\rho(r)}{\\rho_s} = \\left[\\left(1 + \\frac{r}{r_s}\\right)
       \\left(1 + \\frac{r^2}{r_s^2}\\right)\\right]^{-1}

    Taken: :cite:`Burkert:1995yz`, with the scale radius of :cite:`Zuriaga-Puig:2026mfz`. The profile has a core
    of constant density instead of a cusp.

    Parameters
    ----------
    r : float or ndarray
        Distance from the Galactic Center, in kpc.
    scale_radius : float, optional
        The scale radius :math:`r_s`, in kpc.

    Returns
    -------
    float or ndarray
        The density in units of :math:`\\rho_s`.
    """
    x = r / scale_radius
    return 1.0 / ((1 + x) * (1 + x ** 2))


def einasto(r, scale_radius=const.NFW_SCALE_RADIUS_KPC, alpha=const.EINASTO_ALPHA):
    """Shape of the Einasto profile, Eq. (D3) of the paper.

    .. math::

       \\frac{\\rho(r)}{\\rho_s} = \\exp\\left\\{-\\frac{2}{\\alpha_E}
       \\left[\\left(\\frac{r}{r_s}\\right)^{\\alpha_E} - 1\\right]\\right\\}

    Taken: :cite:`Einasto:1965czb`, with the parameters of :cite:`Zuriaga-Puig:2026mfz`.

    Parameters
    ----------
    r : float or ndarray
        Distance from the Galactic Center, in kpc.
    scale_radius : float, optional
        The scale radius :math:`r_s`, in kpc.
    alpha : float, optional
        The shape parameter :math:`\\alpha_E`.

    Returns
    -------
    float or ndarray
        The density in units of :math:`\\rho_s`.
    """
    return np.exp(-2.0 / alpha * ((r / scale_radius) ** alpha - 1.0))


_SHAPES = {"NFW": nfw, "Burkert": burkert, "Einasto": einasto}


def shape(profile):
    """The function :math:`\\rho(r)/\\rho_s` of a profile.

    Parameters
    ----------
    profile : str or callable
        ``"NFW"``, ``"Burkert"`` or ``"Einasto"``; or ``"gNFW:<slope>"`` for a generalized NFW profile with that
        inner slope, such as ``"gNFW:0.5"``; or a function of the distance from the Galactic Center, in kpc, that
        returns the density in any units.

    Returns
    -------
    callable
        The function of ``r`` in kpc.
    """
    if callable(profile):
        return profile
    if profile in _SHAPES:
        return _SHAPES[profile]
    if isinstance(profile, str) and profile.startswith("gNFW:"):
        slope = float(profile.split(":")[1])
        return lambda r: generalized_nfw(r, slope)
    raise ValueError(f"unknown profile {profile!r}: use one of {PROFILES}, 'gNFW:<slope>', or a function of r")


def scale_density(profile="NFW", r_sun=const.R_SUN_KPC, rho_sun=const.RHO_SUN):
    """The density :math:`\\rho_s` that gives a profile the chosen density at the Sun.

    The paper sets :math:`\\rho_s` so that :math:`\\rho(R_\\odot) = 0.4` GeV cm\\ :sup:`-3`, which for the NFW
    profile gives :math:`\\rho_s = 0.331` GeV cm\\ :sup:`-3`.

    Parameters
    ----------
    profile : str or callable, optional
        The profile, as in :func:`shape`.
    r_sun : float, optional
        Distance from the Sun to the Galactic Center, in kpc.
    rho_sun : float, optional
        Density at the Sun, in GeV cm\\ :sup:`-3`.

    Returns
    -------
    float
        :math:`\\rho_s`, in GeV cm\\ :sup:`-3`.
    """
    return rho_sun / shape(profile)(r_sun)


def density(r, profile="NFW", r_sun=const.R_SUN_KPC, rho_sun=const.RHO_SUN):
    """Dark-matter density at a distance ``r`` from the Galactic Center.

    Parameters
    ----------
    r : float or ndarray
        Distance from the Galactic Center, in kpc.
    profile : str or callable, optional
        The profile, as in :func:`shape`.
    r_sun : float, optional
        Distance from the Sun to the Galactic Center, in kpc.
    rho_sun : float, optional
        Density at the Sun, in GeV cm\\ :sup:`-3`.

    Returns
    -------
    float or ndarray
        The density, in GeV cm\\ :sup:`-3`.
    """
    return scale_density(profile, r_sun, rho_sun) * shape(profile)(r)


# -- Integrals along the line of sight --------------------------------------------------------------------------------

@functools.lru_cache(maxsize=None)
def _gauss_legendre(n):
    """Points and weights of the Gauss-Legendre rule with ``n`` points, computed once."""
    return np.polynomial.legendre.leggauss(n)


def line_of_sight(profile, cos_psi, edge=const.HALO_EDGE_KPC, n=300, sin_psi=None, r_sun=None, rho_sun=None):
    """The integrals :math:`J` and :math:`D` along lines of sight, Eqs. (3) and (4) of the paper.

    Taken with a change: the integrals of Eq. (3) of :cite:`IceCube:2023ies`, here per unit solid angle instead of
    integrated over a region of the sky. The upper limit is a choice of the paper: the line of sight is followed
    until it is ``edge`` away from the Galactic Center,

    .. math::

       \\ell_{\\rm max} = R_\\odot \\cos\\psi + \\sqrt{R_{\\rm max}^2 - R_\\odot^2 \\sin^2\\psi} .

    The integration variable is :math:`u`, defined by :math:`\\ell - R_\\odot \\cos\\psi = R_\\odot \\sin\\psi\\,
    \\sinh u`. In it the peak of the density near the point of closest approach to the Galactic Center is smooth,
    so that 300 Gauss-Legendre points give :math:`J` and :math:`D` to better than one part in :math:`10^{12}` for
    the halos of the paper.

    Parameters
    ----------
    profile : str or callable
        The profile, as in :func:`shape`.
    cos_psi : float or ndarray
        Cosine of the angle :math:`\\psi` between the line of sight and the Galactic Center.
    edge : float, optional
        Distance from the Galactic Center at which the integrals stop, in kpc.
    n : int, optional
        Number of Gauss-Legendre points.
    sin_psi : float or ndarray, optional
        Sine of :math:`\\psi`. Give it for directions closer than about :math:`10^{-6}` degrees to the Galactic
        Center, where it cannot be recovered from the cosine.
    r_sun : float, optional
        Distance from the Sun to the Galactic Center, in kpc. The default is that of the paper.
    rho_sun : float, optional
        Density at the Sun, in GeV cm\\ :sup:`-3`. The default is that of the paper.

    Returns
    -------
    J : ndarray
        :math:`J(\\psi)`, in GeV\\ :sup:`2` cm\\ :sup:`-5` per unit solid angle.
    D : ndarray
        :math:`D(\\psi)`, in GeV cm\\ :sup:`-2` per unit solid angle.
    """
    f = shape(profile)
    r_sun = const.R_SUN_KPC if r_sun is None else r_sun
    rho_sun = const.RHO_SUN if rho_sun is None else rho_sun
    norm = rho_sun / f(r_sun)
    cos_psi = np.clip(cos_psi, -1.0, 1.0)
    sin_psi = np.sqrt(1.0 - cos_psi ** 2) if sin_psi is None else np.asarray(sin_psi, float)
    s0 = r_sun * cos_psi                          # distance along the line to the point closest to the center
    p = np.maximum(r_sun * sin_psi, 1e-12)        # distance of that point from the center
    smax = s0 + np.sqrt(np.maximum(edge ** 2 - p ** 2, 0.0))
    ua, ub = np.arcsinh((0.0 - s0) / p), np.arcsinh((smax - s0) / p)
    x, w = _gauss_legendre(n)
    u = 0.5 * (ub - ua)[..., None] * x + 0.5 * (ub + ua)[..., None]
    ds = p[..., None] * np.cosh(u) * 0.5 * (ub - ua)[..., None] * w
    r = p[..., None] * np.cosh(u)                 # r^2 = p^2 + (s - s0)^2
    rho = norm * f(r)
    return (rho ** 2 * ds).sum(-1) * const.KPC_CM, (rho * ds).sum(-1) * const.KPC_CM


def j_factor(psi, profile="NFW", **kwargs):
    """:math:`J(\\psi)`, Eq. (3) of the paper, for annihilation.

    Parameters
    ----------
    psi : float or ndarray
        Angle between the line of sight and the Galactic Center, in degrees.
    profile : str or callable, optional
        The profile, as in :func:`shape`.
    **kwargs
        Passed to :func:`line_of_sight`.

    Returns
    -------
    ndarray
        :math:`J`, in GeV\\ :sup:`2` cm\\ :sup:`-5` per unit solid angle.
    """
    psi = np.radians(np.atleast_1d(np.asarray(psi, float)))
    return line_of_sight(profile, np.cos(psi), sin_psi=np.sin(psi), **kwargs)[0]


def d_factor(psi, profile="NFW", **kwargs):
    """:math:`D(\\psi)`, Eq. (4) of the paper, for decay.

    Parameters
    ----------
    psi : float or ndarray
        Angle between the line of sight and the Galactic Center, in degrees.
    profile : str or callable, optional
        The profile, as in :func:`shape`.
    **kwargs
        Passed to :func:`line_of_sight`.

    Returns
    -------
    ndarray
        :math:`D`, in GeV cm\\ :sup:`-2` per unit solid angle.
    """
    psi = np.radians(np.atleast_1d(np.asarray(psi, float)))
    return line_of_sight(profile, np.cos(psi), sin_psi=np.sin(psi), **kwargs)[1]


def angle_from_center(longitude, latitude):
    """Angle between a direction and the Galactic Center.

    Parameters
    ----------
    longitude, latitude : float or ndarray
        Galactic longitude :math:`l` and latitude :math:`b`, in degrees.

    Returns
    -------
    float or ndarray
        The angle :math:`\\psi`, in degrees, with :math:`\\cos\\psi = \\cos l \\cos b`.
    """
    c = np.cos(np.radians(longitude)) * np.cos(np.radians(latitude))
    return np.degrees(np.arccos(np.clip(c, -1.0, 1.0)))


# -- The signal on the sky --------------------------------------------------------------------------------------------

def _refined_edges(xmax, step, xmin=1e-4, nlog=80):
    """Edges of cells from 0 to ``xmax`` degrees: spaced by a constant factor from ``xmin`` to ``step``, then by
    ``step``. The fine cells near zero resolve the cusp of the halo at the Galactic Center."""
    geo = np.geomspace(xmin, step, nlog)
    uni = np.arange(step, xmax + 1e-9, step)
    return np.concatenate(([0.0], geo, uni[1:]))


def sky_grid(profile="NFW", edge=const.HALO_EDGE_KPC, step=0.25):
    """:math:`J` and :math:`D` on a grid that covers one quarter of the sky.

    The halo is the same on both sides of the Galactic Center and above and below the Galactic plane, so one
    quarter of the sky is enough: longitudes from 0 to 180 degrees and latitudes from 0 to 90 degrees. The cells
    are ``step`` wide, and finer toward :math:`l = 0` and :math:`b = 0`.

    Parameters
    ----------
    profile : str or callable, optional
        The profile, as in :func:`shape`.
    edge : float, optional
        Distance from the Galactic Center at which the integrals stop, in kpc.
    step : float, optional
        Width of the cells away from the Galactic Center, in degrees.

    Returns
    -------
    dict
        ``"longitude"`` and ``"latitude"``: the centers of the cells, in degrees; ``"solid_angle"``: the solid
        angle of each cell, in sr, with shape (longitudes, latitudes); ``"J"`` and ``"D"``: the two integrals at
        the center of each cell, with the same shape.
    """
    le = _refined_edges(180.0, step)
    be = _refined_edges(90.0, step)
    lc, bc = 0.5 * (le[1:] + le[:-1]), 0.5 * (be[1:] + be[:-1])
    dom = np.outer(np.radians(np.diff(le)), np.diff(np.sin(np.radians(be))))
    J = np.empty((lc.size, bc.size))
    D = np.empty_like(J)
    cb = np.cos(np.radians(bc))
    for i in range(lc.size):
        J[i], D[i] = line_of_sight(profile, np.cos(np.radians(lc[i])) * cb, edge)
    return dict(longitude=lc, latitude=bc, solid_angle=dom, J=J, D=D)


def sky_mean(profile="NFW", edge=const.HALO_EDGE_KPC):
    """Means of :math:`J` and :math:`D` over the whole sky.

    Both depend only on the angle :math:`\\psi` from the Galactic Center, so the mean over the sky is

    .. math::

       \\bar{J} = \\frac{1}{2} \\int_0^\\pi d\\psi\\, \\sin\\psi\\; J(\\psi) ,

    and likewise for :math:`D`. For the NFW halo of the paper they are :math:`1.21 \\times 10^{22}`
    GeV\\ :sup:`2` cm\\ :sup:`-5` and :math:`2.17 \\times 10^{22}` GeV cm\\ :sup:`-2`.

    Parameters
    ----------
    profile : str or callable, optional
        The profile, as in :func:`shape`.
    edge : float, optional
        Distance from the Galactic Center at which the integrals stop, in kpc.

    Returns
    -------
    J_mean, D_mean : float
        The two means, per unit solid angle.
    """
    # rings around the Galactic Center, narrow near it, where a cusp peaks; each weighted by its solid angle
    edges = np.radians(np.concatenate((np.geomspace(1e-5, 1.0, 400), np.linspace(1.0, 180.0, 1791)[1:])))
    mid, width = 0.5 * (edges[1:] + edges[:-1]), np.diff(edges)
    weight = np.sin(mid) * np.sin(0.5 * width)            # (cos a - cos b) / 2, the share of the sky in the ring
    J, D = line_of_sight(profile, np.cos(mid), edge, sin_psi=np.sin(mid))
    return float((J * weight).sum() / weight.sum()), float((D * weight).sum() / weight.sum())


@functools.lru_cache(maxsize=8)
def _sky_grid_cached(profile, edge, step):
    return sky_grid(profile, edge, step)


def in_band(longitude, latitude):
    """Whether a direction is in the band of the Galactic plane, :math:`|b| < 8^\\circ`.

    Parameters
    ----------
    longitude, latitude : float or ndarray
        Galactic longitude and latitude, in degrees. The longitude can be in either of the ranges
        :math:`[-180, 180]` or :math:`[0, 360]`.

    Returns
    -------
    bool or ndarray
    """
    return np.abs(latitude) < const.BAND_HALF_WIDTH_DEG + 0.0 * np.asarray(longitude)


def in_inner_segment(longitude, latitude):
    """Whether a direction is in the inner segment of the band, :math:`|l| < 40^\\circ` and :math:`|b| < 8^\\circ`.

    Parameters
    ----------
    longitude, latitude : float or ndarray
        Galactic longitude and latitude, in degrees.

    Returns
    -------
    bool or ndarray
    """
    lon = (np.asarray(longitude, float) + 180.0) % 360.0 - 180.0
    return (np.abs(lon) < const.INNER_SEGMENT_HALF_LENGTH_DEG) & (np.abs(latitude) < const.BAND_HALF_WIDTH_DEG)


def in_lobes(longitude, latitude):
    """Whether a direction is in one of the two lobes that stand for the Fermi bubbles.

    Each lobe is an ellipse centered on :math:`l = 0`, at :math:`b = +25^\\circ` or :math:`b = -25^\\circ`, with
    half axes of :math:`20^\\circ` in longitude and :math:`25^\\circ` in latitude, so both touch the Galactic
    Center (Sec. IV.A of the paper).

    Parameters
    ----------
    longitude, latitude : float or ndarray
        Galactic longitude and latitude, in degrees.

    Returns
    -------
    bool or ndarray
    """
    lon = (np.asarray(longitude, float) + 180.0) % 360.0 - 180.0
    a, b = const.LOBE_HALF_AXES_DEG
    return (lon / a) ** 2 + ((np.abs(latitude) - const.LOBE_CENTER_LATITUDE_DEG) / b) ** 2 <= 1.0


REGIONS = {"band": in_band, "inner segment": in_inner_segment, "lobes": in_lobes}
"""The regions of the sky of Sec. II.D of the paper, each with the function that tells whether a direction is in
it."""


def sky_shares(profile="NFW", edge=const.HALO_EDGE_KPC, step=0.25):
    """Share of the sky and of the Galactic signal in the band, the inner segment and the lobes.

    These are the numbers of Sec. II.D of the paper. For the NFW halo, the band covers 14% of the sky and holds
    41% of the signal of annihilation and 18% of that of decay. The first call for a halo takes about 15 seconds,
    because it integrates the halo on the grid of :func:`sky_grid`.

    Parameters
    ----------
    profile : str or callable, optional
        The profile, as in :func:`shape`.
    edge : float, optional
        Distance from the Galactic Center at which the integrals stop, in kpc.
    step : float, optional
        Width of the cells of the grid, in degrees.

    Returns
    -------
    dict
        For each region of :data:`REGIONS`, a dictionary with the fraction of the sky that it covers (``"sky"``),
        and the fractions of :math:`J` (``"annihilation"``) and of :math:`D` (``"decay"``) that it holds.
    """
    g = _sky_grid_cached(profile, edge, step) if isinstance(profile, str) else sky_grid(profile, edge, step)
    lon, lat = np.meshgrid(g["longitude"], g["latitude"], indexing="ij")
    dom = g["solid_angle"]
    out = {}
    for name, inside in REGIONS.items():
        m = inside(lon, lat)
        out[name] = dict(sky=float(dom[m].sum() / dom.sum()),
                         annihilation=float((g["J"] * dom)[m].sum() / (g["J"] * dom).sum()),
                         decay=float((g["D"] * dom)[m].sum() / (g["D"] * dom).sum()))
    return out


# -- The pixels of the analysis ---------------------------------------------------------------------------------------

def healpix_centers(nside):
    """Galactic coordinates of the centers of the HEALPix pixels, in the RING ordering.

    The sky maps of the analysis are stored on these pixels, with :math:`N_{\\rm side} = 64` (pixels 0.9 degrees
    wide) for the map of Fig. 2 of the paper. This function gives the direction of each pixel without the
    ``healpy`` package.

    Parameters
    ----------
    nside : int
        The HEALPix resolution parameter. The map has :math:`12 N_{\\rm side}^2` pixels.

    Returns
    -------
    longitude, latitude : ndarray
        Galactic longitude, in :math:`[0, 360)` degrees, and latitude, in degrees, of each pixel.
    """
    pix = np.arange(12 * nside ** 2, dtype=np.int64)
    npix, ncap = 12 * nside ** 2, 2 * nside * (nside - 1)
    z, phi = np.empty(pix.shape), np.empty(pix.shape)
    n = pix < ncap                                              # the northern cap
    i = ((1 + np.sqrt(1 + 2 * pix[n])) // 2).astype(np.int64)
    j = pix[n] - 2 * i * (i - 1) + 1
    z[n], phi[n] = 1 - i ** 2 / (3.0 * nside ** 2), (j - 0.5) * np.pi / (2 * i)
    e = (pix >= ncap) & (pix < npix - ncap)                     # the belt around the equator
    p = pix[e] - ncap
    i = p // (4 * nside) + nside
    j = p % (4 * nside) + 1
    fodd = np.where((i + nside) % 2 == 1, 1.0, 0.5)
    z[e], phi[e] = 4.0 / 3 - 2 * i / (3.0 * nside), (j - fodd) * np.pi / (2 * nside)
    so = pix >= npix - ncap                                     # the southern cap
    p = npix - pix[so]
    i = ((1 + np.sqrt(2 * p - 1)) // 2).astype(np.int64)
    j = 4 * i + 1 - (p - 2 * i * (i - 1))
    z[so], phi[so] = -1 + i ** 2 / (3.0 * nside ** 2), (j - 0.5) * np.pi / (2 * i)
    return np.degrees(phi), 90.0 - np.degrees(np.arccos(np.clip(z, -1, 1)))
