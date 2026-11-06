import pytest

import osa

from conftest import REPO, load

SCHEMAS = sorted((REPO / "schemas").glob("*.schema.json"))
EXTENSION = "^[a-z][a-z0-9_]*:"


@pytest.mark.parametrize("path", SCHEMAS, ids=lambda p: p.stem)
def test_id_follows_the_file_name(path):
    assert load(path)["$id"] == osa.SCHEMA_ROOT + path.name


def _objects(node, where=""):
    if isinstance(node, dict):
        if node.get("type") == "object":
            yield where, node
        for key, value in node.items():
            yield from _objects(value, f"{where}/{key}")
    elif isinstance(node, list):
        for index, value in enumerate(node):
            yield from _objects(value, f"{where}/{index}")


@pytest.mark.parametrize("path", SCHEMAS, ids=lambda p: p.stem)
def test_every_object_takes_extensions_only(path):
    for where, node in _objects(load(path)):
        assert node.get("additionalProperties") is False, where
        assert list(node.get("patternProperties", {})) == [EXTENSION], where


@pytest.mark.parametrize("path", SCHEMAS, ids=lambda p: p.stem)
def test_every_property_has_a_description(path):
    missing = [
        f"{where}/{name}"
        for where, node in _objects(load(path))
        for name, value in node.get("properties", {}).items()
        if "description" not in value
    ]
    assert not missing
