"""Header, footer and brand classes on new and existing figures."""

import ast
import copy
import io
import itertools
import pickle
import unittest.mock
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.axes
import matplotlib.figure
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pytest
from matplotlib.layout_engine import LayoutEngine
from matplotlib.projections.polar import PolarAxes

from mpl_brandpacker import mplfigurekit as mfk


class Axes(mfk.Axes):
    COLOR = "#0b6e4f"

    def _upper(self, text):
        return text.upper()

    def set_xlabel(self, xlabel, *args, **kwargs):
        kwargs = {"color": self.COLOR, **kwargs}
        return super().set_xlabel(self._upper(xlabel), *args, **kwargs)

    def set_style(self):
        self.styled = getattr(self, "styled", 0) + 1


class Figure(mfk.Figure):
    axes_class = Axes
    theme = mfk.Theme(title={"color": "red"}, source_format="Quelle: {}")


class Other(mfk.Figure):
    pass


@pytest.fixture(autouse=True)
def close():
    yield
    plt.close("all")


def simple(**kwargs):
    fig, ax = plt.subplots(**kwargs)
    ax.plot([1, 2])
    ax.set(xlabel="x", ylabel="y", title="axes title")
    return fig


def grid(**kwargs):
    fig, axs = plt.subplots(5, 2, **kwargs)
    for ax in axs.flat:
        ax.set_xlabel("x")
    return fig


def image():
    fig, ax = plt.subplots()
    fig.colorbar(ax.imshow(np.eye(4)))
    return fig


def twin():
    fig = simple()
    fig.axes[0].twinx().plot([3, 1])
    return fig


def polar():
    return plt.subplots(subplot_kw={"projection": "polar"})[0]


def subfigures():
    fig = plt.figure()
    for sub in fig.subfigures(1, 2):
        sub.subplots().set_xlabel("x")
    return fig


def small():
    fig = simple(figsize=(3, 2))
    return fig


def with_suptitle(layout):
    fig = simple(layout=layout)
    fig.suptitle("suptitle")
    fig.supxlabel("supxlabel")
    return fig


def with_legend(layout, loc="upper right"):
    fig = simple(layout=layout)
    fig.legend(fig.axes[0].lines, ["line"], loc=loc)
    return fig


def pandas_bar():
    return pd.DataFrame({"a": [1, 2]}).plot(kind="bar").figure


FIGURES = {
    "simple": simple,
    "small": small,
    "grid": grid,
    "constrained": lambda: simple(layout="constrained"),
    "constrained grid": lambda: grid(layout="constrained"),
    "tight": lambda: simple(layout="tight"),
    "image": image,
    "twin": twin,
    "polar": polar,
    "subfigures": subfigures,
    "pandas": pandas_bar,
    "suptitle": lambda: with_suptitle("none"),
    "suptitle constrained": lambda: with_suptitle("constrained"),
    "suptitle tight": lambda: with_suptitle("tight"),
    "legend": lambda: with_legend("none"),
    "legend constrained": lambda: with_legend("constrained", "outside upper left"),
}
each_figure = pytest.mark.parametrize("make", FIGURES.values(), ids=FIGURES)


def extent(artist):
    return artist.get_tightbbox(artist.get_figure(root=True).canvas.get_renderer())


def positions(fig):
    """Return the positions in fractions of the figure, also for subfigures."""
    return np.array(
        [
            ax.get_position(original=True)
            .transformed(ax.get_figure().transSubfigure - fig.transFigure)
            .extents
            for ax in fig.axes
        ]
    )


# --- layout ------------------------------------------------------------------


@each_figure
def test_nothing_overlaps(make):
    fig = mfk.apply(make(), Figure)
    top = [fig.set_title("Title"), fig.set_subtitle("in CHF million")]
    bottom = [fig.set_footnote("Note"), fig.set_source("Bank")]
    fig.canvas.draw()

    height = fig.bbox.height
    stack = [extent(text) for text in top]
    others = [text for text in fig.texts if text not in top + bottom]
    middle = [extent(artist) for artist in [*fig.axes, *others, *fig.legends]]
    stack.append(matplotlib.transforms.Bbox.union(middle))
    stack += [extent(text) for text in bottom]
    assert stack[0].y1 <= height
    assert stack[-1].y0 >= 0
    for upper, lower in itertools.pairwise(stack):
        assert lower.y1 <= upper.y0 + 0.5
    assert all(ax.get_position().height > 0.02 for ax in fig.axes)


@each_figure
def test_without_texts_the_figure_is_that_of_matplotlib(make):
    expected = make()
    expected.canvas.draw()
    fig = mfk.apply(make(), mfk.Figure)
    fig.canvas.draw()
    assert np.array_equal(fig.canvas.buffer_rgba(), expected.canvas.buffer_rgba())


