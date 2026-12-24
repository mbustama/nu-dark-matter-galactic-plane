"""Fig. C.1 of the paper: lifetime and cross section that a fit without a model of the Galactic plane would report as detected.

Redrawn by make() from data/figures/figC1_false_detection_parameters.json, in the package.  The drawing code is the paper's.
"""
from .common import *
from .data import load

_D = load('figC1_false_detection_parameters')
fc = _D['fc']
fd = _D['fd']

SET_B = {'existing': (C_MID, '15 yr IC + 10 yr (KM3NeT + Baikal-GVD)\n' + r'(proj.), 90\% C.L.'),
         'all8': (C_ALL, r'All future $\nu$ telescopes (proj.), 90\% C.L.:' + '\nIC, KM3, P-O, GVD, Gen2, TRI, NEON, HUNT')}


def draw_fig3b(sets=('existing', 'all8')):
    # rows: decay (top), annihilation; columns: the telescope sets.  One y range per row, y tick labels on the left column,
    # one x label; the false detection's markers colored by its significance, one color bar on the right
    W, PH = 7.0, 1.95                                     # two columns wide; panel height as in the one-column version
    left, right, gap, top, bottom, hgap = 0.68, 0.62, 0.3, 0.66, 0.45, 0.12      # gap: room for 10^7 and 10^3
    PW = (W - left - right - gap) / 2
    H = bottom + 2 * PH + hgap + top
    fig, axes = plt.subplots(2, 2, figsize=(W, H), sharex=True, sharey='row')
    fig.subplots_adjust(left=left / W, right=1 - right / W, bottom=bottom / H, top=1 - top / H, wspace=gap / PW, hspace=hgap / PH)
    cmap, norm = plt.get_cmap('viridis'), matplotlib.colors.Normalize(0.0, 11.0)
    for j, k in enumerate(sets):
        col = SET_B[k][0]
        for i, kind in enumerate(('decay', 'annihilation')):
            ax = axes[i, j]
            g = fc[(fc.set == k) & (fc.kind == kind)].sort_values('mass')
            ax.plot(g.mass, g.limit_90, '-', color=col, lw=1.6, zorder=3)
            f = fd[(fd.set == k) & (fd.kind == kind)].sort_values('m')
            ax.plot(f.m, f.hat, '--', color=col, lw=1.0, zorder=3)
            ax.scatter(f.m, f.hat, c=f.sigma, cmap=cmap, norm=norm, s=16, edgecolors='k', linewidths=0.4, zorder=4)
            ax.set_xscale('log'); ax.set_yscale('log'); ax.set_xlim(1e3, 1e7)
            ax.tick_params(labelsize=FS1['tick'])
            ax.tick_params(axis='x', which='major', pad=0.7 * plt.rcParams['xtick.major.pad'])
            ax.annotate(('Decay' if kind == 'decay' else 'Annihilation') + r' into $\nu\bar\nu$', (0, 1),
                        xycoords='axes fraction', xytext=(15, -15), textcoords='offset points', ha='left', va='top',
                        fontsize=FS1['text'], bbox=BOX1)
    axes[0, 0].set_ylabel(r'Lifetime, $\tau$ [s]', fontsize=FS1['label'])
    axes[1, 0].set_ylabel(r'Cross section, $\langle\sigma v\rangle$ [cm$^3$ s$^{-1}$]', fontsize=FS1['label'])
    fig.align_ylabels(axes[:, 0])
    axes[0, 0].annotate('No DM in sim. data', (1, 0), xycoords='axes fraction', xytext=(-15, 15), textcoords='offset points',
                        ha='right', va='bottom', fontsize=FS1['text'], bbox=BOX1)     # the decay panel's empty lower right
    L = plt.Line2D
    for j, k in enumerate(sets):                          # each column's legend, as wide as its panels
        col, lab = SET_B[k]
        p = axes[0, j].get_position()
        h = [L([], [], color=col, lw=1.6), L([], [], color=col, lw=1.0, ls='--', marker='o', ms=4, mfc=cmap(0.7), mec='k', mew=0.4)]
        fig.legend(h, [lab, 'False detection, Galactic plane not modeled'], loc='lower left',
                   bbox_to_anchor=(p.x0, p.y1 + 0.08 / H, p.x1 - p.x0, 0.0), mode='expand', ncol=1, fontsize=FS1['legend'],
                   borderaxespad=0.0, handlelength=1.6, handletextpad=0.4)
    p0, p1 = axes[1, 1].get_position(), axes[0, 1].get_position()
    cax = fig.add_axes([p0.x1 + 0.1 / W, p0.y0, 0.08 / W, p1.y1 - p0.y0])   # the color bar, as tall as the two rows
    cb = fig.colorbar(matplotlib.cm.ScalarMappable(norm=norm, cmap=cmap), cax=cax, orientation='vertical')
    cb.set_ticks([0, 5, 10]); cb.ax.tick_params(labelsize=FS1['tick'], which='both', right=True, left=False)
    cb.ax.tick_params(which='major', length=3.5, pad=1.5); cb.ax.tick_params(which='minor', length=1.8)   # the bar's own, short ticks
    cb.ax.yaxis.set_minor_locator(matplotlib.ticker.MultipleLocator(1))
    cb.ax.axhline(5.0, color='w', lw=1.0)                 # the discovery threshold
    cb.set_label(r'Significance of the false detection [$\sigma$]', fontsize=FS1['label'], labelpad=3)
    fig.canvas.draw()                                     # one x label, centered under both columns, 2 pt below the tick labels
    r = fig.canvas.get_renderer()
    y = min(t.get_window_extent(r).y0 for t in axes[1, 0].get_xticklabels() if t.get_text())
    fig.text(0.5 * (axes[1, 0].get_position().x0 + axes[1, 1].get_position().x1), (y - 2 * fig.dpi / 72) / fig.bbox.height,
             r'Dark-matter mass, $m$ [GeV]', ha='center', va='top', fontsize=FS1['label'])
    fig.canvas.draw()
    out = []                                              # every label inside its panel, every legend entry inside its box
    for ax in axes.flat:
        inner = _inner(ax, fig)
        for t in ax.texts:
            e = t.get_bbox_patch().get_window_extent(r)
            if not (inner.contains(e.x0, e.y0) and inner.contains(e.x1, e.y1)):
                out.append(('text', t.get_text()))
    for lg in fig.legends:
        e = lg.get_window_extent(r)
        out += [('legend text wider than its box', t.get_text()[:30]) for t in lg.get_texts() if t.get_window_extent(r).x1 > e.x1 - 1]
        if e.y1 > fig.bbox.y1:
            out.append(('legend above the figure', round((e.y1 - fig.bbox.y1) / fig.dpi, 3)))
    if fig.texts[-1].get_window_extent(r).y0 < 0 or cb.ax.yaxis.label.get_window_extent(r).x1 > fig.bbox.x1:
        out.append(('x label or color-bar label outside the figure',))
    print('labels outside their panels:', out or 'none')
    return fig

def make():
    """Draws the figure and saves it in the output folder (see nudmgp.figures.set_output_folder); returns the figure(s)."""
    out = []
    fig = fitted(draw_fig3b, ('existing', 'all8'))
    save(fig, 'figC1_false_detection_parameters')
    out.append(fig)
    return out


if __name__ == '__main__':
    make()
