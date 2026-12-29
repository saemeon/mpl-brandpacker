"""Place the header and the footer, and fit the rest of a figure between them.

All of it runs at each draw. So the order of the calls does not matter, and a changed
text, font or figure size is taken into account.
"""

from __future__ import annotations

import warnings
from typing import TYPE_CHECKING, Any, cast

from matplotlib.layout_engine import (
    ConstrainedLayoutEngine,
    PlaceHolderLayoutEngine,
    TightLayoutEngine,
)
from matplotlib.legend import Legend
from matplotlib.transforms import Affine2D, Bbox, TransformedBbox

from . import _adopt

if TYPE_CHECKING:
    from matplotlib.axes import Axes
    from matplotlib.backend_bases import RendererBase
    from matplotlib.figure import Figure, SubFigure
    from matplotlib.text import Text

    from ._theme import Theme

# Attribute of an axes, a subfigure or a layout engine: its box before the kit moved
# it, and the box that the kit gave it.
_BOXES = "_mfk_boxes"
# Attribute of a figure: transform from the room between header and footer to the figure.
_TO_ROOM = "_mfk_to_room"
_FULL = Bbox.unit()


def update(
    fig: Figure,
    header: list[Text],
    footer: list[Text],
    theme: Theme,
    renderer: RendererBase,
) -> None:
    """Place *header* and *footer*, both from top to bottom, and fit the axes."""
    top = _place_texts(fig, header, theme, renderer, at_top=True)
    bottom = _place_texts(fig, footer, theme, renderer, at_top=False)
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
        _fit_engine(engine, room)
    else:
        foreign = not isinstance(engine, PlaceHolderLayoutEngine)
        if engine is not None and foreign and _differ(room, _FULL):
            # an engine of another library, e.g. plotnine, knows no `rect`: it lays
            # out the whole figure once, and its result is scaled
            engine.execute(fig)
            fig.set_layout_engine("none")
        _fit_axes(fig, room, renderer)
    _fit_figure_artists(fig, [*header, *footer], room)


def _place_texts(
    fig: Figure,
    texts: list[Text],
    theme: Theme,
    renderer: RendererBase,
    at_top: bool,
) -> float:
    """Stack *texts* at an edge; return the height that they take of the figure."""
    if not texts:
        return 0
    width, height = (72 * inches for inches in fig.get_size_inches())
    points = 72 / fig.dpi
    used = theme.margin
    for text in texts if at_top else reversed(texts):
        y = 1 - used / height if at_top else used / height
        text.set_position((theme.margin / width, y))
        text.set_verticalalignment("top" if at_top else "bottom")
        used += text.get_window_extent(renderer).height * points + theme.gap
    return (used - theme.gap + theme.pad) / height


def _fit_engine(engine: Any, room: Bbox) -> None:
    """Give *room* to a layout engine of matplotlib."""
    # the two engines read `rect` differently
    constrained = isinstance(engine, ConstrainedLayoutEngine)
    rect = engine.get()["rect"]
    now = Bbox.from_bounds(*rect) if constrained else Bbox.from_extents(*rect)
    original = _original(engine, now)
    box = _into(original, room)
    if _differ(box, now):
        engine.set(rect=box.bounds if constrained else box.extents)
    _remember(engine, original, box)


def _fit_axes(fig: Figure, room: Bbox, renderer: RendererBase) -> None:
    """Scale the positions of the axes into *room*."""
    parts = [*(ax for ax in fig.axes if ax.get_figure() is fig), *fig.subfigs]
    # All are read before one is set, since twin axes move together.
    originals = [_original(part, _get_box(part)) for part in parts]
    _set_boxes(parts, originals, room)
    if not _differ(room, _FULL):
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


def _fit_figure_artists(fig: Figure, own: list[Text], room: Bbox) -> None:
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


def _original(part: Any, now: Bbox) -> Bbox:
    """Return the box that *part* has without a header and a footer.

    A box that is not the one the kit set comes from the user or from matplotlib,
    e.g. through ``subplots_adjust``. Then it is the new original.
    """
    original, placed = getattr(part, _BOXES, (now, now))
    return now if _differ(placed, now) else original


def _remember(part: Any, original: Bbox, placed: Bbox) -> None:
    setattr(part, _BOXES, (original, placed))


def _into(box: Bbox, room: Bbox) -> Bbox:
    """Return *box*, given in fractions of *room*, in fractions of the figure."""
    y0, y1 = (room.y0 + y * room.height for y in (box.y0, box.y1))
    return Bbox([[box.x0, y0], [box.x1, y1]])


def _differ(a: Bbox, b: Bbox) -> bool:
    return bool(abs(a.get_points() - b.get_points()).max() > 1e-9)
