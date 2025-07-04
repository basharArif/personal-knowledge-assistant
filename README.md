# Personal Knowledge Assistant

This project provides utilities for ingesting documents, querying a local knowledge base, and interacting with a local LLM via a web interface or CLI.

## Configuration

Settings can be provided via environment variables or a `.env` file in the project root. Available variables:

- `PKA_ENC_KEY` – optional encryption key used for storing document contents.
- `PKA_DB_PATH` – path to the SQLite database (default: `~/.pka/knowledge.db`).
- `PKA_UPLOAD_DIR` – directory for temporary uploads in the web app (default: `./temp_uploads`).
- `PKA_OCR_ENABLED` – set to `1` to enable OCR on ingested images (requires `pytesseract`).
- `PKA_OLLAMA_URL` – endpoint for the local LLM server.

These values are accessed through :mod:`pka.config` and used throughout the package.
