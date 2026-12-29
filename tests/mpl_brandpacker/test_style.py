"""The stylesheet of a brand is in use after configure()."""

import subprocess
import sys

import matplotlib
import pytest

import mpl_brandpacker


@pytest.fixture(autouse=True)
def clean():
    mpl_brandpacker.reset()
    with matplotlib.rc_context({"lines.linewidth": 1.5, "lines.markersize": 6}):
        yield
        mpl_brandpacker.reset()


def write(folder, name, text):
    path = folder / f"{name}.mplstyle"
    path.write_text(text, encoding="utf-8")
    return path


def test_configure_applies_the_style_of_the_folder(tmp_path):
    write(tmp_path, "acme", "lines.linewidth: 7")
    mpl_brandpacker.configure(stylesheet=tmp_path)
    assert matplotlib.rcParams["lines.linewidth"] == 7
    assert "acme" in matplotlib.style.library


def test_configure_applies_a_single_file(tmp_path):
    write(tmp_path, "print", "lines.linewidth: 7")
    screen = write(tmp_path, "screen", "lines.linewidth: 3")
    mpl_brandpacker.configure(stylesheet=screen)
    assert matplotlib.rcParams["lines.linewidth"] == 3


def test_several_styles_in_a_folder_warn(tmp_path):
    write(tmp_path, "print", "lines.linewidth: 7")
    write(tmp_path, "screen", "lines.linewidth: 3")
    with pytest.warns(UserWarning, match=r"print, screen"):
        mpl_brandpacker.configure(stylesheet=tmp_path)
    assert matplotlib.rcParams["lines.linewidth"] == 1.5


def test_missing_stylesheet_raises(tmp_path):
    with pytest.raises(FileNotFoundError, match="nowhere"):
        mpl_brandpacker.configure(stylesheet=tmp_path / "nowhere")


def test_reset_restores_what_the_style_changed(tmp_path):
    write(tmp_path, "acme", "lines.linewidth: 7")
    mpl_brandpacker.configure(stylesheet=tmp_path)
    matplotlib.rcParams["lines.markersize"] = 9  # the user's own change stays
    mpl_brandpacker.reset()
    assert matplotlib.rcParams["lines.linewidth"] == 1.5
    assert matplotlib.rcParams["lines.markersize"] == 9


def test_import_does_not_use_the_deprecated_style_module():
    # matplotlib deprecated matplotlib.style.core in 3.11; older versions never warn
    code = "import mpl_brandpacker.style"
    args = [sys.executable, "-W", "always", "-c", code]
    result = subprocess.run(args, capture_output=True, text=True, check=True)
    assert "matplotlib.style.core" not in result.stderr
