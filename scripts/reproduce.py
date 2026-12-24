"""Reproduce the numbers and the figures of the paper with the package.

Run from the top of the repository, after ``pip install ".[plot]"``:

    python scripts/reproduce.py numbers            # the numbers of the text that the package computes   (half a minute)
    python scripts/reproduce.py figures            # every figure of the paper, into figures/             (1 minute)
    python scripts/reproduce.py figures fig2_sky   # only these figures
    python scripts/reproduce.py all

Everything runs on one core. ``numbers`` writes results/numbers.txt, which lists each number next to the value
printed in the paper. ``figures`` draws the figures from the data that the package ships; they need a LaTeX
installation. The files in results/ and figures/ are those behind the paper, so running a step again leaves them
unchanged (the PDF files differ only in their creation date).
"""
import os
import sys
import time
import warnings

import numpy as np

import nudmgp as dm
from nudmgp import constants as const
from nudmgp import extragalactic, galactic, halo, limits, oscillations, spectra, statistics

# HDMSpectra sets small negative values of its interpolation to zero near the top of the spectrum, and the package
# warns of it; the warning is expected here (see nudmgp.hdmspectra.InterpolationWarning).
warnings.simplefilter("ignore", dm.hdmspectra.InterpolationWarning)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS, FIGURES = os.path.join(ROOT, "results"), os.path.join(ROOT, "figures")


