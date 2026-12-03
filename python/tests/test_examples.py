from pathlib import Path

import pytest

import osa
from osa.models import Document

from conftest import CONFORMANCE, EXAMPLES, REPO, load

VALID = sorted(EXAMPLES.glob("*.osa.json"))
INVALID = sorted(CONFORMANCE.glob("*.osa.json"))

EXPECTED = {
    "camera-point-without-source": "osa_camera_without_source",
    "case-cites-unknown-event": "osa_unknown_event",
    "case-cites-unknown-source": "osa_unknown_source",
    "case-empty-authors": "minItems",
    "case-field-set-to-null": "type",
    "case-id-twice": "osa_duplicate_case",
    "case-invalid-id": "pattern",
    "case-missing-title": "required",
    "case-unknown-key-without-prefix": "additionalProperties",
    "cases-empty": "minItems",
    "empty-document": "osa_empty_document",
    "event-cites-unknown-source": "osa_unknown_source",
    "event-cites-unknown-source-version": "osa_unknown_source_version",
    "event-cites-versioned-source-without-version": "osa_unknown_source_version",
    "event-id-twice": "osa_duplicate_event",
    "observed-time-without-source": "osa_observed_without_source",
    "optional-field-set-to-null": "type",
    "point-names-unknown-source": "osa_unknown_source",
    "source-listed-twice": "osa_duplicate_source",
    "source-version-listed-twice": "osa_duplicate_source",
    "source-version-zero": "minimum",
    "source-versions-one-without-version": "osa_source_without_version",
    "source-without-links-or-media": "osa_source_without_content",
    "time-instant-with-suffix": "osa_time_value",
    "time-instant-without-offset": "osa_time_value",
    "time-interval-mixed": "osa_time_value",
    "time-names-unknown-source": "osa_unknown_source",
    "unknown-key-without-prefix": "additionalProperties",
}


def name(path: Path) -> str:
    return path.name.removesuffix(".osa.json")


def test_every_invalid_example_has_an_expected_code():
    assert VALID
    assert sorted(map(name, INVALID)) == sorted(EXPECTED)


@pytest.mark.parametrize("path", VALID, ids=name)
def test_valid_example_validates(path: Path):
    osa.validate(load(path))


@pytest.mark.parametrize("path", VALID, ids=name)
def test_valid_example_loads_into_models(path: Path):
    document = Document.model_validate(load(path))
    assert document.cases or document.events or document.sources


@pytest.mark.parametrize("path", INVALID, ids=name)
def test_invalid_example_fails_with_its_code(path: Path):
    codes = {error.validator for error in osa.iter_errors(load(path))}
    assert codes == {EXPECTED[name(path)]}
    with pytest.raises(osa.ValidationError):
        osa.validate(load(path))


def _walk(schema, file, pointer, instance, seen):
    while "$ref" in schema:
        target, _, fragment = schema["$ref"].partition("#")
        file = target or file
        pointer = fragment
        schema = SCHEMA_FILES[file]
        for part in filter(None, fragment.split("/")):
            schema = schema[part]
    if isinstance(instance, dict):
        expected_type = schema.get("properties", {}).get("type", {}).get("const")
        if expected_type is not None and expected_type != instance.get("type"):
            return
        for name, child in schema.get("properties", {}).items():
            if name in instance:
                seen.add((file, pointer, name))
                _walk(child, file, f"{pointer}/properties/{name}", instance[name], seen)
    elif isinstance(instance, list) and "items" in schema:
        for item in instance:
            _walk(schema["items"], file, f"{pointer}/items", item, seen)
    for keyword in ("oneOf", "anyOf"):
        for index, option in enumerate(schema.get(keyword, [])):
            _walk(option, file, f"{pointer}/{keyword}/{index}", instance, seen)


def _declared(node, file, pointer=""):
    if isinstance(node, dict):
        for name in node.get("properties", {}) if node.get("type") == "object" else ():
            yield file, pointer, name
        for key, value in node.items():
            yield from _declared(value, file, f"{pointer}/{key}")
    elif isinstance(node, list):
        for index, value in enumerate(node):
            yield from _declared(value, file, f"{pointer}/{index}")


SCHEMA_FILES = {path.name: load(path) for path in (REPO / "schemas").glob("*.schema.json")}


def test_all_fields_example_uses_every_declared_property():
    seen = set()
    _walk(SCHEMA_FILES["document.schema.json"], "document.schema.json", "", load(EXAMPLES / "all-fields.osa.json"), seen)
    declared = {entry for file, schema in SCHEMA_FILES.items() for entry in _declared(schema, file)}
    missing = sorted(declared - seen)
    assert not missing, f"examples/all-fields.osa.json never uses: {missing}"
