from __future__ import annotations

import logging
from collections.abc import Callable, Sequence

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, HumanMessage
from langsmith import tracing_context

from src.agents.rag_agent import Reply, answer_turn, status_reply
from src.config import MAX_QUESTION
from src.rag.embeddings import ModelUnavailable
from src.rag.store import Library
from src.services.language import LEGAL_WORDS, Language, language_hint, unsupported_script
from src.services.provider import chat_model

logger = logging.getLogger(__name__)


def ask(
    library: Library,
    question: str,
    history: Sequence[tuple[str, Reply]] = (),
    ui_language: Language = "en",
    model: BaseChatModel | None = None,
    verify: Callable[[dict], bool] | None = None,
) -> Reply:
    question = question.strip()
    lang = language_hint(question, history[-1][1].language if history else ui_language)
    legal = bool(LEGAL_WORDS.search(question))
    if not question:
        return status_reply("empty", lang)
    if len(question) > MAX_QUESTION:
        return status_reply("too_long", lang)
    if unsupported_script(question):
        return status_reply("language", ui_language)
    try:
        if not library.entries():
            return status_reply("empty_library", lang, legal)
        if model is None and not library.settings.api_key.get_secret_value():
            return status_reply("no_key", lang, legal, matches=library.search(question))
        messages = []
        for user, reply in history[-5:]:
            messages.append(HumanMessage(user[:MAX_QUESTION]))
            if reply.status in {"answered", "clarify_documents"}:
                messages.append(AIMessage(reply.text[:2600]))
        messages.append(HumanMessage(question))
        with tracing_context(enabled=False):
            return answer_turn(
                library, model or chat_model(library.settings), messages, lang, legal, verify
            )
    except ModelUnavailable:
        return status_reply("search_error", lang, legal)
    except Exception as exc:
        logger.warning("Chat request failed (%s)", type(exc).__name__)
        return status_reply("unavailable", lang, legal)
