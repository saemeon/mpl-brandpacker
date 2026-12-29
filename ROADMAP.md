# Roadmap
Package a brand design into a matplotlib.pyplot drop-in.

## In progress
## Todo
- [ ] [One copy of the brand template](#one-copy-of-the-brand-template)
- [ ] [Strict docs build](#strict-docs-build)
- [ ] [Install extra for tables](#install-extra-for-tables)
## Review
## Ideas
- `examples/my_brand_example` is an older copy of the template and does not run: its `pyplot.py` imports `my_brand_example_example`. Remove it, or generate it from the template (2026-12-29).
- `create_brand` does not rename `my_brand` in `pyplot.pyi` (`.pyi` is not in its list of file types), so the stub of a new brand imports a package that does not exist (2026-12-29).

## Topics

#### One copy of the brand template
done when: only `src/mpl_brandpacker/_template/` exists, README points to it, and `uv run pytest -q` passes
- `template/` and `src/mpl_brandpacker/_template/` are identical (`diff -rq` empty, 2026-11-15) and both tracked.
- `create_brand.py:22` reads only `_template`; `README.md:136` and `:228` point readers to `template/`.

#### Strict docs build
done when: `uv run mkdocs build --strict` passes
- `mkdocs.yml:29` and `:95` name `assets/favicon.ico` and `assets/extra.css`; neither file exists. Add the assets or drop the two references.

#### Install extra for tables
done when: `pip install "mpl-brandpacker[table]"` installs mpltablekit, and CI runs `tests/mpl_brandpacker/test_tables.py` without skips
- Waits for mpltablekit 0.4.0 on PyPI: `Theme` is not in 0.3.1, and an extra that does not resolve breaks `uv lock`.
- Then: extra `table` in `pyproject.toml`, mpltablekit in the `test` group (Python >= 3.11), the error message in `tables.py`, README, template `pyproject.toml`.
