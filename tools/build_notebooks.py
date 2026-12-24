"""Write the example notebooks of notebooks/ and run them, so that they are saved with their outputs.

Usage, from the top of the repository, with the package installed (pip install ".[notebooks]"):

    python tools/build_notebooks.py                 # all three
    python tools/build_notebooks.py 01_halo_and_sky

The notebook of the paper's figures, notebooks/paper_figures.ipynb, is not made here: it is written together with
the figure modules of the package.
"""
import sys
import time
from pathlib import Path

import nbformat as nbf
from nbclient import NotebookClient

FOLDER = Path(__file__).resolve().parents[1] / "notebooks"
SETUP = """import numpy as np
import matplotlib.pyplot as plt

import nudmgp as dm

%matplotlib inline
plt.rcParams.update({"figure.dpi": 110, "font.size": 11, "axes.grid": False, "xtick.direction": "in",
                     "ytick.direction": "in", "xtick.top": True, "ytick.right": True})"""

NOTEBOOKS = {}

# ----------------------------------------------------------------------------------------------------------------------
NOTEBOOKS["01_halo_and_sky"] = [
    ("md", """# 1. The halo of the Milky Way and where its signal is on the sky

Dark matter in the halo of the Milky Way would produce neutrinos when it annihilates or decays. This notebook
computes where on the sky they would come from, with the module `nudmgp.halo`. It follows Secs. II.A and II.D of the
paper.

The flux from a direction is proportional to an integral of the dark-matter density, $\\rho$, along the line of
sight: of $\\rho^2$ for annihilation, called $J$ (Eq. 3 of the paper), and of $\\rho$ for decay, called $D$ (Eq. 4)."""),
    ("code", SETUP),
    ("md", """## The density profiles

The paper uses three profiles. The Navarro-Frenk-White (NFW) profile is the one of its main results; the Burkert and
Einasto profiles show how much the limits depend on this choice (Appendix D). Each is normalized so that the density
at the Sun, 8.277 kpc from the Galactic Center, is 0.4 GeV cm$^{-3}$.

The next cell plots the three. Toward the Galactic Center, the NFW and Einasto profiles keep rising, while the
Burkert profile flattens. Since all three agree at the Sun, the choice matters most for directions close to the
Galactic Center."""),
    ("code", """r = np.geomspace(0.01, 200, 300)                     # distance from the Galactic Center [kpc]
fig, ax = plt.subplots(figsize=(5.2, 3.8))
for profile in dm.halo.PROFILES:
    ax.loglog(r, dm.halo.density(r, profile), label=profile)
ax.axvline(dm.constants.R_SUN_KPC, color="gray", lw=0.8, ls=":")
ax.text(dm.constants.R_SUN_KPC * 1.1, 2e2, "Sun", color="gray")
ax.set_xlabel("Distance from the Galactic Center, $r$ [kpc]")
ax.set_ylabel(r"Dark-matter density, $\\rho$ [GeV cm$^{-3}$]")
ax.legend(frameon=True, edgecolor="k", fancybox=False)
plt.show()

for profile in dm.halo.PROFILES:
    print(f"{profile:8s} rho_s = {dm.halo.scale_density(profile):.3f} GeV cm^-3,"
          f"  density at the Sun = {dm.halo.density(dm.constants.R_SUN_KPC, profile):.3f} GeV cm^-3")"""),
    ("md", """## The integrals along the line of sight

`dm.j_factor` and `dm.d_factor` compute $J$ and $D$ for a direction at an angle $\\psi$ from the Galactic Center. The
line of sight is followed until it is 200 kpc from the Galactic Center.

The next cell plots both against $\\psi$, each divided by its value at $90^\\circ$. Between $0.1^\\circ$ and
$180^\\circ$ from the Galactic Center, $J$ varies by more than four orders of magnitude for the NFW halo, and $D$ by
less than two. So the signal of annihilation is much more concentrated toward the Galactic Center than that of
decay. For the Burkert halo, whose density is constant near the center, both are flat within about $10^\\circ$."""),
    ("code", """psi = np.geomspace(0.1, 180, 200)                     # angle from the Galactic Center [degrees]
fig, axes = plt.subplots(1, 2, figsize=(9.5, 3.8), sharey=True)
for ax, factor, name in ((axes[0], dm.j_factor, "Annihilation, $J$"), (axes[1], dm.d_factor, "Decay, $D$")):
    for profile in dm.halo.PROFILES:
        ax.loglog(psi, factor(psi, profile) / factor(90.0, profile), label=profile)
    ax.text(0.95, 0.93, name, transform=ax.transAxes, ha="right", va="top")
    ax.set_xlabel(r"Angle from the Galactic Center, $\\psi$ [degrees]")
axes[0].set_ylabel(r"Integral relative to its value at $90^\\circ$")
axes[1].legend(frameon=True, edgecolor="k", fancybox=False, loc="lower left")
plt.show()

print("NFW, 10 degrees from the Galactic Center:")
print(f"  J = {dm.j_factor(10.0)[0]:.3e} GeV^2 cm^-5   D = {dm.d_factor(10.0)[0]:.3e} GeV cm^-2")
j_mean, d_mean = dm.sky_mean("NFW")
print("NFW, mean over the sky:")
print(f"  J = {j_mean:.3e} GeV^2 cm^-5   D = {d_mean:.3e} GeV cm^-2")"""),
    ("md", """## The signal on the sky

The next cell draws the two signals on the sky for the NFW halo, each relative to its mean over the sky, in Galactic
coordinates with the Galactic Center in the middle. It also draws the two regions where the Milky Way itself is
known or thought to emit high-energy neutrinos:

- the band $|b| < 8^\\circ$ where IceCube measured the neutrinos of the Galactic plane (solid lines);
- two lobes above and below the Galactic Center, which stand for the Fermi bubbles (dashed).

This is Fig. 2 of the paper, drawn here with default settings. Both signals peak where the band and the lobes meet."""),
    ("code", """lon = np.linspace(-180, 180, 361)                    # Galactic longitude [degrees]
lat = np.linspace(-90, 90, 181)                      # Galactic latitude [degrees]
LON, LAT = np.meshgrid(lon, lat)
psi_map = dm.halo.angle_from_center(LON, LAT)
t = np.linspace(0, 2 * np.pi, 200)

fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.4), sharey=True)
for ax, factor, mean, name in ((axes[0], dm.d_factor, d_mean, "Decay"), (axes[1], dm.j_factor, j_mean, "Annihilation")):
    values = factor(psi_map.ravel(), "NFW").reshape(psi_map.shape) / mean
    mesh = ax.pcolormesh(-lon, lat, values, norm=plt.matplotlib.colors.LogNorm(0.1, 500), cmap="magma", shading="auto")
    for sign in (1, -1):
        ax.axhline(8 * sign, color="w", lw=0.9)
        ax.plot(20 * np.cos(t), sign * 25 + 25 * np.sin(t), color="w", lw=0.9, ls="--")
    ax.set_title(name)
    ax.set_xlabel("Galactic longitude, $l$ [degrees]")
    ax.set_xticks([-120, -60, 0, 60, 120], ["120", "60", "0", "300", "240"])
axes[0].set_ylabel("Galactic latitude, $b$ [degrees]")
fig.colorbar(mesh, ax=axes, label="Signal relative to its sky average", pad=0.02)
plt.show()"""),
    ("md", """## How much of the signal is where the Galactic plane's neutrinos are

`dm.sky_shares` integrates $J$ and $D$ over the band, over its inner segment ($|l| < 40^\\circ$), and over the two
lobes. The first call takes about 10 seconds.

The numbers to take from the next cell are those of Sec. II.D of the paper: the band covers 14% of the sky but holds
41% of the signal of annihilation and 18% of that of decay; the inner segment alone, 3% of the sky, holds 37% and 9%.
A search that uses the directions of the neutrinos must therefore tell the two apart: this is why the forecasts of
the paper fit the neutrinos of the Galactic plane together with dark matter."""),
    ("code", """shares = dm.sky_shares("NFW")
print(f"{'Region':16s}{'Sky':>8s}{'Annihilation':>15s}{'Decay':>9s}")
for region, s in shares.items():
    print(f"{region:16s}{100 * s['sky']:7.1f}%{100 * s['annihilation']:14.1f}%{100 * s['decay']:8.1f}%")"""),
    ("md", """For the lobes, the paper quotes 47% of the signal of annihilation, where the cell above gives 48.5%. The 47% is
the value on the sky map that the analysis uses, which has pixels $0.9^\\circ$ wide: the lobes touch the Galactic
Center, where one pixel holds much of the signal of annihilation. The next cell computes the share on that map, which
the package ships as part of the data of Fig. 2."""),
    ("code", """from nudmgp.figures import data                     # the reader of the figures' data; it needs pandas

sky = data.load("fig2_sky")["sky"]                   # J and D of the NFW halo on 49 152 pixels
lon_pix, lat_pix = dm.halo.healpix_centers(64)
inside = dm.halo.in_lobes(lon_pix, lat_pix)
print(f"Lobes, on the pixels of the analysis: {100 * sky['J_NFW'][inside].sum() / sky['J_NFW'].sum():.0f}% of the "
      f"signal of annihilation, {100 * sky['D_NFW'][inside].sum() / sky['D_NFW'].sum():.0f}% of that of decay")"""),
    ("md", """## Another halo

Any function of the distance from the Galactic Center can be used as a profile. The next cell compares the mean of
$J$ over the sky for the three halos of the paper and for generalized NFW profiles with a shallower and a steeper
inner slope (Eq. D1). Among the five, the mean of $D$ changes by less than 10%, and the mean of $J$ by up to a
factor of 9. This is why the limits on decay depend little on the halo, and those on annihilation more (Appendix D)."""),
    ("code", """print(f"{'Halo':28s}{'mean J [GeV^2 cm^-5]':>22s}{'mean D [GeV cm^-2]':>21s}")
for profile in ("NFW", "Burkert", "Einasto", "gNFW:0.5", "gNFW:1.4"):
    j, d = dm.sky_mean(profile)
    print(f"{profile:28s}{j:22.3e}{d:21.3e}")"""),
]

