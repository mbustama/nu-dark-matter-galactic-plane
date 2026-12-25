Equations and derivations
=========================

This page traces every displayed equation of the paper to its source and gives the derivations of those that were
made for the paper. For each one it says where this package computes it and which check confirms it. Equation
numbers are those of the paper: (1) to (11) in the main text, and (A1), (B1), (B2), and (D1) to (D3) in the
appendices.

Each equation has one of three statuses:

- **Taken**: it is in the cited work, up to notation.
- **Taken with a change**: it starts from an equation of the cited work; the source equation is written out and
  each change is listed.
- **This work**: it was derived or built for the paper.

The paper sets :math:`c = 1`; on this page :math:`c` is written where it helps. :math:`\sv` is the
velocity-averaged annihilation cross section, :math:`\tau` the lifetime, and :math:`m` the mass of the dark-matter
particle.

Summary
-------

.. list-table::
   :header-rows: 1
   :widths: 7 19 27 27 20

   * - Eq.
     - Content
     - Source
     - Code
     - Check
   * - (1)
     - Flux from annihilation in the Galaxy
     - Taken with changes: Eq. (1) of :cite:`IceCube:2023ies`
     - :func:`nudmgp.galactic.flux`, :func:`nudmgp.galactic.bin_integrals`
     - ``test_fluxes.py``
   * - (2)
     - Flux from decay in the Galaxy
     - Taken with changes: Eq. (2) of :cite:`IceCube:2023ies`
     - the same
     - ``test_fluxes.py``
   * - (3)
     - :math:`J(\psi)`
     - Taken with changes: Eq. (3) of :cite:`IceCube:2023ies`
     - :func:`nudmgp.halo.j_factor`
     - ``test_halo.py``
   * - (4)
     - :math:`D(\psi)`
     - Taken with changes: Eq. (3) of :cite:`IceCube:2023ies`
     - :func:`nudmgp.halo.d_factor`
     - ``test_halo.py``
   * - (5)
     - Decay in the rest of the Universe
     - Taken with a change: Eq. (1) of :cite:`IceCube:2018tkk`
     - :func:`nudmgp.extragalactic.flux`, :func:`nudmgp.extragalactic.bin_integrals`
     - ``test_fluxes.py``
   * - (6)
     - Annihilation in the rest of the Universe
     - Taken with changes: Eq. (2.1) of :cite:`Fermi-LAT:2015qzw`
     - the same; :func:`nudmgp.extragalactic.clumping`
     - ``test_fluxes.py``
   * - (7)
     - Expected showers
     - This work: the model of :cite:`Bustamante:2026knw`, with dark matter added
     - not in this package
     - in the paper's analysis
   * - (8)
     - Expected tracks
     - This work
     - not in this package
     - in the paper's analysis
   * - (9)
     - :math:`\chi^2`
     - Taken: the Poisson likelihood ratio :cite:`Cowan:2010js`
     - :func:`nudmgp.statistics.poisson_chi2`, :func:`nudmgp.statistics.prior_chi2`
     - ``test_statistics.py``
   * - (10)
     - Profiled :math:`\Delta\chi^2` and its thresholds
     - Taken: :cite:`Wilks:1938dza,Cowan:2010js`
     - :func:`nudmgp.statistics.one_sided_threshold`
     - ``test_statistics.py``
   * - (11)
     - Expected events of the forecasts
     - This work: the model of :cite:`Bustamante:2026knw`, with the terms of the plane and dark matter
     - not in this package
     - in the paper's analysis
   * - (A1)
     - Background of the tracks from exchanged times
     - This work (the method is standard)
     - not in this package
     - in the paper's analysis
   * - (B1)
     - Dark-matter events
     - This work: a definition
     - not in this package
     - in the paper's analysis
   * - (B2)
     - Flux of a term of the plane
     - This work, after :cite:`IceCube:2026hqk`
     - not in this package; the regions are :data:`nudmgp.halo.REGIONS`
     - ``test_halo.py``
   * - (D1)
     - Generalized NFW profile
     - Taken: standard
     - :func:`nudmgp.halo.generalized_nfw`
     - ``test_halo.py``
   * - (D2)
     - Burkert profile
     - Taken: :cite:`Burkert:1995yz`; parameters of :cite:`Zuriaga-Puig:2026mfz`
     - :func:`nudmgp.halo.burkert`
     - ``test_halo.py``
   * - (D3)
     - Einasto profile
     - Taken: :cite:`Einasto:1965czb`; parameters of :cite:`Zuriaga-Puig:2026mfz`
     - :func:`nudmgp.halo.einasto`
     - ``test_halo.py``

The equations marked "not in this package" belong to the fits of the paper, which need the model of the detectors
of :cite:`Bustamante:2026knw`. Their checks were done on the analysis code of the paper, and are described below.

The signal of dark matter
-------------------------

Equations (1) and (2): the flux from the Galaxy
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The flux of :math:`\nu_\alpha + \bar\nu_\alpha` from annihilation is

