from scripts.evaluate import cases, compare_case, comparison_summary, retrieval_summary
from src.rag.ingestion import starter_sources
from tests.conftest import KOREAN
from tests.test_agent import Peer, transport_model


def test_gold_files_and_language_balance():
    rows = cases()
    files = {s.filename for s, _ in starter_sources("official")}
    assert len({r["id"] for r in rows}) == len(rows) >= 20
    assert {r["language"] for r in rows} == {"en", "ko"}
    for language in {"en", "ko"}:
        subset = [r for r in rows if r["language"] == language]
        assert any(r["gold"] for r in subset) and any(not r["gold"] for r in subset)
    assert all(set(r["gold"]) <= files for r in rows)


def test_metrics_account_for_missing_and_multiple_gold_sources():
    rows = [
        {"recall_at_k": 0.5, "retrieval_relevance": 0.25, "latency_ms": 10},
        {"recall_at_k": None, "retrieval_relevance": None, "latency_ms": 20},
    ]
    summary = retrieval_summary(rows)
    assert summary["recall_at_k"] == 0.5 and summary["median_ms"] == 15
    comparison = comparison_summary(
        [
            {"status": "error"},
            {
                "status": "ok",
                "correct": False,
                "grounded": None,
                "abstention_correct": False,
                "latency_ms": 12,
                "citations": [],
                "correct_citations": 0,
            },
        ]
    )
    assert comparison["errors"] == 1 and comparison["answer_correctness"] == 0
    assert comparison["citation_accuracy"] is None and comparison["groundedness"] is None


def test_both_live_paths_with_scripted_provider(indexed):
    import json

    peer = Peer()
    agent_response = peer.respond

    def respond(body):
        schema = body.get("response_format", {}).get("json_schema", {}).get("name")
        if schema == "Baseline":
            result = {"abstain": False, "answer": "Apply by 22:00."}
        elif schema == "Grade":
            result = {"correct": True, "grounded": True}
        else:
            return agent_response(body)
        return {"role": "assistant", "content": json.dumps(result, ensure_ascii=False)}

    peer.respond = respond
    model = transport_model(peer)
    case = {
        "id": "probe",
        "language": "en",
        "question": "How do I request an overnight absence?",
        "gold": ["housing.md"],
        "reference": "Apply online by 22:00.",
    }
    for condition in ("no_rag", "rag"):
        result = compare_case(indexed, model, case, condition, {"housing.md": KOREAN})
        assert result["status"] == "ok" and result["correct"] and result["grounded"]
        assert len(result["citations"]) == int(condition == "rag")
