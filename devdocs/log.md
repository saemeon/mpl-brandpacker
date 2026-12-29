# Log

Append-only. Format: `## [YYYY-MM-DD] decision|done|finding|revisit | title`.

## [2026-11-15] decision | Migrated to the toolkit conventions
Done with `/project-setup migrate` (toolkit spec §7, §8, §12). Labels: `hub: toolkit`, `kind: library`, `stage: alpha`, `naming reference: matplotlib`. New: CLAUDE.md, ROADMAP.md, `devdocs/log.md`, `devdocs/memory.md`, `.claude/settings.json` with `autoMemoryEnabled: false`.
Python: `requires-python >=3.10` stays (public library); `.python-version` 3.13 for development (owner decision 2026-11-15: the 3.13 pin is for projects only).
New `MANIFEST.in` keeps CLAUDE.md, ROADMAP.md, `.python-version`, `devdocs/` and `.claude/` out of the sdist (setuptools-scm adds every tracked file otherwise). Public repo: these files are committed (owner decision 2026-11-15).
Kept: CONTRIBUTING.md and CHANGELOG.md (pytemplate), `docs/` (published). Dropped: nothing. No auto-memory folder existed.
Not part of this migration: tooling to spec §9 (one toolkit item for all repos).

## [2026-11-16] done | Tooling baseline
Toolkit item "Tooling baseline".
- prek config from pytemplate (builtin hooks, ruff-pre-commit v0.17.5 with `ruff-check --fix` and `ruff-format`, ty).
- `uv.lock` committed (no longer ignored).
- ruff: `ANN401` ignored (owner), `D417`; 244 → 0 errors (annotations, `ClassVar`, docstrings; both template copies stay identical).
- Tests run in copies outside the repo, before (main) and after (branch): 90 passed → 90 passed.

## [2026-11-16] done | pyplot imports importlib.util
`src/mpl_brandpacker/pyplot.py` used `importlib.util` after only `import importlib`. It worked because matplotlib imports `importlib.util` first; the order is not guaranteed. Now `import importlib.util`, and the two `ty:ignore[possibly-missing-submodule]` comments are gone. Fixed on the owner's decision.
- Regression test `tests/test_importlib_util.py` (static: every module that uses `importlib.util` imports it): failed before the fix, passes after. A subprocess import test does not fail on Python 3.13 or 3.15, because matplotlib loads `importlib.util` before the line runs.
- Tests in a copy: 91 passed (90 before, plus the new one).


## [2026-12-29] decision | Branded tables through mpltablekit
Owner: add a table design to the brand packages. `configure(table_theme=)` takes an `mpltablekit.Theme`, a name, or a function that returns a theme (called per table, so `FontSizes.scaled()` works). `plt.table` draws a DataFrame with it; any other call, and a brand without a theme, stays with matplotlib. mpltablekit is imported only when a table is drawn.

## [2026-12-29] done | Install extra for tables
mpltablekit 0.4.0 is on PyPI. `mpl-brandpacker[table]` installs it, and the `test` group holds it, so CI runs the table tests on Python 3.11 and newer. mpltablekit needs Python 3.11 and this package allows 3.10: there the extra installs nothing, the four table tests skip, and the error message names the version. The brand template depends on the extra, since it ships a table theme. Checks: 98 passed on Python 3.11, 3.13 and 3.14; 94 passed and 4 skipped on 3.10; the built wheel with the extra draws a branded table.

## [2026-12-29] done | The Checks run on GitHub
It failed since at least September, for two reasons. The lint job ran the `ty` hook without uv; it now skips the hook, since the typecheck job runs ty. And ty refused the six assignments that replace matplotlib's methods on an instance (`twinx`, `twiny`, `subplots`, `add_subplot`, `add_axes`, `subplot_mosaic`): this is what the package does, so each line has a `ty:ignore[invalid-assignment]`. No behaviour changed. Two warnings in `pyplot.py` remain; they do not fail the check, and `importlib.util` is imported there.

## [2026-12-29] done | 0.1.0 prepared
Changelog dated. 0.1.0 instead of 0.0.3, since branded tables are a new feature. No public function of 0.0.2 is gone or has another signature. A brand made from the built wheel runs the template demo, with the table, on Python 3.11 and 3.14; a brand made with 0.0.2 runs its demo on the new wheel (with the known error at its first chart corrected). On Python 3.10 a table stops with the message that names 3.11. Tests: 98 passed on 3.13 and 3.14; 94 passed and 4 skipped on 3.10. Left for the owner: push, then the GitHub release `v0.1.0`.

