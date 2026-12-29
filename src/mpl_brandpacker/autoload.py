"""Give all plots of a folder a brand, without a line of code.

matplotlib reads the file ``matplotlibrc`` of the folder it is started in. `write_rc`
puts the values of a brand there, and `brand_new_figure` as the function that
matplotlib calls for each new figure.
"""

from __future__ import annotations

import functools
import os
import re
import tempfile
import warnings
from pathlib import Path
from typing import TYPE_CHECKING, Any

import matplotlib as mpl
from cycler import Cycler
from matplotlib import rcsetup
from matplotlib.colors import to_hex, to_rgba

from mpl_brandpacker import _activation, _load

if TYPE_CHECKING:
    from matplotlib.figure import Figure

    from mpl_brandpacker.brand import Brand

_HOOK = f"{__name__}:brand_new_figure"
_BLOCK = re.compile(
    r"^# >>> mpl_brandpacker: (?P<spec>.+) >>>\n.*?^# <<< mpl_brandpacker <<<\n",
    re.DOTALL | re.MULTILINE,
)


def write_rc(spec: str, folder: str | Path = ".") -> Path:
    """Write the brand into the ``matplotlibrc`` of a folder.

    Run it again after a change of the brand. Lines that somebody added to the file
    before or after those of the brand are kept.

    Parameters
    ----------
    spec : str
        A brand file, e.g. ``"acme.py"``, or a module, e.g. ``"acme.design"``.
        ``":<name>"`` at the end names the variable, if it is not ``brand``. A path
        starts from the working folder; the file has it relative to *folder*.
    folder : str or Path
        Folder that the scripts are started in.

    Returns
    -------
    Path
        The ``matplotlibrc``. An existing one that is not from here is not changed.
    """
    path = Path(folder, "matplotlibrc")
    brand = _load.load_brand(spec, Path.cwd())
    where, name = _load.split_spec(spec)
    if _load.is_file(where):
        # both without links, so that ".." leads where it should
        relative = os.path.relpath(Path(where).resolve(), Path(folder).resolve())
        spec = f"{Path(relative).as_posix()}:{name}"
    block = _format_block(brand, spec)

    text = path.read_text(encoding="utf-8") if path.exists() else ""
    if text and not _BLOCK.search(text):
        raise FileExistsError(
            f"{path} exists and is not from mpl_brandpacker. Move its values into "
            "`rc` of the brand, and remove it."
        )
    new = _BLOCK.sub(lambda _: block, text) if text else block
    path.write_text(new, encoding="utf-8")
    return path


def brand_new_figure(fig: Figure) -> None:
    """Apply the brand of the ``matplotlibrc`` to *fig*; matplotlib calls this."""
    brand = _brand_of_rc()
    if brand is not None:
        _activation.autoloaded = brand
        _activation.brand_plain(brand, fig)


@functools.cache
def _brand_of_rc() -> Brand | None:
    path = Path(mpl.matplotlib_fname()).resolve()
    text = path.read_text(encoding="utf-8")
    match = _BLOCK.search(text)
    if match is None:
        warnings.warn(
            "The matplotlibrc with the brand is not found any more: the working "
            "folder changed before the first figure. The figures have the colours "
            "and fonts of the brand, but no header and footer. To avoid it, set the "
            "environment variable MATPLOTLIBRC to the path of the file.",
            stacklevel=2,
        )
        return None
    spec = match["spec"]
    brand = _load.load_brand(spec, path.parent)
    if match[0] != _format_block(brand, spec):
        warnings.warn(
            f"The brand {spec} changed after {path} was written. Write it again: "
            "python -m mpl_brandpacker autoload",
            stacklevel=2,
        )
    return brand


def _format_block(brand: Brand, spec: str) -> str:
    rcparams = dict(brand.rcparams)
    rcparams["figure.hooks"] = [*rcparams.get("figure.hooks", []), _HOOK]
    lines = [
        f"# >>> mpl_brandpacker: {spec} >>>",
        "# Written by `python -m mpl_brandpacker autoload`. Run it again after a",
        "# change of the brand; do not edit these lines.",
        *(f"{key}: {_format_value(value)}" for key, value in rcparams.items()),
        "# <<< mpl_brandpacker <<<",
    ]
    block = "\n".join(lines) + "\n"
    _check(block, rcparams)
    return block


def _format_value(value: Any) -> str:
    if isinstance(value, Cycler):
        normal = rcsetup.cycler(**value.by_key())  # e.g. 1.0 for a line width of 1
        # A "#" starts a comment, and matplotlib knows colours without it. The order
        # of the keys is not the same in each process.
        columns = [
            f"{key}={[_format_cycled(key, item) for item in items]!r}"
            for key, items in sorted(normal.by_key().items())
        ]
        return f"cycler({', '.join(columns)})"
    if isinstance(value, list | tuple):
        text = ", ".join(str(item) for item in value)
    else:
        text = str(value)
    return f'"{text}"' if "#" in text else text


def _format_cycled(key: str, item: Any) -> Any:
    return to_hex(item, keep_alpha=to_rgba(item)[3] < 1)[1:] if key == "color" else item


def _check(block: str, rcparams: dict[str, Any]) -> None:
    """Raise an error if matplotlib does not read the same values from *block*."""
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder, "matplotlibrc")
        path.write_text(block, encoding="utf-8")
        try:
            read = mpl.rc_params_from_file(
                path, fail_on_error=True, use_default_template=False
            )
        except ValueError as err:
            raise ValueError(f"a value does not fit in a matplotlibrc: {err}") from err
    for key, value in mpl.RcParams(rcparams).items():
        same = len(read[key]) == len(value) if isinstance(value, list) else True
        if not same or _format_value(read[key]) != _format_value(value):
            raise ValueError(f"the value of {key} does not fit in a matplotlibrc")
