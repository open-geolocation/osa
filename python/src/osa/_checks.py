"""Rules of the OSA format outside JSON Schema, and stable codes for the schema conditionals."""

from __future__ import annotations

import re
from collections import Counter, deque
from collections.abc import Iterator
from datetime import date, datetime
from typing import Any

from jsonschema.exceptions import ValidationError

_DATE = re.compile(r"([0-9]{4}(-[0-9]{2}(-[0-9]{2})?)?)[~?%]?")
_INSTANT = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(\.[0-9]+)?(Z|[+-][0-9]{2}:[0-9]{2})")


def _error(code: str, message: str, path: list[Any], instance: Any) -> ValidationError:
    return ValidationError(message, validator=code, path=deque(path), instance=instance)


def _list(node: Any, key: str) -> list[Any]:
    value = node.get(key) if isinstance(node, dict) else None
    return value if isinstance(value, list) else []


def _kind(bound: str) -> str | None:
    """Return "date", "instant" or None for a bound that is neither."""
    try:
        if match := _DATE.fullmatch(bound):
            date.fromisoformat((match[1] + "-01-01")[:10])
            return "date"
        if _INSTANT.fullmatch(bound):
            datetime.fromisoformat(bound)
            return "instant"
    except ValueError:
        return None
    return None


def is_time_value(value: str) -> bool:
    """Whether ``value`` follows the grammar of a time statement's value."""
    bounds = value.split("/")
    if len(bounds) == 1:
        return _kind(value) is not None
    if len(bounds) != 2:
        return False
    kinds = {_kind(bound) for bound in bounds if bound != ".."}
    return len(kinds) == 1 and None not in kinds


def _ids(records: list[Any], kind: str, code: str) -> Iterator[ValidationError]:
    counts = Counter(record["id"] for record in records if isinstance(record, dict) and "id" in record)
    for index, record in enumerate(records):
        if isinstance(record, dict) and "id" in record and counts[record["id"]] > 1:
            yield _error(code, f"The {kind} id {record['id']} appears more than once", [f"{kind}s", index, "id"], record["id"])


def _version(record: Any) -> int | None:
    """Return the version of a source or a citation, or None when it has none or a malformed one."""
    value = record.get("version") if isinstance(record, dict) else None
    return value if isinstance(value, int) and not isinstance(value, bool) else None


def _source_entries(sources: list[Any]) -> dict[Any, list[int | None]]:
    """Map each source id to the versions of its entries, in order, None for an entry without one."""
    entries: dict[Any, list[int | None]] = {}
    for source in sources:
        if isinstance(source, dict) and isinstance(source.get("id"), str):
            entries.setdefault(source["id"], []).append(_version(source))
    return entries


def _source_versions(sources: list[Any]) -> Iterator[ValidationError]:
    entries = _source_entries(sources)
    for index, source in enumerate(sources):
        if not (isinstance(source, dict) and isinstance(source.get("id"), str)):
            continue
        versions = entries[source["id"]]
        if len(set(versions)) > 1 and _version(source) is None:
            yield _error(
                "osa_source_without_version",
                f"The source {source['id']} appears more than once, and this entry has no version",
                ["sources", index, "id"],
                source["id"],
            )
        if versions.count(_version(source)) > 1:
            yield _error(
                "osa_duplicate_source",
                f"The source {source['id']} appears more than once with the same version",
                ["sources", index, "id"],
                source["id"],
            )


def _citation_versions(event: Any, where: list[Any], entries: dict[Any, list[int | None]]) -> Iterator[ValidationError]:
    for index, cited in enumerate(_list(event, "sources")):
        if not (isinstance(cited, dict) and cited.get("id") in entries):
            continue
        versions, version = entries[cited["id"]], _version(cited)
        if version is not None and version not in versions:
            yield _error(
                "osa_unknown_source_version",
                f"The document has no version {version} of the source {cited['id']}",
                [*where, "sources", index, "version"],
                version,
            )
        elif version is None and None not in versions and len(versions) > 1:
            yield _error(
                "osa_unknown_source_version",
                f"The citation of the source {cited['id']} names no version, and every entry of this source has one",
                [*where, "sources", index],
                cited["id"],
            )


