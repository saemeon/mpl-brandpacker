"""
Texts in a column at the side
=============================

``body`` puts the texts beside the axes, and ``panel`` gives each axes a title and a
legend of its own. Long texts break into lines in their column.
"""

# %%
import mplfigurekit as mfk

import mpl_brandpacker as mbp

brand = mbp.Brand(
    colors={
        "plum": "#6d2e6b",
        "teal": "#2a9d8f",
        "text": "#2b2b33",
        "muted": "#6c6c78",
        "grid": "#e8e6ea",
    },
    cycle=["plum", "teal"],
    font_sizes={"title": 13, "subtitle": 9, "body": 9, "note": 7.5},
    figure_sizes_mm={"wide": (190, 85)},
    header=[],
    footer=[],
    body=mfk.Row(
        [
            mfk.Col(
                ["title", mfk.Space(4), "subtitle", mfk.Space(4), "source"], width=3
            ),
            "axes",
        ],
        va="top",
    ),
    panel=["title", "axes", "legend"],
    spacing={"margin": 12, "column_gap": 18, "panel_pad": 5},
    wrap=True,
    rc={"figure.constrained_layout.use": True},
)

# %%
plt = brand.pyplot()
years = range(2021, 2027)

fig, (left, right) = plt.subplots(1, 2, sharey=True)
left.plot(years, [52, 55, 54, 60, 66, 71], label="Books")
left.plot(years, [20, 24, 30, 31, 38, 47], label="Audio books")
right.plot(years, [61, 60, 58, 59, 57, 58], label="Books")
right.plot(years, [12, 13, 17, 18, 21, 24], label="Audio books")
for ax, name in [(left, "Town library"), (right, "School library")]:
    ax.set_xticks([2021, 2023, 2025])
    ax.set_title(name)
    ax.legend()
plt.title("Audio books bring readers back to the town library")
plt.subtitle(
    "Loans in thousand per year. The school library lends mostly printed books."
)
_ = plt.source("Made-up data")
