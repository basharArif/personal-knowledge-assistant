import importlib

import pka.config as config
import pka.db as db


def test_db_path_env_override(monkeypatch, tmp_path):
    new_path = tmp_path / "test.db"
    monkeypatch.setenv("PKA_DB_PATH", str(new_path))
    importlib.reload(config)
    assert config.DB_PATH == new_path


def test_ollama_url_env_override(monkeypatch):
    new_url = "http://example.com/llm"
    monkeypatch.setenv("PKA_OLLAMA_URL", new_url)
    importlib.reload(config)
    assert config.OLLAMA_URL == new_url


def test_init_db_uses_config(monkeypatch, tmp_path):
    new_path = tmp_path / "config.db"
    monkeypatch.setenv("PKA_DB_PATH", str(new_path))
    importlib.reload(config)
    importlib.reload(db)
    conn = db.init_db()
    conn.close()
    assert db.DB_PATH == new_path
    assert new_path.exists()
