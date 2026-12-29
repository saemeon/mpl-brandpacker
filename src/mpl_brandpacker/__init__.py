"""Design of a brand for matplotlib charts and tables, in one file of values.

`Brand` holds the values and applies them; `Figure` and `Axes` are the classes to
subclass for more than values. The header and the footer come from the
package `mplfigurekit`.
"""

from mpl_brandpacker.brand import Axes, Brand, Figure

__all__ = ["Axes", "Brand", "Figure"]
