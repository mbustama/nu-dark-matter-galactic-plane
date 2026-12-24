"""Fig. 6 of the paper: mass and lifetime or cross section of dark matter measured by future neutrino telescopes.

Redrawn by make() from data/figures/fig6_measurement.json, in the package.  The drawing code is the paper's.
"""
from .common import *
from .data import load

_D = load('fig6_measurement')
meas = _D['meas']
today = _D['today']

LR = np.linspace(-1.0, 0.7, 341)                          # log10(s / s_true): the grid's top is 10^0.7
DMF = np.linspace(-0.4, 0.4, 801)                         # log10(m / m_true): both panels' shared 40-160 TeV


def chi2_surface(set_, kind, cap=12.0):
    # Delta chi^2 on (DMF, LR): linear in log s at each trial mass, then PCHIP in log m; values above the cap held at it
    r = meas[(set_, kind)]
    pts = sorted(r['pts'], key=lambda p: p[0])
    cmin = min(p[1] for p in pts)
    cols = []
    for dm_, c0, sh, g in pts:
        if not g:                                         # the walk stopped at once: above the cap everywhere
            cols.append(np.full(LR.size, cap))
            continue
        x = np.array([math.log10(max(q['ratio'], 1e-3)) for q in g] + [math.log10(max(sh, 1e-3))])
        y = np.array([q['chi2'] for q in g] + [c0])
        o = np.argsort(x)
        x, y = x[o], y[o]
        keep = np.r_[True, np.diff(x) > 1e-9]
        cols.append(np.minimum(np.interp(LR, x[keep], y[keep]) - cmin, cap))
    Z = PchipInterpolator(np.array([p[0] for p in pts]), np.array(cols), axis=0)(DMF)
    return np.clip(Z, 0.0, cap), r['true']


def physical(kind, s_ref):
    return s_ref * SV_REF if kind == 'annihilation' else TAU_REF / s_ref


SURF = {(s_, k): chi2_surface(s_, k) for s_ in ('all8', 'existing', 'icecube') for k in ('decay', 'annihilation')}


