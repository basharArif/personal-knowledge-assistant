from pathlib import Path
import sys


sys.path.append(str(Path(__file__).resolve().parents[1]))

from pka.ingest import ingest_file
from pka.query import query_documents
from pka import summary, qa, db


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
