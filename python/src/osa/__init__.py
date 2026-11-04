"""Validate OSA documents against the bundled JSON Schemas."""

from __future__ import annotations

import json
from collections.abc import Iterator
from functools import cache
from importlib.resources import files
from typing import Any

from jsonschema import Draft202012Validator
from jsonschema.exceptions import ValidationError
from referencing import Registry, Resource

__all__ = ["SCHEMA_ROOT", "ValidationError", "iter_errors", "validate"]

SCHEMA_ROOT = "https://osa.vidit.app/schemas/v0/"
_DOCUMENT_ID = SCHEMA_ROOT + "document.schema.json"


@cache
def _registry() -> Registry:
    resources = []
    root = files("osa") / "schemas"
    for folder in (root, root / "defs"):
        for entry in folder.iterdir():
            if entry.name.endswith(".schema.json"):
                contents = json.loads(entry.read_text(encoding="utf-8"))
                resources.append((contents["$id"], Resource.from_contents(contents)))
    return Registry().with_resources(resources)


@cache
def _validator() -> Draft202012Validator:
    registry = _registry()
    schema = registry.contents(_DOCUMENT_ID)
    return Draft202012Validator(
        schema,
        registry=registry,
        format_checker=Draft202012Validator.FORMAT_CHECKER,
    )


def iter_errors(document: Any) -> Iterator[ValidationError]:
    """Yield every way ``document`` breaks the OSA document schema."""
    yield from _validator().iter_errors(document)


def validate(document: Any) -> None:
    """Raise ``ValidationError`` when ``document`` is not a valid OSA document."""
    _validator().validate(document)
