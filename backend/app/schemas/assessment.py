"""Pydantic v2 schemas for assessments, biomarkers, what-if, comparisons, and trends."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.services.ml_service import FEATURE_ALIASES


def _coerce_binary_flag(value: Any, field_name: str) -> float | None:
    if value is None or value == "":
        return None
    if isinstance(value, bool):
        return 1.0 if value else 0.0
    if isinstance(value, (int, float)):
        if value in (0, 1, 0.0, 1.0):
            return float(value)
        raise ValueError(f"'{field_name}' must be 0 (No) or 1 (Yes).")
    text = str(value).strip().lower()
    if text in {"1", "1.0", "yes", "y", "true"}:
        return 1.0
    if text in {"0", "0.0", "no", "n", "false"}:
        return 0.0
    raise ValueError(f"'{field_name}' must be 0/1 or Yes/No.")


def _coerce_sex(value: Any) -> float | None:
    if value is None or value == "":
        return None
    if isinstance(value, (int, float)) and value in (0, 1, 0.0, 1.0):
        return float(value)
    text = str(value).strip().lower()
    if text in {"male", "m", "1", "1.0"}:
        return 1.0
    if text in {"female", "f", "0", "0.0"}:
        return 0.0
    raise ValueError("'sex' must be Male/Female or 1/0.")


class BiomarkerValues(BaseModel):
    """Validated biomarker and simple intake values with realistic clinical bounds."""

    # Demographics & general
    age: float | None = Field(
        default=None,
        ge=1,
        le=120,
        description="Age in years (1 - 120).",
    )
    sex: float | None = Field(
        default=None,
        ge=0,
        le=1,
        description="Biological sex (1=Male, 0=Female; also accepts 'Male'/'Female').",
    )

    # Diabetes markers
    glucose: float | None = Field(
        default=None,
        ge=20,
        le=700,
        description="Plasma glucose in mg/dL (realistic range: 20 - 700).",
    )
    bmi: float | None = Field(
        default=None,
        ge=10.0,
        le=80.0,
        description="Body Mass Index in kg/m² (realistic range: 10 - 80).",
    )
    blood_pressure: float | None = Field(
        default=None,
        ge=30,
        le=160,
        description="Diastolic blood pressure in mmHg (realistic range: 30 - 160).",
    )
    insulin: float | None = Field(
        default=None,
        ge=0,
        le=1000,
        description="Serum insulin in µU/mL (realistic range: 0 - 1000).",
    )
    pregnancies: float | None = Field(
        default=None,
        ge=0,
        le=20,
        description="Number of pregnancies (0 - 20).",
    )

    # Heart markers
    resting_bp: float | None = Field(
        default=None,
        ge=60,
        le=260,
        description="Resting systolic blood pressure in mmHg (realistic range: 60 - 260).",
    )
    cholesterol: float | None = Field(
        default=None,
        ge=50,
        le=700,
        description="Serum total cholesterol in mg/dL (realistic range: 50 - 700).",
    )
    fasting_blood_sugar: float | None = Field(
        default=None,
        ge=0,
        le=1,
        description="1 if fasting blood sugar > 120 mg/dL else 0.",
    )
    chest_pain_type: float | None = Field(
        default=None,
        ge=0,
        le=3,
        description="Chest pain type (0=Typical, 1=Atypical, 2=Non-anginal, 3=Asymptomatic).",
    )
    exercise_angina: float | None = Field(
        default=None,
        ge=0,
        le=1,
        description="Exercise-induced angina (1=Yes, 0=No).",
    )
    max_heart_rate: float | None = Field(
        default=None,
        ge=40,
        le=230,
        description="Maximum heart rate in bpm (realistic range: 40 - 230).",
    )
    resting_heart_rate: float | None = Field(
        default=None,
        ge=30,
        le=220,
        description="Resting heart rate in bpm (realistic range: 30 - 220).",
    )

    # Kidney markers
    blood_urea: float | None = Field(
        default=None,
        ge=1,
        le=450,
        description="Blood urea in mg/dL (realistic range: 1 - 450).",
    )
    serum_creatinine: float | None = Field(
        default=None,
        ge=0.1,
        le=15.0,
        description="Serum creatinine in mg/dL (realistic range: 0.1 - 15.0).",
    )
    sodium: float | None = Field(
        default=None,
        ge=90,
        le=180,
        description="Serum sodium in mEq/L (realistic range: 90 - 180).",
    )
    potassium: float | None = Field(
        default=None,
        ge=1.5,
        le=12.0,
        description="Serum potassium in mEq/L (realistic range: 1.5 - 12).",
    )
    hemoglobin: float | None = Field(
        default=None,
        ge=2.0,
        le=24.0,
        description="Hemoglobin in g/dL (realistic range: 2 - 24).",
    )
    hypertension: float | None = Field(
        default=None,
        ge=0,
        le=1,
        description="Diagnosed hypertension (1=Yes, 0=No).",
    )
    urine_albumin: float | None = Field(
        default=None,
        ge=0,
        le=5,
        description="Urine albumin dipstick level (0 - 5).",
    )
    wbc_count: float | None = Field(
        default=None,
        ge=500,
        le=50000,
        description="White blood cell count in cells/µL (realistic range: 500 - 50000).",
    )
    rbc_count: float | None = Field(
        default=None,
        ge=1.0,
        le=10.0,
        description="Red blood cell count in million/µL (realistic range: 1.0 - 10.0).",
    )

    # Liver markers
    total_bilirubin: float | None = Field(
        default=None,
        ge=0.0,
        le=100.0,
        description="Total bilirubin in mg/dL (realistic range: 0 - 100).",
    )
    direct_bilirubin: float | None = Field(
        default=None,
        ge=0.0,
        le=50.0,
        description="Direct bilirubin in mg/dL (realistic range: 0 - 50).",
    )
    alkaline_phosphatase: float | None = Field(
        default=None,
        ge=10,
        le=3000,
        description="Alkaline phosphatase in U/L (realistic range: 10 - 3000).",
    )
    sgpt: float | None = Field(
        default=None,
        ge=1,
        le=3000,
        description="SGPT / ALT in U/L (realistic range: 1 - 3000).",
    )
    sgot: float | None = Field(
        default=None,
        ge=1,
        le=6000,
        description="SGOT / AST in U/L (realistic range: 1 - 6000).",
    )
    total_proteins: float | None = Field(
        default=None,
        ge=1.0,
        le=15.0,
        description="Total serum proteins in g/dL (realistic range: 1 - 15).",
    )
    albumin: float | None = Field(
        default=None,
        ge=0.5,
        le=8.0,
        description="Serum albumin in g/dL (realistic range: 0.5 - 8).",
    )
    ag_ratio: float | None = Field(
        default=None,
        ge=0.1,
        le=5.0,
        description="Albumin/Globulin ratio (realistic range: 0.1 - 5.0).",
    )

    @model_validator(mode="before")
    @classmethod
    def canonicalize_and_clean(cls, data: Any) -> Any:
        """Map supported biomarker aliases and normalize categorical strings."""
        if not isinstance(data, dict):
            return data

        cleaned: dict[str, Any] = {}
        for raw_key, raw_val in data.items():
            key = str(raw_key).strip().lower()
            canonical = FEATURE_ALIASES.get(key, key)
            if key in FEATURE_ALIASES and canonical in data:
                continue
            if raw_val == "":
                cleaned[canonical] = None
            else:
                cleaned[canonical] = raw_val

        if "sex" in cleaned:
            cleaned["sex"] = _coerce_sex(cleaned["sex"])
        for flag_key in ("hypertension", "exercise_angina", "fasting_blood_sugar"):
            if flag_key in cleaned:
                cleaned[flag_key] = _coerce_binary_flag(cleaned[flag_key], flag_key)

        return cleaned

    @model_validator(mode="after")
    def check_clinical_consistency(self) -> BiomarkerValues:
        """Verify basic physiological relationships across related markers."""
        if (
            self.total_bilirubin is not None
            and self.direct_bilirubin is not None
            and self.direct_bilirubin > self.total_bilirubin + 0.1
        ):
            raise ValueError("Direct bilirubin cannot exceed total bilirubin.")

        if (
            self.total_proteins is not None
            and self.albumin is not None
            and self.albumin > self.total_proteins + 0.1
        ):
            raise ValueError("Serum albumin cannot exceed total proteins.")

        return self

    def to_feature_dict(self) -> dict[str, float]:
        """Return only populated biomarker fields as floats."""
        return {
            key: float(val)
            for key, val in self.model_dump().items()
            if val is not None
        }


class LifestyleInput(BaseModel):
    """User lifestyle context used to personalize preventive recommendations."""

    smoking: Literal["never", "former", "current"] = "never"
    activity: Literal["sedentary", "light", "moderate", "active"] = "moderate"
    diet_type: Literal["veg", "non_veg", "eggetarian"] = "veg"
    alcohol: Literal["none", "occasional", "regular"] = "none"
    family_history: list[str] = Field(default_factory=list)


class PredictRequest(BaseModel):
    """Request payload for running risk prediction and saving an assessment."""

    source: Literal["manual", "ocr"] = "manual"
    raw_values: dict[str, Any] | None = None
    verified_values: BiomarkerValues
    lifestyle: LifestyleInput = Field(default_factory=LifestyleInput)
    report_filename: str | None = Field(default=None, max_length=255)


class WhatIfRequest(BaseModel):
    """Request payload for running non-persistent what-if simulation on an assessment."""

    assessment_id: int = Field(..., ge=1)
    modified_values: BiomarkerValues


class AssessmentOut(BaseModel):
    """Stored assessment response."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    created_at: datetime
    source: str
    raw_values: dict[str, Any]
    verified_values: dict[str, Any]
    lifestyle: dict[str, Any] | None = None
    results: dict[str, Any]
    plan: dict[str, Any]
    report_filename: str | None = None
    disclaimer: str = "This is a screening aid, not a diagnosis."


