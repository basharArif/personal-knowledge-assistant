"""Local LLM integration utilities."""

from __future__ import annotations

from __future__ import annotations

import requests
import logging

from .exceptions import PKALLMError

logger = logging.getLogger(__name__)

OLLAMA_URL = "http://localhost:11434/api/generate"


def ask_llm(prompt: str, model: str = "llama2") -> str:
    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": model,
                "prompt": prompt,
                "stream": False
            },
            timeout=60
        )
        response.raise_for_status()
        data = response.json()
        if "response" not in data:
            raise ValueError("'response' key not found in LLM response.")
        return data["response"]
    except requests.exceptions.RequestException as e:
        logger.error(f"Failed to communicate with LLM: {e}")
        raise PKALLMError("Failed to communicate with LLM.") from e
    except ValueError as e:
        logger.error(f"Invalid response from LLM: {e}")
        raise PKALLMError("Invalid response from LLM.") from e
