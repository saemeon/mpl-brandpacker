"""The design of a brand, as values, and the ways to apply it.

A brand is one Python file::

    # acme.py
    import mpl_brandpacker as mbp

    brand = mbp.Brand(
        colors={"primary": "#0b6e4f", "accent": "#e07a1f"},
        cycle=["primary", "accent"],
        font="Georgia",
        font_sizes={"title": 13, "body": 9},
        figure_sizes_mm={"full": (180, 90)},
    )
"""

from __future__ import annotations

import dataclasses
import functools
import inspect
import re
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal, cast

import matplotlib as mpl
import matplotlib.axes
import matplotlib.figure
import matplotlib.table
import mplfigurekit as mfk
import pandas as pd
from cycler import cycler
from matplotlib import font_manager
from matplotlib.colors import is_color_like
from matplotlib.image import imread
from matplotlib.text import Text
from PIL import UnidentifiedImageError

from mpl_brandpacker import _activation

if TYPE_CHECKING:
    from types import ModuleType

    import mpltablekit

_MM_PER_INCH = 25.4
_FONT_SIZES = {"title": 13.0, "subtitle": 10.0, "body": 9.0, "note": 8.0}
_SPACING = ("margin", "gap", "column_gap", "pad", "panel_pad")
# The rcParams that are sizes, for `Brand.scale`.
_SIZES = (
    "font.size",
    "axes.titlesize",
    "axes.titlepad",
    "axes.labelsize",
    "axes.labelpad",
    "axes.linewidth",
    "grid.linewidth",
    "legend.fontsize",
    "lines.linewidth",
    "lines.markersize",
    "lines.markeredgewidth",
    "patch.linewidth",
    "hatch.linewidth",
    "errorbar.capsize",
    "figure.constrained_layout.w_pad",
    "figure.constrained_layout.h_pad",
    *(f"{axis}tick.labelsize" for axis in "xy"),
    *(
        f"{axis}tick.{which}.{size}"
        for axis in "xy"
        for which in ("major", "minor")
        for size in ("size", "width", "pad")
    ),
    *(
        name
        for name in mpl.rcParamsDefault
        if re.match(r"boxplot\..*(width|size)$", name)
    ),
)
# A text, or its parts, each one alone or with properties of its own.
type _Content = str | Sequence[str | tuple[str, Mapping[str, Any]]]
_ROLES = {"text": "#1a1a1a", "muted": "#595959", "grid": "#e0e0e0"}


