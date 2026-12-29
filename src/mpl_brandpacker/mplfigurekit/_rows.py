"""Rows of the header and the footer: what they hold, and where it goes.

Each item is measured first, then placed, both at each draw. A row takes the room that
its items need. What is only drawn on a transform takes none.
"""

from __future__ import annotations

import dataclasses
import itertools
import math
import warnings
from collections.abc import Iterator, Sequence
from typing import TYPE_CHECKING, Any, Literal, cast

import matplotlib.text
from matplotlib import cbook
from matplotlib.font_manager import FontProperties
from matplotlib.legend import Legend
from matplotlib.lines import Line2D
from matplotlib.offsetbox import VPacker
from matplotlib.transforms import (
    Bbox,
    BboxTransformFrom,
    BboxTransformTo,
    IdentityTransform,
    Transform,
)

from . import _artists

if TYPE_CHECKING:
    from matplotlib.backend_bases import RendererBase
    from matplotlib.figure import Figure

    from ._theme import Theme


class Text:
    """Text of the header or the footer, with its look.

    Its name alone, e.g. ``"date"``, is the same with the look of the theme.

    Parameters
    ----------
    name : str
        ``"title"``, ``"subtitle"``, ``"footnote"``, ``"source"``, or a name of your own
        that `Figure.set_text` takes.
    **properties
        `~matplotlib.text.Text` properties; each wins over the theme.
    """

    def __init__(self, name: str, /, **properties: Any) -> None:
        if name in ("logo", "legend"):
            raise ValueError(f"{name!r} is not a text; use its name alone")
        self.name = name
        # one name per property, since "size" and "fontsize" are the same
        self.properties = cbook.normalize_kwargs(properties, matplotlib.text.Text)
        for key in self.properties:
            if key != "fontproperties" and not hasattr(
                matplotlib.text.Text, f"set_{key}"
            ):
                raise ValueError(f"{name}: a text has no property {key!r}")

    def __repr__(self) -> str:
        """Return the call that makes it."""
        parts = [repr(self.name), *(f"{k}={v!r}" for k, v in self.properties.items())]
        return f"Text({', '.join(parts)})"


@dataclasses.dataclass(frozen=True)
class Row:
    """Items side by side in the header or the footer.

    An item is the name of a text or a `Text`, ``"logo"``, ``"legend"``, a `Line`, or a
    list of these, which are then above each other. If the items are too wide together, the
    widest ones get less room: a text with ``wrap=True`` and a legend break into lines.

    Parameters
    ----------
    left, center, right : str, Text, Line or list, optional
        Items of the row.
    gap : float, optional
        Distance to the row above, in points. If None, that of the theme.
    align : {"baseline", "top", "center", "bottom"}
        Vertical alignment of the items. The baseline is that of the last line.
    """

    left: Any = None
    center: Any = None
    right: Any = None
    _: dataclasses.KW_ONLY
    gap: float | None = None
    align: Literal["baseline", "top", "center", "bottom"] = "baseline"

    def __post_init__(self) -> None:
        """Check the alignment, so that a typo shows here and not in a chart."""
        known = ("baseline", "top", "center", "bottom")
        if self.align not in known:
            raise ValueError(f"align: {self.align!r}; use one of {known}")

    @property
    def items(self) -> tuple[Any, Any, Any]:
        """The items from left to right."""
        return self.left, self.center, self.right


@dataclasses.dataclass(frozen=True)
class Line:
    """Horizontal line in the header or the footer.

    Parameters
    ----------
    linewidth : float
        Thickness, in points.
    length : float, optional
        Length in points. If None, as long as there is room.
    color : color
        Colour of the line.
    gap : float, optional
        Distance to the row above, in points. If None, that of the theme.
    """

    linewidth: float = 0.8
    length: float | None = None
    color: Any = "black"
    gap: float | None = None


class Place:
    """Place of an item in the header or the footer.

    Attributes
    ----------
    transform : Transform
        Transform from the item to the figure, for artists that are drawn on it: (0, 0)
        is its lower left corner and (1, 1) its upper right one. It follows each draw.
    """

    def __init__(self, fig: Figure) -> None:
        # in fractions of the figure, so that it is right for another dpi or a crop
        self._box = Bbox([[0, 0], [0, 0]])
        self.transform: Transform = BboxTransformTo(self._box) + fig.transFigure

    def _set(self, box: Bbox, whole: Bbox) -> None:
        """Set the place to *box*, in pixels as the figure *whole*."""
        self._box.set(box.transformed(BboxTransformFrom(whole)))


