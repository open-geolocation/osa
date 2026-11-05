# Changelog

## 0.1.0

### Added

- JSON Schemas for the document envelope, events, sources, requests and media references, with shared definitions for locations, time statements, origins and agent references. Sources are embedded citations whose ids are local to their record, and agent references can carry a platform `account`. `proof.text` is restricted Markdown that places proof images by digest. One location definition, with an optional precision radius and GeoJSON footprint, serves the event location, the capture position and the location guess, and `proof.points` holds landmarks and proposed places. Media kinds are `image`, `video`, `audio` and `document`. A media reference can carry `original_sha256`, the digest of the file before a platform re-encoded it, and two references name the same file when a digest of one equals a digest of the other. The document envelope and every record can carry a `license` for the record's data, never for its media.
- Twelve enums for the controlled fields, in `schemas/defs/vocab.schema.json`.
- Valid and invalid example documents. Each invalid example breaks exactly one rule.
- The `osa` Python package: `validate()` and `iter_errors()`, the shape checks JSON Schema cannot express, and Pydantic models generated from the schemas.
- The `@vidithq/osa` TypeScript package: types generated from the schemas.