@each_figure
def test_layout_is_stable_and_can_be_undone(make):
    before = make()
    before.canvas.draw()
    fig = mfk.apply(make())
    fig.set_title("Title")
    fig.set_source("Bank")
    fig.canvas.draw()
    first = positions(fig)
    assert not np.allclose(first, positions(before))
    for _ in range(3):
        fig.canvas.draw()
    np.testing.assert_allclose(positions(fig), first, atol=1e-6)
    fig.set_title(None)
    fig.set_source("")
    fig.canvas.draw()
    np.testing.assert_allclose(positions(fig), positions(before), atol=1e-6)


@each_figure
def test_the_kit_asks_for_no_further_draw(make):
    # else an interactive window draws without end
    fig = mfk.apply(make())
    fig.set_title("Title")
    fig.set_source("Bank")
    asked = []
    fig.stale_callback = lambda fig, stale: asked.append(stale)
    with unittest.mock.patch.object(matplotlib.figure.Figure, "draw"):
        fig.draw(fig.canvas.get_renderer())  # all but the drawing of matplotlib
    assert asked == []
    assert fig.stale_callback is not None


@pytest.mark.parametrize("layout", ["none", "constrained", "tight"])
def test_the_title_can_come_first(layout):
    late = plt.figure(FigureClass=Figure, layout=layout)
    late.set_title("Title")
    late.canvas.draw()
    early = plt.figure(FigureClass=Figure, layout=layout)
    late.subplots(2, 1)
    early.subplots(2, 1)
    early.set_title("Title")
    late.canvas.draw()
    early.canvas.draw()
    np.testing.assert_allclose(positions(late), positions(early), atol=1e-6)


def test_a_legend_outside_the_axes_stays_outside():
    fig = mfk.apply(with_legend("constrained", "outside upper left"))
    fig.set_title("Title")
    fig.canvas.draw()
    assert extent(fig.axes[0]).y1 <= extent(fig.legends[0]).y0


def test_a_foreign_layout_engine_is_kept_as_the_layout():
    class Engine(LayoutEngine):
        _adjust_compatible = True
        _colorbar_gridspec = False

        def execute(self, fig):
            fig.axes[0].set_position([0.2, 0, 0.8, 1])

    fig = simple(layout=Engine())
    mfk.apply(fig)
    title = fig.set_title("Title")
    for _ in range(2):
        fig.canvas.draw()
        assert fig.axes[0].get_position().x0 == pytest.approx(0.2)
        assert extent(fig.axes[0]).y1 <= extent(title).y0


def test_the_header_is_as_high_as_its_texts():
    fig = mfk.apply(simple())
    title = fig.set_title("one line")
    fig.canvas.draw()
    one = fig.axes[0].get_position().y1
    title.set_text("two\nlines")
    fig.canvas.draw()
    two = fig.axes[0].get_position().y1
    title.set_fontsize(30)
    fig.canvas.draw()
    assert one > two > fig.axes[0].get_position().y1


def test_the_header_keeps_its_size_when_the_figure_grows():
    fig = mfk.apply(simple(figsize=(6, 4)))
    title = fig.set_title("Title")
    distances = []
    for size in [(6, 4), (12, 8)]:
        fig.set_size_inches(size)
        fig.canvas.draw()
        box = extent(title)
        distances.append((box.x0, fig.bbox.height - box.y1))
    np.testing.assert_allclose(distances[0], distances[1], atol=0.5)


def test_a_figure_too_small_for_its_texts_warns():
    fig = mfk.apply(simple(figsize=(3, 0.6)))
    fig.set_title("Title")
    fig.set_source("Bank")
    with pytest.warns(UserWarning, match="no room"):
        fig.canvas.draw()


def test_a_tight_crop_keeps_the_header():
    fig = mfk.apply(simple())
    fig.canvas.draw()
    plain = fig.get_tightbbox(fig.canvas.get_renderer()).height
    fig.set_title("Title")
    fig.set_source("Bank")
    fig.savefig(io.BytesIO(), bbox_inches="tight")
    assert fig.get_tightbbox(fig.canvas.get_renderer()).height > plain


# --- texts -------------------------------------------------------------------


def test_theme_and_arguments_style_the_texts():
    fig = plt.figure(FigureClass=Figure)
    title = fig.set_title("Title", fontsize=20)
    assert (title.get_color(), title.get_fontsize()) == ("red", 20)
    assert title.get_weight() == "bold"  # not in the theme of Figure: the default
    assert fig.set_source("Bank").get_text() == "Quelle: Bank"


