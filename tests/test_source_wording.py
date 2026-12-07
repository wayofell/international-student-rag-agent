import hashlib

from src.agents.policy import Claim
from src.agents.source_wording import render_claims, supports_contact, wording
from src.rag.ingestion import ingest_starters, starter_sources


def test_all_fixed_translations_match_exact_official_sentences():
    originals = {
        hashlib.sha256(p.read_bytes()).hexdigest(): p.read_text(encoding="utf-8")
        for _, p in starter_sources("official")
    }
    assert len(wording()) == 6
    for digest, entries in wording().items():
        for sentence, translations in entries.items():
            assert sentence in originals[digest]
            assert set(translations) == {"en", "ko"}
            assert all(translations.values())


def test_switchboard_does_not_prove_a_departmental_number():
    question = "What number handles course registration?"
    assert not supports_contact(question, ["학교 대표 전화번호는 032-870-2114이다."])
    assert supports_contact(question, ["수강신청 문의는 학사지원팀의 032-870-2034로 안내한다."])


def test_legal_authority_is_rendered_from_selected_source(library):
    ingest_starters(library)
    hit = next(
        h for h in library.search("허가", "employment") if h.source.filename == "article20.txt"
    )
    claim = Claim(text="Apply to an invented foreign authority.", evidence=["E1.1"])
    out = render_claims([claim], {"E1.1": (hit, hit.text)}, "en")
    assert len(out) == 1
    assert "Minister of Justice" in out[0].text
    assert out[0].evidence == ["E1.1"]
    edited = hit.model_copy(update={"document_sha256": "changed"})
    assert render_claims([claim], {"E1.1": (edited, hit.text)}, "en") == [claim]
