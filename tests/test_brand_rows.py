"""Rows and distances of the header and the footer as values of a brand."""

import matplotlib

matplotlib.use("Agg")

import matplotlib.figure
import mplfigurekit as mfk
import pytest

import mpl_brandpacker as mbp

VALUES = {"colors": {"primary": "green"}, "cycle": ["primary"]}


def test_a_brand_has_rows_texts_and_distances():
    brand = mbp.Brand(
        **VALUES,
        header=[
            mfk.Row(
                [
                    mfk.Text("title", family="DejaVu Serif", weight=400),
                    mfk.Text("date", color="red", size=7),
                ]
            )
        ],
        spacing={"margin": 25},
        align_axes=True,
    )
    fig = brand.pyplot().figure()
    title, date = fig.set_title("Title"), fig.set_text("date", "June")
    fig.canvas.draw()
    assert title.get_fontfamily() == ["DejaVu Serif"]
    assert title.get_fontweight() == 400
    assert title.get_fontsize() == 13  # of the brand, since the row has no size
    assert (date.get_color(), date.get_fontsize()) == ("red", 7)
    left, _ = fig.header["title"].transform.transform((0, 0))
    assert left == pytest.approx(25 * fig.dpi / 72)
    assert brand.theme.align_axes
    bigger = brand.scaled(2).theme
    assert bigger.text_properties("date")["fontsize"] == 14
    assert bigger.text_properties("title")["fontsize"] == 26
    brand.deactivate()


@pytest.mark.parametrize(
    "values",
    [
        {"spacing": {"margins": 3}},
        {"scale": 0},
        {"scale": -1},
        {"body": "title"},
        {"panel": ["title"]},
        {"within": "page"},
    ],
)
def test_a_wrong_value_in_a_brand_fails_at_once(values):
    with pytest.raises(ValueError, match=r"margins|scale|body|panel|within"):
        mbp.Brand(**VALUES, **values)


# a page of 360 x 216 points
SMALL = {**VALUES, "figure_sizes_mm": {"full": (127, 76.2)}}


def draw_small(**values):
    """Draw a chart of a brand with *values*; return it and its pixels per point."""
    brand = mbp.Brand(**SMALL, **values)
    fig, ax = brand.pyplot().subplots()
    brand.deactivate()
    ax.set(xticks=[], yticks=[])
    fig.set_title("Figure")
    ax.set_title("Axes")
    fig.canvas.draw()
    return fig, ax, fig.dpi / 72


def test_a_brand_has_a_column_beside_the_axes():
    fig, ax, point = draw_small(
        body=mfk.Row([mfk.Col("title", width=3), "axes"]),
        spacing={"margin": 12, "column_gap": 24},
        rc={"figure.constrained_layout.use": True},
    )
    left = fig.body["title"].transform.transform((0, 0))[0] / point
    assert left == pytest.approx(12)
    # a quarter of the 360 - 2 * 12 points and one gap: 90, then the margin
    assert ax.bbox.x0 / point == pytest.approx(102)
    assert ax.bbox.x1 / point == pytest.approx(348)


@pytest.mark.parametrize("scale", [1, 2])
def test_a_brand_has_rows_around_each_axes(scale):
    _, ax, point = draw_small(
        panel=["title", "axes"], spacing={"panel_pad": 6}, scale=scale
    )
    (title,) = ax.texts
    distance = title.get_window_extent().y0 - ax.bbox.y1
    assert distance / point == pytest.approx(6 * scale)


@pytest.mark.parametrize("within", ["figure", "axes"])
def test_a_brand_says_where_the_header_starts(within):
    fig, ax, point = draw_small(within=within)
    left = fig.header["title"].transform.transform((0, 0))[0]
    # the margin of 10 points, or the axes at 1/8 of the 360 points
    assert left / point == pytest.approx({"figure": 10, "axes": 45}[within])
    assert ax.bbox.x0 / point == pytest.approx(45)


