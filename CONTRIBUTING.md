# Contributing

Thank you for your interest in contributing to **AI Assistant for International Students**. Contributions from students, university staff, and developers are welcome -- whether they are bug fixes, new features, improved translations, evaluation questions, or verified public guidance documents.

## Code of Conduct

All contributors are expected to follow our [Code of Conduct](CODE_OF_CONDUCT.md).

## Development setup

Use Python 3.11-3.13.

```bash
python3.12 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
python -m pip install -r requirements-dev.txt
```

If you use `uv`:

```bash
uv sync --locked
```

Copy `.env.example` to `.env` if you want to test live generation with `OPENAI_API_KEY`. The offline unit test suite, linter, ingestion pipeline, and local semantic search work without an API key.

## Running checks locally

Before opening a pull request, run all local checks:

```bash
ruff check .
ruff format --check .
python -m pytest -q
```

If you changed Docker files, also validate the Compose configuration:

```bash
docker compose config --quiet
```

All CI checks defined in `.github/workflows/ci.yml` must pass before merging.

## Contributing new or updated public documents

Accurate, verifiable source material is the most valuable part of this project. When adding or updating starter documents:

1. **Public material only:** Never commit copyrighted third-party textbooks, private notices behind a login wall, or any personal student data. Use concise factual summaries or public statutory text with clear provenance.
2. **Place files in `data/raw/`** (or `data/sample/` for clearly marked `SAMPLE DATA` classroom/demo fixtures).
3. **Register metadata in `data/sources.csv`:**
   - Include a valid HTTPS publisher `url`, `category`, `title`, optional `english_title`, `published` date (leave blank if the publisher does not list one), and the `reviewed` date on which you actually checked the page.
4. **Update source-bound wording if applicable:** If you modify one of the six documents tracked in `data/source_wording.json`, update its SHA-256 key and sentence mappings and verify with `pytest tests/test_source_wording.py`.
5. **Re-run ingestion and retrieval checks:**
   ```bash
   python scripts/ingest.py --force
   python scripts/evaluate.py --mode retrieval
   ```

## Contributing evaluation questions

The benchmark in `data/evaluation.jsonl` balances English and Korean questions, including both answerable cases and deliberate corpus gaps (to verify abstention behavior). When adding cases:

- Keep IDs unique and sequential.
- Verify that every filename in `gold` exists in `data/sources.csv` under `official`.
- Run `pytest tests/test_evaluation.py` to validate schema and language balance.

## Submitting a pull request

1. Fork the repository and create a branch from `main` (e.g., `fix/pdf-page-links` or `feat/add-scholarship-sources`).
2. Keep pull requests focused on one logical change.
3. Add or update unit tests in `tests/` for behavioral changes.
4. Fill out the pull request template checklist and link any related issue.
5. Never commit `.env`, `.runtime/`, API keys, or local cache files.
