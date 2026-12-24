r"""Every input of the calculation, with its source.

The values are those of the paper. Lengths in the halo are in kpc, densities in GeV cm\ :sup:`-3`, energies and
masses in GeV, cross sections in cm\ :sup:`3` s\ :sup:`-1`, and lifetimes in s.
"""
import math

# -- Units ---------------------------------------------------------------------------------------------------------

KPC_CM = 3.0857e21
"""One kiloparsec in cm."""

# -- The halo of the Milky Way (Sec. II.A and Appendix D of the paper) ---------------------------------------------

R_SUN_KPC = 8.277
"""Distance from the Sun to the Galactic Center, in kpc, as in Appendix B of :cite:`Zuriaga-Puig:2026mfz`."""

RHO_SUN = 0.4
"""Dark-matter density at the Sun, in GeV cm\\ :sup:`-3`, as in Appendix B of :cite:`Zuriaga-Puig:2026mfz`.
Every profile is normalized to it."""

HALO_EDGE_KPC = 200.0
"""Distance from the Galactic Center, in kpc, up to which the lines of sight are integrated (a choice of the
paper)."""

NFW_SCALE_RADIUS_KPC = 20.0
"""Scale radius of the NFW profile, in kpc :cite:`Zuriaga-Puig:2026mfz`. The Einasto profile has the same one."""

BURKERT_SCALE_RADIUS_KPC = 12.67
"""Scale radius of the Burkert profile, in kpc :cite:`Zuriaga-Puig:2026mfz`."""

EINASTO_ALPHA = 0.17
"""Shape parameter of the Einasto profile :cite:`Zuriaga-Puig:2026mfz`."""

# -- Strength of the signal -----------------------------------------------------------------------------------------

SIGMA_V_REF = 1e-24
"""Reference annihilation cross section, in cm\\ :sup:`3` s\\ :sup:`-1`. The fluxes are computed at this value
unless another one is given; they are proportional to it."""

TAU_REF = 1e27
"""Reference lifetime, in s. The fluxes are computed at this value unless another one is given; they are
inversely proportional to it."""

# -- Cosmology (Sec. II.B), from the abstract of Planck 2018 --------------------------------------------------------

H_LITTLE = 0.674
"""Hubble constant in units of 100 km s\\ :sup:`-1` Mpc\\ :sup:`-1` :cite:`Planck:2018vyg`."""

OMEGA_M = 0.315
"""Fraction of the critical density in matter :cite:`Planck:2018vyg`. The universe is taken flat, so the fraction
in the cosmological constant is ``1 - OMEGA_M``."""

OMEGA_DM_H2 = 0.120
"""Fraction of the critical density in dark matter, times ``H_LITTLE**2`` :cite:`Planck:2018vyg`."""

RHO_CRIT_H2 = 1.0537e-5
"""Critical density divided by ``H_LITTLE**2``, in GeV cm\\ :sup:`-3`. It is :math:`3 H_0^2 / (8\\pi G)` for
:math:`H_0 = 100` km s\\ :sup:`-1` Mpc\\ :sup:`-1`."""

HUBBLE_LENGTH_CM = 9.2503e27 / H_LITTLE
"""The Hubble length, :math:`c / H_0`, in cm (2997.92 Mpc divided by ``H_LITTLE``)."""

RHO_DM = OMEGA_DM_H2 * RHO_CRIT_H2
"""Mean density of dark matter in the Universe today, :math:`\\Omega_{\\rm DM} \\rho_c`, in GeV cm\\ :sup:`-3`."""

Z_MAX_CLUMPING = 6.0
"""Largest redshift from which annihilation in the rest of the Universe is counted. Figure 1 of
:cite:`Fermi-LAT:2015qzw`, which gives the clumping of dark matter, ends there."""

# -- Neutrino mixing (Sec. II.C): NuFIT 6.1, normal mass ordering, with the atmospheric data of Super-Kamiokande ----

SIN2_THETA12 = 0.3088
""":math:`\\sin^2\\theta_{12}`, best fit of NuFIT 6.1 :cite:`Esteban:2024eli,NuFIT61`."""

SIN2_THETA23 = 0.470
""":math:`\\sin^2\\theta_{23}`, best fit of NuFIT 6.1 :cite:`Esteban:2024eli,NuFIT61`."""

SIN2_THETA13 = 0.02248
""":math:`\\sin^2\\theta_{13}`, best fit of NuFIT 6.1 :cite:`Esteban:2024eli,NuFIT61`."""

DELTA_CP_DEG = 212.0
"""CP-violating phase, in degrees, best fit of NuFIT 6.1 :cite:`Esteban:2024eli,NuFIT61`."""

# -- The Galactic plane on the sky (Secs. II.D and IV.A) ------------------------------------------------------------

BAND_HALF_WIDTH_DEG = 8.0
"""Half width in Galactic latitude of the band where IceCube measured the neutrinos of the Galactic plane, in
degrees :cite:`IceCube:2026hqk`."""

INNER_SEGMENT_HALF_LENGTH_DEG = 40.0
"""Half length in Galactic longitude of the inner segment of the band, in degrees :cite:`IceCube:2026hqk`."""

LOBE_CENTER_LATITUDE_DEG = 25.0
"""Galactic latitude of the center of each of the two lobes that stand for the Fermi bubbles, in degrees (one lobe
at this latitude, the other at its negative)."""

LOBE_HALF_AXES_DEG = (20.0, 25.0)
"""Half axes of each lobe, an ellipse, in Galactic longitude and latitude, in degrees."""

# -- Statistics (Sec. III.A) ----------------------------------------------------------------------------------------

DELTA_CHI2_90 = 1.6424
"""Value of :math:`\\Delta\\chi^2` at a one-sided limit of 90% C.L., :math:`[\\Phi^{-1}(0.90)]^2`."""

DELTA_CHI2_95 = 2.71
"""Value of :math:`\\Delta\\chi^2` at a one-sided limit of 95% C.L., :math:`[\\Phi^{-1}(0.95)]^2`, rounded as in
the analysis."""

MASS_RANGE_DECADES = {"decay": 4.0, "annihilation": math.log10(6.81e6 / 1e3)}
"""Range of dark-matter masses that the search covers, in decades. It is 1 TeV to 10 PeV for decay and 1 TeV to
6.81 PeV for annihilation."""

# -- Constants of nature used for the numbers quoted in the text -----------------------------------------------------

HBARC2_GEV2_CM2 = 3.8938e-28
""":math:`(\\hbar c)^2` in GeV\\ :sup:`2` cm\\ :sup:`2`."""

C_CM_S = 2.99792458e10
"""Speed of light in cm s\\ :sup:`-1`."""

# -- The masses of the paper -----------------------------------------------------------------------------------------

MASSES_GEV = tuple(10.0 ** (3.0 + k / 6.0) for k in range(25))
"""The 25 dark-matter masses of the paper, in GeV, six per decade from 1 TeV to 10 PeV. For annihilation the
results stop at the 24th, 6.81 PeV."""
