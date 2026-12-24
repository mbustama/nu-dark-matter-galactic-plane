"""Fig. E.1 of the paper: our limits at two statistical thresholds.

Redrawn by make() from data/figures/figE1_confidence_levels.json, in the package.  The drawing code is the paper's.
"""
from .common import *
from .data import load

_D = load('figE1_confidence_levels')
fc = _D['fc']
today = _D['today']



def draw_cl_compare():
    H = H1 + 0.15 * TODAY_LABEL.count('\n')               # the curves' legend as Fig. 1's; panels as Fig. 1's
    fig, axes = plt.subplots(2, 1, figsize=(W1, H), sharex=True)
    fig.subplots_adjust(left=0.2, right=0.96, top=0.86 * H1 / H, bottom=0.085 * H1 / H, hspace=0.06)
    curves = [('today', C_TODAY, TODAY_LABEL)] + [(s_, c_, l_.split('\n')[0].replace(':', '')) for s_, c_, l_ in SETS1]
    for ax, kind in zip(axes, ('decay', 'annihilation')):
        for key, col, lab in curves:
            if key == 'today':
                d = today[today.kind == kind].sort_values('mass'); x, y95, y90 = d.mass, d.limit, d.limit90
            else:
                g = fc[(fc.set == key) & (fc.kind == kind)].sort_values('mass'); x, y95, y90 = g.mass, g.limit_95, g.limit_90
            ax.plot(x, y95, '-', color=col, lw=1.4, label=lab)
            ax.plot(x, y90, '--', color=col, lw=1.4)
        ax.set_xscale('log'); ax.set_yscale('log'); ax.set_xlim(1e3, 1e7)
        ax.tick_params(labelsize=FS1['tick'])
        ax.tick_params(axis='x', which='major', pad=0.7 * plt.rcParams['xtick.major.pad'])   # as in Fig. 5
        ax.set_ylabel(r'Lifetime, $\tau$ [s]' if kind == 'decay' else r'Cross section, $\langle\sigma v\rangle$ [cm$^3$ s$^{-1}$]', fontsize=FS1['label'])
        ax.annotate(('Decay' if kind == 'decay' else 'Annihilation') + r' into $\nu\bar\nu$', (0, 1), xycoords='axes fraction',
                    xytext=(15, -15), textcoords='offset points', ha='left', va='top', fontsize=FS1['text'], bbox=BOX1)
    axes[-1].set_xlabel(r'Dark-matter mass, $m$ [GeV]', fontsize=FS1['label'])
    fig.align_ylabels(axes)
    h, lab = axes[0].get_legend_handles_labels()
    x0, x1 = axes[0].get_position().x0, axes[0].get_position().x1
    fig.legend(h, [l.replace('%', r'\%') for l in lab], loc='lower left', bbox_to_anchor=(x0, axes[0].get_position().y1 + 0.012, x1 - x0, 0.0),
               mode='expand', ncol=1, fontsize=FS1['legend'], borderaxespad=0.0, handlelength=1.2, handletextpad=0.4)
    # the two confidence levels in a second box, in the top panel's lower right
    axes[0].legend([plt.Line2D([], [], color='0.3', ls='-', lw=1.4), plt.Line2D([], [], color='0.3', ls='--', lw=1.4)],
                   [r'95\% C.L.', r'90\% C.L.'], loc='lower right', fontsize=FS1['legend'], handlelength=1.6, handletextpad=0.4)
    print('labels outside their panels:', spills(fig, axes) or 'none')
    return fig

def make():
    """Draws the figure and saves it in the output folder (see nudmgp.figures.set_output_folder); returns the figure(s)."""
    out = []
    fig = fitted(draw_cl_compare)
    save(fig, 'figE1_confidence_levels')
    out.append(fig)
    return out


if __name__ == '__main__':
    make()
