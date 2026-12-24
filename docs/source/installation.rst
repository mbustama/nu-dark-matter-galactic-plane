Installation
============

The package needs Python 3.10 or later. From the top of the repository:

.. code-block:: bash

   pip install .

This installs NumPy, SciPy, h5py, and six if they are missing. For the figures, the tests, the notebooks, or this
documentation, add the matching option:

.. code-block:: bash

   pip install ".[plot]"         # matplotlib and pandas, for the figures of the paper
   pip install ".[test]"         # pytest
   pip install ".[notebooks]"    # what the notebooks need
   pip install ".[docs]"         # Sphinx and its extensions

The figures of the paper set their text with LaTeX in Palatino, so drawing them also needs a LaTeX installation
with the psnfss fonts (for example, TeX Live). The example notebooks use the default fonts of matplotlib and need no
LaTeX.

HDMSpectra
----------

The neutrino spectra come from HDMSpectra :cite:`Bauer:2020jay`. **This package ships none of its files.** The first
time a spectrum is needed, :mod:`nudmgp.hdmspectra` downloads four files from the HDMSpectra repository,
https://github.com/nickrodd/HDMSpectra, at a fixed commit:

- the table of spectra, ``data/HDMSpectra.hdf5`` (3.4 MB);
- the two Python files that read it, ``HDMSpectra/HDMSpectra.py`` and ``HDMSpectra/pclid.py``;
- its licence.

It compares the table and the reader with stored SHA-256 checksums, which are those of the files that the results
of the paper were computed with, and keeps them in a folder of your cache (``~/.cache/nudmgp`` on Linux). The
download happens once. To do it in advance:

.. code-block:: python

   from nudmgp import hdmspectra
   hdmspectra.fetch()

To work without a connection, set the environment variable ``NUDMGP_HDMSPECTRA`` to a folder that already holds
the files, laid out as in the HDMSpectra repository. A clone of that repository works:

.. code-block:: bash

   git clone https://github.com/nickrodd/HDMSpectra
   export NUDMGP_HDMSPECTRA=$PWD/HDMSpectra

HDMSpectra is distributed under the MIT licence. If you use these spectra in published work, cite
:cite:`Bauer:2020jay`, as its authors ask.

The halo, the mixing of flavors, the statistics, the limits, and the figures need no download.

Checking the installation
-------------------------

.. code-block:: bash

   pip install ".[test,plot]"
   pytest

The tests take about half a minute. Those of the spectra and fluxes need the table of HDMSpectra and are skipped if it
cannot be obtained.