def test_setting_a_text_again_replaces_it():
    fig = plt.figure(FigureClass=Figure)
    fig.set_title("first", fontsize=20)
    title = fig.set_title("second")
    assert [text.get_text() for text in fig.texts] == ["second"]
    assert title.get_fontsize() != 20


def test_clear_removes_the_header():
    fig = mfk.apply(simple())
    fig.set_title("Title")
    fig.canvas.draw()
    fig.clear()
    fig.subplots()
    fig.canvas.draw()
    expected = plt.subplots()[0]
    np.testing.assert_allclose(positions(fig), positions(expected))


# --- classes -----------------------------------------------------------------


def test_new_and_existing_figures_get_the_same_classes():
    new, new_ax = plt.subplots(FigureClass=Figure)
    old, old_ax = plt.subplots()
    assert mfk.apply(old, Figure) is old
    assert type(new) is type(old) is Figure
    assert type(new_ax) is type(old_ax) is Axes
    for ax in (new_ax, old_ax):
        label = ax.set_xlabel("time")
        assert (label.get_text(), label.get_color()) == ("TIME", Axes.COLOR)
        assert ax.styled == 1


def test_apply_takes_an_axes():
    _fig, ax = plt.subplots()
    assert mfk.apply(ax, Figure) is ax
    assert type(ax) is Axes
    assert type(ax.figure) is Figure


@pytest.mark.parametrize("new", [True, False])
def test_special_axes_keep_their_type(new):
    kwargs = {"FigureClass": Figure} if new else {}
    fig, ax = plt.subplots(subplot_kw={"projection": "polar"}, **kwargs)
    mfk.apply(fig, Figure)
    assert isinstance(ax, Axes)
    assert isinstance(ax, PolarAxes)
    ax.set_theta_zero_location("N")
    assert ax.set_xlabel("time").get_text() == "TIME"
    assert ax.styled == 1


def test_axes_in_subfigures_are_branded():
    fig = plt.figure(FigureClass=Figure)
    for sub in fig.subfigures(1, 2):
        assert isinstance(sub.subplots(), Axes)
    old = subfigures()
    mfk.apply(old, Figure)
    assert isinstance(old.subfigs[0].add_subplot(), Axes)
    assert all(isinstance(ax, Axes) for ax in old.axes)


def test_a_colorbar_is_not_styled():
    fig, ax = plt.subplots(FigureClass=Figure)
    bar = fig.colorbar(ax.imshow(np.eye(2)))
    assert not hasattr(bar.ax, "styled")


def test_another_brand_replaces_the_first():
    fig = polar()
    mfk.apply(fig, Figure)
    mfk.apply(fig, Other)
    assert type(fig) is Other
    assert not isinstance(fig.axes[0], Axes)
    assert isinstance(fig.axes[0], mfk.Axes)
    assert isinstance(fig.axes[0], PolarAxes)


@each_figure
@pytest.mark.parametrize(
    "clone", [copy.deepcopy, lambda fig: pickle.loads(pickle.dumps(fig))]
)
def test_figures_can_be_copied(make, clone):
    fig = mfk.apply(make(), Figure)
    fig.set_title("Title")
    fig.canvas.draw()
    twin = clone(fig)
    twin.canvas.draw()
    assert type(twin) is Figure
    assert [type(ax) for ax in twin.axes] == [type(ax) for ax in fig.axes]
    np.testing.assert_allclose(positions(twin), positions(fig), atol=1e-6)


def test_matplotlib_itself_stays_unchanged():
    plt.figure(FigureClass=Figure).subplots()
    fig, ax = plt.subplots()
    assert type(fig) is matplotlib.figure.Figure
    assert type(ax) is matplotlib.axes.Axes


def test_the_kit_does_not_depend_on_the_rest_of_the_package():
    # so it can become a package of its own
    for path in Path(mfk.__file__).parent.glob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.ImportFrom):
                assert node.level < 2
                assert "brandpacker" not in (node.module or "")
            elif isinstance(node, ast.Import):
                assert not any("brandpacker" in alias.name for alias in node.names)


@pytest.mark.parametrize("alias", ["size", "fontsize"])
def test_short_names_of_text_properties_win_over_the_theme(alias):
    fig = plt.figure(FigureClass=mfk.Figure)
    assert fig.set_title("Title", **{alias: 20}).get_fontsize() == 20


def test_theme_and_axes_class_can_be_set_on_one_figure():
    fig = plt.figure(FigureClass=mfk.Figure)
    fig.axes_class = Axes
    fig.theme = mfk.Theme(source_format="From {}")
    assert isinstance(fig.subplots(), Axes)
    assert fig.set_source("Bank").get_text() == "From Bank"
