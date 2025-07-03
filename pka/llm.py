"""Local LLM integration utilities."""

from __future__ import annotations

import requests

OLLAMA_URL = "http://localhost:11434/api/generate"


def ask_llm(prompt: str, model: str = "llama2") -> str:
    """Send a prompt to the local LLM via the Ollama API."""
    response = requests.post(OLLAMA_URL, json={"model": model, "prompt": prompt, "stream": False}, timeout=60)
    response.raise_for_status()
    data = response.json()
    return data.get("response", "")
