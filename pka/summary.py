"""Summarization utilities."""

from __future__ import annotations

from pathlib import Path

from .llm import ask_llm


def summarize_text(text: str, model: str = "llama2") -> str:
    """Summarize the provided text using a local LLM."""
    prompt = f"Summarize the following text:\n\n{text}"
    return ask_llm(prompt, model=model)


def summarize_document(path: Path, model: str = "llama2") -> str:
    """Read a file and return its summary."""
    content = path.read_text(encoding="utf-8")
    return summarize_text(content, model=model)
