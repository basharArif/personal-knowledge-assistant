from unittest.mock import patch, MagicMock
import pytest

from pka.query import query_documents
from pka.exceptions import PKADatabaseError


@patch("pka.query.init_db")
@patch("pka.query.search")
def test_query_documents_success(mock_search, mock_init_db):
    """Test successful document query."""
    mock_conn = MagicMock()
    mock_init_db.return_value = mock_conn
    mock_search.return_value = [
        {"path": "doc1.txt", "content": "apple banana"},
        {"path": "doc2.txt", "content": "banana grape"},
    ]

    query = "banana"
    limit = 2
    results = query_documents(query, limit)

    mock_init_db.assert_called_once_with()
    mock_search.assert_called_once_with(mock_conn, query, limit)
    assert len(results) == 2
    assert results[0]["path"] == "doc1.txt"


@patch("pka.query.init_db")
@patch("pka.query.search")
def test_query_documents_no_results(mock_search, mock_init_db):
    """Test query with no matching documents."""
    mock_conn = MagicMock()
    mock_init_db.return_value = mock_conn
    mock_search.return_value = []

    query = "nonexistent"
    results = query_documents(query)

    mock_init_db.assert_called_once_with()
    mock_search.assert_called_once_with(mock_conn, query, 5)
    assert len(results) == 0


@patch("pka.query.init_db")
@patch("pka.query.search")
def test_query_documents_default_limit(mock_search, mock_init_db):
    """Test query using the default limit."""
    mock_conn = MagicMock()
    mock_init_db.return_value = mock_conn
    mock_search.return_value = []

    query = "some query"
    query_documents(query)

    mock_init_db.assert_called_once_with()
    mock_search.assert_called_once_with(mock_conn, query, 5)


@patch("pka.query.init_db", side_effect=PKADatabaseError("DB connection error"))
@patch("pka.query.search")
def test_query_documents_db_error(mock_search, mock_init_db):
    """Test query when database initialization fails."""
    query = "error query"
    with pytest.raises(PKADatabaseError, match="DB connection error"):
        query_documents(query)

    mock_init_db.assert_called_once_with()
    mock_search.assert_not_called()


@patch("pka.query.init_db")
@patch("pka.query.search", side_effect=PKADatabaseError("Search error"))
def test_query_documents_search_error(mock_search, mock_init_db):
    """Test query when search operation fails."""
    mock_conn = MagicMock()
    mock_init_db.return_value = mock_conn

    query = "search error query"
    with pytest.raises(PKADatabaseError, match="Search error"):
        query_documents(query)

    mock_init_db.assert_called_once_with()
    mock_search.assert_called_once_with(mock_conn, query, 5)