"""Find a brand by the text that names it on the command line or in a file."""

from __future__ import annotations

import importlib
import importlib.util
import re
import sys
from pathlib import Path
from typing import TYPE_CHECKING, Any, cast

from mpl_brandpacker.brand import Brand

if TYPE_CHECKING:
    from types import ModuleType


def load_brand(spec: str, folder: Path) -> Brand:
    """Return the brand that *spec* names.

    Parameters
    ----------
    spec : str
        A brand file, e.g. ``"acme.py"``, or a module that can be imported, e.g.
        ``"acme.design"``. ``":<name>"`` at the end names the variable, if it is not
        ``brand``.
    folder : Path
        Folder that a relative path starts from.
    """
    where, name = split_spec(spec)
    module = _load_file(folder / where) if is_file(where) else _import(where)
    brand = getattr(module, name, None)
    if not isinstance(brand, Brand):
        raise TypeError(f"{where} has no Brand with the name {name!r}")
    return brand


def split_spec(spec: str) -> tuple[str, str]:
    """Return the file or module, and the name of the variable."""
    # a colon that is not before a name belongs to the path, e.g. C:\acme.py
    match = re.fullmatch(r"(.+?)(?::([^\W\d]\w*))?", spec)
    if match is None:
        raise ValueError("the brand is empty")
    return match[1], match[2] or "brand"


def is_file(where: str) -> bool:
    """Return whether *where* is a path, and not the name of a module."""
    return where.endswith(".py")


def _import(name: str) -> ModuleType:
    return importlib.import_module(name)


def _load_file(path: Path) -> ModuleType:
    path = path.resolve()
    if not path.is_file():
        raise FileNotFoundError(f"no brand file {path}")
    loaded = sys.modules.get(path.stem)
    if loaded is not None and _is_from(getattr(loaded, "__file__", None), path):
        return loaded

    # Under its own name, a script that imports the file gets the same brand. But the
    # name may belong to another module that the script needs.
    name = path.stem
    if loaded is not None or not _is_free(name, path):
        name = f"_mpl_brandpacker_{name}"
    spec = cast("Any", importlib.util.spec_from_file_location(name, path))
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    sys.path.insert(0, str(path.parent))  # for the imports of the brand file
    try:
        spec.loader.exec_module(module)
    except BaseException:
        del sys.modules[name]
        raise
    finally:
        sys.path.remove(str(path.parent))
    return module


def _is_free(name: str, path: Path) -> bool:
    if not name.isidentifier():
        return False
    found = importlib.util.find_spec(name)
    return found is None or _is_from(found.origin, path)


def _is_from(file: str | None, path: Path) -> bool:
    return file is not None and Path(file).resolve() == path