# ----------------------------------------------------------------------------------------------------------------------
NOTEBOOKS["02_spectra_and_fluxes"] = [
    ("md", """# 2. Neutrino spectra and fluxes

This notebook computes the neutrinos that dark matter would send to Earth: how many each annihilation or decay
produces, with which energies and flavors, and the fluxes from the Milky Way and from the rest of the Universe. It
follows Secs. II.A to II.C of the paper and uses the modules `nudmgp.spectra`, `nudmgp.oscillations`,
`nudmgp.galactic`, and `nudmgp.extragalactic`.

**The spectra come from HDMSpectra** (Bauer, Rodd, and Webber, arXiv:2007.15001), which this package does not ship.
The first cell that needs a spectrum downloads its table (3.4 MB) from the HDMSpectra repository and keeps it in your
cache folder. If you use the spectra, cite that work."""),
    ("code", SETUP + """

import warnings
warnings.simplefilter("ignore", dm.hdmspectra.InterpolationWarning)   # see the documentation of that class"""),
    ("md", """## The line of the neutrino channels

If dark matter of mass $m$ annihilates into a neutrino and an antineutrino, each has energy $E = m$; if it decays
into them, each has $E = m/2$. The spectrum would be a line. Electroweak corrections change this: the neutrinos
radiate $W$ and $Z$ bosons, which leaves fewer than two neutrinos in the line and adds neutrinos of lower energy.

The next cell plots how many of the two neutrinos stay in the line, against the mass. At 1 TeV almost all do; at
1 PeV, about half. For annihilation into $\\nu\\bar\\nu$ the cell prints 1.92, 1.71, 1.40, and 1.06 at 1 TeV,
10 TeV, 100 TeV, and 1 PeV, the numbers of Sec. II.C."""),
    ("code", """masses = np.array(dm.constants.MASSES_GEV)           # the 25 masses of the paper [GeV]
fig, ax = plt.subplots(figsize=(5.2, 3.8))
for kind in ("annihilation", "decay"):
    ax.semilogx(masses / 1e3, [dm.neutrinos_in_line(kind, "nu", m) for m in masses], label=kind.capitalize())
ax.set_xlabel("Dark-matter mass, $m$ [TeV]")
ax.set_ylabel("Neutrinos left in the line, of 2")
ax.set_ylim(0, 2.05)
ax.legend(frameon=True, edgecolor="k", fancybox=False)
plt.show()

for m in (1e3, 1e4, 1e5, 1e6):
    print(f"m = {m / 1e3:6.0f} TeV: {dm.neutrinos_in_line('annihilation', 'nu', m):.2f} neutrinos in the line "
          "(annihilation into nu nubar)")"""),
    ("md", """## The spectra below the line

The next cell plots the rest of the spectrum for three channels, for annihilation of dark matter of 100 TeV: into
$\\nu\\bar\\nu$ (the three flavors in equal parts), into $\\tau^+\\tau^-$, and into $b\\bar{b}$. It shows
$E^2\\,dN/dE$, summed over flavors, so that the height of a curve tells how much energy the neutrinos carry at
that energy.

The neutrino channel has, besides its line (not drawn), a continuum that rises toward the line. The decays of tau
leptons give neutrinos with a broad spectrum; the hadronization of $b$ quarks gives many neutrinos of low energy.
Within a few percent of the largest energy, the neutrino and tau channels have a narrow peak, which also comes from
the electroweak corrections."""),
    ("code", """mass = 1e5                                          # GeV
energy = np.geomspace(1e2, mass, 400)
fig, ax = plt.subplots(figsize=(5.2, 3.8))
for channel, label in (("nu", r"$\\nu\\bar\\nu$ (continuum)"), ("tau", r"$\\tau^+\\tau^-$"), ("b", r"$b\\bar{b}$")):
    spectrum = dm.spectra.at_source("annihilation", channel, mass, energy)
    ax.loglog(energy / 1e3, energy ** 2 * sum(spectrum.values()) / mass, label=label)
ax.set_xlabel("Neutrino energy, $E$ [TeV]")
ax.set_ylabel("$E^2\\\\,dN/dE$, in units of $m$")
ax.set_ylim(1e-4, 100)
ax.legend(title="Annihilation, $m = 100$ TeV", frameon=True, edgecolor="k", fancybox=False, loc="upper left",
          fontsize=9)
plt.show()"""),
    ("md", """## Flavors at Earth

Neutrinos change flavor on their way. Over the distances involved, the oscillations average out, and a neutrino
produced with flavor $\\beta$ arrives with flavor $\\alpha$ with probability
$P_{\\beta\\alpha} = \\sum_i |U_{\\beta i}|^2 |U_{\\alpha i}|^2$, where $U$ is the lepton mixing matrix.

The next cell prints these probabilities for the mixing parameters of the paper (NuFIT 6.1). The diagonal gives the
numbers of Sec. II.C: a $\\nu_e$, $\\nu_\\mu$, or $\\nu_\\tau$ arrives with its own flavor with probability 0.55,
0.41, or 0.39. Whatever the flavor produced, all three reach Earth in comparable numbers."""),
    ("code", """P = dm.flavor_transition_probability()
print("Produced as      arrives as:  nu_e   nu_mu  nu_tau")
for name, row in zip(("nu_e", "nu_mu", "nu_tau"), P):
    print(f"{name:27s}" + "".join(f"{p:7.2f}" for p in row))

print("\\nFrom pion decay, (1/3, 2/3, 0) at the source:",
      np.round(dm.oscillations.flavor_composition_at_earth([1 / 3, 2 / 3, 0]), 3))"""),
    ("md", """## The flux from the Milky Way

Equations (1) and (2) of the paper give the flux from the halo: the spectrum at Earth times $J$ or $D$ and a factor
that holds the mass and the cross section or the lifetime. `dm.galactic.flux` computes it for a direction, or
averaged over the sky if no direction is given.

The next cell plots the flux of $\\nu_\\mu + \\bar\\nu_\\mu$ from decay into $b\\bar{b}$, for a mass of 100 TeV and
a lifetime of $10^{28}$ s, from two directions and averaged over the sky. The spectrum has the same shape
everywhere; only its height changes with the direction, through $D$."""),
    ("code", """mass, lifetime = 1e5, 1e28                          # GeV, s
energy = np.geomspace(1e2, mass / 2, 200)
fig, ax = plt.subplots(figsize=(5.2, 3.8))
for psi, label in ((2.0, r"$2^\\circ$ from the Galactic Center"), (30.0, r"$30^\\circ$"), (None, "Sky average")):
    flux = dm.galactic.flux("decay", "b", mass, energy, psi=psi, lifetime=lifetime)["mu"]
    ax.loglog(energy / 1e3, energy ** 2 * flux, label=label)
ax.set_xlabel("Neutrino energy, $E$ [TeV]")
ax.set_ylabel(r"$E^2\\,\\Phi_{\\nu_\\mu + \\bar\\nu_\\mu}$ [GeV cm$^{-2}$ s$^{-1}$ sr$^{-1}$]")
ax.legend(title=r"Decay into $b\\bar{b}$", frameon=True, edgecolor="k", fancybox=False)
plt.show()"""),
    ("md", """## The flux from the rest of the Universe

Dark matter outside the Milky Way adds a flux that is the same from every direction. Its neutrinos arrive with less
energy than they were emitted with, because the Universe expands (Eqs. 5 and 6 of the paper).

The next cell compares it with the Galactic flux, averaged over the sky, for decay into $\\nu\\bar\\nu$ of dark
matter of 100 TeV. The Galactic flux has the line at $E = m/2 = 50$ TeV, marked by the dotted line, and a continuum
below it. From the rest of the Universe, the line arrives spread over all energies below 50 TeV: each energy comes
from the redshift that brings the line down to it. This is why, between about 5 and 45 TeV, its curve lies above
the Galactic continuum. The flux from the rest of the Universe is not a small correction: counting the line, for decay it is
about two thirds of the Galactic one."""),
    ("code", """mass = 1e5                                          # GeV; the reference lifetime of the package, 1e27 s
q = dm.spectra.largest_energy("decay", mass)
energy = np.geomspace(1e3, q * 0.999, 300)
galaxy = dm.galactic.flux("decay", "nu", mass, energy)["mu"]
universe = dm.extragalactic.flux("decay", "nu", mass, energy)["mu"]

fig, ax = plt.subplots(figsize=(5.2, 3.8))
ax.loglog(energy / 1e3, energy ** 2 * galaxy, label="Galaxy, sky average (continuum)")
ax.loglog(energy / 1e3, energy ** 2 * universe, label="Rest of the Universe")
ax.axvline(q / 1e3, color="C0", lw=1, ls=":")
ax.text(q / 1e3 * 0.93, 0.05, "Line of the\\nGalactic flux", color="C0", ha="right", va="bottom",
        transform=ax.get_xaxis_transform())
ax.set_xlim(1, 80)
ax.set_xlabel("Neutrino energy, $E$ [TeV]")
ax.set_ylabel(r"$E^2\\,\\Phi_{\\nu_\\mu + \\bar\\nu_\\mu}$ [GeV cm$^{-2}$ s$^{-1}$ sr$^{-1}$]")
ax.legend(title=r"Decay into $\\nu\\bar\\nu$, $m = 100$ TeV", frameon=True, edgecolor="k", fancybox=False,
          loc="upper left", fontsize=9)
plt.show()

# number of neutrinos above 1 TeV, all flavors: rest of the Universe over the Galaxy
edges = np.arange(3.0, 7.0001, 0.05)                # bins of log10(E / GeV)
gal = dm.galactic.bin_integrals("decay", "nu", mass, edges, n_sub=48)
eg = dm.extragalactic.bin_integrals("decay", "nu", mass, edges)
ratio = sum(v.sum() for v in eg.values()) / sum(v.sum() for v in gal.values())
print(f"Rest of the Universe / Galaxy, neutrinos above 1 TeV, decay into nu nubar at 100 TeV: {ratio:.2f}")"""),
    ("md", """The ratio printed above is one of the values behind the sentence of Sec. II.B: "this flux is 0.54--0.71
times the Galactic flux", for masses of 10 TeV to 10 PeV.

## Annihilation in the rest of the Universe, and how clumpy dark matter is

For annihilation, the flux from the rest of the Universe grows with how clumpy dark matter is, because the rate of
annihilation grows with the square of the density. The function $g(z)$ of Eq. (6) contains this. The package ships
three models of it, read from Fig. 1 of the Fermi-LAT Collaboration, arXiv:1501.05464.

The next cell plots the three. They differ by more than a factor of ten. The paper uses the lowest, which it calls
the cautious model, for its main results; with it, the flux from the rest of the Universe is 0.16 to 0.22 times
the Galactic one."""),
    ("code", """z = np.linspace(0, 6, 200)
fig, ax = plt.subplots(figsize=(5.2, 3.8))
for model, label in (("max", "Highest"), ("hm", "Benchmark"), ("min", "Cautious (main results)")):
    ax.semilogy(z, dm.extragalactic.clumping(model)(z), label=label)
ax.set_xlabel("Redshift, $z$")
ax.set_ylabel(r"$g(z) = (1+z)^3\\,\\zeta(z)/E_z(z)$")
ax.legend(frameon=True, edgecolor="k", fancybox=False)
plt.show()

for model in ("min", "hm", "max"):
    print(f"g(0), model '{model}': {float(dm.extragalactic.clumping(model)(0.0)):.2e}")"""),
]

