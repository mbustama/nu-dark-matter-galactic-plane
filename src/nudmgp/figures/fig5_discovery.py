"""Fig. 5 of the paper: discovery reach of future neutrino telescopes.

Redrawn by make() from data/figures/fig5_discovery.json, in the package.  The drawing code is the paper's.
"""
from .common import *
from .data import load

_D = load('fig5_discovery')
IC_RATIO = _D['IC_RATIO']
dglob = _D['dglob']
fc = _D['fc']
today = _D['today']

LEVEL = {3: '3s', 5: '5s'}


def discovery_line(set_, kind, z):
    # the lifetime (decay) or cross section (annihilation) discovered at z sigma, mass free, at each grid mass
    pts = sorted((r['log10_m'], r['k_needed_global'][LEVEL[z]]) for r in dglob['benchmarks'] if r['set'] == set_ and r['kind'] == kind)
    g = fc[(fc.set == set_) & (fc.kind == kind)].sort_values('mass')
    if set_ == 'icecube':
        s90 = g.limit_95 / IC_RATIO if kind == 'annihilation' else g.limit_95 * IC_RATIO
    else:
        s90 = g.limit_90
    k = np.interp(np.log10(g.mass), [p[0] for p in pts], [p[1] for p in pts])
    return g.mass.values, (s90 / k if kind == 'decay' else s90 * k).values


def draw_discovery():
    H = H1 + 0.15                                         # three legend entries and the box's title; the panels as Fig. 1's
    fig, axes = plt.subplots(2, 1, figsize=(W1, H), sharex=True)
    fig.subplots_adjust(left=0.2, right=0.96, top=0.86 * H1 / H, bottom=0.085 * H1 / H, hspace=0.06)
    for ax, kind in zip(axes, ('decay', 'annihilation')):
        d = today[today.kind == kind].sort_values('mass')
        ax.plot(d.mass, d.limit90, '-', color=C_TODAY, lw=0.9, zorder=4)   # thinner, no legend entry
        ys = list(d.limit90)
        for s_, col, lab in SETSD:
            for z, ls in ((3, '--'), (5, '-')):
                m_, y_ = discovery_line(s_, kind, z)
                ax.plot(m_, y_, ls, color=col, lw=1.4, label=lab if z == 5 else None, zorder=3)
                ys += list(y_)
        ax.set_xscale('log'); ax.set_yscale('log'); ax.set_xlim(1e3, 1e7)
        lo, hi = min(ys) / 3, max(ys) * 3
        ax.fill_between(d.mass, d.limit90, lo / 10 if kind == 'decay' else hi * 10, color='0.88', lw=0, zorder=1)
        ax.set_ylim(lo, hi)
        ax.text(0.27 if kind == 'decay' else 0.35, 0.09 if kind == 'decay' else 0.68,   # inside the shading, clear of the
                'Excluded by\npresent limits\n' + r'(90\% C.L.)', transform=ax.transAxes, ha='center',   # ticks, the lines and the legend
                va='bottom' if kind == 'decay' else 'top', fontsize=FS1['text'], color='0.35', zorder=5, multialignment='center')
        ax.tick_params(labelsize=FS1['tick'])
        ax.tick_params(axis='x', which='major', pad=0.7 * plt.rcParams['xtick.major.pad'])
        ax.set_ylabel(r'Lifetime, $\tau$ [s]' if kind == 'decay' else r'Cross section, $\langle\sigma v\rangle$ [cm$^3$ s$^{-1}$]', fontsize=FS1['label'])
        ax.annotate(('Decay' if kind == 'decay' else 'Annihilation') + r' into $\nu\bar\nu$', (0, 1), xycoords='axes fraction',
                    xytext=(15, -15) if kind == 'decay' else (15, -15), textcoords='offset points', ha='left', va='top',
                    fontsize=FS1['text'], bbox=BOX1, zorder=6)
    axes[-1].set_xlabel(r'Dark-matter mass, $m$ [GeV]', fontsize=FS1['label'])
    fig.align_ylabels(axes)
    h, lab = axes[0].get_legend_handles_labels()          # the top box: the telescope sets only
    x0, x1 = axes[0].get_position().x0, axes[0].get_position().x1
    fig.legend(h, lab, loc='lower left', bbox_to_anchor=(x0, axes[0].get_position().y1 + 0.012, x1 - x0, 0.0),
               mode='expand', ncol=1, fontsize=FS1['legend'], borderaxespad=0.0, handlelength=1.6, handletextpad=0.4,
               title='Dark-matter discovery projections', title_fontsize=FS1['text'])
                                                                                           # than the entries
    # a second box, in the top panel's lower right: the line styles
    leg = axes[0].legend([plt.Line2D([], [], color='0.3', ls='--', lw=1.4), plt.Line2D([], [], color='0.3', ls='-', lw=1.4)],
                         [r'$3\sigma$', r'$5\sigma$'], title='Discovery significance', loc='lower right', ncol=2,
                         bbox_to_anchor=(1, 0), bbox_transform=matplotlib.transforms.offset_copy(axes[0].transAxes, fig=fig,
                                                                                                 x=-11.5, y=11.5, units='points'),
                         fontsize=FS1['legend'], title_fontsize=FS1['legend'], borderaxespad=0.0, handlelength=1.6,
                         handletextpad=0.4)
    leg.set_zorder(7)
    fig.canvas.draw()
    lab_box = [t_ for t_ in axes[1].texts if t_.get_bbox_patch()][0].get_bbox_patch().get_window_extent(fig.canvas.get_renderer())
    exc = [t_ for t_ in axes[1].texts if t_.get_text().startswith('Excluded')][0]
    exc.set_x(axes[1].transAxes.inverted().transform((0.5 * (lab_box.x0 + lab_box.x1), 0))[0])
    print('labels outside their panels:', spills(fig, axes) or 'none')
    return fig

def make():
    """Draws the figure and saves it in the output folder (see nudmgp.figures.set_output_folder); returns the figure(s)."""
    out = []
    fig = fitted(draw_discovery)
    save(fig, 'fig5_discovery')
    out.append(fig)
    return out


if __name__ == '__main__':
    make()
