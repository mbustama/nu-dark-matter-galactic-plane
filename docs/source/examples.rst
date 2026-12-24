Examples
========

The folder ``notebooks/`` of the repository holds four notebooks. The first three use the default settings of
matplotlib and need no LaTeX. They are saved with their outputs, so GitHub shows them without running them.

``01_halo_and_sky.ipynb``
   The three halos of the paper, the integrals :math:`J` and :math:`D` along the line of sight, the signal on the
   sky, and how much of it comes from the band of the Galactic plane and from the lobes of the Fermi bubbles. It
   reproduces the numbers of Sec. II.D of the paper. It runs in about ten seconds.

``02_spectra_and_fluxes.ipynb``
   The neutrinos left in the line, the spectra of the channels, the mixing of flavors, the flux from the Galaxy, and
   the flux from the rest of the Universe for the three models of the clumping of dark matter. It reproduces the
   numbers of Secs. II.B and II.C. It needs the table of HDMSpectra and runs in about twenty seconds.

``03_limits_and_statistics.ipynb``
   The limits of the paper next to the published ones, the thresholds of the statistic, the global significance,
   and the comparison with the cross section of a thermal relic and with the bound from unitarity. It runs in a
   few seconds.

``paper_figures.ipynb``
   Every figure of the paper, each with an explanation of what it shows, redrawn from the numbers that the package
   ships. It needs LaTeX and runs in about a minute.

To run them:

.. code-block:: bash

   pip install ".[notebooks]"
   jupyter lab notebooks/

The first three are written by ``tools/build_notebooks.py``, which also runs them.
