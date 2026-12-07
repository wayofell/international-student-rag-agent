"""Bilingual cues for document routing and cross-language keyword retrieval."""

import re

SUBMISSION = re.compile(r"submit|send|deliver|hand in|turn in|제출|접수|내야|내면", re.I)
DOCUMENT = re.compile(r"document|paperwork|papers|forms?\b|서류|문서|양식", re.I)
DESTINATION = re.compile(
    r"where|which|office|department|room|address|어디|어느|부서|호실|제출처|접수처", re.I
)
# Only classify bare routing questions. Additional content can identify a specific procedure.
GENERIC = re.compile(
    r"\b(?:which|what|where|who|department|office|room|building|address|to|at|the|a|an|"
    r"and|or|do|does|should|can|could|will|would|i|we|my|our|these|those|this|that|"
    r"documents?|paperwork|papers?|forms?|please|need|have|in|them|submit|send|deliver|hand|turn)\b|"
    r"서류|문서|양식|제출처|접수처|제출|접수|어디|어느|어떤|부서|호실|사무실|알려\s*주세요|"
    r"해야\s*(?:하나요|합니까)|하면\s*(?:되나요|됩니까)|하나요|내면|내야|되나요|"
    r"[을를에로는이가의와과]|[\s?.,!？]+",
    re.I,
)
PROCEDURE = re.compile(
    r"admission|enrol|enroll|register|registration|visa|immigra|housing|dorm|credit|scholarship|"
    r"입학|전형|등록|비자|체류|생활관|기숙사|학점|장학",
    re.I,
)


def bare_submission(question: str) -> bool:
    return bool(
        DOCUMENT.search(question)
        and SUBMISSION.search(question)
        and DESTINATION.search(question)
        and not GENERIC.sub("", question)
    )


def search_terms(query: str, question: str, supplied: tuple[str, ...]) -> tuple[str, ...]:
    """Use source-language field names, never office names, room numbers or answers."""
    text = question + " " + query
    hints = []
    if DOCUMENT.search(text) and DESTINATION.search(text) and SUBMISSION.search(text):
        hints.extend(("제출처", "제출방법"))
    if re.search(r"computer science|computing|컴퓨터", text, re.I):
        hints.extend(("컴퓨터", "소프트웨어"))
    return tuple(dict.fromkeys([*hints, *supplied]))[:4]
