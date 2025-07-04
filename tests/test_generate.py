from unittest.mock import patch
import pytest

from pka.generate import generate_content
from pka.exceptions import PKADatabaseError, PKALLMError


@patch("pka.generate.ask_llm")
@patch("pka.generate.query_documents")
def test_generate_content_no_query(mock_query_documents, mock_ask_llm):
    """Test content generation without a document query."""
    mock_ask_llm.return_value = "Generated content without query."

    prompt = "Write a short story."
    generated_text = generate_content(prompt)

    mock_query_documents.assert_not_called()
    mock_ask_llm.assert_called_once_with(
        "Generate content based on the following request:\n\nWrite a short story.",
        model="llama2",
    )
    assert generated_text == "Generated content without query."


@patch("pka.generate.ask_llm")
@patch("pka.generate.query_documents")
def test_generate_content_with_query(mock_query_documents, mock_ask_llm):
    """Test content generation with a document query and retrieved documents."""
    mock_query_documents.return_value = [
        {"path": "doc1.txt", "content": "Content of document 1."},
        {"path": "doc2.txt", "content": "Content of document 2."},
    ]
    mock_ask_llm.return_value = "Generated content with query."

    prompt = "Summarize the key points."
    query = "important concepts"
    generated_text = generate_content(prompt, query=query)

    mock_query_documents.assert_called_once_with(query)
    expected_full_prompt = (
        "\n\nRelevant Documents:\n"
        "[Doc1: doc1.txt]\nContent of document 1.\n\n"
        "[Doc2: doc2.txt]\nContent of document 2.\n\n"
        "Generate content based on the following request:\n\nSummarize the key points."
    )
    mock_ask_llm.assert_called_once_with(expected_full_prompt, model="llama2")
    assert generated_text == "Generated content with query."


@patch("pka.generate.ask_llm")
@patch("pka.generate.query_documents")
def test_generate_content_query_no_results(
    mock_query_documents, mock_ask_llm
):
    """Test content generation with a query but no documents found."""
    mock_query_documents.return_value = []
    mock_ask_llm.return_value = "Generated content without documents."

    prompt = "Explain a concept."
    query = "nonexistent concept"
    generated_text = generate_content(prompt, query=query)

    mock_query_documents.assert_called_once_with(query)
    expected_full_prompt = (
        "Generate content based on the following request:\n\nExplain a concept."
    )
    mock_ask_llm.assert_called_once_with(expected_full_prompt, model="llama2")
    assert generated_text == "Generated content without documents."


@patch("pka.generate.ask_llm")
@patch("pka.generate.query_documents", side_effect=PKADatabaseError("DB error"))
def test_generate_content_db_error(mock_query_documents, mock_ask_llm):
    """Test error handling when database query fails."""
    prompt = "Generate report."
    query = "report data"

    with pytest.raises(PKADatabaseError, match="DB error"):
        generate_content(prompt, query=query)

    mock_query_documents.assert_called_once_with(query)
    mock_ask_llm.assert_not_called()


@patch("pka.generate.ask_llm", side_effect=PKALLMError("LLM error"))
@patch("pka.generate.query_documents")
def test_generate_content_llm_error(mock_query_documents, mock_ask_llm):
    """Test error handling when LLM generation fails."""
    mock_query_documents.return_value = []
    prompt = "Generate summary."

    with pytest.raises(PKALLMError, match="LLM error"):
        generate_content(prompt)

    mock_ask_llm.assert_called_once()
    mock_query_documents.assert_not_called()
