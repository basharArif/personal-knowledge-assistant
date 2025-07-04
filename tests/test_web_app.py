import os
from io import BytesIO
from unittest.mock import MagicMock, patch

import pytest

from web.app import app


@pytest.fixture()
def client():
    app.config["TESTING"] = True
    app.config["UPLOAD_FOLDER"] = "./test_temp_uploads"
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    with app.test_client() as client:
        yield client
    for f in os.listdir(app.config["UPLOAD_FOLDER"]):
        os.remove(os.path.join(app.config["UPLOAD_FOLDER"], f))
    os.rmdir(app.config["UPLOAD_FOLDER"])


@patch("web.app.ingest_file")
def test_ingest_success(mock_ingest, client):
    data = {"file": (BytesIO(b"content"), "test.txt")}
    resp = client.post(
        "/ingest",
        data=data,
        content_type="multipart/form-data",
        follow_redirects=True,
    )
    assert b"File test.txt ingested successfully!" in resp.data
    mock_ingest.assert_called_once()


@patch("web.app.ingest_file")
def test_ingest_invalid_file(mock_ingest, client):
    data = {"file": (BytesIO(b"content"), "malware.exe")}
    resp = client.post(
        "/ingest",
        data=data,
        content_type="multipart/form-data",
        follow_redirects=True,
    )
    assert b"Unsupported file type" in resp.data
    mock_ingest.assert_not_called()


@patch("web.app.ingest_file")
def test_ingest_no_file(mock_ingest, client):
    resp = client.post(
        "/ingest",
        data={},
        content_type="multipart/form-data",
        follow_redirects=True,
    )
    assert b"No file part" in resp.data
    mock_ingest.assert_not_called()


@patch("web.app.ingest_file", side_effect=Exception("boom"))
def test_ingest_error(mock_ingest, client):
    data = {"file": (BytesIO(b"content"), "test.txt")}
    resp = client.post(
        "/ingest",
        data=data,
        content_type="multipart/form-data",
        follow_redirects=True,
    )
    assert b"Error ingesting file test.txt" in resp.data
    mock_ingest.assert_called_once()


@patch("web.app.query_documents")
def test_query_success(mock_query, client):
    mock_query.return_value = [{"path": "doc1", "content": "stuff"}]
    resp = client.post("/query", data={"query": "hi"}, follow_redirects=True)
    assert b"Query Results:" in resp.data
    mock_query.assert_called_once_with("hi")


@patch("web.app.query_documents", side_effect=Exception("fail"))
def test_query_error(mock_query, client):
    resp = client.post("/query", data={"query": "hi"}, follow_redirects=True)
    assert b"Error querying documents" in resp.data
    mock_query.assert_called_once_with("hi")


@patch("web.app.summarize_text")
def test_summarize_success(mock_sum, client):
    mock_sum.return_value = "summary"
    resp = client.post(
        "/summarize",
        data={"text_to_summarize": "txt"},
        follow_redirects=True,
    )
    assert b"Summary: summary" in resp.data
    mock_sum.assert_called_once_with("txt", model="llama2")


@patch("pka.summary.summarize_text", side_effect=Exception("err"))
def test_summarize_error(mock_sum, client):
    resp = client.post(
        "/summarize",
        data={"text_to_summarize": "txt"},
        follow_redirects=True,
    )
    assert b"Error summarizing text" in resp.data


@patch("web.app.answer_question")
def test_answer_success(mock_ans, client):
    mock_ans.return_value = "answer"
    resp = client.post(
        "/answer",
        data={"question": "?"},
        follow_redirects=True,
    )
    assert b"Answer: answer" in resp.data
    mock_ans.assert_called_once_with("?", model="llama2")


@patch("pka.qa.answer_question", side_effect=Exception("bad"))
def test_answer_error(mock_ans, client):
    resp = client.post(
        "/answer",
        data={"question": "?"},
        follow_redirects=True,
    )
    assert b"Error answering question" in resp.data


@patch("web.app.generate_content")
def test_generate_success(mock_gen, client):
    mock_gen.return_value = "gen"
    resp = client.post(
        "/generate",
        data={"prompt": "p"},
        follow_redirects=True,
    )
    assert b"Generated Content: gen" in resp.data
    mock_gen.assert_called_once_with("p", query=None, model="llama2")


@patch("web.app.generate_content", side_effect=Exception("err"))
def test_generate_error(mock_gen, client):
    resp = client.post(
        "/generate",
        data={"prompt": "p"},
        follow_redirects=True,
    )
    assert b"Error generating content" in resp.data
    mock_gen.assert_called_once_with("p", query=None, model="llama2")


def test_settings_success(client):
    resp = client.post(
        "/settings",
        data={"llm_model": "gemma"},
        follow_redirects=True,
    )
    assert b"LLM model set to gemma" in resp.data


@patch("web.app.export_db")
@patch("web.app.init_db")
def test_export_success(mock_init, mock_export, client):
    mock_conn = MagicMock()
    mock_init.return_value = mock_conn
    resp = client.get("/export", follow_redirects=True)
    assert b"Database exported successfully" in resp.data
    mock_init.assert_called_once()
    mock_export.assert_called_once()


@patch("web.app.export_db", side_effect=Exception("oops"))
@patch("web.app.init_db")
def test_export_error(mock_init, mock_export, client):
    mock_conn = MagicMock()
    mock_init.return_value = mock_conn
    resp = client.get("/export", follow_redirects=True)
    assert b"Error exporting database" in resp.data
    mock_init.assert_called_once()
    mock_export.assert_called_once()


@patch("web.app.import_db")
@patch("web.app.init_db")
def test_import_success(mock_init, mock_import, client):
    mock_conn = MagicMock()
    mock_init.return_value = mock_conn
    data = {"file": (BytesIO(b"{}"), "import.json")}
    resp = client.post(
        "/import",
        data=data,
        content_type="multipart/form-data",
        follow_redirects=True,
    )
    assert b"Database imported successfully" in resp.data
    mock_init.assert_called_once()
    mock_import.assert_called_once()


@patch("web.app.import_db", side_effect=Exception("boom"))
@patch("web.app.init_db")
def test_import_error(mock_init, mock_import, client):
    mock_conn = MagicMock()
    mock_init.return_value = mock_conn
    data = {"file": (BytesIO(b"{}"), "import.json")}
    resp = client.post(
        "/import",
        data=data,
        content_type="multipart/form-data",
        follow_redirects=True,
    )
    assert b"Error importing database" in resp.data
    mock_init.assert_called_once()
    mock_import.assert_called_once()


@patch("web.app.import_db")
@patch("web.app.init_db")
def test_import_invalid_file_type(mock_init, mock_import, client):
    mock_conn = MagicMock()
    mock_init.return_value = mock_conn
    data = {"file": (BytesIO(b"{}"), "data.txt")}
    resp = client.post(
        "/import",
        data=data,
        content_type="multipart/form-data",
        follow_redirects=True,
    )
    assert b"Unsupported file type" in resp.data
    mock_import.assert_not_called()
