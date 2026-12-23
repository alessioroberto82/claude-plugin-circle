def record_audit(conn, actor_id, action, subject_id):
    conn.execute(
        "INSERT INTO audit (actor_id, action, subject_id) VALUES (?, ?, ?)",
        (actor_id, action, subject_id),
    )
