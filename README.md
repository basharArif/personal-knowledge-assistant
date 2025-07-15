# Personal Knowledge Assistant

The Personal Knowledge Assistant (PKA) is a self-hosted tool for ingesting, querying and summarizing documents using a local large language model (LLM). A minimal web interface is provided alongside a command line interface.

This project requires **Python 3.11** or newer.

## Installation

1. Create and activate a Python virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. Install the dependencies:

```bash
pip install -r requirements.txt -r requirements-dev.txt
```

## CLI Usage

The CLI is exposed via `python -m pka.cli`. Run without arguments to see available commands:

```bash
python -m pka.cli --help
```

Common commands include:

* `ingest PATH` – ingest a text, PDF or image file into the knowledge base.
* `search QUERY` – perform a full-text search of ingested documents.
* `summarize PATH` – summarize a text file using the local LLM.
* `qa QUESTION` – answer a question using relevant documents.
* `ask QUESTION` – send a prompt directly to the local LLM.
* `export DEST` – export the knowledge base to a JSON file.
* `import SRC` – import a previously exported JSON file.
* `backup` – create a timestamped JSON backup of the knowledge base.

## Running Tests

Use `pytest` to run the test suite after installing the dependencies:

```bash
pip install -r requirements.txt -r requirements-dev.txt
pytest
```

You can also run the security scan and formatting checks:

```bash
bandit -r pka
ruff --fix pka tests web
black pka tests web
```

## Automated Backups

Use the ``backup`` command to create a timestamped JSON snapshot. Set
``PKA_BACKUP_DIR`` and ``PKA_BACKUP_INTERVAL`` to configure the backup
location and interval. You can automate backups with ``cron`` or the
``schedule`` library. A simple cron entry might look like:

```cron
0 2 * * * /path/to/venv/bin/python -m pka.cli backup
```

## Additional Documentation

See [docs/changelog.md](docs/changelog.md) for project history and [srs.md](srs.md) for the full software requirements specification.
