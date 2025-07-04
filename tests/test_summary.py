from unittest.mock import patch, MagicMock
from pathlib import Path
import pytest

from pka.summary import summarize_text, summarize_document
from pka.exceptions import PKAFileError, PKALLMError


@patch("pka.summary.ask_llm")
def test_summarize_text(mock_ask_llm):
    """Test summarizing a given text."""
    mock_ask_llm.return_value = "This is a summary."
    text = "This is a long text that needs to be summarized."
    model = "llama2"
    summary = summarize_text(text, model=model)

    expected_prompt = f"Summarize the following text:\n\n{text}"
    mock_ask_llm.assert_called_once_with(expected_prompt, model=model)
    assert summary == "This is a summary."


@patch("pka.summary.ask_llm")
@patch("pathlib.Path.read_text")
def test_summarize_document(mock_read_text, mock_ask_llm):
    """Test summarizing the content of a document."""
    mock_read_text.return_value = "Content of the document."
    mock_ask_llm.return_value = "Document summary."

    mock_path = MagicMock(spec=Path)
    mock_path.read_text.return_value = "Content of the document."

    model = "llama2"
    summary = summarize_document(mock_path, model=model)

    mock_path.read_text.assert_called_once_with(encoding="utf-8")
    expected_prompt = (
        f"Summarize the following text:\n\n{mock_read_text.return_value}"
    )
    mock_ask_llm.assert_called_once_with(expected_prompt, model=model)
    assert summary == "Document summary."


@patch("pka.summary.ask_llm")
def test_summarize_text_custom_model(mock_ask_llm):
    """Test summarizing text with a custom LLM model."""
    mock_ask_llm.return_value = "Custom model summary."
    text = "Another text to summarize."
    model = "custom_llm"
    summary = summarize_text(text, model=model)

    expected_prompt = f"Summarize the following text:\n\n{text}"
    mock_ask_llm.assert_called_once_with(expected_prompt, model=model)
    assert summary == "Custom model summary."


@patch("pka.summary.ask_llm")
def test_summarize_document_read_error(mock_ask_llm):
    """Test summarizing document when file reading fails."""
    mock_path = MagicMock(spec=Path)
    mock_path.read_text.side_effect = OSError("File not found")

    with pytest.raises(
        PKAFileError, match=r"Failed to read file .* for summarization."
    ):
        summarize_document(mock_path)

    mock_path.read_text.assert_called_once_with(encoding="utf-8")
    mock_ask_llm.assert_not_called()


@patch("pka.summary.ask_llm", side_effect=PKALLMError("LLM error"))
@patch("pathlib.Path.read_text")
def test_summarize_text_llm_error(mock_read_text, mock_ask_llm):
    """Test summarizing text when LLM fails."""
    text = "Text to summarize."
    with pytest.raises(PKALLMError, match="LLM error"):
        summarize_text(text)

    mock_ask_llm.assert_called_once()


@patch("pka.summary.ask_llm", side_effect=PKALLMError("LLM error"))
@patch("pathlib.Path.read_text")
def test_summarize_document_llm_error(mock_read_text, mock_ask_llm):
    """Test summarizing document when LLM fails."""
    mock_path = MagicMock(spec=Path)
    mock_path.read_text.return_value = "Content of the document."

    with pytest.raises(PKALLMError, match="LLM error"):
        summarize_document(mock_path)

    mock_path.read_text.assert_called_once()
    mock_ask_llm.assert_called_once()