.. math::

   \frac{d^2\Phi_\alpha}{dE\,d\Omega} = \frac{\sv}{8\pi m^2}\, J(\psi) \sum_\beta P_{\beta\alpha}\,
   \frac{dN_\beta}{dE} ,

and that from decay is

.. math::

   \frac{d^2\Phi_\alpha}{dE\,d\Omega} = \frac{1}{4\pi m \tau}\, D(\psi) \sum_\beta P_{\beta\alpha}\,
   \frac{dN_\beta}{dE} .

**Source (taken with changes).** Equation (1) of :cite:`IceCube:2023ies` reads

.. math::

   \frac{d\phi_\nu}{dE_\nu} = \frac{1}{4\pi} \frac{\sv}{2 m_\chi^2} \frac{dN_\nu}{dE_\nu}
   \int_{\Delta\Omega}\!\int_{\rm l.o.s.} \rho_\chi^2\, d\ell\, d\Omega ,

and its Eq. (2) reads

.. math::

   \frac{d\phi_\nu}{dE_\nu} = \frac{1}{4\pi} \frac{1}{\tau_\chi m_\chi} \frac{dN_\nu}{dE_\nu}
   \int_{\Delta\Omega}\!\int_{\rm l.o.s.} \rho_\chi\, d\ell\, d\Omega .

That work states that the factor 2 in the denominator of the first assumes that the dark-matter particle is its
own antiparticle. Two changes: ours are per unit solid angle, where theirs are integrated over a region
:math:`\Delta\Omega` of the sky; and ours carry each flavor from production to Earth with :math:`P_{\beta\alpha}`,
where theirs take equal flavors at the detector.

**Derivation.** Let :math:`n = \rho/m` be the number density of dark-matter particles. For particles that are their
own antiparticles, the number of pairs per unit volume is :math:`n^2/2`, so the rate of annihilations per unit
volume is :math:`\sv\, n^2/2 = \sv\, \rho^2/(2m^2)`. Each annihilation emits :math:`dN_\beta/dE` neutrinos of flavor
:math:`\beta` per unit energy, in all directions alike. A volume element at distance :math:`\ell` within the solid
angle :math:`d\Omega` is :math:`\ell^2\, d\ell\, d\Omega`, and its neutrinos cross a sphere of area
:math:`4\pi\ell^2` at Earth. The factors :math:`\ell^2` cancel, and

.. math::

   \frac{d^2\Phi_\beta}{dE\,d\Omega} = \frac{1}{4\pi} \frac{\sv}{2m^2} \frac{dN_\beta}{dE} \int d\ell\; \rho^2
   = \frac{\sv}{8\pi m^2}\, J\, \frac{dN_\beta}{dE} .

For decay, the rate per unit volume is :math:`n/\tau = \rho/(m\tau)`, which gives :math:`D/(4\pi m\tau)` in the
same way. Summing over the flavors at production with the probability :math:`P_{\beta\alpha}` gives Eqs. (1) and
(2).

**Code.** :func:`nudmgp.galactic.prefactor` is the factor in front; :func:`nudmgp.galactic.flux` multiplies it by
the spectrum at Earth; :func:`nudmgp.galactic.bin_integrals` integrates over bins of energy and applies the mixing
of flavors after the integration.

**Check.** ``test_fluxes.py`` types Eqs. (1) and (2), takes the spectrum from HDMSpectra on a grid that is dense
toward the top of the spectrum, and integrates over bins of 0.1 in :math:`\log_{10} E`. For six cases (annihilation
and decay; into :math:`\nu\bar\nu`, single flavors, :math:`\tau^+\tau^-`, and :math:`b\bar{b}`; masses of 32 TeV to
10 PeV), :func:`~nudmgp.galactic.bin_integrals` agrees to :math:`5 \times 10^{-4}` in every bin below the one that
holds the top of the spectrum, and exactly for the line. In the top bin it is lower; see `Numerical accuracy`_.

Equations (3) and (4), and the halo
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. math::

   J(\psi) = \int_0^{\ell_{\rm max}} d\ell\; \rho^2(r)

.. math::

   D(\psi) = \int_0^{\ell_{\rm max}} d\ell\; \rho(r)

with :math:`r = (R_\odot^2 + \ell^2 - 2 R_\odot \ell \cos\psi)^{1/2}`, and the profile
:math:`\rho(r) = \rho_s (r/r_s)^{-1} (1 + r/r_s)^{-2}`.

**Source (taken with changes).** The integrals are those of Eq. (3) of :cite:`IceCube:2023ies`, per unit solid
angle. The law of cosines gives :math:`r`. The upper limit is a choice of the paper: the line of sight is followed
until it is :math:`R_{\rm max} = 200` kpc from the Galactic Center,

.. math::

   \ell_{\rm max} = R_\odot \cos\psi + \sqrt{R_{\rm max}^2 - R_\odot^2 \sin^2\psi} .

