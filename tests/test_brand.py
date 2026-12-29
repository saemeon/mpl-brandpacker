"""One Brand, applied in each of the ways."""

import copy
import io
import pickle

import matplotlib

matplotlib.use("Agg")

import matplotlib.axes
import matplotlib.figure
import matplotlib.pyplot as mpl_plt
import mplfigurekit as mfk
import numpy as np
import pandas as pd
import pytest
from matplotlib.colors import to_hex
from matplotlib.pyplot import subplots as imported_earlier

import mpl_brandpacker as mbp

GREEN, ORANGE = "#0b6e4f", "#e07a1f"
VALUES = {
    "colors": {"primary": GREEN, "accent": ORANGE, "text": "#222222"},
    "cycle": ["primary", "accent"],
    "font": "DejaVu Serif",
    "font_sizes": {"title": 14, "body": 9},
    "figure_sizes_mm": {"full": (254, 127), "half": (127, 127)},
    "source": "Quelle: {}",
}


class Upper(mbp.Axes):
    def set_xlabel(self, xlabel, *args, **kwargs):
        return super().set_xlabel(xlabel.upper(), *args, **kwargs)


@pytest.fixture
def brand():
    return mbp.Brand(**VALUES)


@pytest.fixture(autouse=True)
def clean(brand):
    before = dict(matplotlib.rcParams)
    yield
    brand.deactivate()
    mpl_plt.close("all")
    assert dict(matplotlib.rcParams) == before


def first_line_color(ax):
    return to_hex(ax.plot([1, 2])[0].get_color())


# --- values ------------------------------------------------------------------


def test_values_become_rcparams(brand):
    rc = brand.rcparams
    assert rc["axes.prop_cycle"].by_key()["color"] == [GREEN, ORANGE]
    assert rc["font.family"][0] == "DejaVu Serif"
    assert rc["font.size"] == rc["xtick.labelsize"] == 9
    assert rc["figure.figsize"] == (10, 5)  # 254 mm x 127 mm
    assert rc["text.color"] == "#222222"


def test_rc_wins_over_the_other_values():
    brand = mbp.Brand(**VALUES, rc={"axes.grid": False, "lines.linewidth": 3})
    assert brand.rcparams["axes.grid"] is False
    assert brand.rcparams["lines.linewidth"] == 3


def test_figsize_is_in_inches(brand):
    assert brand.figsize("half") == (5, 5)
    with pytest.raises(KeyError, match="full, half"):
        brand.figsize("quarter")


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ({"colors": {"primary": "gren"}}, "gren"),
        ({"cycle": ["primry"]}, "primry"),
        ({"font_sizes": {"titel": 12}}, "titel"),
        ({"figure_sizes_mm": {}}, "figure_sizes_mm"),
        ({"axes_class": matplotlib.axes.Axes}, "axes_class"),
        ({"figure_class": matplotlib.figure.Figure}, "figure_class"),
        ({"rc": {"axes.gird": True}}, "axes.gird"),
    ],
)
def test_a_wrong_value_is_named(change, message):
    with pytest.raises((ValueError, TypeError, KeyError), match=message):
        mbp.Brand(**{**VALUES, **change})


