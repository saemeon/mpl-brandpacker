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


_TWELVE = 12
_SIDES = {"left": 0, "center": 0.5, "right": 1}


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
class Col:
    """Column of a `Row`: one item, or several above each other.

    Parameters
    ----------
    children : item or list of items
        An item is the name of a text or a `Text`, ``"logo"``, ``"legend"``, a `Line` or
        a `Row`. Without children, the column is a space of its *width*.
    width : float, optional
        Twelfths of the row, e.g. 6 for its half. If None, the columns without a width
        share the rest equally, and one that needs more gets it if the others do not
        need it.
    align : {"left", "center", "right"}
        Horizontal place of the children in the column.
    """

    children: Any = ()
    _: dataclasses.KW_ONLY
    width: float | None = None
    align: Literal["left", "center", "right"] = "left"

    def __post_init__(self) -> None:
        """Check the values, so that a typo shows here and not in a chart."""
        if self.align not in _SIDES:
            raise ValueError(f"align: {self.align!r}; use one of {tuple(_SIDES)}")
        if self.width is not None and not 0 < self.width <= _TWELVE:
            raise ValueError(f"width: {self.width!r}; use twelfths of the row, 1 to 12")


@dataclasses.dataclass(frozen=True)
class Row:
    """Columns side by side in the header or the footer.

    ``Row(["title", Col("date", align="right")])`` has the title at the left and the date
    at the right. If the columns are too wide together, the widest ones get less room: a
    text with ``wrap=True`` and a legend break into lines.

    Parameters
    ----------
    children : item or list of items
        Each is a `Col`, or what a column can hold; a list in the list is a column.
        Columns with a *width* have the same place in each row. One without a width takes
        no room if the figure does not have its children.
    gap : float, optional
        Distance to the row above, in points. If None, that of the theme.
    va : {"baseline", "top", "center", "bottom"}
        Vertical alignment of the columns. The baseline is that of the last line.
    """

    children: Any
    _: dataclasses.KW_ONLY
    gap: float | None = None
    va: Literal["baseline", "top", "center", "bottom"] = "baseline"

    def __post_init__(self) -> None:
        """Check the values, so that a typo shows here and not in a chart."""
        known = ("baseline", "top", "center", "bottom")
        if self.va not in known:
            raise ValueError(f"va: {self.va!r}; use one of {known}")
        widths = [col.width for col in self.cols]
        total = sum(width or 0 for width in widths)
        if total > _TWELVE or (total == _TWELVE and None in widths):
            raise ValueError(
                f"width: the columns have {widths}; together, they have 12 twelfths"
            )

    @property
    def cols(self) -> tuple[Col, ...]:
        """The children, each as a `Col`."""
        one = isinstance(self.children, str | Text | Line | Row | Col)
        children = [self.children] if one else self.children
        return tuple(c if isinstance(c, Col) else Col(c) for c in children)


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
        for col in rows.cols:
            yield from get_items(col)
    elif isinstance(rows, Col):
        yield from get_items(rows.children)
    elif isinstance(rows, Sequence):
        for row in rows:
            yield from get_items(row)
    elif not isinstance(rows, Line):
        raise TypeError(
            f"{rows!r} is not a name, a Text, a Row, a Col, a Line or a list of these"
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
        gap = None if item.gap is None else item.gap * factor
        cols = [scale(col, factor) for col in item.cols]
        return dataclasses.replace(item, children=cols, gap=gap)
    if isinstance(item, Col):
        return dataclasses.replace(item, children=scale(item.children, factor))
    if isinstance(item, Line):
        sizes = {name: getattr(item, name) for name in ("linewidth", "length", "gap")}
        return dataclasses.replace(
            item, **{k: v * factor for k, v in sizes.items() if v is not None}
        )
    if isinstance(item, str):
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
        limits = whole.x0, whole.x1
        self.place(rows, whole.x0 + left, y1 - above, width, 0, limits)
        return height / whole.height

    # --- measuring -----------------------------------------------------------

    def measure(self, item: Any, width: float) -> _Size:
        """Return the size of *item* if it has *width*; it can be wider than that.

        With an infinite *width*, it is the size without a line break.
        """
        if isinstance(item, Line):
            length = width if item.length is None else item.length * self.point
            length = length if math.isfinite(length) else 0  # it needs no room
            thickness = item.linewidth * self.point
            return _Size(length, thickness, thickness)
        if isinstance(item, Row):
            return self.measure_row(item, width)
        if isinstance(item, str):
            return self.measure_artist(self.items.get(item), width)
        if isinstance(item, Text):
            return self.measure(item.name, width)
        if isinstance(item, Col):
            return self.measure(item.children, width)
        rows = self.get_stack(item, width)
        if not rows:
            return _Size()
        height = sum(gap + size.height for _, gap, size in rows)
        last = rows[-1][-1]
        width = max(size.width for *_, size in rows)
        return _Size(width, height, height - last.height + last.above)

    def measure_row(self, row: Row, width: float) -> _Size:
        cols = row.cols
        if math.isfinite(width):
            rooms = [room for _, room in self.share(row, width)]
        else:
            rooms = [math.inf] * len(cols)
        sizes = [self.measure(col, room) for col, room in zip(cols, rooms, strict=True)]
        height = above = max((size.height for size in sizes), default=0)
        if row.va == "baseline" and height:
            above = max(size.above for size in sizes)
            height = above + max(size.height - size.above for size in sizes)
        if not math.isfinite(width):
            width = self.get_row_width(cols, sizes)
        return _Size(width, height, above)

    def get_row_width(self, cols: Sequence[Col], sizes: list[_Size]) -> float:
        """Return the width of a row in which each column has the width it needs."""
        gap = self.column_gap
        free = 1 - sum(col.width or 0 for col in cols) / _TWELVE
        pairs = list(zip(cols, sizes, strict=True))
        cells = [(s.width + gap) * _TWELVE / col.width for col, s in pairs if col.width]
        shared = sum(s.width + gap for col, s in pairs if not col.width and s.height)
        if shared:
            cells.append(shared / free)
        return max(max(cells, default=0) - gap, 0)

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

    def share(self, row: Row, width: float) -> list[tuple[float, float]]:
        """Return the start and the room of each column of *row*, in *width*."""
        cols, gap = row.cols, self.column_gap
        # a cell is a column and the gap behind it, so that equal widths have equal
        # places in each row, whatever the number of columns
        cells = [(col.width or 0) / _TWELVE * (width + gap) for col in cols]
        free = {
            i: size.width
            for i, col in enumerate(cols)
            if col.width is None and (size := self.measure(col, math.inf)).height
        }
        rest = width + gap - sum(cells) - gap * len(free)
        if sum(free.values()) <= rest:
            rooms = _fill(free, rest)
        else:
            rooms = self.shrink(cols, free, rest)
        for i, room in rooms.items():
            cells[i] = room + gap
        starts = itertools.accumulate(cells, initial=0)
        return [
            (start, max(cell - gap, 0))
            for start, cell in zip(starts, cells, strict=False)
        ]

    def shrink(
        self, cols: Sequence[Col], needs: dict[int, float], rest: float
    ) -> dict[int, float]:
        """Return the room of each column in *needs*, which need more than *rest*.

        A column that needs less than an equal share gets what it needs, and the others
        share what is left.
        """
        needs, rooms = dict(needs), {}
        while needs:
            equal = max(rest / len(needs), 0)
            settled = [i for i, need in needs.items() if need <= equal]
            if not settled:
                # a logo cannot get narrower, and a text only if it wraps
                needs = {i: self.measure(cols[i], equal).width for i in needs}
                settled = [i for i, need in needs.items() if need > equal + 1]
            for i in settled or list(needs):
                need = needs.pop(i)
                rooms[i] = min(need, max(rest, 0)) if settled else equal
                rest -= rooms[i]
        return rooms

    @property
    def column_gap(self) -> float:
        return self.theme.column_gap * self.point

    # --- placing -------------------------------------------------------------

    def place(
        self,
        item: Any,
        x: float,
        y: float,
        width: float,
        side: float,
        limits: tuple[float, float],
    ) -> None:
        """Place *item* with its top at *y*, between *x* and *x* + *width*.

        *side* is 0 for the left, 0.5 for the centre and 1 for the right, and *limits*
        are where the neighbours or the edges of the figure are.
        """
        if isinstance(item, Text):
            item = item.name
        if isinstance(item, Row):
            self.place_row(item, x, y, width, limits)
        elif isinstance(item, Col):
            self.place(item.children, x, y, width, _SIDES[item.align], limits)
        elif isinstance(item, Line):
            size = self.measure(item, width)
            x += (width - size.width) * side
            line = next(self.lines)
            middle = y - size.height / 2
            line.set_data([x, x + size.width], [middle, middle])
            line.set(linewidth=item.linewidth, color=item.color, visible=True)
        elif isinstance(item, str):
            if (artist := self.items.get(item)) is not None:
                size = self.measure(item, width)
                x += (width - size.width) * side
                self.place_artist(item, artist, x, y, size, side)
                if x < limits[0] - 1 or x + size.width > limits[1] + 1:
                    self.too_wide.add(item)
        else:
            for row, gap, size in self.get_stack(item, width):
                y -= gap
                self.place(row, x, y, width, side, limits)
                y -= size.height

    def place_row(
        self, row: Row, x: float, y: float, width: float, limits: tuple[float, float]
    ) -> None:
        size, gap = self.measure(row, width), self.column_gap
        cols = [
            (col, start, room, part)
            for col, (start, room) in zip(row.cols, self.share(row, width), strict=True)
            if (part := self.measure(col, room)).height
        ]
        for number, (col, start, room, part) in enumerate(cols):
            spare = size.height - part.height
            down = {
                "baseline": size.above - part.above,
                "top": 0,
                "center": spare / 2,
                "bottom": spare,
            }[row.va]
            low = limits[0] if number == 0 else x + start - gap
            high = limits[1] if number == len(cols) - 1 else x + start + room + gap
            self.place(col, x + start, y - down, room, 0, (low, high))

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


def _fill(needs: dict[int, float], rest: float) -> dict[int, float]:
    """Return equal rooms that fill *rest*, but none below its need."""
    rooms: dict[int, float] = {}
    for i, need in sorted(needs.items(), key=lambda pair: -pair[1]):
        rooms[i] = max(need, rest / (len(needs) - len(rooms)))
        rest -= rooms[i]
    return rooms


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
