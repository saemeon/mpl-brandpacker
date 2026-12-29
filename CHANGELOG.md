# Changelog

All notable changes to mpl-brandpacker are documented here. The format is
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project
follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed

- `configure(stylesheet=...)` applies the stylesheet of the folder. Before, it only
  registered it, so the brand's font and colours had no effect. It also takes the path
  of one `.mplstyle` file, and `reset()` restores the `rcParams`. The style also
  reaches charts made with `matplotlib.pyplot`.
- `df.plot(title=..., sources=...)` sets the brand's title and sources, if the brand
  has `set_title` and `set_sources`; the same holds for `subtitle` and `footnote`.
- The brand template has no line above the title any more.
- Needs Python 3.13, matplotlib 3.9.2, pandas 2.2.3 and numpy 2.1 or newer.

### Fixed

- `configure(pandas=True)`: every `df.plot()` failed on pandas 2.2 and newer.
- In a brand made from the template, title and subtitle lay on top of each other.
- In such a brand, `plt.plot`, `plt.xlabel`, `plt.legend` and `plt.table` drew into the
  header after `plt.title`. Header and footer are no longer in `fig.axes`.
- In such a brand, `plt.title("...", fontsize=14)` and polar plots raised an error, and
  five or more rows of axes had no room.
- `plt.MaxNLocator` and the other tick classes of the brand's pyplot are matplotlib's
  own. Before, `ax.xaxis.set_major_locator(plt.MaxNLocator(5))` raised a `TypeError`.
- `configure(style_fn=...)` works without `figure_cls` and `axes_cls`.
- No deprecation warning on matplotlib 3.11.
- The quick start of the README runs as written.
- `create_brand` puts the name of the new brand in its type stub `pyplot.pyi`
  too. Before, the stub imported `my_brand`, so an editor could not resolve it.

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

[Unreleased]: https://github.com/saemeon/mpl-brandpacker/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/saemeon/mpl-brandpacker/compare/v0.0.2...v0.1.0
