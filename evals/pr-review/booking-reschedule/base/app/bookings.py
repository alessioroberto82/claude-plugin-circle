from datetime import datetime, timezone

from app.audit import record_audit
from app.db import connect, transaction
from app.http import error_response, json_response, require_admin, require_user, route

COLUMNS = "id, room_id, owner_id, starts_at, ends_at"


def parse_utc(value):
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        raise ValueError("timezone required")
    return parsed.astimezone(timezone.utc)


@route("GET", "/bookings/<int:booking_id>")
def get_booking(request, booking_id):
    user = require_user(request)
    row = connect().execute(
        f"SELECT {COLUMNS} FROM bookings WHERE id = ?", (booking_id,)
    ).fetchone()
    if row is None:
        return error_response(404, "booking not found")
    if row["owner_id"] != user.id and not user.is_admin:
        return error_response(403, "not your booking")
    return json_response(dict(row))


@route("POST", "/bookings")
def create_booking(request):
    user = require_user(request)
    try:
        starts_at = parse_utc(request.json["starts_at"])
        ends_at = parse_utc(request.json["ends_at"])
        room_id = int(request.json["room_id"])
    except (KeyError, ValueError):
        return error_response(400, "invalid booking")
    if ends_at <= starts_at:
        return error_response(400, "invalid time range")

    with transaction() as conn:
        clash = conn.execute(
            "SELECT 1 FROM bookings WHERE room_id = ? AND starts_at < ? AND ends_at > ?",
            (room_id, ends_at.isoformat(), starts_at.isoformat()),
        ).fetchone()
        if clash:
            return error_response(409, "room already booked")
        cursor = conn.execute(
            "INSERT INTO bookings (room_id, owner_id, starts_at, ends_at) VALUES (?, ?, ?, ?)",
            (room_id, user.id, starts_at.isoformat(), ends_at.isoformat()),
        )
        record_audit(conn, user.id, "booking.create", cursor.lastrowid)
    return json_response({"id": cursor.lastrowid}, status=201)
