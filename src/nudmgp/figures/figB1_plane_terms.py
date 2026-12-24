"""Fig. B.1 of the paper: the 16 terms of the Galactic plane in the fit of our forecasts.

Redrawn by make() from data/figures/figB1_plane_terms.json, in the package.  The drawing code is the paper's.
"""
from .common import *
from .data import load


SEGB = [(r'Inner segment, $|l| < 40^\circ$', '#E69F00', (-40, 40)),
        (r'Outer segment, $40^\circ < l < 180^\circ$', '#0072B2', (40, 180)),
        (r'Outer segment, $180^\circ < l < 320^\circ$', '#009E73', (-180, -40))]
EDGESB = [0, 8, 12, 20, 30, 90]                           # |b|: the band, then the four strips
ALPHAB = [0.95, 0.70, 0.50, 0.33, 0.16]                   # darker toward the plane


def _lbbox(l0, l1, b0, b1, n=80):
    # a region between two longitudes and two latitudes, as a polygon in the map's (x = -l, b), radians
    ls_ = np.linspace(l0, l1, n); bs_ = np.linspace(b0, b1, n)
    pts = [(l, b0) for l in ls_] + [(l1, b) for b in bs_] + [(l, b1) for l in ls_[::-1]] + [(l0, b) for b in bs_[::-1]]
    return np.radians([(-l, b) for l, b in pts])


