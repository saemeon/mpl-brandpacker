# Memory

Gotchas, quirks and "deliberate, not a bug". Curated: rewrite entries as things change. Under about 100 lines.

- The brand's pyplot is a second copy of `pyplot.py` only, inside the matplotlib package. Do not copy all of matplotlib: a second `ticker` module makes `isinstance` checks fail.
- `configure(stylesheet=...)` changes `matplotlib.rcParams`, which `matplotlib.pyplot` shares. So the style also reaches charts made without the brand's pyplot.
- Brand methods are bound to a plain matplotlib `Figure` or `Axes`. Inside them, `self` has only the methods marked with `@brand_method`; put helpers in module functions.
- Header and footer of the template are in `fig.artists`, not in `fig.axes`. In `fig.axes`, pyplot would draw into them.
- The template's header makes room only for axes that exist when it is first set. Create the axes before the title.
