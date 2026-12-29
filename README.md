[![PyPI](https://img.shields.io/pypi/v/mpl-brandpacker)](https://pypi.org/project/mpl-brandpacker/)
[![Python](https://img.shields.io/pypi/pyversions/mpl-brandpacker)](https://pypi.org/project/mpl-brandpacker/)
[![Docs](https://img.shields.io/badge/docs-saemeon.github.io%2Fmpl--brandpacker-blue)](https://saemeon.github.io/mpl-brandpacker/)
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

**Full documentation, with a gallery of brands, at [saemeon.github.io/mpl-brandpacker](https://saemeon.github.io/mpl-brandpacker/)**

<!-- docs: start -->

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

<!-- docs: guide -->

There are three ways to apply a brand:

| Way | Reaches | Title of the figure |
|---|---|---|
| `plt = brand.pyplot()` | figures made with this `plt` | `plt.title` |
| `brand.activate()` | every pyplot figure from now on, also those of pandas, seaborn and code that does not know the brand | `plt.suptitle`; `plt.title` stays the title of the axes |
| `brand.apply(fig)` | one existing figure; its data keep their colours | `fig.set_title` |

- `brand.activate()` patches nothing. It sets matplotlib's rcParams, with a function in `figure.hooks` that matplotlib calls for each new pyplot figure. `brand.deactivate()` restores them.
- `brand.pyplot()` sets the rcParams too, so its colours and fonts also reach plots made with `matplotlib.pyplot`.
- A `Figure()` made without pyplot needs `brand.apply(fig)`.
- `ax.set_title` is always the title of that axes, also in pandas and seaborn, which call it for `df.plot(title="...")` and for the titles of facets. Only the `plt.title` of `brand.pyplot()` is the title of the figure.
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

Words can have a look of their own: give a text as a list of parts, e.g. `plt.footnote([("Note:", {"fontweight": "bold"}), " Provisional"])`; `Brand(source=...)` takes such a list too.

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
import mplfigurekit as mfk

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
- `Brand(within="axes")` starts and ends these rows with the axes, and not at the margins of the figure.

To draw something else, use the place of the header, or of one item, as the transform. There, (0, 0) is the lower left corner and (1, 1) the upper right one. A drawing takes no room of its own, and it follows the header:

```python
from matplotlib.patches import Rectangle

band = Rectangle((0, 0), 1, 1, transform=fig.header.transform, color="#e8f1ec")
fig.add_artist(band).set_zorder(-1)  # behind the texts
badge = fig.header["date"].transform
```

## Beside the axes, and around each axes

`body` puts items beside the axes, and `panel` puts rows around each single axes. In both, `"axes"` is the place of the axes:

```python
brand = mbp.Brand(
    ...,
    body=mfk.Row([mfk.Col(["title", "subtitle"], width=3), "axes"]),
    panel=["title", "axes", "legend"],
    spacing={"panel_pad": 4},  # between an axes and its rows, in points
    wrap=True,
    rc={"figure.constrained_layout.use": True},  # makes room for the panels
)

plt = brand.pyplot()
fig, (left, right) = plt.subplots(1, 2, sharey=True)
left.plot([1, 2, 4], label="Sales")
right.plot([1, 3, 3], label="Sales")
plt.title("Sales grew most in the north")  # the figure
plt.subtitle("In CHF million")
left.set_title("North")  # one axes
right.set_title("South")
left.legend()
```

![Two line charts with a title each, and the title of the figure in a column at their left](https://raw.githubusercontent.com/saemeon/mpl-brandpacker/main/docs/assets/body_and_panels.png)

- Without a `panel`, `ax.set_title` and `ax.legend` are those of matplotlib. With it, they go into their rows. With a place of your own, e.g. `loc="left"`, they are placed as in matplotlib; pandas does so for its legends.
- `ax.set_text("subtitle", "...")` fills further rows of a panel, in the look of the notes. The title of a panel looks as that of an axes without one: bold, in the size of the body. The `axes.title*` of `rc` change both.
- `brand.apply(fig)` leaves titles and legends that are there already in their places.

`mfk.Image`, `mfk.Space` and coloured rows and columns also go into these lists; see the [gallery of mplfigurekit](https://saemeon.github.io/mplfigurekit/auto_examples/index.html).

### Legends

`legend` sets the look of all legends once, with the properties of [`matplotlib.legend.Legend`](https://matplotlib.org/stable/api/legend_api.html):

```python
brand = mbp.Brand(
    ...,
    legend={"fontsize": 8, "handletextpad": 0.5, "labelcolor": "0.3"},
)
```

Set legends here, and not with `legend.*` in `rc`: `legend` wins, also over the rows of a header or a panel, and an argument of `ax.legend` wins over both. Without a `fontsize`, a legend has that of the body; a size with a name, e.g. `"small"`, is relative to it.

`ax.line_label()` writes the names of lines at their ends, in their colours, instead of a legend.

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

The header and the footer come from [mplfigurekit](https://github.com/saemeon/mplfigurekit), a package of its own. It works on any matplotlib figure and needs no `Brand`.
