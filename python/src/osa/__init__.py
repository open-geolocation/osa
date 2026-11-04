"""Validate OSA documents against the bundled JSON Schemas and profiles."""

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

__all__ = ["PROFILES", "SCHEMA_ROOT", "ValidationError", "iter_errors", "validate"]

SCHEMA_ROOT = "https://osa.vidit.app/schemas/v0/"
PROFILES = {
    "core": SCHEMA_ROOT + "document.schema.json",
    "publishable": SCHEMA_ROOT + "profiles/publishable.schema.json",
}


@cache
def _registry() -> Registry:
    resources = []
    root = files("osa") / "schemas"
    for folder in (root, root / "defs", root / "profiles"):
        for entry in folder.iterdir():
            if entry.name.endswith(".schema.json"):
                contents = json.loads(entry.read_text(encoding="utf-8"))
                resources.append((contents["$id"], Resource.from_contents(contents)))
    return Registry().with_resources(resources)


@cache
def _validator(profile: str) -> Draft202012Validator:
    if profile not in PROFILES:
        raise ValueError(f"Unknown profile {profile!r}: choose one of {', '.join(PROFILES)}")
    registry = _registry()
    return Draft202012Validator(
        registry.contents(PROFILES[profile]),
        registry=registry,
        format_checker=Draft202012Validator.FORMAT_CHECKER,
    )


def iter_errors(document: Any, profile: str = "core") -> Iterator[ValidationError]:
    """Yield every way ``document`` breaks the OSA ``profile``: ``core`` or ``publishable``."""
    yield from _validator(profile).iter_errors(document)
    yield from _checks.iter_errors(document)


def validate(document: Any, profile: str = "core") -> None:
    """Raise ``ValidationError`` when ``document`` does not meet the OSA ``profile``."""
    error = best_match(iter_errors(document, profile))
    if error is not None:
        raise error
