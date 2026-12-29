"""Rows and distances of the header and the footer as values of a brand."""

import matplotlib

matplotlib.use("Agg")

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
    "values", [{"spacing": {"margins": 3}}, {"scale": 0}, {"scale": -1}]
)
def test_a_wrong_value_in_a_brand_fails_at_once(values):
    with pytest.raises(ValueError, match=r"margins|scale"):
        mbp.Brand(**VALUES, **values)
