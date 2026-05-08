from __future__ import annotations

import logging
from typing import Annotated, Any

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from app.core.exceptions import AIProviderError, PromptTooLongError, SchemaValidationError
from app.models.api import ErrorDetail, ErrorResponse, GenerateFormRequest, GenerateFormResponse
from app.services.form_generator import FormGeneratorService

from .deps import get_form_generator_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1", tags=["forms"])


@router.post(
    "/generate-form",
    response_model=GenerateFormResponse,
    responses={
        400: {"model": ErrorResponse},
        429: {"model": ErrorResponse},
        502: {"model": ErrorResponse},
    },
    summary="Generate a Form.io schema from a natural language prompt",
)
async def generate_form(
    payload: GenerateFormRequest,
    service: Annotated[FormGeneratorService, Depends(get_form_generator_service)],
) -> Any:
    try:
        schema = await service.generate(payload.prompt, theme=payload.theme)
        return GenerateFormResponse.model_validate({"schema": schema.to_formio_dict()})

    except PromptTooLongError as exc:
        return _err(400, "PROMPT_TOO_LONG", "Prompt exceeds maximum allowed length.", str(exc))
    except SchemaValidationError as exc:
        logger.error("Schema validation failed: %s", exc)
        return _err(400, "SCHEMA_INVALID", "Could not produce a valid Form.io schema.", str(exc))
    except AIProviderError as exc:
        logger.error("AI provider error: %s", exc)
        return _err(502, "AI_PROVIDER_ERROR", "AI provider failed. Please try again.", str(exc))


def _err(status: int, code: str, message: str, detail: str | None = None) -> JSONResponse:
    body = ErrorResponse(error=ErrorDetail(code=code, message=message, detail=detail))
    return JSONResponse(status_code=status, content=body.model_dump())