@pytest.mark.parametrize("scale", [1, 2])
@pytest.mark.parametrize(
    ("values", "size"),
    [
        ({}, 9),  # as the body
        ({"rc": {"legend.fontsize": 7}}, 7),
        ({"legend": {"fontsize": 8}}, 8),
        ({"rc": {"legend.fontsize": 7}, "legend": {"fontsize": 8}}, 8),
    ],
)
def test_legends_and_line_labels_have_one_size_scaled_once(values, size, scale):
    brand = mbp.Brand(**VALUES, **values, scale=scale)
    _, ax = brand.pyplot().subplots()
    ax.plot([1, 2], label="line")
    texts = [*ax.legend().get_texts(), *ax.line_label().texts]
    brand.deactivate()
    assert [text.get_fontsize() for text in texts] == [size * scale] * 2


@pytest.mark.parametrize("panel", [None, ["axes", "legend"]])
def test_a_brand_has_the_look_of_its_legends(panel):
    brand = mbp.Brand(**VALUES, panel=panel, legend={"title": "Key"})
    _, ax = brand.pyplot().subplots()
    ax.bar([1, 2], [1, 2], label="bar")
    legend = ax.legend()
    brand.deactivate()
    assert legend.get_title().get_text() == "Key"


@pytest.mark.parametrize("scale", [1, 2])
@pytest.mark.parametrize("name", ["pyplot", "apply"])
def test_a_named_font_size_is_relative_to_the_body_of_the_brand(name, scale):
    brand = mbp.Brand(
        **VALUES,
        font_sizes={"body": 9},
        legend={"fontsize": "small"},
        source=[("Source:", {"fontsize": "small"}), " {}"],
        scale=scale,
    )
    if name == "pyplot":
        fig, ax = brand.pyplot().subplots()
        brand.deactivate()
    else:  # the rcParams are those of matplotlib, with a font size of 10
        fig = matplotlib.figure.Figure()
        ax = brand.apply(fig).subplots()
    ax.plot([1, 2], label="line")
    (text,) = ax.legend().get_texts()
    # "small" is 1 / 1.2, so 7.5 points for a body of 9
    assert text.get_fontsize() == pytest.approx(7.5 * scale, abs=0.01)
    (_, look), *_ = fig.set_source("Bank").get_parts()
    assert look["fontsize"] == pytest.approx(7.5 * scale, abs=0.01)


@pytest.mark.parametrize("scale", [1, 2])
@pytest.mark.parametrize(
    ("rc", "size", "weight", "color"),
    [
        ({}, 8, "bold", "navy"),
        ({"axes.titlesize": 12, "axes.titleweight": "normal"}, 12, "normal", "navy"),
        ({"axes.titlesize": "large", "axes.titlecolor": "red"}, 9.6, "bold", "red"),
        ({"axes.titlecolor": "auto"}, 8, "bold", "navy"),
    ],
)
@pytest.mark.parametrize("panel", [None, ["title", "axes"]])
def test_the_title_of_an_axes_looks_the_same_in_a_panel(
    panel, rc, size, weight, color, scale
):
    brand = mbp.Brand(
        colors={"text": "navy"},
        cycle=["green"],
        font_sizes={"body": 8},
        rc=rc,
        panel=panel,
        scale=scale,
    )
    plt = brand.pyplot()
    fig, ax = plt.subplots()
    title = ax.set_title("Axes")
    look = title.get_fontsize(), title.get_fontweight(), title.get_color()
    plt.close(fig)
    brand.deactivate()
    assert look == (pytest.approx(size * scale, abs=0.01), weight, color)


def test_words_have_a_look_of_their_own():
    bold = {"fontweight": "bold"}
    brand = mbp.Brand(**VALUES, source=[("Source:", bold), " {}"])
    plt = brand.pyplot()
    fig = plt.figure()
    made = {
        "title": plt.title([("Exports", {"color": "red"}), " grew"]),
        "subtitle": plt.subtitle(["In ", ("CHF", bold)]),
        "footnote": plt.footnote([("Note:", bold), " Made up"]),
        "source": plt.source(["Bank, ", ("own", {"color": "red"}), " numbers"]),
    }
    fig.canvas.draw()
    brand.deactivate()
    texts = {name: text.get_text() for name, text in made.items()}
    assert texts == {
        "title": "Exports grew",
        "subtitle": "In CHF",
        "footnote": "Note: Made up",
        "source": "Source: Bank, own numbers",
    }
    assert fig.get_suptitle() == "Exports grew"
    assert made["title"].get_parts()[0] == ("Exports", {"color": "red"})
    assert made["source"].get_parts()[0] == ("Source:", bold)
