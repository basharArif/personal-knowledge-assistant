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
    conn.execute(
        "INSERT OR REPLACE INTO documents (path, content) VALUES (?, ?)",
        (str(path), content),
    )
    conn.execute("INSERT INTO doc_index (content) VALUES (?)", (content,))
    conn.commit()


def search(conn: sqlite3.Connection, query: str, limit: int = 5) -> list[str]:
    """Search documents using full-text search."""
    cur = conn.execute("SELECT content FROM doc_index WHERE doc_index MATCH ? LIMIT ?", (query, limit))
    return [row[0] for row in cur.fetchall()]
