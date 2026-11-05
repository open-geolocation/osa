"""Validate OSA documents against the bundled JSON Schemas."""

from __future__ import annotations

import json
from collections.abc import Iterator
from functools import cache
from importlib.resources import files
from typing import Any

from jsonschema import Draft202012Validator
from jsonschema.exceptions import ValidationError, best_match
from referencing import Registry, Resource

from osa import _checks

__all__ = ["SCHEMA_ROOT", "ValidationError", "iter_errors", "validate"]

SCHEMA_ROOT = "https://osa.vidit.app/schemas/v0/"
_DOCUMENT = SCHEMA_ROOT + "document.schema.json"


@cache
def _validator() -> Draft202012Validator:
    resources = []
    root = files("osa") / "schemas"
    for folder in (root, root / "defs"):
        for entry in folder.iterdir():
            if entry.name.endswith(".schema.json"):
                contents = json.loads(entry.read_text(encoding="utf-8"))
                resources.append((contents["$id"], Resource.from_contents(contents)))
    registry = Registry().with_resources(resources)
    return Draft202012Validator(
        registry.contents(_DOCUMENT),
        registry=registry,
        format_checker=Draft202012Validator.FORMAT_CHECKER,
    )


def iter_errors(document: Any) -> Iterator[ValidationError]:
    """Yield every way ``document`` breaks the OSA schemas."""
    yield from _validator().iter_errors(document)
    yield from _checks.iter_errors(document)


def validate(document: Any) -> None:
    """Raise ``ValidationError`` when ``document`` is not a valid OSA document."""
    error = best_match(iter_errors(document))
    if error is not None:
        raise error
