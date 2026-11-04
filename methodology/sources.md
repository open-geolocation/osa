# Source levels and kinds

A source is one piece of evidence: at most one file, the addresses it was posted at, and what is known about its capture. Two independent fields describe it. The level says how close it stands to the act. The kind says what captured it.

## Levels

| Level | What the source shows | Meets the evidence floor |
|---|---|---|
| `direct` | The act while it happens. | Yes, with media. |
| `indirect` | The direct consequences of the act, after the fact. | Yes, with media. |
| `context` | Anything else: an earlier image, a portrait that identifies a victim, an article or a statement without media. | No. |

Choose the level from what the media shows, not from who posted it. Satellite imagery of a burned building is `indirect`. The same imagery from the week before is `context`.

## Kinds

The kind is one of the twelve terms in [`vocab/source-kind.json`](../vocab/source-kind.json). Nine name what captured the media, such as `smartphone`, `drone` or `satellite`. Three name a document: `article`, `official_statement` and `other`. Use `unknown` when nobody has established the provenance, for example on a machine detection.

Whether the file is a photo or a video is the media `kind`, not the source kind.

## Reliability

`reliability` grades the source in general on the Admiralty scale, `A` to `E`. It belongs to the source and never to one statement that cites it, so distrust of a source does not change what the source said. An absent grade means not judged, which is why the scale omits `F`.

Confidence is a separate field on the event. Never derive one from the other.

## Links and archives

A source holds up to 10 links, each the address of one post of the same media. A link can carry `posted_at`, the instant of that post, and `archive`, the archived copy with its provider. Record an archive as soon as you cite a link, because posts are deleted.

## Media

A source references its file by `sha256`, never by bytes. Two references with the same digest name the same file, which lets tools match evidence across exports. `url` says where to fetch the file, and the digest stays the authority on which file it is.
