"""Content generation utilities."""

from __future__ import annotations

import logging

from .llm import ask_llm
from .query import query_documents
from .exceptions import PKALLMError, PKADatabaseError

logger = logging.getLogger(__name__)


def generate_content(
    prompt: str, query: str | None = None, model: str = "llama2"
) -> str:
    """Generates new content based on a prompt and optionally retrieved
    documents.

    Args:
        prompt: The main prompt for content generation.
        query: An optional query to retrieve relevant documents from the
            knowledge base.
        model: The LLM model to use for generation.

    Returns:
        The generated content.

    Raises:
        PKADatabaseError: If there's an issue with database access during
            document retrieval.
        PKALLMError: If there's an issue communicating with the LLM or
            parsing its response.
    """
    context = ""
    if query:
        try:
            documents = query_documents(query)
            if documents:
                context = "\n\nRelevant Documents:\n"
                for i, doc in enumerate(documents):
                    context += (
                        f"[Doc{i+1}: {doc["path"]}]\n{doc["content"]}\n\n"
                    )
        except PKADatabaseError as e:
            logger.error(
                "Failed to retrieve documents for content generation: "
                f"{e}"
            )
            raise

    full_prompt = (
        f"{context}Generate content based on the following request:\n\n"
        f"{prompt}"
    )

    try:
        generated_text = ask_llm(full_prompt, model=model)
        return generated_text
    except PKALLMError as e:
        logger.error(f"Failed to generate content with LLM: {e}")
        raise
