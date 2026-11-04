# Location and precision

A location is one point in WGS84 decimal degrees: `{"lat": 49.71482, "lng": 37.61935}`. Latitude runs from -90 to 90 and longitude from -180 to 180, both inclusive.

## What the point is

An event's `location` is what the media shows: the point of the act, not where the camera stood. Record the camera position as the source's `capture_position`. A request's `location_guess` is the requester's guess and never a conclusion.

Each event has one location. When footage shows several impacts, state the one the title names, and describe the others in the proof.

## Precision

`radius_m` is the radius in metres of the smallest circle that contains the whole location. It is not a standard deviation, so two analysts who agree on the area write the same number.

- An absent radius means the precision is not stated. It never means exact.
- Zero is not a valid radius, because no geolocation is infinitely precise.
- The largest radius is 5,000 km. Past that, the value is not a location.

Common values, from finest to coarsest: building 25 m, block 100 m, neighbourhood 500 m, town 2 km, region 10 km.

## Coordinates in text

Write coordinates with five decimals, about one metre, and latitude first. A reader can paste `49.71482, 37.61935` into any map. More decimals claim a precision that imagery does not support.
