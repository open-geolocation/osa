# Changelog

## 0.1.0

### Added

- JSON Schemas for the document envelope, events, sources, requests and media references, with shared definitions for locations, time statements, origins and agent references. Sources are embedded citations whose ids are local to their record, and agent references can carry a platform `account`. `proof.text` is restricted Markdown that places proof images by digest. One location definition, with an optional precision radius and GeoJSON footprint, serves the event location, the capture position and the location guess, and `proof.points` holds landmarks and proposed places. Media kinds are `image`, `video`, `audio` and `document`. A media reference can carry `original_sha256`, the digest of the file before a platform re-encoded it, and two references name the same file when a digest of one equals a digest of the other. The document envelope and every record can carry a `license` for the record's data, never for its media.
- Two validation profiles: `core` checks the shape of every record and serves every exchange, drafts included. `publishable` adds the evidence floor, in `schemas/profiles/publishable.schema.json`.
- Twelve controlled vocabularies with a label and a definition for each term, and a JSON-LD context that maps OSA terms to IRIs.
- Methodology pages for the evidence floor, sources, the proof, time statements, location and precision, and provenance, including the rule that a receiving platform grants no credit from declared authors.
- Valid and invalid example documents, sorted by the profile they meet or break, including one converted from a Vidit event, one from an Azimut proof and one Vidit request.
- Field mappings to Vidit and Azimut, with the gaps of each tool.
- The `osa` Python package: `validate()` and `iter_errors()` with a `profile` argument, the checks JSON Schema cannot express, and Pydantic models generated from the schemas.
- The `@vidithq/osa` TypeScript package: types generated from the schemas.
