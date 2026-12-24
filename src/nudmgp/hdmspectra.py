"""Access to HDMSpectra, which provides the neutrino spectra of heavy dark matter.

The spectra per annihilation or decay are those of HDMSpectra :cite:`Bauer:2020jay`. This package ships none of
its files. The first time a spectrum is needed, :func:`fetch` downloads four files from the HDMSpectra repository,
https://github.com/nickrodd/HDMSpectra, at a fixed commit: its table of spectra (3.4 MB), the two Python files that
read it, and its licence. It checks each file against a stored SHA-256 checksum and keeps them in a folder of the
user's cache, so the download happens once.

To work without a connection, set the environment variable ``NUDMGP_HDMSPECTRA`` to a folder that already holds
the files, laid out as in the HDMSpectra repository (``HDMSpectra/HDMSpectra.py``, ``HDMSpectra/pclid.py`` and
``data/HDMSpectra.hdf5``); a clone of that repository works.

HDMSpectra is distributed under the MIT licence. If you use these spectra in published work, cite
:cite:`Bauer:2020jay`, as its authors ask.
"""
import contextlib
import hashlib
import importlib.util
import io
import os
import sys
import urllib.request
import warnings
from pathlib import Path

REPOSITORY = "https://github.com/nickrodd/HDMSpectra"
"""The HDMSpectra repository."""

COMMIT = "e12873639a4ce9e96624291376858a665773f308"
"""The commit of the HDMSpectra repository that the files are taken from (28 August 2024)."""

FILES = {
    "data/HDMSpectra.hdf5": "eadd6db3ab353bfee92bc4d6d83d5efafac3474dd58ad6e97ba1a6dd6db21c82",
    "HDMSpectra/HDMSpectra.py": "8fd5ca1cb73c1994177676d450786a10754a6d68716eebfbf9977810c54cb69f",
    "HDMSpectra/pclid.py": "8b742259742778de21a286465a922a24dd973972755851cb3b40406872f164d9",
    "LICENSE.rst": None,
}
"""The files that are fetched, each with its SHA-256 checksum. The results of the paper were computed with files
that have these checksums. The licence is fetched so that it stays next to the files; it is not checked."""

_NOTICE = ("nudmgp: fetched the HDMSpectra table and reader from {repo} (MIT licence) into {folder}.\n"
           "If you use these spectra in published work, please cite Bauer, Rodd, and Webber, arXiv:2007.15001.")

_reader = None


def cache_folder():
    """The folder where the files of HDMSpectra are kept.

    It is the folder named by the environment variable ``NUDMGP_HDMSPECTRA`` if that is set. Otherwise it is
    ``nudmgp/HDMSpectra-<commit>`` inside the user's cache folder (``$XDG_CACHE_HOME`` or ``~/.cache``; on Windows,
    ``%LOCALAPPDATA%``).

    Returns
    -------
    pathlib.Path
    """
    given = os.environ.get("NUDMGP_HDMSPECTRA")
    if given:
        return Path(given).expanduser()
    base = os.environ.get("XDG_CACHE_HOME") or os.environ.get("LOCALAPPDATA") or str(Path.home() / ".cache")
    return Path(base) / "nudmgp" / f"HDMSpectra-{COMMIT[:7]}"


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def is_available():
    """Whether the files of HDMSpectra are already on disk, so that no download is needed.

    Returns
    -------
    bool
    """
    folder = cache_folder()
    return all((folder / name).exists() for name, checksum in FILES.items() if checksum is not None)


def fetch(quiet=False):
    """Make sure that the files of HDMSpectra are on disk, downloading those that are missing.

    Each file is downloaded from the fixed commit :data:`COMMIT` of the HDMSpectra repository and compared with
    its checksum in :data:`FILES`. A file that does not match is not kept.

    Parameters
    ----------
    quiet : bool, optional
        If True, do not print the notice that names the source and the work to cite.

    Returns
    -------
    pathlib.Path
        The folder that holds the files.

    Raises
    ------
    OSError
        If a file cannot be downloaded, or if a file does not have the expected checksum. The message says how to
        provide the files by hand.
    """
    folder = cache_folder()
    fetched = False
    for name, checksum in FILES.items():
        path = folder / name
        if not path.exists():
            if os.environ.get("NUDMGP_HDMSPECTRA") and checksum is None:
                continue                                    # a folder given by the user need not hold the licence
            url = f"https://raw.githubusercontent.com/nickrodd/HDMSpectra/{COMMIT}/{name}"
            path.parent.mkdir(parents=True, exist_ok=True)
            partial = path.with_name(path.name + ".part")
            try:
                with urllib.request.urlopen(url, timeout=60) as response, open(partial, "wb") as out:
                    out.write(response.read())
            except Exception as error:
                partial.unlink(missing_ok=True)
                raise OSError(
                    f"could not download {url} ({error}). Download the HDMSpectra repository, {REPOSITORY}, by "
                    f"hand and set the environment variable NUDMGP_HDMSPECTRA to its folder.") from error
            if checksum is not None and _sha256(partial) != checksum:
                partial.unlink()
                raise OSError(f"{url} does not have the expected SHA-256 checksum, {checksum}; it was not kept.")
            partial.replace(path)
            fetched = True
        elif checksum is not None and _sha256(path) != checksum and not os.environ.get("NUDMGP_HDMSPECTRA"):
            raise OSError(f"{path} does not have the expected SHA-256 checksum, {checksum}. Delete it, so that it "
                          f"is downloaded again.")
    if not (folder / "HDMSpectra" / "__init__.py").exists():
        (folder / "HDMSpectra" / "__init__.py").write_text("")   # empty in the repository too
    if fetched and not quiet:
        print(_NOTICE.format(repo=REPOSITORY, folder=folder), file=sys.stderr)
    return folder


