"""What every figure shares: the paper's figure style, the sizes of type, saving, and the helpers that place labels.

Taken from the paper's figure notebook; the figures are drawn at their printed size (one column 3.4 in, two columns
7.0 in) in the matplotlibrc of this folder, with LaTeX text in Palatino.
"""

import json
import numpy as np
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
from scipy.spatial import cKDTree
import contextlib as _ctx, io as _io, matplotlib.figure as _mfig, matplotlib.transforms
import glob
import matplotlib.patheffects as pe
import matplotlib.ticker
import matplotlib.colors
import matplotlib.cm
import matplotlib.transforms
import matplotlib.patches
from matplotlib.transforms import Bbox
import math
import matplotlib.legend_handler
from scipy.interpolate import PchipInterpolator
from matplotlib.patches import Polygon as _Poly
from scipy.optimize import brentq as _brentq

from pathlib import Path

matplotlib.rc_file(Path(__file__).resolve().parent / 'matplotlibrc')
plt.rcParams.update({'legend.fancybox': False, 'legend.frameon': True, 'legend.edgecolor': 'k', 'legend.framealpha': 1.0})
OUT = Path('figures')                                     # where save() writes; set it with nudmgp.figures.set_output_folder
PNG = {'fig1_limits'}                                     # also saved as PNG, for README.md

SV_REF = 1e-24               # reference cross section [cm^3 s^-1]: s = <sigma v> / SV_REF
TAU_REF = 1e+27              # reference lifetime [s]: s = TAU_REF / tau


def fonts(width, column):
    # type sizes such that, printed at the column width, axis labels are 10 pt, tick labels 8 pt and other text 9 pt
    k = (3.4 if column == 'one' else 7.0) / width
    return dict(label=10 / k, tick=8 / k, text=9 / k)

BOX = dict(boxstyle='round,pad=0.3', fc='w', ec='k', lw=0.6)       # every text box: rounded, black edge


def save(fig, name, pad=0.03, pad_top=None):
    # saved at the printed width, with the blank space above and below the drawn content cropped to pad inches
    OUT.mkdir(parents=True, exist_ok=True)
    fig.canvas.draw()
    bb = fig.get_tightbbox(fig.canvas.get_renderer())    # inches
    box = matplotlib.transforms.Bbox([[0.0, max(bb.y0 - pad, 0.0)], [fig.get_figwidth(), min(bb.y1 + (pad if pad_top is None else pad_top), fig.get_figheight())]])
    fig.savefig(OUT / f'{name}.pdf', bbox_inches=box)
    if name in PNG:
        fig.savefig(OUT / f'{name}.png', dpi=200, bbox_inches=box)


_SIDE = {'shift': None}

_adjust0 = _mfig.Figure.subplots_adjust


def _adjust(self, left=None, bottom=None, right=None, top=None, wspace=None, hspace=None):
    d = _SIDE['shift']
    if d is not None:
        left = None if left is None else left - d[0]
        right = None if right is None else right + d[1]
    return _adjust0(self, left=left, bottom=bottom, right=right, top=top, wspace=wspace, hspace=hspace)

_mfig.Figure.subplots_adjust = _adjust


def fitted(draw, *args, pad=0.03, **kw):
    with _ctx.redirect_stdout(_io.StringIO()):            # the first pass only measures
        fig = draw(*args, **kw)
    fig.canvas.draw()
    bb, W = fig.get_tightbbox(fig.canvas.get_renderer()), fig.get_figwidth()
    plt.close(fig)
    _SIDE['shift'] = ((bb.x0 - pad) / W, (W - bb.x1 - pad) / W)
    try:
        fig = draw(*args, **kw)
    finally:
        _SIDE['shift'] = None
    fig.canvas.draw()
    bb = fig.get_tightbbox(fig.canvas.get_renderer())
    print(f'sides: {bb.x0:.3f} in and {W - bb.x1:.3f} in of blank space (aim {pad} in)')
    return fig

C_TODAY, C_MID, C_ALL = 'k', '#009E73', '#D55E00'      # Okabe-Ito: today's limit, IceCube + KM3NeT + Baikal-GVD, all eight

C_PUB = '0.45'

WHITE_EDGE = [pe.withStroke(linewidth=2.5, foreground='w')]   # a white border around text on the hatching, no box

TODAY_LABEL = 'IceCube public cascades + tracks, 2026'

C_HATCH = '0.6'

W1, H1 = 3.4, 5.3

BOX1 = BOX

FS1 = dict(label=10, tick=10, legend=8, text=9, name=8)

