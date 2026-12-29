"""Rows of the header and the footer."""

import dataclasses
import io
import itertools
import pickle
import unittest.mock
import warnings

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pytest
from matplotlib.patches import Rectangle

import mpl_brandpacker as mbp
from mpl_brandpacker import mplfigurekit as mfk

LOGO = np.zeros((10, 30, 4))  # three times as wide as high
LOGO[..., 0] = LOGO[..., 3] = 1
WORDS = "Several words that need more than one line in a small figure " * 2


@pytest.fixture(autouse=True)
def close():
    yield
    plt.close("all")


def make(header=None, footer=None, layout="constrained", figsize=(5, 4), **theme):
    """Return a figure of 360 x 288 points, with one point per pixel."""
    fig, ax = plt.subplots(
        FigureClass=mfk.Figure, figsize=figsize, dpi=72, layout=layout
    )
    for name in ("One", "Two", "Three"):
        ax.plot([1, 2], label=name)
    fig.theme = mfk.Theme(header=header, footer=footer, **theme)
    return fig


def box(fig, name, band="header"):
    """Return left, bottom, right and top of an item, in points as it is drawn."""
    corners = getattr(fig, band)[name].transform.transform([(0, 0), (1, 1)])
    return corners.ravel() * 72 / fig.dpi


def whole(fig, band="header"):
    corners = getattr(fig, band).transform.transform([(0, 0), (1, 1)])
    return corners.ravel() * 72 / fig.dpi


def drawn(artist):
    return artist.get_window_extent().extents


# --- places ------------------------------------------------------------------


def test_items_lie_at_the_left_the_centre_and_the_right():
    fig = make(
        [mfk.Row(["a", mfk.Col("b", align="center"), mfk.Col("c", align="right")])]
    )
    texts = [fig.set_text(name, name * 3) for name in "abc"]
    fig.canvas.draw()
    a, b, c = (box(fig, name) for name in "abc")
    assert a[0] == pytest.approx(10)
    assert (b[0] + b[2]) / 2 == pytest.approx(180)
    assert c[2] == pytest.approx(350)
    for name, text in zip("abc", texts, strict=True):
        np.testing.assert_allclose(drawn(text), box(fig, name), atol=1e-6)


def test_margins_gaps_and_pad_are_in_points():
    header = ["title", mfk.Line(2), mfk.Line(4, gap=20)]
    fig = make(header, layout="none", margin=(11, 12, 13, 14), gap=5, pad=(6, 7))
    fig.set_title("Title")
    fig.set_source("Bank")
    fig.canvas.draw()
    title = box(fig, "title")
    assert title[0] == pytest.approx(11)
    assert title[3] == pytest.approx(288 - 14)
    first, second = (line.get_window_extent() for line in fig._mfk_lines[:2])
    # the middle of a line of 2 points, 5 below the title; then 20 below that line
    assert first.y0 == pytest.approx(title[1] - 5 - 1, abs=1.1)
    assert first.y0 - second.y0 == pytest.approx(1 + 20 + 2)
    assert (first.x0, first.x1) == pytest.approx((11, 360 - 13), abs=1.1)
    assert whole(fig)[1] == pytest.approx(title[1] - 5 - 2 - 20 - 4 - 6)
    assert box(fig, "source", "footer")[1] == pytest.approx(12)
    assert whole(fig, "footer")[3] == pytest.approx(box(fig, "source", "footer")[3] + 7)


@pytest.mark.parametrize("va", ["top", "center", "bottom"])
def test_items_align_in_their_row(va):
    header = [mfk.Row(["logo", "title"], va=va)]
    fig = make(header, logo=LOGO, logo_height=60)
    fig.set_title("Title")
    fig.canvas.draw()
    logo, title = box(fig, "logo"), box(fig, "title")
    pick = {"top": lambda b: b[3], "bottom": lambda b: b[1]}
    pick["center"] = lambda b: (b[1] + b[3]) / 2
    assert pick[va](logo) == pytest.approx(pick[va](title))


def test_texts_of_two_sizes_share_the_baseline():
    fig = make([mfk.Row(["title", mfk.Col("date", align="right")])])
    title = fig.set_title("HHH", fontsize=30)
    date = fig.set_text("date", "HHH", fontsize=8)
    fig.canvas.draw()
    # letters without a tail end at the baseline
    pixels = np.asarray(fig.canvas.buffer_rgba())[..., 0]
    bottoms = []
    for text in (title, date):
        x0, _, x1, _ = drawn(text).astype(int)
        rows = np.nonzero((pixels[:44, x0:x1] < 160).any(axis=1))[0]
        bottoms.append(rows.max())
    assert abs(bottoms[0] - bottoms[1]) <= 1


