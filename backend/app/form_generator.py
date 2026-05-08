from app.llm import generate_form_schema
from app.validator import validate_formio_schema
from app.themes import THEMES


def build_form(prompt: str, theme: str):

    theme_data = THEMES.get(theme, THEMES["default"])

    schema = generate_form_schema(prompt, theme_data)

    if not validate_formio_schema(schema):
        raise ValueError("Invalid Form.io schema generated")

    return schema