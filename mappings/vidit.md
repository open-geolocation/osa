# Vidit mapping

This page maps each OSA field to Vidit's read schemas and models. Paths are relative to the root of the `vidithq/vidit` repository. [`from-vidit-event.json`](../examples/valid/publishable/from-vidit-event.json) and [`vidit-request.json`](../examples/valid/publishable/vidit-request.json) show the result.

## Document

| OSA | Vidit | Notes |
|---|---|---|
| `producer.tool` | none | Always `vidit`. |
| `producer.version` | `backend/pyproject.toml:3` | The backend version. |
| `items[]` | `EventRead` rows, `backend/app/schemas/event.py:195` | A `requested` row becomes a `request` item. Every other row becomes an `event` item. |

## Event

| OSA | Vidit | Notes |
|---|---|---|
| `id` | `EventRead.id`, `backend/app/schemas/event.py:196` | Vidit ids are UUID v4 already, so OSA keeps them. |
| `title` | `EventRead.title`, `backend/app/schemas/event.py:197` | 1 to 255 characters, `TITLE_MAX_LENGTH` at `backend/app/models/event.py:73`. |
| `status` | `EventRead.status`, `backend/app/schemas/event.py:218` | `detected`, `geolocated` and `closed` map one to one. `requested` leaves the event type. |
| `location` | `EventRead.coords`, `backend/app/schemas/event.py:201` | `{lat, lng}` maps one to one. Vidit stores no radius and no footprint. |
| `time[]` | `occurred_date` and `occurred_time`, `backend/app/schemas/event.py:206` and `:208` | One statement with role `occurred`. A date alone gives `YYYY-MM-DD`. A date and a UTC time give `YYYY-MM-DDTHH:MM:00Z`. A time without a date has no OSA form. |
| `sources[]` | `EventRead.sources`, `backend/app/schemas/event.py:203` | See [Source](#source). |
| `proof.text` | `EventRead.proof`, `backend/app/schemas/event.py:205` | Vidit stores sanitized HTML. The export converts it to Markdown tag by tag, see [Proof text](#proof-text). Both cap the body at 200,000 characters, `_MAX_LENGTH` at `backend/app/services/sanitize.py:54`. |
| `proof.media[]` | `media` rows with role `proof`, `backend/app/models/media.py:17` | The `img` sources of the proof body, each with its `sha256` and, for a re-encoded image, its `original_sha256`. |
| `conflicts[]` | `ConflictRead.wikidata_id`, `backend/app/schemas/conflict.py:19` | A conflict without a Wikidata id, such as `Other`, has no OSA form. Vidit refuses to publish an event without a conflict, `conflict_required` at `backend/app/services/events/errors.py:40`. OSA leaves this rule to Vidit. |
| `tags[]` | `TagRead.name`, `backend/app/schemas/tag.py:20` | Names, not ids. At most 100 characters, `backend/app/models/tag.py:27`. |
| `authors[]` role `owner` | `EventRead.owner`, `backend/app/schemas/event.py:232` | `name` is `AuthorRef.username`, `backend/app/schemas/user.py:142`. |
| `authors[]` role `geolocator` | `EventRead.geolocators`, `backend/app/schemas/event.py:236` | Every active geolocator except the owner. |
| `authors[].account` | `AuthorRef.id` and `AuthorRef.username`, `backend/app/schemas/user.py:141` and `:142` | `instance` is the instance's base URL, `id` the user's UUID as a string. |
| `confidence` | none | Vidit has no confidence field. |
| `close_reason` | `EventRead.close_reason`, `backend/app/schemas/event.py:223` | At most 2000 characters, `backend/app/schemas/event.py:84`. |
| `before_closed_status` | `EventRead.before_closed_status`, `backend/app/schemas/event.py:225` | `requested` leaves the event type: a withdrawn request is a `request` with status `withdrawn`. |
| `version` | `EventRead.version_no`, `backend/app/schemas/event.py:221` | Same counting. |
| `origin` | `id` and the event page URL | `local_id` repeats the id. |

## Proof text

Vidit's sanitizer allows the tags at `backend/app/services/sanitize.py:27` to `:45`, plus `img` in a proof, and only the attributes at `:47`. Each tag has one Markdown form:

| Vidit HTML | OSA Markdown | Notes |
|---|---|---|
| `<p>` | A paragraph, separated by a blank line. | |
| `<h2>`, `<h3>` | `## `, `### ` | An import maps `#` to `<h2>`, and `####` or deeper to `<h3>`. |
| `<strong>` | `**text**` | |
| `<em>` | `*text*` | |
| `<s>` | `~~text~~` | GFM strikethrough. |
| `<code>` | `` `text` `` | |
| `<pre>` | A fenced code block. | |
| `<a href>` | `[text](href)` | Vidit keeps only an `http` or `https` URL with a host, `safe_link_href` at `:129`. |
| `<ul>`, `<li>` | `- item` | |
| `<ol>`, `<li>` | `1. item` | |
| `<blockquote>` | `> ` | |
| `<hr>` | `***` on its own line. | |
| `<br>` | A backslash at the end of the line. | A CommonMark hard line break. |
| `<img src alt>` | `![alt](osa:media/<sha256>)` | The export reads the `sha256` of the proof media row the `src` points at. An import writes `src="placeholder://<filename>"` and sends the file in the same request, `PROOF_PLACEHOLDER_PREFIX` at `:24`. An image whose target is not `osa:media` has no Vidit form, and the import drops it. |

Raw HTML has no Vidit form beyond this table, because the OSA dialect carries none.

## Source

| OSA | Vidit | Notes |
|---|---|---|
| `id` | `SourceRead.id`, `backend/app/schemas/source.py:143` | A Vidit source belongs to one event, `ck_sources_one_owner` at `backend/app/models/source.py:164`, so its id is already local to that event. |
| `title` | `SourceRead.title`, `backend/app/schemas/source.py:144` | Vidit writes `""` for no title. The export omits the field instead. |
| `level` | `SourceRead.level`, `backend/app/schemas/source.py:145` | Same three terms, `backend/app/models/source.py:28`. |
| `kind` | `SourceRead.kind`, `backend/app/schemas/source.py:146` | Same twelve terms, `backend/app/models/source.py:39`. |
| `links[]` | `SourceRead.links`, `backend/app/schemas/source.py:151` | 0 to 10, `backend/app/models/source.py:67`. URLs up to 2000 characters, `:69`. |
| `links[].posted_at` | `SourceLinkRead.posted_at`, `backend/app/schemas/source.py:123` | UTC instant. |
| `links[].archive` | `SourceLinkRead.archived`, `backend/app/schemas/source.py:125` | `provider` uses the three Vidit terms, `backend/app/models/source.py:61`. |
| `captured_at` | `SourceRead.captured_at`, `backend/app/schemas/source.py:147` | A UTC instant becomes a timestamp statement with role `observed`. |
| `capture_position` | `SourceRead.capture_position`, `backend/app/schemas/source.py:148` | |
| `is_graphic` | `SourceRead.is_graphic`, `backend/app/schemas/source.py:149` | |
| `media` | `SourceRead.media`, `backend/app/schemas/source.py:154` | `sha256`, `original_sha256`, `kind` and `original_filename` from `MediaRead`, `backend/app/schemas/media.py:14` to `:20`. `url` is `storage_url`. `kind` is `image` or `video`. An import refuses `audio` and `document`. |
| `media.sha256` | `MediaRead.sha256` | The digest of the stored bytes. Vidit re-encodes every image on intake to strip its metadata, `prepare_media` at `backend/app/services/storage.py:477`, so an image's digest differs from the file the tool sent. A video is stored as sent. |
| `media.original_sha256` | `MediaRead.original_sha256` | The digest of the file as uploaded, set only when the strip changed its bytes and absent on a file whose upload digest Vidit never recorded. An import matches a staged upload or a held file on either digest. |
| `tags[]` | `SourceRead.tags`, `backend/app/schemas/source.py:152` | Names, not ids. |
| `reliability` | none | Vidit grades no source. |
| `account` | none | Vidit records no posting account. |

## Request

| OSA | Vidit | Notes |
|---|---|---|
| `id`, `title`, `sources[]`, `conflicts[]`, `tags[]` | Same fields on the `requested` `EventRead` row | As for an event. |
| `question` | `EventRead.proof`, `backend/app/schemas/event.py:205` | The request's proof body, as plain text. Images in that body have no OSA field. |
| `location_guess` | `EventRead.coords`, `backend/app/schemas/event.py:201` | Optional on a request, `backend/app/models/event.py:263`. |
| `time[]` | `occurred_date`, `occurred_time` | As for an event. |
| `status` | `status` and `before_closed_status` | `requested` gives `open`. `closed` with `before_closed_status: requested` gives `withdrawn`. A fulfilled request is a `geolocated` event; its request state is not kept as a separate row. |
| `requested_by` | `EventRead.requested_by`, `backend/app/schemas/event.py:234` | `account` as for an author. |
| `requested_at` | `EventList.requested_at`, `backend/app/schemas/event.py:267` | `EventRead` does not serve it. |
| `answers[]` | none | Vidit has no proposals yet. |
| `close_reason` | `EventRead.close_reason`, `backend/app/schemas/event.py:223` | |

## Credit on import

An import into Vidit applies the [credit rule](../methodology/provenance.md#credit-on-import):

- The owner of each imported event is the account the import authenticates as. The declared `owner` grants nothing.
- Every other declared author whose `account.instance` is the instance's own URL becomes a co-geolocator invitation for `account.username`. `geolocator_credit.invite_on_publish`, `backend/app/services/geolocator_credit.py:163`, takes usernames. The analyst accepts or declines the invitation, and only an accepted one is credit.
- A declared author without an account on the instance gets no invitation and no credit.

Vidit has no API token yet, so a tool cannot authenticate an import outside a browser session. See [Gaps](#gaps).

## Gaps

- **No confidence, reliability or account.** Vidit grades neither events nor sources and records no posting account.
- **No precision radius or footprint.** `coords` is a bare point, so every export omits `radius_m` and `footprint`, and an import drops them.
- **No proof points.** Vidit keeps one point per event, so an export writes no `proof.points`, and an import drops them.
- **No date window.** `occurred_date` is one day, so an export never writes an interval or a qualifier.
- **Machine provenance.** `EventRead.detected_via` and `detected_from_url`, `backend/app/schemas/event.py:228` and `:231`, have no OSA form.
- **No proposals.** A request has no answers, and fulfilling it rewrites the same row into a geolocated event.
- **Conflicts without a Wikidata id.** Manual conflicts, `Other` included, have no Q-id, `backend/app/models/conflict.py:51`.
- **No licence.** Vidit states no licence on a record, so an export omits `license`.
- **Images and videos only.** Vidit stores media of kind `image` and `video`, `MediaKind` at `backend/app/models/media.py:12`. Its upload refuses any other file with the message `Images and videos only.`, `backend/app/services/storage.py:145`, and no stable error code yet.
- **No export or import endpoint.** No route reads or writes OSA documents.
- **No API token auth.** The API authenticates by session cookie only, `backend/app/dependencies.py:64`, so a tool cannot push a document without a browser session.