The NFW profile is Eq. (1) of :cite:`Navarro:1996gj`. The parameters are those of Appendix B of
:cite:`Zuriaga-Puig:2026mfz`: a density at the Sun of 0.4 GeV cm\ :sup:`-3`, :math:`R_\odot = 8.277` kpc, and
:math:`r_s = 20` kpc. With them, :math:`\rho_s = 0.331` GeV cm\ :sup:`-3`.

**Code.** :func:`nudmgp.halo.line_of_sight` integrates with 300 Gauss-Legendre points in the variable :math:`u`
defined by :math:`\ell - R_\odot\cos\psi = R_\odot \sin\psi\, \sinh u`, in which the peak of the density near the
Galactic Center is smooth.

**Check.** ``test_halo.py`` integrates Eqs. (3) and (4) with an adaptive routine, split around the point of closest
approach, at angles of :math:`0.5^\circ` to :math:`180^\circ`, for the NFW, Burkert, and Einasto profiles and for a
generalized NFW profile of slope 0.5. The package agrees to better than :math:`10^{-9}`. The means over the sky for
the NFW halo are :math:`\bar{J} = 1.21 \times 10^{22}` GeV\ :sup:`2` cm\ :sup:`-5` and
:math:`\bar{D} = 2.17 \times 10^{22}` GeV cm\ :sup:`-2`.

Equations (5) and (6): the rest of the Universe
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

With :math:`c` written, the flux from decay is

.. math::

   \frac{d^2\Phi^{\rm EG}_\alpha}{dE\,d\Omega} = \frac{\Omega_{\rm DM}\,\rho_c\, c}{4\pi m \tau H_0}
   \int_0^\infty \frac{dz}{E_z(z)} \sum_\beta P_{\beta\alpha}
   \left.\frac{dN_\beta}{dE'}\right|_{E' = (1+z)E} ,

and that from annihilation is

.. math::

   \frac{d^2\Phi^{\rm EG}_\alpha}{dE\,d\Omega} = \frac{\sv\,(\Omega_{\rm DM}\,\rho_c)^2\, c}{8\pi m^2 H_0}
   \int_0^{z_{\rm max}} dz\; g(z) \sum_\beta P_{\beta\alpha}
   \left.\frac{dN_\beta}{dE'}\right|_{E' = (1+z)E} ,

with :math:`E_z(z) = [\Omega_m (1+z)^3 + 1 - \Omega_m]^{1/2}` and :math:`g(z) = (1+z)^3 \zeta(z)/E_z(z)`.

**Source, decay (taken with a change).** Equation (1) of :cite:`IceCube:2018tkk` writes the flux as
:math:`[4\pi m_{\rm DM} \tau_{\rm DM}]^{-1}` times the sum of a term of the halo and a cosmological term,

.. math::

   \frac{d\Phi^{\rm Cos.}}{dE_\nu} = \frac{\Omega_{\rm DM}\, \rho_c}{H_0} \int_0^\infty
   \frac{dN_\nu}{d(E_\nu (1+z))} \frac{dz}{\sqrt{\Omega_\Lambda + \Omega_m (1+z)^3}} ,

which is Eq. (5) for one flavor. The change: ours adds the sum over flavors.

**Source, annihilation (taken with changes).** Equation (2.1) of :cite:`Fermi-LAT:2015qzw` reads, for gamma rays,

.. math::

   \frac{d\phi_{\rm DM}}{dE_0} = \frac{c\, \sv (\Omega_{\rm DM} \rho_c)^2}{8\pi m_\chi^2} \int dz\,
   \frac{e^{-\tau(E_0, z)} (1+z)^3 \zeta(z)}{H(z)} \left.\frac{dN}{dE}\right|_{E = E_0 (1+z)} .

Three changes: no absorption, since neutrinos are not absorbed on their way; :math:`H(z) = H_0 E_z(z)` written out;
and the sum over flavors. Figure 1 of that work plots :math:`(1+z)^3 \zeta(z) H_0/H(z)`, which is our
:math:`g(z)`, for a smallest halo of :math:`10^{-6}\,h^{-1} M_\odot`, up to :math:`z = 6`. Its curve "PS (min)" is
the cautious model of the paper; it rests on the method of :cite:`Sefusatti:2014vha`.

**Derivation.** Let :math:`Q(E', z)` be the number of neutrinos emitted per unit comoving volume, time, and energy
:math:`E'` at redshift :math:`z`. Neutrinos emitted in a shell of comoving radius :math:`\chi` and thickness
:math:`d\chi` are spread today over a sphere of area :math:`4\pi\chi^2`. They arrive during a time longer by
:math:`1+z` than the time of emission, and within an energy interval narrower by :math:`1+z`, with
:math:`E = E'/(1+z)`. These two factors cancel, so the shell adds :math:`Q\, d\chi` to the flux per unit area,
time, and energy, and :math:`Q\, d\chi/(4\pi)` per unit solid angle. With :math:`d\chi = c\, dz/H(z)`,

.. math::

   \frac{d^2\Phi}{dE\,d\Omega} = \frac{c}{4\pi} \int_0^\infty \frac{dz}{H(z)}\; Q\big((1+z)E, z\big) .

