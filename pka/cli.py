"""Command line interface for the Personal Knowledge Assistant."""

from __future__ import annotations

import click
from pathlib import Path

from .ingest import ingest_file
from .query import query_documents
from .llm import ask_llm
from .summary import summarize_document
from .qa import answer_question
from .db import export_db as export_db_fn, import_db as import_db_fn, init_db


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
        click.echo(res["content"])


@cli.command()
@click.argument("path", type=click.Path(exists=True, path_type=Path))
@click.option("--model", default="llama2", help="LLM model name")
def summarize(path: Path, model: str) -> None:
    """Summarize a text file."""
    click.echo(summarize_document(path, model=model))


@cli.command()
@click.argument("question")
@click.option("--limit", default=3, help="Number of documents to use")
@click.option("--model", default="llama2", help="LLM model name")
def qa(question: str, limit: int, model: str) -> None:
    """Answer a question based on ingested documents."""
    click.echo(answer_question(question, limit=limit, model=model))


@cli.command("export-db")
@click.argument("dest", type=click.Path(path_type=Path))
def export_db(dest: Path) -> None:
    """Export the knowledge base to a JSON file."""
    export_db_fn(init_db(), dest)
    click.echo(f"Exported database to {dest}")


@cli.command("import-db")
@click.argument("src", type=click.Path(exists=True, path_type=Path))
def import_db(src: Path) -> None:
    """Import documents from a JSON file."""
    import_db_fn(init_db(), src)
    click.echo(f"Imported database from {src}")


@cli.command()
@click.argument("question")
@click.option("--model", default="llama2", help="LLM model name")
def ask(question: str, model: str) -> None:
    """Ask the local LLM a question."""
    response = ask_llm(question, model=model)
    click.echo(response)


if __name__ == "__main__":
    cli()
