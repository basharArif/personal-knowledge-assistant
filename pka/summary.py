"""Summarization utilities."""

from __future__ import annotations

import logging
from pathlib import Path

from .llm import ask_llm
from .exceptions import PKAFileError

logger = logging.getLogger(__name__)


def summarize_text(text: str, model: str = "llama2") -> str:
    prompt = f"Summarize the following text:\n\n{text}"
    return ask_llm(prompt, model=model)


def summarize_document(path: Path, model: str = "llama2") -> str:
    try:
        content = path.read_text(encoding="utf-8")
    except OSError as e:
        logger.error(f"Failed to read file {path} for summarization: {e}")
        raise PKAFileError(
            f"Failed to read file {path} for summarization."
        ) from e
    return summarize_text(content, model=model)