class Band(Place):
    """Place of the whole header or footer, over the full width of the figure.

    ``band["title"]`` is the `Place` of the title.
    """

    def __init__(self, fig: Figure) -> None:
        super().__init__(fig)
        self._fig = fig
        self._names: list[str] = []
        self._places: dict[str, Place] = {}

    def __getitem__(self, name: str) -> Place:
        """Return the place of the item *name*."""
        if name not in self._names:
            raise KeyError(f"no item {name!r} here; there are: {self._names}")
        return self._get_place(name)

    def _get_place(self, name: str) -> Place:
        if name not in self._places:
            self._places[name] = Place(self._fig)
        return self._places[name]


def get_items(rows: Any) -> Iterator[str | Text]:
    """Yield the names and texts in *rows*; raise a TypeError for what is no item."""
    if isinstance(rows, str | Text):
        yield rows
    elif isinstance(rows, Row):
        for item in rows.items:
            if item is not None:
                yield from get_items(item)
    elif isinstance(rows, Sequence):
        for row in rows:
            yield from get_items(row)
    elif not isinstance(rows, Line):
        raise TypeError(
            f"{rows!r} is not a name, a Text, a Row, a Line or a list of these"
        )


def get_names(rows: Any) -> Iterator[str]:
    """Yield the names of the items in *rows*."""
    for item in get_items(rows):
        yield item if isinstance(item, str) else item.name


def scale(item: Any, factor: float) -> Any:
    """Return *item* with all its sizes and distances times *factor*."""
    if isinstance(item, Text):
        return Text(item.name, **scale_font(item.properties, factor))
    if isinstance(item, Row):
        left, center, right = (scale(part, factor) for part in item.items)
        gap = None if item.gap is None else item.gap * factor
        return dataclasses.replace(item, left=left, center=center, right=right, gap=gap)
    if isinstance(item, Line):
        sizes = {name: getattr(item, name) for name in ("linewidth", "length", "gap")}
        return dataclasses.replace(
            item, **{k: v * factor for k, v in sizes.items() if v is not None}
        )
    if item is None or isinstance(item, str):
        return item
    return [scale(row, factor) for row in item]


def scale_font(properties: Any, factor: float) -> dict[str, Any]:
    """Return text *properties* with the font size, if there is one, times *factor*."""
    scaled = cbook.normalize_kwargs(dict(properties), matplotlib.text.Text)
    if "fontsize" in scaled:
        size = FontProperties(size=scaled["fontsize"]).get_size_in_points()
        scaled["fontsize"] = size * factor
    return scaled


def place(
    fig: Figure,
    at_top: bool,
    items: dict[str, Any],
    lines: Iterator[Line2D],
    band: Band,
    theme: Theme,
    renderer: RendererBase,
) -> float:
    """Place the header or the footer; return the height it takes of the figure."""
    rows = theme.get_rows("header" if at_top else "footer")
    placer = _Placer(fig, items, lines, band, theme, renderer)
    height = placer.run(rows, at_top)
    if placer.too_wide:
        warnings.warn(
            f"No room for the full width of {sorted(placer.too_wide)}. Use wrap=True "
            "for a text, a smaller size or a wider figure.",
            stacklevel=2,
        )
    return height


@dataclasses.dataclass
class _Size:
    """Size of an item in pixels; *above* is the height above its baseline."""

    width: float = 0
    height: float = 0
    above: float = 0


