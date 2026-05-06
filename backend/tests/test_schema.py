"""
pytest tests for the normaliser and validator layers.

Run with:  pytest tests/ -v
"""
from __future__ import annotations

import pytest

from app.core.schema.normalizer import normalize_raw_schema
from app.core.schema.validator import validate_raw_schema


# ── Normaliser tests ──────────────────────────────────────────────────────────

class TestNormalizer:
    def test_type_aliases_resolved(self):
        raw = {"display": "form", "components": [{"type": "text", "key": "name", "label": "Name"}]}
        result = normalize_raw_schema(raw)
        assert result["components"][0]["type"] == "textfield"

    def test_missing_key_generated_from_label(self):
        raw = {"display": "form", "components": [{"type": "textfield", "label": "Full Name"}]}
        result = normalize_raw_schema(raw)
        assert result["components"][0]["key"] == "fullName"

    def test_submit_button_added_when_missing(self):
        raw = {"display": "form", "components": [{"type": "textfield", "key": "x", "label": "X"}]}
        result = normalize_raw_schema(raw)
        buttons = [c for c in result["components"] if c["type"] == "button" and c["action"] == "submit"]
        assert len(buttons) == 1

    def test_select_values_moved_to_data(self):
        raw = {
            "display": "form",
            "components": [
                {
                    "type": "select",
                    "key": "color",
                    "label": "Color",
                    "values": [{"label": "Red", "value": "red"}, {"label": "Blue", "value": "blue"}],
                }
            ],
        }
        result = normalize_raw_schema(raw)
        comp = result["components"][0]
        assert "data" in comp
        assert comp["data"]["values"][0]["label"] == "Red"

    def test_non_dict_returns_fallback(self):
        result = normalize_raw_schema("garbage")
        assert result["display"] == "form"
        assert len(result["components"]) >= 1

    def test_duplicate_keys_renamed(self):
        raw = {
            "display": "form",
            "components": [
                {"type": "textfield", "key": "name", "label": "Name"},
                {"type": "textfield", "key": "name", "label": "Other Name"},
            ],
        }
        result = normalize_raw_schema(raw)
        keys = [c["key"] for c in result["components"] if c["type"] == "textfield"]
        assert len(set(keys)) == len(keys), "Duplicate keys were not resolved"


# ── Validator tests ───────────────────────────────────────────────────────────

class TestValidator:
    def _good_schema(self) -> dict:
        return {
            "display": "form",
            "components": [
                {"type": "textfield", "key": "name", "label": "Name", "input": True},
                {"type": "button", "key": "submit", "label": "Submit", "action": "submit", "theme": "primary"},
            ],
        }

    def test_valid_schema_passes(self):
        result = validate_raw_schema(self._good_schema())
        assert result.is_valid

    def test_missing_components_key_fails(self):
        result = validate_raw_schema({"display": "form"})
        assert not result.is_valid
        assert any("components" in e for e in result.errors)

    def test_unknown_component_type_stripped_with_warning(self):
        schema = {
            "display": "form",
            "components": [
                {"type": "UNKNOWN_TYPE", "key": "x", "label": "X"},
                {"type": "button", "key": "submit", "label": "Submit", "action": "submit", "theme": "primary"},
            ],
        }
        result = validate_raw_schema(schema)
        assert result.warnings
        assert any("unsupported type" in w for w in result.warnings)

    def test_submit_button_auto_added_by_model(self):
        schema = {
            "display": "form",
            "components": [
                {"type": "textfield", "key": "email", "label": "Email", "input": True},
            ],
        }
        result = validate_raw_schema(schema)
        # Pydantic model auto-adds submit button
        assert result.is_valid
        assert result.schema is not None
        from app.models.form import ButtonComponent
        buttons = [c for c in result.schema.components if isinstance(c, ButtonComponent)]
        assert any(b.action == "submit" for b in buttons)

    def test_non_dict_fails(self):
        result = validate_raw_schema([1, 2, 3])
        assert not result.is_valid

    def test_select_with_valid_data(self):
        schema = {
            "display": "form",
            "components": [
                {
                    "type": "select",
                    "key": "country",
                    "label": "Country",
                    "input": True,
                    "dataSrc": "values",
                    "data": {"values": [{"label": "USA", "value": "us"}, {"label": "UK", "value": "uk"}]},
                },
                {"type": "button", "key": "submit", "label": "Submit", "action": "submit", "theme": "primary"},
            ],
        }
        result = validate_raw_schema(schema)
        assert result.is_valid, result.errors


# ── Integration: normalise → validate ─────────────────────────────────────────

class TestNormalizeAndValidate:
    def test_full_pipeline_contact_form(self):
        raw_ai_output = {
            "display": "form",
            "components": [
                {"type": "text", "key": "full_name", "label": "Full Name", "placeholder": "Enter name"},
                {"type": "email", "key": "email", "label": "Email", "placeholder": "you@example.com"},
                {"type": "textarea", "key": "msg", "label": "Message", "rows": 4},
            ],
        }
        normalised = normalize_raw_schema(raw_ai_output)
        result = validate_raw_schema(normalised)
        assert result.is_valid, result.errors

    def test_select_with_flat_values_pipeline(self):
        raw_ai_output = {
            "display": "form",
            "components": [
                {
                    "type": "select",
                    "key": "role",
                    "label": "Role",
                    "values": [{"label": "Admin", "value": "admin"}, {"label": "User", "value": "user"}],
                }
            ],
        }
        normalised = normalize_raw_schema(raw_ai_output)
        result = validate_raw_schema(normalised)
        assert result.is_valid, result.errors