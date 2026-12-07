# Evaluation

## Design

On 29 November 2026 the project evaluated 28 fixed questions, 14 in English and 14 in Korean. Each language contributes ten answerable cases and four deliberate gaps. Each case has a reference answer and a list of relevant starter filenames. One case requires information from two documents. The experiment rebuilds an isolated official collection from eight source notes and one statutory extract. Each short source fits in one chunk. Uploaded files, sample documents and conversation history are excluded. [Questions and gold references](../data/evaluation.jsonl)

The retrieval-only run sends the original question directly to the local E5 encoder and Chroma. The live comparison uses `gpt-4.1-mini` for both conditions. The baseline receives the question and may answer or abstain. The RAG agent receives access to its retrieval tool and the ordinary citation and verification pipeline. A separate request to the same model grades each substantive answer against the reference and gold passages without seeing the condition name. It checks the language as part of correctness. These are model-graded results on a small custom evaluation set.

## November 2026 comparison

| Measure | Model without RAG | RAG agent |
| --- | ---: | ---: |
| Correct answers on 20 answerable questions | 10/20 (50.0%) | 19/20 (95.0%) |
| Grounded substantive answers | 10/17 (58.8%) | 19/19 (100%) |
| Citations to gold documents | N/A | 20/21 (95.2%) |
| Correct answer/abstain decisions | 25/28 (89.3%) | 27/28 (96.4%) |
| Median response latency | 1.23 s | 3.35 s |
| 95th-percentile latency | 1.89 s | 5.30 s |
| Completed requests per condition | 28/28 | 28/28 |

The direct retriever obtained **Recall@4 of 1.00** and **retrieval relevance of 0.30** on the 20 answerable cases. Median search latency was 19.20 ms and p95 was 29.14 ms over all 28 questions. Seven of the eight deliberately unanswerable questions still returned at least one passage above the threshold. A high recall therefore coexists with substantial irrelevant context. [Raw retrieval results](retrieval-results.json)

In the first bilingual run, the agent gave the main switchboard as the course-registration contact (Q08). The release ties campus contact wording to the source and checks for the requested departmental responsibility. Q08 then cited the academic notice with the correct number. On Q16 the agent abstained on credit recognition although the answer was available. This was the remaining missed answer. It abstained on all eight genuine gaps. Q26 also cited the statute in addition to the gold employment guide, accounting for the one non-gold reference. The released run reused the completed baseline from the same model, corpus hashes and question file, then measured the revised agent on all 28 cases. Both records are available for inspection. [First comparison](comparison-first-run.json) · [Released comparison and per-question traces](comparison-results.json)

## Metric definitions

- **Recall@K** is the mean proportion of gold documents present among each answerable question's top K returned chunks. Retrieval relevance is the mean fraction of returned chunks belonging to gold documents. An answerable query with zero returns contributes zero to both.
- **Answer correctness** is the fraction of answerable questions whose response passes the grader's factual, completeness and language checks. An abstention on an answerable question scores zero.
- **Groundedness** is the fraction of substantive answers whose factual statements the grader finds supported by the gold passages. An abstention has no statement to assess. The baseline is evaluated against the same external passages.
- **Citation accuracy** is the number of displayed references to a labelled gold document divided by all displayed references. The runtime additionally enforces valid sentence keys. This document-level metric can penalize an additional relevant source outside the gold list.
- **Abstention accuracy** compares the published decision with the corpus answerability label for every question. Provider or grading failures are counted separately and excluded from quality scores.
- **Latency** uses a monotonic clock. The RAG measurement includes retrieval, generation and the production verifier. The separate research grader and initial indexing are outside the timing interval. The median and nearest-rank p95 are reported.

## December 2026 release check

On 3 December, the revised agent answered all 28 benchmark requests without a provider error. On the 20 answerable questions it received 20/20 correct, with the previously recorded model-only baseline at 10/20. Its answer-or-abstain decision matched the label on 28/28 questions. Of 22 displayed citations, 21 referred to labelled documents. Median end-to-end time was 3.86 seconds. Missed answerable case IDs: none. The direct retrieval check still found all gold files in the top four, with mean relevance of 0.30. This is a repeat of the development set, with the same baseline and model-based grader. [Full December results](comparison-december.json)

Two intermediate builds each scored 18/20 during diagnosis. They exposed missed contacts when a search stayed inside the visa category and an unnecessary clarification about legal authority. These observations informed the final changes, so the release score is a development-set result.

A separate eight-turn check ran against the Docker service with the 21-page admissions guide loaded. The two initial routing questions received clarification, both follow-ups and the explicit admissions question cited Room 412 on page 4, and both computing questions identified the Korean programme names on page 2. The fee question for spring 2028 received an abstention. These targeted regression cases cover known failures and are reported separately from the 28-question benchmark. [Recorded answers, expected pages and queries](admissions-check.json)

## Reproduction

```bash
python scripts/evaluate.py --mode retrieval
python scripts/evaluate.py --mode compare
```

The live comparison calls OpenAI and requires a key. To reuse the accompanying baseline after an agent-only change, run `python scripts/evaluate.py --mode compare --baseline-from docs/comparison-first-run.json --output docs/repeat-results.json`. Both modes export raw JSON. API model behavior and latency can vary across runs.

## Software validation

The offline suite passed **66 tests on 3 December 2026**. Tests exercise PDF page extraction, text normalization, chunk overlap, updates, retries, active-revision recovery, filtered retrieval, tool requirements, English/Korean responses, forged citations, prompt injection, source-bound translations, missing keys, simulated timeouts and rate limits. Streamlit AppTest covers upload, search, chat history, language selection and corpus isolation. The real Docker service also answered an English TOPIK question with a Korean quotation and a link to NIIED. The CI workflow is supplied for subsequent repository pushes.

The labelled questions were used during development, including diagnosis of an academic-office mistake. A larger unseen set and independent bilingual human graders would be required to estimate performance for new students. The live benchmark does not measure resistance to all document attacks or establish the accuracy of individual immigration advice.
