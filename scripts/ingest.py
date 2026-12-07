"""Index the bundled public notes or the isolated sample set."""

import argparse
import hashlib
import sys
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.config import MAX_BYTES, Settings
from src.rag.documents import DocumentError, Source
from src.rag.embeddings import ModelUnavailable
from src.rag.ingestion import ingest_starters, refresh
from src.rag.store import Library

ADMISSIONS_GUIDE = Source(
    filename="inhatc-2027-international-admissions.pdf",
    title="2027학년도 외국인 특별전형 모집요강",
    english_title="2027 International Admissions Guide",
    category="university",
    url="https://opmajors.inhatc.ac.kr/viewer/ipsi/22/fileDown1/fileDownload.do",
    reviewed="2026-12-03",
)
GUIDE_SHA256 = "69ac79ea8e89230c3a0572ae60d23f39beec8bd0ccf6207514e62cbd9e6ef81c"


def import_admissions_guide(lib: Library):
    with urlopen(ADMISSIONS_GUIDE.url, timeout=25) as response:
        data = response.read(MAX_BYTES + 1)
    if hashlib.sha256(data).hexdigest() != GUIDE_SHA256:
        raise DocumentError(
            "The admissions download differs from the reviewed edition. Check the publisher's PDF before importing it manually."
        )
    return lib.index(ADMISSIONS_GUIDE, data)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", choices=["official", "sample"], default="official")
    parser.add_argument(
        "--force", action="store_true", help="Recompute starters and stored uploads"
    )
    parser.add_argument("--query", help="Search after indexing and print ranked sources")
    parser.add_argument(
        "--admissions-guide",
        action="store_true",
        help="Add the reviewed 2027 international admissions PDF from the college website.",
    )
    args = parser.parse_args()
    if args.admissions_guide and args.corpus != "official":
        parser.error("--admissions-guide requires the official collection")
    lib = Library(Settings.load(), args.corpus)
    try:
        results = refresh(lib) if args.force else ingest_starters(lib)
        if args.admissions_guide:
            results.append(import_admissions_guide(lib))
        for result in results:
            print(
                f"{result.status:10} {result.entry.source.filename} ({result.entry.chunks} chunks)"
            )
        if args.query:
            for hit in lib.search(args.query):
                print(f"{hit.score:.3f}  {hit.source.title}\n{hit.text}\n{hit.source.url}\n")
    except (URLError, TimeoutError, DocumentError) as exc:
        print(f"Import failed: {exc}", file=sys.stderr)
        return 1
    except ModelUnavailable:
        print(
            "Embedding model unavailable. Allow the initial Hugging Face download and retry.",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
