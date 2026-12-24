Manual
======

This page explains the calculation in the order of the paper, and names the function that does each step.
:doc:`provenance` gives the source and the derivation of each equation.

Units: energies and masses in GeV, lengths in the halo in kpc, densities in GeV cm\ :sup:`-3`, cross sections in
cm\ :sup:`3` s\ :sup:`-1`, lifetimes in s, and angles in degrees. Every flux is the sum of neutrinos and
antineutrinos of one flavor. All inputs are in :mod:`nudmgp.constants`, each with its source.

1. The question
---------------

Dark-matter particles of mass :math:`m` may annihilate in pairs, with velocity-averaged cross section
:math:`\sv`, or decay, with lifetime :math:`\tau`. Each annihilation or decay produces a pair of Standard Model
particles: neutrinos, or particles whose decays yield neutrinos. The paper considers masses between 1 TeV and
10 PeV (:data:`~nudmgp.constants.MASSES_GEV`) and six channels (:data:`~nudmgp.spectra.CHANNELS`).

The neutrinos come from two places: the halo of the Milky Way, from which they are brightest toward the Galactic
Center, and the rest of the Universe, from which they arrive equally from all directions. The Milky Way also emits
high-energy neutrinos of its own, from its plane :cite:`IceCube:2023ame`, which are brightest toward the Galactic
Center too. A search for dark matter that uses the directions of the neutrinos must tell the two apart.

2. The halo and the sky
-----------------------

The flux from a direction is proportional to an integral of the dark-matter density :math:`\rho` along the line of
sight. For annihilation, whose rate grows with the square of the density, the integral is

.. math::

   J(\psi) = \int_0^{\ell_{\rm max}} d\ell\; \rho^2\!\left(\sqrt{R_\odot^2 + \ell^2 - 2 R_\odot \ell \cos\psi}\right) ,

and for decay it is

.. math::

   D(\psi) = \int_0^{\ell_{\rm max}} d\ell\; \rho\!\left(\sqrt{R_\odot^2 + \ell^2 - 2 R_\odot \ell \cos\psi}\right) .

Here :math:`\psi` is the angle between the line of sight and the Galactic Center, :math:`\ell` is the distance from
Earth, and :math:`R_\odot = 8.277` kpc is the distance from the Sun to the Galactic Center. The integrals stop
where the line of sight is 200 kpc from the Galactic Center. :func:`~nudmgp.halo.j_factor` and
:func:`~nudmgp.halo.d_factor` compute them; :func:`~nudmgp.halo.line_of_sight` is the routine behind both.

The halo of the main results has the Navarro-Frenk-White profile :cite:`Navarro:1995iw,Navarro:1996gj`,
:math:`\rho(r) = \rho_s (r/r_s)^{-1} (1 + r/r_s)^{-2}`, with :math:`r_s = 20` kpc and :math:`\rho_s` set so that the
density at the Sun is 0.4 GeV cm\ :sup:`-3` :cite:`Zuriaga-Puig:2026mfz`. The paper repeats its analysis for the
Burkert :cite:`Burkert:1995yz` and Einasto :cite:`Einasto:1965czb` profiles, and for a generalized NFW profile
whose inner slope is free (:func:`~nudmgp.halo.burkert`, :func:`~nudmgp.halo.einasto`,
:func:`~nudmgp.halo.generalized_nfw`). Any function of :math:`r` can be passed as a profile.

Because :math:`J` grows with :math:`\rho^2`, the signal of annihilation is more concentrated toward the Galactic
Center than that of decay. :func:`~nudmgp.halo.sky_shares` computes how much of each signal comes from three
regions:

- the band :math:`|b| < 8^\circ` in Galactic latitude, where IceCube measured the neutrinos of the Galactic plane
  :cite:`IceCube:2026hqk`;
- its inner segment, :math:`|l| < 40^\circ` in Galactic longitude;
- two lobes above and below the Galactic Center, which stand for the Fermi bubbles.

For the NFW halo, the band covers 14% of the sky and holds 41% of the signal of annihilation and 18% of that of
decay.

