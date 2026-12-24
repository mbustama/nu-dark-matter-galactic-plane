"""Figs. 8 and 9 of the paper: limits on the lifetime (Fig. 8) and on the annihilation cross section (Fig. 9) in every channel.

Redrawn by make() from data/figures/fig8_9_channels.json, in the package.  The drawing code is the paper's.
"""
from .common import *
from .data import load

_D = load('fig8_9_channels')
f4 = _D['f4']
gam4 = _D['gam4']
pub4 = _D['pub4']
today4 = _D['today4']

CH4 = [('nue', r'$\nu_e + \bar\nu_e$'), ('numu', r'$\nu_\mu + \bar\nu_\mu$'), ('nutau', r'$\nu_\tau + \bar\nu_\tau$'),
       ('nu', r'$\nu + \bar\nu$'), ('tau', r'$\tau^+ + \tau^-$'), ('b', r'$b + \bar b$')]       # "+" between the products
SETS4 = [(SETS1[0][0], SETS1[0][1], '15 yr IceCube + 10 yr (KM3NeT + Baikal-GVD) (projected)'),
         (SETS1[1][0], SETS1[1][1], r'All future $\nu$ telescopes combined (projected):' + '\nIceCube, KM3, P-O, GVD, Gen2, TRI, NEON, HUNT')]
C_HATCH_G = '0.45'                                        # the gamma-ray hatching: the other diagonal, a darker gray


def strongest_in(p, kind):
    # the strongest of the published curves p at each mass (each as published), on a fine grid
    m = np.logspace(3, 7, 801)
    v = [10 ** np.interp(np.log10(m), np.log10(g.sort_values('mass_GeV').mass_GeV), np.log10(g.sort_values('mass_GeV').limit),
                         left=np.nan, right=np.nan) for _, g in p[p.kind == kind].groupby('source')]
    if not v:
        return m, np.full_like(m, np.nan)
    v = np.array(v)
    return m, (np.nanmin(v, axis=0) if kind == 'annihilation' else np.nanmax(v, axis=0))


