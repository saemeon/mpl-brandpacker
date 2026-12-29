"""Place the header and the footer, and fit the rest of a figure between them.

All of it runs at each draw. So the order of the calls does not matter, and a changed
text, font or figure size is taken into account.
"""

from __future__ import annotations

import warnings
from typing import TYPE_CHECKING, Any, cast

from matplotlib import rcParams
from matplotlib.font_manager import FontProperties
from matplotlib.layout_engine import (
    ConstrainedLayoutEngine,
    PlaceHolderLayoutEngine,
    TightLayoutEngine,
)
from matplotlib.legend import Legend
from matplotlib.transforms import Affine2D, Bbox, TransformedBbox

from . import _adopt, _artists, _rows

if TYPE_CHECKING:
    from collections.abc import Sequence

    from matplotlib.axes import Axes
    from matplotlib.backend_bases import RendererBase
    from matplotlib.figure import Figure, SubFigure

    from ._theme import Theme

# Attribute of an axes, a subfigure or a layout engine: its box before the kit moved
# it, and the box that the kit gave it.
_BOXES = "_mfk_boxes"
# Attribute of a figure: transform from the room between header and footer to the figure.
_TO_ROOM = "_mfk_to_room"
# Attribute of a figure: room in which a layout engine of matplotlib placed the axes.
_ENGINE_ROOM = "_mfk_engine_room"
# Attribute of an item of the header: whether it is hidden for want of a place.
_HIDDEN = "_mfk_hidden"
_FULL = Bbox.unit()
_SAME = 1e-9


def update(
    fig: Figure,
    items: dict[str, Any],
    bands: tuple[_rows.Band, _rows.Band],
    theme: Theme,
    renderer: RendererBase,
) -> None:
    """Place the header and the footer with *items*, and fit the axes."""
    names = theme.names
    for name, artist in items.items():
        _show(name, artist, name in names)
    shown = {name: artist for name, artist in items.items() if artist.get_visible()}
    lines = _rows.get_lines(fig)
    for line in fig.__dict__.get("_mfk_lines", ()):
        line.set_visible(False)
    top, bottom = (
        _rows.place(fig, at_top, shown, lines, band, theme, renderer)
        for at_top, band in zip((True, False), bands, strict=True)
    )
    if top + bottom >= 1:
        warnings.warn(
            "The header and the footer leave no room for the axes. Make the figure "
            "higher or the texts smaller.",
            stacklevel=2,
        )
        return

    room = Bbox([[0, bottom], [1, 1 - top]])
    engine: Any = fig.get_layout_engine()
    if isinstance(engine, ConstrainedLayoutEngine | TightLayoutEngine):
        sides = (0.0, 0.0)
        if theme.align_axes and (top or bottom):
            width = _artists.whole_figure(fig).width / fig.dpi * 72
            padding = _get_side_padding(engine)
            left, _, right, _ = theme.margins
            sides = (left - padding) / width, (right - padding) / width
        _fit_engine(engine, room, sides)
        fig.__dict__[_ENGINE_ROOM] = room
    else:
        foreign = not isinstance(engine, PlaceHolderLayoutEngine)
        if engine is not None and foreign and _differ(room, _FULL):
            # an engine of another library, e.g. plotnine, knows no `rect`: it lays
            # out the whole figure once, and its result is scaled
            engine.execute(fig)
            fig.set_layout_engine("none")
        _fit_axes(fig, room, renderer)
    _fit_figure_artists(fig, list(items.values()), room)


def remember_engine(fig: Figure) -> None:
    """Remember where a layout engine of matplotlib has put the axes.

    To save a file, matplotlib draws once with the engine and once more without it. The
    second time, `update` must not move what is in the room already.
    """
    engine: Any = fig.get_layout_engine()
    if not isinstance(engine, ConstrainedLayoutEngine | TightLayoutEngine):
        return
    original, placed = getattr(engine, _BOXES)
    for part in _get_parts(fig):
        box = _get_box(part)
        y0, y1 = (
            original.y0 + (y - placed.y0) * original.height / placed.height
            for y in (box.y0, box.y1)
        )
        # `original` is what the engine may use of the room, e.g. through `rect`
        _remember(part, Bbox([[box.x0, y0], [box.x1, y1]]), box)


