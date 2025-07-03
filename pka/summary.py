"""Summarization utilities."""

from __future__ import annotations

from pathlib import Path

from .llm import ask_llm


def summarize_text(text: str, model: str = "llama2") -> str:
    """Summarize the provided text using a local LLM.

    Args:
        text: Text to summarize.
        model: Name of the local LLM model.

    Returns:
        Summary string from the model.
    """
    prompt = f"Summarize the following text:\n\n{text}"
    return ask_llm(prompt, model=model)


def summarize_document(path: Path, model: str = "llama2") -> str:
    """Read a file and return its summary.

    Args:
        path: File to summarize.
        model: Name of the local LLM model.

    Returns:
        Generated summary for the file content.
    """
    content = path.read_text(encoding="utf-8")
    return summarize_text(content, model=model)
