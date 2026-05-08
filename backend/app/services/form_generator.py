"""
FormGeneratorService — orchestrates AI call → normalise → validate → refine.
"""
from __future__ import annotations

import json
import logging
from typing import Any

from app.config import Settings
from app.core.ai.client import BaseAIProvider, extract_json
from app.core.ai.prompts import (
    REFINEMENT_SYSTEM_PROMPT,
    SYSTEM_PROMPT,
    build_refinement_prompt,
    build_user_prompt,
)
from app.core.exceptions import PromptTooLongError, SchemaValidationError
from app.core.schema.normalizer import normalize_raw_schema
from app.core.schema.validator import ValidationResult, validate_raw_schema
from app.models.api import THEME_CSS
from app.models.form import FormIOSchema

logger = logging.getLogger(__name__)

_MAX_REFINEMENT_ROUNDS = 2


class FormGeneratorService:
    def __init__(self, provider: BaseAIProvider, settings: Settings) -> None:
        self._provider = provider
        self._settings = settings

    async def generate(self, prompt: str, theme: str = "default") -> FormIOSchema:
        prompt = prompt.strip()
        if len(prompt) > self._settings.prompt_max_length:
            raise PromptTooLongError(len(prompt), self._settings.prompt_max_length)

        theme_css = THEME_CSS.get(theme, "")
        logger.info("Generating form | prompt=%r | theme=%s", prompt[:80], theme)

        raw_text = await self._provider.complete(
            system=SYSTEM_PROMPT,
            user=build_user_prompt(prompt, theme_css),
        )

        try:
            raw_dict: Any = extract_json(raw_text)
        except ValueError as exc:
            raise SchemaValidationError(f"AI returned non-JSON: {exc}", raw_output=raw_text) from exc

        result = self._normalise_and_validate(raw_dict)

        for round_num in range(1, _MAX_REFINEMENT_ROUNDS + 1):
            if result.is_valid:
                break
            logger.warning("Validation failed (round %d/%d) — refining. Errors: %s", round_num, _MAX_REFINEMENT_ROUNDS, result.errors)
            raw_text = await self._provider.complete(
                system=REFINEMENT_SYSTEM_PROMPT,
                user=build_refinement_prompt(json.dumps(raw_dict, indent=2), result.errors),
            )
            try:
                raw_dict = extract_json(raw_text)
            except ValueError:
                break
            result = self._normalise_and_validate(raw_dict)

        if not result.is_valid:
            raise SchemaValidationError(
                f"Schema invalid after refinement: {'; '.join(result.errors)}",
                raw_output=json.dumps(raw_dict, indent=2),
            )

        for w in result.warnings:
            logger.warning("Schema warning: %s", w)

        assert result.schema is not None
        logger.info("Schema generated | components=%d | theme=%s", len(result.schema.components), theme)
        return result.schema

    def _normalise_and_validate(self, raw: Any) -> ValidationResult:
        return validate_raw_schema(normalize_raw_schema(raw))