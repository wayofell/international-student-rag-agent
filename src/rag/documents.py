from __future__ import annotations

import re
import unicodedata
from datetime import date
from io import BytesIO
from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit

from langchain_text_splitters import RecursiveCharacterTextSplitter
from pydantic import BaseModel, ConfigDict, Field, field_validator
from pypdf import PdfReader

from src.config import MAX_BYTES, Category

CHUNK_SIZE = 700
CHUNK_OVERLAP = 110
MAX_PAGES = 300
MAX_TEXT = 1_000_000
EXTENSIONS = {".pdf", ".txt", ".md"}


class DocumentError(ValueError):
    """Input that cannot be used as a text document."""


class Source(BaseModel):
    model_config = ConfigDict(frozen=True, str_strip_whitespace=True, extra="forbid")
    filename: str = Field(min_length=1, max_length=180)
    title: str = Field(min_length=1, max_length=180)
    english_title: str = Field(default="", max_length=180)
    category: Category
    url: str = Field(default="", max_length=2048)
    published: date | None = None
    reviewed: date | None = None
    kind: Literal["source note", "statutory text", "manual upload", "SAMPLE DATA"] = "manual upload"

    @field_validator("filename")
    @classmethod
    def safe_name(cls, name: str) -> str:
        if (
            name.startswith(".")
            or re.search(r"[/\\:\x00-\x1f\x7f]", name)
            or Path(name).suffix.lower() not in EXTENSIONS
        ):
            raise ValueError("Use a plain PDF, TXT or Markdown filename.")
        return name

    @field_validator("url")
    @classmethod
    def public_url(cls, value: str) -> str:
        if value:
            parts = urlsplit(value)
            if (
                parts.scheme != "https"
                or not parts.hostname
                or parts.username is not None
                or parts.password is not None
                or re.search(r"[\s\\<>\x00-\x1f]", value)
            ):
                raise ValueError("Enter an HTTPS source URL.")
        return value


class Chunk(BaseModel):
    text: str
    page: int | None = None


def clean(text: str) -> str:
    text = unicodedata.normalize("NFC", text.replace("\r\n", "\n").replace("\r", "\n"))
    text = "".join(c for c in text if c in "\n\t" or unicodedata.category(c) not in {"Cc", "Cf"})
    text = re.sub(r"[^\S\n]+", " ", text)
    return re.sub(r"\n[ \n]*\n", "\n\n", text).strip()


def load_pages(source: Source, data: bytes) -> list[Chunk]:
    if not 0 < len(data) <= MAX_BYTES:
        raise DocumentError("Use a non-empty document of at most 10 MiB.")
    if Path(source.filename).suffix.lower() == ".pdf":
        if not data.startswith(b"%PDF-"):
            raise DocumentError("The file has no PDF signature.")
        try:
            pdf = PdfReader(BytesIO(data))
            if pdf.is_encrypted or len(pdf.pages) > MAX_PAGES:
                raise DocumentError("Use an unencrypted PDF with at most 300 pages.")
            pages = []
            length = 0
            for i, page in enumerate(pdf.pages, 1):
                text = clean(page.extract_text() or "")
                length += len(text)
                if length > MAX_TEXT:
                    raise DocumentError("Extracted text exceeds the indexing limit.")
                if text:
                    pages.append(Chunk(text=text, page=i))
        except DocumentError:
            raise
        except Exception as exc:
            raise DocumentError("The PDF text could not be read.") from exc
    else:
        try:
            decoded = data.decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise DocumentError("Text and Markdown must use UTF-8.") from exc
        if (
            data.startswith(b"%PDF-")
            or len(decoded) > MAX_TEXT
            or re.search(r"[\x00-\x08\x0b\x0e-\x1f]", decoded)
        ):
            raise DocumentError("Use a UTF-8 text document within the extraction limit.")
        body = clean(decoded)
        pages = [Chunk(text=body)] if body else []
    if not pages:
        raise DocumentError("No readable text. For a scanned PDF, upload an OCR text version.")
    return pages


def split_pages(pages: list[Chunk]) -> list[Chunk]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", "。", " ", ""],
    )
    return [Chunk(text=t, page=p.page) for p in pages for t in splitter.split_text(p.text)]
