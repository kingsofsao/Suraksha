"""SQLite persistence. Chosen over Postgres/SQLAlchemy for the MVP so the app
runs with zero extra services (no Docker/Postgres daemon needed); the schema
is simple enough that swapping in SQLAlchemy+Postgres later only touches this
one file."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS emails (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source TEXT NOT NULL,
    sender TEXT NOT NULL,
    subject TEXT NOT NULL,
    body TEXT NOT NULL,
    received_at TEXT NOT NULL,
    label TEXT NOT NULL,
    label_confidence REAL NOT NULL,
    risk_score INTEGER NOT NULL,
    risk_level TEXT NOT NULL,
    urgency TEXT NOT NULL,
    urgency_confidence REAL NOT NULL,
    reasons TEXT NOT NULL,
    indicators TEXT NOT NULL,
    recommended_action TEXT NOT NULL,
    notification_action TEXT NOT NULL,
    notification_reason TEXT NOT NULL,
    user_feedback TEXT,
    created_at TEXT NOT NULL
);
"""


def get_connection(db_path: str = "mailguard.db") -> sqlite3.Connection:
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA)
    conn.commit()
