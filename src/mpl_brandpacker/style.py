"""Stylesheets and fonts of a brand.

`mpl_brandpacker.configure` calls `apply_stylesheet` for its ``stylesheet``. To make a
stylesheet available without using it::

    from mpl_brandpacker import style

    style.register_stylesheet(Path(__file__).parent)
    style.use("my_brand")
"""

import warnings
from pathlib import Path
from typing import Any

import matplotlib
import matplotlib.style
from matplotlib import font_manager
from matplotlib.style import available as available
from matplotlib.style import context as context
from matplotlib.style import library as library
from matplotlib.style import reload_library as reload_library
from matplotlib.style import use as use

# Values of the rcParams that the applied stylesheet changed, before it did.
_previous: dict[str, Any] = {}


def _library_paths() -> list[str]:
    """Return matplotlib's list of folders with user styles."""
    # matplotlib 3.11 moved the list and deprecated matplotlib.style.core
    if hasattr(matplotlib.style, "USER_LIBRARY_PATHS"):
        return matplotlib.style.USER_LIBRARY_PATHS
    from matplotlib.style import core

    return core.USER_LIBRARY_PATHS


def register_stylesheet(packagepath: Path) -> None:
    """Register stylesheets and fonts from a package directory.

    Looks for:
    - ``<packagepath>/data/fonts/`` — font files to add to matplotlib
    - ``<packagepath>/`` — .mplstyle files to add to the style library

    Parameters
    ----------
    packagepath : Path
        Root path of the package whose styles and fonts should be registered.
    """
    font_dirs = [Path(packagepath, "data", "fonts")]
    font_files = font_manager.findSystemFonts(fontpaths=font_dirs)
    for font_file in font_files:
        font_manager.fontManager.addfont(font_file)

    paths = _library_paths()
    if str(packagepath) not in paths:
        paths.append(str(packagepath))
    reload_library()


def apply_stylesheet(path: Path) -> None:
    """Register the stylesheets and fonts at *path* and use the stylesheet.

    Parameters
    ----------
    path :
        Directory as in `register_stylesheet`, or one ``.mplstyle`` file. A directory
        without a stylesheet only registers its fonts; one with several warns and
        applies none.
    """
    if not path.exists():
        raise FileNotFoundError(f"stylesheet {str(path)!r} does not exist")
    folder = path.parent if path.is_file() else path
    register_stylesheet(folder)
    names = [path.stem] if path.is_file() else sorted(_stems(folder))
    if len(names) > 1:
        warnings.warn(
            f"{str(folder)!r} holds several stylesheets ({', '.join(names)}), so none "
            "is applied. Pass the path of one file as `stylesheet`.",
            stacklevel=3,
        )
        return
    for name in names:
        before = matplotlib.rcParams.copy()
        use(name)
        _previous.update({key: before[key] for key in library[name]})


def restore_rcparams() -> None:
    """Set the rcParams that `apply_stylesheet` changed back to their old values."""
    matplotlib.rcParams.update(_previous)
    _previous.clear()


def _stems(folder: Path) -> list[str]:
    return [file.stem for file in folder.glob("*.mplstyle")]
