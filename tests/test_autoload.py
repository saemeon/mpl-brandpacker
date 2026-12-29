"""Scripts that know nothing of a brand get it from a folder or from the runner."""

import os
import subprocess
import sys

import matplotlib as mpl
import pytest
from cycler import cycler

import mpl_brandpacker as mbp
from mpl_brandpacker import autoload

BRAND = """
import mpl_brandpacker as mbp

brand = mbp.Brand(
    colors={"primary": "#0b6e4f"},
    cycle=["primary", "red"],
    figure_sizes_mm={"full": (254, 127)},
)
other = mbp.Brand(colors={}, cycle=["#111111"])
"""
SCRIPT = """
import sys
import matplotlib.pyplot as plt
from matplotlib.colors import to_hex

fig, ax = plt.subplots()
line, = ax.plot([1, 2])
print(sys.argv[1:], __name__)
print(type(fig).__module__, to_hex(line.get_color()), *fig.get_size_inches())
"""
BRANDED = "mpl_brandpacker.brand #0b6e4f 10.0 5.0"
AUTOLOAD = ("-m", "mpl_brandpacker", "autoload")
RUN = ("-m", "mpl_brandpacker", "run", "--brand")


def python(folder, *args, **env):
    return subprocess.run(
        [sys.executable, *args],
        cwd=folder,
        env={**os.environ, "MPLBACKEND": "Agg", **env},
        capture_output=True,
        text=True,
        check=False,
    )


@pytest.fixture
def folder(tmp_path):
    (tmp_path / "acme.py").write_text(BRAND)
    (tmp_path / "script.py").write_text(SCRIPT)
    return tmp_path


# --- runner ------------------------------------------------------------------


def test_run_a_script_with_its_arguments(folder):
    result = python(folder, *RUN, "acme.py", "script.py", "-x", "1", "--brand", "y")
    assert result.returncode == 0, result.stderr
    arguments, figure = result.stdout.splitlines()
    assert arguments == "['-x', '1', '--brand', 'y'] __main__"
    assert figure == BRANDED


@pytest.mark.parametrize("args", [["--", "a"], ["a", "--", "b"], ["--"], []])
def test_two_dashes_go_to_the_script(folder, args):
    result = python(folder, *RUN, "acme.py", "script.py", *args)
    assert result.stdout.splitlines()[0] == f"{args} __main__", result.stderr


def test_a_script_can_label_its_lines(folder):
    (folder / "script.py").write_text(
        "import matplotlib.pyplot as plt\n"
        "fig, ax = plt.subplots()\n"
        "ax.plot([1, 2], label='line')\n"
        "text, = ax.line_label().texts\n"
        "fig.canvas.draw()\n"
        "print(text.get_text(), text.get_color(), text.get_fontsize())\n"
    )
    result = python(folder, *RUN, "acme.py", "script.py")
    assert result.stdout.split() == ["line", "#0b6e4f", "9.0"], result.stderr


def test_run_a_module(folder):
    result = python(folder, *RUN, "acme.py", "-m", "script", "a")
    assert result.stdout.splitlines() == ["['a'] __main__", BRANDED], result.stderr


def test_run_with_a_named_brand_of_a_module(folder):
    result = python(folder, *RUN, "acme:other", "script.py")
    assert "#111111" in result.stdout, result.stderr


def test_a_script_imports_what_is_next_to_it(folder):
    # `style` is also the name of the brand file, which must not hide it
    (folder / "sub").mkdir()
    (folder / "sub" / "style.py").write_text("value = 'mine'")
    (folder / "sub" / "script.py").write_text("import style; print(style.value)")
    (folder / "style.py").write_text(BRAND)
    result = python(folder, *RUN, "style.py", "sub/script.py")
    assert result.stdout == "mine\n", result.stderr


def test_a_script_that_imports_the_brand_gets_the_same_one(folder):
    (folder / "script.py").write_text(
        "import matplotlib.pyplot as plt; from acme import brand\n"
        "print(plt.figure().brand is brand)"
    )
    result = python(folder, *RUN, "acme.py", "script.py")
    assert result.stdout == "True\n", result.stderr


def test_the_exit_code_is_that_of_the_script(folder):
    (folder / "script.py").write_text("raise SystemExit(3)")
    assert python(folder, *RUN, "acme.py", "script.py").returncode == 3


@pytest.mark.parametrize(
    ("spec", "message"),
    [
        ("missing.py", "no brand file"),
        ("acme.py:nothing", "no Brand with the name 'nothing'"),
    ],
)
def test_a_wrong_brand_is_named(folder, spec, message):
    result = python(folder, *RUN, spec, "script.py")
    assert result.returncode != 0
    assert message in result.stderr


# --- autoload ----------------------------------------------------------------


def test_scripts_of_the_folder_have_the_brand(folder):
    assert python(folder, *AUTOLOAD, "acme.py").returncode == 0
    result = python(folder, "script.py")
    assert result.stdout.splitlines()[1] == BRANDED
    assert result.stderr == ""


def test_plt_title_of_a_script_is_that_of_the_axes(folder):
    brand = BRAND.replace("colors={}", 'colors={}, panel=["title", "axes"]')
    (folder / "acme.py").write_text(brand)
    (folder / "script.py").write_text(
        "import matplotlib.pyplot as plt\n"
        "fig, ax = plt.subplots()\n"
        "plt.title('axes')\n"
        "plt.suptitle('figure')\n"
        "print(fig.get_text('title'), ax.get_text('title'))\n"
    )
    run = python(folder, *RUN, "acme.py:other", "script.py")
    assert run.stdout.split() == ["figure", "axes"], run.stderr
    assert python(folder, *AUTOLOAD, "acme.py:other").returncode == 0
    result = python(folder, "script.py")
    assert result.stdout.split() == ["figure", "axes"], result.stderr


