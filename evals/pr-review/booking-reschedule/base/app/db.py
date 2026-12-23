import sqlite3
import threading
from contextlib import contextmanager

_local = threading.local()


def connect():
    if not hasattr(_local, "conn"):
        _local.conn = sqlite3.connect("bookings.db", isolation_level=None)
        _local.conn.row_factory = sqlite3.Row
    return _local.conn


@contextmanager
def transaction():
    conn = connect()
    conn.execute("BEGIN IMMEDIATE")
    try:
        yield conn
    except Exception:
        conn.execute("ROLLBACK")
        raise
    conn.execute("COMMIT")
