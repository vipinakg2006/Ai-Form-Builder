"""
Pre-validation normalisation of raw AI-generated schema dicts.

The normaliser runs *before* Pydantic validation to fix common AI mistakes
that would otherwise cause hard validation errors:

  - Missing / malformed keys
  - Wrong casing in component types
  - select components with flat values array instead of data.values
  - Missing submit button
  - Non-camelCase keys
  - Booleans represented as strings ("true" / "false")
"""
from __future__ import annotations

import logging
import re
from typing import Any

logger = logging.getLogger(__name__)

# Map common AI mistakes → correct type names
_TYPE_ALIASES: dict[str, str] = {
    "text": "textfield",
    "text_field": "textfield",
    "text field": "textfield",
    "phone": "phoneNumber",
    "phone_number": "phoneNumber",
    "phonenumber": "phoneNumber",
    "date": "datetime",
    "date_time": "datetime",
    "file_upload": "file",
    "upload": "file",
    "long_text": "textarea",
    "text_area": "textarea",
    "drop_down": "select",
    "dropdown": "select",
    "multiple_choice": "radio",
    "check": "checkbox",
    "check_box": "checkbox",
    "submit": "button",
}


def _to_camel_case(s: str) -> str:
    """Convert snake_case or kebab-case or space-separated string to camelCase."""
    parts = re.split(r"[\s_\-]+", s.strip())
    if not parts:
        return s
    return parts[0].lower() + "".join(p.capitalize() for p in parts[1:])


def _normalize_key(value: str, fallback: str) -> str:
    """Return a valid camelCase key or fallback."""
    cleaned = re.sub(r"[^a-zA-Z0-9_\s\-]", "", value).strip()
    cc = _to_camel_case(cleaned)
    # Ensure starts with a letter
    if not cc or not cc[0].isalpha():
        cc = "field" + cc.capitalize()
    return cc or fallback


def _coerce_bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.strip().lower() in ("true", "1", "yes")
    return bool(value)


def _normalize_select(comp: dict[str, Any]) -> dict[str, Any]:
    """
    AI often puts values at the top level instead of inside data.values.
    Also handles when data is a plain list.
    """
    if "values" in comp and "data" not in comp:
        # Top-level values → move into data
        comp = {**comp, "data": {"values": comp.pop("values")}}
    elif isinstance(comp.get("data"), list):
        # data is a plain list → wrap it
        comp = {**comp, "data": {"values": comp["data"]}}
    elif not isinstance(comp.get("data"), dict):
        comp = {**comp, "data": {"values": []}}

    # Normalise each select value to {label, value}
    raw_values = comp["data"].get("values", [])
    normalized_values: list[dict[str, str]] = []
    for item in raw_values:
        if isinstance(item, str):
            normalized_values.append({"label": item, "value": _to_camel_case(item)})
        elif isinstance(item, dict):
            label = str(item.get("label", item.get("name", item.get("text", "")))).strip()
            value = str(item.get("value", _to_camel_case(label))).strip()
            normalized_values.append({"label": label, "value": value})
    comp["data"]["values"] = normalized_values
    comp.setdefault("dataSrc", "values")
    return comp


def _normalize_radio(comp: dict[str, Any]) -> dict[str, Any]:
    """Ensure radio.values is a proper list of {label, value}."""
    raw = comp.get("values", [])
    if not isinstance(raw, list):
        raw = []
    normalized: list[dict[str, str]] = []
    for item in raw:
        if isinstance(item, str):
            normalized.append({"label": item, "value": _to_camel_case(item)})
        elif isinstance(item, dict):
            label = str(item.get("label", item.get("name", ""))).strip()
            value = str(item.get("value", _to_camel_case(label))).strip()
            normalized.append({"label": label, "value": value})
    comp = {**comp, "values": normalized}
    return comp


def _normalize_component(comp: Any, index: int) -> dict[str, Any] | None:
    """Normalise a single component dict. Returns None to signal 'drop this'."""
    if not isinstance(comp, dict):
        return None

    comp = dict(comp)  # shallow copy so we don't mutate original

    # Normalise type
    raw_type = str(comp.get("type", "")).strip().lower()
    comp["type"] = _TYPE_ALIASES.get(raw_type, raw_type)

    # Normalise label
    label = str(comp.get("label", f"Field {index + 1}")).strip() or f"Field {index + 1}"
    comp["label"] = label

    # Normalise key
    raw_key = str(comp.get("key", "")).strip()
    comp["key"] = _normalize_key(raw_key, f"field{index + 1}") if raw_key else _normalize_key(label, f"field{index + 1}")

    # Coerce input bool
    if "input" in comp:
        comp["input"] = _coerce_bool(comp["input"])
    else:
        comp["input"] = comp["type"] not in ("content", "columns", "panel")

    # Coerce hidden / disabled
    for bool_field in ("hidden", "disabled", "multiple", "wysiwyg", "mask"):
        if bool_field in comp:
            comp[bool_field] = _coerce_bool(comp[bool_field])

    # Type-specific normalisation
    if comp["type"] == "select":
        comp = _normalize_select(comp)
    elif comp["type"] == "radio":
        comp = _normalize_radio(comp)
    elif comp["type"] == "button":
        comp.setdefault("action", "submit")
        comp.setdefault("theme", "primary")

    return comp


def normalize_raw_schema(raw: Any) -> dict[str, Any]:
    """
    Given any dict (or non-dict) from AI JSON parsing, return a normalised
    dict ready for Pydantic validation.  Never raises — on catastrophic failure
    it logs and returns a minimal fallback.
    """
    if not isinstance(raw, dict):
        logger.warning("AI returned non-dict: %s — using fallback", type(raw).__name__)
        return _minimal_fallback()

    raw_components = raw.get("components", [])
    if not isinstance(raw_components, list):
        raw_components = []

    normalized_components: list[dict[str, Any]] = []
    seen_keys: set[str] = set()
    for i, comp in enumerate(raw_components):
        result = _normalize_component(comp, i)
        if result is None:
            continue
        # De-duplicate keys in the normalizer
        key = result["key"]
        if key in seen_keys:
            new_key = f"{key}_{i}"
            logger.warning("Duplicate key '%s' at index %d — renamed to '%s'.", key, i, new_key)
            result = {**result, "key": new_key}
        seen_keys.add(result["key"])
        normalized_components.append(result)

    # Ensure there's a submit button
    has_submit = any(
        c.get("type") == "button" and c.get("action") == "submit"
        for c in normalized_components
    )
    if not has_submit:
        normalized_components.append(
            {
                "type": "button",
                "key": "submit",
                "label": "Submit",
                "input": True,
                "action": "submit",
                "theme": "primary",
            }
        )

    return {
        **raw,
        "display": str(raw.get("display", "form")).lower(),
        "components": normalized_components,
    }


def _minimal_fallback() -> dict[str, Any]:
    return {
        "display": "form",
        "components": [
            {
                "type": "textfield",
                "key": "name",
                "label": "Name",
                "input": True,
                "placeholder": "Enter your name",
            },
            {
                "type": "button",
                "key": "submit",
                "label": "Submit",
                "input": True,
                "action": "submit",
                "theme": "primary",
            },
        ],
    }