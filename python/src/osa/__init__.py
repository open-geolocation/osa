"""Validate OSA documents and packages, and compute ids."""

from __future__ import annotations

import hashlib
import json
import re
import uuid
import zipfile
from collections.abc import Iterator
from functools import cache
from importlib.resources import files
from os import PathLike
from typing import IO, Any

from jsonschema import Draft202012Validator
from jsonschema.exceptions import ValidationError, best_match
from referencing import Registry, Resource

from osa import _checks
from osa._checks import is_time_value

__all__ = ["OSA_IDS", "PACKAGE_DOCUMENT", "SCHEMA_ROOT", "ValidationError", "derive_id", "is_time_value", "iter_errors", "read_package", "validate"]

SCHEMA_ROOT = "https://open-geolocation.org/osa/schemas/0.5.0/"
_DOCUMENT = SCHEMA_ROOT + "document.schema.json"
PACKAGE_DOCUMENT = "document.osa.json"
OSA_IDS = uuid.uuid5(uuid.NAMESPACE_URL, "https://open-geolocation.org/osa/ids")
_KINDS = ("case", "event", "source")
_TOOL = re.compile(r"[a-z][a-z0-9_]{0,63}")
_UUID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}")


@cache
def _validator() -> Draft202012Validator:
    resources = []
    for entry in (files("osa") / "schemas").iterdir():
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
    """Yield every way ``document`` breaks the OSA schemas and rules."""
    for error in _validator().iter_errors(document):
        yield _checks.coded(error)
    yield from _checks.iter_errors(document)


def validate(document: Any) -> None:
    """Raise ``ValidationError`` when ``document`` is not a valid OSA document."""
    error = best_match(iter_errors(document))
    if error is not None:
        raise error


def derive_id(origin: str, kind: str, native_id: str) -> str:
    """Return the id of a record that the tool ``origin`` identifies by ``native_id``.

    A native id that already has the form of an OSA id is kept, in lowercase.
    Any other native id gives ``uuid5(OSA_IDS, "<origin>:<kind>:<native_id>")``,
    so every tool computes the same id for the same record. ``origin`` is the
    record's ``origin.tool``, the lowercase name of the tool that publishes the
    native id, ``kind`` is ``case``, ``event`` or ``source``, and ``native_id``
    is used exactly as that tool publishes it.
    """
    if not isinstance(origin, str) or not _TOOL.fullmatch(origin):
        raise ValueError(f"{origin!r} is not a lowercase tool name")
    if kind not in _KINDS:
        raise ValueError(f"{kind!r} is not case, event or source")
    if not isinstance(native_id, str) or not native_id:
        raise ValueError(f"{native_id!r} is not a native id")
    if _UUID.fullmatch(native_id.lower()):
        return native_id.lower()
    return str(uuid.uuid5(OSA_IDS, f"{origin}:{kind}:{native_id}"))


def _package_error(code: str, message: str) -> ValidationError:
    return ValidationError(message, validator=code)


def read_package(package: str | PathLike[str] | IO[bytes]) -> dict[str, Any]:
    """Open a ``.osa.zip`` package, check it, and return its document.

    The document must be valid, and every file under ``files/`` must be named by
    a digest in the document and match it. A file is identified by the 64
    hexadecimal characters before the first dot of its name, so an extension is
    ignored and optional. Two files with the same digest are refused. A package
    may leave any file out.
    """
    with zipfile.ZipFile(package) as archive:
        names = [name for name in archive.namelist() if not name.endswith("/")]
        if PACKAGE_DOCUMENT not in names:
            raise _package_error("osa_package_document", f"The package holds no {PACKAGE_DOCUMENT}")
        document = json.loads(archive.read(PACKAGE_DOCUMENT))
        validate(document)
        named = {
            media["sha256"]
            for media in [source.get("media") for source in document["sources"]]
            + [image for event in document["events"] for image in event.get("proof", {}).get("media", [])]
            if media
        }
        seen: set[str] = set()
        for name in names:
            if name == PACKAGE_DOCUMENT:
                continue
            digest = name.removeprefix("files/").split(".")[0] if name.startswith("files/") else ""
            if digest not in named:
                raise _package_error("osa_package_unnamed", f"The document names no file {name}")
            if digest in seen:
                raise _package_error("osa_package_duplicate", f"The package holds the digest {digest} twice")
            seen.add(digest)
            with archive.open(name) as file:
                if hashlib.file_digest(file, "sha256").hexdigest() != digest:
                    raise _package_error("osa_package_digest", f"The bytes of {name} do not match its digest")
    return document
