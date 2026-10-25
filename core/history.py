import os
import sqlite3
from datetime import datetime

DB_PATH = os.path.join("data", "history.db")


def _connect():
    os.makedirs("data", exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            text TEXT NOT NULL,
            letter_count INTEGER NOT NULL DEFAULT 0
        )
        """
    )
    conn.commit()
    return conn


def save_session(text):
    text = (text or "").strip()
    if not text:
        return None
    conn = _connect()
    conn.execute(
        "INSERT INTO sessions (created_at, text, letter_count) VALUES (?, ?, ?)",
        (
            datetime.now().isoformat(timespec="seconds"),
            text,
            len([c for c in text if c.isalpha()]),
        ),
    )
    conn.commit()
    row_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
    conn.close()
    return row_id


def list_sessions():
    conn = _connect()
    rows = conn.execute(
        "SELECT id, created_at, text, letter_count FROM sessions ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def delete_session(session_id):
    conn = _connect()
    conn.execute("DELETE FROM sessions WHERE id = ?", (session_id,))
    conn.commit()
    conn.close()


def session_count():
    conn = _connect()
    n = conn.execute("SELECT COUNT(*) FROM sessions").fetchone()[0]
    conn.close()
    return int(n)