def test_a_list_at_the_right_is_aligned_right():
    fig = make([mfk.Row(["title", mfk.Col(["date", "author"], align="right")])])
    fig.set_title("Title")
    fig.set_text("date", "June")
    fig.set_text("author", "A longer name")
    fig.canvas.draw()
    assert box(fig, "date")[2] == pytest.approx(350)
    assert box(fig, "author")[2] == pytest.approx(350)
    assert box(fig, "author")[3] <= box(fig, "date")[1] + 1e-6


def test_what_a_figure_does_not_have_takes_no_room():
    full, less, plain = (
        make(
            [
                mfk.Row(["title", mfk.Col("date", align="right")]),
                mfk.Line(),
                "subtitle",
                "legend",
            ]
        ),
        make(
            [
                mfk.Row(["title", mfk.Col("date", align="right")]),
                mfk.Line(),
                "subtitle",
                "legend",
            ]
        ),
        make(["title", mfk.Line()]),
    )
    for fig in (full, less, plain):
        fig.set_title("Title")
    full.set_subtitle("Subtitle")
    full.legend()
    for fig in (full, less, plain):
        fig.canvas.draw()
    np.testing.assert_allclose(whole(less), whole(plain))
    assert whole(full)[1] < whole(less)[1] - 20


def test_a_header_with_lines_only_is_empty():
    fig = make([mfk.Line()])
    fig.canvas.draw()
    # a text drawn at its right corner stays at the right of the figure
    np.testing.assert_allclose(whole(fig), [0, 288, 360, 288], atol=1e-9)
    assert not any(line.get_visible() for line in fig._mfk_lines)


# --- columns -----------------------------------------------------------------

# 340 points between the margins, 8 between two columns: a twelfth is 348 / 12 = 29


def test_columns_with_a_width_line_up_over_the_rows():
    fig = make(
        [
            mfk.Row([mfk.Col("a", width=3), mfk.Col("b", width=3), "c"]),
            mfk.Row([mfk.Col("d", width=6), mfk.Col("e", width=6, align="right")]),
            mfk.Row([mfk.Col("absent", width=6), mfk.Col("f", width=6)]),
            mfk.Row([mfk.Col(width=3), "g"]),
        ]
    )
    for name in "abcdefg":
        fig.set_text(name, name)
    fig.canvas.draw()
    left = {name: box(fig, name)[0] for name in "abcdefg"}
    assert left["a"] == left["d"] == pytest.approx(10)
    assert left["b"] == left["g"] == pytest.approx(10 + 3 * 29)
    assert left["c"] == left["f"] == pytest.approx(10 + 6 * 29)
    assert box(fig, "e")[2] == pytest.approx(350)


def test_columns_without_a_width_are_equal_if_their_items_fit():
    fig = make([mfk.Row(list("abcd"))])
    for name in "abcd":
        fig.set_text(name, name)
    fig.canvas.draw()
    lefts = [box(fig, name)[0] for name in "abcd"]
    assert lefts == pytest.approx([10, 97, 184, 271])


def test_a_column_that_needs_more_gets_the_spare_room_of_the_others():
    fig = make([mfk.Row(["a", "b", "c"])])
    fig.set_text("a", "W" * 16, fontsize=12, wrap=True)
    fig.set_text("b", "b")
    fig.set_text("c", "c")
    fig.canvas.draw()
    a, b, c = (box(fig, name) for name in "abc")
    assert a[2] - a[0] > 340 / 3  # more than its share, and still on one line
    assert a[3] - a[1] < 20
    assert b[0] == pytest.approx(a[2] + 8)
    assert c[0] - b[0] == pytest.approx((350 - b[0] + 8) / 2)


def test_a_text_wraps_in_its_column():
    fig = make([mfk.Row([mfk.Col("title", width=4), "date"])])
    fig.set_title(WORDS, wrap=True)
    fig.set_text("date", "June")
    fig.canvas.draw()
    assert box(fig, "title")[2] <= 10 + 4 * 29 - 8 + 0.1
    assert box(fig, "date")[0] == pytest.approx(10 + 4 * 29)


