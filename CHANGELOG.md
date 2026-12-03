# Changelog

## 0.6.0 (Unreleased)

### Added

- Optional `version` on a source (`schemas/source.schema.json`): an integer of 1 or more, the number of this state of the source. The `id` stays the same across versions.
- Optional `version` on an event's source citation (`$defs/cited_source` in `schemas/event.schema.json`): the version of the source that the event cites. Without it, the citation names the entry that has no `version`, or the only entry with this `id`.
- Shared `version` definition (`schemas/common.schema.json#/$defs/version`).
- Validator rule `osa_unknown_source_version` in `osa.validate` and `osa.iter_errors`, for a citation that names no entry of the document's `sources[]`, or that names no version when every entry of its source has one.
- Validator rule `osa_source_without_version`, for an entry without a `version` when its `id` appears with several versions.
- Example `examples/source-versions.osa.json`, one source in two versions cited by two events, and conformance documents `event-cites-unknown-source-version`, `event-cites-versioned-source-without-version`, `source-version-listed-twice`, `source-version-zero` and `source-versions-one-without-version`.

### Changed

- `document.sources[]` holds one entry per source `id` and `version`, in place of one entry per `id`. `osa_duplicate_source` now reports two entries with the same `id` and the same `version`, and a source without a `version` keeps its single entry.
- A case lists a source by `id` without a version, and refers to the entry of this `id` that has the highest `version`.
- Bumped schema URLs, Python distribution (`open-geolocation-osa`), and TypeScript package (`@open-geolocation/osa`) to `0.6.0`. The document schema accepts any `0.6.<patch>` `$schema` URL.
- Updated examples, conformance documents, documentation, and generated Python and TypeScript bindings for `0.6.0`.

## 0.5.0 (2026-11-29)

### Changed

- Bumped schema URLs, Python distribution (`open-geolocation-osa`), and TypeScript package (`@open-geolocation/osa`) to `0.5.0`. The document schema accepts any `0.5.<patch>` `$schema` URL.
- Simplified `updated_at` and `confidence: "refuted"` descriptions to describe data semantics rather than sync conflict resolution or reader display behavior.
- Updated examples, conformance documents, documentation, and generated Python and TypeScript bindings for `0.5.0`.

### Removed

- Removed `$defs/withdrawn` from `schemas/common.schema.json` and the `withdrawn` property from `schemas/event.schema.json` and `schemas/case.schema.json` so OSA stays a pure data exchange format rather than a sync or deletion protocol.
- Removed `examples/withdrawn-event.osa.json` and the `withdrawn` fields from `examples/all-fields.osa.json`.

## 0.4.0 (2026-11-29)

### Added

- Validator rule `osa_empty_document` in `osa.validate` and `osa.iter_errors`, rejecting documents that have no cases, no events, and no sources.
- Standalone source example (`examples/standalone-source.osa.json`) exchanging a source without a parent case or event.
- Conformance document `empty-document.osa.json` for `osa_empty_document`.

### Changed

- Allowed OSA documents to exchange cases, events, or sources with or without parents. `events[]` and `sources[]` may be empty as long as at least one of `cases`, `events`, or `sources` is non-empty.
- Bumped schema URLs, Python distribution (`open-geolocation-osa`), and TypeScript package (`@open-geolocation/osa`) to `0.4.0`. The document schema accepts any `0.4.<patch>` `$schema` URL.
- Updated examples, conformance documents, documentation, and generated Python and TypeScript bindings for `0.4.0`.

### Removed

- Removed the `if`/`then` conditional in `schemas/document.schema.json` that required non-empty `events[]` and `sources[]` when `cases` was absent.
- Removed the `osa_uncited_source` validator rule and its conformance documents (`source-not-cited`, `case-uncited-source`) so standalone and unreferenced sources are valid in `document.sources[]`.

## 0.3.0 (2026-11-28)

### Added

- Shared `ref` definition (`schemas/common.schema.json#/$defs/ref`) for `{ "id": "<uuid>" }` reference objects with tool-prefixed extension support.
- Optional `events[]` and `sources[]` arrays on `Case` (`schemas/case.schema.json`) linking events and collected sources by id, symmetric with `event.sources[]`.
- Validator rules `osa_duplicate_case` and `osa_unknown_event` in `osa.validate` and `osa.iter_errors`.
- Conformance documents for multi-case validation rules (`case-id-twice`, `case-cites-unknown-event`, `case-cites-unknown-source`, `case-uncited-source`, `cases-empty`).

