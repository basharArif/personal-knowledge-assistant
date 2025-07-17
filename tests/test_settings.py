import json
import importlib

import pka.settings as settings
import pka.config as config
import pka.db as db


def test_update_settings_persists(monkeypatch, tmp_path):
    settings_file = tmp_path / "settings.json"
    monkeypatch.setattr(settings, "SETTINGS_FILE", settings_file, raising=False)
    monkeypatch.setattr(settings, "schedule_backups", lambda s: None, raising=False)
    importlib.reload(settings)
    monkeypatch.setattr(settings, "SETTINGS_FILE", settings_file, raising=False)
    monkeypatch.setattr(settings, "schedule_backups", lambda s: None, raising=False)

    new_db = tmp_path / "new.db"
    settings.update_settings(db_path=new_db, backup_enabled=True)

    stored = json.loads(settings_file.read_text(encoding="utf-8"))
    assert stored["db_path"] == str(new_db)
    assert stored["backup_enabled"] is True
    assert config.DB_PATH == new_db

    conn = db.init_db()
    conn.close()
    assert new_db.exists()
