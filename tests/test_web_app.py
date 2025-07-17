import os
from io import BytesIO
from unittest.mock import MagicMock, patch
from pathlib import Path

import pytest
from flask import get_flashed_messages, session

from web.app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    app.config["UPLOAD_FOLDER"] = "./test_temp_uploads"
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    with app.test_client() as client:
        yield client
    # Clean up after tests
    if os.path.exists(app.config["UPLOAD_FOLDER"]):
        for f in os.listdir(app.config["UPLOAD_FOLDER"]):
            os.remove(os.path.join(app.config["UPLOAD_FOLDER"], f))
        os.rmdir(app.config["UPLOAD_FOLDER"])


def get_flashes(client):
    """Retrieve flashed messages from the test client."""
    with client.session_transaction() as sess:
        flashes = sess.get("_flashes", [])
        sess["_flashes"] = []
    with app.test_request_context():
        session["_flashes"] = flashes
        return get_flashed_messages()


@patch("web.app.ingest_file")
def test_ingest_route_success(mock_ingest_file, client):
    data = {"file": (BytesIO(b"test content"), "test.txt")}
    response = client.post("/ingest", data=data, content_type="multipart/form-data")
    assert response.status_code == 302  # Redirect
    mock_ingest_file.assert_called_once()
    assert get_flashes(client) == ["File test.txt ingested successfully!"]


@patch("web.app.ingest_file")
def test_ingest_route_no_file(mock_ingest_file, client):
    response = client.post("/ingest", data={}, content_type="multipart/form-data")
    assert response.status_code == 302
    mock_ingest_file.assert_not_called()
    assert get_flashes(client) == ["No file part"]


@patch("web.app.ingest_file", side_effect=Exception("Ingestion error"))
def test_ingest_route_error(mock_ingest_file, client):
    data = {"file": (BytesIO(b"test content"), "test.txt")}
    response = client.post("/ingest", data=data, content_type="multipart/form-data")
    assert response.status_code == 302
    mock_ingest_file.assert_called_once()
    assert get_flashes(client) == ["Error ingesting file test.txt: Ingestion error"]


@patch("web.app.query_documents")
def test_query_route_success(mock_query_documents, client):
    mock_query_documents.return_value = [{"path": "doc1.txt", "content": "test content"}]
    response = client.post("/query", data={"query": "test query"})
    assert response.status_code == 302
    mock_query_documents.assert_called_once_with("test query")
    assert get_flashes(client) == [
        "Query Results:",
        "Path: doc1.txt\nContent: test content",
    ]


@patch("web.app.query_documents")
def test_query_route_error(mock_query_documents, client):
    response = client.post("/query", data={"query": "test query"})
    assert response.status_code == 302
    mock_query_documents.assert_called_once_with("test query")
    assert get_flashes(client) == ["Query Results:"]


@patch("web.app.summarize_text")
def test_summarize_route_success(mock_summarize_text, client):
    mock_summarize_text.return_value = "Summary of text."
    response = client.post("/summarize", data={"text_to_summarize": "some text"})
    assert response.status_code == 302
    mock_summarize_text.assert_called_once_with("some text", model="llama2")
    assert get_flashes(client) == ["Summary: Summary of text."]


@patch("web.app.summarize_text", side_effect=Exception("Summarize error"))
def test_summarize_route_error(mock_summarize_text, client):
    response = client.post("/summarize", data={"text_to_summarize": "some text"})
    assert response.status_code == 302
    assert get_flashes(client) == ["Error summarizing text: Summarize error"]


@patch("web.app.answer_question")
def test_answer_route_success(mock_answer_question, client):
    mock_answer_question.return_value = "Answer to question."
    response = client.post("/answer", data={"question": "what is this?"})
    assert response.status_code == 302
    mock_answer_question.assert_called_once_with("what is this?", model="llama2")
    assert get_flashes(client) == ["Answer: Answer to question."]


@patch("web.app.answer_question", side_effect=Exception("Answer error"))
def test_answer_route_error(mock_answer_question, client):
    response = client.post("/answer", data={"question": "what is this?"})
    assert response.status_code == 302
    assert get_flashes(client) == ["Error answering question: Answer error"]


@patch("web.app.generate_content")
def test_generate_route_success(mock_generate_content, client):
    mock_generate_content.return_value = "Generated content."
    response = client.post("/generate", data={"prompt": "write something"})
    assert response.status_code == 302
    mock_generate_content.assert_called_once_with("write something", query=None, model="llama2")
    assert get_flashes(client) == ["Generated Content: Generated content."]


