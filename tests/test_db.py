from unittest.mock import patch
from pathlib import Path
import pytest
import json

from pka.db import (
    init_db,
    add_document,
    search,
    export_db,
    import_db,
    log_action,
    get_recent_actions,
)


# Mock encrypt and decrypt functions globally for isolated testing
@patch("pka.db.decrypt", side_effect=lambda x: x.replace("encrypted_", ""))
@patch("pka.db.encrypt", side_effect=lambda x: f"encrypted_{x}")
class TestDatabaseFunctions:

    @pytest.fixture(autouse=True)
    def setup_method(self):
        # Use a temporary in-memory database for testing
        self.db_path = ":memory:"
        self.conn = init_db(self.db_path)
        yield
        self.conn.close()

    def test_init_db(self, mock_encrypt, mock_decrypt):
        """Test database initialization."""
        # init_db is called in setup_method, so just verify tables exist
        cursor = self.conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND " "name='documents';")
        assert cursor.fetchone() is not None
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND " "name='doc_index';")
        assert cursor.fetchone() is not None

    def test_add_document(self, mock_encrypt, mock_decrypt):
        """Test adding a document to the database."""
        path = Path("test_doc.txt")
        content = "This is some test content."
        add_document(self.conn, path, content)

        cursor = self.conn.cursor()
        cursor.execute("SELECT path, content FROM documents WHERE path = ?", (str(path),))
        result = cursor.fetchone()
        assert result is not None
        assert result[0] == str(path)
        assert result[1] == "encrypted_This is some test content."

        # Test updating a document
        updated_content = "This is updated content."
        add_document(self.conn, path, updated_content)
        cursor.execute("SELECT path, content FROM documents WHERE path = ?", (str(path),))
        result = cursor.fetchone()
        assert result[1] == "encrypted_This is updated content."

    def test_search(self, mock_encrypt, mock_decrypt):
        """Test searching for documents."""
        add_document(self.conn, Path("doc1.txt"), "apple banana orange")
        add_document(self.conn, Path("doc2.txt"), "banana grape pineapple")
        add_document(self.conn, Path("doc3.txt"), "orange kiwi mango")

        results = search(self.conn, "banana")
        assert len(results) == 2
        assert {"path": "doc1.txt", "content": "apple banana orange"} in results
        assert {"path": "doc2.txt", "content": "banana grape pineapple"} in results

        results = search(self.conn, "kiwi", limit=1)
        assert len(results) == 1
        assert {"path": "doc3.txt", "content": "orange kiwi mango"} in results

        results = search(self.conn, "nonexistent")
        assert len(results) == 0

    def test_export_db(self, mock_encrypt, mock_decrypt, tmp_path):
        """Test exporting the database."""
        add_document(self.conn, Path("export_doc1.txt"), "content1")
        add_document(self.conn, Path("export_doc2.txt"), "content2")

        export_path = tmp_path / "export.json"
        export_db(self.conn, export_path)

        expected_data = [
            {"path": "export_doc1.txt", "content": "encrypted_content1"},
            {"path": "export_doc2.txt", "content": "encrypted_content2"},
        ]
        assert json.loads(export_path.read_text(encoding="utf-8")) == expected_data

    def test_import_db(self, mock_encrypt, mock_decrypt, tmp_path):
        """Test importing data into the database."""
        import_data = [
            {"path": "import_doc1.txt", "content": "encrypted_imported content1"},
            {"path": "import_doc2.txt", "content": "encrypted_imported content2"},
        ]
        import_path = tmp_path / "import.json"
        import_path.write_text(json.dumps(import_data), encoding="utf-8")

        import_db(self.conn, import_path)

        cursor = self.conn.cursor()
        cursor.execute("SELECT path, content FROM documents")
        results = cursor.fetchall()

        assert len(results) == 2
        assert ("import_doc1.txt", "encrypted_imported content1") in results
        assert ("import_doc2.txt", "encrypted_imported content2") in results

    def test_history_logging(self, mock_encrypt, mock_decrypt):
        """Test logging and retrieving actions."""
        log_action(self.conn, "ingest", "foo.txt")
        log_action(self.conn, "query", "search term")

        actions = get_recent_actions(self.conn, limit=2)
        assert actions[0]["action"] == "query"
        assert actions[0]["details"] == "search term"
        assert actions[1]["action"] == "ingest"
