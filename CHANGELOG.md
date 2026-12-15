# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-12-03

### Added
- Bilingual (English and Korean) RAG assistant built with LangChain, LangGraph, ChatOpenAI, ChromaDB, and Streamlit.
- Local CPU multilingual embeddings using pinned INT8 ONNX `Xenova/multilingual-e5-small` with SHA-256 integrity checks.
- Atomic document revision publishing with `catalog.json`, `pending.json` crash recovery, `FileLock` concurrency control, and SHA-256 deduplication.
- Hybrid retrieval combining dense cosine search with literal `$contains` keyword queries and cross-topic fallback for contacts and work permits.
- Mandatory tool-calling agent loop with bounded search budget, per-turn sentence evidence keys, server-side citation resolution, and structured entailment verification.
- Source-bound bilingual wording (`data/source_wording.json`) for legal/administrative accuracy and admissions guide field/programme extraction (`src/agents/admissions.py`).
- Legal freshness notices displaying publication, source-check, and indexing dates alongside an immigration verification reminder.
- Knowledge Base UI supporting PDF (with page numbers and `#page=N` links), TXT, and Markdown uploads, category filtering, passage search preview, and isolated `official` / `sample` collections.
- Optional CLI import (`python scripts/ingest.py --admissions-guide`) for the 21-page 2027 International Admissions Guide PDF with SHA-256 verification.
- Evaluation harness (`scripts/evaluate.py`) and 28-question bilingual benchmark (`data/evaluation.jsonl`) with recorded November and December 2026 comparison results (20/20 answerable accuracy, 28/28 abstention accuracy, 1.00 Recall@4).
- 66 offline automated tests covering documents, storage, HTTP-mocked OpenAI agent loops, admissions extraction, source wording, evaluation metrics, and Streamlit `AppTest`.
- Docker, Docker Compose, GitHub Actions CI (Python 3.11-3.13 + container health check), Dependabot, and open-source community templates.
