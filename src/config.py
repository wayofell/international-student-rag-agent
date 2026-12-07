from __future__ import annotations

import os
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from pydantic import BaseModel, ConfigDict, Field, SecretStr

ROOT = Path(__file__).resolve().parents[1]
Corpus = Literal["official", "sample"]
Category = Literal[
    "university", "academics", "dormitory", "topik", "visa", "employment", "residence", "faq"
]
CATEGORIES = (
    "university",
    "academics",
    "dormitory",
    "topik",
    "visa",
    "employment",
    "residence",
    "faq",
)
LEGAL = {"visa", "employment", "residence"}
MAX_BYTES = 10 * 1024 * 1024
MAX_QUESTION = 2000


class Settings(BaseModel):
    model_config = ConfigDict(frozen=True)
    home: Path = ROOT / ".runtime"
    api_key: SecretStr = SecretStr("")
    model: str = Field(default="gpt-4.1-mini", min_length=1)
    timeout: float = Field(default=35, ge=1, le=180)
    top_k: int = Field(default=4, ge=1, le=12)
    min_score: float = Field(default=0.76, ge=-1, le=1)
    max_searches: int = Field(default=3, ge=1, le=6)

    @classmethod
    def load(cls) -> Settings:
        load_dotenv(ROOT / ".env", override=False)
        return cls(
            home=(ROOT / os.getenv("STUDENT_RAG_HOME", ".runtime")).resolve(),
            api_key=SecretStr(os.getenv("OPENAI_API_KEY", "").strip()),
            model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
            timeout=float(os.getenv("OPENAI_TIMEOUT_SECONDS", "35")),
            top_k=int(os.getenv("RAG_TOP_K", "4")),
            min_score=float(os.getenv("RAG_MIN_SCORE", "0.76")),
            max_searches=int(os.getenv("AGENT_MAX_SEARCHES", "3")),
        )
