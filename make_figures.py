"""Draws every figure of the paper into figures/, from the numbers in data/.

Run from this folder:
    python make_figures.py                         # every figure
    python make_figures.py fig1_limits fig2_sky    # only these
"""
import importlib
import sys
import time

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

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

if __name__ == '__main__':
    for name in sys.argv[1:] or MODULES:
        t0 = time.time()
        importlib.import_module(f'plotting.{name}').make()
        plt.close('all')
        print(f'{name}: drawn in {time.time() - t0:.0f} s')
