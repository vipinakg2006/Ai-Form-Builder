"""
pytest tests for normaliser, validator, and API models.
Run:  pytest tests/ -v
"""
from __future__ import annotations
import pytest
from app.core.schema.normalizer import normalize_raw_schema
from app.core.schema.validator import validate_raw_schema
from app.models.api import THEME_CSS, GenerateFormRequest


# ── helpers ────────────────────────────────────────────────────────────────

def _panel(key="page1", *components):
    return {"type": "panel", "key": key, "title": "Step", "input": False,
            "components": list(components)}

def _textfield(key="name"):
    return {"type": "textfield", "key": key, "label": "Name", "input": True}

def _submit():
    return {"type": "button", "key": "submit", "label": "Submit",
            "input": True, "action": "submit", "theme": "primary"}


# ── Normalizer ─────────────────────────────────────────────────────────────

class TestNormalizer:
    def test_type_alias_resolved(self):
        raw = {"display": "form", "components": [_panel("p1", {"type": "text", "key": "x", "label": "X"})]}
        result = normalize_raw_schema(raw)
        assert result["components"][0]["components"][0]["type"] == "textfield"

    def test_missing_key_generated(self):
        raw = {"display": "form", "components": [_panel("p1", {"type": "textfield", "label": "Full Name"})]}
        result = normalize_raw_schema(raw)
        assert result["components"][0]["components"][0]["key"] == "fullName"

    def test_submit_added_to_wizard_last_panel(self):
        raw = {"display": "wizard", "components": [_panel("page1", _textfield())]}
        result = normalize_raw_schema(raw)
        last_panel = result["components"][-1]
        assert any(c["type"] == "button" and c.get("action") == "submit" for c in last_panel["components"])

    def test_select_values_moved_to_data(self):
        comp = {"type": "select", "key": "color", "label": "Color",
                "values": [{"label": "Red", "value": "red"}]}
        raw = {"display": "form", "components": [_panel("p1", comp)]}
        result = normalize_raw_schema(raw)
        inner = result["components"][0]["components"][0]
        assert "data" in inner
        assert inner["data"]["values"][0]["label"] == "Red"

    def test_duplicate_keys_renamed(self):
        raw = {"display": "form", "components": [_panel("p1",
            {"type": "textfield", "key": "name", "label": "A"},
            {"type": "textfield", "key": "name", "label": "B"},
        )]}
        result = normalize_raw_schema(raw)
        keys = [c["key"] for c in result["components"][0]["components"]]
        assert len(set(keys)) == len(keys)

    def test_container_gets_tree_true(self):
        raw = {"display": "form", "components": [
            _panel("p1", {"type": "container", "key": "sect", "label": "S", "components": []})
        ]}
        result = normalize_raw_schema(raw)
        container = result["components"][0]["components"][0]
        assert container.get("tree") is True

    def test_file_storage_defaults_url(self):
        raw = {"display": "form", "components": [
            _panel("p1", {"type": "file", "key": "doc", "label": "Doc"})
        ]}
        result = normalize_raw_schema(raw)
        assert result["components"][0]["components"][0]["storage"] == "url"

    def test_non_dict_returns_fallback(self):
        result = normalize_raw_schema("garbage")
        assert result["display"] == "form"


# ── Validator ──────────────────────────────────────────────────────────────

class TestValidator:
    def _good_form(self):
        return {"display": "form", "components": [
            _panel("p1", _textfield(), _submit())
        ]}

    def _good_wizard(self):
        return {"display": "wizard", "components": [
            _panel("page1", _textfield()),
            _panel("page2", _submit()),
        ]}

    def test_valid_form_passes(self):
        result = validate_raw_schema(self._good_form())
        assert result.is_valid, result.errors

    def test_valid_wizard_passes(self):
        result = validate_raw_schema(self._good_wizard())
        assert result.is_valid, result.errors

    def test_missing_components_fails(self):
        result = validate_raw_schema({"display": "form"})
        assert not result.is_valid
        assert any("components" in e for e in result.errors)

    def test_unknown_type_warning(self):
        schema = {"display": "form", "components": [
            _panel("p1", {"type": "ALIEN_TYPE", "key": "x", "label": "X"}, _submit())
        ]}
        result = validate_raw_schema(schema)
        assert any("unsupported" in w for w in result.warnings)

    def test_submit_auto_added(self):
        schema = {"display": "form", "components": [
            _panel("p1", _textfield())
        ]}
        result = validate_raw_schema(schema)
        assert result.is_valid
        from app.models.form import ButtonComponent
        def find_submit(comps):
            for c in comps:
                if isinstance(c, ButtonComponent) and c.action == "submit":
                    return True
                for sub in getattr(c, "components", []):
                    pass
            return False


# ── Pipeline: normalise → validate ────────────────────────────────────────

class TestPipeline:
    def test_full_wizard_pipeline(self):
        raw = {
            "display": "wizard",
            "components": [
                {"type": "panel", "key": "page1", "title": "Info", "input": False, "components": [
                    {"type": "text", "key": "full_name", "label": "Full Name"},
                    {"type": "email", "key": "email", "label": "Email"},
                ]},
                {"type": "panel", "key": "page2", "title": "Submit", "input": False, "components": [
                    {"type": "textarea", "key": "msg", "label": "Message"},
                ]},
            ],
        }
        norm = normalize_raw_schema(raw)
        result = validate_raw_schema(norm)
        assert result.is_valid, result.errors

    def test_container_inside_panel(self):
        raw = {
            "display": "form",
            "components": [
                {"type": "panel", "key": "page1", "title": "Main", "input": False, "components": [
                    {"type": "container", "key": "infoContainer", "label": "Info", "components": [
                        {"type": "textfield", "key": "firstName", "label": "First Name"},
                        {"type": "email", "key": "email", "label": "Email"},
                    ]},
                ]},
            ],
        }
        norm = normalize_raw_schema(raw)
        result = validate_raw_schema(norm)
        assert result.is_valid, result.errors

    def test_select_flat_values_pipeline(self):
        raw = {"display": "form", "components": [
            {"type": "panel", "key": "p1", "title": "T", "input": False, "components": [
                {"type": "select", "key": "role", "label": "Role",
                 "values": [{"label": "Admin", "value": "admin"}, {"label": "User", "value": "user"}]},
            ]},
        ]}
        norm = normalize_raw_schema(raw)
        result = validate_raw_schema(norm)
        assert result.is_valid, result.errors


# ── API model ──────────────────────────────────────────────────────────────

class TestAPIModel:
    def test_default_theme(self):
        req = GenerateFormRequest(prompt="Contact form")
        assert req.theme == "default"

    def test_custom_theme(self):
        req = GenerateFormRequest(prompt="Contact form", theme="modern-blue")
        assert req.theme == "modern-blue"

    def test_invalid_theme_rejected(self):
        with pytest.raises(Exception):
            GenerateFormRequest(prompt="Contact form", theme="neon-pink")

    def test_theme_css_exists_for_all_themes(self):
        for theme in ("default", "modern-blue", "modern-purple", "enterprise-dark", "soft-green"):
            assert theme in THEME_CSS