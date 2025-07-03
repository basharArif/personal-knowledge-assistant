"""Database utilities for the Personal Knowledge Assistant."""

from __future__ import annotations

import sqlite3
from pathlib import Path

DB_PATH = Path.home() / ".pka" / "knowledge.db"


def init_db(db_path: Path = DB_PATH) -> sqlite3.Connection:
    """Initialize the SQLite database with FTS5 table.

    Parameters
    ----------
    db_path: Path, optional
        Location of the database file.
    """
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
    """Insert a document and index its content."""
    cur = conn.execute(
        "INSERT OR REPLACE INTO documents (path, content) VALUES (?, ?)",
        (str(path), content),
    )
    doc_id = cur.lastrowid
    if doc_id == 0:
        doc_id = conn.execute(
            "SELECT id FROM documents WHERE path = ?", (str(path),)
        ).fetchone()[0]
    conn.execute("DELETE FROM doc_index WHERE rowid = ?", (doc_id,))
    conn.execute(
        "INSERT INTO doc_index(rowid, content) VALUES (?, ?)", (doc_id, content)
    )
    conn.commit()


def search(conn: sqlite3.Connection, query: str, limit: int = 5) -> list[dict[str, str]]:
    """Search documents using full-text search."""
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
    return [
        {"path": row[0], "content": row[1]} for row in cur.fetchall()
    ]