def draw_fig4(kind):
    W, PH = 7.0, 1.65
    left, right, gap, top, bottom, hgap = 0.72, 0.12, 0.1, 0.76, 0.45, 0.1     # equal gaps between columns and rows
    PW = (W - left - right - 2 * gap) / 3
    H = bottom + 2 * PH + hgap + top
    fig, axes = plt.subplots(2, 3, figsize=(W, H), sharex=True, sharey=True)
    fig.subplots_adjust(left=left / W, right=1 - right / W, bottom=bottom / H, top=1 - top / H, wspace=gap / PW, hspace=hgap / PH)
    ys = []
    for ax, (c_, name) in zip(axes.flat, CH4):
        d = today4[(today4.channel == c_) & (today4.kind == kind)].sort_values('mass')
        ax.plot(d.mass, d.limit90, '-', color=C_TODAY, lw=1.4, zorder=4); ys += list(d.limit90)
        for s_, col, _ in SETS4:
            g = f4[(f4.set == s_) & (f4.channel == c_) & (f4.kind == kind)].sort_values('mass')
            ax.plot(g.mass, g.limit_90, '-', color=col, lw=1.4, zorder=3); ys += list(g.limit_90)
        # the final state alone, at the lower right, 15 pt in (clear of the inward ticks): the arrays' one y range leaves
        # that corner empty above the hatching, and the long "Decay into ..." of Fig. 1 crossed the curves
        left_ = kind == 'decay' and c_ in ('nue', 'numu', 'nutau')     # decay's top row: the lower left, clear of the
        ax.annotate((r'$\chi\to$ ' if kind == 'decay' else r'$\chi + \chi\to$ ') + name, (0 if left_ else 1, 0),   # gamma-ray
                    xycoords='axes fraction', xytext=(15 if left_ else -15, 15), textcoords='offset points',   # hatching
                    ha='left' if left_ else 'right', va='bottom', fontsize=FS1['text'], bbox=BOX1)
        ax.set_xscale('log'); ax.set_yscale('log'); ax.set_xlim(1e3, 1e7)
        ax.tick_params(labelsize=FS1['tick'])
        ax.tick_params(axis='x', which='major', pad=0.7 * plt.rcParams['xtick.major.pad'])
    lo, hi = min(ys) / (3 if kind == 'decay' else 20), max(ys) * 3      # one y range for the array, from the curves (room
    # below the cross sections for the labels)
    for ax, (c_, name) in zip(axes.flat, CH4):
        ax.set_ylim(lo, hi)
        m_, b_ = strongest_in(pub4[pub4.channel == c_], kind)
        ok = np.isfinite(b_)
        if ok.sum() > 1:
            ax.plot(m_[ok], b_[ok], '-', color=C_PUB, lw=1.0, zorder=2)
            with plt.rc_context({'hatch.linewidth': 0.5}):
                ax.fill_between(m_[ok], b_[ok], hi * 10 if kind == 'annihilation' else lo / 10, facecolor='none',
                                edgecolor=C_HATCH, hatch='////', linewidth=0, zorder=1)
        m_, b_ = strongest_in(gam4[gam4.channel == c_], kind)     # gamma rays: the other diagonal, a dashed border
        ok = np.isfinite(b_)
        if ok.sum() > 1:
            ax.plot(m_[ok], b_[ok], '--', color=C_HATCH_G, lw=1.0, zorder=2)
            with plt.rc_context({'hatch.linewidth': 0.5}):
                ax.fill_between(m_[ok], b_[ok], hi * 10 if kind == 'annihilation' else lo / 10, facecolor='none',
                                edgecolor=C_HATCH_G, hatch='\\\\\\\\', linewidth=0, zorder=1)
        ax.set_ylim(lo, hi)
        # major ticks every decade, log minor ticks
        LL = matplotlib.ticker.LogLocator
        ax.xaxis.set_major_locator(LL(base=10, numticks=30))
        ax.xaxis.set_minor_locator(LL(base=10, subs=np.arange(2, 10), numticks=300))
        ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(
            lambda v, _: r'$10^{%d}$' % round(np.log10(v)) if round(np.log10(v)) in (4, 6) else ''))
        ax.yaxis.set_major_locator(LL(base=10, numticks=30))
        ax.yaxis.set_minor_locator(LL(base=10, subs=np.arange(2, 10), numticks=300))
        ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(
            lambda v, _: r'$10^{%d}$' % round(np.log10(v)) if kind == 'annihilation' or round(np.log10(v)) % 2 else ''))
        ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter()); ax.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    # the confidence levels inside a panel, at its top left
    (axes[1, 2] if kind == 'decay' else axes[0, 0]).annotate('Lines: 90\\% C.L.\nHatching: as published', (0, 1),
        xycoords='axes fraction', xytext=(15, -15), textcoords='offset points', ha='left', va='top', fontsize=FS1['text'])
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    y = min(t.get_window_extent(r).y0 for t in axes[1, 0].get_xticklabels() if t.get_text())
    fig.text(0.5 * (axes[1, 0].get_position().x0 + axes[1, 2].get_position().x1), (y - 2 * fig.dpi / 72) / fig.bbox.height,
             r'Dark-matter mass, $m$ [GeV]', ha='center', va='top', fontsize=FS1['label'])
    x = min(t.get_window_extent(r).x0 for t in axes[0, 0].get_yticklabels() if t.get_text())
    fig.text((x - 3 * fig.dpi / 72) / fig.bbox.width, 0.5 * (axes[1, 0].get_position().y0 + axes[0, 0].get_position().y1),
             r'Lifetime, $\tau$ [s]' if kind == 'decay' else r'Cross section, $\langle\sigma v\rangle$ [cm$^3$ s$^{-1}$]',
             ha='right', va='center', rotation=90, fontsize=FS1['label'])
    L = plt.Line2D
    P = matplotlib.patches.Patch
    h = [L([], [], color=C_TODAY, lw=1.6), L([], [], color=SETS4[0][1], lw=1.6),
         P(facecolor='none', edgecolor=C_HATCH, hatch='////', linewidth=0.8),            # bordered handles, so that
         L([], [], color=SETS4[1][1], lw=1.6),                                              # the hatching shows
         P(facecolor='none', edgecolor=C_HATCH_G, hatch='\\\\\\\\', linewidth=0.8, linestyle='--')]
    # gamma-ray handle's border dashed, as the region's
    lab = [TODAY_LABEL, SETS4[0][2], 'Disfavored by earlier neutrino limits', SETS4[1][2],
           'Disfavored by earlier gamma-ray limits']
    p0, p2 = axes[0, 0].get_position(), axes[0, 2].get_position()
    with plt.rc_context({'hatch.linewidth': 0.5}):
        lg = fig.legend(h, lab, loc='lower left', bbox_to_anchor=(p0.x0, p0.y1 + 0.08 / H, p2.x1 - p0.x0, 0.0), mode='expand',
                        ncol=2, fontsize=FS1['legend'], borderaxespad=0.0, handlelength=1.6, handletextpad=0.4)
    lg._legend_handle_box.align = 'top'                   # the two columns aligned at their tops
    # aligns them on a baseline, which the two-line entry shifts)
    # and at their bottoms
    fig.canvas.draw()
    r_ = fig.canvas.get_renderer()
    cols = lg._legend_handle_box.get_children()
    dh = cols[0].get_bbox(r_).height - cols[1].get_bbox(r_).height
    cols[1].sep += dh / r_.points_to_pixels(1.0) / (len(cols[1].get_children()) - 1)
    fig.canvas.draw()
    out = []                                              # every label inside its panel, every legend entry inside its box
    for ax in axes.flat:
        inner = _inner(ax, fig)
        for t in ax.texts:
            e = t.get_bbox_patch().get_window_extent(r) if t.get_bbox_patch() else t.get_window_extent(r)
            if not (inner.contains(e.x0, e.y0) and inner.contains(e.x1, e.y1)):
                out.append(('text', t.get_text()))
    for lg in fig.legends:
        e = lg.get_window_extent(r)
        out += [('legend text wider than its box', t.get_text()[:30]) for t in lg.get_texts() if t.get_window_extent(r).x1 > e.x1 - 1]
        if e.y1 > fig.bbox.y1:
            out.append(('legend above the figure', round((e.y1 - fig.bbox.y1) / fig.dpi, 3)))
    for t in fig.texts:
        e = t.get_window_extent(r)
        if e.x0 < 0 or e.y0 < 0 or e.x1 > fig.bbox.x1:
            out.append(('outside the figure', t.get_text()[:30]))
    print('labels outside their panels:', out or 'none')
    return fig

def make():
    """Draws the figure and saves it in the output folder (see nudmgp.figures.set_output_folder); returns the figure(s)."""
    out = []
    for kind, name in (('decay', 'fig8_channels_decay'), ('annihilation', 'fig9_channels_annihilation')):
        fig = fitted(draw_fig4, kind)
        save(fig, name)
        out.append(fig)
    return out


if __name__ == '__main__':
    make()
