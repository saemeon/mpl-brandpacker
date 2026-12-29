"""
Journal
=======

A serif font, texts in the middle, and thin lines above and below the chart. The lines
are rows of the header and the footer.
"""

# %%
import mplfigurekit as mfk
import pandas as pd

import mpl_brandpacker as mbp

brand = mbp.Brand(
    colors={
        "ink": "#26221d",
        "red": "#9c2f2f",
        "sand": "#b89b6a",
        "text": "#26221d",
        "muted": "#6b6259",
        "grid": "#e6e0d6",
    },
    cycle=["red", "ink", "sand"],
    font="STIXGeneral",
    font_sizes={"title": 17, "subtitle": 11.5, "body": 10.5, "note": 9.5},
    figure_sizes_mm={"column": (150, 100)},
    header=[
        mfk.Line(0.8, color="#26221d"),
        mfk.Col(
            [
                mfk.Text("title", fontweight="normal"),
                mfk.Text("subtitle", fontstyle="italic"),
            ],
            align="center",
        ),
    ],
    footer=[
        mfk.Line(0.4, color="#26221d"),
        mfk.Row(["source", mfk.Col("issue", align="right")]),
    ],
    spacing={"margin": 12, "gap": 5, "pad": 10},
    align_axes=True,
    rc={"figure.constrained_layout.use": True},
)

# %%
# A chart
# -------
# ``"issue"`` is a text with a name of our own; ``fig.set_text`` fills it.

plt = brand.pyplot()
years = range(2018, 2027)

fig, ax = plt.subplots()
ax.plot(years, [41, 42, 45, 44, 48, 53, 55, 61, 66], label="Letters read")
ax.plot(years, [40, 38, 37, 35, 34, 30, 31, 28, 27], label="Letters written")
ax.line_label()
plt.title("We read more than we write")
plt.subtitle("Letters per person and year")
plt.source("Made-up data")
_ = fig.set_text("issue", "No. 12, June 2026")

# %%
# A table
# -------

letters = pd.DataFrame(
    {"Read": [66, 58, 71], "Written": [27, 31, 22]},
    index=pd.Index(["All", "Town", "Country"], name="Place"),
)
fig = plt.figure(figsize=(5.9, 2.6))
plt.table(letters)
plt.title("Letters in town and country")
plt.subtitle("Per person, 2026")
plt.source("Made-up data")
_ = fig.set_text("issue", "No. 12, June 2026")
