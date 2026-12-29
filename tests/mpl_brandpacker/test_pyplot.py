"""The brand pyplot hands out matplotlib's own objects, and each hook works alone."""

import inspect

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot
import pytest

import mpl_brandpacker
from mpl_brandpacker.axes import BrandAxes
from mpl_brandpacker.figure import BrandFigure

FACE = (1.0, 1.0, 0.0, 1.0)


@pytest.fixture
def plt():
    mpl_brandpacker.reset()
    mpl_brandpacker.configure()
    import mpl_brandpacker.pyplot as plt

    yield plt
    plt.close("all")
    mpl_brandpacker.reset()


def test_classes_are_those_of_matplotlib(plt):
    foreign = [
        name
        for name, obj in vars(matplotlib.pyplot).items()
        if inspect.isclass(obj)
        and not name.startswith("_")
        and hasattr(plt, name)
        and getattr(plt, name) is not obj
    ]
    assert foreign == []


def test_axis_accepts_a_locator_from_the_brand_pyplot(plt):
    _fig, ax = plt.subplots()
    locator = plt.MaxNLocator(5)
    ax.xaxis.set_major_locator(locator)
    assert ax.xaxis.get_major_locator() is locator


def test_matplotlib_pyplot_stays_unbranded(plt):
    fig, _ax = matplotlib.pyplot.subplots()
    assert not hasattr(fig, "mpl")


@pytest.mark.parametrize("figure_cls", [None, BrandFigure])
@pytest.mark.parametrize("axes_cls", [None, BrandAxes])
def test_style_fn_works_without_the_classes(plt, figure_cls, axes_cls):
    mpl_brandpacker.reset()
    mpl_brandpacker.configure(
        figure_cls=figure_cls,
        axes_cls=axes_cls,
        style_fn=lambda ax: ax.set_facecolor("yellow"),
    )
    _fig, ax = plt.subplots()
    assert ax.get_facecolor() == FACE