For decay, the comoving number density of dark matter is constant, :math:`\Omega_{\rm DM}\rho_c/m`, so
:math:`Q = [\Omega_{\rm DM}\rho_c/(m\tau)]\, dN/dE'`, which gives Eq. (5). For annihilation, the rate per unit
physical volume is :math:`\sv \langle\rho^2\rangle/(2m^2)`, where the mean of :math:`\rho^2` is :math:`\zeta(z)`
times the square of the mean density, :math:`\Omega_{\rm DM}\rho_c (1+z)^3`. Per unit comoving volume, this rate is
smaller by :math:`(1+z)^3`, so :math:`Q = \sv (\Omega_{\rm DM}\rho_c)^2 (1+z)^3 \zeta(z)/(2m^2)\, dN/dE'`, which
gives Eq. (6).

**The line.** For a line of :math:`N_\nu` neutrinos at :math:`E' = q`, :math:`dN/dE' = N_\nu\, \delta(E' - q)`,
and the integral over :math:`z` leaves :math:`N_\nu\, w(z_\ell)/E` at :math:`1 + z_\ell = q/E`, with
:math:`w = 1/E_z` for decay and :math:`w = g` for annihilation. The total number of neutrinos of a line from decay
is :math:`N_\nu\, [\Omega_{\rm DM}\rho_c c/(4\pi m\tau)] \int dz/[(1+z)H(z)]`: the decays per comoving volume during
the age of the Universe, :math:`t_0`. For the cosmology of the paper, :math:`H_0 t_0 = 0.951`
(:func:`nudmgp.extragalactic.age_of_universe`).

**Code.** :func:`nudmgp.extragalactic.flux` computes the flux as an integral over the emitted energy,
:math:`dz = dE'/E`, instead of over :math:`z`; the module's page writes the expression. The constants are in
:mod:`nudmgp.constants`: :math:`h = 0.674`, :math:`\Omega_m = 0.315`, and :math:`\Omega_{\rm DM} h^2 = 0.120`, from
the abstract of :cite:`Planck:2018vyg`; :math:`\rho_c/h^2 = 1.0537 \times 10^{-5}` GeV cm\ :sup:`-3`; and
:math:`c/H_0 = 9.2503 \times 10^{27}\,h^{-1}` cm. :func:`nudmgp.extragalactic.clumping` interpolates :math:`g(z)`
from the values read from the figure and sets it to zero beyond :math:`z = 6`.

**Check.** ``test_fluxes.py`` computes :math:`\rho_c` and :math:`c/H_0` from Newton's constant, the speed of light,
and the parsec, and finds the values of the package to :math:`2 \times 10^{-4}`. It then integrates Eqs. (5) and
(6) over :math:`z`, as printed, on a grid that is dense at both ends of the integral, and finds the flux of the
package to within 1%, for decay and annihilation into :math:`\nu\bar\nu` at 0.1--0.2 PeV and for decay into
:math:`b\bar{b}` at 1 PeV. The values :math:`g(0) = 8.3 \times 10^4`, :math:`4.4 \times 10^5`, and
:math:`1.1 \times 10^6` of the three models are those that the paper quotes.

Spectra, the line, and the mixing
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

**Source.** The spectra are those of HDMSpectra :cite:`Bauer:2020jay`. That work defines :math:`x = 2E/m` for
decay and obtains annihilation by replacing :math:`m` with :math:`2m`; its code takes the scale :math:`q = m/2`
for decay and :math:`q = m` for annihilation. The package calls it with :math:`x = E/q` and divides by :math:`q`,
so :math:`dN/dE = (dN/dx)/q`. For a neutrino channel, HDMSpectra returns the coefficient of :math:`\delta(1 - x)`
apart; this is the number of neutrinos left in the line. The probability
:math:`P_{\beta\alpha} = \sum_i |U_{\beta i}|^2 |U_{\alpha i}|^2` is the standard average of the oscillations over
many oscillation lengths :cite:`Learned:1994wg,Bustamante:2015waa`.

**Check.** ``test_spectra.py``: for annihilation into :math:`\nu\bar\nu`, the neutrinos left in the line, of 2, are
1.92, 1.71, 1.40, and 1.06 at :math:`m = 1` TeV, 10 TeV, 100 TeV, and 1 PeV, as the paper prints. For decay at the
same masses they are 1.95, 1.79, 1.50, and 1.16. In every channel, the line and the continuum together carry less
energy than the pair of particles had. ``test_oscillations.py``: with the mixing parameters of NuFIT 6.1 for normal
ordering :cite:`Esteban:2024eli,NuFIT61` (:math:`\sin^2\theta_{12} = 0.3088`, :math:`\sin^2\theta_{23} = 0.470`,
:math:`\sin^2\theta_{13} = 0.02248`, :math:`\delta_{\rm CP} = 212^\circ`), :math:`P_{ee}`, :math:`P_{\mu\mu}`, and
:math:`P_{\tau\tau}` are 0.55, 0.41, and 0.39; :math:`P_{\mu e}` and :math:`P_{\tau e}` are 0.22 and 0.24; and the
composition of pion decay at Earth is (0.326, 0.343, 0.330). Each row and column of :math:`P` adds up to 1, so
three flavors in equal parts stay equal for any mixing parameters.

