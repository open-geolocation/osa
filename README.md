# OSA

OSA, the Open Standard for Analysts, is an open JSON format for exchanging cases, geolocations, and sources between OSINT tools and platforms: a case, geolocation, or source produced in one tool can be taken up in another without retyping it.

An OSA document is a `.osa.json` file, or the body of an API request with media type `application/vnd.osa+json`. It can exchange cases, events, or sources, with or without parents. Top-level `events[]` and `sources[]` arrays are always present and may be empty, and an optional top-level `cases[]` array holds investigation dossiers that group `events[]` and collected `sources[]` by id, using explicit `{ "id": "..." }` reference objects that accept tool-prefixed extensions. One event or source can belong to multiple cases. Every document holds at least one case, event, or source. An event is a signed conclusion: where and when something happened, with what confidence, on which sources, and who states it. A source is published content, described only by facts that can be checked without redoing the analysis.

An OSA package is a `.osa.zip` file that holds the document as `document.osa.json` and the files it names, each at `files/<sha256>` followed by the usual extension of its media type, such as `files/90d8…abc3.mp4`, so that it opens outside OSA tools. A reader identifies a file by the 64 hexadecimal characters before the first dot, ignores the extension, and accepts a file without one. A package can leave a file out, and its digest stays in the document.

The format starts from the data models of two geolocation tools, Azimut and Vidit, and from the terms that ACLED, UCDP, Forensic Architecture, Bellingcat, Airwars, CIR and the Berkeley Protocol use.

```mermaid
flowchart LR
  classDef required fill:#0f7b7a,stroke:#083f3e,color:#ffffff
  classDef optional fill:#eef1fb,stroke:#4a5fa5,color:#33417a,stroke-dasharray:4 3

  subgraph legend [Legend]
    direction LR
    l1["`required object
    required field, *optional field*`"]:::required
    l2["`optional object`"]:::optional
    l1 ~~~ l2
  end

  document["`**document**
  $schema, producer, created_at
  *license, extensions*`"]:::required
  case_obj["`**cases[]**
  id, title
  *description, authors, created_at, updated_at*
  *topics, tags, license, origin*`"]:::optional
  case_events["`**events[]** of the case
  id`"]:::optional
  case_sources["`**sources[]** of the case
  id`"]:::optional
  event["`**events[]**
  id, title, authors
  *updated_at, topics, tags, license, origin*`"]:::required
  location["`**location**
  lat, lng
  *confidence, radius_m, footprint*`"]:::required
  cited["`**sources[]** of the event
  id, *role, clips[]*`"]:::required
  time["`**time[]**
  value, *role, source, confidence*`"]:::optional
  proof["`**proof**
  *text, media[]*`"]:::optional
  point["`**points[]**
  lat, lng, role, *label, source*`"]:::optional
  source["`**sources[]**
  id, *graphic, capture_device*
  *publisher, title, tags*`"]:::required
  links["`**links[]**
  url, *posted_at, archive*`"]:::optional
  media["`**media**
  sha256, mime, *original_sha256*`"]:::optional

  document -->|cases| case_obj
  document -->|events| event
  document -->|sources| source
  case_obj --> case_events
  case_obj --> case_sources
  case_events -.->|by id| event
  case_sources -.->|by id| source
  event --> location
  event --> cited
  event --> time
  event --> proof
  proof --> point
  cited -.->|by id| source
  time -.->|"by id, required for observed"| source
  point -.->|"by id, required for camera"| source
  source --> links
  source --> media
```

Solid arrows hold an object. Dotted arrows name an event or source of the document by its id. A required field of an optional object is required when the object is present. `events[]` and `sources[]` can be empty as long as the document holds at least one case, event, or source. A source can be cited by an event, listed in a case, or exchanged standalone without a parent. A source has `links[]`, `media`, or both.

## Fields

[`docs/format.md`](docs/format.md) defines every field of the document, the case, the event and the source, the package, and the extension rules. Its appendices list what OSA leaves out and what it defers.

An optional field without a value is left out. A field set to `null` is invalid.

The JSON Schemas (draft 2020-12) are in [`schemas/`](schemas), with [`document.schema.json`](schemas/document.schema.json) as the root.

## Extensions

A reader ignores a field it does not know. A field outside OSA carries the lowercase name of the tool that defines it as a prefix, such as `azimut:moments` or `azimut:folder`, and the document's `extensions[]` lists the URLs of the schemas of those it uses. A tool that writes a newer copy of a case or event keeps the extension fields it does not read.

The schemas accept a prefixed field on every object, including reference entries in `cases[].events[]` and `cases[].sources[]`, and refuse any other field they do not define. [`examples/extension.osa.json`](examples/extension.osa.json) and [`examples/case.osa.json`](examples/case.osa.json) show examples.

## Versioning

OSA follows semantic versioning, and the version is part of every schema URL: `https://open-geolocation.org/osa/schemas/0.5.0/document.schema.json`. A document states its version in `$schema`.

- While the major version is 0, a minor release can break compatibility.
- A patch release fixes descriptions, examples or tooling and changes no rule. The 0.5 document schema accepts the `$schema` URL of any 0.5 patch release.
- An extension field needs no new OSA version.

The `open-geolocation.org` domain does not serve the schemas yet. Validators resolve them from this repository by their `$id`.

Release history is in [`CHANGELOG.md`](CHANGELOG.md).

## Validate a document in Python

The `open-geolocation-osa` distribution provides the `osa` package. It validates a document against the bundled schemas and checks the rules that a schema cannot express:

