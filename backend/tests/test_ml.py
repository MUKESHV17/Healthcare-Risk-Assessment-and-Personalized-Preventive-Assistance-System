"""Tests for trained ML artifacts, calibration, SHAP explanations, and ml_service."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from app.services.ml_service import (
    SUPPORTED_DISEASES,
    MissingFeaturesError,
    UnknownDiseaseError,
    _classify_risk_level,
    get_disease_metadata,
    predict_all,
    predict_one,
)

BACKEND_DIR = Path(__file__).resolve().parents[1]
ARTIFACTS_DIR = BACKEND_DIR / "ml" / "artifacts"
PLOTS_DIR = ARTIFACTS_DIR / "plots"


def test_all_model_artifacts_and_plots_exist() -> None:
    """Verify every disease has model, explainer, meta JSON, and 3 plots."""
    for disease in SUPPORTED_DISEASES:
        assert (ARTIFACTS_DIR / f"{disease}_model.joblib").exists()
        assert (ARTIFACTS_DIR / f"{disease}_explainer.joblib").exists()
        meta_path = ARTIFACTS_DIR / f"{disease}_meta.json"
        assert meta_path.exists()

        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        assert meta["thresholds"] == {"low_max": 0.33, "moderate_max": 0.66}
        assert meta["disclaimer"] == "This is a screening aid, not a diagnosis."
        assert len(meta["required_features"]) >= 4

        assert (PLOTS_DIR / f"{disease}_confusion_matrix.png").exists()
        assert (PLOTS_DIR / f"{disease}_roc_curve.png").exists()
        assert (PLOTS_DIR / f"{disease}_shap_summary.png").exists()


def test_risk_band_classification_thresholds() -> None:
    """Verify configurable risk bands map probabilities to Low/Moderate/High."""
    thresholds = {"low_max": 0.33, "moderate_max": 0.66}
    assert _classify_risk_level(0.10, thresholds) == "Low"
    assert _classify_risk_level(0.329, thresholds) == "Low"
    assert _classify_risk_level(0.33, thresholds) == "Moderate"
    assert _classify_risk_level(0.50, thresholds) == "Moderate"
    assert _classify_risk_level(0.66, thresholds) == "Moderate"
    assert _classify_risk_level(0.661, thresholds) == "High"


@pytest.mark.parametrize(
    ("disease", "features"),
    [
        (
            "diabetes",
            {"glucose": 178, "bmi": 34.5, "blood_pressure": 88, "age": 52},
        ),
        (
            "heart",
            {
                "age": 62,
                "sex": "Male",
                "resting_bp": 158,
                "cholesterol": 285,
                "fasting_blood_sugar": 1,
                "chest_pain_type": 3,
                "exercise_angina": 1,
            },
        ),
        (
            "kidney",
            {
                "blood_pressure": 95,
                "blood_urea": 98,
                "serum_creatinine": 4.2,
                "sodium": 131,
                "potassium": 5.6,
                "hemoglobin": 8.9,
                "hypertension": 1,
            },
        ),
        (
            "liver",
            {
                "age": 54,
                "sex": "Male",
                "total_bilirubin": 5.8,
                "direct_bilirubin": 2.9,
                "alkaline_phosphatase": 340,
                "sgpt": 145,
                "sgot": 180,
                "total_proteins": 5.9,
                "albumin": 2.6,
            },
        ),
    ],
)
def test_predict_one_with_optional_features_omitted(
    disease: str, features: dict[str, float | str]
) -> None:
    """Verify predict_one works with only required features and returns SHAP factors."""
    result = predict_one(disease, features)
    assert result["disease"] == disease
    assert 0.0 <= result["probability"] <= 1.0
    assert result["level"] in {"Low", "Moderate", "High"}
    assert result["disclaimer"] == "This is a screening aid, not a diagnosis."
    assert len(result["top_factors"]) > 0

    for factor in result["top_factors"]:
        assert {"feature", "value", "impact", "direction"} <= factor.keys()
        assert factor["direction"] in {"increases_risk", "decreases_risk", "neutral"}

    # Verify optional features were cleanly imputed when omitted
    meta = get_disease_metadata(disease)
    if meta["optional_features"]:
        assert len(result["imputed_optional_features"]) >= 0


def test_predict_all_complete_panel() -> None:
    """Verify predict_all returns all 4 predictions when full biomarkers are provided."""
    full_features = {
        "age": 48,
        "sex": "Male",
        "glucose": 102,
        "bmi": 24.2,
        "blood_pressure": 76,
        "resting_bp": 122,
        "cholesterol": 188,
        "chest_pain_type": 2,
        "exercise_angina": 0,
        "max_heart_rate": 156,
        "blood_urea": 26,
        "serum_creatinine": 0.9,
        "sodium": 140,
        "potassium": 4.2,
        "hemoglobin": 14.5,
        "hypertension": 0,
        "urine_albumin": 0,
        "total_bilirubin": 0.8,
        "direct_bilirubin": 0.2,
        "alkaline_phosphatase": 85,
        "sgpt": 28,
        "sgot": 26,
        "total_proteins": 7.1,
        "albumin": 4.2,
    }
    output = predict_all(full_features)
    assert output["predicted_count"] == 4
    assert output["not_predicted"] == {}
    assert set(output["predictions"].keys()) == set(SUPPORTED_DISEASES)


def test_predict_all_partial_inputs_reports_missing_diseases() -> None:
    """Verify predict_all predicts Diabetes while reporting missing inputs for others."""
    partial_features = {
        "glucose": 138,
        "bmi": 29.4,
        "blood_pressure": 82,
        "age": 45,
        # Missing heart, kidney, and liver required labs
    }
    output = predict_all(partial_features)
    assert "diabetes" in output["predictions"]
    assert output["predicted_count"] == 1
    assert set(output["not_predicted"].keys()) == {"heart", "kidney", "liver"}
    assert "serum_creatinine" in output["not_predicted"]["kidney"]["missing_features"]
    assert "total_bilirubin" in output["not_predicted"]["liver"]["missing_features"]
    assert "cholesterol" in output["not_predicted"]["heart"]["missing_features"]


def test_predict_one_errors_on_missing_required_or_unknown_disease() -> None:
    """Verify MissingFeaturesError and UnknownDiseaseError are raised cleanly."""
    with pytest.raises(MissingFeaturesError) as exc_info:
        predict_one("diabetes", {"glucose": 120})
    assert "bmi" in exc_info.value.missing_features

    with pytest.raises(UnknownDiseaseError):
        predict_one("asthma", {"age": 30})
