from src.services.language import NAMES
from src.topics import TOPICS

LABELS = {
    "app": ("AI Assistant for International Students", "외국인 유학생을 위한 RAG 기반 AI 에이전트"),
    "chat": ("Chat", "대화"),
    "kb": ("Knowledge Base", "자료실"),
    "language": ("Interface language", "화면 언어"),
    "library": ("Collection", "자료 모음"),
    "official": ("Official sources", "공식 출처"),
    "sample": ("SAMPLE DATA", "SAMPLE DATA"),
    "sample_note": ("Fictional classroom materials.", "수업용 가상 자료입니다."),
    "new": ("New chat", "새 대화"),
    "clear": ("Clear this chat", "현재 대화 비우기"),
    "history": ("Chat history", "대화 기록"),
    "docs": ("Documents", "문서"),
    "chunks": ("Passages", "문서 조각"),
    "topics": ("Topics", "주제"),
    "hero": ("What would you like to know?", "무엇이 궁금하신가요?"),
    "intro": (
        "Ask about college life, Korean exams or your stay in Korea. Open a source to read "
        "the passage behind an answer.",
        "대학 생활, 한국어 시험, 한국 체류에 대해 물어보세요. 출처를 열면 답변의 근거를 확인할 수 있습니다.",
    ),
    "ask": ("Ask a question…", "질문을 입력하세요…"),
    "working": ("Searching the collection…", "자료를 확인하고 있습니다…"),
    "sources": ("Sources", "근거 자료"),
    "matches": ("Retrieved passages", "검색된 문서 조각"),
    "open": ("Open publisher’s page", "원문 사이트 열기"),
    "page": ("Page", "쪽"),
    "score": ("Cosine similarity", "코사인 유사도"),
    "trace": ("Search activity", "검색 기록"),
    "all": ("All topics", "전체 주제"),
    "catalog": ("Indexed documents", "색인된 문서"),
    "empty": (
        "The collection is empty. Index the starter documents or upload a file.",
        "자료가 없습니다. 기본 자료를 색인하거나 파일을 올리세요.",
    ),
    "index": ("Index starter documents", "기본 자료 색인"),
    "refresh": ("Rebuild collection", "자료 다시 색인"),
    "saved": ("Index ready", "색인 준비 완료"),
    "duplicate": ("This document is already indexed.", "이미 색인된 문서입니다."),
    "upload": ("Upload a document", "문서 올리기"),
    "upload_note": (
        "Use public material you have permission to process. The chat sends selected "
        "passages to OpenAI.",
        "처리할 권한이 있는 공개 자료를 사용하세요. 질문 시 선택된 근거가 OpenAI로 전송됩니다.",
    ),
    "file": ("PDF, TXT or Markdown · up to 10 MiB", "PDF, TXT, Markdown · 최대 10 MiB"),
    "title": ("Document title", "문서 제목"),
    "category": ("Topic", "주제"),
    "url": ("Publisher URL (optional)", "발행처 URL (선택)"),
    "date": ("Publication date (optional)", "발행일 (선택)"),
    "review_date": ("Source checked on (optional)", "원문 확인일 (선택)"),
    "submit": ("Upload and index", "업로드 및 색인"),
    "missing": ("Choose a file first.", "먼저 파일을 선택하세요."),
    "bad_file": (
        "Check the document, filename, dates and HTTPS URL. PDF files need a readable text layer.",
        "파일, 파일명, 날짜와 HTTPS URL을 확인하세요. PDF에는 읽을 수 있는 텍스트가 필요합니다.",
    ),
    "index_error": (
        "Index unavailable. Check the model download and storage permissions, then retry.",
        "색인을 사용할 수 없습니다. 모델 다운로드와 저장 권한을 확인하세요.",
    ),
    "search": ("Search passages", "문서 조각 검색"),
    "none": ("No passages met the relevance threshold.", "기준 유사도 이상의 자료가 없습니다."),
    "excerpt": ("Passage", "원문 조각"),
    "quote": ("Cited words", "인용 구절"),
    "source note": ("Editorial source note", "원문 요약"),
    "statutory text": ("Statutory text", "법령 원문"),
    "manual upload": ("Uploaded document", "업로드한 문서"),
    "SAMPLE DATA": ("SAMPLE DATA", "SAMPLE DATA"),
    "fallback": ("General fallback search", "기본 검색"),
}
QUESTIONS = [
    ("What does TOPIK II assess?", "TOPIK II는 어떤 영역을 평가하나요?"),
    ("How do I request an overnight absence?", "기숙사에서 단기 외박을 어떻게 신청하나요?"),
    ("Who handles course registration?", "수강신청 문의는 어디로 하나요?"),
    ("Do I need permission for a part-time job?", "아르바이트 전에 허가가 필요한가요?"),
]
SAMPLE_QUESTIONS = [
    ("Where is the Cedar welcome desk?", "가상 Cedar 캠퍼스의 안내 데스크는 어디인가요?"),
    ("What colour is the practice key?", "연습용 열쇠의 색깔은 무엇인가요?"),
]


def label(key, language):
    return (LABELS | TOPICS)[key][list(NAMES).index(language)]
