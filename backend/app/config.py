from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # ── App ──────────────────────────────────────────────────────────────────
    app_name: str = "AI Form Generator"
    app_version: str = "1.0.0"
    environment: Literal["development", "staging", "production"] = "development"
    debug: bool = False

    # ── Server ───────────────────────────────────────────────────────────────
    host: str = "0.0.0.0"
    port: int = 8000
    allowed_origins: list[str] = Field(default=["http://localhost:5173"])

    # ── AI Provider ───────────────────────────────────────────────────────────
    ai_provider: Literal["openai", "anthropic"] = "openai"

    # OpenAI
    openai_api_key: str | None = None
    openai_model: str = "gpt-4.1-mini"
    openai_temperature: float = 0.1
    openai_max_tokens: int = 2048

    # Anthropic
    anthropic_api_key: str | None = None
    anthropic_model: str = "claude-sonnet-4-20250514"
    anthropic_temperature: float = 0.1
    anthropic_max_tokens: int = 2048

    # ── AI Retry ─────────────────────────────────────────────────────────────
    ai_max_retries: int = 3
    ai_retry_delay_seconds: float = 1.0

    # ── Rate limiting ─────────────────────────────────────────────────────────
    rate_limit_enabled: bool = True
    rate_limit_requests: int = 20          # requests per window
    rate_limit_window_seconds: int = 60

    # ── Prompt ───────────────────────────────────────────────────────────────
    prompt_max_length: int = 2000

    @field_validator("openai_temperature", "anthropic_temperature")
    @classmethod
    def clamp_temperature(cls, v: float) -> float:
        return max(0.0, min(v, 2.0))


@lru_cache
def get_settings() -> Settings:
    return Settings()