@pytest.mark.parametrize("table", [False, True])
def test_a_scaled_brand_is_the_same_picture_in_another_size(table):
    logo = np.zeros((10, 20, 3))

    def draw(scale):
        brand = mbp.Brand(
            **VALUES,
            logo=logo,
            header=[
                mfk.Row([mfk.Text("title", size=15), mfk.Col("logo", align="right")]),
                mfk.Row(["subtitle", mfk.Text("date", color="red", size=7)], gap=6),
                mfk.Line(1, length=80, gap=5),
                "legend",
            ],
            body=mfk.Row([mfk.Col(["side", mfk.Space()], width=2), "axes"]),
            panel=["title", "axes", "legend"],
            spacing={"panel_pad": 5},
            legend={"fontsize": 8, "title": "Key", "title_fontsize": 7},
            square_keys=True,
            align_axes=True,
            rc={"figure.constrained_layout.use": True, "lines.linewidth": 2},
        ).scaled(scale)
        size = (4 * scale, 3 * scale)
        fig, ax = brand.pyplot().subplots(figsize=size, dpi=200 / scale)
        if table:
            pytest.importorskip("mpltablekit")
            ax.table(pd.DataFrame({"a": [1.5, 2], "b": [3, 4]}))
        else:
            ax.plot([1, 3, 2], marker="o", label="line")
            ax.bar([0, 1, 2], [1, 2, 1], label="bar", edgecolor="black")
            ax.errorbar([0, 1], [2, 2], 0.5, capsize=None)
            ax.boxplot([[1, 2, 3, 9]], positions=[3])
            # matplotlib rounds the number of ticks, which can differ by one
            ax.set(xlabel="x", ylabel="y", title="axes title", yticks=[0, 5, 10])
            fig.legend()
            ax.legend()
            # the kit does not know the scale of the brand here
            ax.line_label(pad=4 * scale, leader=False)
        fig.set_text("side", "Side")
        fig.set_title("Title")
        fig.set_subtitle("Subtitle")
        fig.set_text("date", "June")
        fig.set_source("Bank")
        fig.canvas.draw()
        brand.deactivate()
        return np.asarray(fig.canvas.buffer_rgba()).astype(int)

    assert abs(draw(1) - draw(2)).max() <= 3


def test_scaled_doubles_the_values(brand):
    big = brand.scaled(2)
    assert big.theme.column_gap == 16
    assert big.rcparams["figure.constrained_layout.w_pad"] == pytest.approx(
        6 / 72, 1e-3
    )
    assert big.rcparams["font.size"] == 18
    assert big.theme.title["fontsize"] == 28
    assert big.figsize("full") == brand.figsize("full")
    assert brand.rcparams["font.size"] == 9


# --- one result, whatever the way --------------------------------------------


def by_pyplot(brand):
    return brand.pyplot().subplots()


def by_activate(brand):
    brand.activate()
    return mpl_plt.subplots()


def by_activate_for_an_earlier_import(brand):
    brand.activate()
    return imported_earlier()


def by_apply(brand):
    fig, ax = mpl_plt.subplots()
    brand.apply(ax)
    return fig, ax


@pytest.mark.parametrize(
    "way", [by_pyplot, by_activate, by_activate_for_an_earlier_import, by_apply]
)
def test_each_way_gives_a_branded_figure(brand, way):
    fig, ax = way(brand)
    assert isinstance(fig, mbp.Figure)
    assert isinstance(ax, mbp.Axes)
    assert first_line_color(ax) == GREEN
    assert not ax.spines["top"].get_visible()
    assert ax.yaxis.get_gridlines()[0].get_visible()
    assert not ax.xaxis.get_gridlines()[0].get_visible()
    title = fig.set_title("Title")
    assert (title.get_fontsize(), title.get_color()) == (14, "#222222")
    assert title.get_fontfamily()[0] == "DejaVu Serif"
    assert fig.set_source("Bank").get_text() == "Quelle: Bank"
    fig.canvas.draw()
    label = ax.get_xticklabels()[0]
    assert label.get_fontsize() == 9
    assert label.get_fontfamily()[0] == "DejaVu Serif"


@pytest.mark.parametrize("way", [by_pyplot, by_activate, by_apply])
def test_own_axes_methods_work_in_each_way(way):
    brand = mbp.Brand(**VALUES, axes_class=Upper)
    _fig, ax = way(brand)
    assert ax.set_xlabel("time").get_text() == "TIME"
    brand.deactivate()


@pytest.mark.parametrize("way", [by_pyplot, by_activate, by_apply])
def test_lines_can_have_labels_in_each_way(brand, way):
    fig, ax = way(brand)
    (line,) = ax.plot([1, 2], label="line")
    ax.margins(x=0)
    (text,) = ax.line_label().texts
    fig.canvas.draw()
    box = text.get_window_extent()
    assert text.get_color() == line.get_color()
    # beside the end of the line, 4 points from the axes
    assert box.x0 == pytest.approx(ax.bbox.x1 + 4 * fig.dpi / 72, abs=1)
    assert (box.y0 + box.y1) / 2 == pytest.approx(
        ax.transData.transform((1, 2))[1], abs=1
    )


