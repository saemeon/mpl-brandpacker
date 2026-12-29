# API reference

`Brand`, `Axes` and `Figure` are importable from `mpl_brandpacker`.

```{eval-rst}
.. currentmodule:: mpl_brandpacker
```

## Brand

```{eval-rst}
.. autoclass:: Brand
   :members: pyplot, activate, deactivate, apply, scaled, figsize, rcparams, theme
```

## More than values

`Axes` and `Figure` have the methods of [mplfigurekit](https://saemeon.github.io/mplfigurekit/api.html) too, e.g. `set_text` and `line_label`.

```{eval-rst}
.. autoclass:: Axes
   :members: brand, set_style, grid, imshow, table
.. autoclass:: Figure
   :members: suptitle, get_suptitle
```

## Files

`python -m mpl_brandpacker.create_brand` and `python -m mpl_brandpacker autoload` call these two.

```{eval-rst}
.. autofunction:: mpl_brandpacker.create_brand.create_brand
.. autofunction:: mpl_brandpacker.autoload.write_rc
```
