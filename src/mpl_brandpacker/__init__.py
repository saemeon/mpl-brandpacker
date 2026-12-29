"""Design of a brand for matplotlib charts and tables, in one file of values.

`Brand` holds the values and applies them; `Figure` and `Axes` are the classes to
subclass for more than values. `mpl_brandpacker.mplfigurekit` has the header and the
footer of a figure without a brand.
"""

from mpl_brandpacker.brand import Axes, Brand, Figure

__all__ = ["Axes", "Brand", "Figure"]