def _show(name: str, artist: Any, has_place: bool) -> None:
    """Hide *artist* while the theme has no place for it."""
    hidden = getattr(artist, _HIDDEN, False)
    if has_place and hidden:
        artist.set_visible(True)
        setattr(artist, _HIDDEN, False)
    elif not has_place and artist.get_visible():
        artist.set_visible(False)
        setattr(artist, _HIDDEN, True)
        warnings.warn(
            f"{name!r} is not shown: neither the header nor the footer has it.",
            stacklevel=2,
        )


def _get_side_padding(engine: Any) -> float:
    """Return what a layout engine leaves free at the left and the right, in points."""
    values = engine.get()
    if isinstance(engine, ConstrainedLayoutEngine):
        return values["w_pad"] * 72
    return (
        values["pad"] * FontProperties(size=rcParams["font.size"]).get_size_in_points()
    )


def _fit_engine(engine: Any, room: Bbox, sides: tuple[float, float]) -> None:
    """Give *room* without *sides* to a layout engine of matplotlib."""
    # the two engines read `rect` differently
    constrained = isinstance(engine, ConstrainedLayoutEngine)
    rect = engine.get()["rect"]
    if rect is None:  # from plt.tight_layout()
        rect = (0, 0, 1, 1)
    now = Bbox.from_bounds(*rect) if constrained else Bbox.from_extents(*rect)
    original = _original(engine, now)
    box = _into(original, room)
    if any(sides):
        x0, x1 = (sides[0] + x * (1 - sum(sides)) for x in box.intervalx)
        box = Bbox([[x0, box.y0], [x1, box.y1]])
    if _differ(box, now):
        engine.set(rect=box.bounds if constrained else box.extents)
    _remember(engine, original, box)


def _fit_axes(fig: Figure, room: Bbox, renderer: RendererBase) -> None:
    """Scale the positions of the axes into *room*."""
    parts = _get_parts(fig)
    # All are read before one is set, since twin axes move together.
    edges = _get_edges(parts)
    before = [_get_box(part) for part in parts]
    originals = [
        _original(part, box, edges) for part, box in zip(parts, before, strict=True)
    ]
    _set_boxes(parts, originals, room)
    if not _differ(room, _FULL):
        return
    # An engine of matplotlib measures some artists differently, e.g. a long axis label.
    # Its result stays, or a saved file would differ from the window.
    engine_room = fig.__dict__.get(_ENGINE_ROOM)
    if engine_room is not None and not _differ(room, engine_room):
        now = (_get_box(part) for part in parts)
        if not any(_differ(a, b) for a, b in zip(before, now, strict=True)):
            return

    # Positions scale, but tick labels and titles do not. Where these reach into the
    # header or the footer, the axes give way.
    boxes = [
        box
        for part in parts
        if part.get_visible()
        if (box := part.get_tightbbox(renderer)) is not None
    ]
    if not boxes:
        return
    drawn = Bbox.union(boxes).transformed(fig.transFigure.inverted())
    below = max(0, room.y0 - drawn.y0) if room.y0 > 0 else 0
    above = max(0, drawn.y1 - room.y1) if room.y1 < 1 else 0
    if (below or above) and below + above < room.height:
        smaller = Bbox([[0, room.y0 + below], [1, room.y1 - above]])
        _set_boxes(parts, originals, smaller)


