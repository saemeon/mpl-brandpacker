"""How a brand reaches the figures that pyplot makes.

All that touches matplotlib's global state or its pyplot is in this module. `Brand`
itself only holds the values and applies them to a figure.
"""

from __future__ import annotations

import importlib.util
import sys
from typing import TYPE_CHECKING, Any, cast

import matplotlib as mpl
import matplotlib.pyplot as mpl_pyplot

from mpl_brandpacker import mplfigurekit as mfk

if TYPE_CHECKING:
    from collections.abc import Mapping
    from types import ModuleType

    from matplotlib.figure import Figure

    from mpl_brandpacker.brand import Brand

# matplotlib calls the functions in this rcParam with each new figure of pyplot
_HOOKS = "figure.hooks"
_HOOK = f"{__name__}:brand_new_figure"

_active: Brand | None = None
# rcParams before the brand changed them
_previous: dict[str, Any] = {}


def activate(brand: Brand) -> None:
    """Brand each figure that pyplot makes from now on, in any code."""
    global _active
    _set_rcparams(brand.rcparams)
    _previous.setdefault(_HOOKS, mpl.rcParams[_HOOKS])
    mpl.rcParams[_HOOKS] = [*mpl.rcParams[_HOOKS], _HOOK]
    _active = brand


def deactivate(brand: Brand) -> None:
    """Undo `activate` and the rcParams of `make_pyplot`, unless another brand is on."""
    global _active
    if _active in (brand, None):
        _active = None
        _restore_rcparams()


def brand_new_figure(fig: Figure) -> None:
    """Apply the active brand to *fig*; matplotlib calls this."""
    if _active is not None:
        _brand_plain(_active, fig)


def make_pyplot(brand: Brand) -> ModuleType:
    """Return a copy of matplotlib.pyplot whose figures are those of *brand*.

    matplotlib.pyplot keeps its functions. Both share the rcParams, so colours and
    fonts reach plots made with matplotlib.pyplot too.
    """
    if _active is not brand:
        _set_rcparams(brand.rcparams)

    # The functions of pyplot look up `figure` and `gcf` in their own module, so
    # replacing these two there reaches `subplots`, `plot` and all others. Inside the
    # matplotlib package, the relative imports of the copy find matplotlib's modules.
    name = "matplotlib._mpl_brandpacker_pyplot"
    spec = cast(
        "Any", importlib.util.spec_from_file_location(name, mpl_pyplot.__file__)
    )
    plt: Any = importlib.util.module_from_spec(spec)
    sys.modules[name] = plt
    spec.loader.exec_module(plt)

    def figure(*args: Any, **kwargs: Any) -> Figure:
        return _brand_plain(brand, mpl_pyplot.figure(*args, **kwargs))

    def gcf() -> Figure:
        return _brand_plain(brand, mpl_pyplot.gcf())

    def title(label: str, **kwargs: Any) -> Any:
        """Set the title of the figure."""
        return plt.gcf().suptitle(label, **kwargs)

    def subtitle(label: str, **kwargs: Any) -> Any:
        """Set the subtitle of the figure."""
        return plt.gcf().set_subtitle(label, **kwargs)

    def footnote(label: str, **kwargs: Any) -> Any:
        """Set the footnote of the figure."""
        return plt.gcf().set_footnote(label, **kwargs)

    def source(label: str, **kwargs: Any) -> Any:
        """Set the source line of the figure."""
        return plt.gcf().set_source(label, **kwargs)

    def table(*args: Any, **kwargs: Any) -> Any:
        """Draw a DataFrame in the brand's design, or a table of matplotlib."""
        return plt.gca().table(*args, **kwargs)

    for function in (figure, gcf, title, subtitle, footnote, source, table):
        setattr(plt, function.__name__, function)
    return plt


def _brand_plain(brand: Brand, fig: Figure) -> Figure:
    """Apply *brand* to *fig*, unless it has a class of a brand already."""
    return fig if isinstance(fig, mfk.Figure) else brand.apply(fig)


def _set_rcparams(rcparams: Mapping[str, Any]) -> None:
    global _active
    _active = None
    _restore_rcparams()
    _previous.update({key: mpl.rcParams[key] for key in rcparams})
    mpl.rcParams.update(rcparams)


def _restore_rcparams() -> None:
    mpl.rcParams.update(_previous)
    _previous.clear()
