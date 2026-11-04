# Changelog

## 0.1.0

### Added

- JSON Schemas for the document envelope, events, sources, requests and media references, with shared definitions for locations, time statements, origins and agent references. Sources are embedded citations whose ids are local to their record, and agent references can carry a platform `account`.
- Eleven controlled vocabularies with a label and a definition for each term, and a JSON-LD context that maps OSA terms to IRIs.
- Methodology pages for the evidence floor, sources, time statements, location and precision, and provenance, including the rule that a receiving platform grants no credit from declared authors.
- Valid and invalid example documents, including one converted from a Vidit event, one from an Azimut proof and one Vidit request.
- Field mappings to Vidit and Azimut, with the gaps of each tool.
- The `osa` Python package: `validate()`, `iter_errors()` and Pydantic models generated from the schemas.
- The `@vidithq/osa` TypeScript package: types generated from the schemas.
