"""Brand Axes — define what your axes look like."""

from typing import Any

from matplotlib.axes import Axes

from mpl_brandpacker import BrandAxes, brand_method
from mpl_brandpacker.axes import patch_axes
from my_brand.colors import Colors
from my_brand.sizes import FontSizes


class MyAxes(BrandAxes):
    """Example branded Axes.

    Override matplotlib methods to apply your brand styling.
    Use ``@brand_method`` to mark methods for auto-patching.
    """

    @brand_method
    def set_xlabel(self, label: str, **kw: Any) -> None:
        """Set the x-axis label in the brand font size and colour."""
        defaults = {"fontsize": FontSizes.body, "color": Colors.dark}
        defaults.update(kw)
        self.mpl.set_xlabel(label, **defaults)

    @brand_method
    def set_ylabel(self, label: str, **kw: Any) -> None:
        """Set the y-axis label in the brand font size and colour."""
        defaults = {"fontsize": FontSizes.body, "color": Colors.dark}
        defaults.update(kw)
        self.mpl.set_ylabel(label, **defaults)


def set_style(ax: Axes, **kw: Any) -> None:
    """Apply brand styling to axes after patching."""
    ax.grid(True, alpha=0.2, color=Colors.gray)
    for name, spine in ax.spines.items():  # polar axes have no "top" and "right"
        if name in ("top", "right"):
            spine.set_visible(False)


def make_ax(ax: Axes, **kw: Any) -> Axes:
    """Patch a plain Axes with MyAxes methods + styling."""
    patch_axes(ax, MyAxes, style_fn=set_style, **kw)
    return ax