@patch("web.app.generate_content")
def test_generate_route_with_query_success(mock_generate_content, client):
    mock_generate_content.return_value = "Generated content with query."
    response = client.post("/generate", data={"prompt": "write something", "query": "some data"})
    assert response.status_code == 302
    mock_generate_content.assert_called_once_with("write something", query="some data", model="llama2")
    assert get_flashes(client) == ["Generated Content: Generated content with query."]


@patch("web.app.generate_content", side_effect=Exception("Generate error"))
def test_generate_route_error(mock_generate_content, client):
    response = client.post("/generate", data={"prompt": "write something"})
    assert response.status_code == 302
    mock_generate_content.assert_called_once_with("write something", query=None, model="llama2")
    assert get_flashes(client) == ["Error generating content: Generate error"]


@patch("web.app.update_settings")
def test_settings_route_success(mock_update_settings, client):
    response = client.post(
        "/settings",
        data={"llm_model": "gemma", "db_path": "/tmp/db.sqlite", "backup_enabled": "on"},
    )
    assert response.status_code == 302
    mock_update_settings.assert_called_once_with(db_path="/tmp/db.sqlite", backup_enabled=True)
    assert get_flashes(client) == ["LLM model set to gemma", "Settings updated"]


@patch("web.app.export_db")
@patch("web.app.init_db")
def test_export_route_success(mock_init_db, mock_export_db, client):
    mock_conn = MagicMock()
    mock_init_db.return_value = mock_conn

    def _write(conn, path):
        abs_path = Path(app.root_path) / Path(path)
        abs_path.parent.mkdir(parents=True, exist_ok=True)
        abs_path.write_text('{"ok": true}', encoding="utf-8")

    mock_export_db.side_effect = _write
    response = client.get("/export")
    assert response.status_code == 200
    assert response.data == b'{"ok": true}'
    assert get_flashes(client) == ["Database exported successfully!"]
    mock_init_db.assert_called_once()
    mock_export_db.assert_called_once()


@patch("web.app.export_db", side_effect=Exception("Export error"))
@patch("web.app.init_db")
def test_export_route_error(mock_init_db, mock_export_db, client):
    mock_conn = MagicMock()
    mock_init_db.return_value = mock_conn
    response = client.get("/export")
    assert response.status_code == 302  # Redirect on error
    mock_init_db.assert_called_once()
    mock_export_db.assert_called_once()
    assert get_flashes(client) == ["Error exporting database: Export error"]


@patch("web.app.import_db")
@patch("web.app.init_db")
def test_import_route_success(mock_init_db, mock_import_db, client):
    mock_conn = MagicMock()
    mock_init_db.return_value = mock_conn
    data = {"file": (BytesIO(b"{}"), "import.json")}
    response = client.post("/import", data=data, content_type="multipart/form-data")
    assert response.status_code == 302
    mock_init_db.assert_called_once()
    mock_import_db.assert_called_once()
    assert get_flashes(client) == ["Database imported successfully from import.json!"]


@patch("web.app.import_db", side_effect=Exception("Import error"))
@patch("web.app.init_db")
def test_import_route_error(mock_init_db, mock_import_db, client):
    mock_conn = MagicMock()
    mock_init_db.return_value = mock_conn
    data = {"file": (BytesIO(b"{}"), "import.json")}
    response = client.post("/import", data=data, content_type="multipart/form-data")
    assert response.status_code == 302
    mock_init_db.assert_called_once()
    mock_import_db.assert_called_once()
    assert get_flashes(client) == ["Error importing database from import.json: Import error"]


@patch("web.app.log_action")
@patch("web.app.ingest_file")
def test_ingest_route_logs_history(mock_ingest_file, mock_log_action, client):
    data = {"file": (BytesIO(b"data"), "doc.txt")}
    client.post("/ingest", data=data, content_type="multipart/form-data")
    mock_log_action.assert_called_once_with(None, "ingest", "doc.txt")


@patch("web.app.get_recent_actions")
def test_dashboard_route(mock_get_recent_actions, client):
    mock_get_recent_actions.return_value = [{"action": "ingest", "details": "a.txt", "timestamp": "t"}]
    response = client.get("/dashboard")
    assert response.status_code == 200
    assert b"ingest" in response.data
