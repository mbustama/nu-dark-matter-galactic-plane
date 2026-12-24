# Configuration of the Sphinx documentation of nudmgp.
#
# Build it with `make html` in docs/, after `pip install -e ".[docs]"` at the top of the repository. The API
# reference is made by sphinx.ext.autodoc, which imports the package, so the package must be installed.

import nudmgp

# -- Project information ------------------------------------------------------

project = "nudmgp"
copyright = "2026, Mauricio Bustamante"
author = "Mauricio Bustamante"
release = nudmgp.__version__
version = release

# -- General configuration ----------------------------------------------------

extensions = [
    "sphinx.ext.autodoc",        # API reference from the docstrings
    "sphinx.ext.napoleon",       # NumPy-style docstrings
    "sphinx.ext.viewcode",       # link each entry to its source
    "sphinx.ext.mathjax",        # equations
    "sphinx_copybutton",         # copy button on code blocks
    "sphinxcontrib.bibtex",      # one central list of references (refs.bib)
]

napoleon_google_docstring = False
napoleon_numpy_docstring = True
napoleon_use_rtype = False

autodoc_member_order = "bysource"          # the modules read from top to bottom in the order of the method
autodoc_default_options = {"members": True, "show-inheritance": True}

# Nitpicky mode (-n) reports cross-references that do not resolve. The words that NumPy-style docstrings put in the
# place of a type ("optional", "array_like", ...) are not references, so they are ignored.
nitpick_ignore_regex = [
    (r"py:.*", r"(optional|sequence|array_like|scalar|ndarray|dict|float|int|bool|str|tuple|list|of|or|callable|module)"),
    (r"py:.*", r"(numpy|np|matplotlib|pathlib)\..*"),
    (r"py:.*", r".*[{}].*"),                # sets of allowed values, such as {"annihilation", "decay"} or {90, 95}
    (r"py:.*", r'".*'),
]

# refs.bib is the bibliography of the paper (INSPIRE entries); every page and docstring cites from it.
bibtex_bibfiles = ["refs.bib"]
bibtex_default_style = "unsrt"
bibtex_reference_style = "label"

mathjax3_config = {"tex": {"macros": {"sv": r"\langle\sigma v\rangle"}}}

templates_path = []
exclude_patterns = ["figure_list.rst"]      # included by reproducing.rst, not a page of its own
master_doc = "index"
source_suffix = ".rst"

# -- HTML output ---------------------------------------------------------------

html_theme = "sphinx_rtd_theme"
html_static_path = []
html_title = "nudmgp %s" % release
html_theme_options = {"navigation_depth": 3}
html_context = {
    "display_github": True,
    "github_user": "mbustama",
    "github_repo": "nu-dark-matter-galactic-plane",
    "github_version": "main",
    "conf_py_path": "/docs/source/",
}
