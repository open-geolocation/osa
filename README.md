# OSA

OSA defines the data formats that tools use to exchange open-source geolocation evidence. A tool writes its records into an OSA document, and another tool reads them back. OSA holds JSON Schemas, bindings generated from them, example documents and a validator.

```mermaid
flowchart LR
  classDef envelope fill:#0f7b7a,stroke:#083f3e,stroke-width:3px,color:#ffffff
  classDef item fill:#e3f2f1,stroke:#0f7b7a,color:#0b5c5b
  classDef reference fill:#eef1fb,stroke:#4a5fa5,color:#33417a

  subgraph legend [Legend]
    direction LR
    l1["`the document`"]:::envelope
    l2["`an item type`"]:::item
    l3["`a reference inside an item`"]:::reference
    l1 ~~~ l2 ~~~ l3
  end

  document["`**document**
  osa_version, producer, created_at, items`"]:::envelope
  event["`**event**
  a geolocated act`"]:::item
  source["`**source**
  a citation of one artefact`"]:::item
  request["`**request**
  a call to geolocate footage`"]:::item
  media["`**media**
  a file named by its SHA-256`"]:::reference

  document -->|items| event
  document -->|items| source
  document -->|items| request
  event -->|sources| source
  request -->|sources| source
  request -->|answers| event
  event -->|proof.media| media
  source -->|media| media
```

## Documents and items

A document is a JSON object that [`schemas/document.schema.json`](schemas/document.schema.json) defines. It holds `osa_version`, the `producer` that wrote it, `created_at`, an optional `license`, and `items`, a list of one or more records. The `type` field of each item selects its schema:

| Item type | Schema | What it holds |
|---|---|---|
| `event` | [`event.schema.json`](schemas/event.schema.json) | One geolocated act: its location, its time statements, the sources it rests on and the proof that ties them to the place. |
| `source` | [`source.schema.json`](schemas/source.schema.json) | A citation of one artefact: its level and kind, the links it was posted at, its capture position and at most one file. |
| `request` | [`request.schema.json`](schemas/request.schema.json) | A call to geolocate footage, with its sources and the events proposed as answers. |

A **media** reference, defined in [`media.schema.json`](schemas/media.schema.json), names one file by its SHA-256 digest. Sources and proofs carry media references. A document never carries the file itself.

Shared shapes live in [`schemas/defs/`](schemas/defs): locations, time statements, origins, agent references and common values. [`defs/vocab.schema.json`](schemas/defs/vocab.schema.json) holds the allowed values of every controlled field, one enum per field.

## Required and optional fields

The schemas close every record, so a field that OSA does not define fails validation.

- Required fields are the `required` lists in the schemas. Every tool reads and writes them.
- Optional fields, such as `conflicts`, `tags`, `confidence`, `radius_m`, `footprint`, `license`, `account` and `original_sha256`, carry data that some tools hold. A tool that does not use an optional field ignores it.
- A new field enters OSA through an issue in this repository. Until OSA defines it, the field stays inside the tool and out of OSA documents.

## Validate a document in Python

The `osa` package validates a document against the bundled schemas:

```python
import json

import osa

with open("examples/valid/core/geolocated-event.json") as file:
    document = json.load(file)

osa.validate(document)
```

`osa.validate` raises `osa.ValidationError` for the most relevant error. `osa.iter_errors(document)` yields every error.

Besides the schemas, `osa.validate` checks two rules that JSON Schema cannot express:

- Every image that `proof.text` places by `osa:media/<sha256>` is in `proof.media`.
- Every footprint ring ends on its first position, and a footprint holds at most 4,096 positions.

`osa.models` holds Pydantic models generated from the schemas. The models check the shape of each record but not the conditional rules, so run `osa.validate` before you trust a document.

## Validate a document in TypeScript

The `@vidithq/osa` package exports types generated from the schemas, with `Document` as the root type:

```ts
import type { Document } from "@vidithq/osa";
```

The types carry no runtime check. To validate a document, use a JSON Schema 2020-12 validator: register every file under `schemas/` by its `$id`, then validate against `https://osa.vidit.app/schemas/v0/document.schema.json`. A schema validator does not check the two rules that only `osa.validate` checks.

## Regenerate the bindings

You need `uv` and Node.js 22 or later.

| Command | What it does |
|---|---|
| `make gen` | Regenerates `python/src/osa/models.py` and `typescript/src/osa.d.ts` from the schemas. |
| `make test` | Runs every example against the validator and the models, and type-checks the TypeScript output. |
| `make check` | Runs `make gen`, fails if the generated files differ from the committed ones, and runs `make test`. CI runs this target. |

Run `make gen` after every schema change and commit the generated files with it.

## Examples

[`examples/valid/core/`](examples/valid/core) holds documents that pass validation. [`examples/invalid/core/`](examples/invalid/core) holds documents that each break exactly one rule, and the filename names that rule. When you add a rule, add a valid example that meets it and an invalid one that breaks it.

## Versioning

OSA follows semantic versioning. A document states the release it follows in `osa_version`.

- The major version is part of every `$id`: `https://osa.vidit.app/schemas/v0/...`. A breaking change in a 1.0 or later release moves every `$id` to the next major path.
- While the major version is 0, a minor release can break compatibility. A document schema accepts only its own minor version, so `0.1.x` documents validate against the `0.1` schemas.
- A patch release fixes descriptions, examples or tooling and changes no rule.

The `osa.vidit.app` host in every `$id` is an identifier. It does not serve the schemas, and validators resolve them from this repository.

Release history is in [`CHANGELOG.md`](CHANGELOG.md).

## Licence

OSA is licensed under the [Apache License 2.0](LICENSE).