@pytest.mark.parametrize("align", ["left", "center", "right"])
def test_a_text_too_wide_for_its_column_warns(align):
    cols = ["a", mfk.Col("b", width=2, align=align), "c"]
    fig = make([mfk.Row(cols)])
    for name in "ac":
        fig.set_text(name, name)
    fig.set_text("b", "W" * 9)
    with pytest.warns(UserWarning, match=r"\['b'\]"):
        fig.canvas.draw()


def test_a_row_can_hold_rows_and_a_col_can_be_a_row():
    inner = mfk.Row(["b", mfk.Col("c", align="right")])
    fig = make(
        [
            mfk.Row(["a", mfk.Col(["title", inner], width=6)]),
            mfk.Col("d", align="center"),
        ]
    )
    fig.set_title("Title")
    for name in "abcd":
        fig.set_text(name, name)
    fig.canvas.draw()
    assert box(fig, "title")[0] == box(fig, "b")[0] == pytest.approx(10 + 6 * 29)
    assert box(fig, "c")[2] == pytest.approx(350)
    assert (box(fig, "d")[0] + box(fig, "d")[2]) / 2 == pytest.approx(180)


@pytest.mark.parametrize(
    ("inner", "wide"),
    [
        ([mfk.Col("a", width=3), mfk.Col("b", width=9)], ("a", 6)),
        ([mfk.Col("a", width=6), "b"], ("b", 12)),
        (["a", "b"], ("a", 22)),
    ],
)
def test_a_row_in_a_column_gets_the_room_that_its_columns_need(inner, wide):
    fig = make([mfk.Row([mfk.Row(inner), "c"])])
    for name in "abc":
        fig.set_text(name, "W" * (wide[1] if name == wide[0] else 1), fontsize=10)
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        fig.canvas.draw()
    a, b, c = (box(fig, name) for name in "abc")
    assert b[0] >= a[2] + 8 - 1e-6
    assert c[0] >= b[2] + 8 - 1e-6


@pytest.mark.parametrize("beside", [[mfk.Line(), "a"], mfk.Row(["a", "b"])])
def test_a_column_leaves_its_neighbour_the_room_it_does_not_need(beside):
    fig = make([mfk.Row([beside, "title"])])
    fig.set_text("a", "a")
    title = fig.set_title("Some words of more than a half", wrap=True, fontsize=14)
    fig.canvas.draw()
    assert drawn(title)[2] - drawn(title)[0] > 170
    assert drawn(title)[3] - drawn(title)[1] < 24


def test_a_row_is_as_high_as_its_items_on_one_baseline():
    fig = make([mfk.Row(["a", mfk.Col("logo", align="right")])], logo=LOGO)
    fig.set_text("a", "gyp", fontsize=20)
    fig.canvas.draw()
    lowest = min(box(fig, "a")[1], box(fig, "logo")[1])
    assert whole(fig)[1] == pytest.approx(lowest - 8)


def test_a_line_fills_its_column():
    fig = make([mfk.Row([mfk.Line(), mfk.Col("a", width=6)], va="center")])
    fig.set_text("a", "a")
    fig.canvas.draw()
    (line,) = (line for line in fig._mfk_lines if line.get_visible())
    assert line.get_xdata() == pytest.approx([10, 10 + 6 * 29 - 8])


# --- too little room ---------------------------------------------------------


def test_a_text_that_wraps_makes_room_for_its_neighbour():
    fig = make(
        [mfk.Row(["title", mfk.Col("date", align="right")])], title={"wrap": True}
    )
    fig.set_title(WORDS)
    fig.set_text("date", "June 2026")
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        for width in np.arange(3, 6, 0.1):  # so that some lines end near the date
            fig.set_size_inches(width, 4)
            fig.canvas.draw()
            assert box(fig, "title")[2] <= box(fig, "date")[0] - 8 + 0.1
            assert box(fig, "date")[2] == pytest.approx(width * 72 - 10)


def test_two_long_texts_share_the_room():
    fig = make([mfk.Row(["title", mfk.Col("date", align="right")])])
    fig.set_title(WORDS, wrap=True)
    fig.set_text("date", WORDS, wrap=True, fontsize=13)
    fig.canvas.draw()
    title, date = box(fig, "title"), box(fig, "date")
    assert title[2] <= date[0] - 7
    assert title[2] - title[0] > 100
    assert date[2] - date[0] > 100


