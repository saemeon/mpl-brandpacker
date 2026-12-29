# mpl-brandpacker

hub: toolkit
kind: library
stage: alpha
naming reference: matplotlib

The design of a brand for matplotlib charts and tables, in one Python file of values (`Brand`), as a pyplot drop-in or for all pyplot figures. Public on GitHub and PyPI.

## Commands
- Setup: `uv sync --group dev`
- Tests: `uv run pytest -q`
- Lint: `uv run prek run --all-files`
- Docs: `uv run sphinx-build -W --keep-going -b html docs docs/_build/html` (strict; runs every example). The pages take their text from the README, between its `docs:` comments
- New brand file: `uv run python -m mpl_brandpacker.create_brand <name>` (no console script); `python -m mpl_brandpacker run|autoload` use one

## Facts
- Read `devdocs/memory.md` before larger tasks.
- Extracted from snbplt. Never import snbplt, and snbplt never imports mpl-brandpacker (`toolkit/devdocs/architecture.md`).
- `create_brand` copies `src/mpl_brandpacker/_brand_template.py`.
- The header, the footer and the base classes are in `~/Git/mplfigurekit` (`import mplfigurekit as mfk`), a dependency from PyPI. To try a change there: `uv run --with-editable ../mplfigurekit pytest -q`.
- Only `_activation.py` touches matplotlib's global state; `autoload.py` writes it to a `matplotlibrc`.
- Python floor `>=3.13`, for users and development.
- Made from pytemplate (`.copier-answers.yml`); `copier update` pulls template changes.
- `MANIFEST.in` keeps CLAUDE.md, ROADMAP.md, `devdocs/` and `.claude/` out of the sdist. A new top-level dev file needs a line there.
- Output is matplotlib figures: check visual changes by running a new brand file, which draws a chart and a table.
