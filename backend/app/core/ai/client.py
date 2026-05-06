"""
AI provider abstraction layer.

Adding a new provider = subclass BaseAIProvider and register in `get_ai_provider()`.
"""
from __future__ import annotations

import asyncio
import json
import logging
import re
import time
from abc import ABC, abstractmethod
from typing import Any

from app.config import Settings
from app.core.exceptions import AIProviderError

logger = logging.getLogger(__name__)


# ── Utilities ─────────────────────────────────────────────────────────────────

def extract_json(text: str) -> dict[str, Any]:
    """
    Extract the first JSON object from a string that may contain markdown fences,
    explanatory prose, or other noise.
    """
    text = text.strip()

    # Strip markdown code fences
    fenced = re.search(r"```(?:json)?\s*([\s\S]+?)\s*```", text)
    if fenced:
        text = fenced.group(1).strip()

    # Try to parse the whole string
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Fall back: find the outermost { … }
    match = re.search(r"(\{[\s\S]*\})", text)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            pass

    raise ValueError(f"No valid JSON object found in AI output: {text[:200]!r}")


# ── Base class ────────────────────────────────────────────────────────────────

class BaseAIProvider(ABC):
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    @property
    @abstractmethod
    def name(self) -> str: ...

    @abstractmethod
    async def _call(self, system: str, user: str) -> str:
        """Make a single API call and return the raw text response."""
        ...

    async def complete(
        self,
        system: str,
        user: str,
        *,
        max_retries: int | None = None,
        retry_delay: float | None = None,
    ) -> str:
        """
        Retry-wrapped wrapper around _call().
        Raises AIProviderError after all retries are exhausted.
        """
        retries = max_retries if max_retries is not None else self.settings.ai_max_retries
        delay = retry_delay if retry_delay is not None else self.settings.ai_retry_delay_seconds

        last_exc: Exception | None = None
        for attempt in range(1, retries + 1):
            try:
                t0 = time.perf_counter()
                result = await self._call(system, user)
                elapsed = time.perf_counter() - t0
                logger.debug(
                    "[%s] Attempt %d/%d succeeded in %.2fs",
                    self.name, attempt, retries, elapsed,
                )
                return result
            except Exception as exc:
                last_exc = exc
                logger.warning(
                    "[%s] Attempt %d/%d failed: %s",
                    self.name, attempt, retries, exc,
                )
                if attempt < retries:
                    await asyncio.sleep(delay * attempt)   # exponential back-off

        raise AIProviderError(
            f"[{self.name}] All {retries} attempts failed. Last error: {last_exc}",
            provider=self.name,
            retries=retries,
        ) from last_exc


# ── OpenAI implementation ─────────────────────────────────────────────────────

class OpenAIProvider(BaseAIProvider):
    name = "openai"

    def __init__(self, settings: Settings) -> None:
        super().__init__(settings)
        try:
            from openai import AsyncOpenAI  # type: ignore[import]
        except ImportError as exc:
            raise RuntimeError("openai package is not installed.") from exc

        if not settings.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY is not set.")

        self._client = AsyncOpenAI(api_key=settings.openai_api_key)

    async def _call(self, system: str, user: str) -> str:
        response = await self._client.chat.completions.create(
            model=self.settings.openai_model,
            temperature=self.settings.openai_temperature,
            max_tokens=self.settings.openai_max_tokens,
            response_format={"type": "json_object"},  # forces JSON output
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        )
        return response.choices[0].message.content or ""


# ── Anthropic implementation ──────────────────────────────────────────────────

class AnthropicProvider(BaseAIProvider):
    name = "anthropic"

    def __init__(self, settings: Settings) -> None:
        super().__init__(settings)
        try:
            import anthropic  # type: ignore[import]
        except ImportError as exc:
            raise RuntimeError("anthropic package is not installed.") from exc

        if not settings.anthropic_api_key:
            raise RuntimeError("ANTHROPIC_API_KEY is not set.")

        self._client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)

    async def _call(self, system: str, user: str) -> str:
        message = await self._client.messages.create(
            model=self.settings.anthropic_model,
            max_tokens=self.settings.anthropic_max_tokens,
            system=system,
            messages=[{"role": "user", "content": user}],
        )
        return message.content[0].text if message.content else ""


# ── Factory ───────────────────────────────────────────────────────────────────

def get_ai_provider(settings: Settings) -> BaseAIProvider:
    provider_map: dict[str, type[BaseAIProvider]] = {
        "openai": OpenAIProvider,
        "anthropic": AnthropicProvider,
    }
    cls = provider_map.get(settings.ai_provider)
    if cls is None:
        raise ValueError(f"Unknown AI provider: {settings.ai_provider!r}")
    return cls(settings)