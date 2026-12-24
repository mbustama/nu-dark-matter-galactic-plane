"""Shared pieces of the tests."""
import pytest


@pytest.fixture(scope="session")
def hdm():
    """The table of HDMSpectra. The tests that use it are skipped if it cannot be obtained (no connection)."""
    from nudmgp import hdmspectra
    try:
        return hdmspectra.fetch(quiet=True)
    except OSError as error:
        pytest.skip(f"the table of HDMSpectra could not be obtained: {error}")
