"""Figure and Axes classes that a brand subclasses."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, cast

import matplotlib.axes
import matplotlib.figure
from matplotlib import cbook
from matplotlib.text import Text

from . import _adopt, _layout
from ._theme import Theme

if TYPE_CHECKING:
    from matplotlib.backend_bases import RendererBase

_HEADER = ("title", "subtitle")
_FOOTER = ("footnote", "source")


class Axes(matplotlib.axes.Axes):
    """Axes of a brand: subclass it to change methods or the look."""

    def set_style(self) -> None:
        """Style the axes; for subclasses, does nothing here.

        Runs once for each axes except colorbars: for a new axes when it is added to
        the figure, before anything is drawn in it, and for an existing one in
        `apply`.
        """


class _AddBranded:
    """Mixin for figures and subfigures: what they add gets the brand's classes."""

    def add_axes(self, *args: Any, **kwargs: Any) -> Any:
        """Add an axes as `matplotlib.figure.Figure.add_axes` does."""
        return _apply_axes(super().add_axes(*args, **kwargs))  # type: ignore[misc]  # ty:ignore[unresolved-attribute]

    def add_subplot(self, *args: Any, **kwargs: Any) -> Any:
        """Add an axes as `matplotlib.figure.Figure.add_subplot` does."""
        return _apply_axes(super().add_subplot(*args, **kwargs))  # type: ignore[misc]  # ty:ignore[unresolved-attribute]

    def add_subfigure(self, *args: Any, **kwargs: Any) -> Any:
        """Add a subfigure as `matplotlib.figure.Figure.add_subfigure` does."""
        subfigure = super().add_subfigure(*args, **kwargs)  # type: ignore[misc]  # ty:ignore[unresolved-attribute]
        _adopt.set_class(subfigure, SubFigure, SubFigure)
        return subfigure


class SubFigure(_AddBranded, matplotlib.figure.SubFigure):
    """Subfigure whose axes get the brand's classes."""


class Figure(_AddBranded, matplotlib.figure.Figure):
    """Figure with a title and a subtitle above its axes, and notes below.

    The header and the footer are as high as their texts, and the axes get the rest.
    Without texts, the figure looks as in matplotlib. Use it for new figures with
    ``plt.figure(FigureClass=Figure)``, and for existing ones with `apply`.

    Attributes
    ----------
    axes_class : type
        Class of the axes.
    theme : Theme
        Look of the texts.

    A subclass sets both; they can also be set on one figure.
    """

    axes_class: type[Axes] = Axes
    theme: Theme = Theme()

    def set_title(self, title: str | None, **kwargs: Any) -> Text | None:
        """Set the title of the figure, at the top left.

        Parameters
        ----------
        title : str or None
            Text of the title. If empty or None, the title is removed.
        **kwargs
            `~matplotlib.text.Text` properties; each wins over the theme.
        """
        return self._set_text("title", title, kwargs)

    def set_subtitle(self, subtitle: str | None, **kwargs: Any) -> Text | None:
        """Set the subtitle of the figure, below the title, e.g. the unit.

        Parameters
        ----------
        subtitle : str or None
            Text of the subtitle. If empty or None, the subtitle is removed.
        **kwargs
            `~matplotlib.text.Text` properties; each wins over the theme.
        """
        return self._set_text("subtitle", subtitle, kwargs)

    def set_footnote(self, footnote: str | None, **kwargs: Any) -> Text | None:
        """Set the footnote of the figure, at the bottom left above the source.

        Parameters
        ----------
        footnote : str or None
            Text of the footnote. If empty or None, the footnote is removed.
        **kwargs
            `~matplotlib.text.Text` properties; each wins over the theme.
        """
        return self._set_text("footnote", footnote, kwargs)

    def set_source(self, source: str | None, **kwargs: Any) -> Text | None:
        """Set the source line of the figure, at the bottom left.

        Parameters
        ----------
        source : str or None
            Source, put into `Theme.source_format`. If empty or None, the source line
            is removed.
        **kwargs
            `~matplotlib.text.Text` properties; each wins over the theme.
        """
        line = self.theme.source_format.format(source) if source else None
        return self._set_text("source", line, kwargs)

    def clear(self, keep_observers: bool = False) -> None:
        """Clear the figure as `matplotlib.figure.Figure.clear` does."""
        super().clear(keep_observers=keep_observers)
        self._mfk_texts = {}

    def draw(self, renderer: RendererBase) -> None:
        """Place the header and the footer, then draw the figure."""
        texts = self._brand_texts()
        header = [texts[name] for name in _HEADER if name in texts]
        footer = [texts[name] for name in _FOOTER if name in texts]
        # Placing marks the figure as changed, and an interactive window would answer
        # each draw with another one.
        callback, self.stale_callback = self.stale_callback, None
        try:
            _layout.update(self, header, footer, self.theme, renderer)
        finally:
            self.stale_callback = callback
        super().draw(renderer)

    def _brand_texts(self) -> dict[str, Text]:
        # An existing figure has not run an __init__ of this class, so the attribute
        # may be missing. A text can also be gone through Text.remove().
        texts = self.__dict__.setdefault("_mfk_texts", {})
        return {name: text for name, text in texts.items() if text in self.texts}

    def _set_text(self, name: str, text: str | None, kwargs: Any) -> Text | None:
        texts = self._brand_texts()
        if name in texts:
            texts.pop(name).remove()
        if text:
            # aliases, e.g. "size" for "fontsize", would count as two properties
            theme = cbook.normalize_kwargs(self.theme.text_properties(name), Text)
            properties = {**theme, **cbook.normalize_kwargs(kwargs, Text)}
            texts[name] = self.text(0, 0, text, **properties)
        self._mfk_texts = texts
        self.stale = True
        return texts.get(name)


def apply[T: matplotlib.figure.Figure | matplotlib.axes.Axes](
    obj: T, figure_class: type[Figure] = Figure
) -> T:
    """Give an existing figure and its axes the classes of a brand.

    The objects stay the same ones; only their classes change. So it works for figures
    of pandas, seaborn and other tools that draw with matplotlib. An axes of a special
    type, e.g. a polar one, keeps the methods of its type.

    Parameters
    ----------
    obj : Figure or Axes
        Figure, or an axes whose whole figure is meant.
    figure_class : type
        `Figure` or a subclass. Its ``axes_class`` is the class of the axes.

    Returns
    -------
    Figure or Axes
        *obj* itself.
    """
    figure = cast("Any", obj).get_figure(root=True)
    _adopt.set_class(figure, figure_class, Figure)
    _apply_subfigures(figure)
    for ax in figure.axes:
        _apply_axes(ax)
    return obj


def _apply_subfigures(fig: matplotlib.figure.FigureBase) -> None:
    for subfigure in fig.subfigs:
        _adopt.set_class(subfigure, SubFigure, SubFigure)
        _apply_subfigures(subfigure)


def _apply_axes(ax: Any) -> Any:
    """Give *ax* the axes class of its figure, and style it once."""
    axes_class = ax.get_figure(root=True).axes_class
    _adopt.set_class(ax, axes_class, Axes)
    if getattr(ax, "_mfk_styled_by", None) is not axes_class:
        ax._mfk_styled_by = axes_class
        if ax.get_label() != "<colorbar>":
            ax.set_style()
    return ax
