[![PyPI](https://img.shields.io/pypi/v/mpl-brandpacker)](https://pypi.org/project/mpl-brandpacker/)
[![Python](https://img.shields.io/pypi/pyversions/mpl-brandpacker)](https://pypi.org/project/mpl-brandpacker/)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![matplotlib](https://img.shields.io/badge/matplotlib-11557C?logo=plotly&logoColor=white)](https://matplotlib.org/)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![uv](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/uv/main/assets/badge/v0.json)](https://github.com/astral-sh/uv)
[![ty](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ty/main/assets/badge/v0.json)](https://github.com/astral-sh/ty)
[![prek](https://img.shields.io/badge/prek-checked-blue)](https://github.com/saemeon/prek)

# mpl-brandpacker

Write the design of your organisation as one Python file of values. Your matplotlib charts and tables then have it, also those that pandas or seaborn draw.

![A line chart with the title, subtitle, colours and source line of an example brand](https://raw.githubusercontent.com/saemeon/mpl-brandpacker/main/docs/assets/brand_chart.png)

The package is in its alpha stage: its interface may still change.

## Install

```bash
pip install mpl-brandpacker
pip install "mpl-brandpacker[table]"  # with tables
```

It needs Python 3.13 and matplotlib 3.11 or newer.

## Define a brand

```bash
python -m mpl_brandpacker.create_brand acme
```

This writes `acme.py` with example values. Change them, then run the file to see a chart and a table. In short, it is this:

```python
# acme.py
import mpl_brandpacker as mbp

brand = mbp.Brand(
    colors={"primary": "#0b6e4f", "accent": "#e07a1f", "text": "#22303c"},
    cycle=["primary", "accent"],
    font="Georgia",
    font_sizes={"title": 13, "body": 9},
    figure_sizes_mm={"full": (160, 90), "half": (80, 80)},
    source="Source: {}",
)
```

## Use it

```python
from acme import brand

plt = brand.pyplot()
fig, ax = plt.subplots(figsize=brand.figsize("half"))
ax.plot([1, 2, 4])
plt.title("Quarterly revenue")
plt.subtitle("In CHF million")
plt.source("Annual report")
```

There are three ways to apply a brand:

| Way | Reaches | Title of the figure |
|---|---|---|
| `plt = brand.pyplot()` | figures made with this `plt` | `plt.title` |
| `brand.activate()` | every pyplot figure from now on, also those of pandas, seaborn and code that does not know the brand | `plt.suptitle`; `plt.title` stays the title of the axes |
| `brand.apply(fig)` | one existing figure; its data keep their colours | `fig.set_title` |

- `brand.activate()` patches nothing. It sets matplotlib's rcParams, with a function in `figure.hooks` that matplotlib calls for each new pyplot figure. `brand.deactivate()` restores them.
- `brand.pyplot()` sets the rcParams too, so its colours and fonts also reach plots made with `matplotlib.pyplot`.
- A `Figure()` made without pyplot needs `brand.apply(fig)`.
- With the pyplots of two brands in one program, the rcParams are those of the brand whose `plt` made the last figure.
- The axes of `mpl_toolkits.axes_grid1.ImageGrid` place themselves, so they do not make room for the header and the footer.
- `brand.scaled(1.5)` is the same brand with larger fonts, distances, lines and markers, e.g. for slides. The figure size stays, and so does a `table_theme` of your own.

## Use it without changing any code

To run one script with a brand:

```bash
python -m mpl_brandpacker run --brand acme.py script.py
```

Arguments after the script go to the script. `-m` before a name runs a module, as `python -m` does. Processes that the script starts itself do not get the brand; use the next way for these.

To give a brand to all scripts and notebooks of a folder:

```bash
python -m mpl_brandpacker autoload acme.py
```

This writes a `matplotlibrc` with the values of the brand. matplotlib reads this file when Python starts in that folder, so commit it with your code. Run the command again after a change of the brand; until then, a warning reminds you. For scripts that start in another folder, set the environment variable `MATPLOTLIBRC` to the path of the file.

In both ways, a brand can also be a module that is installed, e.g. `acme.design`, and `acme.py:dark` names another variable than `brand`. A brand that the code itself uses wins.

In all ways, a setting that the code makes later wins too, as in plain matplotlib: `plt.rcParams[...]`, `sns.set_palette(...)`, and also `sns.set_theme()`, which replaces the fonts and colours of the brand. Remove that call to keep them.

## Title, notes and logo

The title, subtitle, footnote and source line can be set at any time. When the figure is drawn, the axes are fitted between them.

Wrapping and the logo are off until you ask for them:

```python
brand = mbp.Brand(
    ...,
    wrap=True,  # long titles and notes break into lines
    logo=Path(__file__).parent / "logo.png",
    logo_corner="lower right",  # or "upper right"
)
```

`logo_height_mm` sets the size of the logo. matplotlib cannot read SVG files, so use a PNG file with at least 300 dpi. `fig.set_logo(None)` leaves the logo out of one figure, and `plt.title("...", wrap=True)` wraps one title.

## Your own header and footer

By default, the header holds the title and the subtitle, and the footer the footnote and the source line. For another header, list its rows from top to bottom:

```python
from mpl_brandpacker import mplfigurekit as mfk

brand = mbp.Brand(
    ...,
    header=[
        mfk.Row(
            [
                mfk.Text("title", weight="normal"),
                mfk.Col(mfk.Text("date", color="grey"), align="right"),
            ]
        ),
        "subtitle",
        mfk.Line(0.5, color="grey"),
        "legend",
    ],
    spacing={"margin": 10, "gap": 4, "column_gap": 8, "pad": 8},  # in points
    align_axes=True,  # the axes keep the side margins too
    rc={"figure.constrained_layout.use": True},  # align_axes needs this layout
)

plt = brand.pyplot()
fig, ax = plt.subplots()
ax.plot([1, 2, 4], label="Exports")
plt.title("Quarterly revenue")
fig.set_text("date", "June 2026")  # a text with a name of your own
fig.legend()  # goes into its row
```

![A line chart with a date beside the title, and a line and the legend below the subtitle](https://raw.githubusercontent.com/saemeon/mpl-brandpacker/main/docs/assets/header_rows.png)

- An item is the name of a text, `"logo"`, `"legend"`, a `Line`, or a list of these above each other. `Text` adds properties of matplotlib to a name; without them, the text has the font and colour of the brand.
- A `Row` puts its children side by side. A `Col` sets the `align` and the `width` of one of them, in twelfths of the row as in Dash Bootstrap: `mfk.Row([mfk.Col("logo", width=2), mfk.Col(["title", "subtitle"], width=10)])`. Columns with a width line up over the rows. Columns without one are equally wide, unless one needs more.
- What a figure does not have takes no room, except a column with a width.
- A legend gets as many columns as fit. A text with `wrap=True` breaks into lines before it reaches its neighbour. If an item still has too little room, a warning names it.
- `margin` can also be `(left, bottom, right, top)`, and `pad` `(header, footer)`. `Row` and `Line` take a `gap` of their own.

To draw something else, use the place of the header, or of one item, as the transform. There, (0, 0) is the lower left corner and (1, 1) the upper right one. A drawing takes no room of its own, and it follows the header:

```python
from matplotlib.patches import Rectangle

band = Rectangle((0, 0), 1, 1, transform=fig.header.transform, color="#e8f1ec")
fig.add_artist(band).set_zorder(-1)  # behind the texts
badge = fig.header["date"].transform
```

## Tables

`plt.table(df)` draws a pandas DataFrame in the design of the brand, with [mpltablekit](https://github.com/saemeon/mpltablekit). It returns the table of mpltablekit:

```python
table = plt.table(df)
table.rows[["Total"]].bold()
```

![A table with the title, subtitle, colours and source line of the same brand](https://raw.githubusercontent.com/saemeon/mpl-brandpacker/main/docs/assets/branded_table.png)

For another look, give the brand a `table_theme`. Any other call of `plt.table` stays that of matplotlib.

## More than values

Subclass `mbp.Axes` or `mbp.Figure` to change or add methods:

```python
class Axes(mbp.Axes):
    def set_xlabel(self, xlabel, *args, **kwargs):
        return super().set_xlabel(xlabel.upper(), *args, **kwargs)


brand = mbp.Brand(..., axes_class=Axes)
```

Further rcParams go into `mbp.Brand(..., rc={"lines.linewidth": 2})`.

## Header and footer for any figure

`mplfigurekit` puts a title, a subtitle, a footnote and a source line on a figure, and fits the axes between them. It needs no `Brand`.

```python
import seaborn as sns
from mpl_brandpacker import mplfigurekit as mfk

ax = sns.heatmap([[1, 2], [3, 4]])
mfk.apply(ax)  # gives the existing figure the kit's class
ax.figure.set_title("Quarterly revenue")
ax.figure.set_subtitle("In CHF million")
ax.figure.set_source("Annual report")
```

For a house style, subclass its classes, and use them for new figures too:

```python
class Axes(mfk.Axes):
    def set_style(self):  # runs once for each axes
        self.spines[["top", "right"]].set_visible(False)


class Figure(mfk.Figure):
    axes_class = Axes
    theme = mfk.Theme(title={"color": "#1a5276"})


fig, ax = plt.subplots(FigureClass=Figure)  # a new figure
mfk.apply(other_fig, Figure)  # an existing one
```
