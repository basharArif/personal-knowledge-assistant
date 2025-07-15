"""Command line interface for the Personal Knowledge Assistant."""

from __future__ import annotations

import click
from pathlib import Path

from .ingest import ingest_file
from .query import query_documents
from .db import export_db, import_db, init_db, backup_db
from .llm import ask_llm
from .summary import summarize_document
from .qa import answer_question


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


@cli.command()
@click.argument("question")
@click.option("--model", default="llama2", help="LLM model name")
def ask(question: str, model: str) -> None:
    """Ask the local LLM a question."""
    response = ask_llm(question, model=model)
    click.echo(response)


@cli.command(name="export")
@click.argument("dest", type=click.Path(path_type=Path))
def export_cmd(dest: Path) -> None:
    """Export the knowledge base to ``dest`` as JSON."""
    conn = init_db()
    export_db(conn, dest)
    click.echo(f"Exported database to {dest}")


@cli.command(name="import")
@click.argument("src", type=click.Path(exists=True, path_type=Path))
def import_cmd(src: Path) -> None:
    """Import knowledge from a JSON file created by ``export``."""
    conn = init_db()
    import_db(conn, src)
    click.echo(f"Imported database from {src}")


@cli.command()
@click.option("--dir", "backup_dir", type=click.Path(path_type=Path), default=None, help="Backup directory")
def backup(backup_dir: Path | None) -> None:
    """Backup the knowledge base to a timestamped JSON file."""
    conn = init_db()
    dest = backup_db(conn, backup_dir)
    click.echo(f"Backup created at {dest}")


if __name__ == "__main__":
    cli()
