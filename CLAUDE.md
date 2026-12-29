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
- Docs: `uv run mkdocs build --strict` (published to `saemeon.github.io/mpl-brandpacker`)
- New brand file: `uv run python -m mpl_brandpacker.create_brand <name>` (no console script); `python -m mpl_brandpacker run|autoload` use one

## Facts
- Read `devdocs/memory.md` before larger tasks.
- Extracted from snbplt. Never import snbplt, and snbplt never imports mpl-brandpacker (`toolkit/devdocs/architecture.md`).
- `create_brand` copies `src/mpl_brandpacker/_brand_template.py`.
- The header, the footer and the base classes are in `~/Git/mplfigurekit` (`import mplfigurekit as mfk`), a path source in `pyproject.toml` until its first release. Do not push before that: the CI cannot find it.
- Only `_activation.py` touches matplotlib's global state; `autoload.py` writes it to a `matplotlibrc`.
- Python floor `>=3.13`, for users and development.
- Made from pytemplate (`.copier-answers.yml`); `copier update` pulls template changes.
- `MANIFEST.in` keeps CLAUDE.md, ROADMAP.md, `devdocs/` and `.claude/` out of the sdist. A new top-level dev file needs a line there.
- Output is matplotlib figures: check visual changes by running a new brand file, which draws a chart and a table.