def _references(event: Any, where: list[Any]) -> Iterator[tuple[list[Any], Any]]:
    for index, cited in enumerate(_list(event, "sources")):
        if isinstance(cited, dict) and "id" in cited:
            yield [*where, "sources", index, "id"], cited["id"]
    for index, entry in enumerate(_list(event, "time")):
        if isinstance(entry, dict) and "source" in entry:
            yield [*where, "time", index, "source"], entry["source"]
    proof = event.get("proof") if isinstance(event, dict) else None
    for index, point in enumerate(_list(proof, "points")):
        if isinstance(point, dict) and "source" in point:
            yield [*where, "proof", "points", index, "source"], point["source"]


def _time_values(event: Any, where: list[Any]) -> Iterator[ValidationError]:
    for index, entry in enumerate(_list(event, "time")):
        if not isinstance(entry, dict):
            continue
        value = entry.get("value")
        if isinstance(value, str) and not is_time_value(value):
            yield _error("osa_time_value", f"{value!r} is not a date, an instant with offset, or an interval of two dates or two instants", [*where, "time", index, "value"], value)


_CONDITIONAL = {
    (("source",), "observed"): ("osa_observed_without_source", "An observed time names no source"),
    (("source",), "camera"): ("osa_camera_without_source", "A camera point names no source"),
    (("media",), None): ("osa_source_without_content", "A source has neither links nor media"),
}


def coded(error: ValidationError) -> ValidationError:
    """Give a schema conditional that fails its stable code."""
    if error.validator == "required" and list(error.schema_path)[-2:] == ["then", "required"]:
        key = (tuple(error.validator_value), error.instance.get("role"))
        if key in _CONDITIONAL:
            error.validator, error.message = _CONDITIONAL[key]
    return error


def iter_errors(document: Any) -> Iterator[ValidationError]:
    """Yield every break of a rule outside the schemas."""
    cases, events, sources = _list(document, "cases"), _list(document, "events"), _list(document, "sources")
    if isinstance(document, dict) and not cases and not events and not sources:
        yield _error("osa_empty_document", "A document must hold at least one case, event, or source", [], document)
    yield from _ids(cases, "case", "osa_duplicate_case")
    yield from _ids(events, "event", "osa_duplicate_event")
    yield from _source_versions(sources)
    known_events = {event["id"] for event in events if isinstance(event, dict) and "id" in event}
    entries = _source_entries(sources)
    known_sources = {source["id"] for source in sources if isinstance(source, dict) and "id" in source}
    for index, case in enumerate(cases):
        for ref_index, ref in enumerate(_list(case, "events")):
            if isinstance(ref, dict) and "id" in ref and ref["id"] not in known_events:
                yield _error(
                    "osa_unknown_event",
                    f"The event {ref['id']} is not in the document's events",
                    ["cases", index, "events", ref_index, "id"],
                    ref["id"],
                )
        for ref_index, ref in enumerate(_list(case, "sources")):
            if isinstance(ref, dict) and "id" in ref and ref["id"] not in known_sources:
                yield _error(
                    "osa_unknown_source",
                    f"The source {ref['id']} is not in the document's sources",
                    ["cases", index, "sources", ref_index, "id"],
                    ref["id"],
                )
    for index, event in enumerate(events):
        yield from _time_values(event, ["events", index])
        yield from _citation_versions(event, ["events", index], entries)
        for path, source_id in _references(event, ["events", index]):
            if source_id not in known_sources:
                yield _error(
                    "osa_unknown_source",
                    f"The source {source_id} is not in the document's sources",
                    path,
                    source_id,
                )