def table():
    """Path of the table of spectra of HDMSpectra, ``HDMSpectra.hdf5``, fetching it first if needed.

    Returns
    -------
    pathlib.Path
    """
    return fetch() / "data" / "HDMSpectra.hdf5"


def reader():
    """The module of HDMSpectra that reads the table, fetching it first if needed.

    The module is loaded from the folder of :func:`cache_folder` under a private name, so that it is the same
    code whether or not another copy of HDMSpectra is installed.

    Returns
    -------
    module
        The module ``HDMSpectra.HDMSpectra`` of the HDMSpectra repository. Its function ``spec`` returns the
        spectrum :math:`dN/dx`.
    """
    global _reader
    if _reader is None:
        package_folder = fetch() / "HDMSpectra"
        name = "_nudmgp_hdmspectra"
        spec = importlib.util.spec_from_file_location(name, package_folder / "__init__.py",
                                                      submodule_search_locations=[str(package_folder)])
        package = importlib.util.module_from_spec(spec)
        sys.modules[name] = package
        spec.loader.exec_module(package)
        _reader = importlib.import_module(name + ".HDMSpectra")
    return _reader


def spec(final_state, initial_state, x, mass, annihilation):
    """Spectrum :math:`dN/dx` of one stable particle per annihilation or decay, from HDMSpectra.

    This calls ``HDMSpectra.spec`` with its cubic interpolation and with the coefficient of the line appended.

    Parameters
    ----------
    final_state : str
        The stable particle, in the names of HDMSpectra: ``"nue"``, ``"anue"``, ``"numu"``, ``"anumu"``,
        ``"nutau"`` or ``"anutau"`` for the neutrinos.
    initial_state : str
        The particle :math:`X` of the pair :math:`X\\bar{X}` that dark matter annihilates or decays into, in the
        names of HDMSpectra: ``"nue"``, ``"numu"``, ``"nutau"``, ``"tau"``, ``"b"``, and others.
    x : ndarray
        Energy of the stable particle as a fraction of the largest energy: :math:`x = E/m` for annihilation and
        :math:`x = 2E/m` for decay. Between :math:`10^{-6}` and 1.
    mass : float
        The dark-matter mass, in GeV. HDMSpectra covers largest energies, :math:`m` for annihilation or
        :math:`m/2` for decay, between 500 GeV and :math:`10^{19}` GeV.
    annihilation : bool
        True for annihilation, False for decay.

    Returns
    -------
    ndarray
        :math:`dN/dx` at each ``x``, followed by one more entry: the coefficient of :math:`\\delta(1 - x)`, the
        number of particles left in the line. It is zero unless the stable particle is the one produced.
    """
    printed = io.StringIO()
    with contextlib.redirect_stdout(printed):
        out = reader().spec(final_state, initial_state, x, mass, str(table()), annihilation=annihilation, delta=True)
    if "Negative" in printed.getvalue():
        warnings.warn("HDMSpectra set small negative values of its interpolated spectrum to zero. This happens "
                      "close to the largest energy, where the spectrum of a neutrino channel falls steeply.",
                      InterpolationWarning, stacklevel=2)
    return out


class InterpolationWarning(UserWarning):
    """Issued when HDMSpectra sets negative values of its cubic interpolation to zero.

    HDMSpectra prints a message when this happens. This package turns the message into a warning, which Python
    shows once. The values lie within about 2% of the largest energy. To silence it, use ``warnings.simplefilter("ignore", nudmgp.hdmspectra.InterpolationWarning)``.
    """
