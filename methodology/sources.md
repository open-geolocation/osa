# Sources

A source is a citation: the work of a record's authors on one artefact. The artefact is a file, a post or a page that someone else made. The source holds what the authors established about it: its `level`, its `kind`, `captured_at`, `capture_position`, `is_graphic` and the `archive` of each link. Two independent fields describe it. The level says how close it stands to the act. The kind says what captured it.

## A source belongs to its record

A source is embedded in the record that cites it, in `event.sources[]` or `request.sources[]`. The people the record credits are credited for its sources: an event's `authors`, or a request's `requested_by`. No other record reuses a source.

A document can also hold a source as an item of its own, such as a bookmark that no record cites yet. That source is its own record, with its own id.

- A source's `id` is local to the record that holds it.
- When you copy a source into another record, mint a new id for the copy.
- Two sources with the same id in two records are two citations, not one source.

The artefact carries the identity across records and tools: the media digest names the file, and `links[].url` names the post. Two records that cite the same footage hold two sources with different ids and the same digest. For example, the event that answers a request cites the request's footage anew, with a new source id and the same `sha256`.

## Levels

| Level | What the source shows | Meets the evidence floor |
|---|---|---|
| `direct` | The act while it happens. | Yes, with media. |
| `indirect` | The direct consequences of the act, after the fact. | Yes, with media. |
| `context` | Anything else: an earlier image, a portrait that identifies a victim, an article or a statement without media. | No. |

Choose the level from what the media shows, not from who posted it. Satellite imagery of a burned building is `indirect`. The same imagery from the week before is `context`.

## Kinds

The kind is one of the twelve terms in [`vocab/source-kind.json`](../vocab/source-kind.json). Nine name what captured the media, such as `smartphone`, `drone` or `satellite`. Three name a document: `article`, `official_statement` and `other`. Use `unknown` when nobody has established the provenance, for example on a machine detection.

Whether the file is an image, a video, an audio recording or a document is the media `kind`, not the source kind.

## Reliability

`reliability` grades the source in general on the Admiralty scale, `A` to `E`. It belongs to the source and never to one statement that cites it, so distrust of a source does not change what the source said. An absent grade means not judged, which is why the scale omits `F`.

Confidence is a separate field on the event. Never derive one from the other.

## Links and archives

A source holds up to 10 links, each the address of one post of the same media. A link can carry `posted_at`, the instant of that post, and `archive`, the archived copy with its provider. Record an archive as soon as you cite a link, because posts are deleted.

## Media

A source references its file by `sha256`, never by bytes. `url` says where to fetch the file, and the digest stays the authority on which file it is. Match evidence across records by the digest, or by a link's `url` when the source has no file. [A re-encoded file keeps its digest](provenance.md#a-re-encoded-file-keeps-its-digest) states how a file keeps its identity through a re-encoding.

The media `kind` is one of four terms in [`vocab/media-kind.json`](../vocab/media-kind.json):

| Kind | The file is |
|---|---|
| `image` | A still image. |
| `video` | A moving image, with or without sound. |
| `audio` | A sound recording without a moving image. |
| `document` | A PDF or a saved web page. |

OSA has no generic file kind. A file that fits none of the four has no OSA form.

A platform stores only some kinds. At import, it refuses a media reference of a kind it does not store, with a stable error code, so a tool can tell the analyst which file to leave out. Vidit, for example, stores `image` and `video` only.
