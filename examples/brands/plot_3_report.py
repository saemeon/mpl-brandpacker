"""
Report with a logo and key figures
==================================

The header has the logo, a row of key figures and the legend. A figure that leaves the
key figures out has no empty room for them.
"""

# %%
import mplfigurekit as mfk
import numpy as np

import mpl_brandpacker as mbp

# A leaf as the logo; the path of a PNG file works too
y, x = np.mgrid[-1:1:300j, -1:1:300j]
logo = np.zeros((300, 300, 4))
logo[..., :3] = (0.04, 0.43, 0.31)
logo[..., 3] = (np.hypot(x - 0.45, y - 0.45) < 1.2) & (
    np.hypot(x + 0.45, y + 0.45) < 1.2
)

number = {"fontsize": 16, "fontweight": "bold", "color": "#0b6e4f"}

brand = mbp.Brand(
    colors={
        "green": "#0b6e4f",
        "orange": "#d97706",
        "blue": "#4c78a8",
        "text": "#22303c",
        "muted": "#66727e",
        "grid": "#e3e8e6",
    },
    cycle=["green", "orange", "blue"],
    font_sizes={"title": 13, "subtitle": 9.5, "body": 9, "note": 8},
    figure_sizes_mm={"page": (165, 110)},
    header=[
        mfk.Row([["title", "subtitle"], mfk.Col("logo", align="right")], va="center"),
        mfk.Line(0.6, color="#c9d3cf"),
        mfk.Row(
            [
                mfk.Col([mfk.Text("key 1", **number), "label 1"], width=3),
                mfk.Col([mfk.Text("key 2", **number), "label 2"], width=3),
                mfk.Col("legend", width=6, align="right"),
            ],
            gap=6,
        ),
    ],
    logo=logo,
    logo_height_mm=10,
    align_axes=True,
    rc={"figure.constrained_layout.use": True},
)

# %%
# With key figures
# ----------------

plt = brand.pyplot()
years = np.arange(2019, 2027)
solar = np.array([4, 6, 9, 14, 21, 27, 35, 44])
wind = np.array([11, 12, 14, 15, 19, 21, 24, 26])

fig, ax = plt.subplots()
ax.bar(years, solar, label="Solar")
ax.bar(years, wind, bottom=solar, label="Wind")
plt.title("Solar power has overtaken wind power")
plt.subtitle("Production in TWh")
plt.source("Made-up data")
for name, text in {
    "key 1": "44 TWh",
    "label 1": "from the sun in 2026",
    "key 2": "+26 %",
    "label 2": "more than in 2025",
}.items():
    fig.set_text(name, text)
_ = fig.legend()

# %%
# Without them
# ------------

fig, ax = plt.subplots(figsize=(6.5, 3.4))
ax.plot(years, solar + wind)
plt.title("More power from sun and wind each year")
plt.subtitle("Production in TWh")
_ = plt.source("Made-up data")