## [2026-12-29] done | 0.1.0 released
Owner pushed `7f61552` and published the GitHub release `v0.1.0`. Checks, Test, Docs and the publish run passed. From PyPI, `mpl-brandpacker[table]` draws a branded table on Python 3.11 and 3.14, and a new brand runs the template demo on 3.13.

## [2026-12-29] done | Clean-ups after 0.1.0
- One brand template: the top-level `template/` is gone; README links to `src/mpl_brandpacker/_template/`, the copy that `create_brand` uses.
- `examples/` is gone. `examples/demo.py` only showed `examples/my_brand_example`, and both failed at the import of `my_brand_example_example`. The template has its own demo.
- `create_brand` renames `my_brand` in `pyplot.pyi`. `tests/test_create_brand.py` failed before the fix.
- `mkdocs build --strict` passes: `mkdocs.yml` no longer names a favicon and a stylesheet that do not exist, and two docstring examples are numpydoc sections.

## [2026-12-29] finding | Review of 0.1.0 by four models
Report and raw reviews: `tmp/review-2026-12-29/SUMMARY.md` (not tracked). The aim is right; the first chart of a new brand was broken, `df.plot()` failed on current pandas, and there is no simple configuration. No test ran the demo or `df.plot()`.

## [2026-12-29] decision | Repair 0.1, then a one-file brand in 0.2
Owner: repair first, then one brand file with values, applied as a drop-in or by patching matplotlib, also without a change in the user's code. The default look is neutral: no bar at the top left, not similar to snbplt. Draft design: `tmp/review-2026-12-29/DESIGN-0.2.md`, with open decisions.

## [2026-12-29] done | Repairs after the review
- pyplot: the second copy is `pyplot.py` alone, loaded as `matplotlib._brand_pyplot`. A full second matplotlib had its own `ticker` module, so `Axis.set_major_locator` refused `plt.MaxNLocator`.
- pandas: `generate` is wrapped, not copied. The figure and axes are patched before pandas draws; this needs pandas 2.2, where they exist by then.
- stylesheet: applied by `configure`, undone by `reset`.
- template: header and footer are axes added with `fig.add_artist`, so they are not in `fig.axes` and never current. The axes are scaled into the rest of the figure, not shrunk by a fixed height. The line above the title is gone.
- A CI job tests the lowest and the newest versions.
- Not done, left for 0.2: brand classes that are real classes, a title set before the axes exist, scaling of tick labels, a font and colour cycle in the template.
- Each new test was seen failing: 38 on the old code, 6 on code broken on purpose. Results: see the next entry.

## [2026-12-29] decision | Python floor 3.13
Owner: support for 3.13 and newer is enough. This replaces the decision of 2026-11-15 to keep 3.10 for users. The other floors are the first versions with wheels for Python 3.13: matplotlib 3.9.2 (raised to 3.11 the same day), pandas 2.2.3, numpy 2.1. The `table` extra needs no Python marker any more.
Checks: 144 passed on Python 3.13 and on 3.14 (matplotlib 3.11.2, pandas 3.1.2). At the floors on 3.13: 138 passed and 6 table tests skipped without mpltablekit; 144 passed with it (it raises matplotlib to 3.10.0 and pandas to 3.0.0).

## [2026-12-29] decision | Design of the one-file brand
Owner: (1) the brand file is a Python file, not TOML; (2) hard cut, since nobody uses 0.1; (3) real `Figure` and `Axes` subclasses instead of patched instances, and figures from other tools are changed in place; (4) the figure kit is called `mplfigurekit`, imported as `mfk`, and starts inside this package; (5) `plt.title` is the brand title in the drop-in for now.
Trial for (3): setting `__class__` on existing figures and axes works in 17 of 17 cases on matplotlib 3.11.2 (pandas, seaborn, plotnine, scikit-learn, statsmodels, networkx, polar, 3D, twin axes, subfigures), with saving and pickling. Point 3 replaces "Runtime patching is unchanged" in the toolkit wiki (`wiki/tools/brand-family.md`); that page is not updated yet.

