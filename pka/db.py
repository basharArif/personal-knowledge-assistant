"""Database utilities for the Personal Knowledge Assistant."""

from __future__ import annotations


DB_PATH = Path.home() / ".pka" / "knowledge.db"


def init_db(db_path: Path = DB_PATH) -> sqlite3.Connection:
    """Initialize the SQLite database with FTS5 table.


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

    )
    conn.commit()


def search(conn: sqlite3.Connection, query: str, limit: int = 5) -> list[dict[str, str]]:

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

