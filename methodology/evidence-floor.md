# Evidence floor

The evidence floor is the minimum a record carries before a tool presents it as a geolocation. OSA validates a document under one of two profiles:

| Profile | Schema | What it checks | Use it for |
|---|---|---|---|
| `core` | [`document.schema.json`](../schemas/document.schema.json) | The shape of every record. | Every exchange, drafts and requests included. |
| `publishable` | [`profiles/publishable.schema.json`](../schemas/profiles/publishable.schema.json) | The `core` shape, plus the evidence floor below. | A record a tool presents as a geolocation. |

A document that meets `publishable` also meets `core`. A draft can meet `core` and miss the floor: for example, a `geolocated` event without a location, without a direct or indirect source with media, or without a proof image. In Python, pass the profile to `osa.validate(document, profile="publishable")`.

## The floor

The `publishable` profile adds these rules.

### A geolocated event

An event with `status: geolocated` carries all of the following:

1. A `location`: the point the media shows.
2. At least one source of level `direct` or `indirect` that carries `media`. A `context` source never meets the floor on its own, and a link without a file does not either.
3. A `proof` with at least one image in `proof.media`: the match a reader checks.

The floor requires no conflict, tag, author or confidence.

### A request

A request carries at least one source of level `direct` or `indirect` with `media`: the footage someone asks to geolocate. A location guess is optional and is never a conclusion.

### Other statuses

- A `detected` event has no floor. A tool produced it without a person vouching for it, and it may lack a location, sources or media. Every surface marks it as a detection.
- A `closed` event keeps whatever it held.

## Shape rules

The `core` profile holds the rules that describe a record's shape rather than its evidence, so every exchange meets them:

- A `closed` event carries `close_reason` and `before_closed_status`, so a reader tells a rejected detection from a retracted geolocation. Only a closed event carries these two fields.
- An `answered` request holds exactly one answer in state `accepted`. An `open` or `withdrawn` request holds no accepted answer.
- A `withdrawn` request carries `close_reason`, and only a withdrawn request does.
- A source carries at least one link or a `media` reference. A source with neither points at nothing.
- A source of a document kind (`article`, `official_statement`, `other`) carries no `capture_position`, because a document is not shot from a place.

## Ready to publish

A tool shows the analyst a ready-to-publish checklist built from the `publishable` profile: one line per floor rule, checked or not. The analyst sees what a record still misses before they publish it, and a draft stays a valid `core` document in the meantime.

## Platform rules

A platform can require more than the floor before it publishes. Vidit, for example, requires a conflict on every event. Such a rule belongs to the platform, not to OSA:

- The platform enforces it in its own API, outside the OSA profiles.
- The platform refuses a record that breaks it with a stable error code, such as Vidit's `conflict_required`, so a tool can show the reason.

An event outside any listed conflict stays a valid geolocation in OSA.