## [2026-12-29] finding | No package offers the figure kit
Searched PyPI, GitHub and the web; the source code was read, no package was run.
- `djrhails-graphs` (MIT, 1 star) is closest: it measures title, subtitle and source. But it is one fixed look (The Economist), and its layout is `subplots_adjust`.
- `bbcstyle` and `mpl-ornaments` place texts at fixed positions; one reserves a fixed 18 % at the top, the other no space.
- UltraPlot has no subtitle or source line. plotnine has title, subtitle and caption, but only for its own charts.
- `brand-yml` reads brand values; it draws nothing.
- matplotlib has an open request for a subtitle and a caption since 2022 (matplotlib issue 23873).
- Trial: three `fig.text` calls with constrained layout pass 7 of 18 cases; the kit passes 18. The difference is seaborn's `heatmap`, `clustermap` and `jointplot`, plotnine, a suptitle and figure legends.

## [2026-12-29] done | mplfigurekit, core
Classes `Figure` and `Axes`, `Theme`, and `apply()` for existing figures; the package knows nothing of pyplot or of the rest of brandpacker, so patching stays replaceable. Everything is placed at draw time, so the order of calls does not matter. matplotlib floor raised to 3.11 (owner). Tests: `tests/test_mplfigurekit.py`.
- Open: logo; wrapping of a long title; `configure()` and the template still use the old code.

## [2026-12-29] done | Brand, the one-file brand
`brand.py` holds the values and `apply`; `_activation.py` holds all that touches matplotlib's global state, so how and when a brand is applied can change without touching the rest. `activate()` patches nothing: the rcParam `figure.hooks` names a function that matplotlib calls for each new pyplot figure. Tried: the hook also runs for functions imported before, for pandas and seaborn, and after `sns.set_theme()`; `plt.style.use("default")` and `plt.rcdefaults()` remove it together with the rest of the design.
- Limit: a `Figure()` made without pyplot needs `brand.apply(fig)`.
- Trial: one brand on 20 figures (pandas, seaborn, plotnine, scikit-learn, statsmodels, layouts), 20 of 20 with `activate()` and with `apply()`.
- Open: `create_brand` and the template still make the old form; runner and auto-load are not built. A `matplotlibrc` file can name a hook too, so auto-load may need no start-up file.

## [2026-12-29] done | Old brand code removed
Hard cut (owner): `configure()`, the patcher, the enums, the pandas hook and the package template are gone; the last commit with them is `cb320d0`. `create_brand` now writes one brand file that draws an example chart and table when run. No other repo in `~/Git` imports mpl-brandpacker. This closes the open point on `create_brand` in the entry above.
- Not carried over: thread-safe font scaling as a context manager (`brand.scaled()` returns a new brand instead), swatch and size plots of the enums, `.mplstyle` files.
- Open: runner, auto-load, logo, wrapping of a long title.

## [2026-12-29] done | Runner, auto-load, logo, wrapping
`python -m mpl_brandpacker run --brand acme.py script.py` and `... autoload acme.py` give unchanged code a brand; a `matplotlibrc` replaces the planned start-up file. Wrapping and logo are off by default (owner: opt-in).
- Checked in notebooks (inline and widget, png and svg) and in windows (macosx, Tk): no more draws than plain matplotlib.
- Open: `ImageGrid` ignores the header; runner does not reach processes that the script starts.

## [2026-12-29] revisit | Settings of the user win over an active brand
Before, each new axes got the brand's axis lines, grid, colours and tick size again, also after `sns.set_theme()` or a change of rcParams. That silently ignored what the user set. Now the rcParams decide, as in matplotlib. Cost: a script that calls `sns.set_theme()` loses the fonts and colours of the brand.

## [2026-12-29] finding | Independent review of the new code
12 defects, 11 fixed with a test each; the open one is `ImageGrid`, now in the README. The worst: saved files with a layout engine fitted the axes twice, and `bbox_inches="tight"` placed the header by the size of the crop.

