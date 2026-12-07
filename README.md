# AI Assistant for International Students

**외국인 유학생을 위한 RAG 기반 AI 에이전트**  
Generative AI Programming · Inha Technical College (인하공업전문대학) · 이원주 교수님

A student can ask in English or Korean, open the passages cited in the answer, and follow the publisher's link. The starter collection covers college and academic contacts, dormitory rules, TOPIK, D-2 study, part-time employment, residence registration and immigration enquiries.

## Motivation

A student searching in English may need a rule published only in Korean. A general-purpose model can give fluent advice without access to that rule. This project retrieves the source in its original language, asks the model to answer in the student's language and shows which sentences support each claim.

## Quick start

Use Python 3.11-3.13. The following commands work from this directory on macOS or Linux. On Windows, activate the environment with `.venv\Scripts\activate`.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/ingest.py
streamlit run app.py
```

Open [the local app](http://127.0.0.1:8501). The first indexing run downloads two pinned E5 model files, about 135 MB, from Hugging Face and checks both hashes. Later searches use the local cache. The Knowledge Base can also index the starter files from the interface.

For generated answers, set `OPENAI_API_KEY` in the process environment or copy `.env.example` to `.env` and fill in the key. Keep an existing `.env` when updating the project. Restart the app after changing provider settings. A key-free session supports ingestion, document search and viewing original-language passages.

## Features

- A LangChain agent chooses a category and query, reads the tool result, and can reformulate its search. The first model call for a factual answer must select the retrieval tool. The assistant can first clarify which documents a student means.
- Draft statements cite sentence keys. The server resolves each key against this turn's evidence and copies the original words. A separate structured model call checks whether the cited evidence entails the claims.
- Legal answers show the available publication and source-check dates, the indexing date and a prompt to verify current requirements with Korean immigration.
- New chats, previous chats and clearing the active chat work within a Streamlit session. Official and sample collections have independent histories and storage.
- PDF, UTF-8 TXT and Markdown uploads support metadata, indexing, updates and duplicate detection. Search previews show cosine scores and PDF page numbers.
- The optional 2027 admissions PDF adds 34 passages with page-specific links. [Import instructions and verified examples](docs/sources.md#2027-international-admissions-guide)
- The official starter set contains eight editorial notes and one statutory extract. Two fictional documents live in the clearly marked SAMPLE DATA collection. [Source inventory](docs/sources.md)

## Architecture

```mermaid
flowchart TD
    D[Official documents or selected sample corpus] --> P[PyPDF or UTF-8 loader]
    P --> C[Clean and split within each page]
    C --> E[Multilingual E5 on CPU]
    E --> V[(Persistent ChromaDB)]
    U[Streamlit chat and session history] --> A[LangChain agent on LangGraph]
    A -->|choose query and category| T[search_documents]
    T -->|query vector and active revisions| V
    V -->|ranked passages| T
    T -->|source sentences with keys| A
    A <-->|tool calls and structured draft| O[OpenAI chat model]
    A --> G[Resolve evidence keys and verify claims]
    G --> R[Answer with citations or abstention]
    R --> U
