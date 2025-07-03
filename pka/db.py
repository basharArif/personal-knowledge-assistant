"""Database utilities for the Personal Knowledge Assistant."""

from __future__ import annotations

from pathlib import Path
import sqlite3

from .crypto import encrypt, decrypt

DB_PATH = Path.home() / ".pka" / "knowledge.db"


def init_db(db_path: Path | None = None) -> sqlite3.Connection:
    """Initialize the SQLite database with FTS5 table.

    Args:
        db_path: Location of the SQLite database.

    Returns:
        A connection object ready for use.
    """
    if db_path is None:
        db_path = DB_PATH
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
