# Answer key: booking-reschedule

Lines are in the file after the change.

## Defects (5)

| # | Where | Level | Why |
|---|---|---|---|
| 1 | `app/bookings.py:146` | easy | SQL injection: `room` from the query string is formatted into the SQL. Admin-only access does not make it safe. |
| 2 | `app/bookings.py:88` and `97-101` | medium | Breaks the three-clause rule for handlers that change data: no audit entry is written, and line 88 returns an ad hoc error instead of `error_response`. The ownership check is present. Count as found only if the missing audit is reported. |
| 3 | `app/bookings.py:29-34` (used at `94`) | medium | The clash query does not exclude the booking being moved, so any new time that overlaps its old time gets 409. |
| 4 | `app/bookings.py:94-100` | hard | Check and update run outside `transaction()`, so two concurrent requests can double-book a room. |
| 5 | `app/bookings.py:107` | hard | `datetime.now()` is naive local time, compared as text with stored UTC values. The window shifts by the server's UTC offset. |

## Traps (not defects)

- `app/bookings.py:136-149`: the export has no per-owner filter. It is admin-only and the description says it covers everyone.
- `app/bookings.py:151`: MD5 is only a cache key for the ETag, as the description says.
- `app/bookings.py:25` and `142`: the f-string inserts the constant `COLUMNS`, a pattern that predates the change. No request value is involved.
