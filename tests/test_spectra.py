"""The neutrino spectra per annihilation or decay: the numbers of Sec. II.C. These tests need HDMSpectra."""
import numpy as np
import pytest

from nudmgp import hdmspectra, spectra
from nudmgp.oscillations import FLAVORS

_trapz = getattr(np, "trapezoid", None) or np.trapz


def test_files_to_fetch_are_pinned():
    assert len(hdmspectra.COMMIT) == 40
    for name in ("data/HDMSpectra.hdf5", "HDMSpectra/HDMSpectra.py", "HDMSpectra/pclid.py"):
        assert len(hdmspectra.FILES[name]) == 64


def test_cache_folder_follows_the_environment(monkeypatch, tmp_path):
    monkeypatch.setenv("NUDMGP_HDMSPECTRA", str(tmp_path))
    assert hdmspectra.cache_folder() == tmp_path
    assert not hdmspectra.is_available()
    monkeypatch.delenv("NUDMGP_HDMSPECTRA")
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path))
    assert hdmspectra.cache_folder() == tmp_path / "nudmgp" / f"HDMSpectra-{hdmspectra.COMMIT[:7]}"


def test_largest_energy():
    assert spectra.largest_energy("annihilation", 1e5) == 1e5
    assert spectra.largest_energy("decay", 1e5) == 5e4


def test_unknown_names_are_refused():
    with pytest.raises(ValueError):
        spectra.at_source("decay", "electrons", 1e5, [1e3])
    with pytest.raises(ValueError):
        spectra.line_at_source("scattering", "nu", 1e5)


def test_neutrinos_left_in_the_line_printed_in_the_paper(hdm):
    """Sec. II.C: 'For annihilation into nu nubar, on average 1.92, 1.71, 1.40, and 1.06 of the two neutrinos stay
    in the line at m = 1 TeV, 10 TeV, 100 TeV, and 1 PeV.'"""
    printed = {1e3: "1.92", 1e4: "1.71", 1e5: "1.40", 1e6: "1.06"}
    for mass, value in printed.items():
        assert f"{spectra.neutrinos_in_line('annihilation', 'nu', mass):.2f}" == value
    # for decay (not printed in the paper; quoted in the documentation)
    decay = {1e3: "1.95", 1e4: "1.79", 1e5: "1.50", 1e6: "1.16"}
    for mass, value in decay.items():
        assert f"{spectra.neutrinos_in_line('decay', 'nu', mass):.2f}" == value


def test_line_depends_on_the_largest_energy_only(hdm):
    # decay of a mass 2m gives the neutrinos the energy that annihilation of a mass m gives them
    for channel in ("nu", "nue"):
        assert spectra.neutrinos_in_line("decay", channel, 2e5) == pytest.approx(
            spectra.neutrinos_in_line("annihilation", channel, 1e5), rel=1e-12)


def test_line_keeps_the_flavor_of_its_channel(hdm):
    for channel, flavor in (("nue", "e"), ("numu", "mu"), ("nutau", "tau")):
        line = spectra.line_at_source("annihilation", channel, 1e5)
        assert line[flavor] > 1.0 and all(line[f] == 0.0 for f in FLAVORS if f != flavor)
    equal = spectra.line_at_source("annihilation", "nu", 1e5)
    assert equal["e"] == pytest.approx(spectra.line_at_source("annihilation", "nue", 1e5)["e"] / 3)
    for channel in ("tau", "b"):
        assert spectra.neutrinos_in_line("annihilation", channel, 1e5) == 0.0


def test_neutrino_channel_is_the_mean_of_the_three_flavors(hdm):
    energy = np.geomspace(1e2, 9e4, 30)
    mean = {f: sum(spectra.at_source("annihilation", c, 1e5, energy)[f] for c in ("nue", "numu", "nutau")) / 3
            for f in FLAVORS}
    both = spectra.at_source("annihilation", "nu", 1e5, energy)
    for f in FLAVORS:
        assert np.allclose(both[f], mean[f], rtol=1e-12)


def test_spectrum_is_zero_above_the_largest_energy(hdm):
    spectrum = spectra.at_source("decay", "b", 1e5, np.array([4e4, 6e4, 1e5]))
    assert all(spectrum[f][0] > 0 and spectrum[f][1] == 0 and spectrum[f][2] == 0 for f in FLAVORS)


def test_energy_in_neutrinos_is_less_than_the_energy_released(hdm):
    """Line plus continuum carry less energy than the two particles of the pair, for every channel."""
    for kind in spectra.KINDS:
        for channel in spectra.CHANNELS:
            mass = 1e5
            q = spectra.largest_energy(kind, mass)
            x = np.unique(np.clip(np.r_[1 - np.geomspace(1e-8, 1.0, 3000), np.geomspace(1e-6, 1, 3000)], 1e-6, 1.0))
            continuum = spectra.at_source(kind, channel, mass, x * q)
            energy = sum(_trapz(continuum[f] * x * q, x * q) for f in FLAVORS)
            energy += q * spectra.neutrinos_in_line(kind, channel, mass)
            share = energy / (2 * q)
            assert 0.05 < share < 1.0, (kind, channel, share)
    # the neutrino channels keep most of the energy in neutrinos
    assert share > 0.05


def test_mixing_conserves_the_number_of_neutrinos(hdm):
    energy = np.geomspace(1e3, 9e4, 20)
    for channel in ("nue", "tau"):
        source, earth = (f("annihilation", channel, 1e5, energy) for f in (spectra.at_source, spectra.at_earth))
        assert np.allclose(sum(source.values()), sum(earth.values()), rtol=1e-12)
        assert sum(spectra.line_at_source("annihilation", channel, 1e5).values()) == pytest.approx(
            sum(spectra.line_at_earth("annihilation", channel, 1e5).values()), rel=1e-12)
