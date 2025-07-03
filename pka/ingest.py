"""File ingestion utilities."""

from __future__ import annotations

from pathlib import Path

from PyPDF2 import PdfReader
from PIL import Image
import pytesseract

from .db import add_document, init_db


def ingest_file(path: Path) -> None:
    """Read a text, PDF, or image file and store it in the database.

    Args:
        path: File path of the document to ingest.

    Notes:
        Images are processed with OCR via Tesseract. When the ``PKA_ENC_KEY``
        environment variable is set, the document contents are transparently
        encrypted before being stored.
    """
    conn = init_db()
    ext = path.suffix.lower()
    if ext == ".pdf":
        reader = PdfReader(str(path))
        parts = [page.extract_text() or "" for page in reader.pages]
        content = "\n".join(parts)
    elif ext in {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".tif", ".tiff"}:
        image = Image.open(path)
        content = pytesseract.image_to_string(image)
    else:
        content = path.read_text(encoding="utf-8")
    add_document(conn, path, content)
