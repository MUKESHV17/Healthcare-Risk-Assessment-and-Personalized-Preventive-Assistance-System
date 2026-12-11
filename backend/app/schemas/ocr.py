"""Pydantic v2 schemas for OCR extraction and lab reference endpoints."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel


class ExtractedFieldOut(BaseModel):
    """Single biomarker extracted from a lab report."""

    name: str
    display_name: str
    value: float
    unit: str
    confidence: float
    source_text: str
    needs_review: bool
    is_abnormal: bool
    normal_range: str


class OcrExtractResponse(BaseModel):
    """Response payload for POST /api/v1/ocr/extract."""

    filename: str
    extraction_method: str
    extracted_count: int
    fields: list[ExtractedFieldOut]
    extracted_values: dict[str, float]
    missing_required_by_disease: dict[str, list[str]]
    all_missing_required_features: list[str]
    raw_text_preview: str
    disclaimer: str = "This is a screening aid, not a diagnosis."


class LabReferenceResponse(BaseModel):
    """Response payload for GET /api/v1/reference/labs."""

    version: str
    labs: dict[str, Any]
    disclaimer: str = "This is a screening aid, not a diagnosis."
