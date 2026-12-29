"""Brand tables — define what ``plt.table(df)`` looks like."""

from __future__ import annotations

from typing import TYPE_CHECKING

from my_brand.colors import Colors
from my_brand.sizes import FontSizes

if TYPE_CHECKING:
    from mpltablekit import Table, Theme


def style_table(t: Table) -> None:
    """Colour the header and separate the rows with thin lines."""
    # the drawn header rows, with the corner cell
    header = t.cells[: t.spec.n_header, :]
    header.set(facecolor=Colors.primary, color="white", fontweight="bold", height=1.6)
    rows = t.rows[:]
    rows.set(edgecolor=Colors.gray, linewidth=0.5, visible_edges="B")
    rows.set(color=Colors.dark, height=1.5)


def table_theme() -> Theme:
    """Return the brand's table theme, in the current font sizes."""
    # imported here, so the brand also works without mpltablekit
    import mpltablekit as mtk

    theme = mtk.Theme(
        header=mtk.HeaderStyle(header_rule=False),
        na_rep="–",  # noqa: RUF001 (an en dash)
        fontsize=FontSizes.body,
        format_numbers=True,
        align_by_type=True,
        index_names=True,
        style=style_table,
    )
    return theme
