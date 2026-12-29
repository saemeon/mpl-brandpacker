# Memory

Gotchas, quirks and "deliberate, not a bug". Curated: rewrite entries as things change. Under about 100 lines.

- The brand's pyplot is a second copy of `pyplot.py` only, inside the matplotlib package. Do not copy all of matplotlib: a second `ticker` module makes `isinstance` checks fail.
- `brand.pyplot()` changes `matplotlib.rcParams`, which `matplotlib.pyplot` shares. So colours and fonts also reach charts made without the brand's pyplot.
- `plt.style.use("default")` and `plt.rcdefaults()` clear `figure.hooks`, so they switch `brand.activate()` off.
- pandas calls `ax.grid(True)` without a direction if the rcParam `axes.grid` is on, and ignores `axes.grid.axis`. So `mpl_brandpacker.Axes.grid` fills in the direction.
- Classes of the figure kit are set on existing objects through `__class__`. The brand itself is an attribute of the figure (`fig.brand`), not of a class made per brand: such a class could not be pickled.
