# Changelog

## 0.1.0 (unreleased)

### Added

- JSON Schemas for the OSA document, its events and its sources. A document holds `events[]` and the `sources[]` they cite by id. An event carries its location, dated statements, cited sources, authors, `updated_at`, an optional proof with images and points, and an optional `withdrawn`. A source carries links, a file reference by SHA-256, or both.
- Extension fields named with a tool prefix, such as `azimut:moments`, on every object, and the document's `extensions[]`.
- The `.osa.zip` package: `document.osa.json` and the files it names at `files/<sha256>`.
- Valid and invalid example documents. Each invalid example breaks exactly one rule.
- The `open-geolocation-osa` Python distribution: `osa.validate()`, `osa.iter_errors()` and `osa.read_package()`, the rules JSON Schema cannot express with stable error codes, and Pydantic models generated from the schemas.
- The `@open-geolocation/osa` TypeScript package: types generated from the schemas.
