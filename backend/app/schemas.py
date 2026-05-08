from typing import Literal, Dict, Any
from pydantic import BaseModel


ThemeType = Literal[
    "default",
    "modern-blue",
    "modern-purple",
    "enterprise-dark",
    "soft-green"
]


class GenerateFormRequest(BaseModel):
    prompt: str
    theme: ThemeType = "default"


FormioSchema = Dict[str, Any]