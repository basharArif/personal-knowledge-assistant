"""Query interface for retrieving documents."""

from __future__ import annotations

from .db import init_db, search


def query_documents(query: str, limit: int = 5) -> list[dict[str, str]]:
    """Search for documents matching the query string."""
    conn = init_db()
    return search(conn, query, limit)