@pytest.mark.parametrize("dpi", [72, 100, 133, 200])
@pytest.mark.parametrize("side", ["left", "center", "right"])
def test_a_text_that_fits_stays_on_one_line(side, dpi):
    fig = make([mfk.Row([mfk.Col("title", align=side), "date"])], figsize=(6, 4))
    fig.set_dpi(dpi)
    fig.set_text("date", "June 2026", wrap=True)
    for size in (8, 11, 13):
        fig.set_title("Rail traffic recovers", wrap=True, fontsize=size)
        fig.canvas.draw()
        _, bottom, _, top = box(fig, "title")
        assert top - bottom < 1.6 * size


def test_a_list_has_the_baseline_of_its_last_text():
    fig = make([mfk.Row([["title", "subtitle"], mfk.Col("date", align="right")])])
    fig.set_title("Title")
    fig.set_subtitle("Same", fontsize=10)
    fig.set_text("date", "Same", fontsize=10)
    fig.canvas.draw()
    np.testing.assert_allclose(
        box(fig, "subtitle")[[1, 3]], box(fig, "date")[[1, 3]], atol=1e-6
    )


@pytest.mark.parametrize("text", ["Unbreakable" * 6, WORDS])
def test_a_text_without_room_warns(text):
    fig = make([mfk.Row(["title", mfk.Col("date", align="right")])])
    fig.set_title(text, wrap=text != WORDS)
    fig.set_text("date", "June 2026")
    with pytest.warns(UserWarning, match=r"\['title'\]"):
        fig.canvas.draw()


def test_a_long_item_pushes_the_centre_aside():
    fig = make(
        [mfk.Row(["a", mfk.Col("b", align="center"), mfk.Col("c", align="right")])]
    )
    for name, text in {"a": "W" * 14, "b": "bbb", "c": "ccc"}.items():
        fig.set_text(name, text, fontsize=12)
    fig.canvas.draw()
    a, b, c = (box(fig, name) for name in "abc")
    assert a[2] > 150
    assert b[0] >= a[2] + 8 - 1e-6
    assert b[2] <= c[0] - 8 + 1e-6


# --- legend ------------------------------------------------------------------


def columns(legend):
    return len({round(text.get_window_extent().x0) for text in legend.get_texts()})


def test_the_legend_is_a_row_with_as_many_columns_as_fit():
    fig = make(["title", "legend"])
    fig.set_title("Title")
    legend = fig.legend()
    fig.canvas.draw()
    assert columns(legend) == 3
    np.testing.assert_allclose(drawn(legend), box(fig, "legend"), atol=1e-6)
    assert box(fig, "legend")[3] == pytest.approx(box(fig, "title")[1] - 3)
    top = fig.axes[0].get_tightbbox().y1
    assert top <= whole(fig)[1] + 0.5

    fig.set_size_inches(1.5, 4)
    fig.canvas.draw()
    assert columns(legend) == 1
    assert drawn(legend)[2] <= 108 - 10
    fig.set_size_inches(5, 4)
    fig.canvas.draw()
    assert columns(legend) == 3


def test_a_legend_with_five_entries_fills_the_first_columns_first():
    fig = make(["legend"], figsize=(2.4, 4))
    handles = [*fig.axes[0].lines, *fig.axes[0].lines]
    legend = fig.legend(handles[:5], ["aaaaaaaaaa", "b", "c", "d", "e"])
    fig.canvas.draw()
    tops = [round(text.get_window_extent().y1) for text in legend.get_texts()]
    lefts = [round(text.get_window_extent().x0) for text in legend.get_texts()]
    assert columns(legend) == 2
    assert lefts[0] == lefts[1] == lefts[2] < lefts[3] == lefts[4]
    assert tops[3:] == pytest.approx(tops[:2], abs=2)
    assert tops[0] > tops[1] + 5 > tops[2] + 10


def test_the_columns_of_the_user_stay():
    fig = make(["legend"])
    legend = fig.legend(ncols=2)
    fig.canvas.draw()
    assert columns(legend) == 2


def test_a_second_legend_replaces_the_first_and_loc_is_that_of_matplotlib():
    fig = make(["legend"])
    fig.legend()
    second = fig.legend()
    assert fig.legends == [second]
    own = fig.legend(loc="lower right")
    fig.canvas.draw()
    assert fig.legends == [second, own]
    assert drawn(own)[2] > 300


def test_a_legend_without_a_row_is_that_of_matplotlib():
    fig = make()
    legend = fig.legend()
    fig.canvas.draw()
    assert drawn(legend)[2] > 300


