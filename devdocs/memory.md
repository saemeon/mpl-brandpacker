# Memory

Gotchas, quirks and "deliberate, not a bug". Curated: rewrite entries as things change. Under about 100 lines.

- The brand's pyplot is a second copy of `pyplot.py` only, inside the matplotlib package. Do not copy all of matplotlib: a second `ticker` module makes `isinstance` checks fail.
- `brand.pyplot()` changes `matplotlib.rcParams`, which `matplotlib.pyplot` shares. So colours and fonts also reach charts made without the brand's pyplot.
- `plt.style.use("default")` and `plt.rcdefaults()` clear `figure.hooks`, so they switch `brand.activate()` off.
- pandas calls `ax.grid(True)` without a direction if the rcParam `axes.grid` is on, and ignores `axes.grid.axis`. So `mpl_brandpacker.Axes.grid` fills in the direction.
- `autoload` writes values into a `matplotlibrc`, and does not only name the hook there. matplotlib calls hooks after the figure is made, too late for its size.
- matplotlib looks for `matplotlibrc` in the working folder at import. If the folder changes before the first figure, the values apply, but the brand file cannot be found: a warning says so.
- The hook path `mpl_brandpacker.autoload:brand_new_figure` stands in files of users. Do not rename it.
- A new axes is not styled again if the rcParams come from its brand (`_activation.is_in_force`). Else settings that the user makes after `activate()` would be lost.
- The brand itself is an attribute of the figure (`fig.brand`), not of a class made per brand: such a class could not be pickled.
- Without a layout engine, matplotlib keeps the place of the axes, so a legend below a panel can leave the figure. A brand with a `panel` needs the constrained layout in its `rc`.
- What concerns the header, the footer and the panels is in `~/Git/mplfigurekit/devdocs/memory.md`.
- sphinx-gallery runs only the examples that changed. After a change of `examples/use/acme.py` or of the package, delete `docs/auto_examples` and `docs/_build` first.
- `docs/index.md` and `docs/guide.md` include the README between its `<!-- docs: ... -->` comments. Do not remove these.
- `prek run --all-files` skips files that git does not track yet. Run `git add` first, or CI finds what the hooks here did not.
