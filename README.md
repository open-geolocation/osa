# OSA

OSA holds the shared formats for open-source geolocation evidence. Vidit and Azimut read and write the same records through it: **events**, **sources** and **requests**.

```mermaid
flowchart LR
  classDef layer fill:#0f7b7a,stroke:#083f3e,stroke-width:3px,color:#ffffff
  classDef artifact fill:#e3f2f1,stroke:#0f7b7a,color:#0b5c5b
  classDef consumer fill:#eef1fb,stroke:#4a5fa5,color:#33417a

  subgraph legend [Legend]
    direction LR
    l1["`an OSA layer`"]:::layer
    l2["`what the layer ships`"]:::artifact
    l3["`a tool that consumes OSA`"]:::consumer
    l1 ~~~ l2 ~~~ l3
  end

  schemas["`**schemas/**
  JSON Schema 2020-12: document, event, source, request, media`"]:::layer
  vocab["`**vocab/**
  controlled vocabularies and the JSON-LD context`"]:::layer
  method["`**methodology/**
  evidence floor, levels, time, location, provenance`"]:::layer

  examples["`**examples/**
  valid and invalid documents`"]:::artifact
  python["`**python/** osa
  validate() and generated Pydantic models`"]:::artifact
  ts["`**typescript/** @vidithq/osa
  generated types`"]:::artifact

  vidit["`**Vidit**
  web archive of geolocated events`"]:::consumer
  azimut["`**Azimut**
  local OSINT workspace`"]:::consumer

  vocab -->|enum values| schemas
  method -->|rules the schemas enforce| schemas
  schemas --> examples
  schemas --> python
  schemas --> ts
  python --> vidit
  python --> azimut
  ts --> vidit
  ts --> azimut
```

## Layers

- **Schemas** in [`schemas/`](schemas) are the single source of truth for the format. [`document.schema.json`](schemas/document.schema.json) is the envelope: `osa_version`, `producer`, `created_at` and `items`, a list of typed records. Each record type has its own schema, and shared shapes live in [`schemas/defs/`](schemas/defs).
- **Vocabularies** in [`vocab/`](vocab) give every controlled value an `id`, a `label` and a `definition`, one file per vocabulary. Each schema enum mirrors one vocabulary, and a test keeps them equal. [`context.jsonld`](vocab/context.jsonld) maps OSA terms to linked-data IRIs.
- **Methodology** in [`methodology/`](methodology) states the rules a record follows and why: the [evidence floor](methodology/evidence-floor.md), [source levels and kinds](methodology/sources.md), [time statements](methodology/time-statements.md), [location and precision](methodology/location.md) and [provenance](methodology/provenance.md).

[`mappings/`](mappings) maps each OSA field to [Vidit](mappings/vidit.md) and [Azimut](mappings/azimut.md), and lists what each tool lacks.

## Validate a document

The Python package validates a document against the bundled schemas:

```python
import json

import osa

with open("examples/valid/from-vidit-event.json") as file:
    osa.validate(json.load(file))  # raises osa.ValidationError
```

`osa.iter_errors(document)` yields every error instead of the first. `osa.models` holds Pydantic models generated from the schemas. The models check the shape of each record. `osa.validate` also checks the conditional rules, such as the evidence floor, so run it before you trust a document.

Any JSON Schema 2020-12 validator gives the same result when you register every file under `schemas/` by its `$id`.

## Develop

You need `uv` and Node.js 22 or later.

| Command | What it does |
|---|---|
| `make gen` | Regenerates `python/src/osa/models.py` and `typescript/src/osa.d.ts` from the schemas. |
| `make test` | Runs every example against the schemas, checks the vocabularies, and type-checks the TypeScript output. |
| `make check` | Runs `make gen`, fails if the generated files differ from the committed ones, and runs `make test`. CI runs this target. |

Each file in `examples/invalid/` breaks exactly one rule, and its filename names that rule. When you add a rule to a schema, add a valid example that meets it and an invalid one that breaks it.

## Versioning

OSA follows semantic versioning. A document states the release it follows in `osa_version`.

- The major version is part of every `$id`: `https://osa.vidit.app/schemas/v0/...`. A breaking change in a 1.0 or later release moves every `$id` to the next major path.
- While the major version is 0, a minor release can break compatibility. A document schema accepts only its own minor version, so `0.1.x` documents validate against the `0.1` schemas.
- A patch release fixes descriptions, examples or tooling and changes no rule.

The `osa.vidit.app` host in every `$id` is a placeholder identifier. It does not serve the schemas, and validators resolve them from this repository.

Release history is in [`CHANGELOG.md`](CHANGELOG.md).

## Licence

OSA is licensed under the [Apache License 2.0](LICENSE).
