"""The brand file and the first use of it in the README run as written."""

import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parents[1]
BLOCK = re.compile(r"```python\n(.*?)```", re.DOTALL)


def test_brand_file_runs(tmp_path):
    blocks = BLOCK.findall((ROOT / "README.md").read_text(encoding="utf-8"))
    brand = next(b for b in blocks if b.startswith("# acme.py"))
    (tmp_path / "acme.py").write_text(brand, encoding="utf-8")
    use = next(b for b in blocks if b.startswith("from acme import brand"))
    result = subprocess.run(
        [sys.executable, "-c", use + "\nplt.savefig('chart.png')"],
        cwd=tmp_path,
        env={**os.environ, "MPLBACKEND": "Agg"},
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert (tmp_path / "chart.png").exists()
