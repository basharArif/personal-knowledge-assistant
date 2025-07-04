"""Question answering using the knowledge base."""

from __future__ import annotations

import logging

from .query import query_documents
from .llm import ask_llm
from .exceptions import PKADatabaseError, PKALLMError

logger = logging.getLogger(__name__)


def answer_question(
    question: str, limit: int = 3, model: str = "llama2"
) -> str:
    """Answer a question using the indexed documents."""
    try:
        docs = query_documents(question, limit=limit)
    except PKADatabaseError as e:
        logger.error(f"Failed to query documents for QA: {e}")
        raise

    context_parts = []
    for idx, doc in enumerate(docs, 1):
        context_parts.append(
            f"[Doc{idx}: {doc['path']}]\n{doc['content']}"
        )
    context = "\n\n".join(context_parts)
    prompt = (
        "Answer the question using the following documents. "
        "Cite them in your answer using [DocX] notation.\n\n"
        f"{context}\n\nQuestion: {question}"
    )
    try:
        return ask_llm(prompt, model=model)
    except PKALLMError as e:
        logger.error(f"Failed to get answer from LLM: {e}")
        raise
