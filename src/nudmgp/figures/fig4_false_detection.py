"""Fig. 4 of the paper: false detection of dark matter in simulated data without it, for each treatment of the Galactic plane in the fit.

Redrawn by make() from data/figures/fig4_false_detection.json, in the package.  The drawing code is the paper's.
"""
from .common import *
from .data import load

_D = load('fig4_false_detection')
TODAY_FAKE = _D['TODAY_FAKE']
fk = _D['fk']

SETS3 = (('icecube', '#0072B2', '15 yr IC (proj.)'), ('all8', C_ALL, r'All future $\nu$ telescopes combined (proj.)'))
TREAT_A = [('ignored', 'Whole sky, Galactic\nplane not modeled'),        # the top row's own words
           ('template', 'Whole sky, plane\nwith CRINGE\u2019s shape'),   # its shape fixed, its normalization free
           ('free segments', 'Whole sky, plane in\nfree segments'),
           ('band left out, nothing beyond', r'Only $|b| > 8^\circ$,' + '\nno plane model'),
           ('strips beyond 8 deg, band left out (final)', r'Only $|b| > 8^\circ$, plane' + '\nin free strips (this work)')]


def draw_fig3a():
    GAP = 0.3                                             # in: the discovery arrow and its label between panel and legend
    H = 3.3 + GAP                                         # 2.7 in plus the legend above the panel (three one-line entries)
    fig, ax = plt.subplots(figsize=(W1, H))
    fig.subplots_adjust(left=0.37, right=0.96, top=1 - (0.62 + GAP) / H - 0.03 * 2.7 / H, bottom=0.17 * 2.7 / H)
    big = fk.groupby(['set', 'treatment']).fake_sigma.max()
    ax.axvspan(5.0, 23.0, color='0.92', lw=0, zorder=0)                  # where a false detection would pass for a discovery
    ax.axvline(5.0, color='0.35', ls='--', lw=0.9, zorder=1)
    # above the panel: an arrow from 5 sigma to the axis' end, labelled on one line
    ax.annotate('', xy=(23.0, 1.047), xytext=(5.0, 1.047), xycoords=('data', 'axes fraction'), annotation_clip=False,   # very slightly up
                arrowprops=dict(arrowstyle=matplotlib.patches.ArrowStyle(']->', widthA=0.45, lengthA=0.0), lw=0.9, color='0.25',
                                shrinkA=0, shrinkB=0))
    ax.text(14.0, 1.072, 'Would be claimed as discovery', transform=matplotlib.transforms.blended_transform_factory(ax.transData, ax.transAxes),
            ha='center', va='bottom', fontsize=FS1['name'], color='0.25')
    h = 0.3                                               # one height for every bar
    for k, (tr, lab) in enumerate(TREAT_A):
        y = len(TREAT_A) - 1 - k
        bars = [(float(big[(s_, tr)]), col) for s_, col, _ in SETS3]
        if tr == 'ignored':                               # today's bar, black as today's limit in Fig. 1, in this row only
            bars = [(TODAY_FAKE, C_TODAY)] + bars
        hb = h
        for j, (v, col) in enumerate(bars):
            yy = y + ((len(bars) - 1) / 2 - j) * hb * 1.1
            ax.barh(yy, v, height=hb, color=col, lw=0, zorder=3)
            txt = f'{v + 1e-9:.2f}' if v < 1 else f'{v + 1e-9:.1f}'
            if col == C_TODAY:                            # today's search: energies only
                txt += ' (energies only)'
            ax.text(v + 0.25, yy, txt, va='center', ha='left', fontsize=FS1['name'], color=col, zorder=4, path_effects=WHITE_EDGE)
    ax.set_yticks(range(len(TREAT_A)))
    ax.set_yticklabels([lab for _, lab in TREAT_A][::-1], fontsize=FS1['name'])
    ax.tick_params(axis='y', which='both', length=0)
    ax.set_xlim(0, 23)
    ax.xaxis.set_major_locator(matplotlib.ticker.MultipleLocator(5))     # major ticks every 5, minor every 1
    ax.xaxis.set_minor_locator(matplotlib.ticker.MultipleLocator(1))
    ax.tick_params(axis='x', which='both', top=False)     # no ticks on the top axis
    ax.set_ylim(-0.6, len(TREAT_A) - 0.4)
    ax.tick_params(axis='x', labelsize=FS1['tick'])
    ax.tick_params(axis='x', which='major', pad=0.55 * plt.rcParams['xtick.major.pad'])   # 4.4 pt
    ax.set_xlabel(r'False dark-matter detection [$\sigma$]', fontsize=FS1['label'])
    hh = [plt.Rectangle((0, 0), 1, 1, color=c) for c in (C_TODAY, '#0072B2', C_ALL)]
    x0, x1 = ax.get_position().x0, ax.get_position().x1          # above the panel, as wide as it (as in Fig. 1; the legend
    r_ = fig.canvas.get_renderer()                                # widened to the rows' text looked bad
    leg = fig.legend(hh, ['IC public cascades + tracks, 2026', '15 yr IC (proj.)', 'All future $\\nu$ telescopes (proj.)'],
                     loc='lower left',
                     bbox_to_anchor=(x0, ax.get_position().y1 + (GAP + 0.03) / H, x1 - x0, 0.0), mode='expand', ncol=1, fontsize=FS1['legend'],
                     borderaxespad=0.0, handlelength=1.2, handletextpad=0.4)
    fig.canvas.draw()
    e = leg.get_window_extent(r_)
    bad = [t.get_text()[:25] for t in leg.get_texts() if t.get_window_extent(r_).x1 > e.x1 - 1]
    print('legend entries wider than the box:', bad or 'none', '| legend inside the figure:', e.y1 <= fig.bbox.y1)
    ax.annotate('No DM in sim. data', (1, 0), xycoords='axes fraction', xytext=(-11.5, 11.5),
                textcoords='offset points', ha='right', va='bottom', fontsize=FS1['text'], bbox=BOX1, multialignment='right')
    return fig

def make():
    """Draws the figure and saves it in the output folder (see nudmgp.figures.set_output_folder); returns the figure(s)."""
    out = []
    fig = fitted(draw_fig3a)
    save(fig, 'fig4_false_detection')
    out.append(fig)
    return out


if __name__ == '__main__':
    make()
