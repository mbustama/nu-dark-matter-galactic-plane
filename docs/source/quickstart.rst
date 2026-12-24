Quickstart
==========

This page goes through the package in the order of the calculation. The comments show what each call returns. The
symbols are those of the paper; :doc:`manual` explains them.

.. code-block:: python

   import numpy as np
   import nudmgp as dm

Throughout, energies and masses are in GeV, cross sections in cm\ :sup:`3` s\ :sup:`-1`, lifetimes in s, and
angles in degrees. The process is ``"annihilation"`` or ``"decay"``, and the channel is one of ``"nue"``,
``"numu"``, ``"nutau"``, ``"nu"`` (the three neutrino flavors in equal parts), ``"tau"``, and ``"b"``.

The halo
--------

The integrals of the dark-matter density along the line of sight, at an angle from the Galactic Center:

.. code-block:: python

   dm.j_factor([1.0, 10.0, 90.0])     # [2.69e24, 1.71e23, 3.61e21] GeV^2 cm^-5: annihilation, Eq. (3)
   dm.d_factor([1.0, 10.0, 90.0])     # [1.78e23, 8.50e22, 1.67e22] GeV cm^-2: decay, Eq. (4)

The halo is the NFW profile of the paper unless another one is named:

.. code-block:: python

   dm.j_factor(10.0, "Burkert")       # [2.31e22]
   dm.halo.scale_density("NFW")       # 0.331 GeV cm^-3, so that the density at the Sun is 0.4 GeV cm^-3
   dm.sky_mean("NFW")                 # (1.21e22, 2.17e22): the means of J and D over the sky

How much of the signal comes from where the neutrinos of the Galactic plane are (Sec. II.D of the paper; the first
call takes about ten seconds):

.. code-block:: python

   shares = dm.sky_shares("NFW")
   shares["band"]                     # {'sky': 0.139, 'annihilation': 0.411, 'decay': 0.176}

Spectra and flavors
-------------------

The spectra come from HDMSpectra :cite:`Bauer:2020jay`, which the package downloads the first time one is needed
(see :doc:`installation`).

.. code-block:: python

   # Neutrinos left in the line, of the two emitted, for annihilation into nu nubar at 100 TeV
   dm.neutrinos_in_line("annihilation", "nu", 1e5)                 # 1.40

   # The line of annihilation into nu_mu anti-nu_mu: at the source, and at Earth after the flavors mix
   dm.spectra.line_at_source("annihilation", "numu", 1e5)          # {'e': 0.0, 'mu': 1.40, 'tau': 0.0}
   dm.spectra.line_at_earth("annihilation", "numu", 1e5)           # {'e': 0.30, 'mu': 0.57, 'tau': 0.53}

   # The spectrum of nu_mu + anti-nu_mu at Earth per decay into b bbar, for a mass of 100 TeV
   energy = np.array([1e3, 1e4, 3e4])
   dm.spectra.at_earth("decay", "b", 1e5, energy)["mu"]            # [3.53e-3, 1.24e-5, 1.92e-7] GeV^-1

   # The probabilities that a neutrino changes flavor on its way to Earth
   dm.flavor_transition_probability()                              # 3 x 3; its diagonal is (0.55, 0.41, 0.39)

Fluxes
------

The flux from the halo of the Milky Way, Eqs. (1) and (2). Without a cross section or a lifetime, the functions
use the reference values of the package, :math:`10^{-24}` cm\ :sup:`3` s\ :sup:`-1` and :math:`10^{27}` s.

.. code-block:: python

   # nu_mu + anti-nu_mu from decay into b bbar, mass 100 TeV, lifetime 1e28 s, 10 degrees from the Galactic Center
   dm.galactic.flux("decay", "b", 1e5, energy, psi=10.0, lifetime=1e28)["mu"]
   # [2.39e-14, 8.38e-17, 1.30e-18] GeV^-1 cm^-2 s^-1 sr^-1

   # the same, averaged over the sky
   dm.galactic.flux("decay", "b", 1e5, energy, lifetime=1e28)["mu"]
   # [6.08e-15, 2.13e-17, 3.30e-19]

   # the line of annihilation into nu nubar, for a cross section of 1e-25 cm^3 s^-1
   dm.galactic.line_flux("annihilation", "nu", 1e5, psi=10.0, sigma_v=1e-25)
   # {'e': 3.16e-14, 'mu': 3.16e-14, 'tau': 3.16e-14} cm^-2 s^-1 sr^-1, at E = 100 TeV

The flux from the rest of the Universe, Eqs. (5) and (6), which is the same from every direction:

.. code-block:: python

   dm.extragalactic.flux("decay", "b", 1e5, energy, lifetime=1e28)["mu"]
   # [2.41e-15, 5.81e-18, 4.33e-20] GeV^-1 cm^-2 s^-1 sr^-1

Both modules also integrate the flux over bins of energy, with the line in the bin that holds it. This is the form
that the analysis of the paper uses:

.. code-block:: python

   edges = np.arange(3.0, 5.51, 0.5)           # bin edges, as log10(E / GeV)
   dm.galactic.bin_integrals("annihilation", "nu", 1e5, edges, psi=10.0, sigma_v=1e-25)["mu"]
   dm.extragalactic.bin_integrals("annihilation", "nu", 1e5, edges, sigma_v=1e-25)["mu"]

The limits of the paper
-----------------------

.. code-block:: python

   # Present limits on the lifetime for decay into nu nubar: NFW halo, 90% C.L.
   mass, lifetime = dm.limits.present("decay", "nu")

   # Projected limits of all eight telescopes on the annihilation cross section into tau+ tau-, at 95% C.L.
   mass, cross_section = dm.limits.projected("all8", "annihilation", "tau")

   # The published limits on decay into nu nubar that the paper compares with
   for curve in dm.limits.published("decay", "nu"):
       print(curve["source"], curve["arxiv"], curve["confidence_level"])

For decay, a limit is the lowest lifetime allowed. For annihilation, it is the highest cross section allowed.

Statistics
----------

.. code-block:: python

   from nudmgp import statistics

   statistics.one_sided_threshold(0.90)                  # 1.64: Delta chi^2 of a limit at 90% C.L.
   statistics.global_threshold(5, 4.0, 0.064)            # 34.7: Delta chi^2(0) for a global 5 sigma, searching
                                                         # 4 decades of mass with a correlation length of 0.064
   dm.limits.unitarity_bound(1e3)                        # 1.5e-19 cm^3 s^-1 at 1 TeV

The figures of the paper
------------------------

.. code-block:: python

   from nudmgp import figures

   figures.set_output_folder("my_figures")
   figures.make("fig1_limits")                           # draws Fig. 1 and saves it as PDF

This needs matplotlib, pandas, and LaTeX; see :doc:`reproducing`.
