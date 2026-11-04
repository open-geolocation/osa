"""Rules that JSON Schema cannot express, run under every profile."""

from __future__ import annotations

import re
from collections import deque
from collections.abc import Iterator
from typing import Any

from jsonschema.exceptions import ValidationError

_MEDIA_IMAGE = re.compile(r"!\[[^\]]*\]\(\s*<?osa:media/([^)\s>]*)")
_LOCATION_KEYS = ("location", "capture_position", "location_guess")
MAX_FOOTPRINT_POSITIONS = 4096


def _error(message: str, check: str, path: list[Any], instance: Any) -> ValidationError:
    return ValidationError(message, validator=check, path=deque(path), instance=instance)


def _proof_media(items: list[Any]) -> Iterator[ValidationError]:
    for index, item in enumerate(items):
        if not isinstance(item, dict) or item.get("type") != "event":
            continue
        proof = item.get("proof")
        if not isinstance(proof, dict) or not isinstance(proof.get("text"), str):
            continue
        media = proof.get("media")
        held = {one.get("sha256") for one in media if isinstance(one, dict)} if isinstance(media, list) else set()
        for digest in _MEDIA_IMAGE.findall(proof["text"]):
            if digest not in held:
                yield _error(
                    f"The proof text references osa:media/{digest}, which proof.media does not hold",
                    "osa_proof_media",
                    ["items", index, "proof", "text"],
                    proof["text"],
                )


def _locations(node: Any, path: list[Any]) -> Iterator[tuple[dict[str, Any], list[Any]]]:
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "extensions":
                continue
            if key in _LOCATION_KEYS and isinstance(value, dict):
                yield value, [*path, key]
            else:
                yield from _locations(value, [*path, key])
    elif isinstance(node, list):
        for index, value in enumerate(node):
            yield from _locations(value, [*path, index])


def _rings(footprint: dict[str, Any]) -> Iterator[tuple[list[Any], list[Any]]]:
    coordinates = footprint.get("coordinates")
    if not isinstance(coordinates, list):
        return
    if footprint.get("type") == "Polygon":
        polygons = [([], coordinates)]
    elif footprint.get("type") == "MultiPolygon":
        polygons = [([index], polygon) for index, polygon in enumerate(coordinates)]
    else:
        return
    for where, polygon in polygons:
        if isinstance(polygon, list):
            for index, ring in enumerate(polygon):
                if isinstance(ring, list) and ring:
                    yield ring, ["coordinates", *where, index]


def _footprints(items: list[Any]) -> Iterator[ValidationError]:
    for location, path in _locations(items, ["items"]):
        footprint = location.get("footprint")
        if not isinstance(footprint, dict):
            continue
        where = [*path, "footprint"]
        total = 0
        for ring, ring_path in _rings(footprint):
            total += len(ring)
            if ring[0] != ring[-1]:
                yield _error(
                    "A footprint ring ends on a position other than its first",
                    "osa_ring_closed",
                    [*where, *ring_path],
                    ring,
                )
        if total > MAX_FOOTPRINT_POSITIONS:
            yield _error(
                f"A footprint holds {total} positions, more than {MAX_FOOTPRINT_POSITIONS}",
                "osa_footprint_size",
                where,
                footprint,
            )


def iter_errors(document: Any) -> Iterator[ValidationError]:
    """Yield every break of a rule outside the schemas."""
    items = document.get("items") if isinstance(document, dict) else None
    if not isinstance(items, list):
        return
    yield from _proof_media(items)
    yield from _footprints(items)
