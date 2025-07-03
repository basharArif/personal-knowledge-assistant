from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parents[1]))

from pka.ingest import ingest_file
from pka.query import query_documents


def test_ingest_and_search(tmp_path: Path, monkeypatch):
    sample_file = tmp_path / "sample.txt"
    sample_file.write_text("hello world")
    from pka import db

    monkeypatch.setattr(db, "DB_PATH", tmp_path / "test.db")
    ingest_file(sample_file)
    results = query_documents("hello")
    assert "hello world" in results[0]
