from pathlib import Path
import os
import sys
import shutil
import pytest
from PIL import Image, ImageDraw

sys.path.append(str(Path(__file__).resolve().parents[1]))

from pka.ingest import ingest_file
from pka.query import query_documents
from pka import summary, qa, db
from cryptography.fernet import Fernet


def test_ingest_and_search(tmp_path: Path, monkeypatch):
    sample_file = tmp_path / "sample.txt"
    sample_file.write_text("hello world")
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "test.db")
    ingest_file(sample_file)
    results = query_documents("hello")
    assert "hello world" in results[0]["content"]


def test_summarize(monkeypatch):
    monkeypatch.setattr(summary, "ask_llm", lambda prompt, model="llama2": "sum")
    assert summary.summarize_text("text") == "sum"


def test_answer_question(tmp_path: Path, monkeypatch):
    sample_file = tmp_path / "sample.txt"
    sample_file.write_text("hello world")
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "test.db")
    ingest_file(sample_file)

    captured = {}

    def fake_llm(prompt: str, model: str = "llama2") -> str:
        captured["prompt"] = prompt
        return "answer"

    monkeypatch.setattr(qa, "ask_llm", fake_llm)
    resp = qa.answer_question("hello")
    assert resp == "answer"
    assert "hello world" in captured["prompt"]


def test_export_import(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "test.db")
    sample = tmp_path / "sample.txt"
    sample.write_text("hello world")
    ingest_file(sample)

    export_path = tmp_path / "export.json"
    conn = db.init_db()
    db.export_db(conn, export_path)

    # reset db
    conn.close()
    db_file = tmp_path / "test.db"
    if db_file.exists():
        db_file.unlink()
    conn = db.init_db()
    db.import_db(conn, export_path)

    results = query_documents("hello")
    assert results and results[0]["content"] == "hello world"


def test_encrypted_storage(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "test.db")
    key = os.environ.get("PKA_ENC_KEY")
    monkeypatch.setenv("PKA_ENC_KEY", Fernet.generate_key().decode())

    sample = tmp_path / "secret.txt"
    sample.write_text("secret data")
    ingest_file(sample)

    results = query_documents("secret")
    assert results[0]["content"] == "secret data"
    conn = db.init_db()
    stored = conn.execute("SELECT content FROM documents").fetchone()[0]
    assert stored != "secret data"
    if key is None:
        monkeypatch.delenv("PKA_ENC_KEY")
    else:
        monkeypatch.setenv("PKA_ENC_KEY", key)


def test_ingest_image(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "test.db")

    if shutil.which("tesseract") is None:
        pytest.skip("tesseract executable not found")

    img_path = tmp_path / "img.png"
    # create simple image with text 'hello'
    img = Image.new("RGB", (100, 30), color="white")
    d = ImageDraw.Draw(img)
    d.text((10, 10), "hello", fill="black")
    img.save(img_path)

    ingest_file(img_path)
    results = query_documents("hello")
    assert results and "hello" in results[0]["content"].lower()
