"""Artists of the header and the footer."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, cast

import matplotlib.text
import numpy as np
from matplotlib.image import BboxImage, imread
from matplotlib.transforms import Bbox

if TYPE_CHECKING:
    from matplotlib.backend_bases import RendererBase

    from ._theme import Theme


class Text(matplotlib.text.Text):
    """Text that wraps at a given width, not at the edge of the figure."""

    line_width: float | None = None
    """Width of a line in points, if the text wraps."""

    def _get_wrap_line_width(self) -> float:
        if self.line_width is None:
            return super()._get_wrap_line_width()  # type: ignore[misc]  # ty:ignore[unresolved-attribute]
        return self.line_width * cast("Any", self.get_figure(root=True)).dpi / 72


class Logo(BboxImage):
    """Image in a corner of the figure, with the height and the margin of a theme."""

    def __init__(self, image: Any, theme: Theme) -> None:
        # `resample` averages all pixels of a large image, also when it is made smaller
        super().__init__(
            self.get_box, interpolation="auto", resample=True, origin="upper"
        )
        pixels = np.asarray(image if hasattr(image, "shape") else imread(image))
        if pixels.ndim == 2:  # grey, which matplotlib would draw with a colormap
            pixels = np.stack([pixels] * 3, axis=-1)
        self.set_data(pixels)
        self.theme = theme

    @property
    def height(self) -> float:
        """Height in points."""
        return self.theme.logo_height

    @property
    def width(self) -> float:
        """Width in points."""
        rows, columns = cast("Any", self.get_array()).shape[:2]
        return self.height * columns / rows

    def get_box(self, _renderer: RendererBase | None = None) -> Bbox:
        """Return the place of the logo, in pixels."""
        fig = cast("Any", self.get_figure(root=True))
        pixels = fig.dpi / 72
        whole = whole_figure(fig)
        width, height = self.width * pixels, self.height * pixels
        margin = self.theme.margin * pixels
        above = self.theme.logo_corner == "upper right"
        bottom = whole.y1 - margin - height if above else whole.y0 + margin
        return Bbox.from_bounds(whole.x1 - margin - width, bottom, width, height)

    def can_composite(self) -> bool:
        """Return that the logo is not merged with other images, which resamples it."""
        return False

    def _check_unsampled_image(self) -> bool:
        # a PDF or an SVG file gets the full resolution
        return True


def whole_figure(fig: Any) -> Bbox:
    """Return the box of the figure in pixels.

    While a file is cropped with ``bbox_inches="tight"``, ``fig.bbox`` is the part that
    is kept, but `transFigure` still is the whole figure.
    """
    return fig.transFigure.transform_bbox(Bbox.unit())
