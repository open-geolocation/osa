"""Rules that JSON Schema cannot express, run under every profile."""

from __future__ import annotations

import re
from collections import deque
from collections.abc import Iterator
from typing import Any

from jsonschema.exceptions import ValidationError

_MEDIA_IMAGE = re.compile(r"!\[[^\]]*\]\(\s*<?osa:media/([^)\s>]*)")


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


def iter_errors(document: Any) -> Iterator[ValidationError]:
    """Yield every break of a rule outside the schemas."""
    items = document.get("items") if isinstance(document, dict) else None
    if not isinstance(items, list):
        return
    yield from _proof_media(items)
