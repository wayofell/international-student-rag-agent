from io import BytesIO
from types import SimpleNamespace

import pytest

from scripts import ingest
from src.agents.admissions import guide_claims
from src.agents.query import bare_submission
from src.rag.documents import DocumentError
from src.rag.store import Hit
from src.services.chat import ask
from tests.test_agent import Peer, transport_model


@pytest.mark.parametrize(
    "question",
    [
        "Which department and office should I submit the documents to?",
        "서류를 어느 부서에 제출하면 되나요?",
    ],
)
def test_unspecified_documents_ask_before_routing(indexed, question):
    peer = Peer()
    reply = ask(indexed, question, model=transport_model(peer))
    assert reply.status == "clarify_documents"
    assert not peer.requests and not reply.sources


def test_contextual_submission_uses_history(indexed):
    assert not bare_submission("Where do I submit my visa documents?")
    peer = Peer()
    model = transport_model(peer)
    q = "Where should I submit the documents?"
    clarification = ask(indexed, q, model=model)
    ask(indexed, "My admissions application.", [(q, clarification)], model=model)
    assert any(m["content"] == clarification.text for m in peer.requests[0]["messages"])


def guide_hit(page=4):
    return Hit(
        id=f"chunk-{page}",
        document_sha256="hash",
        text="sample",
        score=0.85,
        source=ingest.ADMISSIONS_GUIDE,
        indexed="2026-12-03",
        page=page,
    )


def test_guide_reads_field_instead_of_memorising_room():
    hit = guide_hit()
    evidence = {
        "E1.1": (hit, "• 제출처 : 본관 593호 국제교류팀"),
        "E1.2": (hit, "(Office of International Affairs, Room 593, Main building,"),
    }
    q = "Where do I submit admissions documents?"
    (claim,) = guide_claims(q, evidence, "en")
    assert "Room 593" in claim.text and claim.evidence == ["E1.1", "E1.2"]
    assert not guide_claims(q.replace("admissions", "2028 admissions"), evidence, "en")
    assert not guide_claims("Where do I submit my visa documents?", evidence, "en")


def test_programme_names_use_listed_rows_only():
    hit = guide_hit(2)
    evidence = {
        "E1.1": (hit, "컴퓨터공학과(4년제)*"),
        "E1.2": (hit, "Notes about 소프트웨어학과 applicants."),
    }
    (claim,) = guide_claims("Is there a Department of Computer Science?", evidence, "en")
    assert "컴퓨터공학과" in claim.text and claim.evidence == ["E1.1"]
    assert not guide_claims("How much is tuition for the computer science program?", evidence, "en")


def test_changed_publisher_pdf_is_not_indexed(monkeypatch):
    monkeypatch.setattr(ingest, "urlopen", lambda *a, **kw: BytesIO(b"Changed edition"))
    with pytest.raises(DocumentError, match="differs"):
        ingest.import_admissions_guide(SimpleNamespace())


def test_search_reranks_literal_hits_outside_dense_top_k(library):
    from src.rag.documents import Source

    class Vectors:
        def embed_documents(self, texts):
            return [[0.99, 0.1] if "제출처" in text else [1.0, 0.0] for text in texts]

        def embed_query(self, text):
            return [1.0, 0.0]

    store = type(library)(
        library.settings.model_copy(update={"top_k": 1}), "official", Vectors(), "rank-test"
    )
    for name, body in [
        ("rules", "Admissions overview."),
        ("address", "제출처 is the admissions destination."),
    ]:
        store.index(Source(filename=name + ".md", title=name, category="university"), body.encode())
    assert store.search("destination")[0].source.title == "rules"
    assert store.search("destination", keywords=("제출처",))[0].source.title == "address"
    assert not store.search("destination", "visa", keywords=("제출처",))


def test_phone_lookup_records_broader_search_when_needed(library):
    from src.agents.tools import TurnSearch
    from src.rag.documents import Source

    library.index(Source(filename="visa.md", title="Visas", category="visa"), b"Visa checklist.")
    library.index(
        Source(filename="help.md", title="Contact", category="faq"),
        b"The telephone number is 4567.",
    )
    search = TurnSearch(library, "Which phone number should I call?")
    passages = search.tool().invoke({"query": "telephone", "category": "visa"})
    assert "4567" in passages
    assert [(s.category, s.origin) for s in search.trace] == [("visa", "agent"), (None, "fallback")]


def test_wrong_year_is_withheld_even_if_a_model_accepts_it(indexed):
    from tests.conftest import SOURCE

    indexed.index(SOURCE, b"The spring 2026 dormitory fee is 90 credits.")
    peer = Peer(text="The dormitory fee is 90 credits.")
    result = ask(
        indexed, "What is the exact dormitory fee for spring 2028?", model=transport_model(peer)
    )
    assert result.status == "no_evidence" and not result.sources


def test_work_permission_search_spans_visa_and_employment(library):
    from src.agents.tools import TurnSearch
    from src.rag.documents import Source

    library.index(Source(filename="visa.md", title="Visa", category="visa"), b"Study categories.")
    library.index(
        Source(filename="work.md", title="Work", category="employment"),
        b"The work permit authority.",
    )
    search = TurnSearch(
        library, "D-2 체류자격으로 아르바이트를 시작하려면 누구의 허가가 필요한가요?"
    )
    passages = search.tool().invoke({"query": "work permit", "category": "visa"})
    assert "work permit authority" in passages
    assert [s.category for s in search.trace] == ["visa", None]
