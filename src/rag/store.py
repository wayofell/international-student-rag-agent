"""Publish complete document revisions atomically. Readers only see active revisions."""

from __future__ import annotations

import hashlib
import json
import os
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Literal
from uuid import uuid4

import chromadb
from chromadb.config import Settings as ChromaSettings
from filelock import FileLock
from langchain_core.embeddings import Embeddings
from pydantic import BaseModel

from src.config import CATEGORIES, Category, Corpus, Settings
from src.rag.documents import Source, load_pages, split_pages
from src.rag.embeddings import EMBEDDING_ID, E5Embeddings
from src.topics import TOPICS

# Bump when preprocessing, chunking, or indexed text changes.
PIPELINE = "page-split700-overlap110-bilingual-v3"


class Entry(BaseModel):
    source: Source
    bundled: bool = True
    digest: str
    signature: str
    revision: str
    indexed: str
    chunks: int


class Hit(BaseModel):
    id: str
    document_sha256: str
    text: str
    score: float
    source: Source
    indexed: str
    page: int | None = None


class IndexResult(BaseModel):
    status: Literal["indexed", "updated", "unchanged", "duplicate"]
    entry: Entry


def atomic_write(path: Path, data: bytes):
    with NamedTemporaryFile(dir=path.parent, delete=False) as f:
        pending = Path(f.name)
        try:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            pending.unlink(missing_ok=True)
            raise
    try:
        os.replace(pending, path)
    finally:
        pending.unlink(missing_ok=True)


