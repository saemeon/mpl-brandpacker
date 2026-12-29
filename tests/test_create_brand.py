"""A brand made from the template carries its own name everywhere."""

import os
import re
import subprocess
import sys

import pytest

from mpl_brandpacker.create_brand import create_brand


@pytest.fixture
def brand(tmp_path):
    return create_brand("acme_corp", output=tmp_path / "acme_corp", author="Jane Doe")


def test_no_file_keeps_the_name_of_the_template(brand):
    files = [path for path in brand.rglob("*") if path.is_file()]
    stub = brand / "src" / "acme_corp" / "pyplot.pyi"
    assert stub in files
    assert "from acme_corp.axes import MyAxes" in stub.read_text(encoding="utf-8")
    left = [
        str(path.relative_to(brand))
        for path in files
        if re.search("my[_-]brand", path.read_text(encoding="utf-8"))
    ]
    assert left == []


def test_the_project_file_has_the_new_name_and_author(brand):
    project = (brand / "pyproject.toml").read_text(encoding="utf-8")
    assert 'name = "acme-corp"' in project
    assert 'name = "Jane Doe"' in project


# Runs in the generated brand: prints one line per finding, nothing if all is well.
CHECK = """
import io
import acme_corp.pyplot as plt
from acme_corp import Sizes

fig, ax = plt.subplots(figsize=Sizes.full)
plt.title("Title", fontsize=14, style="italic")
plt.subtitle("Subtitle")
plt.sources("Source", color="red")
plt.footnote("Note")
plt.plot([1, 2], label="line")
plt.xlabel("x")
plt.legend()
fig.canvas.draw()
if len(ax.lines) != 1 or ax.get_xlabel() != "x" or ax.get_legend() is None:
    print("pyplot does not draw into the chart")
if fig.axes != [ax]:
    print("the header or footer is among fig.axes")
header, footer = fig._brand_header.ax, fig._brand_footer.ax
title, subtitle = header.texts
boxes = [text.get_window_extent() for text in (title, subtitle)]
if boxes[0].overlaps(boxes[1]):
    print("title and subtitle overlap")
if header.lines or header.patches:
    print("the header holds more than text")
if (title.get_fontsize(), title.get_style()) != (14, "italic"):
    print("the subtitle resets the options of the title")
if footer.texts[0].get_color() != "red":
    print("the footnote resets the options of the source")
if ax.get_position().y1 > header.get_position().y0:
    print("the chart runs into the header")

fig, axs = plt.subplots(5, 1)
plt.title("Title")
plt.sources("Source")
if min(a.get_position().height for a in axs) <= 0.05:
    print("five rows have no room")

fig, ax = plt.subplots()
plt.title("First")
fig.clear()
plt.title("Second")
if [a.texts[0].get_text() for a in fig.artists] != ["Second"]:
    print("no new title after clear")

plt.subplots(subplot_kw={"projection": "polar"})
plt.savefig(io.BytesIO())
"""


def run(brand, *args):
    path = os.pathsep.join([str(brand / "src"), *sys.path])
    env = {**os.environ, "PYTHONPATH": path, "MPLBACKEND": "Agg"}
    return subprocess.run(
        [sys.executable, *args],
        cwd=brand,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


def test_the_header_and_footer_leave_the_chart_alone(brand):
    result = run(brand, "-c", CHECK)
    assert result.returncode == 0, result.stderr
    assert result.stdout == ""


def test_the_demo_runs(brand):
    pytest.importorskip("mpltablekit", reason="the demo draws a table")
    result = run(brand, "examples/demo.py")
    assert result.returncode == 0, result.stderr
    assert len(list(brand.glob("demo_*.png"))) == 4


def test_a_table_can_follow_the_title(brand):
    pytest.importorskip("mpltablekit", reason="draws a table")
    code = (
        "import io, pandas as pd, acme_corp.pyplot as plt\n"
        "plt.subplots(); plt.title('T'); plt.table(pd.DataFrame({'a': [1]}))\n"
        "plt.savefig(io.BytesIO())"
    )
    result = run(brand, "-c", code)
    assert result.returncode == 0, result.stderr
