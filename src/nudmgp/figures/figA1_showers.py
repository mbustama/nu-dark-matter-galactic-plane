"""Fig. A.1 of the paper: IceCube's public showers against the model without dark matter.

Redrawn by make() from data/figures/figA1_showers.json, in the package.  The drawing code is the paper's.
"""
from .common import *
from .data import load

_D = load('figA1_showers')
rdA = _D['rdA']

C_MU = '#4477AA'                                          # atmospheric muons; the other parts as in the spectra figure


def draw_figA1a():
    # the spectrum, one column wide; the legend above the panel, as wide as it
    H = 3.95
    fig, (ax, rax) = plt.subplots(2, 1, figsize=(W1, H), sharex=True, gridspec_kw=dict(height_ratios=[3, 1]))
    fig.subplots_adjust(left=0.2, right=0.96, top=1 - 0.8 / H, bottom=0.45 / H, hspace=0.05)   # less space above
    # then a little back ("I think you overdid with cutting the blank space near the top")
    s2 = rdA['step2']
    E = 10 ** np.array(rdA['lg_edges']); x = np.sqrt(E[1:] * E[:-1])
    data, fitm, nom = np.array(rdA['data']), np.array(s2['model_fit']), np.array(s2['model_nominal'])
    c = {k: np.array(v) for k, v in s2['components'].items()}
    parts = [(r'Atmospheric $\nu$', c['atm_conv'] + c['atm_prompt'], C_ATM), (r'Atmospheric $\mu$', c['muons'], C_MU),
             (r'Extragalactic $\nu$', c['astro_e'] + c['astro_mu'] + c['astro_tau'], C_DIFF),
             (r'Galactic-plane $\nu$', np.array(s2['plane']), C_PLANE)]
    hs = []
    ok = data > 0
    hs.append(ax.errorbar(x[ok], data[ok], yerr=np.sqrt(data[ok]), fmt='o', color='k', ms=2.0, lw=0.8, zorder=4))
    hs.append(ax.stairs(fitm, E, color='k', lw=1.3, zorder=3))
    hs.append(ax.stairs(nom, E, color='0.45', lw=1.1, ls='--', zorder=3))
    for name, y, col in parts:
        hs.append(ax.stairs(y, E, color=col, lw=1.0, zorder=2))
    labs = ['Real cascade events', 'Model, after fit', 'Model, before fit'] + [n + ', before fit' for n, _, _ in parts]
    ax.set_xscale('log'); ax.set_yscale('log'); ax.set_xlim(E[0], E[-1]); ax.set_ylim(0.05, 1e4)   # cut at 1e4
    ax.set_ylabel('Events per bin', fontsize=FS1['label'])
    ax.tick_params(labelsize=FS1['tick'])
    p = ax.get_position()
    fig.legend(hs, labs, loc='lower left', bbox_to_anchor=(p.x0, p.y1 + 0.08 / H, p.x1 - p.x0, 0.0), mode='expand', ncol=2,
               fontsize=FS1['legend'] - 1, borderaxespad=0.0, handlelength=1.3, handletextpad=0.4, columnspacing=0.6)
    pull = (data - fitm) / np.sqrt(fitm)
    rax.axhspan(-1, 1, color='0.85', lw=0); rax.axhline(0, color='k', lw=0.8)
    rax.plot(x, pull, 'o', color='k', ms=2.0)
    rax.set_ylim(-3.5, 3.5); rax.set_yticks([-2, 0, 2])
    rax.set_ylabel(r'Pull [$\sigma$]', fontsize=FS1['label'])
    rax.set_xlabel(r'Measured energy, $E$ [GeV]', fontsize=FS1['label'])
    rax.tick_params(labelsize=FS1['tick'])
    rax.tick_params(axis='x', which='major', pad=0.7 * plt.rcParams['xtick.major.pad'])
    fig.align_ylabels([ax, rax])
    print('labels outside their panels:', spills_any(fig, [ax]) or 'none')
    k = int(np.nanargmax(np.abs(np.where(fitm >= 10, pull, np.nan))))
    print(f'pulls: largest |pull| where the model expects >= 10 events: {pull[k]:+.2f} at {E[k]:.3g}-{E[k + 1]:.3g} GeV; '
          f'bins within 1 sigma: {int((np.abs(pull) <= 1).sum())} of {len(pull)}')
    return fig

def make():
    """Draws the figure and saves it in the output folder (see nudmgp.figures.set_output_folder); returns the figure(s)."""
    out = []
    fig = fitted(draw_figA1a)
    save(fig, 'figA1_showers')
    out.append(fig)
    return out


if __name__ == '__main__':
    make()
