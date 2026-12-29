"""Central configuration for mpl-brandpacker.

One ``configure()`` call wires up everything::

    import mpl_brandpacker

    mpl_brandpacker.configure(
        figure_cls=MyFigure,
        axes_cls=MyAxes,
        style_fn=set_my_style,
        stylesheet=Path(__file__).parent,
        pandas=True,
    )
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from matplotlib.axes import Axes
    from matplotlib.figure import Figure
    from mpltablekit import Theme

# ---------------------------------------------------------------------------
# Global state
# ---------------------------------------------------------------------------

_make_fig: Callable | None = None
_make_ax: Callable | None = None
_style_fn: Callable | None = None
_table_theme: Theme | str | Callable[[], Theme] | None = None


def configure(
    figure_cls: type | None = None,
    axes_cls: type | None = None,
    style_fn: Callable | None = None,
    stylesheet: str | Path | None = None,
    pandas: bool = False,
    *,
    make_fig: Callable | None = None,
    make_ax: Callable | None = None,
    table_theme: Theme | str | Callable[[], Theme] | None = None,
) -> None:
    """Configure mpl-brandpacker with your brand.

    This is the single entry point. Call it once at import time in your
    brand package.

    Parameters
    ----------
    figure_cls :
        Your BrandFigure subclass (e.g. ``MyFigure``).
        mpl-brandpacker will create a ``make_fig`` function that calls
        ``patch_figure(fig, figure_cls)`` for you. If None, figures get no brand
        methods, but their axes are still styled.
    axes_cls :
        Your BrandAxes subclass (e.g. ``MyAxes``).
        mpl-brandpacker will create a ``make_ax`` function that calls
        ``patch_axes(ax, axes_cls, style_fn=style_fn)`` for you.
    style_fn :
        Optional ``(ax, **kw) -> None`` applied after axes patching.
        Also used by pandas ``df.plot()`` when ``pandas=True``.
    stylesheet :
        Directory with the brand's ``.mplstyle`` file and ``data/fonts/``, or the
        ``.mplstyle`` file itself, which is needed if the directory holds several.
        The fonts are registered and the style is applied to
        ``matplotlib.rcParams``, so ``matplotlib.pyplot`` uses it too.
    pandas :
        If True, also hook ``df.plot()`` so it applies brand styling.
    make_fig :
        Advanced: explicit ``(fig) -> fig`` function instead of ``figure_cls``.
    make_ax :
        Advanced: explicit ``(ax, **kw) -> ax`` function instead of ``axes_cls``.
    table_theme :
        Look of ``plt.table(df)``: an ``mpltablekit.Theme``, the name of a
        registered one, or a function without arguments that returns a theme.
        The function is called for each table, so it sees scaled font sizes.
        Needs the mpltablekit package. If None, ``plt.table`` is matplotlib's.
    """
    global _make_fig, _make_ax, _style_fn, _table_theme

    # --- Warn on double-configure ---
    if is_configured():
        import warnings

        warnings.warn(
            "mpl_brandpacker.configure() called again — overwriting previous config.",
            stacklevel=2,
        )

    # --- Validate _brand_methods and _brand_extra_patches ---
    for cls in (figure_cls, axes_cls):
        if cls is None:
            continue
        for name in getattr(cls, "_brand_methods", []):
            if not hasattr(cls, name):
                raise ValueError(
                    f"{cls.__name__}._brand_methods lists '{name}' "
                    f"but {cls.__name__}.{name}() is not defined."
                )
        for target, source in getattr(cls, "_brand_extra_patches", {}).items():
            if not hasattr(cls, source):
                raise ValueError(
                    f"{cls.__name__} has @brand_method(overwrite={target!r}) "
                    f"but {cls.__name__}.{source}() is not defined."
                )

    # --- Build make_ax first (needed by make_fig) ---
    if make_ax is not None:
        _make_ax = make_ax
    else:
        from mpl_brandpacker.axes import BrandAxes, patch_axes

        def _auto_make_ax(
            ax: Axes,
            _cls: type = axes_cls or BrandAxes,
            _style: Callable | None = style_fn,
            **kw: Any,
        ) -> Axes:
            patch_axes(ax, _cls, style_fn=_style, **kw)
            return ax

        _make_ax = _auto_make_ax

    _style_fn = style_fn or _make_ax
    _table_theme = table_theme

    # --- Build make_fig (passes make_ax for axes auto-patching) ---
    if make_fig is not None:
        _make_fig = make_fig
    else:
        from mpl_brandpacker.figure import BrandFigure, patch_figure

        def _auto_make_fig(
            fig: Figure,
            _cls: type = figure_cls or BrandFigure,
            _max: Callable | None = _make_ax,
        ) -> Figure:
            patch_figure(fig, _cls, make_ax=_max)
            return fig

        _make_fig = _auto_make_fig

    # --- Use the stylesheet ---
    from mpl_brandpacker import style

    style.restore_rcparams()
    if stylesheet is not None:
        style.apply_stylesheet(Path(stylesheet))

    # --- Hook pandas ---
    if pandas:
        from mpl_brandpacker.pandas import use_for_pandas

        use_for_pandas()


def get_make_fig() -> Callable:
    """Return the make_fig hook. Raises if not configured."""
    if _make_fig is None:
        raise RuntimeError(
            "mpl_brandpacker not configured. Call mpl_brandpacker.configure(...) first."
        )
    return _make_fig


def get_make_ax() -> Callable:
    """Return the make_ax hook. Raises if not configured."""
    if _make_ax is None:
        raise RuntimeError(
            "mpl_brandpacker not configured. Call mpl_brandpacker.configure(...) first."
        )
    return _make_ax


def get_style_fn() -> Callable:
    """Return the style_fn hook. Raises if not configured."""
    if _style_fn is None:
        raise RuntimeError(
            "mpl_brandpacker not configured. Call mpl_brandpacker.configure(...) first."
        )
    return _style_fn


def get_table_theme() -> Theme | str | None:
    """Return the table theme, or None if the brand has none."""
    if callable(_table_theme):
        return _table_theme()  # ty:ignore[call-top-callable]
    return _table_theme


def is_configured() -> bool:
    """Return True if configure() has been called."""
    return _make_fig is not None and _make_ax is not None


def reset() -> None:
    """Reset mpl-brandpacker to unconfigured state.

    Clears all hooks set by :func:`configure`, restores the ``rcParams`` that its
    stylesheet changed, and reverts the pandas ``df.plot()`` patch if it was applied. After calling this, you can
    call :func:`configure` again with different settings.
    """
    global _make_fig, _make_ax, _style_fn, _table_theme
    _make_fig = None
    _make_ax = None
    _style_fn = None
    _table_theme = None

    from mpl_brandpacker import style

    style.restore_rcparams()

    # Revert pandas patch if it was applied
    try:
        from mpl_brandpacker.pandas import reset_pandas

        reset_pandas()
    except Exception:
        pass
