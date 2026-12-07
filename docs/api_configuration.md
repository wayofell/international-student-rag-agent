# API configuration

Set `OPENAI_API_KEY` in the process environment or in `.env` beside `app.py`. Start a new local configuration with `cp -n .env.example .env` and enter the key in your editor. A process environment variable takes precedence. The selected OpenAI model must support function calling and structured output. [OpenAI quickstart](https://developers.openai.com/api/docs/quickstart)

| Setting | Accepted values |
| --- | --- |
| `OPENAI_MODEL` | Model available to the API project. The default is `gpt-4.1-mini`. |
| `OPENAI_TIMEOUT_SECONDS` | 1-180 seconds per request, with one SDK retry |
| `AGENT_MAX_SEARCHES` | 1-6 retrieval executions per question |
| `RAG_TOP_K` | 1-12 returned chunks per search |
| `RAG_MIN_SCORE` | Cosine similarity from −1 to 1 |
| `STUDENT_RAG_HOME` | Directory for persistent data. Relative paths resolve from the project root. |

Restart Streamlit after changing settings. With Compose, run `docker compose up -d` to apply new container environment values. To check that a key is available:

```bash
python -c "from src.config import Settings; print(bool(Settings.load().api_key.get_secret_value()))"
```

One typical single-search answer uses a model call to select the tool, a call to draft claims and a call to verify them. Reformulations and language corrections can add calls. Live evaluation also pays for independent grading requests to the configured model.

OpenAI receives the question, limited chat history and selected public passages for generation and verification. For the benchmark, the application always uses an isolated copy of the bundled official corpus. Locally uploaded documents do not enter that experiment.

The E5 encoder runs locally on CPU. Its first use downloads and verifies the tokenizer and quantized ONNX model. Subsequent indexing and searching use local files. A session with no OpenAI key can still ingest, search and display excerpts. Use `docker compose config --quiet` to validate configuration without printing environment values. [Model card](https://huggingface.co/intfloat/multilingual-e5-small)
