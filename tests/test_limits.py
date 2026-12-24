"""The limits that the package ships, and the reference values of Secs. IV.C and V.

The present limits are not pinned to their values here: they are results of the fits of the paper, which this
package does not run. These tests check that the files are complete and consistent.
"""
import re

import numpy as np
import pytest

from nudmgp import constants as const
from nudmgp import limits
from nudmgp.spectra import CHANNELS, KINDS


def test_masses_are_those_of_the_paper():
    assert len(const.MASSES_GEV) == 25
    assert const.MASSES_GEV[0] == 1e3 and const.MASSES_GEV[-1] == pytest.approx(1e7)
    assert const.MASSES_GEV[23] == pytest.approx(6.81e6, rel=1e-3)
    for kind in KINDS:
        n = 25 if kind == "decay" else 24                  # annihilation stops at 6.81 PeV
        for channel in CHANNELS:
            mass, _ = limits.present(kind, channel)
            assert np.allclose(mass, const.MASSES_GEV[:n], rtol=1e-12)


@pytest.mark.parametrize("halo", limits.HALOS)
@pytest.mark.parametrize("kind", KINDS)
def test_present_limits_are_complete(halo, kind):
    for channel in CHANNELS:
        m90, l90 = limits.present(kind, channel, halo, 90)
        m95, l95 = limits.present(kind, channel, halo, 95)
        assert np.all(np.isfinite(l90)) and np.all(l90 > 0) and np.all(l95 > 0)
        # a limit at 95% C.L. is weaker than at 90% C.L.: a shorter lifetime, or a larger cross section
        assert np.all(l95 < l90) if kind == "decay" else np.all(l95 > l90)


def test_projected_limits_are_complete():
    for telescopes in limits.TELESCOPE_SETS:
        for halo in limits.HALOS:
            for kind in KINDS:
                for channel in CHANNELS:
                    mass, limit = limits.projected(telescopes, kind, channel, halo, 95)
                    assert len(mass) == len(limit) and np.all(limit > 0)
    for telescopes in ("existing", "all8"):
        mass, limit = limits.projected(telescopes, "decay", "nu", "NFW", 90)
        assert np.all(limit > 0)
    with pytest.raises(KeyError):
        limits.projected("icecube", "decay", "nu", "Burkert", 90)


def test_thermal_relic_printed_in_the_paper():
    """Sec. IV.C: 'At its strongest, the limit of all eight on the cross section is twice the cross section expected
    for thermal relics, 2.2 x 10^-26 cm^3 s^-1.'"""
    assert limits.THERMAL_RELIC_CROSS_SECTION == 2.2e-26
    mass, limit = limits.projected("all8", "annihilation", "nu", "NFW", 90)        # the channel of Fig. 1
    assert f"{limit.min() / limits.THERMAL_RELIC_CROSS_SECTION:.1f}" == "2.0"
    assert f"{mass[limit.argmin()] / 1e3:.1f}" == "14.7"                             # TeV


def test_unitarity_bound_printed_in_the_paper():
    """Sec. V: 'For v = 10^-3 [...] the bound is about 1.5 x 10^-19 (1 TeV / m)^2 cm^3 s^-1.'"""
    assert f"{limits.unitarity_bound(1e3):.1e}" == "1.5e-19"
    assert limits.unitarity_bound(1e5) == pytest.approx(limits.unitarity_bound(1e3) / 1e4)
    assert limits.unitarity_bound(1e3, angular_momentum=1) == pytest.approx(3 * limits.unitarity_bound(1e3))


def test_published_limits():
    sources = limits.load_published()["sources"]
    assert len(sources) == 18
    for source in sources:
        assert re.fullmatch(r"\d{4}\.\d{5}", source["arxiv"]), source["arxiv"]
        assert source["messenger"] in ("neutrinos", "gamma rays")
    curves = limits.published()
    assert all(len(c["mass_GeV"]) == len(c["limit"]) and np.all(c["limit"] > 0) for c in curves)
    assert {c["kind"] for c in limits.published("decay")} == {"decay"}
    assert {c["channel"] for c in limits.published(channel="b")} == {"b"}


def test_file_explains_itself():
    doc = limits.load()
    for key in ("how_to_read", "channels", "halos", "telescope_sets", "present", "projected"):
        assert key in doc
    assert set(doc["channels"]) == set(CHANNELS)
