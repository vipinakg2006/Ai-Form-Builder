import json
from openai import OpenAI

from app.config import LLM_PROVIDER, OPENAI_API_KEY, OPENAI_MODEL, GROQ_API_KEY, GROQ_MODEL
from app.prompts.prompts import SYSTEM_PROMPT


def _get_client() -> tuple[OpenAI, str]:
    """Returns (client, model) based on LLM_PROVIDER setting."""
    if LLM_PROVIDER == "openai":
        return OpenAI(api_key=OPENAI_API_KEY), OPENAI_MODEL
    else:  # groq
        return OpenAI(
            api_key=GROQ_API_KEY,
            base_url="https://api.groq.com/openai/v1"
        ), GROQ_MODEL


def generate_form_schema(user_prompt: str, theme_data: dict):

    client, model = _get_client()

    completion = client.chat.completions.create(
        model=model,
        temperature=0.7,
        response_format={"type": "json_object"},
        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": f""" Generate a Form.io schema. User Request: {user_prompt} Theme: {json.dumps(theme_data)} """
            }
        ]
    )

    content = completion.choices[0].message.content

    return json.loads(content)


def generate_page_schema(user_prompt: str, theme_data: dict):

    from app.prompts.page_prompt import PAGE_SYSTEM_PROMPT

    client, model = _get_client()

    completion = client.chat.completions.create(
        model=model,
        temperature=0.7,
        response_format={"type": "json_object"},
        messages=[
            {
                "role": "system",
                "content": PAGE_SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": f""" Generate a Form.io static page schema. User Request: {user_prompt} Theme: {json.dumps(theme_data)} """
            }
        ]
    )

    content = completion.choices[0].message.content

    return json.loads(content)