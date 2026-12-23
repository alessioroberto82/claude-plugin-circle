# Reschedule a booking and export bookings as CSV

- `PATCH /bookings/<id>` lets the owner or an admin move a booking. Only admins may move it into the past, to correct records.
- `GET /bookings/export` is for admins and covers every owner and room. Optional `days` and `room` filters.
- The export sends a weak ETag so the dashboard can skip unchanged downloads. It is a cache key only.
