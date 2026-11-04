# Location and precision

A location is one point in WGS84 decimal degrees, with an optional precision radius and an optional footprint:

```json
{"lat": 49.71482, "lng": 37.61935, "radius_m": 100}
```

| Field | Meaning |
|---|---|
| `lat` | Latitude, from -90 to 90 inclusive. Required. |
| `lng` | Longitude, from -180 to 180 inclusive. Required. |
| `radius_m` | The precision radius in metres, greater than 0. |
| `footprint` | The area of the location, as a GeoJSON `Polygon` or `MultiPolygon`. |

Three fields share this definition: an event's `location`, a source's `capture_position` and a request's `location_guess`.

## What the point is

An event's `location` is the conclusion: what the media shows, the point of the act, not where the camera stood. Record the camera position as the source's `capture_position`. A request's `location_guess` is the requester's guess and never a conclusion.

Each event has one location. When footage shows several impacts, state the one the title names as the location, and record the others in `proof.points`.

## Proof points

`proof.points` lists the other places a proof shows. Each point has a `lat`, a `lng`, a `role` and an optional `label`:

| Role | Use it for |
|---|---|
| `landmark` | A place the proof matches to fix the location, such as a building, a junction or another impact. |
| `proposed` | A candidate place that a person or a tool put forward and nobody has confirmed. |

The conclusion is never a proof point: it is the event's `location`. The camera is never a proof point either: it is the source's `capture_position`. Geometry never goes in `extensions`.

## Precision

`radius_m` is the radius in metres of the smallest circle around the point that contains the whole location. It is not a standard deviation, so two analysts who agree on the area write the same number.

- An absent radius means the precision is not stated. It never means exact.
- Zero is not a valid radius, because no geolocation is infinitely precise.
- The largest radius is 5,000 km. Past that, the value is not a location.

Common values, from finest to coarsest: building 25 m, block 100 m, neighbourhood 500 m, town 2 km, region 10 km.

## Footprint

`footprint` states the area itself, for a place a circle describes badly, such as a field or a stretch of road. It is a GeoJSON geometry as [RFC 7946](https://www.rfc-editor.org/rfc/rfc7946) defines it:

- The type is `Polygon` or `MultiPolygon`. A point or a line is not an area.
- Each polygon lists its exterior ring first, then any holes.
- Each ring holds at least four positions, and its last position repeats its first.
- The whole footprint holds at most 4,096 positions, summed over every ring.

JSON Schema cannot check that a ring closes or count the positions of a whole footprint. The `osa` Python package checks both under every profile, with the check names `osa_ring_closed` and `osa_footprint_size`.

## Coordinate order

The `lat` and `lng` fields name each coordinate, so their order in the object does not matter. A GeoJSON position is an array without names, and its order is fixed: longitude first, then latitude.

| Where | Form | Example |
|---|---|---|
| `lat`, `lng` | Named fields | `{"lat": 49.71482, "lng": 37.61935}` |
| `footprint` positions | `[lng, lat]` | `[37.61935, 49.71482]` |

Swapping the two values in a position moves the shape to another place, and usually stays inside the valid range. Check the order whenever you convert between the two forms.

## Coordinates in text

Write coordinates with five decimals, about one metre, and latitude first. A reader can paste `49.71482, 37.61935` into any map. More decimals claim a precision that imagery does not support.
