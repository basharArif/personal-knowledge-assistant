"""File ingestion utilities."""

from __future__ import annotations

from pathlib import Path
import logging
import PyPDF2
from PIL import Image
import pytesseract

from .db import add_document, init_db
from .exceptions import PKAFileError, PKADatabaseError

logger = logging.getLogger(__name__)


def _get_file_content(path: Path) -> str:
    """Extract content from supported file types.

    Image files include basic metadata and, when available, text extracted
    using ``pytesseract``.
    """
    if path.suffix.lower() == ".pdf":
        try:
            with open(path, "rb") as f:
                reader = PyPDF2.PdfReader(f)
                content = "".join(filter(None, (page.extract_text() for page in reader.pages)))
            return content
        except Exception as e:
            raise PKAFileError(f"Failed to read PDF file {path}: {e}") from e
    elif path.suffix.lower() in [".png", ".jpg", ".jpeg", ".gif", ".bmp"]:
        try:
            with Image.open(path) as img:
                metadata = f"Image file: {path.name}, Format: {img.format}, Size: {img.size}"
                try:
                    text = pytesseract.image_to_string(img).strip()
                except Exception as ocr_err:  # pragma: no cover - log only
                    logger.warning(f"OCR failed for {path}: {ocr_err}")
                    text = ""
                return f"{metadata}\n{text}" if text else metadata
        except Exception as e:
            raise PKAFileError(f"Failed to read image file {path}: {e}") from e
    else:
        try:
            return path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as e:
            raise PKAFileError(f"Failed to read text file {path}: {e}") from e


def ingest_file(path: Path) -> None:
    """Read ``path`` and store its contents in the knowledge base."""
    try:
        conn = init_db()
    except PKADatabaseError as e:
        logger.error(f"Failed to initialize database for ingestion: {e}")
        raise

    try:
        content = _get_file_content(path)
    except PKAFileError as e:
        logger.error(f"Failed to get content from file {path}: {e}")
        raise

    if not content:
        logger.warning(f"File {path} is empty or has no extractable content, " "skipping ingestion.")
        return

    try:
        add_document(conn, path, content)
    except PKADatabaseError as e:
        logger.error(f"Failed to add document {path} to database: {e}")
        raise
