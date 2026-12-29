"""Branded drop-in for ``matplotlib.pyplot``.

Intercepts three entry points — ``figure()``, ``gcf()``, ``gca()`` — to
auto-patch every new Figure and Axes through the hooks set via
:func:`mpl_brandpacker.configure`. All other pyplot functions (``subplots()``, ``subplot_mosaic()``, ``axes()``,
``show()``, etc.) are not modified but work correctly because they internally
call ``figure()`` or ``gcf()`` — which are patched — so the brand hooks
propagate automatically through the entire pyplot API.

If the brand has a ``table_theme``, ``table(df)`` draws a pandas DataFrame as a
branded table (see `mpl_brandpacker.tables`).

Usage::

    import mpl_brandpacker
    mpl_brandpacker.configure(figure_cls=..., axes_cls=...)

    import mpl_brandpacker.pyplot as plt
    fig, ax = plt.subplots()  # both branded

Extending pyplot
-----------------

Your brand's ``pyplot.py`` can add pyplot-level shortcuts for brand methods,
mirroring matplotlib's ``plt.title()`` pattern::

    # my_brand/pyplot.py
    from mpl_brandpacker.pyplot import *  # noqa
    from mpl_brandpacker.pyplot import gcf

    def title(title, **kw):     gcf().set_title(title, **kw)
    def subtitle(sub, **kw):    gcf().set_subtitle(sub, **kw)
    def sources(src, **kw):     gcf().set_sources(src, **kw)
    def footnote(note, **kw):   gcf().set_footnote(note, **kw)

See the template package for a complete example.
"""

from __future__ import annotations

import importlib.util
import sys
from typing import TYPE_CHECKING, Any

from matplotlib import pyplot as _mpl_pyplot
from matplotlib.pyplot import *  # noqa

from mpl_brandpacker import tables
from mpl_brandpacker._config import get_make_ax, get_make_fig, is_configured

if TYPE_CHECKING:
    from matplotlib.axes import Axes
    from matplotlib.figure import Figure

if not is_configured():
    import warnings

    warnings.warn(
        "mpl_brandpacker.pyplot imported before configure() was called. "
        "Brand patching will fail until you call mpl_brandpacker.configure(...).",
        UserWarning,
        stacklevel=2,
    )

# A second copy of matplotlib's pyplot, so that `figure`, `gcf` and `gca` can be
# replaced for the brand while matplotlib.pyplot stays as it is. The functions of
# pyplot look these names up in their own module, so replacing them there reaches
# `subplots`, `plot` and all others. The copy sits inside the matplotlib package: its
# relative import `.ticker` then finds matplotlib's own module, not a second one.
_NAME = "matplotlib._brand_pyplot"
_spec = importlib.util.spec_from_file_location(_NAME, _mpl_pyplot.__file__)
_brand_pyplot: Any = importlib.util.module_from_spec(_spec)  # type: ignore[arg-type]
sys.modules[_NAME] = _brand_pyplot
_spec.loader.exec_module(_brand_pyplot)  # type: ignore[union-attr]


def _patched_gcf() -> Figure:
    """Get the current figure, patch it."""
    fig = _mpl_pyplot.gcf()
    return get_make_fig()(fig)


def _patched_gca(**kwargs: Any) -> Axes:
    """Get the current axes, patch it."""
    ax = _mpl_pyplot.gca(**kwargs)
    return get_make_ax()(ax)


def _patched_figure(*args: Any, **kwargs: Any) -> Figure:
    """Create a new figure, patch it."""
    fig = _mpl_pyplot.figure(*args, **kwargs)
    return get_make_fig()(fig)


_brand_pyplot.gcf = _patched_gcf
_brand_pyplot.gca = _patched_gca
_brand_pyplot.figure = _patched_figure
_brand_pyplot.table = tables.brand_table(_mpl_pyplot.table, _patched_gca)


# Import all objects of the copy AFTER the overrides
from matplotlib._brand_pyplot import *  # noqa  # type: ignore[import-not-found]  # ty:ignore[unresolved-import]
