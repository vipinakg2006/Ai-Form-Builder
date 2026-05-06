"""
Validator that converts raw AI-generated dicts into validated FormIOSchema objects.

Design principles
-----------------
1. Never silently swallow unknown data — log warnings and strip it cleanly.
2. Return structured errors so the caller can decide whether to retry/refine.
3. Keep validation logic separate from normalisation logic.
"""
from __future__ import annotations

import logging
from typing import Any

from pydantic import ValidationError

from app.core.exceptions import SchemaValidationError
from app.models.form import FormIOSchema

logger = logging.getLogger(__name__)


class ValidationResult:
    __slots__ = ("schema", "errors", "warnings")

    def __init__(
        self,
        schema: FormIOSchema | None,
        errors: list[str],
        warnings: list[str],
    ) -> None:
        self.schema = schema
        self.errors = errors
        self.warnings = warnings

    @property
    def is_valid(self) -> bool:
        return self.schema is not None and not self.errors


def validate_raw_schema(raw: Any) -> ValidationResult:
    """
    Attempt to parse *raw* (a dict coming from AI JSON) into a FormIOSchema.

    Returns a ValidationResult — always. Never raises.
    """
    errors: list[str] = []
    warnings: list[str] = []

    if not isinstance(raw, dict):
        errors.append(f"Expected a JSON object, got {type(raw).__name__}.")
        return ValidationResult(None, errors, warnings)

    # Top-level checks before handing off to Pydantic
    if "components" not in raw:
        errors.append("Missing top-level 'components' array.")
        return ValidationResult(None, errors, warnings)

    if not isinstance(raw.get("components"), list):
        errors.append("'components' must be an array.")
        return ValidationResult(None, errors, warnings)

    # Warn about and strip components with unknown types
    supported_types = {
        "textfield", "email", "password", "phoneNumber", "number",
        "textarea", "checkbox", "select", "radio", "datetime", "day",
        "time", "file", "signature", "content", "columns", "panel", "button",
    }
    clean_components: list[dict] = []
    seen_keys: set[str] = set()

    for i, comp in enumerate(raw["components"]):
        if not isinstance(comp, dict):
            warnings.append(f"Component at index {i} is not an object — skipped.")
            continue
        ctype = comp.get("type", "")
        if ctype not in supported_types:
            warnings.append(
                f"Component at index {i} has unsupported type '{ctype}' — skipped."
            )
            continue
        key = comp.get("key", "")
        if not key:
            warnings.append(
                f"Component at index {i} (type={ctype}) has no key — skipped."
            )
            continue
        if key in seen_keys:
            # De-duplicate by appending index
            new_key = f"{key}_{i}"
            warnings.append(
                f"Duplicate key '{key}' at index {i} — renamed to '{new_key}'."
            )
            comp = {**comp, "key": new_key}
        seen_keys.add(comp["key"])
        clean_components.append(comp)

    if not clean_components:
        errors.append("No valid components found after filtering.")
        return ValidationResult(None, errors, warnings)

    raw = {**raw, "components": clean_components}

    # Hand off to Pydantic
    try:
        schema = FormIOSchema.model_validate(raw)
        return ValidationResult(schema, errors, warnings)
    except ValidationError as exc:
        for err in exc.errors():
            loc = " → ".join(str(x) for x in err["loc"])
            errors.append(f"{loc}: {err['msg']}")
        return ValidationResult(None, errors, warnings)


def strict_validate(raw: Any) -> FormIOSchema:
    """
    Like validate_raw_schema but raises SchemaValidationError on any failure.
    Intended for callers that don't want to deal with ValidationResult.
    """
    import json
    result = validate_raw_schema(raw)
    if result.warnings:
        for w in result.warnings:
            logger.warning("Schema warning: %s", w)
    if not result.is_valid:
        raw_str = json.dumps(raw, indent=2) if isinstance(raw, dict) else str(raw)
        raise SchemaValidationError(
            f"Schema validation failed: {'; '.join(result.errors)}",
            raw_output=raw_str,
        )
    assert result.schema is not None
    return result.schema