"""Branded tables: ``plt.table(df)`` drawn with mpltablekit and the brand's theme."""

from __future__ import annotations

import functools
from typing import TYPE_CHECKING, Any

import pandas as pd

from mpl_brandpacker import _config

if TYPE_CHECKING:
    from collections.abc import Callable

    from matplotlib.axes import Axes
    from mpltablekit import Table


def draw_table(data: pd.DataFrame, ax: Axes, **kwargs: Any) -> Table:
    """Draw a DataFrame as a table with the theme of the brand.

    Parameters
    ----------
    data :
        Data to draw.
    ax :
        Axes to draw in. If it holds no data yet, its axis lines, ticks and grid
        are turned off.
    **kwargs :
        Forwarded to ``mpltablekit.table``; each wins over the theme, and
        ``theme`` replaces it.
    """
    try:
        import mpltablekit as mtk
    except ImportError as err:
        msg = (
            "branded tables need mpltablekit, on Python 3.11 or newer: "
            'pip install "mpl-brandpacker[table]"'
        )
        raise ImportError(msg) from err

    kwargs.setdefault("theme", _config.get_table_theme())
    if not ax.has_data():
        ax.set_axis_off()
    table = mtk.table(data, ax, **kwargs)
    return table


def brand_table(mpl_table: Callable[..., Any], gca: Callable[[], Axes]) -> Callable:
    """Return a ``pyplot.table`` that draws a DataFrame with the brand's theme.

    Parameters
    ----------
    mpl_table :
        matplotlib's ``pyplot.table``, used for every call without a DataFrame
        and for a brand without a table theme.
    gca :
        Function that returns the current axes, patched for the brand.
    """

    @functools.wraps(mpl_table)
    def table(*args: Any, **kwargs: Any) -> Any:
        data = args[0] if args else kwargs.get("data")
        if _config._table_theme is None or not isinstance(data, pd.DataFrame):
            return mpl_table(*args, **kwargs)
        kwargs.pop("data", None)
        ax = args[1] if len(args) > 1 else kwargs.pop("ax", None)
        return draw_table(data, gca() if ax is None else ax, **kwargs)

    return table