Where the signal is on the sky
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

:func:`nudmgp.halo.sky_shares` integrates :math:`J` and :math:`D` on a grid in Galactic coordinates that is
refined toward the Galactic Center. For the NFW halo:

.. list-table::
   :header-rows: 1
   :widths: 40 20 20 20

   * - Region
     - Sky
     - Annihilation
     - Decay
   * - Band, :math:`|b| < 8^\circ`
     - 13.9%
     - 41.1%
     - 17.6%
   * - Inner segment, :math:`|l| < 40^\circ`, :math:`|b| < 8^\circ`
     - 3.1%
     - 37.4%
     - 9.4%
   * - Two lobes
     - 6.7%
     - 48.5%
     - 17.3%

The paper prints these to the percent, with one difference: for the lobes and annihilation it prints 47%, which is
the share on the sky map of its analysis, made of pixels :math:`0.9^\circ` wide (46.7%). The lobes touch the
Galactic Center, where one pixel holds much of the signal of annihilation. ``test_halo.py`` reproduces both
values; the second from the map of Fig. 2, which the package ships.

The present search
------------------

Equation (7): the showers
~~~~~~~~~~~~~~~~~~~~~~~~~

In bin :math:`i` of measured energy, the expected number of showers is

.. math::

   \mu_i(s, \boldsymbol\theta) = B_i + \sum_p \theta_p\, G_{p,i} + s \Big( V_i + \sum_p \theta_p\, X_{p,i} \Big) .

Here :math:`s` is the strength of the signal (:math:`\sv` or :math:`1/\tau`, relative to a reference value),
:math:`B_i` is the number of events without dark matter at the nominal values of the parameters, :math:`\theta_p`
is the shift of parameter :math:`p` from its nominal value, :math:`G_{p,i}` is the change in the number of events
per unit of :math:`\theta_p`, :math:`V_i` is the number of dark-matter events at :math:`s = 1`, and
:math:`X_{p,i}` is its change per unit of :math:`\theta_p`.

Every number of events is computed for the livetime that IceCube states in the release of this sample,
304 047 105 s, which is 9.63 years of 365.25 days :cite:`IceCube:GalacticPlaneData`. At the nominal values of the
parameters, the model without dark matter then holds 59 518 events. The sample has 59 592.

**Source (this work).** The model without dark matter is that of :cite:`Bustamante:2026knw`, summed over the sky
and written to first order in its parameters. The last term was added for the paper: it makes the parameters of
the detector change the dark-matter events as they change the other events.

**Check (on the analysis code of the paper).** The fit of Eq. (7) with the :math:`\chi^2` of Eq. (9) was repeated
with a different minimization routine. Without dark matter, 66 of the 84 energy bins lie within :math:`1\sigma` of
the fitted model, as the paper prints, and for ten cases the limits of the two routines agree to 0.3% at 90% C.L.
and to :math:`10^{-4}` at 95% C.L.

Equation (8): the tracks
~~~~~~~~~~~~~~~~~~~~~~~~

In bin :math:`k` of right ascension of group :math:`g` (a range of declination and of measured energy), the
expected number of tracks is

.. math::

   \mu_{gk}(s, \lambda_g, \eta, \epsilon) = \lambda_g\, b_{gk} + s\,(1 + w_N\, \eta)
   \big( S_{gk} + \epsilon\, \Delta S_{gk} \big) ,

where :math:`b_{gk}` is the distribution of tracks without dark matter [Eq. (A1)], :math:`\lambda_g \geq 0` is its
free level in each group, :math:`S_{gk}` is the signal of the halo, and :math:`\eta` and :math:`\epsilon` describe
uncertainties of :math:`w_N = 11\%` in its normalization and of 5% in its energy scale, each with a unit Gaussian
prior. :math:`\Delta S_{gk}` is half the difference of the signals with the measured energies scaled by 1.05 and by
0.95.

**Source (this work).** Built for the paper. The widths are the priors of :cite:`Bustamante:2026knw` for this
sample.

**Check (on the analysis code of the paper).** For synthetic groups with a signal, Eq. (8) minimized over all
:math:`\lambda_g`, :math:`\eta`, and :math:`\epsilon` at once gives the same :math:`\chi^2` as the analysis code,
which minimizes over them in turn, to 0.02 in :math:`\chi^2`.

Equations (9) and (10): the statistic and its thresholds
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. math::

   \chi^2(s, \boldsymbol\theta) = 2 \sum_i \left[ \mu_i - n_i + n_i \ln\frac{n_i}{\mu_i} \right]
   + \sum_p \left( \frac{\theta_p - c_p}{w_p} \right)^2

