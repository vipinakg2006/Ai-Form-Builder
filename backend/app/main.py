import json
import os
import re
from typing import Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None

DEFAULT_SCHEMA: dict[str, Any] = {
    "display": "form",
    "components": [
        {
            "label": "Full Name",
            "key": "fullName",
            "type": "textfield",
            "input": True,
            "placeholder": "Enter your full name",
        },
        {
            "label": "Email",
            "key": "email",
            "type": "email",
            "input": True,
            "placeholder": "Enter your email address",
        },
        {
            "label": "Age",
            "key": "age",
            "type": "number",
            "input": True,
            "validate": {"min": 0},
        },
        {
            "label": "Comments",
            "key": "comments",
            "type": "textarea",
            "input": True,
        },
        {
            "type": "button",
            "label": "Submit",
            "key": "submit",
            "input": True,
            "action": "submit",
            "theme": "primary",
        },
    ],
}

SUPPORTED_COMPONENT_TYPES = {
    "textfield",
    "email",
    "number",
    "textarea",
    "select",
    "radio",
    "checkbox",
    "button",
}

app = FastAPI(title="AI Form Generator API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class GenerateFormRequest(BaseModel):
    prompt: str = Field(..., min_length=1)


class GenerateFormResponse(BaseModel):
    schema: dict[str, Any]


def _normalize_key(value: str, fallback: str) -> str:
    key = re.sub(r"[^a-zA-Z0-9]+", " ", value).strip().lower()
    key = "".join([word.capitalize() if i else word for i, word in enumerate(key.split())])
    return key or fallback


def _normalize_schema(raw_schema: Any) -> dict[str, Any]:
    if not isinstance(raw_schema, dict):
        return DEFAULT_SCHEMA

    components = raw_schema.get("components", [])
    if not isinstance(components, list):
        components = []

    normalized_components: list[dict[str, Any]] = []
    for index, component in enumerate(components):
        if not isinstance(component, dict):
            continue

        component_type = str(component.get("type", "")).strip().lower()
        if component_type not in SUPPORTED_COMPONENT_TYPES:
            continue

        label = str(component.get("label", f"Field {index + 1}")).strip() or f"Field {index + 1}"
        key = str(component.get("key", "")).strip() or _normalize_key(label, f"field{index + 1}")

        normalized = {
            **component,
            "type": component_type,
            "label": label,
            "key": key,
        }

        if component_type != "button":
            normalized["input"] = True
        else:
            normalized.setdefault("action", "submit")
            normalized.setdefault("theme", "primary")
            normalized.setdefault("input", True)
            normalized.setdefault("label", "Submit")
            normalized.setdefault("key", "submit")

        normalized_components.append(normalized)

    if not normalized_components:
        return DEFAULT_SCHEMA

    has_submit_button = any(c.get("type") == "button" and c.get("action") == "submit" for c in normalized_components)
    if not has_submit_button:
        normalized_components.append(
            {
                "type": "button",
                "label": "Submit",
                "key": "submit",
                "input": True,
                "action": "submit",
                "theme": "primary",
            }
        )

    return {
        "display": "form",
        "components": normalized_components,
    }


def _safe_json_loads(raw_text: str) -> Any:
    try:
        return json.loads(raw_text)
    except json.JSONDecodeError:
        # Try extracting the first JSON object from mixed output.
        match = re.search(r"\{[\s\S]*\}", raw_text)
        if not match:
            raise
        return json.loads(match.group(0))


def generate_schema_with_ai(prompt: str) -> dict[str, Any]:
    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    if not api_key or OpenAI is None:
        return DEFAULT_SCHEMA

    client = OpenAI(api_key=api_key)
    instructions = (
        "You generate Form.io form schemas. Return only valid JSON with this shape: "
        '{"display":"form","components":[...]}.\n'
        "Use component types only from: textfield, email, number, textarea, select, radio, checkbox, button.\n"
        "Each component must include: type, label, key, input.\n"
        "For select/radio include a values array like [{\"label\":\"A\",\"value\":\"a\"}].\n"
        "Always include one submit button with type=button and action=submit."
    )

    response = client.responses.create(
        model=model,
        temperature=0.2,
        input=[
            {"role": "system", "content": instructions},
            {"role": "user", "content": prompt},
        ],
    )
    output_text = response.output_text or ""
    parsed = _safe_json_loads(output_text)
    return _normalize_schema(parsed)


@app.post("/generate-form", response_model=GenerateFormResponse)
def generate_form(payload: GenerateFormRequest) -> GenerateFormResponse:
    prompt = payload.prompt.strip()
    if not prompt:
        return GenerateFormResponse(schema=DEFAULT_SCHEMA)

    try:
        schema = generate_schema_with_ai(prompt)
    except Exception:
        schema = DEFAULT_SCHEMA

    return GenerateFormResponse(schema=schema)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}
