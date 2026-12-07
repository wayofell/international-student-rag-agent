"""Source-bound renderings of selected legal and campus-contact sentences."""

import json
import re
from functools import cache

from src.agents.policy import Claim
from src.config import ROOT
from src.rag.store import Hit
from src.services.language import Language

CONTACT = re.compile(r"전화|연락|문의|담당|부서|number|phone|office|contact|who handles", re.I)
CONTACT_TOPICS = (
    re.compile(r"수강\s*신청|course (?:registration|enrol+l?ment)", re.I),
    re.compile(r"학점\s*인정|credit recognition|recognition of credits", re.I),
)


def supports_contact(question: str, references: list[str]) -> bool:
    """A general switchboard cannot substantiate a named academic office's contact."""
    if not CONTACT.search(question):
        return True
    return all(
        any(topic.search(quote) for quote in references)
        for topic in CONTACT_TOPICS
        if topic.search(question)
    )


@cache
def wording():
    return json.loads((ROOT / "data/source_wording.json").read_text(encoding="utf-8"))


def render_claims(
    claims: list[Claim], evidence: dict[str, tuple[Hit, str]], lang: Language
) -> list[Claim]:
    output = []
    quoted = set()
    for claim in claims:
        translations = []
        for key in claim.evidence:
            hit, sentence = evidence[key]
            text = wording().get(hit.document_sha256, {}).get(sentence, {}).get(lang)
            if not text or hit.source.kind not in {"source note", "statutory text"}:
                break
            translations.append((key, text))
        else:
            for key, text in translations:
                if key not in quoted:
                    output.append(Claim(text=text, evidence=[key]))
                    quoted.add(key)
            continue
        output.append(claim)
    return output
