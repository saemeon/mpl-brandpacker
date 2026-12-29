"""Generic header/footer layout engine using invisible axes.

Provides ``Header`` and ``Footer`` that create invisible axes regions
at the top/bottom of a figure. The brand author gets a standard
matplotlib Axes to draw anything on — text, images, patches, lines.

Helpers for common patterns (stacked text, horizontal alignment) are
provided, but the brand author can use any matplotlib artist.

Example::

    from mpl_brandpacker import BrandFigure, brand_method
    from my_brand.header import Footer, Header

    class MyFigure(BrandFigure):
        @brand_method
        def set_title(self, title, **kw):
            h = Header.get_or_create(self, height=0.5)
            h.clear()
            h.text(title, y=0.7, fontsize=10, weight="bold")

        @brand_method
        def set_sources(self, sources, **kw):
            f = Footer.get_or_create(self, height=0.3)
            f.clear()
            f.text(f"Source: {sources}", y=0.4, fontsize=6.5, color="#888")

The header/footer axes use axes coordinates (0-1 in both directions),
so positioning is relative to the header region, not the full figure.
They are artists of the figure and not in ``fig.axes``, so they never become the
current axes of pyplot.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from matplotlib.axes import Axes
from matplotlib.figure import Figure

if TYPE_CHECKING:
    from matplotlib.transforms import Bbox


class _Region:
    """Base class for Header and Footer — an invisible axes region on a figure."""

    _attr_name: str  # set by subclasses

    def __init__(self, fig: Figure, ax: Axes, height: float) -> None:
        self.fig = fig
        self.ax = ax
        self.height = height
        self.texts: dict[str, tuple[str, dict[str, Any]]] = {}

    @classmethod
    def get_or_create(cls, fig: Figure, height: float = 0.4) -> _Region:
        """Get existing region or create a new one.

        Parameters
        ----------
        fig :
            The figure to attach to.
        height :
            Height of the region in inches.
        """
        existing = getattr(fig, cls._attr_name, None)
        # fig.clear() removes the axes, but not this attribute
        if existing is not None and existing.ax in fig.artists:
            return existing

        frac = height / fig.get_size_inches()[1]
        ax = Axes(fig, cls._compute_rect(frac))
        fig.add_artist(ax)
        region = cls(fig, ax, height)
        region.clear()
        setattr(fig, cls._attr_name, region)

        # Scale the axes into the rest of the figure. All positions are read first:
        # twin axes share one, so setting it for the first also moves the second.
        positions = [ax.get_position() for ax in fig.axes]
        for main, pos in zip(fig.axes, positions, strict=True):
            main.set_position(cls._make_room(pos, frac))
        return region

    @staticmethod
    def _compute_rect(frac: float) -> tuple[float, float, float, float]:
        raise NotImplementedError

    @staticmethod
    def _make_room(pos: Bbox, frac: float) -> tuple[float, float, float, float]:
        """Return the position of an axes in the figure without the region."""
        raise NotImplementedError

    def clear(self) -> None:
        """Remove all artists from the region."""
        self.ax.clear()
        self.ax.set_xlim(0, 1)
        self.ax.set_ylim(0, 1)
        self.ax.axis("off")

    def text(
        self,
        s: str,
        x: float = 0.02,
        y: float = 0.5,
        ha: str = "left",
        va: str = "center",
        **kw: Any,
    ) -> Any:
        """Add text to the region.

        Coordinates are in axes-relative units (0-1).
        """
        return self.ax.text(x, y, s, ha=ha, va=va, transform=self.ax.transAxes, **kw)

    def add_artist(self, artist: Any) -> Any:
        """Add any matplotlib artist to the region."""
        return self.ax.add_artist(artist)

    def imshow(self, img: Any, **kw: Any) -> Any:
        """Display an image in the region (e.g. a logo)."""
        return self.ax.imshow(img, **kw)


class Header(_Region):
    """Invisible axes at the top of the figure.

    Example::

        h = Header.get_or_create(fig, height=0.5)
        h.text("Title", y=0.7, fontsize=10, weight="bold")
        h.text("Subtitle", y=0.3, fontsize=8, color="#888")
        h.imshow(logo)
    """

    _attr_name = "_brand_header"

    @staticmethod
    def _compute_rect(frac: float) -> tuple[float, float, float, float]:
        # (left, bottom, width, height): top strip of the figure
        return (0, 1 - frac, 1, frac)

    @staticmethod
    def _make_room(pos: Bbox, frac: float) -> tuple[float, float, float, float]:
        scale = 1 - frac
        return (pos.x0, pos.y0 * scale, pos.width, pos.height * scale)


class Footer(_Region):
    """Invisible axes at the bottom of the figure.

    Example::

        f = Footer.get_or_create(fig, height=0.3)
        f.text("Source: Bloomberg", y=0.5, fontsize=6.5, color="#888")
    """

    _attr_name = "_brand_footer"

    @staticmethod
    def _compute_rect(frac: float) -> tuple[float, float, float, float]:
        # (left, bottom, width, height): bottom strip of the figure
        return (0, 0, 1, frac)

    @staticmethod
    def _make_room(pos: Bbox, frac: float) -> tuple[float, float, float, float]:
        scale = 1 - frac
        return (pos.x0, frac + pos.y0 * scale, pos.width, pos.height * scale)
