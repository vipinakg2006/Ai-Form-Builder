from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class GenerateFormRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=2000, examples=["Contact form with name, email and message"])


class GenerateFormResponse(BaseModel):
    schema_: dict[str, Any] = Field(..., alias="schema")

    model_config = {"populate_by_name": True}


class ErrorDetail(BaseModel):
    code: str
    message: str
    detail: str | None = None


class ErrorResponse(BaseModel):
    error: ErrorDetail