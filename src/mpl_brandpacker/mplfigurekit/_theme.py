"""Look of the header and the footer."""

import itertools
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any, Literal

from . import _rows

_DEFAULTS: dict[str, dict[str, Any]] = {
    "title": {"fontsize": 13, "fontweight": "bold", "color": "0.1"},
    "subtitle": {"fontsize": 10, "color": "0.35"},
    "footnote": {"fontsize": 8, "color": "0.35"},
    "source": {"fontsize": 8, "color": "0.35"},
}


@dataclass(frozen=True)
class Theme:
    """Look of the header and the footer of a `Figure`.

    Parameters
    ----------
    title, subtitle, footnote, source : mapping
        `~matplotlib.text.Text` properties. A property that is not given keeps the
        value of the default theme. With ``{"wrap": True}``, a long text breaks into
        lines.
    source_format : str
        Format string of the source line, with ``{}`` for the source.
    texts : mapping
        `~matplotlib.text.Text` properties of further texts by name, e.g.
        ``{"date": {"color": "red"}}``. `Figure.set_text` sets such a text.
    header, footer : list, optional
        Rows from top to bottom: names of texts, ``"logo"``, ``"legend"``, `Row`,
        `Line`. What a figure does not have takes no room. If None, the title and the
        subtitle, and the footnote and the source, with the logo at their right.
    margin : float or (left, bottom, right, top)
        Distance of the header and the footer from the edges of the figure, in points.
    gap : float
        Distance between two rows, in points.
    column_gap : float
        Least distance between two items of a row, in points.
    pad : float or (header, footer)
        Distance to the axes with their labels, in points.
    align_axes : bool
        If True, the axes with their labels keep the left and the right margin too. It
        needs the constrained or the tight layout, and a header or a footer.
    logo : path-like or array, optional
        Image for one corner, e.g. a PNG file, or an array as `matplotlib.pyplot.imread`
        returns it.
    logo_height : float
        Height of the logo, in points. Its width follows.
    logo_corner : {"upper right", "lower right"}
        Whether the logo is in the header or in the footer. Without effect if *header*
        or *footer* has it.
    """

    title: Mapping[str, Any] = field(default_factory=dict)
    subtitle: Mapping[str, Any] = field(default_factory=dict)
    footnote: Mapping[str, Any] = field(default_factory=dict)
    source: Mapping[str, Any] = field(default_factory=dict)
    source_format: str = "Source: {}"
    texts: Mapping[str, Mapping[str, Any]] = field(default_factory=dict)
    header: Sequence[Any] | None = None
    footer: Sequence[Any] | None = None
    margin: float | tuple[float, float, float, float] = 10
    gap: float = 3
    column_gap: float = 8
    pad: float | tuple[float, float] = 8
    align_axes: bool = False
    logo: Any = None
    logo_height: float = 20
    logo_corner: Literal["upper right", "lower right"] = "upper right"

    def __post_init__(self) -> None:
        """Check the values, so that a typo shows here and not in a chart."""
        if self.logo_corner not in ("upper right", "lower right"):
            raise ValueError(
                f"logo_corner: {self.logo_corner!r}; use 'upper right' or 'lower right'"
            )
        if len(self.margins) != 4:
            raise ValueError("margin: use a number or (left, bottom, right, top)")
        if len(self.pads) != 2:
            raise ValueError("pad: use a number or (header, footer)")
        if known := set(_DEFAULTS) & set(self.texts):
            raise ValueError(f"texts: {sorted(known)} have arguments of their own")
        names = self.names
        if twice := {name for name in names if names.count(name) > 1}:
            raise ValueError(f"header, footer: {sorted(twice)} more than once")
        if self.logo is not None and "logo" not in names:
            raise ValueError("header, footer: there is a logo, but no item 'logo'")

    @property
    def margins(self) -> tuple[float, ...]:
        """The margins as (left, bottom, right, top)."""
        margin = self.margin
        return (margin,) * 4 if isinstance(margin, int | float) else tuple(margin)

    @property
    def pads(self) -> tuple[float, ...]:
        """The distances to the axes as (header, footer)."""
        return (self.pad,) * 2 if isinstance(self.pad, int | float) else tuple(self.pad)

    @property
    def names(self) -> list[str]:
        """The names of all items in the header and the footer."""
        rows = (self.get_rows("header"), self.get_rows("footer"))
        return list(itertools.chain(*map(_rows.get_names, rows)))

    def get_rows(self, band: Literal["header", "footer"]) -> Sequence[Any]:
        """Return the rows of the header or the footer."""
        given = {"header": self.header, "footer": self.footer}
        if (rows := given[band]) is not None:
            if isinstance(rows, str):
                raise TypeError(f"{band}: use a list, not {rows!r}")
            return rows
        texts = {"header": ["title", "subtitle"], "footer": ["footnote", "source"]}
        others = [rows for rows in given.values() if rows is not None]
        above = self.logo_corner == "upper right"
        if above != (band == "header") or "logo" in _rows.get_names(others):
            return texts[band]
        align = "top" if above else "bottom"
        return [_rows.Row(texts[band], right="logo", align=align)]

    def text_properties(self, name: str) -> dict[str, Any]:
        """Return the properties of the text *name*, e.g. ``"title"``."""
        if name in _DEFAULTS:
            return {**_DEFAULTS[name], **getattr(self, name)}
        return {**_DEFAULTS["footnote"], **self.texts.get(name, {})}