# ----------------------------------------------------------------------------------------------------------------------
NOTEBOOKS["03_limits_and_statistics"] = [
    ("md", """# 3. The limits of the paper and the statistics behind them

This notebook reads the limits of the paper with `nudmgp.limits`, compares them with the published ones, and computes
the thresholds of the statistical test with `nudmgp.statistics`. It follows Secs. III to V of the paper.

The limits themselves come from fits to IceCube's events and from forecasts for future telescopes, which this
package does not run; the package ships their results."""),
    ("code", SETUP),
    ("md", """## Present and projected limits

For decay, a limit is the lowest lifetime allowed; for annihilation, the highest cross section allowed.

The next cell plots, for decay and annihilation into $\\nu\\bar\\nu$: the present limits of the paper, from
IceCube's public showers and tracks; the projected limits of all eight telescopes of its forecasts; and the limits
published from the data of neutrino telescopes (gray). The limits of the paper are for the NFW halo, at 90% C.L.;
the published ones are drawn as their authors give them, each for its own halo and confidence level, which the file
names. In both panels the excluded side is shaded for the present limits. This is the content of Fig. 1 of the
paper, drawn with default settings."""),
    ("code", """fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.0))
for ax, kind in zip(axes, ("decay", "annihilation")):
    for curve in dm.limits.published(kind, "nu"):
        if curve["messenger"] == "neutrinos":
            ax.loglog(curve["mass_GeV"] / 1e3, curve["limit"], color="0.6", lw=1)
    mass, present = dm.limits.present(kind, "nu")                       # 90% C.L.
    ax.loglog(mass / 1e3, present, color="C3", lw=2, label="Present limits (this paper)")
    edge = 1e24 if kind == "decay" else 1e-19          # the excluded side: shorter lifetimes, larger cross sections
    ax.fill_between(mass / 1e3, present, edge, color="C3", alpha=0.15)
    mass, future = dm.limits.projected("all8", kind, "nu", confidence_level=90)
    ax.loglog(mass / 1e3, future, color="C0", lw=2, ls="--", label="Projected, all eight telescopes")
    ax.plot([], [], color="0.6", lw=1, label="Published, neutrino telescopes")
    ax.set_xlim(1, 1e4)
    ax.set_xlabel("Dark-matter mass, $m$ [TeV]")
axes[0].set_ylabel(r"Lifetime, $\\tau$ [s]")
axes[0].set_ylim(1e24, 1e31)
axes[0].set_title(r"Decay into $\\nu\\bar\\nu$")
axes[1].set_ylabel(r"Cross section, $\\langle\\sigma v\\rangle$ [cm$^3$ s$^{-1}$]")
axes[1].set_ylim(1e-26, 1e-19)
axes[1].set_title(r"Annihilation into $\\nu\\bar\\nu$")
axes[0].legend(frameon=True, edgecolor="k", fancybox=False, loc="lower center", fontsize=9)
fig.subplots_adjust(wspace=0.28)
plt.show()"""),
    ("md", """## The other channels and halos

`dm.limits.present` and `dm.limits.projected` take the channel, the halo, and the confidence level. The next cell
lists what the file holds and prints the published works that the paper compares with, each with its arXiv number."""),
    ("code", """doc = dm.limits.load()
print("Channels:", ", ".join(doc["channels"]))
print("Halos:", ", ".join(doc["halos"]))
print("Sets of telescopes:", ", ".join(doc["telescope_sets"]))

print("\\nPublished limits:")
for source in dm.limits.load_published()["sources"]:
    print(f"  {source['source']:42s} arXiv:{source['arxiv']}  {source['messenger']:10s} {source['confidence_level']}")"""),
    ("md", """## Where a limit is set

The fits of the paper compare the events observed with those expected, through the $\\chi^2$ of Eq. (9). The limit
on the strength of the signal is where the $\\chi^2$ has risen above its minimum by a fixed amount (Eq. 10). The next
cell computes that amount for one-sided limits: 1.64 at 90% C.L. and 2.71 at 95% C.L.

It also shows the first sum of Eq. (9) at work, on a toy example: 200 bins with 100 events expected in each, and
observed numbers drawn at random around them. The sum is then close to the number of bins, within about 20."""),
    ("code", """from nudmgp import statistics

print(f"One-sided limit at 90% C.L.: Delta chi^2 = {statistics.one_sided_threshold(0.90):.2f}")
print(f"One-sided limit at 95% C.L.: Delta chi^2 = {statistics.one_sided_threshold(0.95):.2f}")

rng = np.random.default_rng(1)
expected = np.full(200, 100.0)
observed = rng.poisson(expected)
print(f"\\nToy example: chi^2 = {statistics.poisson_chi2(observed, expected):.1f} for {len(expected)} bins")"""),
    ("md", """## Discovery when the mass is not known

A search for dark matter tries many masses. The chance that the data fluctuate into a fake signal at any of them is
larger than at one fixed mass. The paper accounts for this with a global significance (Sec. III.A): the probability
that, without dark matter, $\\Delta\\chi^2(0)$ exceeds a value $c$ somewhere in the range of masses is about
$p_{\\rm local} + [L/(2\\pi\\ell)]\\,e^{-c/2}$, where $L$ is the range in decades and $\\ell$ is the distance in
mass over which the significances stay correlated.

The next cell plots this probability against $c$ for the forecasts of all eight telescopes for decay, next to the
probability at a fixed mass. The horizontal lines mark $3\\sigma$ and $5\\sigma$. Where the global curve crosses
them is the threshold for a discovery: 17.8 and 34.7 for this case, against 9 and 25 at a fixed mass."""),
    ("code", """from scipy import stats

ell = statistics.CORRELATION_LENGTHS[("all8", "decay")]               # decades
L = dm.constants.MASS_RANGE_DECADES["decay"]                           # decades
c = np.linspace(8, 40, 200)
fig, ax = plt.subplots(figsize=(5.2, 3.8))
ax.semilogy(c, [statistics.global_p_value(x, L, ell) for x in c], label="Any mass in the range (global)")
ax.semilogy(c, stats.norm.sf(np.sqrt(c)), label="One fixed mass (local)")
for n_sigma in (3, 5):
    ax.axhline(stats.norm.sf(n_sigma), color="gray", lw=0.8, ls=":")
    ax.text(39.5, stats.norm.sf(n_sigma) * 1.6, rf"${n_sigma}\\sigma$", color="gray", ha="right")
ax.set_xlabel(r"$\\Delta\\chi^2(0)$")
ax.set_ylabel("Probability without dark matter")
ax.set_ylim(1e-9, 0.1)
ax.legend(frameon=True, edgecolor="k", fancybox=False, loc="lower left", fontsize=9)
plt.show()

print(f"{'Telescopes':12s}{'Process':14s}{'ell [decades]':>14s}{'3 sigma':>9s}{'5 sigma':>9s}")
three, five = statistics.paper_global_thresholds(3), statistics.paper_global_thresholds(5)
for key, value in statistics.CORRELATION_LENGTHS.items():
    print(f"{key[0]:12s}{key[1]:14s}{value:14.3f}{three[key]:9.1f}{five[key]:9.1f}")"""),
    ("md", """The table above gives the ranges that the paper quotes: a discovery at a global $3\\sigma$ or $5\\sigma$ needs
$\\Delta\\chi^2(0) > 17.1$--17.8 or 34.0--34.7.

## Two reference values for annihilation

The paper compares its limits on the annihilation cross section with two values (Secs. IV.C and V): the cross
section that gives a thermal relic the observed abundance of dark matter, $2.2 \\times 10^{-26}$ cm$^3$ s$^{-1}$,
and the largest cross section that unitarity allows, which falls with the mass as $1/m^2$.

The next cell plots both with the projected limits of all eight telescopes for annihilation into
$\\nu\\bar\\nu$. At their strongest, near 15 TeV, the projected limits are twice the cross section of a thermal
relic. Below about 0.5 PeV they lie below the bound from unitarity, so there they test cross sections that the
bound allows. Above it they lie above the bound."""),
    ("code", """mass, future = dm.limits.projected("all8", "annihilation", "nu", confidence_level=90)
fig, ax = plt.subplots(figsize=(5.2, 3.8))
ax.loglog(mass / 1e3, future, color="C0", lw=2, ls="--", label="Projected, all eight telescopes")
ax.loglog(mass / 1e3, dm.limits.unitarity_bound(mass), color="k", lw=1, label="Unitarity bound")
ax.axhline(dm.limits.THERMAL_RELIC_CROSS_SECTION, color="gray", lw=1, ls=":", label="Thermal relic")
ax.set_xlabel("Dark-matter mass, $m$ [TeV]")
ax.set_ylabel(r"Cross section, $\\langle\\sigma v\\rangle$ [cm$^3$ s$^{-1}$]")
ax.legend(frameon=True, edgecolor="k", fancybox=False, fontsize=9)
plt.show()

i = future.argmin()
print(f"Strongest projected limit: {future[i]:.1e} cm^3 s^-1 at {mass[i] / 1e3:.1f} TeV, "
      f"{future[i] / dm.limits.THERMAL_RELIC_CROSS_SECTION:.1f} times the thermal-relic cross section")
print(f"Unitarity bound at 1 TeV: {dm.limits.unitarity_bound(1e3):.1e} cm^3 s^-1")"""),
]


def build(name):
    cells = [nbf.v4.new_markdown_cell(text) if kind == "md" else nbf.v4.new_code_cell(text)
             for kind, text in NOTEBOOKS[name]]
    nb = nbf.v4.new_notebook(cells=cells)
    nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
    path = FOLDER / f"{name}.ipynb"
    t0 = time.time()
    NotebookClient(nb, timeout=900, kernel_name="python3", record_timing=False,
                   resources={"metadata": {"path": str(FOLDER)}}).execute()
    nbf.write(nb, path)
    print(f"{path.name}: written and run in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    for name in sys.argv[1:] or NOTEBOOKS:
        build(name)
