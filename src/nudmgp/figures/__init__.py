"""The figures of the paper, redrawn from the data in the package.

There is one module per figure. Each holds the drawing code of the paper and a function ``make()``, which draws the
figure from the numbers in ``nudmgp/data/figures/<module>.json`` and saves it. For example::

    from nudmgp import figures
    figures.set_output_folder("my_figures")
    figures.make("fig1_limits")

Importing a figure module sets the style of the paper's figures for the session (its matplotlibrc, with LaTeX text in
Palatino), so a LaTeX installation with the psnfss fonts is needed to draw them. Importing this package alone does
neither.
"""
import importlib
from pathlib import Path

MODULES = ['fig1_limits',
           'fig2_sky',
           'fig3_spectra',
           'fig4_false_detection',
           'fig5_discovery',
           'fig6_measurement',
           'fig7_inferred_flux',
           'fig8_9_channels',
           'figA1_showers',
           'figA2_tracks',
           'figA3_pseudoexperiments',
           'figB1_plane_terms',
           'figC1_false_detection_parameters',
           'figD1_choices',
           'figE1_confidence_levels']
"""The figure modules, in the order of the paper."""


def set_output_folder(folder):
    """Choose the folder where the figures are saved.

    Parameters
    ----------
    folder : str or pathlib.Path
        The folder. It is created when the first figure is saved. Without this call, the figures go to a folder
        ``figures`` inside the current working folder.
    """
    from . import common
    common.OUT = Path(folder)


def make(name):
    """Draw one figure of the paper and save it in the output folder.

    Parameters
    ----------
    name : str
        One of :data:`MODULES`, such as ``"fig1_limits"``.

    Returns
    -------
    list
        The matplotlib figures drawn. Most modules draw one; ``fig1_limits`` and ``fig8_9_channels`` draw two.
    """
    if name not in MODULES:
        raise ValueError(f"unknown figure {name!r}: use one of {MODULES}")
    return importlib.import_module(f"{__name__}.{name}").make()


def make_all():
    """Draw every figure of the paper and save them in the output folder."""
    import matplotlib.pyplot as plt
    for name in MODULES:
        make(name)
        plt.close("all")