def draw_measure(xr=(40, 160)):
    # one mass axis for both panels
    H = H1 + 0.15
    fig, axes = plt.subplots(2, 1, figsize=(W1, H), sharex=True)
    fig.subplots_adjust(left=0.2, right=0.96, top=0.86 * H1 / H, bottom=0.085 * H1 / H, hspace=0.06)
    for ax, kind in zip(axes, ('decay', 'annihilation')):
        Z, tr = SURF[('all8', kind)]
        mt, st = 10 ** tr['log10_m'], tr['s_ref']
        M, Y = np.meshgrid(mt * 10 ** DMF / 1e3, physical(kind, st * 10 ** LR), indexing='ij')     # mass in TeV
        for lvl in (6.18, 2.30):
            ax.contourf(M, Y, Z, levels=[-1, lvl], colors=[C_ALL], alpha=CL_FILL[lvl], zorder=3)
        for s_, col, lab in SETSD[:2]:
            Zs, _ = SURF[(s_, kind)]
            ax.contour(M, Y, Zs, levels=[2.30, 6.18], colors=[col], linewidths=1.4, linestyles=['--', '-'], zorder=4)
        ax.plot(mt / 1e3, physical(kind, st), '*', color='k', ms=8, mec='w', mew=0.6, zorder=6)
        d = today[today.kind == kind].sort_values('mass')
        ax.plot(d.mass / 1e3, d.limit90, '-', color=C_TODAY, lw=0.9, zorder=4)
        ax.set_yscale('log')                              # mass axis linear
        ax.set_xlim(*xr)
        yl = sorted([physical(kind, st * 10 ** -1.0), physical(kind, st * 10 ** 0.9)])
        if kind == 'annihilation':
            yl[0] = 5e-26
        # beyond the grid (10^-1 to 10^0.7 of the true strength) only where no line reaches: room for the labels and,
        # at the bottom panel's bottom, the box of confidence levels
        ax.set_ylim(*yl)
        ax.fill_between(d.mass / 1e3, d.limit90, yl[0] / 10 if kind == 'decay' else yl[1] * 10, color='0.88', lw=0, zorder=1)
        if kind == 'decay':                               # the top panel only, raised clear of the ticks
            ax.text(0.97, 0.075, r'Excluded by present limits (90\% C.L.)', transform=ax.transAxes, ha='right', va='bottom',
                    fontsize=FS1['text'], color='0.35', zorder=5)
        ax.xaxis.set_major_locator(matplotlib.ticker.MultipleLocator(20))
        ax.xaxis.set_major_formatter(matplotlib.ticker.FormatStrFormatter('%d'))
        ax.xaxis.set_minor_locator(matplotlib.ticker.MultipleLocator(5))     # every 5 TeV
        ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
        ax.tick_params(labelsize=FS1['tick'], which='both')
        ax.tick_params(axis='x', which='major', pad=0.65 * plt.rcParams['xtick.major.pad'])   # 35% closer to the axis
        ax.set_ylabel(r'Lifetime, $\tau$ [s]' if kind == 'decay' else r'Cross section, $\langle\sigma v\rangle$ [cm$^3$ s$^{-1}$]', fontsize=FS1['label'])
        ax.annotate(('Decay' if kind == 'decay' else 'Annihilation') + r' into $\nu\bar\nu$', (0, 1), xycoords='axes fraction',
                    xytext=(15, -15), textcoords='offset points', ha='left', va='top', fontsize=FS1['text'], bbox=BOX1, zorder=6)
    axes[-1].set_xlabel(r'Dark-matter mass, $m$ [TeV]', fontsize=FS1['label'])
    fig.align_ylabels(axes)
    P = matplotlib.patches.Patch
    L = plt.Line2D
    h = [L([], [], color=col, lw=1.4) for s_, col, lab in SETSD[:2]] + [P(color=C_ALL, alpha=CL_FILL[2.30], lw=0)]
    x0, x1 = axes[0].get_position().x0, axes[0].get_position().x1
    fig.legend(h, [lab for s_, col, lab in SETSD], loc='lower left', bbox_to_anchor=(x0, axes[0].get_position().y1 + 0.012, x1 - x0, 0.0),
               mode='expand', ncol=1, fontsize=FS1['legend'], borderaxespad=0.0, handlelength=1.6, handletextpad=0.4,
               title='Dark-matter measurement projections', title_fontsize=FS1['text'])   # as Fig. 5's top box
    HT = matplotlib.legend_handler.HandlerTuple(ndivide=None, pad=0.3)
    leg = axes[1].legend([(P(color=C_ALL, alpha=CL_FILL[2.30] + CL_FILL[6.18] * (1 - CL_FILL[2.30]), lw=0), L([], [], color='0.3', ls='--', lw=1.4)),
                          (P(color=C_ALL, alpha=CL_FILL[6.18], lw=0), L([], [], color='0.3', ls='-', lw=1.4)),
                          L([], [], ls='none', marker='*', color='k', ms=8, mec='w', mew=0.6)],
                         [r'68\% C.L.', r'95\% C.L.', 'True value'], handler_map={tuple: HT}, title='Allowed region',
                         loc='lower left', bbox_to_anchor=(0, 0), bbox_transform=matplotlib.transforms.offset_copy(
                             axes[1].transAxes, fig=fig, x=11.5, y=11.5, units='points'), ncol=3, columnspacing=0.7,
                         fontsize=FS1['legend'], title_fontsize=FS1['legend'], borderaxespad=0.0, handlelength=2.2, handletextpad=0.3,
                         borderpad=0.35, framealpha=0.7)                  # semi-transparent
    leg.set_zorder(7)
    print('labels outside their panels:', spills(fig, axes) or 'none')
    return fig

def make():
    """Draws the figure and saves it in the output folder (see nudmgp.figures.set_output_folder); returns the figure(s)."""
    out = []
    fig = fitted(draw_measure)
    save(fig, 'fig6_measurement')
    out.append(fig)
    return out


if __name__ == '__main__':
    make()