@pytest.mark.parametrize("way", [by_pyplot, by_activate, by_apply])
@pytest.mark.parametrize(
    "clone", [copy.deepcopy, lambda fig: pickle.loads(pickle.dumps(fig))]
)
def test_figures_can_be_copied(brand, way, clone):
    fig, ax = way(brand)
    ax.plot([1, 2])
    fig.set_title("Title")
    twin = clone(fig)
    twin.savefig(io.BytesIO())
    assert isinstance(twin.axes[0], mbp.Axes)
    assert twin.set_source("Bank").get_text() == "Quelle: Bank"


# --- pyplot() ----------------------------------------------------------------


def test_pyplot_has_functions_for_the_texts(brand):
    plt = brand.pyplot()
    fig, ax = plt.subplots()
    plt.title("Title", loc="left", pad=3, fontdict={"color": "red"}, size=20)
    plt.subtitle("Subtitle")
    plt.footnote("Note")
    plt.source("Bank")
    texts = [text.get_text() for text in fig.texts]
    assert texts == ["Title", "Subtitle", "Note", "Quelle: Bank"]
    assert (fig.texts[0].get_color(), fig.texts[0].get_fontsize()) == ("red", 20)
    assert ax.get_title() == ""
    assert plt.gcf() is fig
    assert plt.gca() is ax


def test_pyplot_brands_a_current_figure_of_another_tool(brand):
    plt = brand.pyplot()
    ax = pd.DataFrame({"a": [1, 2]}).plot()
    assert not isinstance(ax.figure, mbp.Figure)
    plt.title("Title")
    assert isinstance(ax.figure, mbp.Figure)
    assert ax.figure.texts[0].get_text() == "Title"


def test_pyplot_leaves_the_functions_of_matplotlib_alone(brand):
    names = ("figure", "gcf", "title", "table", "subplots")
    before = [getattr(mpl_plt, name) for name in names]
    plt = brand.pyplot()
    assert [getattr(mpl_plt, name) for name in names] == before
    assert plt.MaxNLocator is mpl_plt.MaxNLocator
    assert type(mpl_plt.figure()) is matplotlib.figure.Figure


def test_two_brands_side_by_side(brand):
    other = mbp.Brand(**{**VALUES, "source": "Fuente: {}"})
    first, second = brand.pyplot(), other.pyplot()
    assert first.figure().set_source("X").get_text() == "Quelle: X"
    assert second.figure().set_source("X").get_text() == "Fuente: X"
    figures = first.figure(), second.figure(), first.figure()
    assert [fig.brand for fig in figures] == [brand, other, brand]


# --- activate() --------------------------------------------------------------


def test_activate_reaches_figures_of_other_tools(brand):
    brand.activate()
    ax = pd.DataFrame({"a": [1, 2]}).plot()
    assert isinstance(ax.figure, mbp.Figure)
    assert to_hex(ax.lines[0].get_color()) == GREEN


def test_the_grid_of_pandas_is_that_of_the_brand(brand):
    # pandas asks for the grid in both directions
    brand.activate()
    ax = pd.DataFrame({"a": [1, 2]}).plot()
    assert ax.yaxis.get_gridlines()[0].get_visible()
    assert not ax.xaxis.get_gridlines()[0].get_visible()
    ax.grid(axis="x")
    assert ax.xaxis.get_gridlines()[0].get_visible()


def test_activate_keeps_the_title_of_the_axes(brand):
    brand.activate()
    fig, ax = mpl_plt.subplots()
    mpl_plt.title("axes")
    assert ax.get_title(loc="left") + ax.get_title() == "axes"
    mpl_plt.suptitle("figure", x=0.5, y=1.02, ha="center")
    assert fig.get_suptitle() == "figure"
    assert [text.get_color() for text in fig.texts] == ["#222222"]
    fig.canvas.draw()
    assert fig.texts[0].get_position()[0] < 0.1  # where the brand puts it


@pytest.fixture
def panel_brand():
    brand = mbp.Brand(**VALUES, panel=["title", "axes", "legend"])
    yield brand
    brand.deactivate()


def get_titles(fig):
    """Return the title of the figure and those of its axes, in their panels."""
    panels = [ax.get_text("title") for ax in fig.axes]
    return fig.get_text("title"), panels