def _fit_figure_artists(fig: Figure, own: list[Any], room: Bbox) -> None:
    """Move texts and legends of the figure itself, e.g. a suptitle, into *room*.

    They keep their positions, but these count in *room* instead of the figure.
    """
    to_room = fig.__dict__.get(_TO_ROOM)
    if to_room is None:
        if not _differ(room, _FULL):
            return
        to_room = fig.__dict__[_TO_ROOM] = Affine2D()
    to_room.clear().scale(1, room.height).translate(0, room.y0)
    transform = to_room + fig.transSubfigure
    for text in fig.texts:
        if text.get_transform() is fig.transSubfigure and text not in own:
            text.set_transform(transform)
    for legend in fig.legends:
        _adopt.set_class(legend, _Legend, _Legend)


class _Legend(Legend):
    """Legend of a figure that sees the room as its figure.

    An anchor would do the same, but the constrained layout reserves space only for
    a legend without one.
    """

    def get_bbox_to_anchor(self) -> Any:
        fig = cast("Any", self.get_figure(root=True))
        box = super().get_bbox_to_anchor()
        if box is not fig.bbox:
            return box
        return TransformedBbox(_FULL, fig.__dict__[_TO_ROOM] + fig.transSubfigure)


def _set_boxes(
    parts: list[Axes | SubFigure], originals: list[Bbox], room: Bbox
) -> None:
    for part, original in zip(parts, originals, strict=True):
        _set_box(part, _into(original, room))
    for part, original in zip(parts, originals, strict=True):
        _remember(part, original, _get_box(part))


def _get_parts(fig: Figure) -> list[Any]:
    return [*(ax for ax in fig.axes if ax.get_figure() is fig), *fig.subfigs]


def _get_edges(parts: list[Any]) -> list[tuple[float, float]]:
    """Return where the kit put the lower and upper edges, and where they were."""
    boxes = [getattr(part, _BOXES) for part in parts if hasattr(part, _BOXES)]
    return [
        edge
        for original, placed in boxes
        for edge in ((placed.y0, original.y0), (placed.y1, original.y1))
    ]


def _get_box(part: Any) -> Bbox:
    if hasattr(part, "bbox_relative"):  # a subfigure
        return part.bbox_relative.frozen()
    return part.get_position(original=True).frozen()


def _set_box(part: Any, box: Bbox) -> None:
    if not _differ(box, _get_box(part)):
        return
    if hasattr(part, "bbox_relative"):
        part.bbox_relative.set(box)
        return
    # set_position() takes the axes out of the layout, so a later tight_layout() or
    # twinx() would treat it differently
    in_layout = part.get_in_layout()
    part.set_position(box)
    part.set_in_layout(in_layout)


def _original(part: Any, now: Bbox, edges: Sequence[tuple[float, float]] = ()) -> Bbox:
    """Return the box that *part* has without a header and a footer.

    A box that is not the one the kit set comes from the user or from matplotlib,
    e.g. through ``subplots_adjust``. Then it is the new original, except for its edges
    in *edges*: these were read from an axes that the kit had placed, e.g. to make it
    narrower or to add a twin.
    """
    if hasattr(part, _BOXES):
        original, placed = getattr(part, _BOXES)
        if not _differ(placed, now):
            return original
    y0, y1 = (
        next((before for after, before in edges if abs(after - y) < _SAME), y)
        for y in (now.y0, now.y1)
    )
    return Bbox([[now.x0, y0], [now.x1, y1]])


def _remember(part: Any, original: Bbox, placed: Bbox) -> None:
    setattr(part, _BOXES, (original, placed))


def _into(box: Bbox, room: Bbox) -> Bbox:
    """Return *box*, given in fractions of *room*, in fractions of the figure."""
    y0, y1 = (room.y0 + y * room.height for y in (box.y0, box.y1))
    return Bbox([[box.x0, y0], [box.x1, y1]])


def _differ(a: Bbox, b: Bbox) -> bool:
    return bool(abs(a.get_points() - b.get_points()).max() > _SAME)
