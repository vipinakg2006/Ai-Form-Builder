from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

ThemeOption = Literal["default", "modern-blue", "modern-purple", "enterprise-dark", "soft-green"]

# Injected into the AI prompt so it knows what CSS to produce inside content/htmlelement components
THEME_CSS: dict[str, str] = {
    "default": "",
    "modern-blue": (
        "Banner: background:linear-gradient(135deg,#EFF6FF,#DBEAFE); border-left:4px solid #3B82F6; border-radius:12px; padding:20px 24px. "
        "Cards: background:#F8FAFC; border:1px solid #E2E8F0; border-radius:12px; padding:16px 20px; box-shadow:0 1px 3px rgba(0,0,0,.06). "
        "Section headers: color:#1D4ED8; font-size:15px; font-weight:600; margin-bottom:8px. "
        "Accent color: #3B82F6. Button: background:#3B82F6; color:#fff; border-radius:8px."
    ),
    "modern-purple": (
        "Banner: background:linear-gradient(135deg,#F5F3FF,#EDE9FE); border-left:4px solid #7C3AED; border-radius:12px; padding:20px 24px. "
        "Cards: background:#FAFAF9; border:1px solid #E9D5FF; border-radius:12px; padding:16px 20px; box-shadow:0 1px 4px rgba(109,40,217,.07). "
        "Section headers: color:#6D28D9; font-size:15px; font-weight:600. "
        "Accent color: #7C3AED. Button: background:#7C3AED; color:#fff; border-radius:8px."
    ),
    "enterprise-dark": (
        "Banner: background:#1E293B; color:#F1F5F9; border-left:4px solid #0EA5E9; border-radius:10px; padding:20px 24px. "
        "Cards: background:#334155; color:#E2E8F0; border:1px solid #475569; border-radius:10px; padding:16px 20px. "
        "Section headers: color:#38BDF8; font-size:15px; font-weight:600. "
        "Accent: #0EA5E9. Button: background:#0EA5E9; color:#fff; border-radius:8px."
    ),
    "soft-green": (
        "Banner: background:linear-gradient(135deg,#F0FDF4,#DCFCE7); border-left:4px solid #16A34A; border-radius:12px; padding:20px 24px. "
        "Cards: background:#F7FEF9; border:1px solid #BBF7D0; border-radius:12px; padding:16px 20px; box-shadow:0 1px 3px rgba(22,163,74,.06). "
        "Section headers: color:#15803D; font-size:15px; font-weight:600. "
        "Accent: #16A34A. Button: background:#16A34A; color:#fff; border-radius:8px."
    ),
}


class GenerateFormRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=2000)
    theme: ThemeOption = Field(default="default")


class GenerateFormResponse(BaseModel):
    schema_: dict[str, Any] = Field(..., alias="schema")

    model_config = {"populate_by_name": True}


class ErrorDetail(BaseModel):
    code: str
    message: str
    detail: str | None = None


class ErrorResponse(BaseModel):
    error: ErrorDetail