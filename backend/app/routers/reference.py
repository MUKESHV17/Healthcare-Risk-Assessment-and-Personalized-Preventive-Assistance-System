"""Medical reference endpoints powering bilingual tooltips, ranges, and model metrics."""

from __future__ import annotations

import json
from typing import Any

from fastapi import APIRouter

from app.core.config import get_settings
from app.schemas.ocr import LabReferenceResponse
from app.services.ml_service import SUPPORTED_DISEASES, _resolve_artifacts_dir
from app.services.ocr_service import load_lab_reference

router = APIRouter(prefix="/reference", tags=["Reference"])

DATASET_SOURCES: dict[str, str] = {
    "diabetes": "Pima Indians Diabetes Dataset (NIDDK / UCI)",
    "heart": "UCI Heart Disease (Cleveland Clinic Cohort)",
    "kidney": "UCI Chronic Kidney Disease (CKD) Dataset",
    "liver": "Indian Liver Patient Dataset (ILPD, Andhra Pradesh)",
}


@router.get(
    "/labs",
    response_model=LabReferenceResponse,
    summary="Get lab test synonyms, normal ranges, and English/Tamil tooltips",
)
def get_lab_reference() -> LabReferenceResponse:
    """Return bilingual lab test reference metadata."""
    data = load_lab_reference()
    return LabReferenceResponse(**data)


@router.get(
    "/models",
    summary="Get trained ML model metadata, benchmark metrics, and limitations",
)
def get_model_reference() -> dict[str, Any]:
    """Return model artifacts metadata from {disease}_meta.json for transparency."""
    artifacts_dir = _resolve_artifacts_dir()
    models: list[dict[str, Any]] = []
    for disease in SUPPORTED_DISEASES:
        meta_path = artifacts_dir / f"{disease}_meta.json"
        if not meta_path.exists():
            continue
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        models.append(
            {
                "disease": meta.get("disease", disease),
                "display_name": meta.get("display_name", disease.title()),
                "dataset_source": DATASET_SOURCES.get(disease, "Public Clinical Dataset"),
                "best_model": meta.get("best_model"),
                "calibration_method": meta.get("calibration_method", "sigmoid"),
                "dataset_rows": meta.get("dataset_rows"),
                "positive_rate": meta.get("positive_rate"),
                "required_features": meta.get("required_features", []),
                "optional_features": meta.get("optional_features", []),
                "metrics": meta.get("metrics", {}),
                "trained_at": meta.get("trained_at"),
            }
        )

    return {
        "models": models,
        "risk_bands": {"low": "< 33%", "moderate": "33% - 66%", "high": "> 66%"},
        "limitations": [
            "Trained on small public benchmark datasets (303 to 768 rows) with demographic skews.",
            "UCI CKD source CSV contains previously imputed baseline values in some fields.",
            "Reduced feature set prioritizes lab tests normal users actually have, trading ceiling accuracy for usability.",
            "Not prospectively validated in a clinical trial or cleared by medical regulators.",
        ],
        "disclaimer": get_settings().DISCLAIMER,
    }
