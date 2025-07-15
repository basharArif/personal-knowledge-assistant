"""Database utilities for the Personal Knowledge Assistant."""

from __future__ import annotations

from pathlib import Path
import sqlite3
import json

from .crypto import encrypt, decrypt
import datetime

from .config import DB_PATH, BACKUP_DIR


def init_db(db_path: Path | str | None = None) -> sqlite3.Connection:
    """Initialize the SQLite database with FTS5 table.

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


def backup_db(conn: sqlite3.Connection, backup_dir: Path | str | None = None) -> Path:
    """Create a timestamped JSON backup of the database.

    Args:
        conn: Active SQLite connection.
        backup_dir: Directory to store the backup file. Uses
            :data:`pka.config.BACKUP_DIR` when ``None``.

    Returns:
        Path to the created backup file.
    """
    if backup_dir is None:
        backup_dir = BACKUP_DIR
    backup_dir = Path(backup_dir)
    backup_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    dest = backup_dir / f"backup_{ts}.json"
    export_db(conn, dest)
    return dest
