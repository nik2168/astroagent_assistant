from langchain_anthropic import ChatAnthropic
from langchain_core.language_models import BaseChatModel
from langchain_openai import ChatOpenAI

from app.config import OPENROUTER_DEFAULT_MODEL, Settings, get_settings


def get_chat_model(settings: Settings | None = None, *, temperature: float = 0.7) -> BaseChatModel:
    settings = settings or get_settings()
    provider = settings.llm_provider.lower()

    if provider == "anthropic":
        return ChatAnthropic(
            model=settings.model or "claude-3-5-haiku-latest",
            api_key=settings.anthropic_api_key or None,
            temperature=temperature,
        )

    if provider == "openrouter":
        if not settings.openrouter_api_key:
            raise ValueError(
                "OPENROUTER_API_KEY is required when LLM_PROVIDER=openrouter. "
                "Get a key at https://openrouter.ai/keys"
            )
        return ChatOpenAI(
            model=settings.model or OPENROUTER_DEFAULT_MODEL,
            api_key=settings.openrouter_api_key,
            base_url=settings.openrouter_base_url,
            temperature=temperature,
            default_headers={
                "HTTP-Referer": settings.openrouter_site_url,
                "X-Title": settings.openrouter_app_name,
            },
        )

    if provider == "openai":
        return ChatOpenAI(
            model=settings.model or "gpt-4o-mini",
            api_key=settings.openai_api_key or None,
            temperature=temperature,
        )

    raise ValueError(
        f"Unknown LLM_PROVIDER={provider!r}. Use openrouter, openai, or anthropic."
    )
