"""Configuration management for the Personal Knowledge Assistant.

Values can be overridden by environment variables or a `.env` file.
"""

from __future__ import annotations

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()


def get_db_path() -> Path:
    """Return the path to the SQLite database."""
    default = Path.home() / ".pka" / "knowledge.db"
    return Path(os.getenv("PKA_DB_PATH", default))


def get_upload_dir() -> str:
    """Directory for temporary file uploads."""
    return os.getenv("PKA_UPLOAD_DIR", "./temp_uploads")


def is_ocr_enabled() -> bool:
    """Whether OCR should be used for images."""
    return os.getenv("PKA_OCR_ENABLED", "0") == "1"


def get_encryption_key() -> str | None:
    """Fetch the optional encryption key."""
    return os.getenv("PKA_ENC_KEY")


def get_ollama_url() -> str:
    """Return the endpoint for the local LLM."""
    return os.getenv("PKA_OLLAMA_URL", "http://localhost:11434/api/generate")
