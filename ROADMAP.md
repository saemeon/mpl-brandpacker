# Roadmap
Package a brand design into a matplotlib.pyplot drop-in.

## In progress
## Todo
- [ ] [One copy of the brand template](#one-copy-of-the-brand-template)
- [ ] [Strict docs build](#strict-docs-build)
## Review
## Ideas

## Topics

#### One copy of the brand template
done when: only `src/mpl_brandpacker/_template/` exists, README points to it, and `uv run pytest -q` passes
- `template/` and `src/mpl_brandpacker/_template/` are identical (`diff -rq` empty, 2026-11-15) and both tracked.
- `create_brand.py:22` reads only `_template`; `README.md:136` and `:228` point readers to `template/`.

#### Strict docs build
done when: `uv run mkdocs build --strict` passes
- `mkdocs.yml:29` and `:95` name `assets/favicon.ico` and `assets/extra.css`; `docs/assets/` does not exist. Add the assets or drop the two references.
