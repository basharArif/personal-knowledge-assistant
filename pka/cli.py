"""Command line interface for the Personal Knowledge Assistant."""

from __future__ import annotations

import click
from pathlib import Path

from .ingest import ingest_file
from .query import query_documents
from .llm import ask_llm


@click.group()
def cli() -> None:
    """PKA command line interface."""


@cli.command()
@click.argument("path", type=click.Path(exists=True, path_type=Path))
def ingest(path: Path) -> None:
    """Ingest a text file into the knowledge base."""
    ingest_file(path)
    click.echo(f"Ingested {path}")


@cli.command()
@click.argument("query")
@click.option("--limit", default=5, help="Number of results")
def search(query: str, limit: int) -> None:
    """Search the knowledge base."""
    results = query_documents(query, limit=limit)
    for res in results:
        click.echo(res)


@cli.command()
@click.argument("question")
@click.option("--model", default="llama2", help="LLM model name")
def ask(question: str, model: str) -> None:
    """Ask the local LLM a question."""
    response = ask_llm(question, model=model)
    click.echo(response)


if __name__ == "__main__":
    cli()
