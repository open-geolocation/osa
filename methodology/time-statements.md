# Time statements

A time statement says when something happened, and says no more than the evidence supports. It is an object with a required `value` and two optional fields:

| Field | Meaning |
|---|---|
| `value` | The date, timestamp or interval, in the profile below. |
| `zone` | The IANA zone the value was stated in, such as `Europe/Kyiv`. |
| `role` | Which question the value answers: `occurred`, `observed` or `valid`. |

## Value profile

The profile is a reduced form of ISO 8601 with the date qualifiers of EDTF. The `value` pattern in [`time.schema.json`](../schemas/defs/time.schema.json) is its normative grammar.

| Shape | Example | Meaning |
|---|---|---|
| Year | `2026` | Some time in 2026. |
| Month | `2026-08` | Some time in August 2026. |
| Day | `2026-08-14` | Some time on 14 August 2026. |
| Qualified date | `2026-08~`, `2026-08-14?`, `2026-08-14%` | `~` approximate, `?` uncertain, `%` both. The qualifier closes the date. |
| Timestamp | `2026-08-14T04:20:00Z`, `2026-08-14T07:20:00.250+03:00` | One instant, to the second or finer. |
| Local timestamp | `2026-08-14T07:20:00` with `zone` | A wall-clock reading in the named zone. |
| Date interval | `2026-08-12/2026-08-14` | Some time from the start of the first day to the end of the last. |
| Timestamp interval | `2026-08-14T04:00:00Z/2026-08-14T05:00:00Z` | Some time between two instants. |

The profile rejects the following:

- An open interval, such as `2026-08-12/..`. State the bound you know.
- An interval that mixes a date and a timestamp.
- A timestamp without seconds. Write `04:20:00`, not `04:20`.
- A qualifier on a timestamp. A timestamp you are unsure of is an interval.
- A timestamp without an offset and without `zone`, because it names no instant.

An interval ends after it starts. The pattern cannot check this, so a consumer checks it when it computes bounds.

## Bounds

A value names a period, and a consumer reads it as a half-open range. A day starts at its midnight and ends at the next one. When `zone` is set, those midnights are the zone's, so `2026-08-14` in `Europe/Kyiv` starts at `2026-08-13T21:00:00Z`. Without `zone`, a date spans UTC days.

## Roles

| Role | Use it for |
|---|---|
| `occurred` | When the depicted act happened. |
| `observed` | When someone or something saw it: a capture, a satellite pass. |
| `valid` | When a state held, such as a building standing intact. |

Keep the roles apart. The day footage was posted is not the day it was shot, and the day it was shot is not always the day of the act. A source's `captured_at` is a time statement too, usually with role `observed`. A link's `posted_at` is an instant the platform records, not a statement, so it is a plain RFC 3339 timestamp.
