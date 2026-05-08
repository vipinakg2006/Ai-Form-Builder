"""
Pre-validation normalisation of raw AI-generated schema dicts.
Fixes known AI output mistakes before Pydantic validation runs.
"""
from __future__ import annotations

import logging
import re
from typing import Any

logger = logging.getLogger(__name__)

_TYPE_ALIASES: dict[str, str] = {
    "text": "textfield",
    "text_field": "textfield",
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
    "html": "htmlelement",
    "html_element": "htmlelement",
    "html element": "htmlelement",
    "section": "container",
    "group": "container",
    "fieldgroup": "container",
}

_STRUCTURAL_TYPES = {"content", "columns", "panel", "container", "htmlelement", "fieldset"}
_LAYOUT_INPUT_FALSE = {"content", "columns", "htmlelement", "fieldset"}


def _to_camel_case(s: str) -> str:
    parts = re.split(r"[\s_\-]+", s.strip())
    if not parts:
        return s
    return parts[0].lower() + "".join(p.capitalize() for p in parts[1:])


def _normalize_key(value: str, fallback: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_\s\-]", "", value).strip()
    cc = _to_camel_case(cleaned)
    if not cc or not cc[0].isalpha():
        cc = "field" + cc.capitalize()
    return cc or fallback


def _coerce_bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.strip().lower() in ("true", "1", "yes")
    return bool(value)


def _normalize_select(comp: dict) -> dict:
    if "values" in comp and "data" not in comp:
        comp = {**comp, "data": {"values": comp.pop("values")}}
    elif isinstance(comp.get("data"), list):
        comp = {**comp, "data": {"values": comp["data"]}}
    elif not isinstance(comp.get("data"), dict):
        comp = {**comp, "data": {"values": []}}

    raw = comp["data"].get("values", [])
    normalized: list[dict] = []
    for item in raw:
        if isinstance(item, str):
            normalized.append({"label": item, "value": _to_camel_case(item)})
        elif isinstance(item, dict):
            lbl = str(item.get("label", item.get("name", item.get("text", "")))).strip()
            val = str(item.get("value", _to_camel_case(lbl))).strip()
            normalized.append({"label": lbl, "value": val})
    comp["data"]["values"] = normalized
    comp.setdefault("dataSrc", "values")
    return comp


def _normalize_radio(comp: dict) -> dict:
    raw = comp.get("values", [])
    if not isinstance(raw, list):
        raw = []
    normalized: list[dict] = []
    for item in raw:
        if isinstance(item, str):
            normalized.append({"label": item, "value": _to_camel_case(item)})
        elif isinstance(item, dict):
            lbl = str(item.get("label", item.get("name", ""))).strip()
            val = str(item.get("value", _to_camel_case(lbl))).strip()
            normalized.append({"label": lbl, "value": val})
    return {**comp, "values": normalized}


def _normalize_component(comp: Any, index: int, seen_keys: set[str]) -> dict[str, Any] | None:
    if not isinstance(comp, dict):
        return None

    comp = dict(comp)
    raw_type = str(comp.get("type", "")).strip().lower()
    comp["type"] = _TYPE_ALIASES.get(raw_type, raw_type)
    ctype = comp["type"]

    label = str(comp.get("label", f"Field {index + 1}")).strip() or f"Field {index + 1}"
    comp["label"] = label

    raw_key = str(comp.get("key", "")).strip()
    comp["key"] = _normalize_key(raw_key, f"field{index + 1}") if raw_key else _normalize_key(label, f"field{index + 1}")

    # De-duplicate key
    if comp["key"] in seen_keys:
        comp["key"] = f"{comp['key']}_{index}"
    seen_keys.add(comp["key"])

    # input flag
    if "input" in comp:
        comp["input"] = _coerce_bool(comp["input"])
    else:
        comp["input"] = ctype not in _LAYOUT_INPUT_FALSE

    for bf in ("hidden", "disabled", "multiple", "wysiwyg", "mask", "tree", "hideLabel", "collapsible"):
        if bf in comp:
            comp[bf] = _coerce_bool(comp[bf])

    # Recursively normalise nested components (panels, containers, fieldsets)
    for nested_key in ("components",):
        if isinstance(comp.get(nested_key), list):
            nested_seen: set[str] = set()
            comp[nested_key] = [
                r for i, c in enumerate(comp[nested_key])
                if (r := _normalize_component(c, i, nested_seen)) is not None
            ]

    # Recursively normalise columns
    if ctype == "columns" and isinstance(comp.get("columns"), list):
        for col in comp["columns"]:
            if isinstance(col, dict) and isinstance(col.get("components"), list):
                col_seen: set[str] = set()
                col["components"] = [
                    r for i, c in enumerate(col["components"])
                    if (r := _normalize_component(c, i, col_seen)) is not None
                ]

    # container defaults
    if ctype == "container":
        comp.setdefault("tree", True)
        comp.setdefault("hideLabel", True)

    # type-specific normalisation
    if ctype == "select":
        comp = _normalize_select(comp)
    elif ctype == "radio":
        comp = _normalize_radio(comp)
    elif ctype == "button":
        comp.setdefault("action", "submit")
        comp.setdefault("theme", "primary")
    elif ctype == "file":
        comp.setdefault("storage", "url")

    return comp


def _has_submit(components: list) -> bool:
    for c in components:
        if isinstance(c, dict):
            if c.get("type") == "button" and c.get("action") == "submit":
                return True
            nested = c.get("components", [])
            if nested and _has_submit(nested):
                return True
            for col in c.get("columns", []):
                if _has_submit(col.get("components", [])):
                    return True
    return False


def normalize_raw_schema(raw: Any) -> dict[str, Any]:
    if not isinstance(raw, dict):
        logger.warning("AI returned non-dict (%s) — using fallback", type(raw).__name__)
        return _minimal_fallback()

    raw_components = raw.get("components", [])
    if not isinstance(raw_components, list):
        raw_components = []

    seen: set[str] = set()
    normalized: list[dict] = [
        r for i, c in enumerate(raw_components)
        if (r := _normalize_component(c, i, seen)) is not None
    ]

    # For wizard/form with panels — ensure submit button exists somewhere
    display = str(raw.get("display", "form")).lower()
    if not _has_submit(normalized):
        submit_btn = {
            "type": "button", "key": "submit", "label": "Submit",
            "input": True, "action": "submit", "theme": "primary",
        }
        if display == "wizard" and normalized:
            # add to last panel's components
            last = normalized[-1]
            if last.get("type") == "panel":
                last.setdefault("components", []).append(submit_btn)
            else:
                normalized.append(submit_btn)
        else:
            normalized.append(submit_btn)

    return {**raw, "display": display, "components": normalized}


def _minimal_fallback() -> dict:
    return {
        "display": "form", "title": "Form",
        "components": [
            {"type": "panel", "key": "page1", "title": "Details", "input": False, "components": [
                {"type": "textfield", "key": "name", "label": "Name", "input": True, "placeholder": "Your name"},
                {"type": "button", "key": "submit", "label": "Submit", "input": True, "action": "submit", "theme": "primary"},
            ]},
        ],
    }