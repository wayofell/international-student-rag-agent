"""English and Korean language support, including offline service messages."""

import re
import unicodedata
from typing import Literal

Language = Literal["en", "ko"]
NAMES = {"en": "English", "ko": "한국어"}
LEGAL_WORDS = re.compile(
    r"visa|immigra|foreign resident|work permit|part.time|register.*korea|d[-‐‑– ]?[24]\b|"
    r"비자|체류|출입국|외국인등록|취업|아르바이트|시간제근로",
    re.I,
)


def unsupported_script(text: str) -> bool:
    letters = [unicodedata.name(c, "") for c in text if c.isalpha()]
    return bool(letters) and not any("LATIN" in name or "HANGUL" in name for name in letters)


def language_hint(text: str, fallback: Language = "en") -> Language:
    hangul = len(re.findall("[가-힣ㄱ-ㅎㅏ-ㅣ]", text))
    latin_words = re.findall(r"\b[A-Za-z]*[a-z][A-Za-z]*\b", text)
    if hangul and len(latin_words) <= hangul:
        return "ko"
    if latin_words:
        return "en"
    return fallback


TEXT = {
    "empty": ("Enter a question.", "질문을 입력해 주세요."),
    "too_long": (
        "Shorten your question to 2,000 characters.",
        "질문을 2,000자 이내로 줄여 주세요.",
    ),
    "empty_library": (
        "Index documents in the Knowledge Base to start searching.",
        "자료실에서 문서를 색인하면 검색할 수 있습니다.",
    ),
    "no_key": (
        "Document search is available. Set OPENAI_API_KEY to generate an answer.",
        "문서 검색을 이용할 수 있습니다. 답변 생성에는 OPENAI_API_KEY 설정이 필요합니다.",
    ),
    "clarify_documents": (
        "Which documents are you submitting: an admissions application, housing paperwork, visa documents, or something else?",
        "어떤 서류를 제출하시나요? 입학 지원, 생활관, 비자 또는 다른 업무인지 알려 주세요.",
    ),
    "no_evidence": (
        "I couldn’t find enough evidence in this library to answer.",
        "현재 자료에서 답을 뒷받침할 근거를 충분히 찾지 못했습니다.",
    ),
    "unavailable": (
        "The answer service is temporarily unavailable. Please retry.",
        "현재 답변 서비스를 이용할 수 없습니다. 잠시 후 다시 시도해 주세요.",
    ),
    "search_error": (
        "Document search is unavailable. Check the local index and embedding model.",
        "문서 검색을 사용할 수 없습니다. 로컬 색인과 임베딩 모델을 확인해 주세요.",
    ),
    "legal": (
        "Confirm the current requirements with the Korean immigration authority before acting.",
        "신청 전 관할 출입국·외국인관서에 최신 요건을 확인하세요.",
    ),
    "reviewed": ("Source checked", "출처 확인일"),
    "published": ("Published", "공표일"),
    "indexed": ("Indexed", "색인일"),
    "unknown": ("unspecified", "미기재"),
    "language": (
        "Please ask your question in English or Korean.",
        "한국어 또는 영어로 질문해 주세요.",
    ),
}


def tr(key: str, language: Language) -> str:
    return TEXT[key][list(NAMES).index(language)]
