"""Fig. 1 of the paper: limits on heavy dark matter that decays or annihilates into neutrinos, present and projected.

Redrawn by make() from data/figures/fig1_limits.json, in the package.  The drawing code is the paper's.
"""
from .common import *
from .data import load

_D = load('fig1_limits')
fc = _D['fc']
pub = _D['pub']
today = _D['today']

PUB_NAME = {'IceCube 2018': 'IceCube 2018', 'IceCube HESE 7.5 yr': 'IceCube HESE 2023', 'ANTARES 4532 d': 'ANTARES 2025',
            'KM3NeT ARCA 331 d': 'KM3NeT/\nARCA 2025',         # on two lines, split after the slash
            'IceCube DeepCore lines': 'IceCube DeepCore 2023', 'Mukhopadhyay & Krnjaic': 'Mukhopadhyay \\&\nKrnjaic 2026'}
LEADER = {'ANTARES 2025'}
PHENO = {'Mukhopadhyay & Krnjaic'}
PUB_STRONGEST = 'Disfavored earlier'          # Fig. 1's name for the hatched region
DISF_Y = {'decay': 1.05e27, 'annihilation': 1.2e-23}   # the centre of each "Disfavored earlier" label
PUB_PREF = {('decay', 'IceCube 2018'): (4.4, ('below', 'above')), ('decay', 'IceCube HESE 7.5 yr'): (6.0, ('above', 'below')),
            ('annihilation', 'KM3NeT ARCA 331 d'): (3.6, ('above', 'below')),     # over the flat part, low
            ('annihilation', 'ANTARES 4532 d'): (3.4, ('above', 'below')),
            ('annihilation', 'IceCube HESE 7.5 yr'): (5.6, ('above', 'below')),
            ('decay', 'IceCube DeepCore lines'): (3.8, ('below', 'above')),
            ('annihilation', 'IceCube DeepCore lines'): (3.3, ('above', 'below')),
            ('annihilation', 'Mukhopadhyay & Krnjaic'): (5.0, ('above', 'below'))}


def _line_points(ax, step=1.0, lines=None):
    # the panel's lines as points in display coordinates, one per `step` pixels along each straight segment
    out = []
    for ln in (ax.get_lines() if lines is None else lines):
        v = ax.transData.transform(np.column_stack([ln.get_xdata(), ln.get_ydata()]))
        for a, b in zip(v[:-1], v[1:]):
            n = max(2, int(np.hypot(*(b - a)) / step) + 1)
            out.append(a + (b - a) * np.linspace(0, 1, n)[:, None])
    return np.vstack(out)


def _dist(bb, pts):
    # the shortest distance from a box to a set of points, in display units
    dx = np.maximum(np.maximum(bb.x0 - pts[:, 0], pts[:, 0] - bb.x1), 0)
    dy = np.maximum(np.maximum(bb.y0 - pts[:, 1], pts[:, 1] - bb.y1), 0)
    return np.hypot(dx, dy).min()


def place_name(ax, fig, line, text, pref, sides, boxes, **kw):
    # put `text` next to its own curve `line`, 2.5 pt above or below it, at the free spot nearest the preferred log10 mass
    r = fig.canvas.get_renderer()
    inner, pts = _inner(ax, fig), _line_points(ax)
    others = [_line_points(ax, lines=[l]) for l in ax.get_lines() if l is not line]
    mine = _line_points(ax, lines=[line])
    gap, pad = 2.5 * fig.dpi / 72, 1.5 * fig.dpi / 72
    v = ax.transData.transform(np.column_stack([line.get_xdata(), line.get_ydata()]))
    xs = np.arange(max(v[0, 0], inner.x0), min(v[-1, 0], inner.x1), 2.0)
    lx = np.log10(ax.transData.inverted().transform(np.column_stack([xs, np.zeros_like(xs)]))[:, 0])
    for i in np.argsort(np.abs(lx - pref)):
        x, y = xs[i], np.interp(xs[i], v[:, 0], v[:, 1])
        for side in sides:
            yy, va = (y + gap, 'bottom') if side == 'above' else (y - gap, 'top')
            for ha in ('center', 'left', 'right'):
                t = ax.text(*ax.transData.inverted().transform((x, yy)), text, ha=ha, va=va, **kw)
                bb = t.get_window_extent(r).padded(kw.get('bbox', {}).get('pad', 0) * fig.dpi / 72)   # with its box, if any
                q = bb.padded(pad)
                hit = ((pts[:, 0] > q.x0) & (pts[:, 0] < q.x1) & (pts[:, 1] > q.y0) & (pts[:, 1] < q.y1)).any()
                d = _dist(bb, mine)                       # closer to its own curve than to any other line
                own = all(_dist(bb, o) > d + gap for o in others)
                if (own and not hit and inner.contains(bb.x0, bb.y0) and inner.contains(bb.x1, bb.y1)
                        and not any(q.overlaps(o) for o in boxes)):
                    boxes.append(bb)
                    return t
                t.remove()
    print('NO FREE SPOT for', text)


