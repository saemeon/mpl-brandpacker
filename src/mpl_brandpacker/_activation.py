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
import mplfigurekit as mfk

if TYPE_CHECKING:
    from types import ModuleType

    from matplotlib.figure import Figure

    from mpl_brandpacker.brand import Brand, _Content

# matplotlib calls the functions in this rcParam with each new figure of pyplot
_HOOKS = "figure.hooks"
_HOOK = f"{__name__}:brand_new_figure"

# Brand of `activate`
_active: Brand | None = None
# Brand whose values the rcParams have
_in_force: Brand | None = None
# Brand of the matplotlibrc, set by `mpl_brandpacker.autoload`
autoloaded: Brand | None = None
# rcParams before the brand changed them
_previous: dict[str, Any] = {}


def activate(brand: Brand) -> None:
    """Brand each figure that pyplot makes from now on, in any code."""
    global _active
    _set_rcparams(brand)
    _previous.setdefault(_HOOKS, mpl.rcParams[_HOOKS])
    mpl.rcParams[_HOOKS] = [*mpl.rcParams[_HOOKS], _HOOK]
    _active = brand


def deactivate(brand: Brand) -> None:
    """Undo `activate` and the rcParams of `make_pyplot`, unless another brand is on."""
    global _active
    if _active in (brand, None):
        _active = None
        _restore_rcparams()


def is_in_force(brand: Brand) -> bool:
    """Return whether the rcParams were set from *brand*, by the code or by a file."""
    return brand is (_in_force or autoloaded)


def brand_new_figure(fig: Figure) -> None:
    """Apply the active brand to *fig*; matplotlib calls this."""
    if _active is not None:
        brand_plain(_active, fig)


def make_pyplot(brand: Brand) -> ModuleType:
    """Return a copy of matplotlib.pyplot whose figures are those of *brand*.

    matplotlib.pyplot keeps its functions. Both share the rcParams, so colours and
    fonts reach plots made with matplotlib.pyplot too.
    """
    if _active is not brand:
        _set_rcparams(brand)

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
        if not is_in_force(brand) and _active is None:
            _set_rcparams(brand)  # the pyplot of another brand was used in between
        return brand_plain(brand, mpl_pyplot.figure(*args, **kwargs))

    def gcf() -> Figure:
        return brand_plain(brand, mpl_pyplot.gcf())

    def title(
        label: _Content,
        fontdict: dict[str, Any] | None = None,
        loc: str | None = None,
        **kwargs: Any,
    ) -> Any:
        """Set the title of the figure; the brand decides on its position."""
        return plt.gcf().suptitle(label, fontdict=fontdict, loc=loc, **kwargs)

    def subtitle(label: _Content, **kwargs: Any) -> Any:
        """Set the subtitle of the figure."""
        return plt.gcf().set_subtitle(label, **kwargs)

    def footnote(label: _Content, **kwargs: Any) -> Any:
        """Set the footnote of the figure."""
        return plt.gcf().set_footnote(label, **kwargs)

    def source(label: _Content, **kwargs: Any) -> Any:
        """Set the source line of the figure."""
        return plt.gcf().set_source(label, **kwargs)

    def table(*args: Any, **kwargs: Any) -> Any:
        """Draw a DataFrame in the brand's design, or a table of matplotlib."""
        return plt.gca().table(*args, **kwargs)

    for function in (figure, gcf, title, subtitle, footnote, source, table):
        setattr(plt, function.__name__, function)
    return plt


def brand_plain(brand: Brand, fig: Figure) -> Figure:
    """Apply *brand* to *fig*, unless it is already a figure of the kit.

    An empty figure of another brand counts as plain: that brand came from
    `mpl_brandpacker.autoload`, and what the code says wins.
    """
    if isinstance(fig, mfk.Figure):
        other = getattr(fig, "brand", brand)
        if other is brand or fig.axes or fig.texts:
            return fig
    return brand.apply(fig)


def _set_rcparams(brand: Brand) -> None:
    global _active, _in_force
    _active = None
    _restore_rcparams()
    rcparams = brand.rcparams
    _in_force = brand
    _previous.update({key: mpl.rcParams[key] for key in rcparams})
    mpl.rcParams.update(rcparams)


def _restore_rcparams() -> None:
    global _in_force
    _in_force = None
    mpl.rcParams.update(_previous)
    _previous.clear()