class Axes(mfk.Axes):
    """Axes in the design of a brand: subclass it to add or change methods."""

    @property
    def brand(self) -> Brand:
        """Brand of the figure."""
        return cast("Any", self.get_figure(root=True)).brand

    def set_style(self) -> None:
        """Set the spines, the grid, the ticks and the colour cycle of the brand.

        For a new axes, the rcParams have done so already, and the user may have changed
        them. This is for an axes that exists before the brand is applied, or that is
        made while the rcParams are not those of the brand.
        """
        if not self.adopted and _activation.is_in_force(self.brand):
            return
        rc = self.brand.rcparams
        self.tick_params(
            labelsize=rc["xtick.labelsize"],
            labelfontfamily=rc["font.family"],
            colors=rc["xtick.color"],
        )
        if not self.has_data():
            self.set_prop_cycle(rc["axes.prop_cycle"])
        if self.name != "rectilinear":  # e.g. polar: other spines, needs its grid
            return
        for name in ("top", "right", "left", "bottom"):
            self.spines[name].set_visible(rc[f"axes.spines.{name}"])
        self.spines["bottom"].set_color(rc["axes.edgecolor"])
        self.tick_params(left=rc["ytick.left"])
        self.grid(False)
        if rc["axes.grid"] and not self.images:
            self.set_axisbelow(rc["axes.axisbelow"])
            self.grid(
                True,
                color=rc["grid.color"],
                linewidth=rc["grid.linewidth"],
            )

    def grid(
        self,
        visible: bool | None = None,
        which: Literal["major", "minor", "both"] = "major",
        axis: Literal["both", "x", "y"] | None = None,
        **kwargs: Any,
    ) -> None:
        """Set the grid as `matplotlib.axes.Axes.grid` does.

        Parameters
        ----------
        visible : bool or None
            Whether to show the grid lines.
        which : {"major", "minor", "both"}
            Grid lines to change.
        axis : {"both", "x", "y"}, optional
            Direction to change. If None, both to hide the lines, and the direction of
            the brand to show them.
        **kwargs
            `~matplotlib.lines.Line2D` properties.
        """
        if self.name == "3d":  # any other argument switches its grid on
            super().grid(visible is not False, **kwargs)
            return
        # pandas asks for a grid without a direction
        if axis is None:
            show = visible or (visible is None and kwargs)
            own = show and self.name == "rectilinear"
            in_force = _activation.is_in_force(self.brand)
            rc = mpl.rcParams if in_force else self.brand.rcparams
            axis = rc["axes.grid.axis"] if own else "both"
        super().grid(visible, which=which, axis=axis, **kwargs)

    def imshow(self, *args: Any, **kwargs: Any) -> Any:
        """Draw an image as `matplotlib.axes.Axes.imshow` does, without a grid."""
        image = super().imshow(*args, **kwargs)
        self.grid(False)
        return image

    def table(self, cellText: Any = None, *args: Any, **kwargs: Any) -> Any:  # noqa: N803 (name of matplotlib)
        """Draw a table: a DataFrame in the brand's design, else as matplotlib does.

        Parameters
        ----------
        cellText : pandas.DataFrame or 2D list of str
            Data. A DataFrame is drawn by ``mpltablekit.table``, which returns its own
            `Table`; it needs ``pip install "mpl-brandpacker[table]"``.
        *args, **kwargs
            Arguments of `mpltablekit.table` for a DataFrame, else those of
            `matplotlib.axes.Axes.table`.
        """
        if not isinstance(cellText, pd.DataFrame):
            return super().table(cellText, *args, **kwargs)
        try:
            import mpltablekit as mtk
        except ImportError as err:
            msg = 'a table needs mpltablekit: pip install "mpl-brandpacker[table]"'
            raise ImportError(msg) from err

        # plt.table() of matplotlib passes the defaults of all its own arguments on
        for name, parameter in inspect.signature(mpl.table.table).parameters.items():
            if name in kwargs and kwargs[name] == parameter.default:
                del kwargs[name]
        kwargs.setdefault("theme", self.brand.table_theme or _table_theme(self.brand))
        if not self.has_data():
            self.set_axis_off()
        return mtk.table(cellText, self, *args, **kwargs)


class Figure(mfk.Figure):
    """Figure in the design of a brand: subclass it to add or change methods."""

    brand: Brand

    def suptitle(self, t: _Content, **kwargs: Any) -> Any:
        """Set the title as `set_title` does; the brand decides on its position.

        Parameters
        ----------
        t : str or list
            Text of the title, or its parts as for `mplfigurekit.Figure.set_text`.
        **kwargs
            `~matplotlib.text.Text` properties. Those of the position, e.g. *x*, *y*
            and *loc*, are accepted and have no effect.
        """
        properties = {**(kwargs.pop("fontdict", None) or {}), **kwargs}
        for name in _POSITION:
            properties.pop(name, None)
        return self.set_title(t, **properties)

    def get_suptitle(self) -> str:
        """Return the title."""
        return self.get_text("title")


_POSITION = ("x", "y", "loc", "pad", "ha", "horizontalalignment", "va")
_POSITION += ("verticalalignment",)


