from unittest.mock import patch
import pytest

from pka.qa import answer_question
from pka.exceptions import PKADatabaseError, PKALLMError


@patch("pka.qa.query_documents")
@patch("pka.qa.ask_llm")
def test_answer_question_success(mock_ask_llm, mock_query_documents):
    """Test successful question answering with multiple documents."""
    mock_query_documents.return_value = [
        {"path": "doc1.txt", "content": "This is the content of document 1."},
        {"path": "doc2.txt", "content": "This is the content of document 2."},
    ]
    mock_ask_llm.return_value = "The answer is in Doc1 and Doc2."

    question = "What is the answer?"
    limit = 2
    model = "llama2"

    answer = answer_question(question, limit=limit, model=model)

    mock_query_documents.assert_called_once_with(question, limit=limit)
    expected_context = (
        "[Doc1: doc1.txt]\nThis is the content of document 1.\n\n"
        "[Doc2: doc2.txt]\nThis is the content of document 2."
    )
    expected_prompt = (
        "Answer the question using the following documents. "
        "Cite them in your answer using [DocX] notation.\n\n"
        f"{expected_context}\n\nQuestion: {question}"
    )
    mock_ask_llm.assert_called_once_with(expected_prompt, model=model)
    assert answer == "The answer is in Doc1 and Doc2."


@patch("pka.qa.query_documents")
@patch("pka.qa.ask_llm")
def test_answer_question_no_documents(mock_ask_llm, mock_query_documents):
    """Test question answering with no relevant documents."""
    mock_query_documents.return_value = []
    mock_ask_llm.return_value = "I cannot answer based on the provided documents."

    question = "What is the answer?"
    limit = 3
    model = "llama2"

    answer = answer_question(question, limit=limit, model=model)

    mock_query_documents.assert_called_once_with(question, limit=limit)
    expected_context = ""
    expected_prompt = (
        "Answer the question using the following documents. "
        "Cite them in your answer using [DocX] notation.\n\n"
        f"{expected_context}\n\nQuestion: {question}"
    )
    mock_ask_llm.assert_called_once_with(expected_prompt, model=model)
    assert answer == "I cannot answer based on the provided documents."


@patch("pka.qa.query_documents")
@patch("pka.qa.ask_llm")
def test_answer_question_custom_model(mock_ask_llm, mock_query_documents):
    """Test question answering with a custom LLM model."""
    mock_query_documents.return_value = [
        {"path": "doc3.txt", "content": "Content for custom model."},
    ]
    mock_ask_llm.return_value = "Answer from custom model."

    question = "Custom model question?"
    limit = 1
    model = "custom_llm_model"

    answer = answer_question(question, limit=limit, model=model)

    mock_query_documents.assert_called_once_with(question, limit=limit)
    expected_context = "[Doc1: doc3.txt]\nContent for custom model."
    expected_prompt = (
        "Answer the question using the following documents. "
        "Cite them in your answer using [DocX] notation.\n\n"
        f"{expected_context}\n\nQuestion: {question}"
    )
    mock_ask_llm.assert_called_once_with(expected_prompt, model=model)
    assert answer == "Answer from custom model."


@patch("pka.qa.query_documents", side_effect=PKADatabaseError("Query failed"))
@patch("pka.qa.ask_llm")
def test_answer_question_query_failure(mock_ask_llm, mock_query_documents):
    """Test error handling when query_documents fails."""
    question = "Question that fails query?"
    with pytest.raises(PKADatabaseError, match="Query failed"):
        answer_question(question)

    mock_query_documents.assert_called_once_with(question, limit=3)
    mock_ask_llm.assert_not_called()


@patch("pka.qa.query_documents")
@patch("pka.qa.ask_llm", side_effect=PKALLMError("LLM error"))
def test_answer_question_llm_failure(mock_ask_llm, mock_query_documents):
    """Test error handling when ask_llm fails."""
    mock_query_documents.return_value = [
        {"path": "doc4.txt", "content": "Some content."},
    ]
    question = "Question that fails LLM?"
    with pytest.raises(PKALLMError, match="LLM error"):
        answer_question(question)

    mock_query_documents.assert_called_once_with(question, limit=3)
    mock_ask_llm.assert_called_once()
