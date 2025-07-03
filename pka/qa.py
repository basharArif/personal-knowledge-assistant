"""Question answering using the knowledge base."""

from __future__ import annotations


from .query import query_documents
from .llm import ask_llm


def answer_question(question: str, limit: int = 3, model: str = "llama2") -> str:
    """Answer a question using the indexed documents.

    Parameters
    ----------
    question:
        Natural language question to answer.
    limit:
        Number of relevant documents to retrieve.
    model:
        Local LLM model to use.
    """
    docs = query_documents(question, limit=limit)
    context_parts = []
    for idx, doc in enumerate(docs, 1):
        context_parts.append(f"[Doc{idx}: {doc['path']}]\n{doc['content']}")
    context = "\n\n".join(context_parts)
    prompt = (
        "Answer the question using the following documents. "
        "Cite them in your answer using [DocX] notation.\n\n"
        f"{context}\n\nQuestion: {question}"
    )
    return ask_llm(prompt, model=model)
