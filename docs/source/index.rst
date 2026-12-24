nudmgp: high-energy neutrinos from dark matter and from the Galactic plane
==========================================================================

**nudmgp** is the code and the data behind the paper *Dark matter or the Galactic plane? Present and future
high-energy neutrino limits on dark matter decay and annihilation* (M. Bustamante).

Dark matter heavier than about 1 TeV that decays or annihilates would produce high-energy neutrinos. From the halo of
the Milky Way, they would be brightest toward the Galactic Center, where the neutrinos of the Galactic plane
:cite:`IceCube:2023ame` are brightest too. The paper searches for these neutrinos in IceCube's public events, and
forecasts what future neutrino telescopes could find if their analysis fits the neutrinos of the Galactic plane
together with dark matter.

The package computes

- the dark-matter halo of the Milky Way and its integrals along the line of sight, which set where on the sky the
  signal comes from;
- the neutrino spectra per annihilation or decay, with HDMSpectra :cite:`Bauer:2020jay`, and the flavors with which
  the neutrinos arrive at Earth;
- the neutrino fluxes from the halo and from the rest of the Universe;
- the thresholds of the statistical test, including the threshold for a discovery when the mass of the dark matter
  is not known in advance.

It also holds every limit of the paper, the published limits that the paper compares with, and the numbers and the
code that redraw every figure of the paper. Its tests hold it to the numbers printed in the paper.

The package does not contain the fits of the paper to IceCube's events or its forecasts for future telescopes. They
need the model of the detectors of :cite:`Bustamante:2026knw` and were run on a computing cluster. Their results are
here, and :doc:`provenance` gives the source and the derivation of every equation of the paper, including those of
the fits.

.. tip::
   **New here?** Install it with ``pip install .`` at the top of the repository, then find where the signal is:

   .. code-block:: python

      import nudmgp as dm

      dm.j_factor(10.0)     # 1.71e23 GeV^2 cm^-5: annihilation, 10 degrees from the Galactic Center, Eq. (3)
      dm.d_factor(10.0)     # 8.50e22 GeV cm^-2: decay, Eq. (4)

   The :doc:`quickstart` continues from here.

.. toctree::
   :maxdepth: 2
   :caption: Getting started

   installation
   quickstart
   examples

.. toctree::
   :maxdepth: 2
   :caption: Manual

   manual
   provenance
   reproducing

.. toctree::
   :maxdepth: 2
   :caption: Reference

   api_reference
   references
   citing