3. Spectra and flavors
----------------------

The spectrum of neutrinos per annihilation or decay, :math:`dN_\beta/dE` for the flavor :math:`\beta` at the
source, comes from HDMSpectra :cite:`Bauer:2020jay`, which includes the electroweak corrections that matter for
heavy dark matter :cite:`Ciafaloni:2010ti,Cirelli:2010xx`. The largest energy that a neutrino can have is
:math:`q = m` for annihilation and :math:`q = m/2` for decay (:func:`~nudmgp.spectra.largest_energy`).

In the neutrino channels, the two neutrinos are emitted with :math:`E = q`, a line in the spectrum. Through
electroweak corrections, the neutrinos radiate :math:`W` and :math:`Z` bosons. This leaves fewer than two of them
in the line (:func:`~nudmgp.spectra.neutrinos_in_line`) and adds a continuum of neutrinos of lower energy
(:func:`~nudmgp.spectra.at_source`). The functions of the package always treat the two parts separately, because a
line is not a function of energy.

On the way to Earth the flavors mix. Over Galactic and cosmological distances the oscillations average out, and a
:math:`\nu_\beta` arrives as a :math:`\nu_\alpha` with probability

.. math::

   P_{\beta\alpha} = \sum_{i=1}^{3} |U_{\beta i}|^2\, |U_{\alpha i}|^2 ,

where :math:`U` is the lepton mixing matrix (:func:`~nudmgp.oscillations.flavor_transition_probability`). The
spectrum at Earth is :math:`\sum_\beta P_{\beta\alpha}\, dN_\beta/dE` (:func:`~nudmgp.spectra.at_earth`,
:func:`~nudmgp.spectra.line_at_earth`).

4. The flux from the Galaxy
---------------------------

For annihilation, the flux of :math:`\nu_\alpha + \bar\nu_\alpha` per unit energy and solid angle is

.. math::

   \frac{d^2\Phi_\alpha}{dE\,d\Omega} = \frac{\sv}{8\pi m^2}\, J(\psi) \sum_\beta P_{\beta\alpha}\,
   \frac{dN_\beta}{dE} ,

and for decay it is

.. math::

   \frac{d^2\Phi_\alpha}{dE\,d\Omega} = \frac{1}{4\pi m \tau}\, D(\psi) \sum_\beta P_{\beta\alpha}\,
   \frac{dN_\beta}{dE} .

:func:`nudmgp.galactic.flux` computes the continuum of either, for a direction or averaged over the sky, and
:func:`nudmgp.galactic.line_flux` the flux of the line. The analysis of the paper needs the flux integrated over
bins of neutrino energy, because the responses of the detectors are stored in such bins:
:func:`nudmgp.galactic.bin_integrals` does this and puts the line in the bin that holds it.

5. The flux from the rest of the Universe
-----------------------------------------

Dark matter outside the Milky Way adds a flux that is the same from every direction. A neutrino emitted at
redshift :math:`z` with energy :math:`E'` arrives with :math:`E = E'/(1+z)`. For decay,

.. math::

   \frac{d^2\Phi^{\rm EG}_\alpha}{dE\,d\Omega} = \frac{\Omega_{\rm DM}\,\rho_c}{4\pi m \tau H_0}
   \int_0^\infty \frac{dz}{E_z(z)} \sum_\beta P_{\beta\alpha} \left.\frac{dN_\beta}{dE'}\right|_{E' = (1+z)E} ,

where :math:`H_0` is the Hubble constant, :math:`\rho_c` the critical density, :math:`\Omega_{\rm DM}` the fraction
of it in dark matter, and :math:`E_z(z) = [\Omega_m (1+z)^3 + 1 - \Omega_m]^{1/2}`
(:func:`~nudmgp.extragalactic.hubble_function`), in units with :math:`c = 1`. For annihilation,

.. math::

   \frac{d^2\Phi^{\rm EG}_\alpha}{dE\,d\Omega} = \frac{\sv\,(\Omega_{\rm DM}\,\rho_c)^2}{8\pi m^2 H_0}
   \int_0^{z_{\rm max}} dz\; g(z) \sum_\beta P_{\beta\alpha} \left.\frac{dN_\beta}{dE'}\right|_{E' = (1+z)E} ,