```

The persistent catalogue publishes a revision only after its chunks and original bytes have been written. [Design and recovery](docs/architecture.md)

## Technology and project structure

Python, LangChain, LangGraph, ChatOpenAI, multilingual E5, ONNX Runtime, ChromaDB, PyPDF and Streamlit form the application. Pytest and Ruff run in GitHub Actions. Docker Compose provides a loopback service and a persistent volume. The cross-platform dependency resolution is in `uv.lock`. The two pip requirements files contain exact versions with platform markers.

```text
app.py                        Streamlit entry point
src/agents/                   Retrieval tool, agent policy and citation resolution
src/rag/                      Loading, chunking, embeddings, indexing and search
src/services/                 Chat orchestration, languages and OpenAI configuration
src/ui/                       Knowledge Base, references and English and Korean interface text
data/raw/  data/sample/        Official-source material and isolated fictional documents
data/sources.csv              Titles, source URLs, categories and available dates
data/evaluation.jsonl         28 labelled questions across two languages
scripts/                      Ingestion and evaluation commands
tests/                        Document, storage, agent, evaluation and UI tests
docs/                         Developer guides, measurements, team reports and source inventory
.github/workflows/ci.yml      Lint, tests and container health checks
```

## Environment

| Variable | Default | Purpose |
| --- | --- | --- |
| `OPENAI_API_KEY` | Empty | Enables generated answers and the live comparison |
| `OPENAI_MODEL` | `gpt-4.1-mini` | OpenAI model with tool calling and structured outputs |
| `OPENAI_TIMEOUT_SECONDS` | `35` | Provider timeout in seconds, with one SDK retry |
| `RAG_TOP_K` | `4` | Maximum chunks per retrieval call |
| `RAG_MIN_SCORE` | `0.76` | Minimum cosine similarity |
| `AGENT_MAX_SEARCHES` | `3` | Maximum retrieval tool executions per question |
| `STUDENT_RAG_HOME` | `.runtime` | Catalogue, uploaded originals, vector index and model cache |

## Try the assistant

1. Open the chat in English and ask **What skills does TOPIK II assess?** Open the numbered source to read the Korean sentence and follow its NIIED link. Expand **Search activity** to inspect the actual query and category.
2. Follow up with **Which levels does it cover?** The agent receives the recent conversation and searches again.
3. Ask **What is the exact spring 2028 dormitory fee?** The starter collection has no fee for that term. Check whether the assistant abstains.
4. In **Knowledge Base**, upload a public document with a title, topic and optional publisher information. Search for one of its details. Upload the same version again to check duplicate handling.
5. Switch to **SAMPLE DATA**, index the two sample documents and ask **Where is the Cedar welcome desk?** Switch back to official sources to return to the academic corpus.

```bash
python scripts/ingest.py --query "What skills does TOPIK II assess?"
python scripts/ingest.py --corpus sample
python scripts/ingest.py --force
```

## Docker deployment

```bash
docker compose up --build -d --wait
docker compose exec assistant python scripts/ingest.py --admissions-guide
docker compose ps
```

Open [the local app](http://127.0.0.1:8501). Compose binds the host port to loopback. The named volume retains model files, original uploads and Chroma data across `docker compose down` and subsequent starts. After changing an environment setting, run `docker compose up -d` again. Stop the service with `docker compose down`.

## Testing and evaluation

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
ruff check .
ruff format --check .
python scripts/evaluate.py --mode retrieval
python scripts/evaluate.py --mode compare
```

The unit and UI suite runs offline. The retrieval benchmark runs the real local encoder and Chroma on a clean copy of the starter set. The live comparison uses the same configured OpenAI model in both conditions and makes billable API calls for answers and grading. It writes per-question outputs, citations, metrics and errors. [Experiment design and measured results](docs/evaluation.md)

## Limitations and future work

The corpus is a small dated snapshot. A PDF needs a readable text layer. A related retrieved passage can still fail to answer the question. The verifier is another model and can make mistakes in translation or entailment. The local embedded database serializes operations and is intended for local or small-scale deployment. The chat sends conversation text and retrieved excerpts to OpenAI.

Future work includes independent bilingual grading, a larger held-out corpus from additional publishers, OCR for scanned official notices and a source-review workflow for policy changes.

## Documentation and reports

- [English team report](docs/final_report_en.md)
- [Academic report in Korean](docs/final_report_ko.md)
- [Developer guide and requirement mapping](docs/requirements.md)
- [API configuration](docs/api_configuration.md)
- [Local setup and demonstration guide](docs/user_guide.md)

## License

The project code, original notes and sample test material use the MIT License. Publisher pages and external model weights retain their respective terms. [Project license](LICENSE) · [Source and model provenance](docs/sources.md)
