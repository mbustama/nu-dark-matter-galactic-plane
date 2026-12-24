"""Fig. D.1 of the paper: limits for other choices of the halo and of the treatment of the plane, relative to the main result.

Redrawn by make() from data/figures/figD1_choices.json, in the package.  The drawing code is the paper's.
"""
from .common import *
from .data import load

_D = load('figD1_choices')
fA2 = _D['fA2']
tA2 = _D['tA2']

VAR2 = [('Burkert', 'Burkert halo', '#0072B2', '-'), ('Einasto', 'Einasto halo', '#CC79A7', '-'),
        ('free', 'Generalized NFW, inner slope free (present limits only)', '#E69F00', '--'),
        ('cringe', r"Band $|b| < 8^\circ$ kept, CRINGE's shape (projected only)", '#56B4E9', '--')]


def strength(t, kind, v):
    b = t[(t.kind == kind) & (t.variant == 'NFW')].set_index('mass').limit.sort_index()
    o = t[(t.kind == kind) & (t.variant == v)].set_index('mass').limit.sort_index()
    if o.empty:
        return None
    o = o.reindex(b.index, method='nearest', tolerance=b.index.to_series() * 1e-3)
    return (b / o) if kind == 'annihilation' else (o / b)


def draw_figA2():
    W, PH = 7.0, 2.0
    left, right, gap, top, bottom, hgap = 0.72, 0.12, 0.1, 1.0, 0.45, 0.1
    PW = (W - left - right - gap) / 2
    H = bottom + 2 * PH + hgap + top
    fig, axes = plt.subplots(2, 2, figsize=(W, H), sharex=True, sharey=True)
    fig.subplots_adjust(left=left / W, right=1 - right / W, bottom=bottom / H, top=1 - top / H, wspace=gap / PW, hspace=hgap / PH)
    for j, (t, title) in enumerate(((tA2, TODAY_LABEL), (fA2, r'All future $\nu$ telescopes combined (projected)'))):
        for i, kind in enumerate(('decay', 'annihilation')):
            a = axes[i, j]
            a.axhline(1, color='0.5', lw=0.8, ls=':')
            for v, lab, col, ls in VAR2:
                st = strength(t, kind, v)
                if st is not None:
                    a.plot(st.index, st.values, ls, color=col, lw=1.5)
            if kind == 'decay':                           # a zoom-in inset on the decay curves, all near 1
                ins = a.inset_axes([0.30, 0.38, 0.66, 0.36])          # below the note at the top left, above the curves
                ins.axhline(1, color='0.5', lw=0.8, ls=':')
                for v, lab, col, ls in VAR2:
                    st = strength(t, kind, v)
                    if st is not None:
                        ins.plot(st.index, st.values, ls, color=col, lw=1.2)
                # the zoomed range: today's curves lie within 0.90-1.03
                ZLO, ZHI, ZMAJ, ZMIN, ZLAB = ((0.86, 1.06, 0.05, 0.01, (90, 100)) if j == 0 else (0.78, 1.35, 0.1, 0.02, (100, 120)))
                ins.set_xscale('log'); ins.set_xlim(1e3, 1e7); ins.set_ylim(ZLO, ZHI)
                a.axhspan(ZLO, ZHI, color='0.5', alpha=0.10, lw=0, zorder=0)
                for xd, xi in ((1e3, 0.0), (1e7, 1.0)):
                    a.add_artist(matplotlib.patches.ConnectionPatch(xyA=(xd, ZHI), coordsA=a.transData, xyB=(xi, 0.0), coordsB=ins.transAxes,
                                                                    color='0.4', lw=0.8, zorder=1))
                ins.xaxis.set_major_locator(matplotlib.ticker.LogLocator(base=10, numticks=30))
                ins.xaxis.set_minor_locator(matplotlib.ticker.LogLocator(base=10, subs=np.arange(2, 10), numticks=300))
                ins.xaxis.set_major_formatter(matplotlib.ticker.NullFormatter())
                ins.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
                ins.yaxis.set_major_locator(matplotlib.ticker.MultipleLocator(ZMAJ))
                ins.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _, L=ZLAB: f'{v:.1f}' if round(v * 100) in L else ''))   # none at the bottom: the leader passes there
                ins.yaxis.set_minor_locator(matplotlib.ticker.MultipleLocator(ZMIN))
                ins.tick_params(labelsize=FS1['tick'] - 1, pad=1.5)
                ins.tick_params(which='major', length=2.5); ins.tick_params(which='minor', length=1.3)
            a.set_xscale('log'); a.set_xlim(1e3, 1e7); a.set_ylim(0.3, 3.2)    # linear in the ratio, to 3.2
            LL = matplotlib.ticker.LogLocator                   # as Fig. 4: ticks every decade, labels at 10^4 and 10^6
            a.xaxis.set_major_locator(LL(base=10, numticks=30))
            a.xaxis.set_minor_locator(LL(base=10, subs=np.arange(2, 10), numticks=300))
            a.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(
                lambda v, _: r'$10^{%d}$' % round(np.log10(v)) if round(np.log10(v)) in (4, 5, 6) else ''))   # 10^5 too
            a.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
            a.yaxis.set_major_locator(matplotlib.ticker.MultipleLocator(0.5))
            a.yaxis.set_major_formatter(matplotlib.ticker.FormatStrFormatter('%g'))
            a.yaxis.set_minor_locator(matplotlib.ticker.MultipleLocator(0.1))
            a.tick_params(labelsize=FS1['tick'])
            a.tick_params(axis='x', which='major', pad=0.7 * plt.rcParams['xtick.major.pad'])
        axes[0, j].set_title(title, fontsize=FS1['text'], pad=10, bbox=BOX1)    # boxed
    # what is plotted, in the y labels
    axes[0, 0].set_ylabel(r'Decay, $\tau_{\rm lim} / \tau_{\rm lim}^{\rm NFW}$', fontsize=FS1['label'])
    axes[1, 0].set_ylabel(r'Annihilation, $\langle\sigma v\rangle_{\rm lim}^{\rm NFW} / \langle\sigma v\rangle_{\rm lim}$',
                          fontsize=FS1['label'])
    fig.align_ylabels(axes[:, 0])
    axes[0, 0].annotate(r'Into $\nu + \bar\nu$, limits at 95\% C.L.' + '\n' + 'Above 1: stronger than NFW', (0, 1), xycoords='axes fraction',
                        xytext=(15, -15), textcoords='offset points', ha='left', va='top', fontsize=FS1['text'])
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    y = min(t.get_window_extent(r).y0 for t in axes[1, 0].get_xticklabels() if t.get_text())
    fig.text(0.5 * (axes[1, 0].get_position().x0 + axes[1, 1].get_position().x1), (y - 2 * fig.dpi / 72) / fig.bbox.height,
             r'Dark-matter mass, $m$ [GeV]', ha='center', va='top', fontsize=FS1['label'])
    L = plt.Line2D
    h = [L([], [], color=col, lw=1.5, ls=ls) for _, _, col, ls in VAR2] + [L([], [], color='0.5', lw=0.8, ls=':')]
    lab = [l_ for _, l_, _, _ in VAR2] + ['Main result: NFW of fixed shape']
    p0, p1 = axes[0, 0].get_position(), axes[0, 1].get_position()
    t0 = axes[0, 0].title.get_bbox_patch().get_window_extent(r).y1 / fig.bbox.height     # the title box's top
    fig.legend(h, lab, loc='lower left', bbox_to_anchor=(p0.x0, t0 + 0.06 / H, p1.x1 - p0.x0, 0.0), mode='expand', ncol=2,
               fontsize=FS1['legend'], borderaxespad=0.0, handlelength=1.8, handletextpad=0.4)
    fig.canvas.draw()
    out = []
    for a in axes.flat:
        inner = _inner(a, fig)
        for t in a.texts:
            e = t.get_bbox_patch().get_window_extent(r) if t.get_bbox_patch() else t.get_window_extent(r)
            if not (inner.contains(e.x0, e.y0) and inner.contains(e.x1, e.y1)):
                out.append(('text', t.get_text()))
    for lg in fig.legends:
        e = lg.get_window_extent(r)
        out += [('legend text wider than its box', t.get_text()[:30]) for t in lg.get_texts() if t.get_window_extent(r).x1 > e.x1 - 1]
        if e.y1 > fig.bbox.y1:
            out.append(('legend above the figure', round((e.y1 - fig.bbox.y1) / fig.dpi, 3)))
    out += [o for o in spills_any(fig, list(axes.flat)) if o[0] == 'ylabel taller than its panel']
    print('labels outside their panels:', out or 'none')
    for nm, t in (('today', tA2), ('all eight', fA2)):
        for kind in ('decay', 'annihilation'):
            for v, lab, _, _ in VAR2:
                st = strength(t, kind, v)
                if st is not None:
                    print(f'{nm:9s} {kind:12s} {v:8s} strength {st.min():.2f}-{st.max():.2f} (median {st.median():.2f}, {st.notna().sum()} masses)')
    return fig

def make():
    """Draws the figure and saves it in the output folder (see nudmgp.figures.set_output_folder); returns the figure(s)."""
    out = []
    fig = fitted(draw_figA2)
    save(fig, 'figD1_choices')
    out.append(fig)
    return out


if __name__ == '__main__':
    make()
