"""Modules that use importlib.util import it themselves."""

import ast
from pathlib import Path

import mpl_brandpacker


def _uses_and_imports(path: Path) -> tuple[bool, bool]:
    tree = ast.parse(path.read_text())
    uses = any(
        isinstance(node, ast.Attribute)
        and node.attr == "util"
        and isinstance(node.value, ast.Name)
        and node.value.id == "importlib"
        for node in ast.walk(tree)
    )
    imports = any(
        isinstance(node, ast.Import)
        and any(alias.name == "importlib.util" for alias in node.names)
        for node in ast.walk(tree)
    )
    return uses, imports


def test_importlib_util_is_imported_where_used() -> None:
    # `import importlib` alone works only when another module has already
    # imported importlib.util, which depends on import order.
    package = Path(mpl_brandpacker.__file__).parent
    missing = [
        str(path.relative_to(package))
        for path in package.rglob("*.py")
        if _uses_and_imports(path) == (True, False)
    ]
    assert missing == []