def numbers():
    rows = []

    def add(section, what, computed, printed):
        rows.append((section, what, computed, printed))

    # Sec. II.A: the halo
    add("II.A", "rho_s of the NFW halo [GeV cm^-3]", f"{halo.scale_density('NFW'):.3f}", "(not printed)")
    j_mean, d_mean = halo.sky_mean("NFW")
    add("II.A", "sky mean of J, NFW [GeV^2 cm^-5]", f"{j_mean:.3e}", "(not printed)")
    add("II.A", "sky mean of D, NFW [GeV cm^-2]", f"{d_mean:.3e}", "(not printed)")

    # Sec. II.B: the rest of the Universe
    for model, printed in (("min", "8.3e4"), ("hm", "4.4e5"), ("max", "1.1e6")):
        add("II.B, App. D", f"g(0), clumping model '{model}'", f"{float(extragalactic.clumping(model)(0.0)):.2e}", printed)
    add("II.B", "H_0 times the age of the Universe", f"{extragalactic.age_of_universe():.3f}", "(not printed)")
    edges = np.arange(3.0, 7.0001, 0.05)
    for kind, last, printed in (("decay", 25, "0.54-0.71"), ("annihilation", 24, "0.16-0.22")):
        ratios = []
        for mass in const.MASSES_GEV[6:last]:
            gal = galactic.bin_integrals(kind, "nu", mass, edges, n_sub=48)
            eg = extragalactic.bin_integrals(kind, "nu", mass, edges)
            ratios.append(sum(v.sum() for v in eg.values()) / sum(v.sum() for v in gal.values()))
        add("II.B", f"rest of the Universe / Galaxy (sky mean), {kind} into nu nubar, above 1 TeV, 10 TeV to "
            f"{const.MASSES_GEV[last - 1] / 1e6:.3g} PeV", f"{min(ratios):.2f}-{max(ratios):.2f}", printed)

    # Sec. II.C: spectra and mixing
    line = [spectra.neutrinos_in_line("annihilation", "nu", m) for m in (1e3, 1e4, 1e5, 1e6)]
    add("II.C", "neutrinos left in the line, annihilation into nu nubar, 1 TeV, 10 TeV, 100 TeV, 1 PeV",
        ", ".join(f"{x:.2f}" for x in line), "1.92, 1.71, 1.40, 1.06")
    P = oscillations.flavor_transition_probability()
    add("II.C", "P_ee, P_mumu, P_tautau", ", ".join(f"{P[i, i]:.2f}" for i in range(3)), "0.55, 0.41, 0.39")
    add("V", "P_mu->e, P_tau->e", f"{P[1, 0]:.2f}, {P[2, 0]:.2f}", "0.22, 0.24")
    pion = oscillations.flavor_composition_at_earth([1 / 3, 2 / 3, 0])
    add("App. B", "flavor composition at Earth from pion decay", ", ".join(f"{x:.3f}" for x in pion),
        "0.326, 0.343, 0.330")

    # Sec. II.D: where the signal is on the sky
    shares = halo.sky_shares("NFW")
    printed = {"band": "14, 41, 18", "inner segment": "3, 37, 9", "lobes": "7, 47, 17"}
    for region, s in shares.items():
        add("II.D", f"{region}: % of the sky, of the signal of annihilation, of decay",
            f"{100 * s['sky']:.1f}, {100 * s['annihilation']:.1f}, {100 * s['decay']:.1f}", printed[region])
    try:
        from nudmgp.figures import data
        sky = data.load("fig2_sky")["sky"]
        inside = halo.in_lobes(*halo.healpix_centers(64))
        add("II.D", "lobes, on the 0.9-degree pixels of the analysis: % of the signal of annihilation",
            f"{100 * sky['J_NFW'][inside].sum() / sky['J_NFW'].sum():.1f}", "47")
    except ImportError:
        pass                                               # pandas is not installed: this line is left out

    # Sec. III.A: statistics
    add("III.A", "Delta chi^2 of one-sided limits at 90% and 95% C.L.",
        f"{statistics.one_sided_threshold(0.90):.2f}, {statistics.one_sided_threshold(0.95):.2f}", "1.64, 2.71")
    add("III.A", "C.L. of Delta chi^2 = 2.30 and 6.18, two parameters [%]",
        f"{100 * statistics.two_parameter_confidence_level(2.30):.1f}, "
        f"{100 * statistics.two_parameter_confidence_level(6.18):.1f}", "68, 95")
    for n_sigma, printed in ((3, "17.1-17.8"), (5, "34.0-34.7")):
        t = statistics.paper_global_thresholds(n_sigma).values()
        add("III.A", f"Delta chi^2(0) needed at a global {n_sigma} sigma", f"{min(t):.1f}-{max(t):.1f}", printed)

    # Secs. IV.C and V: reference values
    strongest = limits.projected("all8", "annihilation", "nu", "NFW", 90)[1].min()
    add("IV.C", "strongest projected limit of all eight, into nu nubar / thermal-relic cross section",
        f"{strongest / limits.THERMAL_RELIC_CROSS_SECTION:.1f}", "twice")
    add("V", "unitarity bound at 1 TeV, v = 1e-3 [cm^3 s^-1]", f"{limits.unitarity_bound(1e3):.1e}", "1.5e-19")

    width = max(len(r[1]) for r in rows)
    text = [f"Numbers of the paper computed by nudmgp {dm.__version__}", "",
            f"{'Section':14s}{'Quantity':{width + 2}s}{'Computed':26s}Printed in the paper", ""]
    text += [f"{s:14s}{w:{width + 2}s}{c:26s}{p}" for s, w, c, p in rows]
    text = "\n".join(text) + "\n"
    os.makedirs(RESULTS, exist_ok=True)
    with open(os.path.join(RESULTS, "numbers.txt"), "w") as f:
        f.write(text)
    print(text)


def figures(names=()):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from nudmgp import figures as figs
    figs.set_output_folder(FIGURES)
    for name in names or figs.MODULES:
        t0 = time.time()
        figs.make(name)
        plt.close("all")
        print(f"{name}: drawn in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else "all"
    if command not in ("numbers", "figures", "all"):
        sys.exit(__doc__)
    if command in ("numbers", "all"):
        numbers()
    if command in ("figures", "all"):
        figures(sys.argv[2:] if command == "figures" else ())