class WhatIfDiseaseDelta(BaseModel):
    """Comparison of baseline vs simulated risk for one disease."""

    disease: str
    display_name: str
    baseline_probability: float | None = None
    baseline_percentage: float | None = None
    baseline_level: str | None = None
    new_probability: float
    new_percentage: float
    new_level: str
    delta_probability: float | None = None
    delta_percentage: float | None = None
    status: Literal["improved", "worsened", "same", "new"]
    top_factors: list[dict[str, Any]]


class WhatIfResponse(BaseModel):
    """Non-persistent simulation response."""

    assessment_id: int
    simulated_values: dict[str, float]
    diseases: dict[str, WhatIfDiseaseDelta]
    not_predicted: dict[str, Any]
    saved: bool = False
    disclaimer: str = "This is a screening aid, not a diagnosis."


class CompareResponse(BaseModel):
    """Longitudinal comparison between two assessments (A -> B)."""

    assessment_a: dict[str, Any]
    assessment_b: dict[str, Any]
    disease_changes: dict[str, dict[str, Any]]
    lab_changes: dict[str, dict[str, Any]]
    disclaimer: str = "This is a screening aid, not a diagnosis."


class TrendsResponse(BaseModel):
    """Time series of biomarker values and disease risks for a user."""

    assessments_count: int
    risk_series: dict[str, list[dict[str, Any]]]
    lab_series: dict[str, list[dict[str, Any]]]
    overall_summary: dict[str, dict[str, Any]]
    disclaimer: str = "This is a screening aid, not a diagnosis."


class DeleteResponse(BaseModel):
    """Response returned after deleting an assessment."""

    deleted: bool = True
    id: int
    disclaimer: str = "This is a screening aid, not a diagnosis."
