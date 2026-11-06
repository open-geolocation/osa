"""Rules of the OSA format that JSON Schema cannot express. Each error's ``validator`` is a stable code."""

from __future__ import annotations

import re
from collections import Counter, deque
from collections.abc import Iterator
from datetime import date, datetime
from typing import Any

from jsonschema.exceptions import ValidationError

_DATE = re.compile(r"[0-9]{4}(-[0-9]{2}(-[0-9]{2})?)?")
_INSTANT = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(\.[0-9]+)?(Z|[+-][0-9]{2}:[0-9]{2})")


def _error(code: str, message: str, path: list[Any], instance: Any) -> ValidationError:
    return ValidationError(message, validator=code, path=deque(path), instance=instance)


def _list(node: Any, key: str) -> list[Any]:
    value = node.get(key) if isinstance(node, dict) else None
    return value if isinstance(value, list) else []


def _is_point(value: str) -> bool:
    if value.endswith(("~", "?")):
        value = value[:-1]
    try:
        if _DATE.fullmatch(value):
            date.fromisoformat((value + "-01-01")[:10])
            return True
        if _INSTANT.fullmatch(value):
            datetime.fromisoformat(value)
            return True
    except ValueError:
        return False
    return False


def is_time_value(value: str) -> bool:
    """Whether ``value`` follows the grammar of a time statement's value."""
    bounds = value.split("/")
    if len(bounds) == 1:
        return _is_point(value)
    if len(bounds) != 2 or bounds == ["..", ".."]:
        return False
    return all(bound == ".." or _is_point(bound) for bound in bounds)


def _ids(records: list[Any], kind: str, code: str) -> Iterator[ValidationError]:
    counts = Counter(record.get("id") for record in records if isinstance(record, dict))
    for index, record in enumerate(records):
        if isinstance(record, dict) and counts[record.get("id")] > 1:
            yield _error(code, f"The {kind} id {record['id']} appears more than once", [f"{kind}s", index, "id"], record["id"])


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


def _event(event: Any, where: list[Any]) -> Iterator[ValidationError]:
    for index, entry in enumerate(_list(event, "time")):
        if not isinstance(entry, dict):
            continue
        value = entry.get("value")
        if isinstance(value, str) and not is_time_value(value):
            yield _error("osa_time_value", f"{value!r} is not a date, an interval or an instant with offset", [*where, "time", index, "value"], value)
        if entry.get("role") == "observed" and "source" not in entry:
            yield _error("osa_observed_without_source", "An observed time names no source", [*where, "time", index], entry)
    proof = event.get("proof") if isinstance(event, dict) else None
    for index, point in enumerate(_list(proof, "points")):
        if isinstance(point, dict) and point.get("role") == "camera" and "source" not in point:
            yield _error("osa_camera_without_source", "A camera point names no source", [*where, "proof", "points", index], point)


def iter_errors(document: Any) -> Iterator[ValidationError]:
    """Yield every break of a rule outside the schemas."""
    events, sources = _list(document, "events"), _list(document, "sources")
    yield from _ids(events, "event", "osa_duplicate_event")
    yield from _ids(sources, "source", "osa_duplicate_source")
    known = {source.get("id") for source in sources if isinstance(source, dict)}
    cited = set()
    for index, event in enumerate(events):
        yield from _event(event, ["events", index])
        cited.update(cited_source.get("id") for cited_source in _list(event, "sources") if isinstance(cited_source, dict))
        for path, source_id in _references(event, ["events", index]):
            if source_id not in known:
                yield _error("osa_unknown_source", f"The source {source_id} is not in the document's sources", path, source_id)
    for index, source in enumerate(sources):
        if not isinstance(source, dict):
            continue
        if "links" not in source and "media" not in source:
            yield _error("osa_source_without_content", "A source has neither links nor media", ["sources", index], source)
        if source.get("id") not in cited:
            yield _error("osa_uncited_source", f"No event cites the source {source.get('id')}", ["sources", index], source)
