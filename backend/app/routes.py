from fastapi import APIRouter, HTTPException

from app.schemas import (
    GenerateFormRequest
)

from app.form_generator import build_form
from app.page_generator import build_static_page

router = APIRouter(prefix="/api/v1")


@router.post(
    "/generate-form"
)
def generate_form(payload: GenerateFormRequest):

    try:
        form_json = build_form(
            prompt=payload.prompt,
            theme=payload.theme
        )

        return  form_json

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
        
        
@router.post("/generate-page")
def generate_page(payload: GenerateFormRequest):

    try:
        page_json = build_static_page(
            prompt=payload.prompt,
            theme=payload.theme
        )

        return page_json

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )