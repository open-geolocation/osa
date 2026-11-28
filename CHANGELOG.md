# Changelog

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