```python
import json

import osa

with open("examples/proposal.osa.json") as file:
    document = json.load(file)

osa.validate(document)
```

`osa.validate` raises `osa.ValidationError` for the most relevant error, and `osa.iter_errors(document)` yields every error. The `validator` attribute of an error holds a JSON Schema keyword, such as `additionalProperties` or `minItems`, or one of these codes. The schemas enforce the `observed`, `camera` and links-or-media rules, and `osa.validate` reports them with their codes:

| Code | Rule |
|---|---|
| `osa_empty_document` | A document holds at least one case, event, or source. |
| `osa_unknown_event` | Every `id` in a case's `events[]` names an event in the document's `events[]`. |
| `osa_unknown_source` | Every `id` in a case's `sources[]`, an event's `sources[]`, a `time[]` entry's `source` and a `proof.points[]` entry's `source` names a source in the document's `sources[]`. |
| `osa_duplicate_case` | Every case id is unique in the document. |
| `osa_duplicate_event` | Every event id is unique in the document. |
| `osa_duplicate_source` | A source appears once in the document's `sources[]`. |
| `osa_observed_without_source` | A `time[]` entry with role `observed` has a `source`. |
| `osa_camera_without_source` | A `proof.points[]` entry with role `camera` has a `source`. |
| `osa_source_without_content` | A source has `links`, `media`, or both. |
| `osa_time_value` | A `time[].value` follows the date grammar in [`docs/format.md`](docs/format.md#event). |
| `osa_clip_range` | Every `clips[]` entry on a cited source has `end_s > start_s`, and entries are ordered and non-overlapping (`start_s >= previous end_s`). |

To read a package, call `osa.read_package(path)`. It validates `document.osa.json`, checks that the document names every file under `files/`, that each file matches its digest and that no digest appears twice, and returns the document. Its errors carry the codes `osa_package_document`, `osa_package_unnamed`, `osa_package_digest` and `osa_package_duplicate`.

A record whose origin tool publishes no UUID, such as a numbered row of an incident database, gets a [computed id](docs/format.md#computed-ids), so that every tool gives it the same id. `osa.derive_id(origin, kind, native_id)` returns it. `origin` is the record's `origin.tool`, the lowercase name of the tool that publishes the native id, `kind` is `case`, `event` or `source`, and `native_id` is the identifier exactly as that tool publishes it. A native id that already has the form of an OSA `id` comes back in lowercase. An `origin` outside the tool grammar, another `kind` or an empty `native_id` raises `ValueError`. `osa.OSA_IDS` holds the namespace.

```python
osa.derive_id("example", "event", "1234")  # "14bb0d97-9cd2-5d38-9cd5-eeeaa59e1d21"
```

`osa.models` holds Pydantic models generated from the schemas. The models check the shape of each object, accept any extra field and skip the rules above, so run `osa.validate` before you trust a document.

## Validate a document in TypeScript

The `@open-geolocation/osa` package exports types generated from the schemas, with `Document` as the root type:

```ts
import type { Document } from "@open-geolocation/osa";
```

The types carry no runtime check. To validate a document, use a JSON Schema 2020-12 validator such as Ajv. Register every file under `schemas/` by its `$id`, then validate against the document schema:

```ts
import Ajv2020 from "ajv/dist/2020.js";
import addFormats from "ajv-formats";

const ajv = new Ajv2020();
addFormats(ajv);
for (const schema of schemas) ajv.addSchema(schema);
const validate = ajv.getSchema("https://open-geolocation.org/osa/schemas/0.5.0/document.schema.json");
```

A schema validator also enforces the `observed`, `camera`, and links-or-media rules. The non-empty document, cross-reference, uniqueness, date-grammar, and clip-range checks (`osa_empty_document`, `osa_unknown_event`, `osa_unknown_source`, `osa_duplicate_case`, `osa_duplicate_source`, `osa_duplicate_event`, `osa_time_value`, and `osa_clip_range`) need `osa.validate` or code of your own.

The package holds no function to compute an id. To give a record whose origin tool publishes no UUID its id, follow [Computed ids](docs/format.md#computed-ids) and check your code against its vectors.

## Examples

[`examples/`](examples) holds documents that pass validation: the canonical geolocation example, an event with three sources, a document with only the required fields, an event translated from a volunteer map that publishes no change date ([`event-without-updated-at.osa.json`](examples/event-without-updated-at.osa.json)), a document with extension fields, a standalone source exchanged without a parent ([`standalone-source.osa.json`](examples/standalone-source.osa.json)), investigation cases with per-link extensions and a shared event ([`case.osa.json`](examples/case.osa.json)), a work-in-progress case with no events and a collected source ([`case-in-progress.osa.json`](examples/case-in-progress.osa.json)), and [`all-fields.osa.json`](examples/all-fields.osa.json), which gives every field of the format a value at least once. [`tests/conformance/`](tests/conformance) holds documents that each break exactly one rule, and the filename names that rule. A validator in another language runs them to check that it refuses the same documents. When you add a rule, add a conformance document that breaks it.

## Regenerate the bindings

You need `uv` and Node.js 22 or later.

| Command | What it does |
|---|---|
| `make gen` | Regenerates `python/src/osa/models.py` and `typescript/src/osa.d.ts` from the schemas. |
| `make test` | Runs every example against the validator and the models, and type-checks the TypeScript output. |
| `make check` | Runs `make gen`, fails if the generated files differ from the committed ones, and runs `make test`. CI runs this target. |

Run `make gen` after every schema change and commit the generated files with it.

## Licence

OSA is licensed under the [Apache License 2.0](LICENSE).
