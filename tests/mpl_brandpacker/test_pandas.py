"""df.plot() in the brand's design."""

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pandas.plotting._matplotlib as pd_mpl
import pytest

import mpl_brandpacker
from mpl_brandpacker import BrandAxes, BrandFigure, brand_method

KINDS = [
    {},
    {"kind": "bar"},
    {"kind": "barh"},
    {"kind": "area"},
    {"kind": "hist"},
    {"kind": "box"},
    {"kind": "scatter", "x": "a", "y": "b"},
    {"kind": "pie", "y": "a"},
    {"subplots": True},
    {"rot": 45},
    {"secondary_y": "b"},
]
INDEXES = {
    "names": ["x", "y", "z"],
    "dates": pd.date_range("2024-01-31", periods=3),
}


class Fig(BrandFigure):
    @brand_method
    def set_title(self, title):
        self.text(0, 1, title, gid="title")

    @brand_method
    def set_sources(self, sources):
        self.text(0, 0, sources, gid="sources")


class Ax(BrandAxes):
    @brand_method
    def set_xlabel(self, label, **kw):
        return self.mpl.set_xlabel(label, **{"color": "red", **kw})


def style(ax, face="yellow", **kw):
    ax.set_facecolor(face)


@pytest.fixture
def brand():
    mpl_brandpacker.reset()

    def configure():
        mpl_brandpacker.configure(Fig, Ax, style, pandas=True)

    yield configure
    plt.close("all")
    mpl_brandpacker.reset()


def tick_labels(axes):
    ax = np.ravel(axes)[0]
    ax.figure.canvas.draw()
    return [text.get_text() for text in ax.get_xticklabels()]


@pytest.mark.parametrize("index", INDEXES)
@pytest.mark.parametrize("kwargs", KINDS, ids=str)
def test_plot_is_branded_and_keeps_the_labels_of_pandas(brand, kwargs, index):
    df = pd.DataFrame({"a": [1, 3, 2], "b": [2, 1, 4]}, index=INDEXES[index])
    expected = tick_labels(df.plot(**kwargs))
    brand()
    axes = df.plot(**kwargs)
    assert tick_labels(axes) == expected
    for ax in np.ravel(axes):
        assert hasattr(ax, "mpl")
        assert ax.get_facecolor() == (1.0, 1.0, 0.0, 1.0)


def test_title_and_sources_go_to_the_figure(brand):
    brand()
    ax = pd.DataFrame({"a": [1, 2]}).plot(title="T", sources="S", xlabel="X")
    texts = {text.get_gid(): text.get_text() for text in ax.figure.texts}
    assert texts == {"title": "T", "sources": "S"}
    assert ax.get_title() == ""
    assert ax.xaxis.label.get_color() == "red"


def test_a_brand_without_title_leaves_it_to_pandas(brand):
    mpl_brandpacker.configure(style_fn=style, pandas=True)
    ax = pd.DataFrame({"a": [1, 2]}).plot(title="T")
    assert ax.get_title() == "T"


def test_keywords_of_the_style_function_reach_it(brand):
    brand()
    ax = pd.DataFrame({"a": [1, 2]}).plot(face="blue")
    assert ax.get_facecolor() == (0.0, 0.0, 1.0, 1.0)


def test_reset_gives_pandas_back(brand):
    original = pd_mpl.core.MPLPlot.generate
    brand()
    assert pd_mpl.core.MPLPlot.generate is not original
    mpl_brandpacker.reset()
    assert pd_mpl.core.MPLPlot.generate is original
