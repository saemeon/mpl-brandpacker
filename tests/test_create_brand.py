"""A brand made from the template carries its own name everywhere."""

import re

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