def test_plt_title_of_the_brand_is_that_of_the_figure_also_with_panels(panel_brand):
    plt = panel_brand.pyplot()
    fig, axs = plt.subplots(1, 2)
    plt.title("figure")
    axs[0].set_title("left")
    axs[1].set_title("right")
    assert get_titles(fig) == ("figure", ["left", "right"])


def test_plt_title_of_matplotlib_is_that_of_the_axes_also_with_panels(panel_brand):
    panel_brand.activate()
    fig, _ = mpl_plt.subplots()
    mpl_plt.title("axes")
    mpl_plt.suptitle("figure")
    assert get_titles(fig) == ("figure", ["axes"])


def test_titles_of_pandas_go_where_pandas_means_them(panel_brand):
    panel_brand.activate()
    df = pd.DataFrame({"a": [1, 2], "b": [2, 1]})
    assert get_titles(df.plot(title="x").figure) == ("", ["x"])
    several = df.plot(title="x", subplots=True)[0].figure
    assert get_titles(several) == ("x", ["", ""])
    each = df.plot(title=["x", "y"], subplots=True)[0].figure
    assert get_titles(each) == ("", ["x", "y"])


def test_apply_leaves_a_title_that_is_there_in_its_place(panel_brand):
    fig, ax = mpl_plt.subplots()
    ax.set_title("before")
    panel_brand.apply(fig)
    assert (ax.title.get_text(), get_titles(fig)) == ("before", ("", [""]))


def test_deactivate_gives_matplotlib_back(brand):
    before = dict(matplotlib.rcParams)
    brand.activate()
    brand.activate()
    brand.deactivate()
    assert dict(matplotlib.rcParams) == before
    assert type(mpl_plt.figure()) is matplotlib.figure.Figure


def test_another_brand_replaces_the_active_one(brand):
    other = mbp.Brand(**{**VALUES, "cycle": ["accent"]})
    brand.activate()
    other.activate()
    assert first_line_color(mpl_plt.subplots()[1]) == ORANGE
    brand.deactivate()  # not the active one: nothing happens
    assert first_line_color(mpl_plt.subplots()[1]) == ORANGE
    other.deactivate()


def test_pyplot_of_the_active_brand_keeps_it_active(brand):
    brand.activate()
    brand.pyplot()
    assert isinstance(mpl_plt.figure(), mbp.Figure)


# --- apply() -----------------------------------------------------------------


def test_apply_styles_what_is_there_already(brand):
    fig, ax = mpl_plt.subplots()
    ax.plot([1, 2])
    ax.set_title("axes title")
    own = ax.text(0, 1, "mono", family="monospace")
    assert brand.apply(fig) is fig
    assert ax.title.get_fontfamily()[0] == "DejaVu Serif"
    assert own.get_fontfamily() == ["monospace"]


def test_no_grid_over_an_image(brand):
    late, late_ax = mpl_plt.subplots()
    late_ax.imshow(np.eye(3))
    brand.apply(late)
    _fig, early_ax = brand.pyplot().subplots()
    early_ax.imshow(np.eye(3))
    for ax in (late_ax, early_ax):
        assert not ax.yaxis.get_gridlines()[0].get_visible()


# --- tables ------------------------------------------------------------------


@pytest.mark.parametrize("way", [by_pyplot, by_activate, by_apply])
def test_a_dataframe_becomes_a_branded_table(brand, way):
    pytest.importorskip("mpltablekit", reason="draws a table")
    fig, ax = way(brand)
    df = pd.DataFrame({"a": [1.5], "b": [2.5]})
    assert ax.table(df, formats={"a": "{:.2f}"}) is not None
    fig.canvas.draw()
    cells = ax.tables[0].get_celld().values()
    colors = {cell.get_text().get_text(): cell.get_text().get_color() for cell in cells}
    assert colors["a"] == "white"
    assert colors["1.50"] == "#222222"
    assert GREEN in {to_hex(cell.get_facecolor()) for cell in cells}
    assert not ax.axison


def test_plt_table(brand):
    pytest.importorskip("mpltablekit", reason="draws a table")
    df = pd.DataFrame({"a": [1.5]})
    plt = brand.pyplot()
    plt.figure()
    assert plt.table(df, formats={"a": "{:.2f}"}) is not None
    brand.activate()
    mpl_plt.figure()
    mpl_plt.table(df)
    mpl_plt.savefig(io.BytesIO())