def place_with_leader(ax, fig, line, text, pref, sides, boxes, max_pt=60, leader=True, **kw):
    # put `text` in the free spot nearest its own curve, straight above or below a point of it, and join the two by a
    # thin vertical line: the spot nearest the preferred log10 mass and closest to the curve is taken
    r = fig.canvas.get_renderer()
    inner, pts = _inner(ax, fig), _line_points(ax)
    pad, px = 4 * fig.dpi / 72, fig.dpi / 72              # 4 pt from every line: the name not read as another curve's
    v = ax.transData.transform(np.column_stack([line.get_xdata(), line.get_ydata()]))
    t = ax.text(0, 0, text, ha='center', va='bottom', transform=None, **kw)
    b0 = t.get_window_extent(r).padded(kw.get('bbox', {}).get('pad', 0) * fig.dpi / 72)   # the text's box (with its own
    # box, if any) for an anchor at (0, 0); moved by translation
    t.remove()
    xs = np.arange(max(v[0, 0], inner.x0), min(v[-1, 0], inner.x1), 2.0)
    lx = np.log10(ax.transData.inverted().transform(np.column_stack([xs, np.zeros_like(xs)]))[:, 0])
    best = None
    for i in np.argsort(np.abs(lx - pref)):
        x, y = xs[i], np.interp(xs[i], v[:, 0], v[:, 1])
        for side in sides:
            for d in np.arange(6, max_pt, 1.0) * px:
                yb = y + d if side == 'above' else y - d - b0.height     # the box's bottom edge
                bb = Bbox.from_extents(x + b0.x0, yb, x + b0.x1, yb + b0.height)
                q = bb.padded(pad)
                if not (inner.contains(bb.x0, bb.y0) and inner.contains(bb.x1, bb.y1)):
                    continue
                if ((pts[:, 0] > q.x0) & (pts[:, 0] < q.x1) & (pts[:, 1] > q.y0) & (pts[:, 1] < q.y1)).any():
                    continue
                if any(q.overlaps(o) for o in boxes):
                    continue
                y_end = bb.y0 - px if side == 'above' else bb.y1 + px
                seg = np.column_stack([np.full(50, x), np.linspace(y, y_end, 50)])
                if leader and any(((seg[:, 0] > o.x0 - 3 * px) & (seg[:, 0] < o.x1 + 3 * px) & (seg[:, 1] > o.y0 - 3 * px)
                        & (seg[:, 1] < o.y1 + 3 * px)).any() for o in boxes):    # the leader 3 pt clear of other names
                    continue
                if best is None or d < best[0]:
                    best = (d, x, y, yb, y_end)
                break                                     # the closest free spot at this mass
        if best is not None and abs(lx[i] - pref) > 0.3:  # stop once a spot is found and the search has moved 0.3 dex
            break
    if best is None:
        print('NO FREE SPOT for', text)
        return None
    d, x, y, yb, y_end = best
    inv = ax.transData.inverted()
    t = ax.text(*inv.transform((x, yb)), text, ha='center', va='bottom', **kw)
    (x0, y0), (x1, y1) = inv.transform((x, y)), inv.transform((x, y_end))
    if leader:                                            # leader=False: a name inside a hatched region needs none
        ax.plot([x0, x1], [y0, y1], '-', color=kw.get('color', 'k'), lw=0.6, zorder=2)
    boxes.append(t.get_window_extent(r))
    return t


