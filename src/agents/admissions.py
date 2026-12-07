"""Read labelled fields and programme rows from retrieved admissions guides."""

import re

from src.agents.policy import Claim
from src.agents.query import DESTINATION, SUBMISSION
from src.rag.store import Hit
from src.services.language import Language

GUIDE = re.compile(r"모집요강|admissions guide", re.I)
ADMISSION = re.compile(r"admissions?|입학|모집요강|특별전형", re.I)
COMPUTING = re.compile(r"computer science|computing|컴퓨터", re.I)
PROGRAMME = re.compile(r"department|program|major|학과|전공", re.I)
OTHER_DETAIL = re.compile(
    r"fees?|tuition|cost|deadline|scholarship|eligib|professor|phone|email|"
    r"등록금|장학|마감|자격|교수|전화|이메일",
    re.I,
)
PROGRAMME_ROW = re.compile(r"([A-Za-z가-힣·]+(?:학과|전공))\s*(?:\(\s*\d+년제\s*\))?\s*\*?")


def guide_claims(
    question: str, evidence: dict[str, tuple[Hit, str]], lang: Language
) -> list[Claim]:
    if OTHER_DETAIL.search(question):
        return []
    location = (
        ADMISSION.search(question) and SUBMISSION.search(question) and DESTINATION.search(question)
    )
    programmes = COMPUTING.search(question) and PROGRAMME.search(question)
    if not location and not programmes:
        return []
    years = set(re.findall(r"\b20\d{2}|20\d{2}(?=학년도)", question))
    groups = {}
    for key, (hit, line) in evidence.items():
        title = hit.source.title + " " + hit.source.english_title
        if GUIDE.search(title) and all(year in title for year in years):
            groups.setdefault(hit.document_sha256, []).append((key, line.strip(), hit))
    if len(groups) != 1:
        return []
    rows = next(iter(groups.values()))
    if location:
        for key, line, hit in rows:
            match = re.fullmatch(r"[•·\s-]*제출처\s*[:：]\s*(.+)", line)
            if not match:
                continue
            if lang == "ko":
                return [
                    Claim(text="지원서류 제출처는 다음과 같습니다. " + match[1], evidence=[key])
                ]
            for english_key, english, other in rows:
                if (
                    other.id == hit.id
                    and english.startswith("(")
                    and re.search(r"\bRoom\s+[\w-]+", english, re.I)
                ):
                    return [
                        Claim(
                            text="Submit the application documents to "
                            + english.strip("(), ")
                            + ".",
                            evidence=[key, english_key],
                        )
                    ]
    if programmes:
        names = {}
        for key, line, _ in rows:
            row = PROGRAMME_ROW.fullmatch(line)
            if row and re.search("컴퓨터|소프트웨어", row[1]):
                names.setdefault(row[1], key)
        if names:
            listing = ", ".join(names)
            text = (
                f"The guide lists computing-related programmes ({listing}). These Korean entries do not establish an exact English title of “Department of Computer Science”."
                if lang == "en"
                else f"모집요강에 기재된 관련 학과는 다음과 같습니다. {listing}."
            )
            return [Claim(text=text, evidence=list(names.values())[:4])] if len(names) <= 4 else []
    return []
