"""Look of the header and the footer."""

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any, Literal

_DEFAULTS: dict[str, dict[str, Any]] = {
    "title": {"fontsize": 13, "fontweight": "bold", "color": "0.1"},
    "subtitle": {"fontsize": 10, "color": "0.35"},
    "footnote": {"fontsize": 8, "color": "0.35"},
    "source": {"fontsize": 8, "color": "0.35"},
}


@dataclass(frozen=True)
class Theme:
    """Look of the header and the footer of a `Figure`.

    Parameters
    ----------
    title, subtitle, footnote, source : mapping
        `~matplotlib.text.Text` properties. A property that is not given keeps the
        value of the default theme. With ``{"wrap": True}``, a long text breaks into
        lines.
    source_format : str
        Format string of the source line, with ``{}`` for the source.
    margin : float
        Distance of the texts from the edges of the figure, in points.
    gap : float
        Distance between two texts, in points.
    pad : float
        Distance between the texts and the axes with their labels, in points.
    logo : path-like or array, optional
        Image for one corner, e.g. a PNG file, or an array as `matplotlib.pyplot.imread`
        returns it.
    logo_height : float
        Height of the logo, in points. Its width follows.
    logo_corner : {"upper right", "lower right"}
        Whether the logo is in the header or in the footer.
    """

    title: Mapping[str, Any] = field(default_factory=dict)
    subtitle: Mapping[str, Any] = field(default_factory=dict)
    footnote: Mapping[str, Any] = field(default_factory=dict)
    source: Mapping[str, Any] = field(default_factory=dict)
    source_format: str = "Source: {}"
    margin: float = 10
    gap: float = 3
    pad: float = 8
    logo: Any = None
    logo_height: float = 20
    logo_corner: Literal["upper right", "lower right"] = "upper right"

    def __post_init__(self) -> None:
        """Check the corner, so that a typo shows here and not in a chart."""
        if self.logo_corner not in ("upper right", "lower right"):
            raise ValueError(
                f"logo_corner: {self.logo_corner!r}; use 'upper right' or 'lower right'"
            )

    def text_properties(self, name: str) -> dict[str, Any]:
        """Return the properties of the text *name*, e.g. ``"title"``."""
        return {**_DEFAULTS[name], **getattr(self, name)}
