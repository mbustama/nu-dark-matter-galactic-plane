"""Fig. A.3 of the paper: present limits against pseudo-experiments without dark matter.

Redrawn by make() from data/figures/figA3_pseudoexperiments.json, in the package.  The drawing code is the paper's.
"""
from .common import *
from .data import load

_D = load('figA3_pseudoexperiments')
today = _D['today']
toyq = _D['toyq']

C_BR68, C_BR95 = '#00CC00', '#FFEE00'                 # the usual green and yellow of a Brazil plot


def draw_figA1b():
    # today's limit against the pseudo-experiments, one column wide, as Fig. 1
    H = H1
    fig, axs = plt.subplots(2, 1, figsize=(W1, H), sharex=True)
    fig.subplots_adjust(left=0.2, right=0.96, top=1 - 0.85 / H, bottom=0.45 / H, hspace=0.06)
    for a, kind in zip(axs, ('decay', 'annihilation')):
        b = toyq[(toyq.kind == kind) & (toyq.channel == 'nu')].sort_values('mass')
        d = today[today.kind == kind].sort_values('mass')
        # a Brazil plot
        a.fill_between(b.mass, b['q2.5'], b['q97.5'], color=C_BR95, lw=0)
        a.fill_between(b.mass, b['q16'], b['q84'], color=C_BR68, lw=0)
        a.plot(b.mass, b.q50, '--', color='0.3', lw=1.2)
        a.plot(d.mass, d.limit, '-', color=C_TODAY, lw=1.6)
        a.set_xscale('log'); a.set_yscale('log'); a.set_xlim(1e3, 1e7)
        a.set_ylim(top=1e30 if kind == 'decay' else 1e-22)
        a.set_ylabel(r'Lifetime, $\tau$ [s]' if kind == 'decay' else r'Cross section, $\langle\sigma v\rangle$ [cm$^3$ s$^{-1}$]',
                     fontsize=FS1['label'])
        a.tick_params(labelsize=FS1['tick'])
        a.tick_params(axis='x', which='major', pad=0.7 * plt.rcParams['xtick.major.pad'])
        a.annotate((r'$\chi\to$ ' if kind == 'decay' else r'$\chi + \chi\to$ ') + r'$\nu + \bar\nu$', (1, 0),
                   xycoords='axes fraction', xytext=(-15, 15), textcoords='offset points', ha='right', va='bottom',
                   fontsize=FS1['text'], bbox=BOX1)
    axs[0].annotate(r'All curves, 95\% C.L.', (1, 0), xycoords='axes fraction', xytext=(-15, 38), textcoords='offset points',
                    ha='right', va='bottom', fontsize=FS1['text'])          # above the label, under the curves
    axs[1].set_xlabel(r'Dark-matter mass, $m$ [GeV]', fontsize=FS1['label'])
    fig.align_ylabels(axs)
    fig.canvas.draw()                                     # the note's right border at the label box's, 2 pt above it
    r_ = fig.canvas.get_renderer()
    bx, ae, pt = axs[0].texts[0].get_bbox_patch().get_window_extent(r_), axs[0].get_window_extent(), fig.dpi / 72
    axs[0].texts[1].xyann = ((bx.x1 - ae.x1) / pt, (bx.y1 - ae.y0) / pt + 2)
    L = plt.Line2D; P = matplotlib.patches.Patch
    h = [L([], [], color=C_TODAY, lw=1.6), L([], [], color='0.3', lw=1.2, ls='--'), P(color=C_BR68, lw=0), P(color=C_BR95, lw=0)]
    lab = [TODAY_LABEL, 'Median of 200 pseudo-experiments, no DM', r'68\% of them', r'95\% of them']
    p = axs[0].get_position()
    lg = fig.legend(h, lab, loc='lower left', bbox_to_anchor=(p.x0, p.y1 + 0.08 / H, p.x1 - p.x0, 0.0), mode='expand', ncol=1,
                    fontsize=FS1['legend'], borderaxespad=0.0, handlelength=1.4, handletextpad=0.4, labelspacing=0.3)
    print('labels outside their panels:', spills_any(fig, list(axs)) or 'none')
    for kind in ('decay', 'annihilation'):
        b = toyq[(toyq.kind == kind) & (toyq.channel == 'nu')].sort_values('mass')
        d = today[today.kind == kind].sort_values('mass')
        q = {k_: np.interp(np.log10(d.mass), np.log10(b.mass), b[k_]) for k_ in ('q2.5', 'q16', 'q84', 'q97.5')}
        print(f"{kind}: today inside the 68% band at {int(((d.limit >= q['q16']) & (d.limit <= q['q84'])).sum())} of {len(d)} "
              f"masses, inside the 95% band at {int(((d.limit >= q['q2.5']) & (d.limit <= q['q97.5'])).sum())}")
    return fig

def make():
    """Draws the figure and saves it in the output folder (see nudmgp.figures.set_output_folder); returns the figure(s)."""
    out = []
    fig = fitted(draw_figA1b)
    save(fig, 'figA3_pseudoexperiments')
    out.append(fig)
    return out


if __name__ == '__main__':
    make()
