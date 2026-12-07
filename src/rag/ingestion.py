import csv
from pathlib import Path

from src.config import ROOT
from src.rag.documents import Source
from src.rag.store import IndexResult, Library


def starter_sources(corpus: str, data_dir: Path = ROOT / "data"):
    with (data_dir / "sources.csv").open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            if row.pop("corpus") == corpus:
                source = Source(**{k: v for k, v in row.items() if v})
                folder = "raw" if corpus == "official" else "sample"
                yield source, data_dir / folder / source.filename


def ingest_starters(library: Library, force: bool = False) -> list[IndexResult]:
    return [
        library.index(source, path.read_bytes(), force=force, bundled=True)
        for source, path in starter_sources(library.corpus)
    ]


def refresh(library: Library) -> list[IndexResult]:
    results = ingest_starters(library, force=True)
    results.extend(library.reindex_uploads())
    library.compact()
    return results
