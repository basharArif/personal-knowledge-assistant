"""Database utilities for the Personal Knowledge Assistant."""

from __future__ import annotations

from pathlib import Path
from datetime import datetime
import sqlite3
import json

from .crypto import encrypt, decrypt
from .config import DB_PATH


def init_db(db_path: Path | str | None = None) -> sqlite3.Connection:
    """Initialize the SQLite database.

    The database includes ``documents`` for ingested files, ``doc_index`` for
    full-text search and a ``history`` table tracking actions.

    Args:
        db_path: Location of the SQLite database. If ``None``, the path from
            :data:`pka.config.DB_PATH` is used.

    Returns:
        A connection object ready for use.
    """
    if db_path is None:
        db_path = DB_PATH
    if isinstance(db_path, Path):
        db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            path TEXT UNIQUE,
            content TEXT
        );
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            action TEXT NOT NULL,
            details TEXT,
            timestamp TEXT NOT NULL
        );
        """
    )
    conn.execute("CREATE VIRTUAL TABLE IF NOT EXISTS doc_index USING fts5(content)")
    conn.commit()
    return conn


def add_document(conn: sqlite3.Connection, path: Path, content: str) -> None:
    """Add or update a document in the database."""
    enc_content = encrypt(content)
    cur = conn.execute(
        "INSERT OR REPLACE INTO documents (path, content) VALUES (?, ?)",
        (str(path), enc_content),
    )
    doc_id = cur.lastrowid
    conn.execute(
        "INSERT OR REPLACE INTO doc_index(rowid, content) VALUES (?, ?)",
        (doc_id, content),
    )
    conn.commit()


def search(conn: sqlite3.Connection, query: str, limit: int = 5) -> list[dict[str, str]]:
    """Search indexed documents using FTS5."""
    cur = conn.execute(
        """
        SELECT documents.path, documents.content
        FROM doc_index
        JOIN documents ON doc_index.rowid = documents.id
        WHERE doc_index MATCH ?
        LIMIT ?
        """,
        (query, limit),
    )
    rows = cur.fetchall()
    return [{"path": row[0], "content": decrypt(row[1])} for row in rows]


def export_db(conn: sqlite3.Connection, export_path: Path) -> None:
    """Export the database contents to ``export_path`` in JSON format."""
    rows = conn.execute("SELECT path, content FROM documents").fetchall()
    data = [{"path": row[0], "content": row[1]} for row in rows]
    export_path.write_text(json.dumps(data), encoding="utf-8")


def import_db(conn: sqlite3.Connection, import_path: Path) -> None:
    """Import data from ``import_path`` produced by :func:`export_db`."""
    records = json.loads(import_path.read_text(encoding="utf-8"))
    for rec in records:
        add_document(conn, Path(rec["path"]), decrypt(rec["content"]))


def log_action(conn: sqlite3.Connection | None, action: str, details: str) -> None:
    """Record an action in the history table.

    Args:
        conn: Existing database connection or ``None`` to open a new one.
        action: Short action label such as ``"ingest"`` or ``"query"``.
        details: Additional information about the action.
    """
    needs_close = conn is None
    if conn is None:
        conn = init_db()
    conn.execute(
        "INSERT INTO history(action, details, timestamp) VALUES (?, ?, ?)",
        (action, details, datetime.utcnow().isoformat()),
    )
    conn.commit()
    if needs_close:
        conn.close()


def get_recent_actions(conn: sqlite3.Connection | None, limit: int = 10) -> list[dict[str, str]]:
    """Retrieve recent actions from the history table."""
    needs_close = conn is None
    if conn is None:
        conn = init_db()
    cur = conn.execute(
        "SELECT action, details, timestamp FROM history ORDER BY timestamp DESC LIMIT ?",
        (limit,),
    )
    rows = cur.fetchall()
    result = [{"action": row[0], "details": row[1], "timestamp": row[2]} for row in rows]
    if needs_close:
        conn.close()
    return result
