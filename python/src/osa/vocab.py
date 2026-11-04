"""Read the OSA controlled vocabularies bundled with the package."""

from __future__ import annotations

import json
from functools import cache
from importlib.resources import files
from typing import Any

__all__ = ["load", "names", "terms"]


def _root():
    return files("osa") / "_vocab"


def names() -> list[str]:
    """Return the name of every vocabulary, such as ``source-kind``."""
    return list(_names())


@cache
def _names() -> tuple[str, ...]:
    return tuple(sorted(e.name.removesuffix(".json") for e in _root().iterdir() if e.name.endswith(".json")))


@cache
def _read(name: str) -> dict[str, Any]:
    if name not in _names():
        raise KeyError(name)
    return json.loads((_root() / f"{name}.json").read_text(encoding="utf-8"))


def load(name: str) -> dict[str, Any]:
    """Return the full vocabulary ``name``. Raise ``KeyError`` for an unknown name."""
    return json.loads(json.dumps(_read(name)))


def terms(name: str) -> tuple[str, ...]:
    """Return the term ids of vocabulary ``name`` in file order."""
    return tuple(term["id"] for term in _read(name)["terms"])
