"""Write a brand file to start from.

Usage::

    python -m mpl_brandpacker.create_brand acme
"""

from __future__ import annotations

import argparse
import keyword
from pathlib import Path

_TEMPLATE = Path(__file__).parent / "_brand_template.py"


def create_brand(name: str, folder: str | Path = ".") -> Path:
    """Write the brand file ``<name>.py`` with example values.

    Parameters
    ----------
    name : str
        Name of the brand, as it is imported: ``from <name> import brand``.
    folder : str or Path
        Folder of the file. It must exist.

    Returns
    -------
    Path
        The new file. An existing file is not overwritten.
    """
    if not name.isidentifier() or keyword.iskeyword(name):
        raise ValueError(f"{name!r} cannot be imported; use letters, digits and _")
    path = Path(folder, f"{name}.py")
    text = _TEMPLATE.read_text(encoding="utf-8").replace("acme", name)
    with path.open("x", encoding="utf-8") as file:
        file.write(text)
    return path


def main() -> None:
    """Write a brand file from the command-line arguments."""
    parser = argparse.ArgumentParser(description="Write a brand file to start from.")
    parser.add_argument("name", help="name of the brand, e.g. acme")
    parser.add_argument("--folder", default=".", help="folder of the file")
    args = parser.parse_args()
    try:
        path = create_brand(args.name, args.folder)
    except (ValueError, OSError) as err:
        parser.error(str(err))
    print(f"Wrote {path}. Change its values, then run it to see a chart and a table.")


if __name__ == "__main__":
    main()
