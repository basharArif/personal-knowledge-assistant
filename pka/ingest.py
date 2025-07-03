"""File ingestion utilities."""

from __future__ import annotations

from pathlib import Path


from .db import add_document, init_db


def ingest_file(path: Path) -> None:

    add_document(conn, path, content)
