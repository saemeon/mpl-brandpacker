"""create_brand writes a brand file that runs."""

import os
import subprocess
import sys

import pytest

from mpl_brandpacker.create_brand import create_brand


def run(folder, *args):
    return subprocess.run(
        [sys.executable, *args],
        cwd=folder,
        env={**os.environ, "MPLBACKEND": "Agg"},
        capture_output=True,
        text=True,
        check=False,
    )


def test_the_file_carries_the_name_of_the_brand(tmp_path):
    path = create_brand("nordlicht", tmp_path)
    assert path == tmp_path / "nordlicht.py"
    text = path.read_text(encoding="utf-8")
    assert "from nordlicht import brand" in text
    assert "acme" not in text


def test_the_demo_draws_a_chart_and_a_table(tmp_path):
    pytest.importorskip("mpltablekit", reason="the demo draws a table")
    create_brand("nordlicht", tmp_path)
    result = run(tmp_path, "nordlicht.py")
    assert result.returncode == 0, result.stderr
    assert (tmp_path / "demo_chart.png").exists()
    assert (tmp_path / "demo_table.png").exists()


@pytest.mark.parametrize("name", ["class", "123abc", "my.brand", "my-brand", "../up"])
def test_a_name_that_cannot_be_imported_is_refused(name, tmp_path):
    with pytest.raises(ValueError, match="cannot be imported"):
        create_brand(name, tmp_path)
    assert list(tmp_path.iterdir()) == []


def test_an_existing_file_is_kept(tmp_path):
    (tmp_path / "acme.py").write_text("mine")
    with pytest.raises(FileExistsError):
        create_brand("acme", tmp_path)
    assert (tmp_path / "acme.py").read_text() == "mine"


def test_the_command_writes_the_file_or_says_why_not(tmp_path):
    command = ["-m", "mpl_brandpacker.create_brand"]
    assert run(tmp_path, *command, "acme").returncode == 0
    assert (tmp_path / "acme.py").exists()
    result = run(tmp_path, *command, "class")
    assert result.returncode == 2
    assert "cannot be imported" in result.stderr
