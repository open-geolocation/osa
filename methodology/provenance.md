# Provenance

Provenance says where a record came from, so a reader can trace it back and a tool can merge it without duplicating it.

## Ids

Every record has an `id`, a lowercase UUID version 4. The id stays the same when the record moves between tools. A tool that imports a record keeps its id, and a tool that creates a record mints a new one.

A source embedded in an event or a request has an id that is local to that record. The id stays the same when the record moves between tools, and a copy of the source in another record gets a new id. To find the same evidence in two records, compare the artefact: the media digests for a file and `links[].url` for a post. [Sources](sources.md#a-source-belongs-to-its-record) states the rule.

## Origin

`origin` keeps the record's identity in the tool that produced it:

| Field | Meaning |
|---|---|
| `tool` | The producing tool, such as `vidit` or `azimut`. |
| `version` | The tool's version when it wrote the record. |
| `local_id` | The record's id inside that tool, in the tool's own format, such as `e_3f9a1c07b2`. |
| `url` | Where the record reads in that tool, when it has a public address. |

An importer matches on `origin.tool` and `origin.local_id` before it creates a record, so a second import updates the first.

The document envelope names the tool that wrote the whole document in `producer`. A record's `origin` can name another tool, for example when Vidit exports an event it imported from Azimut.

## People

An event credits people in `authors`, each with a `role`: one `owner`, who vouches for the event, and any number of `geolocator`s, who share the credit. A request names who opened it in `requested_by`. The same people are credited for the sources the record cites.

When an event answers a request, the event cites the footage anew and credits its own authors. The requester keeps their credit in the request's `requested_by`, and the request links the event in `answers`.

A reference carries the public handle a person chose and, optionally, a profile URL. It never carries an email address, a real name the person did not publish, or any other contact detail.

### Platform accounts

A reference in `authors` or `requested_by` can carry an `account`: the person's account on a platform that hosts records.

| Field | Meaning |
|---|---|
| `instance` | The base URL of the platform instance, such as `https://vidit.example`. Required. |
| `id` | The account's id on that instance, as a string. Required. |
| `username` | The account's username on that instance. |

A tool fills `account` when the analyst connected an account on that platform, and leaves it out otherwise.

### Credit on import

A receiving platform never grants credit from the `authors` or `requested_by` it reads:

1. The platform sets the owner from the authenticated account that sends the document.
2. The platform treats every other declared author as an invitation, which that person accepts or declines.

So nobody can claim the work of another analyst by naming them in a document, and nobody can be credited without their consent.

## Versions

`version` counts the published states of an event. A detection is version 0. Publication makes it version 1, and each correction adds one. A consumer that holds a higher version keeps it.

## Media

Media travels by reference: a `sha256` digest and, optionally, a URL and the original filename. The digest proves which file a record means. A consumer that fetches the file checks `sha256` before it uses the bytes.

### A re-encoded file keeps its digest

A platform can re-encode a file on intake, for example to strip the metadata of an image. The stored bytes then have a new digest. The reference keeps both:

| Field | Digest of |
|---|---|
| `sha256` | The bytes the producing tool holds and serves at `url`. |
| `original_sha256` | The file as the tool received it, before the re-encoding. Present only when it differs from `sha256`. |

A platform that re-encodes a file records the digest of the file it received and exports it as `original_sha256`. A tool that forwards a reference it did not produce keeps `original_sha256` as it came.

Two references name the same file when a digest of one equals a digest of the other: `sha256` or `original_sha256` on either side. Match on both before you create a file, so a round trip through a platform that re-encodes adds no duplicate. A proof image in `proof.text` names its file by `sha256`.

## Licence

`license` states the terms under which others can reuse a record's data. The document envelope and every record can carry it:

- The value is an [SPDX license identifier](https://spdx.org/licenses/), such as `CC0-1.0`, or the `http` or `https` URL of the licence text.
- A record's `license` overrides the document's for that record. A record without one takes the document's.
- An embedded source without a `license` takes the licence of the record that holds it.

The licence covers the record's data: its title, location, classification and proof text. It never covers the media. A file is a third-party work that the record carries by reference, and OSA never assigns it a licence. Check the terms of each file at its origin before you reuse it.