# --- drawing on a transform --------------------------------------------------


def test_a_band_follows_the_header():
    fig = make(["title", "subtitle"])
    band = Rectangle((0, 0), 1, 1, transform=fig.header.transform, color="red")
    fig.add_artist(band).set_zorder(-1)
    fig.set_title("Title")
    fig.canvas.draw()
    low = drawn(band)
    np.testing.assert_allclose(low[[0, 2, 3]], [0, 360, 288])
    fig.set_subtitle("Subtitle")
    fig.canvas.draw()
    assert drawn(band)[1] < low[1]
    # the axes start below it
    assert fig.axes[0].get_tightbbox().y1 <= drawn(band)[1] + 0.5


def test_the_transform_is_right_after_a_crop_and_with_another_dpi():
    fig = rich()
    fig.canvas.draw()
    first = places(fig)[:-1]
    fig.savefig(io.BytesIO(), dpi=72, bbox_inches="tight")
    np.testing.assert_allclose(places(fig)[:-1], first, atol=1e-6)
    fig.set_dpi(144)
    np.testing.assert_allclose(places(fig)[:-1], first, atol=1e-6)


def test_an_unknown_item_has_no_transform():
    with pytest.raises(KeyError, match="titel"):
        _ = make().header["titel"]


# --- side margins ------------------------------------------------------------


@pytest.mark.parametrize("layout", ["constrained", "tight"])
def test_axes_can_keep_the_side_margins(layout):
    fig = make(layout=layout, margin=30, align_axes=True)
    fig.set_title("Title")
    fig.axes[0].set_ylabel("Label")
    fig.canvas.draw()
    first = fig.axes[0].get_tightbbox()
    assert (first.x0, first.x1) == pytest.approx((30, 330), abs=0.5)
    fig.canvas.draw()
    assert fig.axes[0].get_tightbbox().x0 == pytest.approx(first.x0, abs=1e-6)
    fig.set_title(None)
    fig.canvas.draw()
    assert fig.axes[0].get_tightbbox().x0 < 15


# --- the same at each draw ---------------------------------------------------


def rich(layout="constrained"):
    header = [
        mfk.Row([["title", "subtitle"], mfk.Col("logo", align="right")], va="top"),
        mfk.Line(),
        mfk.Row(["legend", mfk.Col("date", align="right")]),
    ]
    theme = {"logo": LOGO, "logo_height": 30, "title": {"wrap": True}}
    fig = make(header, layout=layout, align_axes=True, **theme)
    fig.set_title(WORDS)
    fig.set_subtitle("Subtitle")
    fig.set_text("date", "June")
    fig.set_source("Bank")
    fig.legend()
    fig.add_artist(Rectangle((0, 0), 1, 1, transform=fig.header.transform, alpha=0.2))
    return fig


def places(fig):
    names = ("title", "subtitle", "logo", "legend", "date")
    return np.array(
        [whole(fig), *(box(fig, name) for name in names), drawn(fig.axes[0])]
    )


@pytest.mark.parametrize("layout", ["none", "constrained", "tight"])
def test_a_saved_file_is_the_same_as_the_window(layout):
    fig = rich(layout)
    fig.canvas.draw()
    fig.canvas.draw()  # the tight layout of matplotlib settles its ticks late
    first = places(fig)
    for upper, lower in itertools.pairwise(["title", "subtitle", "legend"]):
        assert box(fig, lower)[3] <= box(fig, upper)[1] + 1e-6
    # letters are as wide as whole pixels in a window, and as they are in a PDF
    for file, tolerance in {"png": 1e-6, "pdf": 2, "svg": 2}.items():
        fig.savefig(io.BytesIO(), dpi=72, format=file)
        np.testing.assert_allclose(places(fig), first, atol=tolerance)
    # a crop moves the origin, and only that
    seen = []
    draw = fig.axes[0].draw
    fig.axes[0].draw = lambda r: (seen.append(places(fig)), draw(r))
    fig.savefig(io.BytesIO(), dpi=72, bbox_inches="tight")
    del fig.axes[0].draw
    for now in seen:
        moved = now - np.tile(now[0, :2] - first[0, :2], 2)
        np.testing.assert_allclose(moved, first, atol=1e-6)


