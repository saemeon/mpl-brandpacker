"""Generic hook into pandas df.plot() for brand styling.

Wraps ``pandas.plotting._matplotlib.core.MPLPlot.generate``: the brand's
make_fig/make_ax hooks (from :func:`mpl_brandpacker.configure`) patch the figure and
axes, then pandas draws with its own code, so its legend and labels go through the
brand's methods. Needs pandas 2.2 or newer, where the figure exists before the plot
is drawn.

Usage::

    import mpl_brandpacker
    mpl_brandpacker.configure(make_fig=..., make_ax=..., style_fn=...)

    from mpl_brandpacker.pandas import use_for_pandas
    use_for_pandas()
    # Now df.plot() applies brand styling automatically
"""

from __future__ import annotations

import logging

import pandas.plotting._matplotlib as pd_mpl

from mpl_brandpacker._config import (
    get_make_ax,
    get_make_fig,
    get_style_fn,
    is_configured,
)

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Patched generate function
# ---------------------------------------------------------------------------


# Keywords of df.plot() that go to the figure, if the brand has the method set_<name>.
_FIGURE_TEXTS = ("title", "subtitle", "sources", "footnote")

_mpl_generate = pd_mpl.core.MPLPlot.generate


def _patched_generate(self: pd_mpl.core.MPLPlot) -> None:
    """Brand the figure and axes, let pandas draw, then style the axes."""
    from mpl_brandpacker.utils import separate_kwargs

    style_fn = get_style_fn()
    style_kw, self.kwds = separate_kwargs(functions=[style_fn], **self.kwds)

    fig = get_make_fig()(self.fig)
    patch_legend = len(self.axes) == 1
    for ax in self.axes:
        get_make_ax()(ax, patch_legend=patch_legend)

    texts = {}
    for name in _FIGURE_TEXTS:
        if not hasattr(fig, f"set_{name}"):
            continue
        if name == "title":
            # with subplots, a list of titles is one per axes and stays with pandas
            if isinstance(self.title, str):
                texts[name], self.title = self.title, None
        elif name in self.kwds:
            texts[name] = self.kwds.pop(name)

    _mpl_generate(self)

    # again, since pandas changes some of it (e.g. the grid) while it draws
    for ax in self.axes:
        style_fn(ax, **style_kw)
    for name, text in texts.items():
        getattr(fig, f"set_{name}")(text)


def use_for_pandas() -> None:
    """Activate brand styling for ``df.plot()``.

    Requires :func:`mpl_brandpacker.configure` to be called first.
    """
    if not is_configured():
        raise RuntimeError(
            "mpl_brandpacker has not been configured. "
            "Call mpl_brandpacker.configure(make_fig=..., make_ax=...) first."
        )
    logger.info(
        "This changes the global pandas df.plot() behaviour. "
        "To revert, call mpl_brandpacker.pandas.reset_pandas()"
    )
    pd_mpl.core.MPLPlot.generate = _patched_generate  # type: ignore[method-assign]  # ty:ignore[invalid-assignment]


def reset_pandas() -> None:
    """Reset pandas df.plot() to default behaviour."""
    pd_mpl.core.MPLPlot.generate = _mpl_generate  # type: ignore[method-assign]
