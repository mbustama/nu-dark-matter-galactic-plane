"""Fig. 7 of the paper: neutrino flux from dark matter inferred by future neutrino telescopes.

Redrawn by make() from data/figures/fig7_inferred_flux.json, in the package.  The drawing code is the paper's.
"""
from .common import *
from .data import load

_D = load('fig7_inferred_flux')
FBAND = _D['FBAND']
FBEX = _D['FBEX']
abands = _D['abands']
atm = _D['atm']
band = _D['band']
diff = _D['diff']
pband = _D['pband']
plane = _D['plane']



def draw_measure_flux():
    H = 5.65                                              # two more legend entries than the
    fig, axes = plt.subplots(2, 1, figsize=(W1, H), sharex=True)
    fig.subplots_adjust(left=0.2, right=0.96, top=0.86, bottom=0.085, hspace=0.06)
    for ax, kind in zip(axes, ('decay', 'annihilation')):
        o, tru, ln = FBAND[kind]
        ax.plot(E, E ** 2 * atm, color=C_ATM, lw=1.2, zorder=2)
        ax.plot(E, E ** 2 * plane, color=C_PLANE, lw=1.2, zorder=2)
        ax.plot(E, E ** 2 * diff, color=C_DIFF, lw=1.2, zorder=2)
        # their uncertainty bands, as in the spectra figure
        ax.fill_between(E, abands[2], abands[3], color=C_ATM, alpha=0.15, lw=0, zorder=1)     # prompt: 0 to 4 times nominal
        ax.fill_between(E, abands[0], abands[1], color=C_ATM, alpha=0.35, lw=0, zorder=1)     # 68%, the fits' priors
        ax.fill_between(E, pband[0], pband[1], color=C_PLANE, alpha=0.2, lw=0, zorder=1)
        ax.fill_between(E, band[0], band[1], where=(E >= 1.37e4) & (E <= 4.7e6), color=C_DIFF, alpha=0.25, lw=0, zorder=1)
        for lvl in (6.18, 2.30):
            b = o[lvl]
            ok = (b['lo'] > 0) & (EC < b['qlo'])           # the continuum, below the lowest allowed line energy
            ax.fill_between(EC[ok], b['lo'][ok], b['hi'][ok], color=C_ALL, alpha=CL_FILL[lvl], lw=0, zorder=3)
            base = b['hi'][ok][-1]                         # the line: its range of energies, from the band's top to its largest E Phi
            ax.fill_between([b['qlo'], b['qhi']], [base] * 2, [b['top']] * 2, color=C_ALL, alpha=CL_FILL[lvl], lw=0, zorder=3)
        for lvl, ls in ((2.30, '-'), (6.18, '--')):         # the existing telescopes: the upper edge of each region
            b = FBEX[kind][0][lvl]
            okx = (b['hi'] > 0) & (EC < b['qlo'])
            ax.plot(list(EC[okx]) + [b['qlo'], b['qlo'], b['qhi'], b['qhi']],
                    list(b['hi'][okx]) + [b['hi'][okx][-1], b['top'], b['top'], 1e-11], ls, color=C_MID, lw=1.3, zorder=4)
        ok = tru > 0
        ax.plot(EC[ok], tru[ok], '-', color='k', lw=1.0, zorder=5)
        k_ = np.searchsorted(EC, ln[0]) - 1
        ax.plot([ln[0], ln[0]], [tru[max(k_, 0)], ln[1]], '-', color='k', lw=1.0, zorder=5)
        ax.set_xscale('log'); ax.set_yscale('log'); ax.set_xlim(1e3, 1e7)
        ax.set_ylim(1e-11, 3e-5)
        ax.tick_params(labelsize=FS1['tick'])
        ax.tick_params(axis='x', which='major', pad=0.7 * plt.rcParams['xtick.major.pad'])   # as in Fig. 5
        ax.annotate(('Decay' if kind == 'decay' else 'Annihilation') + r' into $\nu\bar\nu$', (1, 1), xycoords='axes fraction',
                    xytext=(-15, -15), textcoords='offset points', ha='right', va='top', fontsize=FS1['text'], bbox=BOX1)
    axes[-1].set_xlabel(r'Neutrino energy, $E_\nu$ [GeV]', fontsize=FS1['label'])
    y_mid = 0.5 * (axes[0].get_position().y1 + axes[1].get_position().y0)     # as Fig. 3
    fig.canvas.draw()
    r_ = fig.canvas.get_renderer()
    x_tick = min(t_.get_window_extent(r_).x0 for ax in axes for t_ in ax.get_yticklabels() if t_.get_visible() and t_.get_text())
    fig.text((x_tick - 4 * fig.dpi / 72) / fig.bbox.width, y_mid, r'All-flavor flux, $E^2\Phi$ [GeV cm$^{-2}$ s$^{-1}$ sr$^{-1}$]',
             rotation=90, ha='right', va='center', fontsize=FS1['label'])
    P = matplotlib.patches.Patch
    L = plt.Line2D
    h = [L([], [], color='k', lw=1.0), P(color=C_ALL, alpha=CL_FILL[2.30] + CL_FILL[6.18] * (1 - CL_FILL[2.30]), lw=0),
         P(color=C_ALL, alpha=CL_FILL[6.18], lw=0), L([], [], color=C_PLANE, lw=1.2), L([], [], color=C_DIFF, lw=1.2),
         L([], [], color=C_ATM, lw=1.2)]
    h = h[:3] + [L([], [], color=C_MID, lw=1.3, ls='-'), L([], [], color=C_MID, lw=1.3, ls='--')] + h[3:]
    lab = ['DM, true', r'DM, all eight, 68\%', r'DM, all eight, 95\%', r'DM, existing, 68\%', r'DM, existing, 95\%',
           'Galactic plane (IceCube)', 'IceCube diffuse fit', 'Atmospheric']
    x0, x1 = axes[0].get_position().x0, axes[0].get_position().x1
    fig.legend(h, lab, loc='lower left', bbox_to_anchor=(x0, axes[0].get_position().y1 + 0.012, x1 - x0, 0.0), mode='expand',
               ncol=2, fontsize=FS1['legend'], borderaxespad=0.0, handlelength=1.4, handletextpad=0.4, columnspacing=0.8)
    print('labels outside their panels:', spills(fig, axes) or 'none')
    return fig

def make():
    """Draws the figure and saves it in the output folder (see nudmgp.figures.set_output_folder); returns the figure(s)."""
    out = []
    fig = fitted(draw_measure_flux)
    save(fig, 'fig7_inferred_flux')
    out.append(fig)
    return out


if __name__ == '__main__':
    make()