def test_other_tables_stay_those_of_matplotlib(brand):
    plt = brand.pyplot()
    plt.figure()
    table = plt.table(cellText=[["1"]], loc="center")
    assert type(table) is matplotlib.table.Table


# --- logo and wrapping -------------------------------------------------------


@pytest.mark.parametrize("way", [by_pyplot, by_activate, by_apply])
def test_each_figure_has_the_logo_of_the_brand(tmp_path, way):
    mpl_plt.imsave(tmp_path / "logo.png", np.zeros((10, 20, 3)))
    brand = mbp.Brand(**VALUES, logo=tmp_path / "logo.png", logo_height_mm=25.4)
    fig, _ax = way(brand)
    fig.canvas.draw()
    box = fig.artists[0].get_window_extent()
    assert (box.width, box.height) == pytest.approx((2 * fig.dpi, fig.dpi))
    brand.deactivate()


def test_a_file_that_is_no_image_is_named(tmp_path):
    (tmp_path / "logo.svg").write_text("<svg/>")
    with pytest.raises(ValueError, match=r"logo\.svg"):
        mbp.Brand(**VALUES, logo=tmp_path / "logo.svg")
    with pytest.raises(FileNotFoundError):
        mbp.Brand(**VALUES, logo=tmp_path / "missing.png")


@pytest.mark.parametrize("wrap", [False, True])
def test_wrap_is_a_choice_of_the_brand(wrap):
    brand = mbp.Brand(**VALUES, wrap=wrap)
    fig = brand.pyplot().figure()
    title = fig.set_title("word " * 100)
    fig.canvas.draw()
    assert bool(title.get_window_extent().x1 <= fig.bbox.x1) == wrap
    brand.deactivate()


# --- settings of the user, several brands ------------------------------------


@pytest.mark.parametrize("way", ["pyplot", "activate"])
def test_settings_after_the_brand_win(brand, way):
    plt = brand.pyplot() if way == "pyplot" else (brand.activate(), mpl_plt)[1]
    changed = {
        "axes.prop_cycle": matplotlib.cycler(color=["red"]),
        "axes.spines.left": True,
        "axes.grid": False,
        "xtick.labelsize": 20,
    }
    with plt.rc_context(changed):
        _fig, ax = plt.subplots()
    assert ax.plot([1, 2])[0].get_color() == "red"
    assert ax.spines["left"].get_visible()
    assert not ax.yaxis.get_gridlines()[0].get_visible()
    assert ax.xaxis.get_ticklabels()[0].get_fontsize() == 20


def test_a_pyplot_uses_the_size_and_fonts_of_its_own_brand(brand):
    other = mbp.Brand(
        **{**VALUES, "font": "DejaVu Sans Mono", "figure_sizes_mm": {"s": (127, 127)}}
    )
    first, second = brand.pyplot(), other.pyplot()
    for plt, size, font in [
        (first, (10, 5), "DejaVu Serif"),
        (second, (5, 5), "DejaVu Sans Mono"),
        (first, (10, 5), "DejaVu Serif"),
    ]:
        fig, ax = plt.subplots()
        assert tuple(fig.get_size_inches()) == size
        assert ax.xaxis.label.get_fontfamily()[0] == font


def test_a_second_brand_replaces_the_fonts_of_the_first(brand):
    brand.activate()
    _fig, ax = mpl_plt.subplots()
    mbp.Brand(**{**VALUES, "font": "DejaVu Sans Mono"}).apply(ax)
    assert ax.xaxis.label.get_fontfamily()[0] == "DejaVu Sans Mono"


def test_the_grid_of_a_3d_axes_can_be_switched_off(brand):
    brand.activate()
    ax = mpl_plt.figure().add_subplot(projection="3d")
    assert ax._draw_grid
    ax.grid(False)
    assert not ax._draw_grid


def test_title_takes_the_positional_arguments_of_matplotlib(brand):
    plt = brand.pyplot()
    fig = plt.figure()
    plt.title("Title", {"fontsize": 20}, "center")
    assert fig.texts[0].get_fontsize() == 20
