# Changelog

All notable changes to mpl-brandpacker are documented here. The format is
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project
follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- `configure(table_theme=...)`: `plt.table(df)` draws a pandas DataFrame as a
  branded table with mpltablekit. The brand template has a `tables.py` with an
  example theme. The extra `mpl-brandpacker[table]` installs mpltablekit.

### Changed

### Fixed

- The demo of the brand template ran into an error at its first chart.