class _Placer:
    """Measures and places the rows of one band at one draw, in pixels."""

    def __init__(
        self,
        fig: Figure,
        items: dict[str, Any],
        lines: Iterator[Line2D],
        band: Band,
        theme: Theme,
        renderer: RendererBase,
    ) -> None:
        self.fig, self.items, self.lines = fig, items, lines
        self.band, self.theme, self.renderer = band, theme, renderer
        self.point = fig.dpi / 72
        self.whole = _artists.whole_figure(fig)
        self.too_wide: set[str] = set()

    def run(self, rows: Any, at_top: bool) -> float:
        whole = self.whole
        edge = whole.y1 if at_top else whole.y0
        for part in (self.band, *self.band._places.values()):
            part._set(Bbox([[whole.x0, edge], [whole.x1, edge]]), whole)
        if not any(name in self.items for name in get_names(rows)):
            return 0
        left, bottom, right, top = (m * self.point for m in self.theme.margins)
        pad = self.theme.pads[0 if at_top else 1] * self.point
        above, below = (top, pad) if at_top else (pad, bottom)
        width = max(whole.width - left - right, 0)
        height = above + self.measure(rows, width).height + below
        y1 = whole.y1 if at_top else whole.y0 + height
        self.band._set(Bbox([[whole.x0, y1 - height], [whole.x1, y1]]), whole)
        self.place(rows, whole.x0 + left, y1 - above, width, 0, whole.x1)
        return height / whole.height

    # --- measuring -----------------------------------------------------------

    def measure(self, item: Any, width: float) -> _Size:
        """Return the size of *item* if it has *width*; it can be wider than that."""
        if isinstance(item, Line):
            length = width if item.length is None else item.length * self.point
            thickness = item.linewidth * self.point
            return _Size(length, thickness, thickness)
        if isinstance(item, Row):
            return self.measure_row(item, width)
        if isinstance(item, str):
            return self.measure_artist(self.items.get(item), width)
        if isinstance(item, Text):
            return self.measure(item.name, width)
        if item is None:
            return _Size()
        rows = self.get_stack(item, width)
        if not rows:
            return _Size()
        height = sum(gap + size.height for _, gap, size in rows)
        last = rows[-1][-1]
        width = max(size.width for *_, size in rows)
        return _Size(width, height, height - last.height + last.above)

    def measure_row(self, row: Row, width: float) -> _Size:
        sizes = [
            self.measure(item, room)
            for item, room in zip(row.items, self.share(row, width), strict=True)
        ]
        gaps = self.column_gap * max(sum(size.width > 0 for size in sizes) - 1, 0)
        height = above = max(size.height for size in sizes)
        if row.align == "baseline":
            above = max(size.above for size in sizes)
            height = above + max(size.height - size.above for size in sizes)
        return _Size(sum(size.width for size in sizes) + gaps, height, above)

    def measure_artist(self, artist: Any, width: float) -> _Size:
        if artist is None:
            return _Size()
        if isinstance(artist, _artists.Logo):
            height = artist.height * self.point
            return _Size(artist.width * self.point, height, height)
        if isinstance(artist, Legend):
            _fit_columns(artist, width, self.renderer)
            box = artist.get_window_extent(self.renderer)
            return _Size(box.width, box.height, box.height)
        artist.set(position=(0, 0), verticalalignment="baseline")
        # matplotlib would also break a text that just fits
        artist.line_width = math.inf
        box = artist.get_window_extent(self.renderer)
        if box.width > width + 0.01:
            artist.line_width = width / self.point
            box = artist.get_window_extent(self.renderer)
        above = min(max(box.y1 - self.whole.y0, 0), box.height)
        return _Size(box.width, box.height, above)

    def get_stack(self, rows: Any, width: float) -> list[tuple[Any, float, _Size]]:
        """Return the rows that hold something, each with the gap above it."""
        stack: list[tuple[Any, float, _Size]] = []
        for row in rows:
            size = self.measure(row, width)
            if not size.height:
                continue
            gap = getattr(row, "gap", None)
            gap = self.theme.gap if gap is None else gap
            stack.append((row, gap * self.point if stack else 0, size))
        return stack

    def share(self, row: Row, width: float) -> list[float]:
        """Return the room for each item of *row*.

        An item that needs less than an equal share gets what it needs, and the others
        share the rest.
        """
        needs = [self.measure(item, math.inf).width for item in row.items]
        rooms = [0.0] * len(needs)
        left = [i for i, need in enumerate(needs) if need]
        rest = width - self.column_gap * max(len(left) - 1, 0)
        while left:
            equal = max(rest / len(left), 0)
            settled = [i for i in left if needs[i] <= equal]
            if not settled:
                # a logo cannot get narrower, and a text only if it wraps
                least = {i: self.measure(row.items[i], equal).width for i in left}
                settled = [i for i in left if least[i] > equal + 1]
                needs = [least.get(i, need) for i, need in enumerate(needs)]
            for i in settled or left:
                rooms[i] = needs[i] if settled else equal
                rest -= rooms[i]
            left = [i for i in left if settled and i not in settled]
        return rooms

    @property
    def column_gap(self) -> float:
        return self.theme.column_gap * self.point

    # --- placing -------------------------------------------------------------

    def place(
        self, item: Any, x: float, y: float, width: float, side: float, limit: float
    ) -> None:
        """Place *item* with its top at *y*, between *x* and *x* + *width*.

        *side* is 0 for the left, 0.5 for the centre and 1 for the right, and *limit*
        where the next item or the edge of the figure is.
        """
        if isinstance(item, Text):
            item = item.name
        size = self.measure(item, width)
        if isinstance(item, Row):
            self.place_row(item, x, y, width, size, limit)
        elif isinstance(item, Line):
            x += (width - size.width) * side
            line = next(self.lines)
            middle = y - size.height / 2
            line.set_data([x, x + size.width], [middle, middle])
            line.set(linewidth=item.linewidth, color=item.color, visible=True)
        elif isinstance(item, str):
            if (artist := self.items.get(item)) is not None:
                x += (width - size.width) * side
                self.place_artist(item, artist, x, y, size, side)
                if x + size.width > limit + 1 or x < self.whole.x0 - 1:
                    self.too_wide.add(item)
        elif item is not None:
            for row, gap, row_size in self.get_stack(item, width):
                y -= gap
                self.place(row, x, y, width, side, limit)
                y -= row_size.height

    def place_row(
        self, row: Row, x: float, y: float, width: float, size: _Size, limit: float
    ) -> None:
        rooms = self.share(row, width)
        sizes = [
            self.measure(item, room)
            for item, room in zip(row.items, rooms, strict=True)
        ]
        left, center, right = (s.width for s in sizes)
        gap = self.column_gap
        # the middle of the row, unless the left or the right item is in the way
        middle = min((width - center) / 2, width - right - gap * bool(right) - center)
        middle = max(middle, left + gap if left else 0)
        starts = (0, middle, width - right)
        limits = [limit] * 3
        filled = [i for i, s in enumerate(sizes) if s.width]
        for one, following in itertools.pairwise(filled):
            limits[one] = x + starts[following]
        for i in filled:
            spare = size.height - sizes[i].height
            down = {
                "baseline": size.above - sizes[i].above,
                "top": 0,
                "center": spare / 2,
                "bottom": spare,
            }[row.align]
            # the room it was measured with: another width could break lines elsewhere
            side = i / 2
            start = x + starts[i] - (rooms[i] - sizes[i].width) * side
            self.place(row.items[i], start, y - down, rooms[i], side, limits[i])

    def place_artist(
        self, name: str, artist: Any, x: float, y: float, size: _Size, side: float
    ) -> None:
        box = Bbox([[x, y - size.height], [x + size.width, y]])
        self.band._get_place(name)._set(box, self.whole)
        if isinstance(artist, matplotlib.text.Text):
            artist.set_horizontalalignment(("left", "center", "right")[int(side * 2)])
            now = artist.get_window_extent(self.renderer)
            artist.set_position(
                ((x - now.x0) / self.whole.width, (y - now.y1) / self.whole.height)
            )
        elif isinstance(artist, Legend):
            artist.set_bbox_to_anchor((x, y), IdentityTransform())  # type: ignore[arg-type]
        else:
            artist.box = box


