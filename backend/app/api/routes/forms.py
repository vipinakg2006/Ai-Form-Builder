from __future__ import annotations

import logging
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Request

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
        400: {"model": ErrorResponse, "description": "Prompt too long or validation failed"},
        429: {"model": ErrorResponse, "description": "Rate limit exceeded"},
        502: {"model": ErrorResponse, "description": "AI provider error"},
    },
    summary="Generate a Form.io schema from a natural language prompt",
)
async def generate_form(
    payload: GenerateFormRequest,
    service: Annotated[FormGeneratorService, Depends(get_form_generator_service)],
    request: Request,
) -> Any:
    try:
        schema = await service.generate(payload.prompt)
        return GenerateFormResponse.model_validate({"schema": schema.to_formio_dict()})

    except PromptTooLongError as exc:
        return _error_response(
            request,
            status_code=400,
            code="PROMPT_TOO_LONG",
            message="Prompt exceeds maximum allowed length.",
            detail=str(exc),
        )

    except SchemaValidationError as exc:
        logger.error("Schema validation failed: %s", exc)
        return _error_response(
            request,
            status_code=400,
            code="SCHEMA_INVALID",
            message="Could not produce a valid Form.io schema for the given prompt.",
            detail=str(exc),
        )

    except AIProviderError as exc:
        logger.error("AI provider error: %s", exc)
        return _error_response(
            request,
            status_code=502,
            code="AI_PROVIDER_ERROR",
            message="The AI provider failed to respond. Please try again.",
            detail=str(exc),
        )


def _error_response(
    request: Request,
    status_code: int,
    code: str,
    message: str,
    detail: str | None = None,
) -> Any:
    from fastapi.responses import JSONResponse

    body = ErrorResponse(error=ErrorDetail(code=code, message=message, detail=detail))
    return JSONResponse(status_code=status_code, content=body.model_dump())