"""The quick start of the README runs as it is written."""

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
BLOCK = re.compile(r"```python\n(.*?)```", re.DOTALL)


@pytest.mark.parametrize("page", ["README.md", "docs/index.md"])
def test_quick_start_runs(page, tmp_path):
    package = tmp_path / "my_brand"
    package.mkdir()
    blocks = BLOCK.findall((ROOT / page).read_text(encoding="utf-8"))
    for block in blocks:
        name = re.match(r"# my_brand/(\w+\.py)\n", block)
        if name:
            (package / name[1]).write_text(block, encoding="utf-8")
    use = next(b for b in blocks if b.startswith("import my_brand.pyplot as plt"))
    result = subprocess.run(
        [sys.executable, "-c", use],
        cwd=tmp_path,
        env={**os.environ, "MPLBACKEND": "Agg"},
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