def strongest_published(kind):
    # the strongest published neutrino limit at each mass (each as published: its own halo and C.L.), on a fine grid
    m = np.logspace(3, 7, 801)
    v = []
    for src, g in pub[pub.kind == kind].groupby('source'):
        if src in PHENO:                              # the collaborations' limits only
            continue
        g = g.sort_values('mass_GeV')
        y = 10 ** np.interp(np.log10(m), np.log10(g.mass_GeV), np.log10(g.limit), left=np.nan, right=np.nan)
        v.append(y)
    v = np.array(v)
    best = np.nanmin(v, axis=0) if kind == 'annihilation' else np.nanmax(v, axis=0)
    return m, best


H_FIG1 = 4.6


def draw_fig1(sets=SETS1, panel=dict(bbox=BOX1, color='k'), published='each', cl=90, h=H_FIG1):
    H = h + 0.15 * TODAY_LABEL.count('\n')                # 0.15 in per extra legend line of today's curve; the panels keep
    fig, axes = plt.subplots(2, 1, figsize=(W1, H), sharex=True)         # their size (one mass axis
    # the margins in inches as at 5.3 in (0.742 in above the panels for the legend, 0.4505 in below for the x label), so that
    # only the panels change height with h; at h = 5.3 this is the earlier top = 0.86 H1/H, bottom = 0.085 H1/H
    fig.subplots_adjust(left=0.2, right=0.96, top=1 - (0.742 + H - h) / H, bottom=0.4505 / H, hspace=0.06)
    named = []
    for ax, kind in zip(axes, ('decay', 'annihilation')):
        d = today[today.kind == kind].sort_values('mass')
        ax.plot(d.mass, d.limit90 if cl == 90 else d.limit, '-', color=C_TODAY, lw=1.6, label=TODAY_LABEL, zorder=4)
        for s_, col, lab in sets:
            g = fc[(fc.set == s_) & (fc.kind == kind)].sort_values('mass')
            ax.plot(g.mass, g.limit_90 if cl == 90 else g.limit_95, '-', color=col, lw=1.6, label=lab, zorder=3)
        if published == 'strongest':                      # one curve: the strongest published limit at each mass
            m_, b_ = strongest_published(kind)
            ok = np.isfinite(b_)
            ln, = ax.plot(m_[ok], b_[ok], '-', color=C_PUB, lw=1.0, zorder=2)      # its border solid
            if kind == 'decay':                           # the name inside the hatched region, in the top panel only
                named.append((ax, ln, PUB_STRONGEST, 5.6,     # "You can remove 'disfavored earlier' from the bottom panel",
                              ('below', 'above')))
        for src, g in (pub[pub.kind == kind].groupby('source') if published == 'each' else []):
            g = g.sort_values('mass_GeV')
            g = g[(g.mass_GeV >= 1e3) & (g.mass_GeV <= 1e7)]
            if len(g) < 2:
                continue
            ln, = ax.plot(g.mass_GeV, g.limit, '-.', color=C_PUB, lw=1.0, zorder=2)
            named.append((ax, ln, PUB_NAME[src]) + PUB_PREF[(kind, src)])
        ax.set_xscale('log'); ax.set_yscale('log')
        ax.set_xlim(1e3, 1e7)                             # the decay masses' range; annihilation ends at 6.8 PeV
        if published == 'strongest':                      # the region the published limits disfavor, hatched in gray
            lo, hi = ax.get_ylim()
            with plt.rc_context({'hatch.linewidth': 0.5}):
                ax.fill_between(m_[ok], b_[ok], hi * 10 if kind == 'annihilation' else lo / 10, facecolor='none',
                                edgecolor=C_HATCH, hatch='////', linewidth=0, zorder=1)
            ax.set_ylim(lo, hi)
        ax.tick_params(labelsize=FS1['tick'])
        ax.tick_params(axis='x', which='major', pad=0.7 * plt.rcParams['xtick.major.pad'])   # 30% closer to the axis
        ax.set_ylabel(r'Lifetime, $\tau$ [s]' if kind == 'decay' else r'Cross section, $\langle\sigma v\rangle$ [cm$^3$ s$^{-1}$]', fontsize=FS1['label'])
        # the panel label at the top left
        ax.annotate(('Decay' if kind == 'decay' else 'Annihilation') + r' into $\nu\bar\nu$', (0, 1), xycoords='axes fraction',
                    xytext=(15, -15), textcoords='offset points', ha='left', va='top', fontsize=FS1['text'], **panel)
        if kind == 'annihilation':                        # the confidence level, near the bottom panel's lower right
            ax.annotate(r'All curves, %d\%% C.L.' % cl, (1, 0), xycoords='axes fraction', xytext=(-11.5, 11.5),   # tucked into
                        # the corner, just clear of the 10-pt ticks, so that it clears the all-future curve (1.0e-25 at 60 TeV)
                        textcoords='offset points', ha='right', va='bottom', fontsize=FS1['text'], path_effects=WHITE_EDGE)
    axes[-1].set_xlabel(r'Dark-matter mass, $m$ [GeV]', fontsize=FS1['label'])
    fig.align_ylabels(axes)                               # the two y labels at one distance from the axis
    h, lab = axes[0].get_legend_handles_labels()
    x0, x1 = axes[0].get_position().x0, axes[0].get_position().x1          # the legend box as wide as the panels
    fig.legend(h, lab, loc='lower left', bbox_to_anchor=(x0, axes[0].get_position().y1 + 0.012, x1 - x0, 0.0),
               mode='expand', ncol=1, fontsize=FS1['legend'], borderaxespad=0.0, handlelength=1.2, handletextpad=0.4)
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    boxes = {ax: [(t.get_bbox_patch() or t).get_window_extent(r) for t in ax.texts] for ax in axes}   # the labels so far
    order = ('KM3NeT/\nARCA 2025', 'ANTARES 2025', 'IceCube DeepCore 2023', 'Mukhopadhyay \\&\nKrnjaic 2026', 'IceCube 2018',
             'IceCube HESE 2023', PUB_STRONGEST)          # ARCA's name beside its curve, then ANTARES's leader, then the rest
    for ax, ln, text, pref, sides in sorted(named, key=lambda n: order.index(n[2])):
        f = place_with_leader if text in LEADER else place_name
        kw = dict(color=C_PUB, fontsize=FS1['name'], multialignment='center')
        if text == PUB_STRONGEST:                          # inside the hatched region, white-edged, placed by hand
            kind = 'decay' if ax is axes[0] else 'annihilation'
            if kind == 'decay':                           # the C.L. note sits in the bottom panel; the mass axis is shared
                ref = [t for t in axes[1].texts if t.get_text().startswith('All curves')][0]
                x_left = axes[1].transData.inverted().transform((ref.get_window_extent(r).x0, 0))[0]
            else:
                ref = [t for t in ax.texts if t.get_bbox_patch()][0]
                x_left = ax.transData.inverted().transform((ref.get_bbox_patch().get_window_extent(r).x0, 0))[0]
            ax.text(x_left, DISF_Y[kind], text, ha='left', va='center', color=C_PUB, fontsize=FS1['text'], path_effects=WHITE_EDGE)
            continue
        if f(ax, fig, ln, text, pref, sides, boxes[ax], **kw) is None and f is place_name:
            print('  ... so', text.replace('\n', ' '), 'gets a leader line')
            place_with_leader(ax, fig, ln, text, pref, sides, boxes[ax], **kw)
    print('labels outside their panels:', spills(fig, axes) or 'none')
    return fig

def make():
    """Draws the figure and saves it in the output folder (see nudmgp.figures.set_output_folder); returns the figure(s)."""
    out = []
    fig = fitted(draw_fig1, published='strongest')
    save(fig, 'fig1_limits')
    out.append(fig)
    fig = fitted(draw_fig1, published='each', h=H1)      # at 5.3 in: every published curve's name needs the room
    save(fig, 'fig1_limits_each_published')
    out.append(fig)
    return out


if __name__ == '__main__':
    make()
