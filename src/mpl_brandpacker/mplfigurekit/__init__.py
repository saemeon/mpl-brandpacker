"""A header and a footer for matplotlib figures, and classes to build a brand on.

Import as ``from mpl_brandpacker import mplfigurekit as mfk``.
"""

from ._classes import Axes, Figure, apply
from ._rows import Col, Line, Row, Text
from ._theme import Theme

__all__ = ["Axes", "Col", "Figure", "Line", "Row", "Text", "Theme", "apply"]
