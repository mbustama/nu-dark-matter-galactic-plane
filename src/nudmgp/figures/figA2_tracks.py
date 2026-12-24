"""Fig. A.2 of the paper: the tracks of IceTracks-DR2 against their expectation from exchanged times.

Redrawn by make() from data/figures/figA2_tracks.json, in the package.  The drawing code is the paper's.
"""
from .common import *
from .data import load

_D = load('figA2_tracks')
mu_t = _D['mu_t']
trk = _D['trk']

RA_GC = 266.405                                           # the Galactic Center's right ascension [deg]


def draw_figA1c():
    H = 3.3
    fig, (ax, rax) = plt.subplots(2, 1, figsize=(W1, H), sharex=True, gridspec_kw=dict(height_ratios=[3, 1]))
    fig.subplots_adjust(left=0.2, right=0.96, top=1 - 0.45 / H, bottom=0.45 / H, hspace=0.05)
    nra = trk.N.shape[1]
    edges = np.linspace(0, 360, nra + 1); x = 0.5 * (edges[1:] + edges[:-1])
    S, M = trk.N.sum(axis=0), mu_t.sum(axis=0)
    hs = [ax.errorbar(x, S, yerr=np.sqrt(S), fmt='o', color='k', ms=2.2, lw=0.8, zorder=4),
          ax.stairs(M, edges, color='k', lw=1.2, zorder=3)]
    for a in (ax, rax):
        a.axvline(RA_GC, color='0.5', lw=0.8, ls=':', zorder=1)
    # the name with a filled triangle pointing at the line
    tr = matplotlib.transforms.blended_transform_factory(ax.transData, ax.transAxes)
    ax.plot([RA_GC], [0], marker='>', ms=4.5, color='0.35', lw=0, clip_on=False,
            transform=matplotlib.transforms.offset_copy(tr, fig=fig, x=-3.5, y=13, units='points'))
    ax.annotate('Galactic Center', (RA_GC, 0), xycoords=tr, xytext=(-8, 13), textcoords='offset points',
                ha='right', va='center', fontsize=FS1['legend'], color='0.35')
    ax.set_xlim(0, 360)
    ax.set_ylim(44.8e3, 46.2e3)
    ax.yaxis.set_major_locator(matplotlib.ticker.MultipleLocator(200))   # ticks that one decimal prints exactly
    ax.yaxis.set_minor_locator(matplotlib.ticker.MultipleLocator(50))
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: r'%.1f' % (v / 1e3)))
    ax.set_ylabel(r'Events per bin [$10^3$]', fontsize=FS1['label'])
    ax.tick_params(labelsize=FS1['tick'])
    # the groups' chi^2 goes in the caption
    pull = (S - M) / np.sqrt(M)
    rax.axhspan(-1, 1, color='0.85', lw=0); rax.axhline(0, color='k', lw=0.8)
    rax.plot(x, pull, 'o', color='k', ms=2.2)
    rax.set_ylim(-3.5, 3.5); rax.set_yticks([-2, 0, 2])
    rax.set_ylabel(r'Pull [$\sigma$]', fontsize=FS1['label'])
    rax.set_xlabel(r'Right ascension, $\alpha$ [$^\circ$]', fontsize=FS1['label'])
    rax.xaxis.set_major_locator(matplotlib.ticker.MultipleLocator(60)); rax.xaxis.set_minor_locator(matplotlib.ticker.MultipleLocator(10))
    rax.tick_params(labelsize=FS1['tick'])
    rax.tick_params(axis='x', which='major', pad=0.65 * plt.rcParams['xtick.major.pad'])   # as in Fig. 6
    fig.align_ylabels([ax, rax])
    p = ax.get_position()
    fig.legend(hs, ['IceTracks-DR2', 'Scrambled expectation'], loc='lower left',
               bbox_to_anchor=(p.x0, p.y1 + 0.08 / H, p.x1 - p.x0, 0.0), mode='expand', ncol=2, fontsize=FS1['legend'],
               borderaxespad=0.0, handlelength=1.3, handletextpad=0.4, columnspacing=0.8)     # one row
    print('labels outside their panels:', spills_any(fig, [ax]) or 'none')
    print(f'error bars past the y range: {int(((S + np.sqrt(S)) > 46.2e3).sum())} above, {int(((S - np.sqrt(S)) < 44.8e3).sum())} below')
    print(f'summed over the groups: pulls {pull.min():+.2f} to {pull.max():+.2f}, {int((np.abs(pull) <= 1).sum())} of {nra} within 1 sigma; '
          f'chi2 of the sum {float((pull ** 2).sum()):.1f} for {nra - 1}')
    return fig

def make():
    """Draws the figure and saves it in the output folder (see nudmgp.figures.set_output_folder); returns the figure(s)."""
    out = []
    fig = fitted(draw_figA1c)
    save(fig, 'figA2_tracks')
    out.append(fig)
    return out


if __name__ == '__main__':
    make()
