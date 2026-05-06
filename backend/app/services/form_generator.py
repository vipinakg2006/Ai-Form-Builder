"""
FormGeneratorService — the core use-case class.

Flow:
  1. Validate / sanitise the user prompt.
  2. Call the AI provider with a rich system prompt.
  3. Extract JSON from the raw text response.
  4. Normalise the raw dict (fix common AI mistakes).
  5. Validate with Pydantic Form.io models.
  6. If validation fails AND retries remain → ask AI to repair the schema.
  7. Return the final FormIOSchema or raise.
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
from app.models.form import FormIOSchema

logger = logging.getLogger(__name__)

_MAX_REFINEMENT_ROUNDS = 2


class FormGeneratorService:
    def __init__(self, provider: BaseAIProvider, settings: Settings) -> None:
        self._provider = provider
        self._settings = settings

    async def generate(self, prompt: str) -> FormIOSchema:
        """
        Generate a validated Form.io schema from a natural language prompt.

        Raises
        ------
        PromptTooLongError      – prompt exceeds configured limit
        AIProviderError         – AI failed after all retries
        SchemaValidationError   – schema invalid even after refinement
        """
        prompt = prompt.strip()

        # ── 1. Prompt validation ──────────────────────────────────────────────
        if len(prompt) > self._settings.prompt_max_length:
            raise PromptTooLongError(len(prompt), self._settings.prompt_max_length)

        # ── 2. Initial AI call ────────────────────────────────────────────────
        logger.info("Generating form schema | prompt=%r", prompt[:120])
        raw_text = await self._provider.complete(
            system=SYSTEM_PROMPT,
            user=build_user_prompt(prompt),
        )

        # ── 3. Extract JSON ───────────────────────────────────────────────────
        try:
            raw_dict: Any = extract_json(raw_text)
        except ValueError as exc:
            raise SchemaValidationError(
                f"AI returned non-JSON output: {exc}", raw_output=raw_text
            ) from exc

        # ── 4 & 5. Normalise + Validate ───────────────────────────────────────
        result = self._normalise_and_validate(raw_dict)

        # ── 6. Refinement loop ────────────────────────────────────────────────
        for round_num in range(1, _MAX_REFINEMENT_ROUNDS + 1):
            if result.is_valid:
                break

            logger.warning(
                "Validation failed (round %d/%d) — asking AI to refine. Errors: %s",
                round_num, _MAX_REFINEMENT_ROUNDS, result.errors,
            )

            raw_text = await self._provider.complete(
                system=REFINEMENT_SYSTEM_PROMPT,
                user=build_refinement_prompt(
                    json.dumps(raw_dict, indent=2),
                    result.errors,
                ),
            )

            try:
                raw_dict = extract_json(raw_text)
            except ValueError:
                # Refinement returned garbage; keep previous errors and give up
                break

            result = self._normalise_and_validate(raw_dict)

        # ── 7. Return or raise ────────────────────────────────────────────────
        if not result.is_valid:
            raise SchemaValidationError(
                f"Schema invalid after {_MAX_REFINEMENT_ROUNDS} refinement rounds: "
                + "; ".join(result.errors),
                raw_output=json.dumps(raw_dict, indent=2),
            )

        for w in result.warnings:
            logger.warning("Schema warning: %s", w)

        assert result.schema is not None
        logger.info("Form schema generated successfully | components=%d", len(result.schema.components))
        return result.schema

    def _normalise_and_validate(self, raw_dict: Any) -> ValidationResult:
        normalised = normalize_raw_schema(raw_dict)
        return validate_raw_schema(normalised)