from click.testing import CliRunner
from unittest.mock import patch, MagicMock

from pka.cli import cli


def test_ingest_success(tmp_path):
    sample = tmp_path / "doc.txt"
    sample.write_text("data")
    runner = CliRunner()
    with patch("pka.cli.ingest_file") as mock_ingest:
        result = runner.invoke(cli, ["ingest", str(sample)])
        assert result.exit_code == 0
        mock_ingest.assert_called_once_with(sample)
        assert f"Ingested {sample}" in result.output


def test_ingest_error(tmp_path):
    sample = tmp_path / "doc.txt"
    sample.write_text("data")
    runner = CliRunner()
    with patch("pka.cli.ingest_file", side_effect=Exception("boom")):
        result = runner.invoke(cli, ["ingest", str(sample)])
        assert result.exit_code != 0
        assert isinstance(result.exception, Exception)


def test_search_success():
    runner = CliRunner()
    with patch("pka.cli.query_documents") as mock_query:
        mock_query.return_value = [
            {"content": "a"},
            {"content": "b"},
        ]
        result = runner.invoke(cli, ["search", "term", "--limit", "2"])
        assert result.exit_code == 0
        mock_query.assert_called_once_with("term", limit=2)
        assert result.output.strip().splitlines() == ["a", "b"]


def test_search_error():
    runner = CliRunner()
    with patch("pka.cli.query_documents", side_effect=Exception("oops")):
        result = runner.invoke(cli, ["search", "term"])
        assert result.exit_code != 0
        assert isinstance(result.exception, Exception)


def test_summarize_success(tmp_path):
    file = tmp_path / "doc.txt"
    file.write_text("text")
    runner = CliRunner()
    with patch("pka.cli.summarize_document", return_value="sum") as mock_sum:
        result = runner.invoke(cli, ["summarize", str(file), "--model", "m"])
        assert result.exit_code == 0
        mock_sum.assert_called_once_with(file, model="m")
        assert result.output.strip() == "sum"


def test_summarize_error(tmp_path):
    file = tmp_path / "doc.txt"
    file.write_text("text")
    runner = CliRunner()
    with patch("pka.cli.summarize_document", side_effect=Exception("bad")):
        result = runner.invoke(cli, ["summarize", str(file)])
        assert result.exit_code != 0
        assert isinstance(result.exception, Exception)


def test_qa_success():
    runner = CliRunner()
    with patch("pka.cli.answer_question", return_value="ans") as mock_qa:
        result = runner.invoke(cli, ["qa", "question", "--limit", "1", "--model", "m"])
        assert result.exit_code == 0
        mock_qa.assert_called_once_with("question", limit=1, model="m")
        assert result.output.strip() == "ans"


def test_qa_error():
    runner = CliRunner()
    with patch("pka.cli.answer_question", side_effect=Exception("err")):
        result = runner.invoke(cli, ["qa", "question"])
        assert result.exit_code != 0
        assert isinstance(result.exception, Exception)


def test_ask_success():
    runner = CliRunner()
    with patch("pka.cli.ask_llm", return_value="resp") as mock_ask:
        result = runner.invoke(cli, ["ask", "hi", "--model", "m"])
        assert result.exit_code == 0
        mock_ask.assert_called_once_with("hi", model="m")
        assert result.output.strip() == "resp"


def test_ask_error():
    runner = CliRunner()
    with patch("pka.cli.ask_llm", side_effect=Exception("err")):
        result = runner.invoke(cli, ["ask", "hi"])
        assert result.exit_code != 0
        assert isinstance(result.exception, Exception)


def test_export_success(tmp_path):
    dest = tmp_path / "out.json"
    runner = CliRunner()
    with patch("pka.cli.init_db") as mock_init, patch("pka.cli.export_db") as mock_export:
        conn = MagicMock()
        mock_init.return_value = conn
        result = runner.invoke(cli, ["export", str(dest)])
        assert result.exit_code == 0
        mock_init.assert_called_once_with()
        mock_export.assert_called_once_with(conn, dest)
        assert f"Exported database to {dest}" in result.output


def test_export_error(tmp_path):
    dest = tmp_path / "out.json"
    runner = CliRunner()
    with patch("pka.cli.init_db") as mock_init, patch("pka.cli.export_db", side_effect=Exception("fail")):
        mock_init.return_value = MagicMock()
        result = runner.invoke(cli, ["export", str(dest)])
        assert result.exit_code != 0
        assert isinstance(result.exception, Exception)


def test_import_success(tmp_path):
    src = tmp_path / "in.json"
    src.write_text("[]")
    runner = CliRunner()
    with patch("pka.cli.init_db") as mock_init, patch("pka.cli.import_db") as mock_import:
        conn = MagicMock()
        mock_init.return_value = conn
        result = runner.invoke(cli, ["import", str(src)])
        assert result.exit_code == 0
        mock_init.assert_called_once_with()
        mock_import.assert_called_once_with(conn, src)
        assert f"Imported database from {src}" in result.output


def test_import_error(tmp_path):
    src = tmp_path / "in.json"
    src.write_text("[]")
    runner = CliRunner()
    with patch("pka.cli.init_db") as mock_init, patch("pka.cli.import_db", side_effect=Exception("boom")):
        mock_init.return_value = MagicMock()
        result = runner.invoke(cli, ["import", str(src)])
        assert result.exit_code != 0
        assert isinstance(result.exception, Exception)


def test_backup_success(tmp_path):
    runner = CliRunner()
    with patch("pka.cli.init_db") as mock_init, patch("pka.cli.backup_db") as mock_backup:
        conn = MagicMock()
        dest = tmp_path / "b.json"
        mock_init.return_value = conn
        mock_backup.return_value = dest
        result = runner.invoke(cli, ["backup", "--dir", str(tmp_path)])
        assert result.exit_code == 0
        mock_init.assert_called_once_with()
        mock_backup.assert_called_once_with(conn, tmp_path)
        assert f"Backup created at {dest}" in result.output


def test_backup_error(tmp_path):
    runner = CliRunner()
    with patch("pka.cli.init_db") as mock_init, patch("pka.cli.backup_db", side_effect=Exception("err")):
        conn = MagicMock()
        mock_init.return_value = conn
        result = runner.invoke(cli, ["backup"])
        assert result.exit_code != 0
        assert isinstance(result.exception, Exception)