with :math:`g(z) = (1+z)^3 \zeta(z)/E_z(z)`. The factor :math:`\zeta(z)` says by how much the clumping of dark
matter into halos raises the mean rate of annihilation. It depends on how the properties of halos too small to be
simulated are extrapolated, and the predictions for it differ by more than a factor of ten
:cite:`Fermi-LAT:2015qzw`. The package ships three of them (:func:`~nudmgp.extragalactic.clumping`); the paper uses
the lowest, which it calls the cautious model, for its main results. The integral stops at :math:`z_{\rm max} = 6`.

:func:`nudmgp.extragalactic.flux` computes both, and :func:`nudmgp.extragalactic.bin_integrals` integrates them
over bins of energy. The line of a neutrino channel arrives spread over all energies below :math:`q`, each from the
redshift that brings the line down to that energy.

For decay into :math:`\nu\bar\nu`, this flux is 0.54--0.71 times the Galactic flux averaged over the sky, counting
neutrinos above 1 TeV, for masses of 10 TeV to 10 PeV. For annihilation with the cautious model, it is 0.16--0.22
times.

6. From fluxes to events, and the fits
--------------------------------------

This step is not in the package. In the paper, the fluxes above are turned into expected numbers of events with the
effective area and the response of each telescope [Eq. (B1)], from the detector model of
:cite:`Bustamante:2026knw`. The events are then compared with data:

- **The present search** fits IceCube's public showers :cite:`IceCube:2023ame` in bins of measured energy
  [Eq. (7)] and its public tracks :cite:`IceCube:2026ifi` in bins of right ascension [Eq. (8)]. The background of
  the tracks comes from the events themselves, by exchanging their times [Eq. (A1)].
- **The forecasts** fit simulated events of up to eight telescopes in bins of energy and direction [Eq. (11)]. The
  neutrinos of the Galactic plane enter the fit through 16 terms, each with a free flux [Eq. (B2)].

:doc:`provenance` writes out these equations and says where each comes from.

7. The statistical test
-----------------------

Both searches use the same statistic, the Poisson likelihood ratio with Gaussian priors on the nuisance parameters
[Eq. (9)]; :func:`~nudmgp.statistics.poisson_chi2` and :func:`~nudmgp.statistics.prior_chi2` are its two sums.
Limits and significances are read from its difference to the best fit, :math:`\Delta\chi^2(s)`, minimized over the
nuisance parameters [Eq. (10)], where :math:`s` is the strength of the signal: :math:`\sv` or :math:`1/\tau`
relative to a reference value.

- The limit at 90% C.L. is where :math:`\Delta\chi^2 = 1.64`; at 95% C.L., 2.71. They are one-sided, because the
  strength cannot be negative (:func:`~nudmgp.statistics.one_sided_threshold`).
- The local significance of a signal at a fixed mass is :math:`[\Delta\chi^2(0)]^{1/2}`
  (:func:`~nudmgp.statistics.significance`).
- A search tries many masses, so a discovery is claimed only at a global significance. The probability that,
  without dark matter, :math:`\Delta\chi^2(0)` exceeds :math:`c` at any mass is about
  :math:`p_{\rm local} + [L/(2\pi\ell)]\, e^{-c/2}`, where :math:`L` is the range of masses searched, in decades,
  and :math:`\ell` is the distance in :math:`\log_{10} m` over which the significances stay correlated
  (:func:`~nudmgp.statistics.global_p_value`, :func:`~nudmgp.statistics.global_threshold`).

8. The limits
-------------

:mod:`nudmgp.limits` returns the results: the present limits, for three halos and six channels, and the median
projected limits of three sets of telescopes. It also returns the published limits that the paper compares with,
and computes two reference values for annihilation: the cross section of a thermal relic
:cite:`Steigman:2012nb` and the bound from unitarity :cite:`Griest:1989wd,Smirnov:2019ngs`
(:func:`~nudmgp.limits.unitarity_bound`).
