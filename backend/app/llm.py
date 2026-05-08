import json
from openai import OpenAI

from app.config import OPENAI_API_KEY, OPENAI_MODEL
from app.prompts.prompts import SYSTEM_PROMPT

client = OpenAI(api_key=OPENAI_API_KEY)


def generate_form_schema(user_prompt: str, theme_data: dict):

    completion = client.chat.completions.create(
        model=OPENAI_MODEL,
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

    completion = client.chat.completions.create(
        model=OPENAI_MODEL,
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