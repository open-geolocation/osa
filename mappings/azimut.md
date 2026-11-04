# Azimut mapping

This page maps each OSA field to Azimut's case graph: the proof spec the composer saves, the `place` the save files, and the media sidecars. Paths are relative to the root of the Azimut repository. [`from-azimut-proof.json`](../examples/valid/publishable/from-azimut-proof.json) and [`source-bookmark.json`](../examples/valid/publishable/source-bookmark.json) show the result.

## Document

| OSA | Azimut | Notes |
|---|---|---|
| `producer.tool` | none | Always `azimut`. |
| `producer.version` | the package version, `pyproject.toml:9` | Dynamic, read from the tag. |
| `items[]` | `proof`, `bookmark` and `media` entities | A proof becomes an `event`. A bookmark alone becomes a `source`. Azimut has no request. |

## Event, from a proof

| OSA | Azimut | Notes |
|---|---|---|
| `id` | none | Minted at export. Entity ids are `<prefix>_<10 hex>`, `src/azimut/workspace.py:157`, and go to `origin.local_id`. |
| `title` | `toSpec().title`, `frontend/src/lib/composer.js:1296` | Truncated to 255 characters. |
| `status` | none | `geolocated` when the proof is saved. The export checks the `publishable` profile and lists what the proof still misses. A proof always states the analyst's own answer, so it is never `detected`. |
| `location` | first entry of `spec.points`, `specPoints` at `frontend/src/lib/composer.js:631` | The first point is the conclusion. Its `coords` text is split into `lat` and `lng`. |
| `location.radius_m` | `place.radius_m`, `src/azimut/engine/entities.py:636` | Azimut floors it at 1 m and caps it at 5,000 km, `:171`. |
| `location.footprint` | `place.footprint`, `src/azimut/engine/entities.py:641` | The same GeoJSON `Polygon` or `MultiPolygon`, with the same cap of 4,096 positions, `:174`. Azimut holds a radius or a footprint, never both, `:1030`, and requires the footprint to contain the point, `:1042`. OSA requires neither, so a document can carry both where Azimut holds one. |
| `time[]` | `toSpec().when` and `whenZone`, `frontend/src/lib/composer.js:1316` and `:1319` | `when` maps to `value`, `whenZone` to `zone`. Role `observed`: `when` is when the material was taken, `src/azimut/engine/entities.py:549`. The grammars match, `src/azimut/engine/temporal.py:98` and `:103`. |
| `sources[]` | `toSpec().sources` and `material`, `frontend/src/lib/composer.js:1331` and `:1340` | One source per stated address, holding the material file that address brought in. See [Source](#source-from-a-bookmark-and-a-media-sidecar). |
| `sources[].capture_position` | the point with `pov: true`, `frontend/src/lib/composer.js:651` | The point where the camera stood, on the source that holds the filmed material. When the first point carries `pov`, it gives both `location` and `capture_position`. |
| `proof.text` | `toSpec().description`, `frontend/src/lib/composer.js:1320` | Plain text, which is valid Markdown. The export escapes a character that Markdown reads as formatting, such as a `*` or a `#` at the start of a line, with a backslash. |
| `proof.points[]` | every other entry of `spec.points` | A point with `proposed: true`, `frontend/src/lib/composer.js:640`, takes role `proposed`. Every other point takes role `landmark`. The point's `label` maps to `label`. A proof states at most 15 points, `:604`. |
| `proof.media[]` | the rendered proof PNG | Hash the PNG with `sha256_file`, `src/azimut/engine/media.py:208`. The text references no image, because the PNG is the whole proof. |
| `confidence` | a `claim` `confidence` on the proof's place, `src/azimut/engine/entities.py:236` | Same four terms. Only when one claim states the geolocation. |
| `authors[]` | none | A case is one analyst's workspace and names nobody. Azimut connects to no platform account, so it never fills `account`. |
| `origin` | the proof entity id | `local_id` is the `e_` id. |

## Source, from a bookmark and a media sidecar

| OSA | Azimut | Notes |
|---|---|---|
| `id` | none | Minted at export. |
| `title` | the entity label | |
| `level` | none | The analyst chooses it at export. A cited material file defaults to `direct`, a bookmark to `context`. |
| `kind` | none | `unknown` unless the analyst names it. A bookmark of a news page is `article`. |
| `links[].url` | the bookmark `url`, or `source.url` in the media sidecar, `src/azimut/engine/media.py:410` | Azimut accepts URLs up to 4000 characters, `src/azimut/api/ingest.py:449`. Longer than 2000 has no OSA form. |
| `links[].posted_at` | sidecar `source.upload_date`, `src/azimut/engine/media.py:1321` | A `YYYYMMDD` day, not an instant, so the export omits it. |
| `links[].archive` | bookmark `archive_url`, `src/azimut/engine/entities.py:609` | `provider` is read from the host, `other` when unknown. Azimut records no `archived_at`. |
| `captured_at` | the media's own dates in the temporal projection | Only when the file states one. |
| `media.sha256` | sidecar `sha256`, `src/azimut/engine/media.py:407` | The digest of the case file. Azimut stores a file as it receives it, so an export writes no `original_sha256`. An import reuses a case file whose digest equals the reference's `sha256` or `original_sha256`. |
| `media.kind` | sidecar `kind`, `media_kind` at `src/azimut/engine/media.py:216` | `image`, `video` and `audio` map one to one. `file` maps to `document` when the file is a PDF or a saved web page, and otherwise has no OSA form. |
| `media.filename` | sidecar `filename`, `src/azimut/engine/media.py:404` | |
| `reliability` | bookmark or account `reliability`, `src/azimut/engine/entities.py:612` and `:484` | Same A to E letters, `:205`. The bookmark's grade wins when both exist. |
| `account` | the `account` entity linked by `posted`, `src/azimut/engine/entities.py:469` | Its label is `handle`, with `platform` and `url`, `:477` and `:478`. |
| `is_graphic` | none | Azimut has no graphic flag. |
| `origin` | the bookmark or media entity id | |

## Gaps

- **No request.** Azimut has no record for an open call to geolocate, and no answers.
- **No conflicts or tags on a proof.** The export cannot fill `conflicts` or `tags`.
- **No source level or kind.** A cited file or page carries neither, so an analyst or a default supplies them at export.
- **No authors.** A case names no analyst, so `authors` stays empty.
- **No graphic flag.** Every exported source has `is_graphic` false.
- **Verbatim and method.** `place.verbatim` and `place.method`, `src/azimut/engine/entities.py:643` and `:645`, have no OSA field.
- **Composition.** The composer spec, with its panels, crop, pastes, shapes and layout, stays in Azimut and has no OSA form.
- **Other files.** A `file` that is neither a PDF nor a saved web page has no OSA form.
- **No licence.** A case states no licence, so an export omits `license`.
- **Review status.** Azimut marks tool proposals `suggested`, `docs/ONTOLOGY.md:1267`. OSA has no review status apart from `detected`.
- **No JSON export.** Azimut exports case bundles, `src/azimut/engine/bundles.py:1`, and no OSA document.
