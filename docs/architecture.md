# System architecture

The assistant uses a LangChain tool-calling agent backed by LangGraph, a local multilingual E5 encoder and persistent Chroma storage. English is the default interface language. Students can also select Korean and ask questions in either language. [Architecture diagram](../README.md#architecture)

## One chat turn

1. Streamlit passes the latest question and up to five earlier turns to the chat service. The original question and earlier verified answers resolve references such as "it" in a follow-up. Each active collection has separate session history.
2. For a bare document-submission question without a procedure in context, the app asks which paperwork the student means. A clarification stays in the session history. On the first model call for a factual answer, middleware supplies only `search_documents` and requires a tool call. The model chooses a standalone query and an optional category. It can search again with another category or a translation. The tool execution budget and the graph recursion limit bound the turn.
3. The tool encodes the query locally, searches the active revisions in the chosen category, and returns up to K passages above a cosine similarity threshold. The tool can also request up to four literal terms from the language of the source. Chroma searches matching passages as well as dense neighbours. Candidates must pass the cosine threshold; each matching term adds 0.04 to the ranking score, up to three terms. The UI displays the original cosine score. A category-limited telephone lookup can widen to all topics within the search budget. A work-permission query restricted to visa or residence also searches across topics. Each retrieved sentence gets a turn-local key.
4. The agent submits a typed draft. Every claim must identify at least one retrieved sentence. The server rejects unknown keys and inline model-authored references. It builds numbered references with publisher URLs and original PDF page numbers from stored metadata. A malformed exchange can end in abstention. If no model-selected retrieval executed, a general fallback search is recorded before that abstention.
5. The language check can request one correction while preserving citation keys. For four bundled immigration and employment documents and two campus-contact documents, matching legal sentences have fixed English and Korean wording tied to the document hash and exact original sentence. A later edition with different bytes requires new wording. Other source material follows the regular generation and verification path.
6. For qualified questions about an admissions guide, the application can read a labelled submission destination and matching programme rows from the retrieved evidence. Korean programme names stay in their original spelling. The guide title and passages supply the dates used to check year-specific questions. A separate structured model call checks the answer against its question and cited passages. A failed check yields an abstention. Confirmed legal responses include source dates and a reminder to check current requirements with the competent authority. Infrastructure errors have a separate status.

## Index lifecycle

| Stage | Implementation |
| --- | --- |
| Input | File extension, plain filename, byte size, UTF-8 or PDF signature, readable text, page count and extracted-text length are checked. PDF pages are numbered from one. |
| Chunking | Text is normalized to NFC. The recursive splitter works per page, with 700 characters per chunk and up to 110 characters of overlap. TXT and Markdown have no synthetic page number. |
| Embeddings | The passage encoder sees the original title, bilingual topic names and text. E5 uses retrieval prefixes, attention-masked average pooling and L2 normalization. The 384-dimensional INT8 model runs on CPU. |
| Ranking | Chroma uses cosine distance. The displayed score is one minus distance. The default retrieves up to four passages at a minimum score of 0.76. |
| Publication | A content hash identifies duplicate bytes. A revision fingerprint also covers metadata, encoder and preprocessing. The original bytes and all vectors are written before the catalogue is atomically replaced. |
| Recovery | A file lock coordinates CLI and UI access. A small transaction journal records affected revisions. Reopening reconciles unfinished writes against the published catalogue. A forced rebuild uses fresh revisions and cleans up stale storage. |

A changed document with the same filename or publisher URL updates the logical entry. An identical copy under another filename is recognized by content. A manual revision that supersedes a starter survives a subsequent rebuild. Failed batch imports can be retried per document. The official and sample corpora have separate catalogues, Chroma databases, originals and histories.

## Trust boundaries

The model's only application tool reads the selected local collection. Uploaded text, titles, past messages and returned passages are untrusted input. The system and verification instructions reject commands embedded in source data. The application assembles citations itself and displays user and model text without executing markup. Source URL validation checks HTTPS syntax. For manual uploads, the operator supplies provenance and is responsible for the document's authenticity and reuse rights.

The key is loaded from the environment. Provider timeouts and retries are bounded. Application logs record the error class. LangSmith tracing is disabled around generation. OpenAI receives the question, limited history and retrieved evidence used for the answer.

## References

- [LangChain agents](https://docs.langchain.com/oss/python/langchain/agents) · [Middleware](https://docs.langchain.com/oss/python/langchain/middleware/custom) · [Structured output](https://docs.langchain.com/oss/python/langchain/structured-output)
- [ChatOpenAI](https://docs.langchain.com/oss/python/integrations/chat/openai) · [OpenAI function calling](https://developers.openai.com/api/docs/guides/function-calling)
- [Recursive text splitter](https://docs.langchain.com/oss/python/integrations/splitters/recursive_text_splitter) · [Chroma configuration](https://docs.trychroma.com/docs/collections/configure) · [Metadata filters](https://docs.trychroma.com/docs/querying-collections/metadata-filtering)
- [PyPDF text extraction](https://pypdf.readthedocs.io/en/latest/user/extract-text.html) · [Streamlit file upload](https://docs.streamlit.io/develop/api-reference/widgets/st.file_uploader) · [Streamlit testing](https://docs.streamlit.io/develop/api-reference/app-testing)
