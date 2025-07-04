import sys
from pathlib import Path

from cryptography.fernet import Fernet

from pka.ingest import ingest_file
from pka.query import query_documents
from pka import summary, qa, db, config

sys.path.append(str(Path(__file__).resolve().parents[1]))


def test_ingest_and_search(tmp_path: Path, monkeypatch):
    sample_file = tmp_path / "sample.txt"
    sample_file.write_text("hello world")
    monkeypatch.setattr(config, "get_db_path", lambda: tmp_path / "test.db")
    ingest_file(sample_file)
    results = query_documents("hello")
    assert "hello world" in results[0]["content"]


def test_summarize(monkeypatch):
    monkeypatch.setattr(summary, "ask_llm", lambda prompt, model="llama2": "sum")
    assert summary.summarize_text("text") == "sum"


def test_answer_question(tmp_path: Path, monkeypatch):
    sample_file = tmp_path / "sample.txt"
    sample_file.write_text("hello world")
    monkeypatch.setattr(config, "get_db_path", lambda: tmp_path / "test.db")
    ingest_file(sample_file)

    captured = {}

    def fake_llm(prompt: str, model: str = "llama2") -> str:
        captured["prompt"] = prompt
        return "answer"

    monkeypatch.setattr(qa, "ask_llm", fake_llm)
    resp = qa.answer_question("hello")
    assert resp == "answer"
    assert "hello world" in captured["prompt"]


def test_encrypted_storage(tmp_path: Path, monkeypatch):
    key = Fernet.generate_key().decode()
    monkeypatch.setenv("PKA_ENC_KEY", key)
    monkeypatch.setattr(config, "get_db_path", lambda: tmp_path / "enc.db")

    sample_file = tmp_path / "secret.txt"
    sample_file.write_text("top secret")
    ingest_file(sample_file)

    conn = db.init_db()
    raw = conn.execute(
        "SELECT content FROM documents WHERE path = ?",
        (str(sample_file),),
    ).fetchone()[0]
    assert raw != "top secret"

    result = query_documents("secret")[0]["content"]
    assert result == "top secret"


def test_export_import(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(config, "get_db_path", lambda: tmp_path / "db.sqlite")
    sample_file = tmp_path / "sample.txt"
    sample_file.write_text("data")
    ingest_file(sample_file)

    export_path = tmp_path / "export.json"
    conn = db.init_db()
    db.export_db(conn, export_path)

    # start new db
    new_db = tmp_path / "new.sqlite"
    monkeypatch.setattr(config, "get_db_path", lambda: new_db)
    conn2 = db.init_db()
    db.import_db(conn2, export_path)
    results = query_documents("data")
    assert results[0]["content"] == "data"
