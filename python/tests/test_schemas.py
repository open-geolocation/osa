import pytest

from conftest import REPO, load

SCHEMAS = sorted((REPO / "schemas").rglob("*.schema.json"))
ROOT = "https://osa.vidit.app/schemas/v0/"


@pytest.mark.parametrize("path", SCHEMAS, ids=lambda p: p.stem)
def test_id_follows_the_file_path(path):
    assert load(path)["$id"] == ROOT + path.relative_to(REPO / "schemas").as_posix()


def _properties(node, where=""):
    if isinstance(node, dict):
        for name, value in node.get("properties", {}).items():
            yield f"{where}/{name}", value
        for key, value in node.items():
            if key not in {"if", "then", "else", "not", "contains", "allOf", "anyOf"}:
                yield from _properties(value, f"{where}/{key}")
    elif isinstance(node, list):
        for value in node:
            yield from _properties(value, where)


@pytest.mark.parametrize("path", SCHEMAS, ids=lambda p: p.stem)
def test_every_property_has_a_description(path):
    missing = [where for where, value in _properties(load(path)) if "description" not in value]
    assert not missing