### Changed

- Replaced optional top-level `case` with optional top-level `cases[]` (`minItems: 1`) in `schemas/document.schema.json`, allowing multiple cases in a document and shared events or sources across cases.
- Extended `osa_unknown_source` to validate `cases[].sources[].id` alongside event references.
- Tightened `osa_uncited_source` so every source in `document.sources[]` must be cited by at least one event or listed in at least one case's `sources[]`.
- Bumped schema URLs, Python distribution (`open-geolocation-osa`), and TypeScript package (`@open-geolocation/osa`) to `0.3.0`. The document schema accepts any `0.3.<patch>` `$schema` URL.
- Updated examples, conformance documents, documentation, and generated Python and TypeScript bindings for `0.3.0`.

## 0.2.0 (2026-11-28)

### Added

- Optional top-level `case` object (`schemas/case.schema.json`) representing an investigation dossier that groups `events[]` and `sources[]`, with required `id`, `title`, and `updated_at`, optional `description`, `authors[]`, `created_at`, `topics[]`, `tags[]`, `license`, `origin`, and `withdrawn`, and prefixed extension support.
- Examples for investigation cases (`examples/case.osa.json`, `examples/case-in-progress.osa.json`) and complete `case` coverage in `examples/all-fields.osa.json`.
- Conformance documents covering empty standalone documents and `case` validation rules (`standalone-empty-events-and-sources`, `case-missing-title`, `case-field-set-to-null`, `case-invalid-id`, `case-unknown-key-without-prefix`, `case-empty-authors`).

### Changed

- Bumped schema URLs, Python distribution (`open-geolocation-osa`), and TypeScript package (`@open-geolocation/osa`) to `0.2.0`. The document schema accepts any `0.2.<patch>` `$schema` URL.
- Moved shared `author`, `withdrawn`, and `topics` definitions into `schemas/common.schema.json` for reuse across `case` and `event`.
- When `case` is present, `events[]` and `sources[]` may be empty and `osa_uncited_source` is not triggered for collected sources not yet cited by an event. When `case` is absent, standalone documents keep the existing requirements (at least one event, at least one source, and every source cited by an event).

## 0.1.0 (2026-11-28)

### Added

- JSON Schemas for the OSA document, its events and its sources. A document holds `events[]` and the `sources[]` they cite by id. An event carries its location, dated statements, cited sources, authors, `updated_at`, an optional proof with images and points, and an optional `withdrawn`. A source carries links, a file reference by SHA-256, or both.
- An optional field without a value is left out, and a field set to `null` is invalid.
- Extension fields named with a tool prefix, such as `azimut:moments`, on every object, and the document's `extensions[]`.
- The `.osa.zip` package: `document.osa.json` and the files it names at `files/<sha256>` followed by the usual extension of their media type. A reader identifies a file by its digest and ignores the extension.
- Example documents, one of which uses every field of the format, and conformance documents that each break exactly one rule.
- The `open-geolocation-osa` Python distribution: `osa.validate()`, `osa.iter_errors()` and `osa.read_package()` (with the package codes `osa_package_document`, `osa_package_unnamed`, `osa_package_digest` and `osa_package_duplicate`), the rules JSON Schema cannot express with stable error codes, and Pydantic models generated from the schemas.
- The `@open-geolocation/osa` TypeScript package: types generated from the schemas.
- An optional `credit` and `license` on a media reference, proof images included. The `license` is the licence of the file itself, and a rights statement URL says that someone checked.
- A time `value` takes a `%` suffix (approximate and uncertain) on a date only. An instant takes no suffix, and an interval joins two dates or two instants. The `osa_time_value` code covers both rules.
- An `id` accepts any UUID (RFC 9562), and `links[].posted_at` accepts a date when only the day is known.
- A source cited with the `indirect` role shows the direct consequences of the act, and an article without footage is `context`.
- A footprint contains the point, and a reader that draws one shape draws the footprint when `radius_m` is also given.
- Deferred after 0.1: `published[]`, `same_as[]`, the copy at `origin.url` as the reference for authorship, and `next` for feeds.
