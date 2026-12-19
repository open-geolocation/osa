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


def _document():
    return load(REPO / "examples" / "three-sources.osa.json")


@pytest.mark.parametrize(
    "id_",
    [
        "4f1c0c2e-8a7b-4d2e-9c1a-2b3c4d5e6f70",
        "6ba7b811-9dad-51d1-80b4-00c04fd430c8",
        "018f3c1e-7b2a-7c3d-8e4f-5a6b7c8d9e0f",
    ],
)
def test_id_accepts_any_uuid_version(id_):
    document = _document()
    document["events"][0]["id"] = id_
    osa.validate(document)


@pytest.mark.parametrize("id_", ["4F1C0C2E-8A7B-4D2E-9C1A-2B3C4D5E6F70", "4f1c0c2e-8a7b-0d2e-9c1a-2b3c4d5e6f70", "4f1c0c2e-8a7b-4d2e-7c1a-2b3c4d5e6f70", "not-a-uuid"])
def test_id_refuses_what_is_not_a_uuid(id_):
    document = _document()
    document["events"][0]["id"] = id_
    with pytest.raises(osa.ValidationError):
        osa.validate(document)


@pytest.mark.parametrize("posted_at, valid", [("2026-03-14", True), ("2026-03-14T09:12:00Z", True), ("2026-03", False), ("2026-02-30", False), ("2026-03-14T09:12", False)])
def test_posted_at_takes_an_instant_or_a_day(posted_at, valid):
    document = _document()
    document["sources"][0]["links"][0]["posted_at"] = posted_at
    if valid:
        osa.validate(document)
    else:
        with pytest.raises(osa.ValidationError):
            osa.validate(document)


def _resolved(schema, base):
    while "$ref" in schema:
        target, _, pointer = schema["$ref"].partition("#")
        base = load(REPO / "schemas" / target) if target else base
        schema = base
        for part in filter(None, pointer.split("/")):
            schema = schema[part]
    return schema, base


def _accepts_null(schema, base):
    schema, base = _resolved(schema, base)
    if "anyOf" in schema or "oneOf" in schema:
        return any(_accepts_null(option, base) for option in schema.get("anyOf", schema.get("oneOf")))
    if "const" in schema:
        return schema["const"] is None
    if "enum" in schema:
        return None in schema["enum"]
    kind = schema.get("type")
    return kind is None or kind == "null" or (isinstance(kind, list) and "null" in kind)


@pytest.mark.parametrize("path", SCHEMAS, ids=lambda p: p.stem)
def test_no_property_accepts_null(path):
    root = load(path)
    accepting = [
        f"{where}/{name}"
        for where, node in _objects(root)
        for name, value in node.get("properties", {}).items()
        if _accepts_null(value, root)
    ]
    assert not accepting


@pytest.mark.parametrize(
    ("schema_url", "valid"),
    [
        ("https://open-geolocation.org/osa/schemas/0.6.0/document.schema.json", True),
        ("https://open-geolocation.org/osa/schemas/0.6.7/document.schema.json", True),
        ("https://open-geolocation.org/osa/schemas/0.1.0/document.schema.json", False),
        ("https://open-geolocation.org/osa/schemas/0.2.0/document.schema.json", False),
        ("https://open-geolocation.org/osa/schemas/0.3.0/document.schema.json", False),
        ("https://open-geolocation.org/osa/schemas/0.4.0/document.schema.json", False),
        ("https://open-geolocation.org/osa/schemas/0.5.0/document.schema.json", False),
        ("https://open-geolocation.org/osa/schemas/0.7.0/document.schema.json", False),
        ("https://open-geolocation.org/osa/schemas/1.0.0/document.schema.json", False),
    ],
)
def test_schema_url_accepts_0_6_patch_releases(schema_url, valid):
    document = _document()
    document["$schema"] = schema_url
    if valid:
        osa.validate(document)
    else:
        with pytest.raises(osa.ValidationError):
            osa.validate(document)


def test_updated_at_can_be_left_out():
    document = load(REPO / "examples" / "case.osa.json")
    for record in document["cases"] + document["events"]:
        del record["updated_at"]
    osa.validate(document)


def test_withdrawn_without_prefix_is_rejected():
    payload = {"at": "2026-11-06T12:00:00Z", "reason": "Duplicate record."}

    event_doc = _document()
    event_doc["events"][0]["withdrawn"] = payload
    assert {error.validator for error in osa.iter_errors(event_doc)} == {"additionalProperties"}

    case_doc = load(REPO / "examples" / "case.osa.json")
    case_doc["cases"][0]["withdrawn"] = payload
    assert {error.validator for error in osa.iter_errors(case_doc)} == {"additionalProperties"}

    prefixed = _document()
    prefixed["events"][0]["example:withdrawn"] = payload
    osa.validate(prefixed)
