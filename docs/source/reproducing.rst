Reproducing the paper
=====================

What the package reproduces
---------------------------

The package computes the signal of dark matter of Sec. II of the paper and the thresholds of its statistical test.
It ships the results of the fits and forecasts of Secs. III to V: every limit, and the numbers behind every figure.
The fits themselves are not in the package: they need the model of the detectors of :cite:`Bustamante:2026knw`, the
events released by IceCube :cite:`IceCube:2023ame,IceCube:2026ifi`, and, for the forecasts, a computing cluster.

One command reproduces the numbers and the figures:

.. code-block:: bash

   pip install ".[plot]"
   python scripts/reproduce.py numbers      # the numbers of the text that the package computes   (half a minute)
   python scripts/reproduce.py figures      # every figure of the paper, into figures/             (1 minute)
   python scripts/reproduce.py all

Everything runs on one core. ``numbers`` writes ``results/numbers.txt``, which lists each number next to the value
printed in the paper. ``figures`` redraws the figures from the data that the package ships. The folders
``results/`` and ``figures/`` already hold the files behind the paper.

From the paper to the code
--------------------------

.. list-table::
   :header-rows: 1
   :widths: 44 18 38

   * - Result of the paper
     - Where
     - Function
   * - Flux from the halo
     - Eqs. (1), (2)
     - :func:`nudmgp.galactic.flux`, :func:`nudmgp.galactic.line_flux`, :func:`nudmgp.galactic.bin_integrals`
   * - :math:`J` and :math:`D`
     - Eqs. (3), (4)
     - :func:`nudmgp.halo.j_factor`, :func:`nudmgp.halo.d_factor`
   * - Flux from the rest of the Universe
     - Eqs. (5), (6)
     - :func:`nudmgp.extragalactic.flux`, :func:`nudmgp.extragalactic.bin_integrals`
   * - Rest of the Universe over the Galaxy: 0.54--0.71 for decay and 0.16--0.22 for annihilation
     - Sec. II.B
     - ``scripts/reproduce.py numbers``
   * - Neutrinos left in the line: 1.92, 1.71, 1.40, 1.06
     - Sec. II.C
     - :func:`nudmgp.spectra.neutrinos_in_line`
   * - Probabilities 0.55, 0.41, 0.39; 0.22, 0.24
     - Secs. II.C, V
     - :func:`nudmgp.oscillations.flavor_transition_probability`
   * - Share of the sky and of the signal in the band, the inner segment, and the lobes
     - Sec. II.D
     - :func:`nudmgp.halo.sky_shares`
   * - Thresholds of the limits, 1.64 and 2.71
     - Sec. III.A
     - :func:`nudmgp.statistics.one_sided_threshold`
   * - Thresholds for a discovery at a global significance, 17.1--17.8 and 34.0--34.7
     - Sec. III.A
     - :func:`nudmgp.statistics.paper_global_thresholds`
   * - Present and projected limits
     - Figs. 1, 8, 9
     - :func:`nudmgp.limits.present`, :func:`nudmgp.limits.projected`
   * - Projected limit of all eight at twice the cross section of thermal relics
     - Sec. IV.C
     - :func:`nudmgp.limits.projected`, :data:`nudmgp.limits.THERMAL_RELIC_CROSS_SECTION`
   * - Bound from unitarity, :math:`1.5 \times 10^{-19}` cm\ :sup:`3` s\ :sup:`-1` at 1 TeV
     - Sec. V
     - :func:`nudmgp.limits.unitarity_bound`
   * - Other halos
     - Eqs. (D1)--(D3)
     - :func:`nudmgp.halo.generalized_nfw`, :func:`nudmgp.halo.burkert`, :func:`nudmgp.halo.einasto`

The figures
-----------

Each figure of the paper has a module in :mod:`nudmgp.figures`. The module holds the drawing code of the paper and
reads the numbers of the figure from ``data/figures/<module>.json`` in the package. On the system that drew the
figures of the paper (matplotlib 3.10.8), the figures that the modules draw are identical to those of the paper,
pixel by pixel. On another system they are the same figures, but details such as the placement of hatching and of
frames can differ by a pixel, because they depend on the versions of matplotlib and of LaTeX and its fonts.

.. include:: figure_list.rst

The data file of a figure lists the objects that its module draws, each with a description. Arrays, tables, tuples,
and dictionaries are written as JSON with a few markers, which ``nudmgp.figures.data`` explains and reads back.

The notebook ``notebooks/paper_figures.ipynb`` draws every figure and explains what each shows.

Tests
-----

.. code-block:: bash

   pip install ".[test,plot]"
   pytest               # half a minute: the numbers of the paper, and its formulas integrated independently
   pytest -m slow       # one minute: every mass of the paper, and every figure drawn again

The tests compare the output of the code with the numbers as they are printed in the paper, formatted to the
printed digits. A change of the code that moves a printed number makes a test fail. They also type Eqs. (1) to (6)
again, integrate them with other routines, and compare the result with the package.

The present limits are not pinned to their values in the tests, because the package does not compute them: the
tests check that the files that hold them are complete and consistent.
