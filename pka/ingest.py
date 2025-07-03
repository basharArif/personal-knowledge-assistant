"""File ingestion utilities."""

from __future__ import annotations

from pathlib import Path

from .db import add_document, init_db


def ingest_file(path: Path) -> None:
    """Read ``path`` and store its contents in the knowledge base."""
    conn = init_db()
    content = path.read_text(encoding="utf-8")
    add_document(conn, path, content)
