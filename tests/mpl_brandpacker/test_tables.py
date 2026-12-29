"""Branded tables: ``plt.table(df)`` with a table theme."""

import matplotlib

matplotlib.use("Agg")

import matplotlib.colors as mcolors
import matplotlib.pyplot as mpl_plt
import matplotlib.table
import pandas as pd
import pytest

import mpl_brandpacker
from mpl_brandpacker import SizesBase
from mpl_brandpacker.axes import BrandAxes
from mpl_brandpacker.figure import BrandFigure

DATA = pd.DataFrame({"a": [1000, 2], "b": [3.5, None]}, index=["x", "y"])


@pytest.fixture(autouse=True)
def _reset():
    mpl_brandpacker.reset()
    yield
    mpl_brandpacker.reset()
    mpl_plt.close("all")


@pytest.fixture
def mtk():
    mtk = pytest.importorskip("mpltablekit", reason="mpltablekit is not installed")
    if not hasattr(mtk, "Theme"):
        pytest.skip("mpltablekit is older than 0.4")
    return mtk


def _pyplot(**kwargs):
    mpl_brandpacker.configure(figure_cls=BrandFigure, axes_cls=BrandAxes, **kwargs)
    import mpl_brandpacker.pyplot as plt

    return plt


def test_a_dataframe_gets_the_theme(mtk):
    def style(t):
        t.header[:].set(facecolor="navy")

    plt = _pyplot(table_theme=mtk.Theme(na_rep="n/a", format_numbers=True, style=style))
    _, ax = plt.subplots()
    t = plt.table(DATA)
    assert isinstance(t, mtk.Table)
    assert t.artist.axes is ax
    assert not ax.axison
    assert t.loc["y", "b"].text == "n/a"
    assert t.loc["x", "a"].text == "1,000"
    assert t.backend.cell(0, 1).get_facecolor() == mcolors.to_rgba("navy")
    # the style of the theme does not stop an insert
    t.rows["y"].insert_title_row("Group")


def test_arguments_win_and_ax_is_used(mtk):
    plt = _pyplot(table_theme=mtk.Theme(na_rep="n/a"))
    _, (left, right) = plt.subplots(1, 2)
    assert plt.table(DATA, left, na_rep="-").loc["y", "b"].text == "-"
    assert plt.table(data=DATA, ax=left).artist.axes is left
    # the theme is replaced, and the current axes is not touched
    assert plt.table(DATA, ax=left, theme="report").loc["y", "b"].text == "\u2013"
    assert right.axison


def test_an_axes_with_data_keeps_its_axis(mtk):
    plt = _pyplot(table_theme=mtk.Theme())
    _, ax = plt.subplots()
    ax.plot([1, 2])
    plt.table(DATA)
    assert ax.axison


def test_a_theme_function_sees_scaled_sizes(mtk):
    class Fonts(SizesBase):
        body = 8
        _scalers = {"big": 2.0}  # noqa: RUF012

    plt = _pyplot(table_theme=lambda: mtk.Theme(fontsize=Fonts.body))
    plt.subplots()
    assert plt.table(DATA).backend.cell(1, 1).get_fontsize() == 8
    with Fonts.scaled("big"):
        assert plt.table(DATA).backend.cell(1, 1).get_fontsize() == 16


@pytest.mark.parametrize("theme", [None, "report"])
def test_other_calls_stay_with_matplotlib(theme):
    plt = _pyplot(table_theme=theme)
    _, ax = plt.subplots()
    t = plt.table(cellText=[["1", "2"]], loc="center")
    assert isinstance(t, matplotlib.table.Table)
    assert t.axes is ax
    assert ax.axison


def test_without_mpltablekit_the_error_says_what_to_install(monkeypatch):
    import sys

    monkeypatch.setitem(sys.modules, "mpltablekit", None)
    plt = _pyplot(table_theme="report")
    plt.subplots()
    with pytest.raises(ImportError, match=r"pip install .mpl-brandpacker\[table\]"):
        plt.table(DATA)
