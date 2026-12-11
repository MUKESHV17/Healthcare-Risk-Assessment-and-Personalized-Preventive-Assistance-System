"""Medical reference endpoints powering bilingual tooltips and normal ranges."""

from __future__ import annotations

from fastapi import APIRouter

from app.schemas.ocr import LabReferenceResponse
from app.services.ocr_service import load_lab_reference

router = APIRouter(prefix="/reference", tags=["Reference"])


@router.get(
    "/labs",
    response_model=LabReferenceResponse,
    summary="Get lab test synonyms, normal ranges, and English/Tamil tooltips",
)
def get_lab_reference() -> LabReferenceResponse:
    """Return bilingual lab test reference metadata."""
    data = load_lab_reference()
    return LabReferenceResponse(**data)
