# Changelog

All notable changes to mpl-brandpacker are documented here. The format is
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project
follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Fixed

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
