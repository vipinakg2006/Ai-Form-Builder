"""
Validates raw (normalised) AI dicts against Pydantic FormIOSchema models.
Returns structured results — never raises.
"""
from __future__ import annotations

import logging
from typing import Any

from pydantic import ValidationError

from app.models.form import FormIOSchema

logger = logging.getLogger(__name__)

SUPPORTED_TYPES = {
    "textfield", "email", "password", "phoneNumber", "number",
    "textarea", "checkbox", "select", "radio", "datetime", "day",
    "time", "file", "signature", "content", "htmlelement", "columns",
    "fieldset", "container", "panel", "button",
}


class ValidationResult:
    __slots__ = ("schema", "errors", "warnings")

    def __init__(self, schema: FormIOSchema | None, errors: list[str], warnings: list[str]) -> None:
        self.schema = schema
        self.errors = errors
        self.warnings = warnings

    @property
    def is_valid(self) -> bool:
        return self.schema is not None and not self.errors


def _check_components(components: list, path: str, errors: list, warnings: list, seen_keys: set) -> None:
    """Recursively validate component list."""
    for i, comp in enumerate(components):
        if not isinstance(comp, dict):
            warnings.append(f"{path}[{i}]: not an object — skipped")
            continue

        ctype = comp.get("type", "")
        if ctype not in SUPPORTED_TYPES:
            warnings.append(f"{path}[{i}]: unsupported type '{ctype}' — skipped")
            continue

        key = comp.get("key", "")
        if not key:
            warnings.append(f"{path}[{i}] (type={ctype}): missing key — skipped")
            continue

        if key in seen_keys:
            warnings.append(f"{path}[{i}]: duplicate key '{key}'")
        else:
            seen_keys.add(key)

        # Recurse into nested components
        for nested_key in ("components",):
            nested = comp.get(nested_key)
            if isinstance(nested, list):
                _check_components(nested, f"{path}[{i}].{nested_key}", errors, warnings, seen_keys)

        # Recurse into columns
        for j, col in enumerate(comp.get("columns", [])):
            if isinstance(col, dict):
                _check_components(
                    col.get("components", []),
                    f"{path}[{i}].columns[{j}]",
                    errors, warnings, seen_keys,
                )


def validate_raw_schema(raw: Any) -> ValidationResult:
    errors: list[str] = []
    warnings: list[str] = []

    if not isinstance(raw, dict):
        errors.append(f"Expected a JSON object, got {type(raw).__name__}.")
        return ValidationResult(None, errors, warnings)

    if "components" not in raw:
        errors.append("Missing top-level 'components' array.")
        return ValidationResult(None, errors, warnings)

    if not isinstance(raw["components"], list):
        errors.append("'components' must be an array.")
        return ValidationResult(None, errors, warnings)

    # Pre-Pydantic structural checks (warnings only — Pydantic may still accept)
    seen: set[str] = set()
    _check_components(raw["components"], "components", errors, warnings, seen)

    if not raw["components"]:
        errors.append("No valid components found.")
        return ValidationResult(None, errors, warnings)

    try:
        schema = FormIOSchema.model_validate(raw)
        return ValidationResult(schema, errors, warnings)
    except ValidationError as exc:
        for err in exc.errors():
            loc = " → ".join(str(x) for x in err["loc"])
            errors.append(f"{loc}: {err['msg']}")
        return ValidationResult(None, errors, warnings)