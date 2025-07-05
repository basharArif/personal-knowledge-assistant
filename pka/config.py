"""Configuration for PKA loaded from environment variables."""

from __future__ import annotations

import os
from pathlib import Path

# Default path for the SQLite database
DB_PATH = Path(os.environ.get("PKA_DB_PATH", Path.home() / ".pka" / "knowledge.db"))

# Endpoint for the local LLM
OLLAMA_URL = os.environ.get("PKA_OLLAMA_URL", "http://localhost:11434/api/generate")