SETS1 = (('existing', C_MID, '15 yr IC + 10 yr (KM3NeT + Baikal-GVD) (proj.)'),
         ('all8', C_ALL, r'All future $\nu$ telescopes combined (proj.):' + '\n' + 'IC, KM3, P-O, GVD, Gen2, TRI, NEON, HUNT'))


def _inner(ax, fig):
    # the panel's inside, less the inward major ticks and 1 pt: no label may reach beyond it
    px = (plt.rcParams['xtick.major.size'] + 1) * fig.dpi / 72
    b = ax.get_window_extent()
    return Bbox.from_extents(b.x0 + px, b.y0 + px, b.x1 - px, b.y1 - px)


def spills(fig, axes):
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    out = []
    for ax in axes:
        inner, b = _inner(ax, fig), ax.get_window_extent()
        for t in ax.texts:
            e = t.get_bbox_patch().get_window_extent(r) if t.get_bbox_patch() else t.get_window_extent(r)
            if not (inner.contains(e.x0, e.y0) and inner.contains(e.x1, e.y1)):
                out.append(('text', t.get_text()))
        e = ax.yaxis.label.get_window_extent(r)
        if e.y0 < b.y0 - 0.5 or e.y1 > b.y1 + 0.5:
            out.append(('ylabel', ax.get_ylabel(), round((e.height - b.height) / fig.dpi, 3)))
    b0, b1 = axes[0].get_window_extent(), axes[-1].get_window_extent()
    e = axes[-1].xaxis.label.get_window_extent(r)
    if e.x0 < b1.x0 or e.x1 > b1.x1:
        out.append(('xlabel',))
    e = fig.legends[0].get_window_extent(r)
    if e.x0 < b0.x0 - 0.5 or e.x1 > b0.x1 + 0.5:
        out.append(('legend',))
    if e.y1 > fig.bbox.y1:                                # the legend inside the figure
        out.append(('legend above the figure', round((e.y1 - fig.bbox.y1) / fig.dpi, 3)))
    for t in fig.legends[0].get_texts():                  # every legend entry inside the legend's box
        if t.get_window_extent(r).x1 > e.x1 - 1:
            out.append(('legend text wider than its box', t.get_text()[:30]))
    return out

W = 3.4

C_PLANE, C_DIFF, C_ATM = '#228833', '#AA3377', '0.55'  # as in the parent project's spectra figure

LGT = np.round(np.arange(3.0, 7.0 + 1e-9, 0.02), 6)   # bins of 0.02 dex

EC = 10 ** (0.5 * (LGT[1:] + LGT[:-1]))

E = np.logspace(3, 7, 400)


def spills_any(fig, axes):
    # every text inside its panel's ticks, every legend inside the figure and its entries inside its box, every y label
    # within its panel's height
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    out = []
    for a in axes:
        inner, b = _inner(a, fig), a.get_window_extent()
        for t in a.texts:
            e = t.get_bbox_patch().get_window_extent(r) if t.get_bbox_patch() else t.get_window_extent(r)
            if not (inner.contains(e.x0, e.y0) and inner.contains(e.x1, e.y1)):
                out.append(('text', t.get_text()))
        e = a.yaxis.label.get_window_extent(r)
        if a.get_ylabel() and (e.y0 < b.y0 - 0.5 or e.y1 > b.y1 + 0.5):
            out.append(('ylabel taller than its panel', a.get_ylabel()[:20]))
    for lg in fig.legends + [a.get_legend() for a in axes if a.get_legend()]:
        e = lg.get_window_extent(r)
        out += [('legend text wider than its box', t.get_text()[:30]) for t in lg.get_texts() if t.get_window_extent(r).x1 > e.x1 - 1]
        if e.y1 > fig.bbox.y1 or e.x1 > fig.bbox.x1:
            out.append(('legend outside the figure',))
    return out

C_IC = '#0072B2'                                          # IceCube alone, as in Fig. 3

SETSD = (('icecube', C_IC, '15 yr IceCube'),
         ('existing', C_MID, '15 yr IC + 10 yr (KM3NeT + Baikal-GVD)'),     # "(proj.)" dropped: the box's title says it
         ('all8', C_ALL, r'All future $\nu$ telescopes combined'))

CL_FILL = {2.30: 0.55, 6.18: 0.22}                         # alpha of all eight's 68% and 95% regions


# 'from .common import *' gives the figure modules every name above, those starting with _ too
__all__ = [n for n in dir() if not n.startswith('__')]
