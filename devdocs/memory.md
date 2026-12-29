# Memory

Gotchas, quirks and "deliberate, not a bug". Curated: rewrite entries as things change. Under about 100 lines.

- The brand's pyplot is a second copy of `pyplot.py` only, inside the matplotlib package. Do not copy all of matplotlib: a second `ticker` module makes `isinstance` checks fail.
- `brand.pyplot()` changes `matplotlib.rcParams`, which `matplotlib.pyplot` shares. So colours and fonts also reach charts made without the brand's pyplot.
- `plt.style.use("default")` and `plt.rcdefaults()` clear `figure.hooks`, so they switch `brand.activate()` off.
- pandas calls `ax.grid(True)` without a direction if the rcParam `axes.grid` is on, and ignores `axes.grid.axis`. So `mpl_brandpacker.Axes.grid` fills in the direction.
- Classes of the figure kit are set on existing objects through `__class__`. The brand itself is an attribute of the figure (`fig.brand`), not of a class made per brand: such a class could not be pickled.
- `autoload` writes values into a `matplotlibrc`, and does not only name the hook there. matplotlib calls hooks after the figure is made, too late for its size.
- matplotlib looks for `matplotlibrc` in the working folder at import. If the folder changes before the first figure, the values apply, but the brand file cannot be found: a warning says so.
- A wrapped line can break at another word at another dpi, since matplotlib rounds letters to pixels. Within one file, measuring and drawing agree.
- The hook path `mpl_brandpacker.autoload:brand_new_figure` stands in files of users. Do not rename it.
- `savefig` draws twice: with the layout engine, then without it. `_layout.remember_engine` keeps the second draw from fitting the axes again. It is also why `_fit_axes` leaves axes alone that an engine placed in the same room: engines ignore the length of an axis label, `get_tightbbox` does not. While a file is cropped, `fig.bbox` is the crop and `transFigure` the whole figure.
- matplotlib's wrapping measures a text a little wider than its box. So `_rows` breaks a text only if its one line is too wide; the line width equal to the width of the text would break it.
- `HPacker` and `VPacker` of matplotlib take a width in pixels that does not follow the dpi. So `_rows` measures and places by itself.
- The tight layout of matplotlib can move the axes at the second draw, when its tick labels change. The kit is not the cause.
- A new axes is not styled again if the rcParams come from its brand (`_activation.is_in_force`). Else settings that the user makes after `activate()` would be lost.
- `Figure.tight_layout()` keeps its engine, unlike matplotlib: the gaps between rows would shrink with the axes, but the texts in them do not. matplotlib's engine calls `subplots_adjust` itself.
