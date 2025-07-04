"""Query interface for retrieving documents."""

from __future__ import annotations

import logging

from .db import init_db, search
from .exceptions import PKADatabaseError

logger = logging.getLogger(__name__)


def query_documents(query: str, limit: int = 5) -> list[dict[str, str]]:
    try:
        conn = init_db()
    except PKADatabaseError as e:
        logger.error(f"Failed to initialize database for query: {e}")
        raise

    try:
        return search(conn, query, limit)
    except PKADatabaseError as e:
        logger.error(f"Failed to search database with query '{query}': {e}")
        raise
