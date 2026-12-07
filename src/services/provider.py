from langchain_openai import ChatOpenAI

from src.config import Settings


def chat_model(settings: Settings) -> ChatOpenAI:
    return ChatOpenAI(
        model=settings.model,
        api_key=settings.api_key,
        timeout=settings.timeout,
        max_retries=1,
        use_responses_api=False,
    )
