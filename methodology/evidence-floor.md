# Evidence floor

The evidence floor is the minimum a record carries before a tool presents it as a geolocation. The schemas enforce it, so a document that breaks it fails validation.

## A geolocated event

An event with `status: geolocated` carries all of the following:

1. A `location`: the point the media shows.
2. At least one source of level `direct` or `indirect` that carries `media`. A `context` source never meets the floor on its own, and a link without a file does not either.
3. A `proof` with at least one image in `proof.media`: the match a reader checks.

The floor requires no conflict, tag, author or confidence. A platform can require more before it publishes, for example a conflict on every event. That rule belongs to the platform, because an event outside any listed conflict stays a valid geolocation.

## Other statuses

- A `detected` event has no floor. A tool produced it without a person vouching for it, and it may lack a location, sources or media. Every surface marks it as a detection.
- A `closed` event keeps whatever it held. It carries `close_reason` and `before_closed_status`, so a reader tells a rejected detection from a retracted geolocation. Only a closed event carries these two fields.

## A request

A request carries at least one source of level `direct` or `indirect` with `media`: the footage someone asks to geolocate. A location guess is optional and is never a conclusion.

- An `answered` request holds exactly one answer in state `accepted`.
- An `open` or `withdrawn` request holds no accepted answer.
- A `withdrawn` request carries `close_reason`, and only a withdrawn request does.

## Every source

- A source carries at least one link or a `media` reference. A source with neither points at nothing.
- A source of a document kind (`article`, `official_statement`, `other`) carries no `capture_position`, because a document is not shot from a place.