.. math::

   \Delta\chi^2(s) = \min_{\boldsymbol\theta}\, \chi^2(s, \boldsymbol\theta)
   - \min_{s' \geq 0,\, \boldsymbol\theta}\, \chi^2(s', \boldsymbol\theta)

**Source (taken).** The first sum is :math:`-2\ln` of the ratio of the Poisson likelihood of :math:`n_i` given
:math:`\mu_i` to its largest value, reached at :math:`\mu_i = n_i`:

.. math::

   -2 \sum_i \big[ n_i \ln\mu_i - \mu_i - (n_i \ln n_i - n_i) \big] .

The limit is one-sided. With :math:`Z = \Phi^{-1}(1 - \alpha)`, where :math:`\Phi` is the cumulative distribution
of a unit Gaussian, the limit at confidence level :math:`1 - \alpha` is where :math:`\Delta\chi^2 = Z^2` (Sec. 3.6
of :cite:`Cowan:2010js`): :math:`1.2816^2 = 1.642` at 90% and :math:`1.6449^2 = 2.706` at 95%. The significance
:math:`[\Delta\chi^2(0)]^{1/2}` is Eq. (53) of :cite:`Cowan:2010js`. For two parameters, :math:`\Delta\chi^2 = 2.30`
is 68.3% C.L. and 6.18 is 95.4% C.L., that is, :math:`1\sigma` and :math:`2\sigma`.

**Code and check.** :func:`nudmgp.statistics.poisson_chi2`, :func:`nudmgp.statistics.one_sided_threshold`, and
:func:`nudmgp.statistics.two_parameter_confidence_level`; ``test_statistics.py`` compares the first with the
Poisson probabilities of SciPy.

The global significance
~~~~~~~~~~~~~~~~~~~~~~~

The paper states that the probability that, without dark matter, :math:`\Delta\chi^2(0)` exceeds :math:`c` at any
mass is about :math:`p_{\rm local} + [L/(2\pi\ell)]\, e^{-c/2}`.

**Source (taken with changes).** Equation (1) of :cite:`Gross:2010qma` bounds the probability that the largest value
of a statistic over a parameter exceeds :math:`c` by the probability at a fixed value of the parameter plus the
expected number of times that the statistic rises above :math:`c`. For one degree of freedom, its Eqs. (2) and (3)
give that number at any :math:`c` from its value at a reference level :math:`c_0`, as
:math:`\langle N(c_0) \rangle\, e^{-(c - c_0)/2}`, with :math:`\langle N(c_0) \rangle` counted in a small set of
simulations. Its footnote 2 treats a strength bounded at zero. Two changes in our formula: the one-sided form, and
the expected number of crossings computed in closed form for a correlation of Gaussian shape, instead of counted in
simulations.

**Derivation.** Without dark matter, let :math:`z(x)` be the signed significance at :math:`x = \log_{10} m`: a
Gaussian process of zero mean and unit variance, with :math:`\Delta\chi^2(0) = \max(z, 0)^2` because
:math:`s \geq 0`. The largest :math:`\Delta\chi^2(0)` in the range exceeds :math:`c` if :math:`z` is already above
:math:`\sqrt{c}` at the lower end of the range, or if it crosses :math:`\sqrt{c}` upward inside the range. For a
stationary Gaussian process with correlation :math:`\rho(\Delta)` between points :math:`\Delta` apart, the expected
number of upward crossings of a level :math:`u` per unit :math:`x` is given by Rice's formula,

.. math::

   \frac{1}{2\pi} \sqrt{-\rho''(0)}\; e^{-u^2/2} .

For :math:`\rho(\Delta) = e^{-\Delta^2/(2\ell^2)}`, :math:`-\rho''(0) = 1/\ell^2`. Over a range :math:`L`,

.. math::

   P\big( \max \Delta\chi^2(0) > c \big) \simeq \big[ 1 - \Phi(\sqrt{c}) \big] + \frac{L}{2\pi\ell}\, e^{-c/2} ,

which is the formula of the paper with :math:`p_{\rm local} = 1 - \Phi(\sqrt{c})`. It holds for large :math:`c`,
when two crossings are rare.

The length :math:`\ell` is measured from fits to simulated data that hold a signal at mass :math:`a`, with the mass
fixed at a trial value :math:`b`. For large samples, the expected significance at :math:`b` is that at :math:`a`
times the correlation between the two, so the ratio of :math:`\Delta\chi^2(0)` at :math:`b` to that at :math:`a`
is :math:`\rho(a, b)^2`. The values found are in :data:`nudmgp.statistics.CORRELATION_LENGTHS`.