class Library:
    def __init__(
        self,
        settings: Settings,
        corpus: Corpus,
        embeddings: Embeddings | None = None,
        embedding_id: str = EMBEDDING_ID,
    ):
        if corpus not in ("official", "sample"):
            raise ValueError("Unknown corpus")
        self.settings = settings
        self.corpus = corpus
        self.embeddings = embeddings if embeddings is not None else E5Embeddings(settings.home)
        fingerprint = hashlib.sha256(embedding_id.encode()).hexdigest()[:16]
        self.directory = settings.home / corpus / fingerprint
        self.directory.mkdir(parents=True, exist_ok=True)
        self.lock = FileLock(self.directory / "library.lock", timeout=300)
        self.catalog = self.directory / "catalog.json"
        self.pending = self.directory / "pending.json"
        self.blobs = self.directory / "originals"
        self.blobs.mkdir(exist_ok=True)
        self.embedding_id = embedding_id

    def _entries(self) -> dict[str, Entry]:
        if not self.catalog.exists():
            return {}
        raw = json.loads(self.catalog.read_text(encoding="utf-8"))
        return {k: Entry.model_validate(v) for k, v in raw.items()}

    def entries(self) -> list[Entry]:
        with self.lock:
            return sorted(self._entries().values(), key=lambda e: e.source.title.casefold())

    def _recover(self, collection) -> None:
        if not self.pending.exists():
            return
        revisions = json.loads(self.pending.read_text(encoding="utf-8"))
        active = {e.revision for e in self._entries().values()}
        for revision in set(revisions) - active:
            collection.delete(where={"revision": revision})
        self.pending.unlink()

    @contextmanager
    def _collection(self) -> Iterator:
        # Embedded Chroma has one owner at a time, including CLI and UI processes.
        client = chromadb.PersistentClient(
            path=str(self.directory / "chroma"), settings=ChromaSettings(anonymized_telemetry=False)
        )
        try:
            collection = client.get_or_create_collection(
                "student_documents",
                embedding_function=None,
                configuration={"hnsw": {"space": "cosine", "num_threads": 2}},
            )
            self._recover(collection)
            try:
                yield collection
            finally:
                self._recover(collection)
        finally:
            client.close()

    def index(
        self, source: Source, data: bytes, *, force: bool = False, bundled: bool = False
    ) -> IndexResult:
        if (source.kind == "SAMPLE DATA") != (self.corpus == "sample"):
            raise ValueError("Source and corpus labels disagree.")
        pages = load_pages(source, data)
        digest = hashlib.sha256(data).hexdigest()
        signature = json.dumps(
            [source.model_dump(mode="json"), digest, PIPELINE, self.embedding_id],
            ensure_ascii=False,
            sort_keys=True,
        )
        fingerprint = hashlib.sha256(signature.encode()).hexdigest()
        with self.lock:
            entries = self._entries()
            matching = [
                key
                for key, e in entries.items()
                if e.source.filename.casefold() == source.filename.casefold()
                or (source.url and e.source.url == source.url)
            ]
            if len(matching) > 1:
                raise ValueError("Filename and URL identify different existing documents.")
            key = matching[0] if matching else source.filename.casefold()
            old = entries.get(key)
            if bundled and old and not old.bundled:
                return IndexResult(status="unchanged", entry=old)
            duplicate = next(
                (e for k, e in entries.items() if k != key and e.digest == digest), None
            )
            if duplicate:
                return IndexResult(status="duplicate", entry=duplicate)
            if old and old.signature == fingerprint and not force:
                return IndexResult(status="unchanged", entry=old)

            chunks = split_pages(pages)
            indexed = datetime.now(UTC).isoformat(timespec="seconds")
            revision = uuid4().hex if force else fingerprint
            entry = Entry(
                source=source,
                bundled=bundled,
                digest=digest,
                signature=fingerprint,
                revision=revision,
                indexed=indexed,
                chunks=len(chunks),
            )
            with self._collection() as collection:
                candidates = [revision, old.revision] if old else [revision]
                atomic_write(self.pending, json.dumps(candidates).encode())
                for start in range(0, len(chunks), 48):
                    batch = chunks[start : start + 48]
                    heading = source.title + " | " + " / ".join(TOPICS[source.category])
                    vectors = self.embeddings.embed_documents(
                        [heading + "\n" + c.text for c in batch]
                    )
                    collection.upsert(
                        ids=[f"{revision}-{n}" for n in range(start, start + len(batch))],
                        documents=[c.text for c in batch],
                        embeddings=vectors,
                        metadatas=[
                            {
                                "revision": revision,
                                "category": source.category,
                                "title": source.title,
                                "url": source.url,
                                "published": str(source.published or ""),
                                "reviewed": str(source.reviewed or ""),
                                "indexed": entry.indexed,
                                **({"page": c.page} if c.page is not None else {}),
                            }
                            for c in batch
                        ],
                    )
                if not (self.blobs / digest).exists():
                    atomic_write(self.blobs / digest, data)
                entries[key] = entry
                encoded = {k: v.model_dump(mode="json") for k, v in entries.items()}
                atomic_write(self.catalog, json.dumps(encoded, ensure_ascii=False).encode())
            return IndexResult(status="updated" if old else "indexed", entry=entry)

    def search(
        self, question: str, category: Category | None = None, *, keywords: tuple[str, ...] = ()
    ) -> list[Hit]:
        question = question.strip()
        if not question:
            return []
        if category is not None and category not in CATEGORIES:
            raise ValueError("Unknown category")
        with self.lock:
            entries = {
                e.revision: e
                for e in self._entries().values()
                if category is None or e.source.category == category
            }
            if not entries:
                return []
            with self._collection() as collection:
                options = dict(
                    query_embeddings=[self.embeddings.embed_query(question)],
                    n_results=min(self.settings.top_k, sum(e.chunks for e in entries.values())),
                    where={"revision": {"$in": list(entries)}},
                    include=["metadatas", "documents", "distances"],
                )
                # Literal queries recover pages outside the dense top K, including table rows.
                terms = tuple(
                    dict.fromkeys(k.strip() for k in keywords if 2 <= len(k.strip()) <= 64)
                )[:4]
                results = [collection.query(**options)]
                for term in terms:
                    results.append(collection.query(**options, where_document={"$contains": term}))
        hits: dict[str, Hit] = {}
        for result in results:
            for uid, body, meta, distance in zip(
                result["ids"][0],
                result["documents"][0],
                result["metadatas"][0],
                result["distances"][0],
                strict=True,
            ):
                score = max(-1.0, min(1.0, 1.0 - distance))
                if uid in hits or score < self.settings.min_score:
                    continue
                e = entries[meta["revision"]]
                hits[uid] = Hit(
                    id=uid,
                    document_sha256=e.digest,
                    text=body,
                    score=score,
                    source=e.source,
                    indexed=e.indexed,
                    page=meta.get("page"),
                )

        def rank(hit: Hit) -> float:
            matches = sum(term.casefold() in hit.text.casefold() for term in terms)
            return hit.score + 0.04 * min(matches, 3)

        return sorted(hits.values(), key=rank, reverse=True)[: self.settings.top_k]

    def reindex_uploads(self) -> list[IndexResult]:
        with self.lock:
            return [
                self.index(e.source, (self.blobs / e.digest).read_bytes(), force=True)
                for e in self._entries().values()
                if not e.bundled
            ]

    def compact(self) -> None:
        """Reclaim any inactive batches left by interrupted imports."""
        with self.lock, self._collection() as collection:
            entries = list(self._entries().values())
            active = {e.revision for e in entries}
            stored = {m["revision"] for m in collection.get(include=["metadatas"])["metadatas"]}
            for revision in stored - active:
                collection.delete(where={"revision": revision})
            digests = {e.digest for e in entries}
            for path in self.blobs.iterdir():
                if path.name not in digests and len(path.name) == 64:
                    path.unlink(missing_ok=True)