def draw_plane_terms():
    # the map across the whole column
    FT = dict(text=8, small=7.5)
    MH = W / 2                                        # the map's height at the full width (Mollweide, 2:1)
    KH = 1.18                                         # the key's height
    GAP = 0.06
    H = MH + GAP + KH
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([0.0, 0.0, 1.0, MH / H], projection='mollweide')
    for name, col, (l0, l1) in SEGB:
        ax.add_patch(_Poly(_lbbox(l0, l1, -8, 8), closed=True, fc=col, alpha=ALPHAB[0], ec='w', lw=0.4))   # the band: one term,
        for k in range(1, 5):                                                                            # no line at b = 0
            for s_ in (1, -1):
                b0, b1 = sorted((s_ * EDGESB[k], s_ * EDGESB[k + 1]))
                ax.add_patch(_Poly(_lbbox(l0, l1, b0, b1), closed=True, fc=col, alpha=ALPHAB[k], ec='w', lw=0.4))
    ax.add_patch(_Poly(_lbbox(-40, 40, -8, 8), closed=True, fc='none', ec='k', lw=0.5, hatch='//////'))
    tt = np.linspace(0, 2 * np.pi, 300)
    for s_ in (1, -1):
        ax.add_patch(_Poly(np.radians(np.c_[-20 * np.cos(tt), s_ * 25 + 25 * np.sin(tt)]), closed=True, fc='0.55', alpha=0.55,
                           ec='k', lw=0.7))
    ax.grid(False); ax.set_xticks([]); ax.set_yticks([])
    for x, lab in ((-40, r'$l = 40^\circ$'), (40, r'$320^\circ$')):     # the segments' edges, below the band
        ax.text(np.radians(x), np.radians(-47), lab, ha='center', va='center', fontsize=FT['small'])
    # the numbers of the terms on the map, where a region is large enough to hold one: the bands, the strips at 30-90 deg,
    # and the bubbles
    import matplotlib.patheffects as _pe                # the 1 on the hatched band: black with a white outline
    OUTL = [_pe.withStroke(linewidth=2.2, foreground='w')]
    DROP = 0.36 * FT['small']                         # points: a digit's baseline this far below a bar's middle centers
    #                                                    the digit in the bar
    def num_at(axx, x, y, s, **kw):
        tr = matplotlib.transforms.offset_copy(axx.transData, fig=fig, y=-DROP, units='points')
        return axx.text(x, y, s, ha='center', va='baseline', fontsize=FT['small'], transform=tr, **kw)
    for k_, x in ((1, 0), (2, -110), (3, 110)):                         # x = -l: segment 2 (l > 0) on the left
        num_at(ax, np.radians(x), 0, str(k_), color='k' if k_ == 1 else 'w', path_effects=OUTL if k_ == 1 else None)
    for k_, x in ((7, 0), (11, -110), (15, 110)):
        num_at(ax, np.radians(x), np.radians(62), str(k_))
    num_at(ax, 0, np.radians(25), '16')
    # the coordinates
    o = (0.105, 0.05)
    for d, lab, off in (((0.0, 0.10), r'$b$', (-0.024, -0.005)), ((-0.075, 0.0), r'$l$', (0.0, 0.035))):
        ax.annotate('', xy=(o[0] + d[0], o[1] + d[1]), xytext=o, xycoords='axes fraction', textcoords='axes fraction',
                    arrowprops=dict(arrowstyle='-|>', lw=0.6, color='k', mutation_scale=6, shrinkA=0, shrinkB=0))
        ax.text(o[0] + d[0] + off[0], o[1] + d[1] + off[1], lab, transform=ax.transAxes, ha='center', va='center',
                fontsize=FT['text'])
    kx = fig.add_axes([0.0, (MH + GAP) / H, 1.0, KH / H]); kx.set_xlim(0, 1); kx.set_ylim(0, KH); kx.axis('off')
    cols = [0.39, 0.62, 0.86]                         # the centers of the segments' columns
    heads = [('Inner segment', r'$|l| < 40^\circ$'), ('Outer segment', r'$40^\circ < l < 180^\circ$'),
             ('Outer segment', r'$180^\circ < l < 320^\circ$')]
    rows = [r'Band, $|b| < 8^\circ$', r'Strip, $8^\circ$--$12^\circ$', r'Strip, $12^\circ$--$20^\circ$',
            r'Strip, $20^\circ$--$30^\circ$', r'Strip, $30^\circ$--$90^\circ$']
    dy, bw, bh = 0.135, 0.205, 0.105                  # row step, box width (axes fraction) and height (inches)
    y_head = KH - 0.12
    for c, (h1, h2) in zip(cols, heads):
        kx.text(c, y_head + 0.055, h1, ha='center', va='center', fontsize=FT['small'])
        kx.text(c, y_head - 0.075, h2, ha='center', va='center', fontsize=FT['small'])
    for r, rl in enumerate(rows):
        y = y_head - 0.235 - r * dy
        kx.text(0.0, y, rl, ha='left', va='center', fontsize=FT['small'])
        for seg, (c, (name, col, _)) in enumerate(zip(cols, SEGB)):
            kx.add_patch(matplotlib.patches.Rectangle((c - bw / 2, y - bh / 2), bw, bh, fc=col, alpha=ALPHAB[r], ec='none'))
            if seg == 0 and r == 0:
                kx.add_patch(matplotlib.patches.Rectangle((c - bw / 2, y - bh / 2), bw, bh, fc='none', ec='k', lw=0.5, hatch='//////'))
            num = 1 + seg if r == 0 else 4 + 4 * seg + (r - 1)
            dark = r <= 1 and not (seg == 0 and r == 0)
            num_at(kx, c, y, str(num), color='w' if dark else 'k', path_effects=OUTL if (seg == 0 and r == 0) else None)
    y = y_head - 0.235 - 5 * dy - 0.02
    kx.add_patch(matplotlib.patches.Rectangle((cols[0] - bw / 2, y - bh / 2), bw, bh, fc='0.55', alpha=0.55, ec='k', lw=0.6))
    num_at(kx, cols[0], y, '16')
    kx.text(0.0, y, 'Fermi bubbles', ha='left', va='center', fontsize=FT['small'])
    kx.add_patch(matplotlib.patches.Rectangle((cols[1] - bw / 2, y - bh / 2), bw, bh, fc='w', ec='k', lw=0.5, hatch='//////'))
    kx.text(cols[1] + bw / 2 + 0.015, y, 'Left out of the fit', ha='left', va='center', fontsize=FT['small'])
    return fig

def make():
    """Draws the figure and saves it in the output folder (see nudmgp.figures.set_output_folder); returns the figure(s)."""
    out = []
    fig = draw_plane_terms()
    save(fig, 'figB1_plane_terms')
    out.append(fig)
    return out


if __name__ == '__main__':
    make()
