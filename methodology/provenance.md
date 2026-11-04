# Provenance

Provenance says where a record came from, so a reader can trace it back and a tool can merge it without duplicating it.

## Ids

Every record has an `id`, a lowercase UUID version 4. The id stays the same when the record moves between tools. A tool that imports a record keeps its id, and a tool that creates a record mints a new one.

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

An event credits people in `authors`, each with a `role`: one `owner`, who vouches for the event, and any number of `geolocator`s, who share the credit. A request names who opened it in `requested_by`.

A reference carries the public handle a person chose and, optionally, a profile URL. It never carries an email address, a real name the person did not publish, or any other contact detail.

## Versions

`version` counts the published states of an event. A detection is version 0. Publication makes it version 1, and each correction adds one. A consumer that holds a higher version keeps it.

## Media

Media travels by reference: a `sha256` digest and, optionally, a URL and the original filename. The digest proves which file a record means. A consumer that fetches the file checks the digest before it uses the bytes.
