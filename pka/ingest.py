"""File ingestion utilities."""

from __future__ import annotations

from pathlib import Path

from PyPDF2 import PdfReader

from .db import add_document, init_db


def ingest_file(path: Path) -> None:
    """Read a text or PDF file and store it in the database.

    Args:
        path: File path of the document to ingest.

    Notes:
        When the ``PKA_ENC_KEY`` environment variable is set, the document
        contents are transparently encrypted before being stored.
    """
    conn = init_db()
    if path.suffix.lower() == ".pdf":
        reader = PdfReader(str(path))
        parts = [page.extract_text() or "" for page in reader.pages]
        content = "\n".join(parts)
    else:
        content = path.read_text(encoding="utf-8")
    add_document(conn, path, content)
