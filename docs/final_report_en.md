# AI Assistant for International Students

| Course | Generative AI Programming, Inha Technical College |
| --- | --- |
| Instructor | Professor 이원주 |
| Team member 1 · name and student number | Kharov Farukh (202444907) |
| Team member 2 · name and student number | Ruslanbekova Aidana (202444901) |
| Team member 3 · name and student number | Sargyltaev Bekbol (202444906) |
| Evaluation date | 29 November and 3 December 2026 |

## 1. Abstract

International students may ask in English about an institution whose authoritative guidance is published in Korean. This project implements an English-Korean retrieval-augmented assistant using LangChain, a local Chroma database and an OpenAI language model. The application shows the original evidence for each substantive answer. On 3 December the RAG agent correctly answered 20/20 answerable questions in the 28-question comparison. The baseline correctly answered 10 of 20. The corpus and evaluation records are included for replication.

## 2. Introduction

An office phone number, the conditions of a dormitory absence or the scope of a language examination can depend on a specific institution or notice. Students need both a readable explanation and enough provenance to verify the answer. The interface opens in English and provides Korean as its second language.

## 3. Background and purpose

The course requires an LLM, retrieval-augmented generation, LangChain and an LLM agent. This implementation lets the model choose and reformulate a retrieval query in a bounded loop. The study asks whether source retrieval improves corpus-specific answers and whether the agent recognizes gaps in its collection.

## 4. Technology

Python runs the application and PyPDF extracts text from uploaded PDFs. A recursive splitter keeps PDF pages separate. The local multilingual E5 encoder produces 384-dimensional vectors using ONNX Runtime. Chroma stores the vectors and metadata. LangChain's agent runs on LangGraph, calls ChatOpenAI and exposes one topic-filtered retrieval tool. Streamlit provides the classroom interface.

## 5. System design

The indexing pipeline saves content hashes, original bytes, vector data and an active-revision catalogue. A file lock and write journal support safe replacement and retry. Official and fictional collections have separate indices and conversation histories.

For a question, the graph requires retrieval before accepting a factual answer. The model selects a query, category and source sentence keys. The application resolves citations and copies exact quotations. Six starter documents have source-bound English and Korean wording for administrative contacts and legal terminology. A second structured call checks whether the answer follows from its evidence. [Architecture](architecture.md)

## 6. Implementation

The official starter collection consists of eight short summaries of public guidance prepared by our team and the operative sentence of Article 20 of the Immigration Act. The sample collection contains two fictional documents for upload and isolation demonstrations. Users can inspect passages, source URLs, PDF pages when applicable and source dates.

The chat retains the last five exchanges as model context. A follow-up triggers a new search. A substantive immigration answer includes available dates and directs the user to confirm current requirements with the competent authority. The Knowledge Base accepts PDF, Markdown and UTF-8 text, supports reindexing and exposes a search preview.

## 7. Experiments and evaluation

The dataset contains ten answerable and four unanswerable questions in each language. In the direct retrieval experiment every gold document was present within the top four results for the answerable cases. The mean proportion of relevant returned passages was 0.30. In the November comparison both arms used the same configured model. The baseline's median answer latency was 1.23 seconds and the RAG agent's was 3.35 seconds. Citation accuracy for the RAG agent was 20/21 (95.2%). The current offline test suite passed 66 cases. [Method, denominators and raw observations](evaluation.md)

The December rerun scored 20/20 on answerable questions and 28/28 on answer-or-abstain decisions. In a separate live check on the admissions PDF, all eight targeted English and Korean cases matched the expected outcome, including the source pages for the application office and computing programmes. [December comparison](comparison-december.json) · [Admissions check](admissions-check.json)

## 8. Limitations and future work

The official corpus is small and date-specific. Its summaries cover selected facts, and readers can consult the original publication for full context. The answer grader and the production verifier use the same model family. Our custom evaluation questions informed iterative changes to the agent. Human validation, a larger held-out test set and OCR for scanned source files would complement this study.

## 9. Conclusion

The project delivers a runnable bilingual agent with verifiable quotations, a separately testable retrieval layer and a local persistent deployment. The live comparison quantifies a quality improvement and a latency cost on the supplied coursework dataset. A student can inspect the same Korean or English evidence that the agent selected.

## 10. References

- Primary corpus and reuse information. [Source inventory](sources.md)
- Agent execution and structured results. [LangChain agents](https://docs.langchain.com/oss/python/langchain/agents)
- Multilingual text representations. [Multilingual E5 model card](https://huggingface.co/intfloat/multilingual-e5-small)
- Vector search and provider tools. [Chroma configuration](https://docs.trychroma.com/docs/collections/configure) · [OpenAI function calling](https://developers.openai.com/api/docs/guides/function-calling)
