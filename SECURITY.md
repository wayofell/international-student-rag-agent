# Security Policy

## Supported versions

Security fixes are provided for the latest release on the `main` branch.

| Version | Supported |
| --- | --- |
| `1.0.x` | Yes |

## Reporting a vulnerability

Please **do not** report security vulnerabilities through public GitHub issues.

Instead, report them privately using **GitHub Private Vulnerability Reporting** under this repository's **Security** tab (**Security -> Advisories -> Report a vulnerability**).

When reporting a vulnerability, please include:

- A clear description of the issue and its potential impact.
- Steps to reproduce or a minimal proof of concept.
- Affected files, versions, or configuration settings.

Maintainers will acknowledge reports and work on a fix before public disclosure.

## Security model and trust boundaries

Because this application processes user-uploaded documents and calls external language models, contributors and deployers should keep the following boundaries in mind:

- **Untrusted document input:** Uploaded PDF, TXT, and Markdown files, titles, conversation history, and retrieved passages are treated as untrusted data. Prompts and structured verification are designed to ignore embedded instructions (prompt injection), and the UI renders text without executing arbitrary HTML/Markdown from model output.
- **Upload validation:** Filenames, extensions, HTTPS source URLs, file signatures, encryption status, page counts (max 300 pages), byte size (max 10 MiB), and extracted text length are validated before indexing.
- **API keys and secrets:** Load `OPENAI_API_KEY` from environment variables or a local `.env` file (ignored by Git and Docker). Never commit keys or `.streamlit/secrets.toml`.
- **Data sent to OpenAI:** When an API key is configured, the user's question, up to five prior chat turns, and selected retrieved passages are sent to OpenAI for generation and verification. Do not upload sensitive or personally identifiable student records.
- **Network binding:** `docker-compose.yml` binds the Streamlit port to loopback (`127.0.0.1:8501`) by default. If you expose the service on a shared network, place it behind a reverse proxy with authentication and TLS.