def _fit_columns(legend: Any, width: float, renderer: RendererBase) -> None:
    """Give *legend* the most columns that fit into *width*, unless the user has."""
    if not legend._mfk_free_columns:
        return
    box = legend._legend_handle_box
    columns = box.get_children()
    entries = [entry for column in columns for entry in column.get_children()]
    for number in range(len(entries), 0, -1):
        if len(box.get_children()) != number:
            # the first columns get one entry more, as in matplotlib
            sizes = [
                len(entries) // number + (i < len(entries) % number)
                for i in range(number)
            ]
            ends = list(itertools.accumulate(sizes, initial=0))
            box._children = [
                VPacker(
                    pad=0,
                    sep=columns[0].sep,
                    align=columns[0].align,
                    children=entries[start:end],
                )
                for start, end in itertools.pairwise(ends)
            ]
            box.set_figure(legend.get_figure(root=False))
        if legend.get_window_extent(renderer).width <= width:
            return


def get_lines(fig: Any) -> Iterator[Line2D]:
    """Yield the lines of *fig* for its rows, and make further ones."""
    lines = fig.__dict__.setdefault("_mfk_lines", [])
    for number in itertools.count():
        if number == len(lines):
            line = Line2D([], [], solid_capstyle="butt")
            line.set_transform(IdentityTransform())
            lines.append(fig.add_artist(line))
        yield cast("Line2D", lines[number])
