"""Configuration for PKA loaded from environment variables."""

from __future__ import annotations

import os
from pathlib import Path
import json

# Default path for the SQLite database
DB_PATH = Path(os.environ.get("PKA_DB_PATH", Path.home() / ".pka" / "knowledge.db"))

CONFIG_FILE = Path(os.environ.get("PKA_CONFIG_FILE", Path.home() / ".pka" / "config.json"))
CONFIG = {}
if CONFIG_FILE.exists():
    CONFIG = json.loads(CONFIG_FILE.read_text())

# Endpoint for the local LLM
OLLAMA_URL = os.environ.get("PKA_OLLAMA_URL", "http://localhost:11434/api/generate")

# Backup settings
BACKUP_DIR = Path(os.environ.get("PKA_BACKUP_DIR", CONFIG.get("backup_dir", Path.home() / ".pka" / "backups")))
BACKUP_INTERVAL = os.environ.get("PKA_BACKUP_INTERVAL", CONFIG.get("backup_interval", "daily"))