def test_the_brand_can_be_elsewhere(folder):
    (folder / "work").mkdir()
    done = python(folder, *AUTOLOAD, "acme.py", "--folder", "work")
    assert done.returncode == 0, done.stderr
    result = python(folder / "work", "../script.py")
    assert result.stdout.splitlines()[1] == BRANDED, result.stderr
    assert str(folder) not in (folder / "work" / "matplotlibrc").read_text()


def test_the_environment_variable_reaches_other_folders(folder, tmp_path_factory):
    python(folder, *AUTOLOAD, "acme.py")
    result = python(
        tmp_path_factory.mktemp("elsewhere"),
        str(folder / "script.py"),
        MATPLOTLIBRC=str(folder / "matplotlibrc"),
    )
    assert result.stdout.splitlines()[1] == BRANDED, result.stderr


@pytest.mark.parametrize("way", ["plt = other.pyplot()", "other.activate()"])
def test_a_brand_in_the_code_wins(folder, way):
    python(folder, *AUTOLOAD, "acme.py")
    (folder / "script.py").write_text(
        "import matplotlib.pyplot as plt; from acme import other\n"
        f"{way}\nfig, ax = plt.subplots()\n"
        "print(fig.brand is other, ax.plot([1])[0].get_color())"
    )
    assert python(folder, "script.py").stdout == "True #111111\n"


def test_a_changed_brand_gives_a_warning_once(folder):
    python(folder, *AUTOLOAD, "acme.py")
    # Another length too: Python reuses the bytecode of a file with the same size and
    # the same second of its last change.
    changed = BRAND.replace("#0b6e4f", "#0000ff") + "# changed\n"
    (folder / "acme.py").write_text(changed)
    (folder / "script.py").write_text(SCRIPT + "plt.figure()")
    result = python(folder, "script.py")
    assert result.stderr.count("Write it again") == 1
    python(folder, *AUTOLOAD, "acme.py")
    result = python(folder, "script.py")
    assert "#0000ff" in result.stdout
    assert result.stderr == ""


def test_a_changed_working_folder_gives_a_warning(folder):
    python(folder, *AUTOLOAD, "acme.py")
    script = SCRIPT.replace("import sys", "import sys, os", 1)
    script = script.replace("fig, ax", "os.mkdir('x'); os.chdir('x'); fig, ax", 1)
    (folder / "script.py").write_text(script)
    result = python(folder, "script.py")
    assert "#0b6e4f" in result.stdout, result.stderr
    assert "MATPLOTLIBRC" in result.stderr


def test_lines_of_others_are_kept(folder):
    path = folder / "matplotlibrc"
    path.write_text("lines.linewidth: 3\n")
    refused = python(folder, *AUTOLOAD, "acme.py")
    assert refused.returncode == 2
    assert path.read_text() == "lines.linewidth: 3\n"
    path.unlink()
    python(folder, *AUTOLOAD, "acme.py")
    first = path.read_text()
    path.write_text("savefig.dpi: 99\n" + first + "lines.linewidth: 3\n")
    python(folder, *AUTOLOAD, "acme.py")
    assert path.read_text() == "savefig.dpi: 99\n" + first + "lines.linewidth: 3\n"


def test_the_file_has_every_value(tmp_path):
    rc = {
        "lines.linewidth": 2.5,
        "axes.facecolor": "#fafafa",
        "figure.hooks": ["a:b"],
        "savefig.bbox": "tight",
        "axes.prop_cycle": cycler(color=["#ff0000", "b"], linestyle=["-", ":"]),
    }
    brand = mbp.Brand(colors={}, cycle=["red"], font="Font With Spaces", rc=rc)
    path = tmp_path / "matplotlibrc"
    path.write_text(autoload._format_block(brand, "acme.py"))
    read = mpl.rc_params_from_file(path, use_default_template=False)
    assert read["font.family"] == ["Font With Spaces", "DejaVu Sans"]
    assert read["axes.facecolor"] == "#fafafa"
    assert read["lines.linewidth"] == 2.5
    assert read["savefig.bbox"] == "tight"
    assert read["figure.hooks"][0] == "a:b"
    assert read["axes.prop_cycle"].by_key() == {
        "color": ["#ff0000", "#0000ff"],
        "linestyle": ["-", ":"],
    }


def test_a_value_that_does_not_fit_is_named():
    brand = mbp.Brand(colors={}, cycle=["red"], font="One, Two")
    with pytest.raises(ValueError, match=r"font\.family"):
        autoload._format_block(brand, "acme.py")


def test_the_file_is_the_same_in_each_process(folder):
    # a cycler keeps its keys in a set, whose order depends on the hash seed
    code = (
        "import mpl_brandpacker as mbp; from cycler import cycler\n"
        "from mpl_brandpacker import autoload\n"
        "c = cycler(color=['r', 'b'], linestyle=['-', ':'], linewidth=[1, 2])\n"
        "b = mbp.Brand(colors={}, cycle=['r'], rc={'axes.prop_cycle': c})\n"
        "print(autoload._format_block(b, 'acme.py'))"
    )
    results = [python(folder, "-c", code, PYTHONHASHSEED=str(i)) for i in range(5)]
    assert [result.stderr for result in results] == [""] * 5
    assert len({result.stdout for result in results}) == 1
