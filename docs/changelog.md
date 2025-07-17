# Changelog

## [Unreleased]
- Added summarization and knowledge-based Q&A commands
- Initial implementation with file ingestion, search, and local LLM integration.
- Database layer now supports optional encryption and full-text search
- Fixed ingestion workflow and added dependency management
- Added encryption test coverage and `PKA_ENC_KEY` environment variable
- Added CLI commands to export and import the knowledge base
- Image ingestion now uses OCR for text extraction from images
- Added Bandit security scanning to development dependencies and CI workflow
- Added history tracking with a dashboard UI

- Added edge case tests for `_get_file_content` handling text and PDF files
- Improved PDF parsing to skip pages without text and added tests for invalid UTF-8 and image OCR edge cases
- Documented installing requirements before running tests
- Added `pka.config` module for environment-based configuration of `DB_PATH`
  and `OLLAMA_URL`, with accompanying tests
- Added `types-requests` to development requirements for improved type checking
