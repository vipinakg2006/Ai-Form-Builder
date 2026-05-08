from app.llm import generate_page_schema
from app.validator import validate_formio_schema
from app.themes import THEMES


def build_static_page(prompt: str, theme: str):

    theme_data = THEMES.get(theme, THEMES["default"])

    schema = generate_page_schema(prompt, theme_data)

    if not validate_formio_schema(schema):
        raise ValueError("Invalid page schema generated")

    return schema