# The OSA 0.5 format

This page defines every field of an OSA 0.5 document. The schemas in [`schemas/`](../schemas) carry the same definitions, and [`examples/proposal.osa.json`](../examples/proposal.osa.json) is the canonical geolocation example: a strike on a depot, geolocated from a Telegram video. [`examples/case.osa.json`](../examples/case.osa.json) shows investigation cases that reference events and collected sources by id, and [`examples/standalone-source.osa.json`](../examples/standalone-source.osa.json) shows a standalone source exchanged without a parent case or event.

Only what is needed to verify and cite a geolocation or identify a case or source is required, and a reader works without any optional field. An optional field without a value is left out. A field set to `null` is invalid.

## The document

| Field | Required | Content | Notes |
|---|---|---|---|
| `$schema` | yes | URL of the versioned schema, such as `https://open-geolocation.org/osa/schemas/0.5.0/document.schema.json` | carries the version |
| `producer` | yes | `{tool, version}`: lowercase tool name and its version | |
| `created_at` | yes | RFC 3339 instant | |
| `license` | no | SPDX identifier or URL | default licence of the cases', events' and sources' data, never of the files. Absent: no licence is granted. A file's licence is its `media.license` |
| `extensions[]` | no | URLs of the schemas of the extensions the document uses, such as `https://example.org/osa/extensions/azimut/0.5.0/schema.json` | a reader that knows none of them still reads the document |
| `cases[]` | no | see [Case](#case) | at least 1 if present. Investigation dossiers that group events and collected sources by id. Absent when the document exchanges only standalone events or sources |
| `events[]` | yes | see [Event](#event) | every event appears here once. May be empty. At least one of `cases`, `events`, or `sources` must be non-empty |
| `sources[]` | yes | see [Source](#source) | every source appears here once. May be empty. A source can be cited by an event, listed in a case, or exchanged standalone without a parent |

## Case

| Field | Subfield | Required | Content | Notes |
|---|---|---|---|---|
| `id` | | yes | a UUID (RFC 9562), lowercase | the case's identity. Created once by the tool that creates the case, then kept by every tool. A tool with its own ids keeps a mapping. A case whose origin tool publishes no UUID gets a [computed id](#computed-ids) |
| `title` | | yes | 1 to 255 characters | |
| `description` | | no | Markdown: CommonMark, GFM strikethrough, no HTML | describes the scope, hypotheses or notes of the case |
| `events[]` | | no | one entry per event in the case, at least 1 if present | absent when the case links no events. Accepts tool-prefixed extension fields on each entry |
| | `id` | yes, per entry | id of the event | must be in `events[]` |
| `sources[]` | | no | one entry per collected source in the case, at least 1 if present | includes sources not yet cited by an event. Absent when the case holds no collected sources. Accepts tool-prefixed extension fields on each entry |
| | `id` | yes, per entry | id of the source | must be in `sources[]` |
| `authors[]` | | no | `{name, url?}`, at least 1 if present | who answers for the case and gets the credit. `name`: a person, a pseudonym or an organisation. Absent when no author identity is set yet |
| `created_at` | | no | RFC 3339 instant | when the case was created |
| `updated_at` | | no | RFC 3339 instant | when the case was last changed. Absent: the producer does not publish it |
| `topics[]` | | no | Wikidata Q-ids: conflict, disaster, election | |
| `tags[]` | | no | free labels | |
| `license` | | no | SPDX identifier or URL | applies to the case's data, never to files. Absent: the document's |
| `origin` | | no | where the case was created | never changes, even after several exchanges between tools |
| | `tool` | yes, if present | lowercase tool name | |
| | `url` | no | the case's URL in that tool | |

## Event

| Field | Subfield | Required | Content | Notes |
|---|---|---|---|---|
| `id` | | yes | a UUID (RFC 9562), lowercase | the event's identity. Created once by the tool that creates the event, then kept by every tool. A tool with its own ids keeps a mapping. An event whose origin tool publishes no UUID gets a [computed id](#computed-ids) |
| `title` | | yes | 1 to 255 characters | |
| `location` | | yes | the concluded place | |
| | `lat`, `lng` | yes | WGS84, decimal degrees | |
| | `confidence` | no | `certain`, `probable`, `possible`, `refuted` | absent: not assessed. `refuted`: the authors ruled this statement out, for example in a correction |
| | `radius_m` | no | metres | smallest circle around the point that contains the place. Absent: the precision is not stated, unless a `footprint` outlines the place |
| | `footprint` | no | GeoJSON Polygon or MultiPolygon, in `[lng, lat]` | outline of a place that a circle describes poorly. It contains the point. When both `radius_m` and `footprint` are given, a reader that draws one shape draws the footprint |
| `time[]` | | no | one or more dated statements | absent: the date is unknown |
| | `value` | yes, per entry | a date `2026`, `2026-03`, `2026-03-14`; an RFC 3339 instant with offset `2026-03-14T08:30:00Z`; an interval of two dates or two instants `2026-03-14/2026-03-16`, where either end can be `..` for an open bound `../2026-03-14`. A date can end with `~` approximate, `?` uncertain or `%` both. An instant takes no suffix | a date without a time reads in the local time of the place |
| | `role` | no | `occurred` (default), `observed` or `valid` | `occurred`: when the event happened. `observed`: when a source shows it, such as a video capture or a satellite image. `valid`: when a state held, such as a building still intact |
| | `source` | with `observed` | id of the source that shows the event | must be in `sources[]` |
| | `confidence` | no | `certain`, `probable`, `possible`, `refuted` | |
| `sources[]` | | yes, at least 1 | one entry per cited source | |
| | `id` | yes, per entry | id of the source | must be in `sources[]` |
| | `role` | no | `direct`, `indirect` or `context` | `direct`: the source shows the act while it happens. `indirect`: it shows the direct consequences of the act, after the fact. `context`: anything else, such as an image from before or an article without footage. Absent: not assessed. One source can play a different role in another event |
| | `clips[]` | no | `{start_s, end_s}`, at least 1 if present | time ranges in a video or audio source that show the event, in seconds from the start (`start_s >= 0`, `end_s > start_s`), ordered and non-overlapping. Absent: the whole source, or a source that is not time-based. Useful when several events cite different parts of one compilation video |
| `authors[]` | | yes, at least 1 | `{name, url?}` | who answers for the geolocation and gets the credit. `name`: a person, a pseudonym or an organisation |
| `updated_at` | | no | RFC 3339 instant | when the event was last changed. Absent: the producer does not publish it |
| `proof` | | no | the reasoning that leads to the conclusion | |
| | `text` | no | Markdown: CommonMark, GFM strikethrough, no HTML | explains the match and the weight of each source |
| | `media[]` | no | one or more images, same shape as a source's `media` | the annotated matches |
| | `points[]` | no | `{lat, lng, role, label?, source?, confidence?}` | `role`: `landmark` (a feature used for the match), `candidate` (another place considered during the analysis) or `camera` (where a source was filmed from; `source`, required here, gives its id) |
| `topics[]` | | no | Wikidata Q-ids: conflict, disaster, election | |
| `tags[]` | | no | free labels | |
| `license` | | no | SPDX identifier or URL | applies to the event's data, never to files. Absent: the document's |
| `origin` | | no | where the event was created | never changes, even after several exchanges between tools |
| | `tool` | yes, if present | lowercase tool name | |
| | `url` | no | the event's URL in that tool | |

## Source

| Field | Subfield | Required | Content | Notes |
|---|---|---|---|---|
| `id` | | yes | a UUID (RFC 9562), lowercase | the source's identity, kept by every tool as for the event. Matching digests only mean the same file. A source whose origin tool publishes no UUID gets a [computed id](#computed-ids) |
| `links[]` | | `links` or `media`, at least one | addresses where the content was published | |
| | `url` | yes, per entry | URL of the post or page | |
| | `posted_at` | no | RFC 3339 instant, or a date `2026-03-14` when only the day is known | when the content was published at this address |
| | `archive` | no | `{url, provider, archived_at?}`. `provider`: `wayback`, `archive_today`, `ghostarchive` or `other` | |
| `media` | | `links` or `media`, at least one | the file, by reference | |
| | `sha256` | yes, if present | SHA-256 digest of the file as the producer holds it | identifies the file |
| | `original_sha256` | no | digest before a platform re-encoded the file | two references name the same file when any of their digests match |
| | `mime` | yes, if present | media type, such as `video/mp4`, `image/jpeg`, `application/pdf` | its first part tells how to open the file |
| | `filename` | no | original file name | can lead back to the original post |
| | `url` | no | URL serving exactly these bytes | |
| | `credit` | no | the credit line the file's rights holder asks for, such as `© Orbital Imagery` | a reader shows it wherever it shows the file, proof images included |
| | `license` | no | SPDX identifier or URL | the licence of the file itself. Absent: nobody stated it, and a reader assumes no right to reuse the file. A rights statement URL says that someone checked: `http://rightsstatements.org/vocab/InC/1.0/` for a file in copyright, `http://rightsstatements.org/vocab/UND/1.0/` when the rights cannot be determined |
| `graphic` | | no | boolean: death, injury, human remains | warns readers before they open it. Absent: not assessed, and readers warn by default. An event that cites a graphic source is graphic, proof images included |
| `capture_device` | | no | `smartphone`, `camera`, `static_camera`, `drone`, `aircraft`, `satellite`, `dashcam`, `body_cam` | what took the image or video. Absent: not a capture, or unknown |
| `publisher` | | no | `{name, platform?, url?}` | the account, channel, outlet or agency that published it |
| `title` | | no | 1 to 255 characters | |
| `tags[]` | | no | free labels | |
| `license`, `origin` | | no | same shape as for the event | |

## Computed ids

Some tools publish no UUID for a record. ACLED and UCDP number their events, a KML placemark or a CSV row carries its own key, and some GUIDs fail RFC 9562. A tool that creates a random UUID for such a record gives it a new id at each conversion. The same export converted twice, or by two people, then yields duplicates. Every tool computes the same id instead:

```
id      = uuid5(OSA_IDS, "<origin>:<kind>:<native id>")
OSA_IDS = uuid5(NAMESPACE_URL, "https://open-geolocation.org/osa/ids")
        = 1d13e93c-12c1-5109-b2bf-0123761aa18f
```

| Part | Content |
|---|---|
| `uuid5` | the name-based UUID of RFC 9562, version 5, computed over the name encoded in UTF-8 |
| `OSA_IDS` | the namespace `1d13e93c-12c1-5109-b2bf-0123761aa18f`. It does not change between versions of OSA |
| `<origin>` | the record's `origin.tool`: the lowercase name of the tool or organisation that publishes the native id, such as `ucdp`, never the tool that converts the record. It follows the grammar of `origin.tool` and extension prefixes |
| `<kind>` | `case`, `event` or `source`. One number used by two kinds of record gives two ids |
| `<native id>` | the record's identifier, exactly as its origin tool publishes it. It can hold any character, a colon included |

- The native id keeps its letter case and its spaces. Any change, even a lowercase or a trim, is a choice that two tools can make differently.
- A native id that already has the form of an OSA `id` is kept as the `id`, in lowercase: 8-4-4-4-12 hexadecimal digits with hyphens, in either letter case, version `1` to `8`, variant `8`, `9`, `a` or `b`. Any other native id is computed, the nil and max UUIDs and a GUID in braces or without hyphens included.
- A record without a native id has nothing to compute from. Its tool creates a UUID, as for any new record.
- This rule is a recommendation for records without a UUID. A validator cannot check it, since it does not know the native id.

An implementation checks itself against these vectors. In Python, `osa.derive_id(origin, kind, native_id)` computes them.

| `<origin>` | `<kind>` | `<native id>` | `id` | Shows |
|---|---|---|---|---|
| `example` | `event` | `1234` | `14bb0d97-9cd2-5d38-9cd5-eeeaa59e1d21` | a number |
| `example` | `source` | `1234` | `1ccc6336-0e76-5700-9cde-ae7ddb661d90` | the kind separates two records |
| `example` | `case` | `1234` | `33a41bde-894a-5838-8786-ade6fa05bfc8` | the kind separates two records |
| `example` | `event` | `EV-0042` | `0365a22e-f29b-506a-bc33-4d6b3d7104cf` | letter case counts |
| `example` | `event` | `ev-0042` | `bf465272-b23c-5061-9274-b6a5abcc4814` | letter case counts |
| `example` | `event` | `a3f1c2d4-5b6e-4f70-1c2d-3e4f5a6b7c8d` | `1f433860-2927-582f-8e75-c8fcab2bff89` | a GUID whose variant fails RFC 9562 |
| `example` | `event` | `layer:42` | `bdc931c2-2a37-5d54-b95f-da70abcf4a27` | a colon in the native id |
| `example` | `event` | `точка-7` | `b4a35c8c-1734-5788-95e1-da2fd2a492e4` | the name in UTF-8 |
| `example` | `event` | `4F1C0C2E-8A7B-4D2E-9C1A-2B3C4D5E6F70` | `4f1c0c2e-8a7b-4d2e-9c1a-2b3c4d5e6f70` | a UUID is kept, in lowercase |

## The package

An OSA package is a `.osa.zip` file that holds the document as `document.osa.json` and the files it names, each at `files/<sha256>` followed by the usual extension of its media type, such as `files/90d8611b7bf48efee630891ed0302333d16412f7643582c3b564406f7ef3abc3.mp4`, so that the file opens outside OSA tools. A reader identifies a file by the 64 hexadecimal characters before the first dot and ignores the extension. It also accepts a file without an extension. A package holds at most one file per digest. A package can leave a file out, and its digest stays in the document.

## Extensions

A reader ignores a field it does not know. A field outside OSA carries the lowercase name of the tool that defines it as a prefix, such as `azimut:moments` or `azimut:folder`, and `extensions[]` lists the schemas of those the document uses. A tool that writes a newer copy of a case or event keeps the extension fields it does not read.

The schemas accept a field whose name matches `^[a-z][a-z0-9_]*:` on the document and on every object inside it, and refuse any other field they do not define.

## Appendix: left out of 0.5

| Left out | Reason |
|---|---|
| event status (`detected`, `geolocated`, `closed`), closing reason, version counter | platform workflow |
| withdrawal and deletion tombstones | sync or takedown protocol. OSA exchanges data; a wrong place uses `confidence: "refuted"`, and platforms manage deletions outside the format |
| geolocation requests and their answers | platform workflow |
| author roles (`owner`, `geolocator`), platform account | platform permissions. `url` identifies the author |
| reliability of a publisher (Admiralty A to E), credibility of content (1 to 6) | judgments on a shared object, so without an author |
| capture position and capture time on the link between event and source | the camera is a proof point and the capture time an `observed` date |
| publisher as a separate object | it carries no judgment, so it is `publisher` inside the source |
| event description | the title names the event, the proof tells it |
| document genre of a source (article, official statement) | it does not change how a place is geolocated. `publisher` says who speaks, `media.mime` what the file is |
| sensitive categories beyond `graphic` (minors, identifiable victims) | what to hide is each tool's publication policy |
| `updated_at` of a source | a source's facts complete each other and do not conflict: the receiver fills the fields it lacks and keeps its own on a conflict |

## Appendix: deferred after 0.5

| Deferred | When to add it |
|---|---|
| shared methodology and term definitions | when several tools agree on a method |
| graded violence level, such as CIR's 4 levels | when a tool needs it to blur content. It adds to `graphic` without breaking it |
| references to a source in another document | when repeated exchanges make resending sources costly |
| streaming variant (JSON Lines, one record per line) | when exports outgrow what fits in memory |
| precision codes of ACLED and UCDP, mapped to `radius_m` and date forms | when an incident database exports to OSA |
| GeoJSON and CSV profiles | when a tool needs to read OSA without a dedicated parser |
| chronolocation method and uncertainty, such as shadows plus or minus 40 minutes | when tools agree on a list of methods |
| events with several places (impacts, routes) | when a tool needs it. Until then, one place per event |
| identifiers in other systems (ACLED, UCDP, an organisation's own ids) | when two organisations reconcile the same incidents |
| chain of custody (who collected a file, when, with which tool) | when a legal accountability partner needs it, following the Berkeley Protocol |
| `published[]` on an event: where the authors published the geolocation, such as a post or a page | when a second tool writes it |
| `same_as[]` on an event: links between the geolocations of one act by several analysts | when tools agree on matching rules |
| the copy read at `origin.url` as the reference for authorship | together with author signatures |
| `next` on a document: paging a document published at a fixed address, to read it as a feed | when public feeds exist |
| an optional profile for the sides and the kind of an event | when the tools that classify events need to exchange their classification. The core stays free of it |