@dataclasses.dataclass(frozen=True, kw_only=True, eq=False)
class Brand:
    """Design of a brand for charts and tables.

    Parameters
    ----------
    colors : mapping
        Colours by name. Three names have a role: ``"text"`` for texts, ``"muted"``
        for the subtitle and the notes, ``"grid"`` for the grid lines. The others are
        free.
    cycle : sequence of str
        Colours of the data series, in order: names from *colors*, or any colour of
        matplotlib.
    font : str
        Name of the font family.
    font_files : sequence of path-like
        Font files to register, for a font that is not installed.
    font_sizes : mapping
        Sizes in points for ``"title"``, ``"subtitle"``, ``"body"`` and ``"note"``.
    figure_sizes_mm : mapping
        Width and height by name, in mm. The first one is the size of a figure
        without a given size.
    source : str or list
        Format string of the source line, with ``{}`` for the source. It can have parts,
        e.g. ``[("Source:", {"fontweight": "bold"}), " {}"]``.
    header, footer : list, optional
        Rows from top to bottom, as for `mplfigurekit.Theme`, e.g.
        ``[mfk.Text("title", weight="normal"), mfk.Row(["subtitle", "date"])]``. If
        None, title and subtitle, and footnote and source, with the logo at their right.
    body : item
        The axes with what is beside them, as for `mplfigurekit.Theme`, e.g.
        ``mfk.Row([mfk.Col(["title", "subtitle"], width=3), "axes"])``.
    panel : list, optional
        Rows around each single axes, as for `mplfigurekit.Theme`, e.g.
        ``["title", "axes", "legend"]``: ``ax.set_title`` and ``ax.legend`` fill them.
        If None, an axes has the title and the legend of matplotlib. The title has the
        look of the ``axes.title*`` of *rc* in both.
    within : {"figure", "axes", "labels"}
        What the rows of the header and the footer are between: the margins of the
        figure, the edges of the axes, or those of the axes with their labels.
    legend : mapping
        `~matplotlib.legend.Legend` properties for each legend, e.g.
        ``{"fontsize": 8, "labelcolor": "linecolor"}``. They win over the ``legend.*``
        of *rc*.
    spacing : mapping
        Distances in points for ``"margin"``, ``"gap"``, ``"column_gap"``, ``"pad"``
        and ``"panel_pad"``, as for `mplfigurekit.Theme`.
    align_axes : bool
        If True, the axes keep the side margins of the header too. It needs the
        constrained or the tight layout.
    wrap : bool
        If True, a long title, subtitle, footnote or source breaks into lines, and so
        do the texts of *panel*.
    logo : path-like or array, optional
        Image for one corner of each figure, e.g. a PNG file with a transparent
        background. matplotlib cannot read SVG. ``fig.set_logo(None)`` removes it from
        one figure.
    logo_height_mm : float
        Height of the logo, in mm.
    logo_corner : {"upper right", "lower right"}
        Corner of the logo. Without effect if *header* or *footer* has the item
        ``"logo"``.
    table_theme : mpltablekit.Theme, optional
        Look of tables. If None, a theme in the colours and fonts of the brand.
    axes_class, figure_class : type
        Subclasses of `Axes` and `Figure`, for more than values.
    rc : mapping
        Further rcParams; each wins over the other values, except *legend*.
    scale : float
        Factor for all of the above that is a size, except the figure size: fonts,
        distances, lines, markers and the logo. A *table_theme* keeps its sizes.
    """

    colors: Mapping[str, str]
    cycle: Sequence[str]
    font: str = "DejaVu Sans"
    font_files: Sequence[str | Path] = ()
    font_sizes: Mapping[str, float] = dataclasses.field(default_factory=dict)
    figure_sizes_mm: Mapping[str, tuple[float, float]] = dataclasses.field(
        default_factory=lambda: {"default": (160, 100)}
    )
    source: _Content = "Source: {}"
    header: Sequence[Any] | None = None
    footer: Sequence[Any] | None = None
    body: Any = "axes"
    panel: Sequence[Any] | None = None
    within: Literal["figure", "axes", "labels"] = "figure"
    legend: Mapping[str, Any] = dataclasses.field(default_factory=dict)
    spacing: Mapping[str, Any] = dataclasses.field(default_factory=dict)
    align_axes: bool = False
    wrap: bool = False
    logo: Any = None
    logo_height_mm: float = 7
    logo_corner: Literal["upper right", "lower right"] = "upper right"
    table_theme: mpltablekit.Theme | None = None
    axes_class: type[Axes] = Axes
    figure_class: type[Figure] = Figure
    rc: Mapping[str, Any] = dataclasses.field(default_factory=dict)
    scale: float = 1

    def __post_init__(self) -> None:
        """Check the values, so that a typo shows here and not in a chart."""
        for name, color in self.colors.items():
            if not is_color_like(color):
                raise ValueError(f"colors[{name!r}] is not a colour: {color!r}")
        for color in self.cycle:
            if color not in self.colors and not is_color_like(color):
                raise ValueError(f"cycle: {color!r} is neither in colors nor a colour")
        if unknown := set(self.font_sizes) - set(_FONT_SIZES):
            raise ValueError(
                f"font_sizes: unknown {sorted(unknown)}; known: {list(_FONT_SIZES)}"
            )
        if unknown := set(self.spacing) - set(_SPACING):
            raise ValueError(
                f"spacing: unknown {sorted(unknown)}; known: {list(_SPACING)}"
            )
        if not self.figure_sizes_mm:
            raise ValueError("figure_sizes_mm needs at least one size")
        if not issubclass(self.axes_class, Axes):
            raise TypeError("axes_class must be a subclass of mpl_brandpacker.Axes")
        if not issubclass(self.figure_class, Figure):
            raise TypeError("figure_class must be a subclass of mpl_brandpacker.Figure")
        if unknown := set(self.rc) - set(mpl.rcParams):
            raise KeyError(f"rc: not in rcParams: {sorted(unknown)}")
        for file in self.font_files:
            font_manager.fontManager.addfont(file)
        if not self.scale > 0:
            raise ValueError(f"scale must be positive, not {self.scale!r}")
        _ = self.theme  # reads the logo and checks the rows

    @functools.cached_property
    def rcparams(self) -> dict[str, Any]:
        """The design as matplotlib's rcParams."""
        rcparams = dict(self._unscaled)
        if self.scale != 1:
            for name in _SIZES:
                size = rcparams.get(name, mpl.rcParamsDefault[name])
                if not isinstance(size, str):  # "large" follows font.size
                    rcparams[name] = size * self.scale
        return rcparams

    @functools.cached_property
    def _unscaled(self) -> dict[str, Any]:
        """The rcParams before `scale`."""
        body = self._font_size("body")
        text, grid = self._role("text"), self._role("grid")
        colors = [self.colors.get(color, color) for color in self.cycle]
        rcparams = {
            "axes.prop_cycle": cycler(color=colors),
            "font.family": [self.font, "DejaVu Sans"],
            "font.size": body,
            "axes.titlesize": body,
            "axes.titleweight": "bold",
            "axes.titlelocation": "left",
            "axes.labelsize": body,
            "xtick.labelsize": body,
            "ytick.labelsize": body,
            "legend.fontsize": body,
            "legend.frameon": False,
            "text.color": text,
            "axes.titlecolor": text,
            "axes.labelcolor": text,
            "xtick.color": text,
            "ytick.color": text,
            "axes.edgecolor": text,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.spines.left": False,
            "axes.spines.bottom": True,
            "ytick.left": False,
            "axes.grid": True,
            "axes.grid.axis": "y",
            "axes.axisbelow": True,
            "grid.color": grid,
            "grid.linewidth": 0.8,
            "figure.figsize": self.figsize(next(iter(self.figure_sizes_mm))),
            **self.rc,
        }
        return rcparams

    @functools.cached_property
    def theme(self) -> mfk.Theme:
        """The look of the figure around its axes."""
        theme = mfk.Theme(
            title=self._look("title"),
            subtitle=self._look("subtitle"),
            footnote=self._look("footnote"),
            source=self._look("source"),
            text=self._look("note"),
            header=self.header,
            footer=self.footer,
            body=self.body,
            panel=self.panel,
            panel_title=self._panel_title,
            within=self.within,
            legend=self.legend,
            **cast("Any", self.spacing),
            align_axes=self.align_axes,
            source_format=self.source,
            logo=self._logo,
            logo_height=self.logo_height_mm / _MM_PER_INCH * 72,
            logo_corner=self.logo_corner,
        )
        # a size with a name, e.g. "small", is relative to the body of the brand
        with mpl.rc_context({"font.size": self._unscaled["font.size"]}):
            return theme.scaled(self.scale)

    def figsize(self, name: str) -> tuple[float, float]:
        """Return the figure size *name* in inches, for *figsize* of matplotlib."""
        if name not in self.figure_sizes_mm:
            known = ", ".join(self.figure_sizes_mm)
            raise KeyError(f"no figure size {name!r}; there are: {known}")
        width, height = self.figure_sizes_mm[name]
        return width / _MM_PER_INCH, height / _MM_PER_INCH

    def scaled(self, factor: float) -> Brand:
        """Return the brand with all but the figure size times *factor*, e.g. for slides.

        Fonts, distances, lines, markers and the logo grow, as `scale` says.
        """
        return dataclasses.replace(self, scale=self.scale * factor)

    def pyplot(self) -> ModuleType:
        """Return a copy of matplotlib.pyplot that makes figures of this brand.

        It has ``title``, ``subtitle``, ``footnote`` and ``source`` for the header and
        the footer, and ``table`` for a DataFrame. matplotlib.pyplot itself keeps its
        functions, but shares the rcParams: colours and fonts reach its plots too.
        """
        return _activation.make_pyplot(self)

    def activate(self) -> None:
        """Brand every figure that matplotlib.pyplot makes from now on.

        So plots of pandas, seaborn and other tools, and of code that knows nothing of
        the brand, get its design. ``plt.title`` stays the title of the axes, as
        ``ax.set_title``; ``plt.suptitle`` is the title of the figure.
        """
        _activation.activate(self)

    def deactivate(self) -> None:
        """Undo `activate` and restore the rcParams, also after `pyplot`.

        Existing figures stay as they are. Without effect if another brand is active.
        """
        _activation.deactivate(self)

    def apply[T: matplotlib.figure.Figure | matplotlib.axes.Axes](self, obj: T) -> T:
        """Give an existing figure the design, e.g. one made by another tool.

        It gets the header and footer, the fonts, the axis lines and the grid. Data
        that is drawn already keeps its colours; use `activate` before for these.

        Parameters
        ----------
        obj : Figure or Axes
            Figure, or an axes whose whole figure is meant. It is changed in place.

        Returns
        -------
        Figure or Axes
            *obj* itself.
        """
        fig = cast("Any", obj).get_figure(root=True)
        # Texts whose font somebody chose keep it.
        others = [mpl.rcParamsDefault["font.family"], mpl.rcParams["font.family"]]
        if (previous := getattr(fig, "brand", None)) is not None:
            others.append(previous.rcparams["font.family"])
        fig.brand = self
        fig.theme = self.theme
        fig.axes_class = self.axes_class
        mfk.apply(fig, self.figure_class)
        for text in fig.findobj(Text):
            if text.get_fontfamily() in others:
                text.set_fontfamily(self.rcparams["font.family"])
        return obj

    @functools.cached_property
    def _logo(self) -> Any:
        """The logo as an array, so that each figure does not read the file."""
        if self.logo is None or hasattr(self.logo, "shape"):
            return self.logo
        try:
            return imread(self.logo)
        except UnidentifiedImageError as err:
            msg = f"logo: {self.logo} is not an image such as PNG or JPEG"
            raise ValueError(msg) from err

    def _look(self, name: str) -> dict[str, Any]:
        """Return the properties of a text in the header or the footer."""
        return {
            "fontsize": self._font_size(name if name in _FONT_SIZES else "note"),
            "color": self._role("text" if name == "title" else "muted"),
            "fontfamily": self.rcparams["font.family"],
            "wrap": self.wrap,
        }

    @property
    def _panel_title(self) -> dict[str, Any]:
        """The look of the title of an axes, as without a *panel*."""
        rc = self._unscaled
        color = rc["axes.titlecolor"]
        look = {
            "fontsize": rc["axes.titlesize"],
            "fontweight": rc["axes.titleweight"],
            "color": rc["text.color"] if color == "auto" else color,
            "fontfamily": rc["font.family"],
            "wrap": self.wrap,
        }
        return look

    def _font_size(self, name: str) -> float:
        return self.font_sizes.get(name, _FONT_SIZES[name])

    def _role(self, name: str) -> str:
        return self.colors.get(name, _ROLES[name])


def _table_theme(brand: Brand) -> mpltablekit.Theme:
    """Return a table theme in the colours and fonts of *brand*."""
    import mpltablekit as mtk

    primary = brand.rcparams["axes.prop_cycle"].by_key()["color"][0]
    text, muted = brand.rcparams["text.color"], brand._role("muted")

    def style(t: mpltablekit.Table) -> None:
        header = t.cells[: t.spec.n_header, :]
        header.set(facecolor=primary, color="white", fontweight="bold", height=1.6)
        rows = t.rows[:]
        rows.set(edgecolor=muted, linewidth=0.5 * brand.scale, visible_edges="B")
        rows.set(color=text, height=1.5)

    theme = mtk.Theme(
        header=mtk.HeaderStyle(header_rule=False),
        na_rep="\N{EN DASH}",
        fontsize=brand.rcparams["font.size"],
        format_numbers=True,
        align_by_type=True,
        index_names=True,
        style=style,
    )
    return theme
