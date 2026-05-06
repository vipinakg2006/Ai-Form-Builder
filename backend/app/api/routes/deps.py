from __future__ import annotations

from functools import lru_cache

from app.config import get_settings
from app.core.ai.client import BaseAIProvider, get_ai_provider
from app.services.form_generator import FormGeneratorService


@lru_cache
def _cached_provider(
    provider_name: str,
    openai_api_key: str | None,
    anthropic_api_key: str | None,
) -> BaseAIProvider:
    settings = get_settings()
    return get_ai_provider(settings)


def get_form_generator_service() -> FormGeneratorService:
    settings = get_settings()
    provider = _cached_provider(
        settings.ai_provider,
        settings.openai_api_key,
        settings.anthropic_api_key,
    )
    return FormGeneratorService(provider=provider, settings=settings)