## [2026-12-29] finding | Trial with a full corporate design
An internal design was rebuilt outside this repo to see what `Brand` and the figure kit lack. A saved file with a long axis label had a smaller axes than the window; fixed with a test. No other change here.
Candidates, judged by general use and by robustness; none is built, the owner decides:
- Font and weight of the title as a value: many designs have a title font of their own, and the kit takes any text property already. Small and safe.
- Margins and gaps of header and footer as values: the kit has `margin`, `gap` and `pad`, `Brand` does not pass them on. Small and safe.
- Lines in the header: common in reports. Needs a stack of texts, lines and spaces in the kit, so a new design of `_place_texts`. Medium.
- Not for this package: legend below the axes (matplotlib has ``loc="outside lower left"`` for a figure legend), y label above the axis, year axis, classification text.

## [2026-12-29] done | Header and footer as rows
The candidates of the entry above are built (owner). `Row` and `Line` in `mplfigurekit/_rows.py`; `Brand` has `header`, `footer`, `texts`, `spacing` and `align_axes`. Items reserve room; what is drawn on `fig.header.transform` reserves none, as in mpltablekit. Distances are in points.
- Without these values nothing changes: 54 pictures (3 layouts, logo, wrapping, cropped or not) are identical to those of `a812d9e`.
- The internal design now needs values only for its header; before, it needed 90 lines on private functions. Places agree within 0.02 mm with that version.
- `Row` has three places. A grid with more columns, or columns that line up over rows, can become a further kind of item without a change of the others. Not built: no header needs it yet.

## [2026-12-29] decision | The figure kit stays here for now
Goal (owner): brandpacker only packs values and applies them; the kit becomes a package of its own. When: once its interface has held in the internal trial, since two packages need two releases for each change. It imports nothing of the rest, so moving it is cheap.

## [2026-12-29] decision | The look of a text stands in its row
`mfk.Text("date", color="grey")` replaces `Brand(texts=...)` and `Theme(texts=...)` (owner): the place and the look of a text are now in one line. A name alone has the look of the theme.

## [2026-12-29] done | `Brand.scale`
`scaled()` now enlarges all that is a size, not only the fonts. A test compares a figure twice as large at half the dpi with the original: the pixels are the same. Limits of matplotlib: hatches have a fixed size, and the number of ticks is rounded.

## [2026-12-29] finding | Can the figure kit stand alone?
- Its files alone, without this package: 206 tests pass on Python 3.13 and 3.14; 4 tests are about `Brand`.
- 20 charts and 69 unchanged example files of the internal design were run with it. No fault of the kit in the header, the footer or the layout.
- Open before a release of its own: two private names that users need, `_mfk_is_new` in `set_style` and `_brand_texts` to read a text (`brand.py`), and `_place` as a hook between placing and drawing (the trial); the word "brand" in its code; tests of the kit mixed with tests of `Brand` in `test_rows.py`; its own docs. The rows are one day old.

## [2026-12-29] decision | Rows with columns, in the style of Dash Bootstrap
`Row(["title", Col("date", align="right")])` replaces `Row("title", right="date")` (owner). Any number of columns; widths in twelfths line up over the rows. Existing brand files without rows look the same: 54 pictures are identical to those of `a812d9e`.
- Unlike Bootstrap, a column without a width can become wider than its equal share, if the others have spare room. Else a title would break beside a short date.
- Words agree with mpltablekit: `align` is horizontal, `va` vertical, `transform` for free drawing, `pad` in points.
- Plan (owner): mpltablekit can later use the figure kit for the title, the notes and the source around a table. One more reason for a package of its own.

## [2026-12-29] decision | The figure kit is a package of its own
`mplfigurekit` moved to `~/Git/mplfigurekit` (owner), a dependency here. Hard cut: `import mplfigurekit as mfk` replaces `from mpl_brandpacker import mplfigurekit as mfk`. The names of the last open point are public there: `Figure.get_text`, `Axes.adopted`, `Figure.update_layout`. Before a push or a release here, the kit needs its own release, and the path source in `pyproject.toml` goes.

## [2026-12-29] done | mplfigurekit 0.1.0 from PyPI
Released (owner); `mplfigurekit>=0.1` replaces the path source, so this repo can be pushed.

## [2026-12-29] done | `body`, `panel` and `within` of mplfigurekit 0.2
`Brand` passes them on, and `spacing` has `panel_pad`; `Row`, `Image`, `Frame` and the rest stay in `mfk`. Without the new values, 27 pictures are the same as with mplfigurekit 0.1.0: the chart and the table of a new brand file, 24 with panels in three layouts, a logo, wrapping and `scale`, and one of pandas.
- `mplfigurekit>=0.2` is not on PyPI yet, so `uv.lock` still has 0.1.0. Until then: `uv run --frozen --with-editable ~/Git/mplfigurekit ...`. After the release: `uv lock --upgrade-package mplfigurekit`.

