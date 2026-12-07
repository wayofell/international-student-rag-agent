import json
from concurrent.futures import ThreadPoolExecutor

import pytest

from src.rag.documents import Source
from src.rag.ingestion import ingest_starters, refresh
from src.rag.store import Library
from tests.conftest import KOREAN, SOURCE, TestVectors


def test_idempotence_updates_metadata_and_removes_old_revision(indexed):
    original = indexed.entries()[0]
    assert indexed.index(SOURCE, KOREAN.encode()).status == "unchanged"
    copy = SOURCE.model_copy(update={"filename": "alias.md", "url": ""})
    assert indexed.index(copy, KOREAN.encode()).status == "duplicate"
    revised = SOURCE.model_copy(update={"category": "academics"})
    update = indexed.index(revised, b"Registration now uses a different desk.")
    assert update.status == "updated"
    assert len(indexed.entries()) == 1
    assert not indexed.search("overnight", "dormitory")
    h = indexed.search("Registration", "academics")[0]
    assert h.id.startswith(update.entry.revision) and not h.id.startswith(original.revision)
    assert h.source.url == SOURCE.url and h.page is None
    assert indexed.index(revised, b"Registration now uses a different desk.").status == "unchanged"


def test_concurrent_ingestion(indexed):
    with ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(lambda _: indexed.index(SOURCE, b"Changed rule"), range(3)))
    assert sorted(r.status for r in results) == ["unchanged", "unchanged", "updated"]
    assert len(indexed.search("rule")) == 1


def test_failed_batch_leaves_last_published_document_searchable(indexed, monkeypatch):
    original = indexed.entries()[0]
    previous = indexed.embeddings.embed_documents
    calls = 0

    def fail_second(texts):
        nonlocal calls
        calls += 1
        if calls == 2:
            raise RuntimeError("simulated interruption")
        return previous(texts)

    monkeypatch.setattr(indexed.embeddings, "embed_documents", fail_second)
    body = ("lorem ipsum " * 4200).encode()
    with pytest.raises(RuntimeError, match="interruption"):
        indexed.index(SOURCE, body)
    assert indexed.entries()[0] == original
    assert [h.text for h in indexed.search("rules")] == [KOREAN]
    monkeypatch.setattr(indexed.embeddings, "embed_documents", previous)
    assert indexed.index(SOURCE, body).status == "updated"
    indexed.compact()
    assert indexed.entries()[0].chunks > 48


def test_journal_recovery_on_reopen(indexed):
    current = indexed.entries()[0].revision
    with indexed.lock, indexed._collection() as collection:
        collection.upsert(
            ids=["abandoned-0"],
            documents=["uncommitted note"],
            embeddings=[indexed.embeddings.embed_query("note")],
            metadatas=[{"revision": "abandoned", "category": "dormitory"}],
        )
    indexed.pending.write_text(json.dumps([current, "abandoned"]))
    assert [h.text for h in indexed.search("housing")] == [KOREAN]
    assert not indexed.pending.exists()
    with indexed.lock, indexed._collection() as collection:
        assert collection.get(where={"revision": "abandoned"})["ids"] == []


def test_persistence_topk_cutoff_and_scopes(indexed):
    ingest_starters(indexed)
    reopened = Library(
        indexed.settings.model_copy(update={"top_k": 2}), "official", TestVectors(), "test-vectors"
    )
    assert len(reopened.search("employment")) == 2
    assert all(h.source.category == "topik" for h in reopened.search("TOPIK", "topik"))
    strict = Library(
        indexed.settings.model_copy(update={"min_score": 1.0}),
        "official",
        TestVectors(),
        "test-vectors",
    )
    assert strict.search("unrelated nonsense") == []
    assert not reopened.search(" ")
    sample = Library(indexed.settings, "sample", TestVectors(), "test-vectors")
    assert not sample.entries()
    ingest_starters(sample)
    assert all(h.source.kind == "SAMPLE DATA" for h in sample.search("Cedar"))
    assert all(h.source.kind != "SAMPLE DATA" for h in reopened.search("Cedar"))
    with pytest.raises(ValueError, match="labels"):
        sample.index(SOURCE, KOREAN.encode())


def test_refresh_preserves_manual_replacement(library):
    ingest_starters(library)
    source = Source(filename="topik.md", title="New edition", category="topik")
    library.index(source, b"Updated examination note")
    refresh(library)
    h = library.search("examination", "topik")[0]
    assert h.text == "Updated examination note"
    assert h.source.title == "New edition"
