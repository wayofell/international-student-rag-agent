from io import BytesIO

import pytest
from pydantic import ValidationError
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from src.config import MAX_BYTES
from src.rag.documents import CHUNK_SIZE, DocumentError, Source, load_pages, split_pages


def source(name="guide.md", **kw):
    return Source(filename=name, title="Guide", category="faq", **kw)


def pdf_bytes(encrypt=False, blank=False):
    doc = PdfWriter()
    for text in ("First page", "Second page"):
        page = doc.add_blank_page(width=200, height=200)
        if not blank:
            font = DictionaryObject(
                {
                    NameObject("/Type"): NameObject("/Font"),
                    NameObject("/Subtype"): NameObject("/Type1"),
                    NameObject("/BaseFont"): NameObject("/Helvetica"),
                }
            )
            page[NameObject("/Resources")] = DictionaryObject(
                {NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})}
            )
            stream = DecodedStreamObject()
            stream.set_data(f"BT /F1 12 Tf 10 100 Td ({text}) Tj ET".encode())
            page[NameObject("/Contents")] = stream
    if encrypt:
        doc.encrypt("classroom")
    out = BytesIO()
    doc.write(out)
    return out.getvalue()


@pytest.mark.parametrize("name", ["guide.md", "notes.TXT"])
def test_utf8_cleaning(name):
    assert (
        load_pages(source(name), "\ufeff한국어   text\r\n\n\nEnglish".encode())[0].text
        == "한국어 text\n\nEnglish"
    )


def test_pdf_page_metadata():
    chunks = split_pages(load_pages(source("office.pdf"), pdf_bytes()))
    assert [(c.page, c.text) for c in chunks] == [(1, "First page"), (2, "Second page")]


@pytest.mark.parametrize(
    "data", [pdf_bytes(blank=True), pdf_bytes(encrypt=True), b"%PDF-1.4\nbad", b"plain"]
)
def test_invalid_pdf(data):
    with pytest.raises(DocumentError):
        load_pages(source("x.pdf"), data)


@pytest.mark.parametrize(
    "name", ["../office.md", "a/b.txt", "/tmp/x.md", "a\\b.md", "a.exe", ".hide.md", "C:x.md"]
)
def test_reject_file_paths(name):
    with pytest.raises(ValidationError):
        source(name)


@pytest.mark.parametrize(
    "body", [b"", b"\0abc", b"\xff\xfe", b" \r\n", b"%PDF-1.7", b"a" * (MAX_BYTES + 1)]
)
def test_bad_text(body):
    with pytest.raises(DocumentError):
        load_pages(source(), body)


@pytest.mark.parametrize(
    "url", ["javascript:alert(1)", "https://user:password@example.org", "https://bad url"]
)
def test_source_url(url):
    with pytest.raises(ValidationError):
        source(url=url)


def test_chunking_keeps_page_boundary_and_overlap():
    text = " ".join(f"word{i:04d}" for i in range(320))
    chunks = split_pages(load_pages(source(), text.encode()))
    assert len(chunks) > 2
    assert all(len(c.text) <= CHUNK_SIZE and c.page is None for c in chunks)
    for left, right in zip(chunks, chunks[1:], strict=False):
        assert left.text.split()[-1] in right.text.split()[:20]
