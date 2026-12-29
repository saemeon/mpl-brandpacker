"""Sphinx configuration for the mplbrandkit documentation."""

import logging
from importlib.metadata import version as _version

project = "mplbrandkit"
author = "Simon Niederberger"
copyright = "2026, Simon Niederberger"
release = _version("mplbrandkit")
version = ".".join(release.split(".")[:2])

extensions = [
    "myst_parser",
    "numpydoc",
    "sphinx.ext.autodoc",
    "sphinx_gallery.gen_gallery",
    "sphinx_llm.txt",
]

source_suffix = {".rst": "restructuredtext", ".md": "markdown"}
exclude_patterns = ["_build"]

# API pages: numpydoc renders the docstrings; members are listed by hand in api.md
autodoc_typehints = "none"
numpydoc_show_class_members = False
numpydoc_xref_param_type = False
default_role = "py:obj"  # single backticks in docstrings name objects

sphinx_gallery_conf = {
    "examples_dirs": "../examples",
    "gallery_dirs": "auto_examples",
    "filename_pattern": r"/plot_",
    "subsection_order": ["../examples/brands", "../examples/use"],
    # acme.py is the brand of the examples in use/
    "ignore_pattern": r"acme\.py",
    "within_subsection_order": "FileNameSortKey",
    "download_all_examples": False,
    # a call's return value as the last line of a cell is not printed
    "capture_repr": (),
}

html_theme = "pydata_sphinx_theme"
html_title = "mplbrandkit"
html_theme_options = {
    "github_url": "https://github.com/saemeon/mplbrandkit",
    "navbar_align": "left",
    "show_toc_level": 2,
}

# llms.txt (llmstxt.org): an index and a Markdown copy of each page for agents;
# llms-full.txt holds all pages in one file
llms_txt_full_build = True
llms_txt_exclude = ["sg_execution_times", "**/sg_execution_times", "genindex", "search"]
llms_txt_description = (
    "Corporate design for matplotlib charts and tables, in one Python file of values"
)
llms_txt_details = (
    "Install with `pip install mplbrandkit` and import it as "
    "`import mplbrandkit as mbk`. `python -m mplbrandkit.create_brand acme` "
    "writes `acme.py` with `brand = mbk.Brand(colors=..., cycle=..., font=...)`. "
    "`plt = brand.pyplot()` is a pyplot with the design: `plt.title`, `plt.subtitle`, "
    "`plt.footnote`, `plt.source` and `plt.table(df)`. `brand.activate()` gives the "
    "design to every pyplot figure, also of pandas and seaborn, and `brand.apply(fig)` "
    "to an existing one. `python -m mplbrandkit autoload acme.py` gives it to all "
    "scripts of a folder. `Brand(header=[...], footer=[...])` lists the rows with "
    "`mfk.Row`, `mfk.Col` and `mfk.Text` of mplfigurekit. Distances are in points."
)


class _MarkdownNodeFilter(logging.Filter):
    """Drop "unknown node type" warnings of the Markdown copy for llms.txt.

    sphinx-llm builds the Markdown pages with sphinx-markdown-builder, which skips
    nodes it cannot write (gallery images, abbreviations, numpydoc classifiers)
    with a warning. The HTML build is unaffected, so the strict build drops only
    these.
    """

    def filter(self, record):
        return "unknown node type" not in record.getMessage()


def setup(app):
    logging.getLogger("sphinx.sphinx.util.docutils").addFilter(_MarkdownNodeFilter())
