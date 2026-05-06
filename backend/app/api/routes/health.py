from __future__ import annotations

from fastapi import APIRouter

from app.config import get_settings

router = APIRouter(tags=["meta"])


@router.get("/health", summary="Liveness check")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/ready", summary="Readiness check — verifies AI provider is configured")
async def ready() -> dict[str, object]:
    settings = get_settings()
    provider_configured = bool(
        (settings.ai_provider == "openai" and settings.openai_api_key)
        or (settings.ai_provider == "anthropic" and settings.anthropic_api_key)
    )
    return {
        "status": "ready" if provider_configured else "degraded",
        "provider": settings.ai_provider,
        "provider_configured": provider_configured,
        "version": settings.app_version,
    }