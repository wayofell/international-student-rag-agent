import hashlib
import re

import pytest
from langchain_core.embeddings import Embeddings

from src.config import Settings
from src.rag.documents import Source
from src.rag.store import Library


class TestVectors(Embeddings):
    """Small deterministic token vectors for mechanics tests only."""

    __test__ = False

    def embed_query(self, text):
        vector = [0.0] * 48
        for word in re.findall(r"\w+", text.lower()):
            index = int.from_bytes(hashlib.blake2s(word.encode(), digest_size=2).digest(), "big")
            vector[index % len(vector)] += 1
        return vector

    def embed_documents(self, texts):
        return [self.embed_query(text) for text in texts]


@pytest.fixture
def library(tmp_path):
    return Library(Settings(home=tmp_path, min_score=-1), "official", TestVectors(), "test-vectors")


KOREAN = "단기 외박은 당일 22시까지 온라인으로 신청한다."
SOURCE = Source(
    filename="housing.md",
    title="Housing office",
    category="dormitory",
    url="https://dorm.inhatc.ac.kr/",
    reviewed="2026-11-29",
)


@pytest.fixture
def indexed(library):
    library.index(SOURCE, KOREAN.encode())
    return library