def test_drawing_asks_for_no_further_draw():
    fig = rich()
    fig.canvas.draw()
    asked = []
    fig.stale_callback = lambda fig, stale: asked.append(stale)
    with unittest.mock.patch.object(matplotlib.figure.Figure, "draw"):
        fig.draw(fig.canvas.get_renderer())  # all but the drawing of matplotlib
    assert asked == []
    fig.stale_callback = None
    count = len(fig.artists)
    fig.canvas.draw()
    assert len(fig.artists) == count


def test_a_copy_has_the_same_header():
    fig = rich()
    fig.canvas.draw()
    copy = pickle.loads(pickle.dumps(fig))
    copy.canvas.draw()
    np.testing.assert_allclose(places(copy), places(fig), atol=1e-6)


def test_clear_and_another_theme_start_anew():
    fig = rich()
    fig.canvas.draw()
    fig.theme = dataclasses.replace(fig.theme, header=["title"], logo=None)
    with pytest.warns(UserWarning, match="not shown"):
        fig.canvas.draw()
    shown = [text.get_text() for text in fig.texts if text.get_visible()]
    assert shown == [WORDS, "Source: Bank"]
    assert not any(line.get_visible() for line in fig._mfk_lines)
    fig.theme = mfk.Theme(header=["title", "subtitle", "date"])
    with pytest.warns(UserWarning, match="legend"):
        fig.legends[0].set_visible(True)
        fig.canvas.draw()
    assert box(fig, "date")[3] > box(fig, "date")[1]
    fig.clear()
    fig.set_title("New")
    fig.canvas.draw()
    assert len(fig.texts) == 1


# --- wrong values ------------------------------------------------------------


@pytest.mark.parametrize(
    ("values", "error"),
    [
        ({"header": "title"}, TypeError),
        ({"header": ["title", 5]}, TypeError),
        ({"header": ["title"], "footer": ["title"]}, ValueError),
        ({"header": ["title"], "logo": LOGO, "footer": []}, ValueError),
        ({"margin": (1, 2)}, ValueError),
        ({"pad": (1, 2, 3)}, ValueError),
        ({"header": [mfk.Text("title"), "title"]}, ValueError),
    ],
)
def test_a_wrong_theme_fails_at_once(values, error):
    with pytest.raises(error):
        mfk.Theme(**values)


def test_other_wrong_values_fail_at_once():
    with pytest.raises(ValueError, match="middle"):
        mfk.Row("title", va="middle")
    with pytest.raises(ValueError, match="middle"):
        mfk.Col("title", align="middle")
    for width in (0, 13, -1):
        with pytest.raises(ValueError, match="twelfths"):
            mfk.Col("title", width=width)
    for cols in (
        [mfk.Col("a", width=8), mfk.Col("b", width=5)],
        [mfk.Col("a", width=12), "b"],
    ):
        with pytest.raises(ValueError, match="twelfths"):
            mfk.Row(cols)
    with pytest.raises(ValueError, match="set_logo"):
        make().set_text("logo", "x")
    with pytest.raises(ValueError, match="logo"):
        mfk.Text("logo")
    with pytest.raises(ValueError, match="wieght"):
        mfk.Text("title", wieght="bold")


def test_the_look_in_a_row_wins_over_the_theme_and_a_call_over_both():
    header = [mfk.Row([mfk.Text("title", size=20, color="red"), "date"])]
    theme = {"title": {"fontsize": 8, "weight": "normal"}, "text": {"color": "blue"}}
    fig = make(header, **theme)
    title, date = fig.set_title("Title"), fig.set_text("date", "June")
    assert (title.get_fontsize(), title.get_color()) == (20, "red")
    assert title.get_fontweight() == "normal"
    assert date.get_color() == "blue"
    assert fig.set_title("Title", color="green").get_color() == "green"
    fig.canvas.draw()
    assert box(fig, "title")[0] == pytest.approx(10)


# --- brand -------------------------------------------------------------------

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
    assert box(fig, "title")[0] == pytest.approx(25)
    assert brand.theme.align_axes
    bigger = brand.scaled(2).theme
    assert bigger.text_properties("date")["fontsize"] == 14
    assert bigger.text_properties("title")["fontsize"] == 26
    brand.deactivate()


@pytest.mark.parametrize(
    "values", [{"spacing": {"margins": 3}}, {"scale": 0}, {"scale": -1}]
)
def test_a_wrong_value_in_a_brand_fails_at_once(values):
    with pytest.raises(ValueError, match=r"margins|scale"):
        mbp.Brand(**VALUES, **values)
