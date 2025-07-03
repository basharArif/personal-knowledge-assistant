"""Query interface for retrieving documents."""

from __future__ import annotations

from .db import init_db, search


def query_documents(query: str, limit: int = 5) -> list[dict[str, str]]:
    """Search for documents matching the query string.

    Args:
        query: Free-text search query.
        limit: Maximum number of results to return.

    Returns:
        List of matching documents.

    Notes:
        If documents are stored encrypted (via ``PKA_ENC_KEY``), results are
        automatically decrypted before returning.
    """
    conn = init_db()
    return search(conn, query, limit)
