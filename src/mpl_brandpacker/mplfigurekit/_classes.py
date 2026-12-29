"""Figure and Axes classes that a brand subclasses."""

from __future__ import annotations

import dataclasses
from typing import TYPE_CHECKING, Any, cast

import matplotlib.axes
import matplotlib.figure
from matplotlib import cbook
from matplotlib.text import Text

from . import _adopt, _artists, _layout, _rows
from ._theme import Theme

if TYPE_CHECKING:
    from matplotlib.backend_bases import RendererBase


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
        return _apply_axes(super().add_axes(*args, **kwargs), new=True)  # type: ignore[misc]  # ty:ignore[unresolved-attribute]

    def add_subplot(self, *args: Any, **kwargs: Any) -> Any:
        """Add an axes as `matplotlib.figure.Figure.add_subplot` does."""
        return _apply_axes(super().add_subplot(*args, **kwargs), new=True)  # type: ignore[misc]  # ty:ignore[unresolved-attribute]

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

    def set_text(self, name: str, text: str | None, **kwargs: Any) -> Text | None:
        """Set any text of the header or the footer by its name.

        Parameters
        ----------
        name : str
            Name that `Theme.header` or `Theme.footer` has, e.g. ``"date"``.
        text : str or None
            The text. If empty or None, the text is removed.
        **kwargs
            `~matplotlib.text.Text` properties; each wins over the theme.
        """
        if name == "source":
            return self.set_source(text, **kwargs)
        if name in ("logo", "legend"):
            raise ValueError(f"{name!r} is not a text; use set_logo() or legend()")
        return self._set_text(name, text, kwargs)

    def legend(self, *args: Any, **kwargs: Any) -> Any:
        """Add a legend as `matplotlib.figure.Figure.legend` does.

        If the header or the footer of the theme has the item ``"legend"``, the legend
        goes there, with as many columns as fit. With *loc* or *bbox_to_anchor*, it is
        placed as in matplotlib.
        """
        own_place = {"loc", "bbox_to_anchor"} & set(kwargs)
        if own_place or "legend" not in self.theme.names:
            return super().legend(*args, **kwargs)
        if (old := self.__dict__.get("_mfk_legend")) in self.legends:
            old.remove()
        style = {"loc": "upper left", "borderpad": 0, "borderaxespad": 0}
        kwargs = {**style, "frameon": False, **kwargs}
        legend = cast("Any", super().legend(*args, **kwargs))
        legend._mfk_free_columns = not {"ncol", "ncols"} & set(kwargs)
        self._mfk_legend = legend
        return legend

    @property
    def header(self) -> _rows.Band:
        """Place of the header, for artists that are drawn on it.

        ``fig.header.transform`` maps (0, 0) to its lower left corner and (1, 1) to its
        upper right one, over the full width of the figure and down to the axes;
        ``fig.header["title"].transform`` does so for one item. Without content, both
        have no height.
        """
        return self._get_band("header")

    @property
    def footer(self) -> _rows.Band:
        """Place of the footer, as `header`."""
        return self._get_band("footer")

    def set_logo(self, image: Any, **kwargs: Any) -> None:
        """Set the logo of this figure; without a call, it has that of the theme.

        Parameters
        ----------
        image : path-like, array or None
            Image, as for `Theme`. If None, the figure has no logo.
        **kwargs
            ``logo_height`` and ``logo_corner``, as for `Theme`; each wins over it.
        """
        theme = dataclasses.replace(self.theme, logo=image, **kwargs)
        self._put_logo(image, theme)
        self._mfk_own_logo = True
        self.stale = True

    def tight_layout(self, **kwargs: Any) -> None:
        """Lay out the axes as `matplotlib.figure.Figure.tight_layout` does.

        It is done again at each draw, so that it counts in the room between header and
        footer.
        """
        super().tight_layout(**kwargs)
        self.set_layout_engine("tight", **kwargs)
        self._mfk_tight = self.get_layout_engine()

    def subplots_adjust(self, *args: Any, **kwargs: Any) -> None:
        """Adjust the axes as `matplotlib.figure.Figure.subplots_adjust` does."""
        engine = self.get_layout_engine()
        own = engine is not None and engine is self.__dict__.get("_mfk_tight")
        # The engine itself also calls this, while the figure is drawn. A call of the
        # user ends its work, since it would undo the change.
        if own and not self.__dict__.get("_mfk_is_drawing"):
            self.set_layout_engine("none")
        super().subplots_adjust(*args, **kwargs)

    def clear(self, keep_observers: bool = False) -> None:
        """Clear the figure as `matplotlib.figure.Figure.clear` does."""
        super().clear(keep_observers=keep_observers)
        self._mfk_texts = {}
        self._mfk_logo = self._mfk_own_logo = self._mfk_legend = None
        self._mfk_lines = []

    def draw(self, renderer: RendererBase) -> None:
        """Place the header and the footer, then draw the figure."""
        self._place(renderer)
        self._mfk_is_drawing = True
        try:
            super().draw(renderer)
        finally:
            self._mfk_is_drawing = False
        _layout.remember_engine(self)

    def _place(self, renderer: RendererBase) -> None:
        """Place the header and the footer, and fit the axes."""
        items: dict[str, Any] = dict(self._brand_texts())
        if (logo := self._brand_logo()) is not None:
            items["logo"] = logo
        if (legend := self.__dict__.get("_mfk_legend")) in self.legends:
            items["legend"] = legend
        # Placing marks the figure as changed, and an interactive window would answer
        # each draw with another one.
        callback, self.stale_callback = self.stale_callback, None
        try:
            bands = (self.header, self.footer)
            _layout.update(self, items, bands, self._get_theme(), renderer)
        finally:
            self.stale_callback = callback

    def _get_theme(self) -> Theme:
        """Return the theme, with the corner of the logo of this figure."""
        logo = self.__dict__.get("_mfk_logo")
        if not self.__dict__.get("_mfk_own_logo") or logo is None:
            return self.theme
        return dataclasses.replace(self.theme, logo_corner=logo.theme.logo_corner)

    def _get_band(self, name: Any) -> _rows.Band:
        key = f"_mfk_{name}"
        if key not in self.__dict__:
            self.__dict__[key] = _rows.Band(self)
        band = self.__dict__[key]
        band._names = list(_rows.get_names(self._get_theme().get_rows(name)))
        return band

    def _brand_logo(self) -> _artists.Logo | None:
        """Return the logo; it is that of the theme, unless the user has set one."""
        logo = self.__dict__.get("_mfk_logo")
        own = self.__dict__.get("_mfk_own_logo")
        if not own and (logo.theme if logo else None) is not self.theme:
            self._put_logo(self.theme.logo, self.theme)
        return self._mfk_logo

    def _put_logo(self, image: Any, theme: Theme) -> None:
        """Replace the logo of the figure; None removes it."""
        old = self.__dict__.get("_mfk_logo")
        if old is not None and old in self.artists:
            old.remove()
        self._mfk_logo = None if image is None else _artists.Logo(image, theme)
        if self._mfk_logo is not None:
            self.add_artist(self._mfk_logo)

    def _brand_texts(self) -> dict[str, _artists.Text]:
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
            made = cast("Any", self.text(0, 0, text, **properties))
            _adopt.set_class(made, _artists.Text, _artists.Text)
            texts[name] = made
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


def _apply_axes(ax: Any, *, new: bool = False) -> Any:
    """Give *ax* the axes class of its figure, and style it once."""
    axes_class = ax.get_figure(root=True).axes_class
    _adopt.set_class(ax, axes_class, Axes)
    if getattr(ax, "_mfk_styled_by", None) is not axes_class:
        ax._mfk_styled_by = axes_class
        ax._mfk_is_new = new
        if ax.get_label() != "<colorbar>":
            ax.set_style()
    return ax
