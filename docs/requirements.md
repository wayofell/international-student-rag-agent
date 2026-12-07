# Developer guide and requirement mapping

This course project demonstrates LLM generation, retrieval-augmented generation, LangChain and an agent that selects and executes a tool. The Streamlit application starts in English and also supports Korean.

| Requirement | Implementation | Acceptance evidence |
| --- | --- | --- |
| Configurable OpenAI LLM | `src/config.py`, `src/services/provider.py` | Recorded live comparison with the configured model |
| Agent with mandatory retrieval | `src/agents/tools.py`, `src/agents/rag_agent.py` | HTTP-level OpenAI adapter tests and per-question search traces |
| Cross-language semantic search | E5 ONNX and Chroma cosine ranking in `src/rag/` | Real local benchmark, English questions over Korean sources and Korean questions over English sources |
| PDF, TXT and Markdown | `src/rag/documents.py` | Page numbers, Unicode, file signatures, size, chunk overlap and invalid input tests |
| Updating and deduplication | Content hashes, revision catalogue, original blobs and journal | Concurrency, partial batch, reopen and replacement tests |
| Citations and abstention | Per-turn sentence keys, server lookup and entailment check | Unsupported source keys, irrelevant evidence and abstention cases |
| Visa and employment answers | Source dates, official verification notice and source-bound bilingual wording | Legal metadata and authority-name regression tests |
| English and Korean | Two interface packs, question-language detection and bounded answer correction | English default, language switching, cross-language answer and correction tests |
| Knowledge Base and session chats | `src/ui/`, `app.py` | Streamlit AppTest upload, search, rebuild, history and collection switch |
| Deployment and CI | Dockerfile, local Compose service, GitHub Actions | Pinned pip exports, Ruff, Pytest and container health checks |

## Development setup

Use Python 3.11-3.13. Install `requirements-dev.txt` in a virtual environment or run `uv sync --locked`. The runtime export is `requirements.txt`. The lock covers supported Python versions and platforms. To update it after changing declared dependencies:

```bash
uv lock
uv export --locked --no-dev --no-emit-project --no-hashes --no-header --no-annotate -o requirements.txt
uv export --locked --no-emit-project --no-hashes --no-header --no-annotate -o requirements-dev.txt
```

## Maintaining the collection

Use Knowledge Base for a public document uploaded locally. To distribute a new starter, put it in `data/raw` and register it in `data/sources.csv`. Enter its publisher title, category, URL when available, and the date on which you actually checked the source. An English display title can accompany a Korean original. Leave unknown publication dates empty. Put fictional examples in `data/sample` and label them SAMPLE DATA.

`python scripts/ingest.py` applies changes. Add `--force` to rebuild the selected collection, including saved uploads. Bump the pipeline version after changing indexed representations. Use a distinct embedding identifier for an incompatible vector space. For the four immigration and employment starters and two campus-contact notes, review the matching entries in `data/source_wording.json` whenever the source changes.

A scan without a text layer needs an OCR text version. On an initial model download failure, restore access to the pinned Hugging Face files and retry. To investigate a questionable answer, inspect the exact cited sentence, its full chunk, the search query and the category. [Configuration](api_configuration.md) · [Storage design](architecture.md) · [Benchmarks](evaluation.md)
