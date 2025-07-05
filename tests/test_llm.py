from unittest.mock import patch, MagicMock
import json
import pytest
import requests

from pka.llm import ask_llm
from pka.config import OLLAMA_URL
from pka.exceptions import PKALLMError


@patch("requests.post")
def test_ask_llm_success(mock_post):
    """Test successful LLM response."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"response": "This is the LLM response."}
    mock_post.return_value = mock_response

    prompt = "What is the meaning of life?"
    model = "llama2"
    response = ask_llm(prompt, model)

    mock_post.assert_called_once_with(OLLAMA_URL, json={"model": model, "prompt": prompt, "stream": False}, timeout=60)
    assert response == "This is the LLM response."


@patch("requests.post")
def test_ask_llm_http_error(mock_post):
    """Test LLM response with HTTP error."""
    mock_response = MagicMock()
    mock_response.status_code = 404
    mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError("404 Client Error: Not Found for url")
    mock_post.return_value = mock_response

    prompt = "Invalid request"
    with pytest.raises(PKALLMError, match="Failed to communicate with LLM"):
        ask_llm(prompt)


@patch("requests.post")
def test_ask_llm_empty_response(mock_post):
    """Test LLM response with empty content."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"response": ""}
    mock_post.return_value = mock_response

    prompt = "Empty response test"
    response = ask_llm(prompt)
    assert response == ""


@patch("requests.post")
def test_ask_llm_missing_response_key(mock_post):
    """Test LLM response with missing 'response' key."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"other_key": "some value"}
    mock_post.return_value = mock_response

    prompt = "Missing key test"
    with pytest.raises(PKALLMError, match="Invalid response from LLM."):
        ask_llm(prompt)


@patch("requests.post")
def test_ask_llm_connection_error(mock_post):
    """Test LLM response with connection error."""
    mock_post.side_effect = requests.exceptions.ConnectionError("Connection refused")

    prompt = "Connection error test"
    with pytest.raises(PKALLMError, match="Failed to communicate with LLM"):
        ask_llm(prompt)


@patch("requests.post")
def test_ask_llm_json_decode_error(mock_post):
    """Test LLM response with invalid JSON payload."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.raise_for_status.return_value = None
    mock_response.json.side_effect = json.JSONDecodeError("Invalid", "", 0)
    mock_post.return_value = mock_response

    with pytest.raises(PKALLMError, match="Invalid response from LLM."):
        ask_llm("Bad JSON")
