from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import json
import threading

from . import config, db
from .db import export_db, init_db


SETTINGS_FILE = Path.home() / ".pka" / "settings.json"
_BACKUP_TIMER: threading.Timer | None = None


@dataclass
class Settings:
    """Application settings persisted to :data:`SETTINGS_FILE`."""

    db_path: Path = config.DB_PATH
    backup_enabled: bool = False
    backup_dir: Path = Path.home() / ".pka" / "backups"


def load_settings() -> Settings:
    """Load settings from :data:`SETTINGS_FILE`, creating defaults if missing."""
    if SETTINGS_FILE.exists():
        data = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
        return Settings(
            db_path=Path(data.get("db_path", str(config.DB_PATH))),
            backup_enabled=data.get("backup_enabled", False),
            backup_dir=Path(data.get("backup_dir", str(Path.home() / ".pka" / "backups"))),
        )
    SETTINGS_FILE.parent.mkdir(parents=True, exist_ok=True)
    default = Settings()
    save_settings(default)
    return default


def save_settings(settings: Settings) -> None:
    """Persist ``settings`` to :data:`SETTINGS_FILE`."""
    SETTINGS_FILE.write_text(
        json.dumps(
            {
                "db_path": str(settings.db_path),
                "backup_enabled": settings.backup_enabled,
                "backup_dir": str(settings.backup_dir),
            }
        ),
        encoding="utf-8",
    )


def _backup_task() -> None:
    settings = load_settings()
    if settings.backup_enabled:
        conn = init_db(settings.db_path)
        settings.backup_dir.mkdir(parents=True, exist_ok=True)
        export_db(conn, settings.backup_dir / "backup.json")


def schedule_backups(settings: Settings) -> None:
    """Start or stop the backup timer based on ``settings``."""
    global _BACKUP_TIMER
    if _BACKUP_TIMER:
        _BACKUP_TIMER.cancel()
        _BACKUP_TIMER = None
    if settings.backup_enabled:
        _BACKUP_TIMER = threading.Timer(24 * 60 * 60, _backup_task)
        _BACKUP_TIMER.daemon = True
        _BACKUP_TIMER.start()


def update_settings(*, db_path: Path | str | None = None, backup_enabled: bool | None = None) -> Settings:
    """Update settings and propagate changes to configuration."""
    settings = load_settings()
    if db_path is not None:
        settings.db_path = Path(db_path)
        config.DB_PATH = settings.db_path
        db.DB_PATH = settings.db_path
    if backup_enabled is not None:
        settings.backup_enabled = backup_enabled
    save_settings(settings)
    schedule_backups(settings)
    return settings