## [2026-12-29] decision | What the titles mean
`plt.title` of `brand.pyplot()` is the title of the figure (owner). `ax.set_title` is the title of that axes, with and without a `panel`. So a figure with panels has both.
- `run`, `autoload` and `activate()`: `plt.title` is that of matplotlib, which calls `ax.set_title`; so it is the title of the axes, and `plt.suptitle` that of the figure. The two cannot be told apart without a patch of pyplot, and pandas and seaborn need the meaning of matplotlib.
- pandas: `df.plot(title="x")` is the title of the axes, with `subplots=True` that of the figure, and a list gives one for each axes. pandas gives its legends a `loc`, so they stay inside the axes.
- seaborn: titles of facets go into the panels. The legend of `lineplot` goes into the panel, that of `relplot` stays beside the axes.
- `apply(fig)`: titles and legends that are there already keep their places.

## [2026-12-29] decision | One place for the look of legends
`Brand.legend`, with matplotlib's properties, is what the docs recommend; it wins over `legend.*` in `rc`. The rcParams reach only a part: a legend in a row of mplfigurekit has its own frame and paddings. Order: argument of `ax.legend`, `Brand.legend`, `rc`, size of the body.
- Each size is scaled once: `rc` by `Brand.rcparams`, `legend` by `Theme.scaled`. A name such as `"small"` in `legend` is wrong in a scaled brand (16.7 instead of 15 points, for a body of 9 and a scale of 2), since the kit reads it with the font size that matplotlib has at that moment. So the docs ask for points.
- `ax.line_label()` works with `pyplot()`, `activate()`, `run` and `apply`. In a scaled brand, its texts grow, but not its distance to the axes and its leader lines.
- The title of a panel no longer follows the notes. It has the look of the kit, not the body size and the text colour of the brand, since `Theme` has no value for it.
- After `apply(fig)`, new texts have the font of matplotlib, as before: also a panel title and line labels. A second `apply(fig)` gives them that of the brand.

## [2026-12-29] revisit | Panel titles, named sizes and words with a look of their own
With mplfigurekit at `4a5e0df` (0.2, not released yet). This replaces three findings of the entry above.
- The title of a panel has the look of an axes title without a panel: `Brand` gives the `axes.title*` of its rcParams to `Theme.panel_title`. So it needs no value of its own. In a panel it goes from 10 points to the size of the body.
- A named font size, e.g. `"small"` in `legend`, is relative to the body of the brand in each scale, also with `apply(fig)`: `Brand.theme` resolves it with `font.size` of the unscaled brand.
- The distance and the leaders of `ax.line_label()` grow with a scaled brand; the picture test of `scaled` covers it.
- `plt.title`, `subtitle`, `footnote`, `source` and `Brand(source=)` take a list of parts. An axes title takes one only with `"title"` in `panel`; otherwise the kit raises an error, also for `plt.title` after `activate()`.

## [2026-12-29] decision | Docs with Sphinx and a gallery
As in mplfigurekit and mpltablekit (owner): pydata theme, numpydoc, sphinx-gallery, llms.txt. `examples/brands` has five whole brands, `examples/use` seven examples that share `acme.py`. The organisations are made up, and the fonts come with matplotlib.
- The first page and the guide include the README, so there is one text. The API page lists the names by hand.
- No versioned docs any more (mike is gone): the site shows `main`, as for the two kits. GitHub Pages must be set to the workflow (`build_type=workflow`); the branch `documentation` is then unused.
- pytemplate still has mkdocs, so `copier update` brings its files back. Drop them.

## [2026-12-29] decision | Renamed to mplbrandkit
Owner: the project, the package and the import are `mplbrandkit` (`import mplbrandkit as mbk`), in line with mplfigurekit and mpltablekit. It was `mpl-brandpacker`, `import mpl_brandpacker as mbp`. Hard cut, no package under the old import name. Older entries here and the 0.1.0 section of the changelog keep the old name.
- The hook path of `autoload` changed too, `mplbrandkit.autoload:brand_new_figure`. That was still free: `autoload` was in no release.
