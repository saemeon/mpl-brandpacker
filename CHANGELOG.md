# Changelog

All notable changes to mplbrandkit are documented here. The format is
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project
follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.2.0] - 2026-12-30

A brand is now one Python file of values. Brand packages made for 0.1 do not work with
this version: write a new brand file with `python -m mplbrandkit.create_brand`.

### Added

- `Brand`: a brand as one Python file of values, for charts and tables. Use it with
  `brand.pyplot()`, with `brand.activate()` for every pyplot figure (also of pandas,
  seaborn and unchanged code), or with `brand.apply(fig)` for an existing figure.
- `python -m mplbrandkit run --brand acme.py script.py` runs a script with a brand,
  without a change of the script.
- `python -m mplbrandkit autoload acme.py` writes a `matplotlibrc`, so that all
  scripts and notebooks of a folder have the brand.
- `Brand(logo=...)` puts a logo into the header or the footer, and `Brand(wrap=True)`
  breaks long titles and notes into lines.
- `Brand(header=..., footer=...)` lists the rows of the header and the footer: texts,
  also with names of your own, the logo, the legend of the figure and lines, above each
  other or in columns (`mfk.Row`, `mfk.Col`).
  `mfk.Text("title", weight="normal")` has the look of a text; `spacing` and
  `align_axes` set the distances.
- `Brand(body=..., panel=..., within=...)`: items beside the axes, rows around each
  single axes, and a header that starts and ends with the axes. `spacing` has
  `panel_pad`. `ax.set_title` and `ax.legend` fill the rows of a panel.
- Words with a look of their own in the title, the notes and `Brand(source=...)`: give a
  list of parts, e.g. `[("Note:", {"fontweight": "bold"}), " Provisional"]`.
- `Brand(legend=...)`: the look of all legends. `ax.line_label()` of mplfigurekit labels
  lines at their ends.
- `brand.scaled(1.5)`: all but the figure size larger, e.g. for slides.
- `fig.header.transform` and `fig.footer.transform`, to draw on the header and the footer.
- A warning if a text of the header or the footer has too little room.
- A gallery of brands and examples in the documentation.
- `Figure` and `Axes`: real matplotlib classes, to subclass for more than values.
- The dependency [mplfigurekit](https://github.com/saemeon/mplfigurekit): title,
  subtitle, footnote and source line for new figures and for figures of pandas, seaborn
  and other tools. The axes, their labels, a suptitle and figure legends are fitted
  between them.

### Changed

- The package is now called mplbrandkit; it was mpl-brandpacker. Install `mplbrandkit` and
  write `import mplbrandkit as mbk`.
- `create_brand` writes one file, `<name>.py`, instead of a package. Its options
  `--output`, `--author`, `--email` and `--description` are gone; `--folder` is new.
- Needs Python 3.13, matplotlib 3.11 and pandas 2.2.3 or newer.

### Removed

- `configure`, `reset`, `brand_method`, `BrandFigure`, `BrandAxes`, `ColorsBase`,
  `FigsizesBase`, `SizesBase` and `PrintableEnum`, with their modules `axes`, `colors`,
  `figsizes`, `figure`, `pandas`, `patcher`, `pyplot`, `sizes`, `style`, `tables` and
  `utils`, and the template of a brand package. `Brand` replaces them.

## [0.1.0] - 2026-12-29

Branded tables: a brand can give its tables a look, as it does for its charts.
Existing brand packages run without changes.

### Added

- `configure(table_theme=...)`: `plt.table(df)` draws a pandas DataFrame as a
  branded table with [mpltablekit](https://github.com/saemeon/mpltablekit).
  Without a theme, `plt.table` stays matplotlib's.
- The extra `mpl-brandpacker[table]` installs mpltablekit. It needs Python 3.11
  or newer; on 3.10 the extra installs nothing.
- The brand template has a `tables.py` with an example theme, and depends on the
  extra.
- Type annotations on all public functions.

### Fixed

- The demo of the brand template ran into an error at its first chart.

[Unreleased]: https://github.com/saemeon/mplbrandkit/compare/v0.2.0...HEAD
[0.2.0]: https://github.com/saemeon/mplbrandkit/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/saemeon/mplbrandkit/compare/v0.0.2...v0.1.0