**Code and check.** :func:`nudmgp.statistics.global_p_value` and :func:`nudmgp.statistics.global_threshold`. With
the measured lengths (0.064--0.090 decades), :math:`L = 4` for decay, and :math:`L = \log_{10}(6.81~{\rm PeV}/1~{\rm
TeV}) = 3.83` for annihilation, the thresholds are 17.1--17.8 at a global :math:`3\sigma` and 34.0--34.7 at
:math:`5\sigma`, as the paper prints. ``test_statistics.py`` simulates 40 000 Gaussian processes with
:math:`\ell = 0.08` and :math:`L = 4`; they exceed :math:`c = 12` and 16 as often as the formula says, within the
statistical error. At :math:`c = 9`, where two crossings are not rare, the formula is about 5% high. Rice's formula
itself was not read at its source; the simulation confirms it. The search of the paper tries a grid of masses, not
a continuous range. The largest value on a grid is never above the largest value on the range, so the thresholds
are cautious.

Equation (A1): the background of the tracks
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. math::

   b_{gk} \propto \sum_{e \in g} \frac{1}{n_e - 1} \sum_{e' \neq e}
   \mathbb{1}\big[ \varphi_e + \omega_\oplus (t_{e'} - t_e) \in k \big]

Here :math:`e` runs over the events of the group, :math:`e'` over the other events of the same season and band of
declination, of which there are :math:`n_e - 1`; :math:`\varphi_e` and :math:`t_e` are the right ascension and the
time of event :math:`e`; :math:`\omega_\oplus` is the rate of rotation of the Earth; and the bracket is 1 when the
moved event falls in bin :math:`k` of right ascension.

**Source (this work).** Exchanging the times of events, which keeps their directions in the detector, is a
standard way to estimate a background from data. The closed form, which is the expectation over all exchanges, was
written for the paper. The rate is one turn per sidereal day:
:math:`360^\circ\,(1 + 1/365.2422) = 360.9856^\circ` per day.

**Check (on the analysis code of the paper).** The analysis code computes the sum over pairs as a convolution. For
4 000 synthetic events, uneven in time and in right ascension, the sum over every pair, as printed, gives the same
totals, and normalized shapes that differ by at most :math:`2 \times 10^{-4}`.

The forecasts
-------------

Equations (11), (B1), and (B2)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. math::

   \mu_i(s, \boldsymbol\theta, \boldsymbol\Phi_0, \boldsymbol\gamma) = B_i + \sum_p \theta_p\, G_{p,i}
   + \sum_k \Pi_{k,i}(\Phi_{0,k}, \gamma_k, \boldsymbol\theta) + s \Big( V_i + \sum_p \theta_p\, X_{p,i} \Big)

.. math::

   V_i = \Delta t \sum_\alpha \int dE \int d\Omega\; \frac{d^2\Phi_\alpha}{dE\,d\Omega}\, A_\alpha(E, \Omega)\,
   R_\alpha(i \,|\, E, \Omega)

.. math::

   \frac{d^2\Phi_{k,\alpha}}{dE\,d\Omega} = f_\alpha^{\pi}\, \Phi_{0,k} \left( \frac{E}{E_0} \right)^{-\gamma_k}
   M_k(\Omega)

**Source (this work).** Equation (11) is the expectation of the fit of :cite:`Bustamante:2026knw`, with the terms
of the plane, :math:`\Pi_{k,i}`, and the dark-matter term added. Equation (B1) is the definition of an expected
number of events from a flux, an exposure time :math:`\Delta t`, an effective area :math:`A_\alpha`, and a
response :math:`R_\alpha`. Equation (B2) gives each term of the plane a power law with flux :math:`\Phi_{0,k}` at
:math:`E_0 = 5` TeV, the flavor composition of pion decay at Earth, :math:`f^\pi_\alpha = (0.326, 0.343, 0.330)`,
and a map :math:`M_k` that is 1 inside its region and 0 outside. The regions follow the fit of IceCube in three
segments of Galactic longitude within :math:`|b| < 8^\circ` :cite:`IceCube:2026hqk`: the three segments; in the
longitudes of each, four strips of latitude, at :math:`8^\circ`--:math:`12^\circ`, :math:`12^\circ`--:math:`20^\circ`,
:math:`20^\circ`--:math:`30^\circ`, and :math:`30^\circ`--:math:`90^\circ` in :math:`|b|`; and the two lobes of
the Fermi bubbles, ellipses centered :math:`25^\circ` above and below the Galactic Center with half-axes of
:math:`20^\circ` in longitude and :math:`25^\circ` in latitude (:func:`nudmgp.halo.in_lobes`).

**Check (on the analysis code of the paper).** The forecasts need the responses of the telescopes, so Eq. (11) was
compared with the code by reading, not recomputed. The dark-matter events of Eq. (B1) were recomputed for the
showers of the present search, without the response model, from the effective area that IceCube released for the
sample and the fluxes of Eqs. (1), (2), (5), and (6). For ten cases, the totals agree with those of the model to
0.1%--3% for the Galaxy (6% for decay into :math:`\nu\bar\nu` at 10 PeV) and to 0.1%--2.4% for the rest of the
Universe.

Equations (D1) to (D3): the other halos
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. math::

   \rho(r) = \frac{\rho_s}{(r/r_s)^{\gamma}\, (1 + r/r_s)^{3 - \gamma}}

.. math::

   \rho(r) = \frac{\rho_s}{(1 + r/r_s)\,[1 + (r/r_s)^2]}

.. math::

   \rho(r) = \rho_s \exp\left\{ -\frac{2}{\alpha_E} \left[ \left(\frac{r}{r_s}\right)^{\alpha_E} - 1 \right]
   \right\}

**Source (taken).** The generalized NFW profile reduces to NFW at :math:`\gamma = 1`. The Burkert profile is that
of :cite:`Burkert:1995yz`, which writes it as :math:`\rho_0 r_0^3/[(r + r_0)(r^2 + r_0^2)]`. The Einasto profile
:cite:`Einasto:1965czb` has its standard form. The parameters are those of Appendix B of
:cite:`Zuriaga-Puig:2026mfz`: :math:`r_s = 12.67` kpc for Burkert, and :math:`\alpha_E = 0.17` with
:math:`r_s = 20` kpc for Einasto. Every halo has a density of 0.4 GeV cm\ :sup:`-3` at the Sun.

**Code and check.** :func:`nudmgp.halo.generalized_nfw`, :func:`nudmgp.halo.burkert`, and
:func:`nudmgp.halo.einasto`; ``test_halo.py`` compares :math:`J` and :math:`D` for each with the adaptive
integration of the printed forms, as for the NFW profile.

Formulas in the text
--------------------

**Unitarity (Sec. V).** Equation (6) of :cite:`Smirnov:2019ngs`, after :cite:`Griest:1989wd`, bounds the cross
section of the partial wave of total angular momentum :math:`J` by :math:`4\pi (2J + 1)/(m^2 v_{\rm rel})`, with
:math:`v_{\rm rel}` of order :math:`10^{-3}` in galaxies today. For :math:`J = 0`, :math:`m = 1` TeV, and
:math:`v_{\rm rel} = 10^{-3}`, :math:`4\pi/(m^2 v_{\rm rel}) = 1.257 \times 10^{-2}` GeV\ :sup:`-2`. Times
:math:`(\hbar c)^2 = 3.894 \times 10^{-28}` GeV\ :sup:`2` cm\ :sup:`2` and :math:`c = 2.998 \times 10^{10}` cm
s\ :sup:`-1`, this is :math:`1.47 \times 10^{-19}` cm\ :sup:`3` s\ :sup:`-1`
(:func:`nudmgp.limits.unitarity_bound`).

**Thermal relics (Sec. IV.C).** The cross section :math:`2.2 \times 10^{-26}` cm\ :sup:`3` s\ :sup:`-1` is that of
:cite:`Steigman:2012nb` for masses above 10 GeV. The strongest projected limit of all eight telescopes on
annihilation into :math:`\nu\bar\nu`, at 90% C.L., is :math:`4.4 \times 10^{-26}` cm\ :sup:`3` s\ :sup:`-1`, at
14.7 TeV: twice that value.

Numerical accuracy
------------------

With electroweak corrections, the continuum of the neutrino channels, and also that of :math:`\tau^+\tau^-`, has a
narrow peak just below the largest energy :math:`q`. For :math:`\nu_e \to \nu_e` at :math:`m = 1` PeV,
:math:`dN/dx` rises to about 4 at :math:`1 - x \simeq 10^{-3}` and falls to zero at :math:`x = 1`.

:func:`nudmgp.galactic.bin_integrals` integrates each bin of energy with the trapezoid rule on 24 intervals, equal
in :math:`\log E`, as the analysis of the paper does. This does not resolve the peak in the bin that holds
:math:`q`. For bins of 0.1 in :math:`\log_{10} E`, the sum of the line and the continuum in that bin is lower than
the exact one by 1.1% for annihilation and decay into :math:`\nu\bar\nu` at 0.1--0.2 PeV, and by 4.9% for decay at
10 PeV. In the other bins the function is exact to :math:`2 \times 10^{-4}`. The flux from the rest of the
Universe has the same peak, moved to lower energies by the redshift; there
:func:`nudmgp.extragalactic.bin_integrals` differs by up to 3%--6% in single bins at the highest masses.

The effect removes signal, so the limits of the paper are weaker than they would be without it, by at most these
shares. Its size on the limits was not measured. To resolve the peak, raise ``n_sub`` in
:func:`~nudmgp.galactic.bin_integrals`; ``test_fluxes.py`` checks that the difference then goes away.

What the checks do not cover
----------------------------

- The fits of the forecasts were not run again for these checks: Eq. (11), the terms of the plane, and the
  discovery and measurement runs were compared with the code by reading it.
- The fit of the tracks was checked on synthetic data, not on the events themselves.
- The curves of the clumping of dark matter were read from the lines of Fig. 1 of :cite:`Fermi-LAT:2015qzw` by a
  script, and compared with the figure by eye at four redshifts.
- Rice's formula and the original works for the Einasto profile and for the unitarity bound
  :cite:`Einasto:1965czb,Griest:1989wd` were not read at their sources; the forms used were compared with later
  works that quote them, and Rice's formula with a simulation.
