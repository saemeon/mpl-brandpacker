# mpl-brandpacker

hub: toolkit
kind: library
stage: alpha
naming reference: matplotlib

Package a brand design into a `matplotlib.pyplot` drop-in: patcher, pyplot hooks, style registry and pandas hook for company-specific plot packages. Public on GitHub and PyPI.

## Commands
- Setup: `uv sync --group dev`
- Tests: `uv run pytest -q`
- Lint: `uv run prek run --all-files`
- Docs: `uv run mkdocs build --strict` (published to `saemeon.github.io/mpl-brandpacker`)
- New brand package: `uv run python -m mpl_brandpacker.create_brand` (no console script)

## Facts
- Read `devdocs/memory.md` before larger tasks.
- Extracted from snbplt. Never import snbplt, and snbplt never imports mpl-brandpacker (`toolkit/devdocs/architecture.md`).
- `create_brand` copies `src/mpl_brandpacker/_template/`. The top-level `template/` is an identical copy for readers (ROADMAP item).
- Python floor `>=3.10` for users; development runs on 3.13 (`.python-version`).
- Made from pytemplate (`.copier-answers.yml`); `copier update` pulls template changes.
- `MANIFEST.in` keeps CLAUDE.md, ROADMAP.md, `devdocs/` and `.claude/` out of the sdist. A new top-level dev file needs a line there.
- Output is matplotlib figures: check visual changes by rendering them (`examples/`).
