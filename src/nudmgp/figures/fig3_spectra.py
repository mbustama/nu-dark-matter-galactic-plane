"""Fig. 3 of the paper: neutrino fluxes averaged over the sky: dark matter at present limits and other high-energy fluxes.

Redrawn by make() from data/figures/fig3_spectra.json, in the package.  The drawing code is the paper's.
"""
from .common import *
from .data import load

_D = load('fig3_spectra')
FLUX = _D['FLUX']
abands = _D['abands']
atm = _D['atm']
band = _D['band']
diff = _D['diff']
pband = _D['pband']
plane = _D['plane']

C_DM = {1e5: '#0072B2', 1e6: '#E69F00'}               # the two masses (Okabe-Ito blue and orange)


def draw_spectra():
    H = 5.3
    fig, axes = plt.subplots(2, 1, figsize=(W1, H), sharex=True)
    fig.subplots_adjust(left=0.2, right=0.96, top=0.86, bottom=0.085, hspace=0.06)
    for ax, kind in zip(axes, ('decay', 'annihilation')):
        ax.plot(E, E ** 2 * atm, color=C_ATM, lw=2.0, zorder=2)
        ax.fill_between(E, abands[2], abands[3], color=C_ATM, alpha=0.15, lw=0, zorder=1)     # prompt: 0 to 4 times nominal
        ax.fill_between(E, abands[0], abands[1], color=C_ATM, alpha=0.35, lw=0, zorder=1)     # 68%, the fits' priors
        ax.plot(E, E ** 2 * plane, color=C_PLANE, lw=1.6, zorder=3)
        ax.fill_between(E, pband[0], pband[1], color=C_PLANE, alpha=0.2, lw=0, zorder=1)
        ax.plot(E, E ** 2 * diff, color=C_DIFF, lw=1.6, zorder=3)
        ax.fill_between(E, band[0], band[1], where=(E >= 1.37e4) & (E <= 4.7e6), color=C_DIFF, alpha=0.25, lw=0, zorder=1)
        for m in (1e5, 1e6):
            lim, gal, eg, line = FLUX[(kind, m)]
            col = C_DM[m]
            ok = gal > 0
            ax.plot(EC[ok], gal[ok], '--', color=col, lw=1.3, zorder=4)
            ax.plot(EC[eg > 0], eg[eg > 0], ':', color=col, lw=1.3, zorder=4)
            tot = gal + eg
            ax.plot(EC[tot > 0], tot[tot > 0], '-', color=col, lw=1.6, zorder=5)
            if line:                                      # the Galactic line, a spike up to E Phi_line
                k = np.searchsorted(EC, line[0]) - 1
                ax.plot([line[0], line[0]], [tot[max(k, 0)], line[1]], '-', color=col, lw=1.6, zorder=5)
            ax.text(line[0] * 1.15, line[1], ('100 TeV' if m == 1e5 else '1 PeV'), color=col, fontsize=FS1['name'],
                    ha='left', va='center', path_effects=WHITE_EDGE)
        ax.set_xscale('log'); ax.set_yscale('log'); ax.set_xlim(1e3, 1e7)
        ax.set_ylim(1e-11, 3e-5)
        ax.tick_params(labelsize=FS1['tick'])
        ax.tick_params(axis='x', which='major', pad=0.7 * plt.rcParams['xtick.major.pad'])
        ax.annotate(('Decay' if kind == 'decay' else 'Annihilation') + r' into $\nu\bar\nu$', (1, 1), xycoords='axes fraction',
                    xytext=(-15, -15), textcoords='offset points', ha='right', va='top', fontsize=FS1['text'], bbox=BOX1)   # top right
    axes[-1].set_xlabel(r'Neutrino energy, $E_\nu$ [GeV]', fontsize=FS1['label'])
    y_mid = 0.5 * (axes[0].get_position().y1 + axes[1].get_position().y0)     # one y label for both panels
    fig.canvas.draw()                                     # 4 pt from the tick labels, the axis-label gap of Fig. 1 (matplotlib's
    r_ = fig.canvas.get_renderer()                        # default labelpad
    x_tick = min(t.get_window_extent(r_).x0 for ax in axes for t in ax.get_yticklabels() if t.get_visible() and t.get_text())
    fig.text((x_tick - 4 * fig.dpi / 72) / fig.bbox.width, y_mid, r'All-flavor flux, $E^2\Phi$ [GeV cm$^{-2}$ s$^{-1}$ sr$^{-1}$]',
             rotation=90, ha='right', va='center', fontsize=FS1['label'])
    L = plt.Line2D
    h = [L([], [], color='0.2', ls='-', lw=1.6), L([], [], color='0.2', ls='--', lw=1.3), L([], [], color='0.2', ls=':', lw=1.3),
         L([], [], color=C_PLANE, lw=1.6), L([], [], color=C_DIFF, lw=1.6), L([], [], color=C_ATM, lw=2.0)]
    lab = ['DM, total', 'DM, Galactic', 'DM, extragalactic', 'Galactic plane (IceCube)', 'IceCube diffuse fit', 'Atmospheric']
    x0, x1 = axes[0].get_position().x0, axes[0].get_position().x1
    fig.legend(h, lab, loc='lower left', bbox_to_anchor=(x0, axes[0].get_position().y1 + 0.012, x1 - x0, 0.0), mode='expand',
               ncol=2, fontsize=FS1['legend'], borderaxespad=0.0, handlelength=1.4, handletextpad=0.4, columnspacing=1.6)
    print('labels outside their panels:', spills(fig, axes) or 'none')
    return fig

def make():
    """Draws the figure and saves it in the output folder (see nudmgp.figures.set_output_folder); returns the figure(s)."""
    out = []
    fig = fitted(draw_spectra)
    save(fig, 'fig3_spectra')
    out.append(fig)
    return out


if __name__ == '__main__':
    make()
