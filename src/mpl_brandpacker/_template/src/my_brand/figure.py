"""Brand Figure — title, subtitle, sources, footnote.

Uses Header/Footer helper for layout and FontSizes for sizing.
"""

from typing import Any

from matplotlib.figure import Figure

from mpl_brandpacker import BrandFigure, brand_method
from mpl_brandpacker.figure import patch_figure
from my_brand.colors import Colors
from my_brand.header import Footer, Header
from my_brand.sizes import FontSizes


class MyFigure(BrandFigure):
    """Example branded Figure using Header/Footer regions."""

    @brand_method
    def set_title(self, title: str, **kw: Any) -> None:
        """Set the title in the header, above the subtitle if one is set."""
        _set_text(self, "title", title, kw)

    @brand_method
    def set_subtitle(self, subtitle: str, **kw: Any) -> None:
        """Set the subtitle in the header, below the title if one is set."""
        _set_text(self, "subtitle", subtitle, kw)

    @brand_method
    def set_sources(self, sources: str, **kw: Any) -> None:
        """Set the sources line in the footer, next to the footnote if one is set."""
        _set_text(self, "sources", f"Source: {sources}", kw)

    @brand_method
    def set_footnote(self, footnote: str, **kw: Any) -> None:
        """Set the footnote at the right of the footer."""
        _set_text(self, "footnote", footnote, kw)


def _set_text(fig: Figure, name: str, text: str, kw: dict[str, Any]) -> None:
    """Draw the header or the footer again, with the text *name* and those set before.

    A function and not a method: the brand methods are bound to a plain matplotlib
    Figure, which has no other methods of ``MyFigure``.
    """
    in_header = name in ("title", "subtitle")
    if in_header:
        region = Header.get_or_create(fig, height=0.5)
    else:
        region = Footer.get_or_create(fig, height=0.25)
    region.texts[name] = (text, kw)

    # read here, so they follow FontSizes.scaled()
    looks: dict[str, dict[str, Any]] = {
        "title": {
            "y": 0.6 if "subtitle" in region.texts else 0.5,
            "fontsize": FontSizes.title,
            "weight": "bold",
            "color": Colors.dark,
        },
        "subtitle": {
            "y": 0.15 if "title" in region.texts else 0.5,
            "fontsize": FontSizes.subtitle,
            "color": Colors.gray,
        },
        "sources": {"fontsize": FontSizes.footer, "color": Colors.gray},
        "footnote": {
            "x": 0.98,
            "ha": "right",
            "fontsize": FontSizes.footer,
            "color": Colors.gray,
        },
    }
    region.clear()
    for key, look in looks.items():
        if key in region.texts:
            string, options = region.texts[key]
            region.text(string, **{**look, **options})


def make_fig(fig: Figure) -> Figure:
    """Patch a plain Figure with MyFigure methods."""
    from my_brand.axes import make_ax

    patch_figure(fig, MyFigure, make_ax=make_ax)
    return fig
