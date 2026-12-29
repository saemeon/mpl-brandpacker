"""Commands: ``python -m mpl_brandpacker run`` and ``... autoload``."""

from __future__ import annotations

import argparse
import runpy
import sys
from pathlib import Path

from mpl_brandpacker import _load, autoload

_BRAND_HELP = "brand file, e.g. acme.py, or module, e.g. acme.design"


def run(spec: str, script: str, args: list[str], *, module: bool = False) -> None:
    """Run a Python program with a brand for all its pyplot figures.

    Parameters
    ----------
    spec : str
        A brand file or a module, as in `mpl_brandpacker.autoload.write_rc`.
    script : str
        Path of the script, or the name of a module.
    args : list of str
        Arguments of the program.
    module : bool
        If True, *script* is the name of a module, as in ``python -m``.
    """
    if not module:
        # As `python script.py` does; with -m, it is the working folder already.
        sys.path[0] = str(Path(script).resolve().parent)
    _load.load_brand(spec, Path.cwd()).activate()
    sys.argv = [script, *args]
    if module:
        runpy.run_module(script, run_name="__main__", alter_sys=True)
    else:
        runpy.run_path(script, run_name="__main__")


def main() -> None:
    """Run the command that the command line names."""
    parser = argparse.ArgumentParser(prog="python -m mpl_brandpacker")
    commands = parser.add_subparsers(dest="command", required=True)

    runner = commands.add_parser("run", help="run a script with a brand")
    runner.add_argument("--brand", required=True, help=_BRAND_HELP)
    runner.add_argument(
        "-m", dest="module", action="store_true", help="run a module, as python -m"
    )
    runner.add_argument("script", help="script, or module with -m")
    runner.add_argument("args", nargs=argparse.REMAINDER, help="its arguments")

    writer = commands.add_parser(
        "autoload", help="write a matplotlibrc, so that all plots get the brand"
    )
    writer.add_argument("brand", help=_BRAND_HELP)
    writer.add_argument("--folder", default=".", help="folder of the matplotlibrc")

    args = parser.parse_args()
    if args.command == "run":
        given = _find_args(sys.argv[1:], args.args)
        run(args.brand, args.script, given, module=args.module)
        return
    try:
        path = autoload.write_rc(args.brand, args.folder)
    except (ImportError, OSError, TypeError, ValueError) as err:
        parser.error(str(err))
    print(f"Wrote {path}. Scripts started in its folder have the brand now.")


def _find_args(command: list[str], parsed: list[str]) -> list[str]:
    """Return the arguments of the script with the ``--`` that argparse drops."""
    rest = command[len(command) - len(parsed) - 1 :]
    if "--" in rest:
        dashes = rest.index("--")
        if rest[:dashes] + rest[dashes + 1 :] == parsed:
            return rest
    return parsed


if __name__ == "__main__":
    main()
