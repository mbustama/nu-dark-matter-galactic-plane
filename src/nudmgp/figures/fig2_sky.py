"""Fig. 2 of the paper: where on the sky the neutrino signal of dark matter in the Galaxy comes from.

Redrawn by make() from data/figures/fig2_sky.json, in the package.  The drawing code is the paper's.
"""
from .common import *
from .data import load

_D = load('fig2_sky')
nearest = _D['nearest']
sky = _D['sky']

lon = np.radians(np.linspace(-180, 180, 721))        # the plotted longitude, x = -l (l increasing to the left)
lat = np.radians(np.linspace(-90, 90, 361))
LON, LAT = np.meshgrid(0.5 * (lon[1:] + lon[:-1]), 0.5 * (lat[1:] + lat[:-1]))
F = fonts(W, 'one')


def draw_fig2(cmap='magma'):
    # the layout in inches, from the top: each map with its label above it, then one colorbar for both
    X0, LAB = 0.21, 0.19                              # X0: room on the left for the latitude labels beside the ellipse
    MAP_W = W - X0 - 0.03
    MAP_H = MAP_W / 2
    H = 0.06 + 2 * (LAB + MAP_H) + 0.04 + 0.62
    fig = plt.figure(figsize=(W, H))
    norm = LogNorm(0.1, 500)                          # one scale for both maps: each signal relative to its sky average
    ls = np.radians(np.linspace(-180, 180, 400))
    t = np.linspace(0, 2 * np.pi, 300)
    top = H - 0.06                                    # room for the top label's box
    for i, (key, name) in enumerate((('D_NFW', 'Decay'), ('J_NFW', 'Annihilation'))):
        fig.text(0.02, (top - 0.01) / H, name, ha='left', va='top', fontsize=F['text'], bbox=BOX)
        y0 = top - LAB - MAP_H                        # the map's bottom, below its label
        ax = fig.add_axes([X0 / W, y0 / H, MAP_W / W, MAP_H / H], projection='mollweide')
        v = sky[key] / sky[key].mean()
        m = ax.pcolormesh(lon, lat, v[nearest].reshape(LAT.shape), norm=norm, cmap=cmap, shading='flat', rasterized=True)
        # coordinates: latitude labelled at the left edge; longitude (x = -l; 0-360 deg) along the equator in the bottom map only,
        # where no other label sits; a faint graticule every 60 deg in l and 30 deg in b
        ax.set_yticks(np.radians([-60, -30, 30, 60]))         # no 0 deg label: the band marks b = 0 and the label needs a margin
        ax.set_yticklabels([r'$-60^\circ$', r'$-30^\circ$', r'$30^\circ$', r'$60^\circ$'], fontsize=F['tick'])
        ax.set_xticks(np.radians([-120, -60, 60, 120]))       # the graticule's meridians: l = 120, 60, 300, 240 deg
        ax.set_xticklabels([])
        if i == 1:                                    # labelled by hand just below the band (the tick labels sit on its edge)
            for x, lab in ((-120, 120), (-60, 60), (60, 300), (120, 240)):
                ax.text(np.radians(x), np.radians(-10), rf'${lab}^\circ$', color='w', fontsize=F['tick'], ha='center', va='top')
        ax.grid(True, color='w', alpha=0.3, lw=0.3, ls='-')
        for s_ in (1, -1):                            # the band within 8 deg
            ax.plot(ls, np.full_like(ls, np.radians(8 * s_)), color='w', lw=0.9)
        for s_ in (1, -1):                            # the two lobes of the bubble term
            ax.plot(np.radians(-20 * np.cos(t)), np.radians(s_ * 25 + 25 * np.sin(t)), color='w', lw=0.9, ls='--')
        if i == 0:                                    # named once, in the top map
            kw = dict(color='w', fontsize=F['tick'], va='center')
            ax.text(np.radians(-104), np.radians(0), r'Galactic Plane, $|b| < 8^\circ$', ha='center', **kw)
            ax.text(np.radians(23), np.radians(36), 'Fermi bubbles', ha='left', **kw)    # x = -l: right of the northern lobe
        top = y0 - 0.04
    cax = fig.add_axes([0.20, (top - 0.17) / H, 0.60, 0.085 / H])
    cb = fig.colorbar(m, cax=cax, orientation='horizontal', ticks=(0.1, 1, 10, 100), format=matplotlib.ticker.FuncFormatter(lambda x, _: f'{x:g}'))
    cb.ax.tick_params(labelsize=F['tick'], pad=0.6 * plt.rcParams['xtick.major.pad'])   # tick labels 40% closer to the bar
    cb.ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    cb.set_label(r'$\nu$ signal per solid angle, relative to its sky average', fontsize=F['label'], labelpad=1)
    return fig

def make():
    """Draws the figure and saves it in the output folder (see nudmgp.figures.set_output_folder); returns the figure(s)."""
    out = []
    fig = draw_fig2()
    save(fig, 'fig2_sky', pad_top=0.065)
    out.append(fig)
    return out


if __name__ == '__main__':
    make()
