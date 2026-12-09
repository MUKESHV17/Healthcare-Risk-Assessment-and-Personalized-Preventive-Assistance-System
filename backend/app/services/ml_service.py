"""ML inference and SHAP explainability service for MedRisk AI.

Loads the trained calibrated disease models, SHAP explainers, and metadata
JSON files produced by ``backend/ml/train.py``.
"""

from __future__ import annotations

import json
import math
from functools import lru_cache
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd

from app.core.config import BACKEND_DIR, get_settings

SUPPORTED_DISEASES: tuple[str, ...] = ("diabetes", "heart", "kidney", "liver")

# Common aliases so callers (forms, OCR parsers, tests) can supply either
# canonical feature names or raw dataset/clinical synonyms.
FEATURE_ALIASES: dict[str, str] = {
    "gender": "sex",
    "trestbps": "resting_bp",
    "chol": "cholesterol",
    "fbs": "fasting_blood_sugar",
    "cp": "chest_pain_type",
    "exang": "exercise_angina",
    "thalach": "max_heart_rate",
    "bp": "blood_pressure",
    "bu": "blood_urea",
    "urea": "blood_urea",
    "sc": "serum_creatinine",
    "creatinine": "serum_creatinine",
    "sod": "sodium",
    "pot": "potassium",
    "hemo": "hemoglobin",
    "hb": "hemoglobin",
    "htn": "hypertension",
    "al": "urine_albumin",
    "wbcc": "wbc_count",
    "wbc": "wbc_count",
    "rbcc": "rbc_count",
    "rbc": "rbc_count",
    "tot_bilirubin": "total_bilirubin",
    "alkphos": "alkaline_phosphatase",
    "alp": "alkaline_phosphatase",
    "alt": "sgpt",
    "ast": "sgot",
    "tot_proteins": "total_proteins",
    "total_protein": "total_proteins",
}


class UnknownDiseaseError(ValueError):
    """Raised when an unsupported disease identifier is requested."""


class MissingFeaturesError(ValueError):
    """Raised when required features for a disease prediction are missing."""

    def __init__(self, disease: str, missing_features: list[str]) -> None:
        self.disease = disease
        self.missing_features = missing_features
        joined = ", ".join(missing_features)
        super().__init__(f"Missing required features for '{disease}': {joined}")


def _resolve_artifacts_dir(artifacts_dir: str | Path | None = None) -> Path:
    """Resolve ML artifacts directory relative to backend root when needed."""
    if artifacts_dir is not None:
        path = Path(artifacts_dir)
    else:
        configured = Path(get_settings().ML_ARTIFACTS_DIR)
        path = configured if configured.is_absolute() else BACKEND_DIR / configured
    return path.resolve()


def _parse_numeric_or_category(key: str, raw_value: Any) -> float:
    """Normalize numeric, boolean, and categorical values (e.g. sex) into float."""
    if raw_value is None:
        return float("nan")
    if isinstance(raw_value, bool):
        return 1.0 if raw_value else 0.0
    if isinstance(raw_value, (int, float)):
        val = float(raw_value)
        return float("nan") if math.isnan(val) else val

    text = str(raw_value).strip()
    if text == "" or text.lower() in {"na", "nan", "null", "none", "?"}:
        return float("nan")

    lower = text.lower()
    if key == "sex":
        if lower in {"male", "m", "1", "1.0"}:
            return 1.0
        if lower in {"female", "f", "0", "0.0"}:
            return 0.0

    if key in {"hypertension", "exercise_angina", "fasting_blood_sugar"}:
        if lower in {"yes", "y", "true", "1", "1.0"}:
            return 1.0
        if lower in {"no", "n", "false", "0", "0.0"}:
            return 0.0

    try:
        return float(text)
    except ValueError as exc:
        raise ValueError(f"Invalid numeric value for feature '{key}': {raw_value!r}") from exc


def normalize_features(features: dict[str, Any]) -> dict[str, float]:
    """Canonicalize feature keys, apply safe clinical derivations, and coerce floats."""
    normalized: dict[str, float] = {}

    # Apply aliases first so explicit canonical keys take precedence if both exist
    for raw_key, raw_val in features.items():
        clean_key = raw_key.strip().lower()
        canonical_key = FEATURE_ALIASES.get(clean_key, clean_key)
        if clean_key in FEATURE_ALIASES and canonical_key in features:
            continue
        normalized[canonical_key] = _parse_numeric_or_category(canonical_key, raw_val)

    # Derive fasting_blood_sugar (>120 mg/dL) automatically if glucose is provided
    if (
        "fasting_blood_sugar" not in normalized
        or math.isnan(normalized.get("fasting_blood_sugar", float("nan")))
    ) and "glucose" in normalized and not math.isnan(normalized["glucose"]):
        normalized["fasting_blood_sugar"] = 1.0 if normalized["glucose"] > 120.0 else 0.0

    # Derive A/G ratio from albumin and total_proteins if omitted for liver screening
    if (
        "ag_ratio" not in normalized
        or math.isnan(normalized.get("ag_ratio", float("nan")))
    ):
        alb = normalized.get("albumin", float("nan"))
        tot_prot = normalized.get("total_proteins", float("nan"))
        if not math.isnan(alb) and not math.isnan(tot_prot) and tot_prot > alb:
            normalized["ag_ratio"] = round(alb / (tot_prot - alb), 4)

    return normalized


def _extract_positive_shap_row(raw_shap: Any) -> np.ndarray:
    """Extract 1D SHAP impact vector for the positive class on a single sample."""
    if isinstance(raw_shap, list):
        arr = np.asarray(raw_shap[1])
        return arr[0]
    arr = np.asarray(raw_shap)
    if arr.ndim == 3:
        return arr[0, :, 1]
    if arr.ndim == 2:
        return arr[0]
    return arr


def _classify_risk_level(probability: float, thresholds: dict[str, float]) -> str:
    """Map calibrated probability into Low / Moderate / High risk band."""
    low_max = float(thresholds.get("low_max", 0.33))
    moderate_max = float(thresholds.get("moderate_max", 0.66))
    if probability < low_max:
        return "Low"
    if probability <= moderate_max:
        return "Moderate"
    return "High"


@lru_cache(maxsize=8)
def _load_disease_bundle(disease: str, artifacts_dir: Path) -> dict[str, Any]:
    """Load and cache calibrated model, SHAP explainer bundle, and metadata JSON."""
    if disease not in SUPPORTED_DISEASES:
        raise UnknownDiseaseError(
            f"Unsupported disease '{disease}'. Expected one of: {', '.join(SUPPORTED_DISEASES)}"
        )

    model_path = artifacts_dir / f"{disease}_model.joblib"
    explainer_path = artifacts_dir / f"{disease}_explainer.joblib"
    meta_path = artifacts_dir / f"{disease}_meta.json"

    for path in (model_path, explainer_path, meta_path):
        if not path.exists():
            raise FileNotFoundError(
                f"Missing ML artifact at {path}. Run `python ml/train.py` first."
            )

    model = joblib.load(model_path)
    explainer_bundle = joblib.load(explainer_path)
    meta = json.loads(meta_path.read_text(encoding="utf-8"))

    return {
        "model": model,
        "explainer_bundle": explainer_bundle,
        "meta": meta,
    }


def get_disease_metadata(
    disease: str,
    artifacts_dir: str | Path | None = None,
) -> dict[str, Any]:
    """Return metadata JSON for a given disease."""
    resolved_dir = _resolve_artifacts_dir(artifacts_dir)
    return _load_disease_bundle(disease.strip().lower(), resolved_dir)["meta"]


def predict_one(
    disease: str,
    features: dict[str, Any],
    *,
    artifacts_dir: str | Path | None = None,
    top_n: int = 5,
) -> dict[str, Any]:
    """Predict calibrated risk probability, level, and SHAP top factors for one disease.

    Raises:
        UnknownDiseaseError: If ``disease`` is not supported.
        MissingFeaturesError: If one or more required features are missing.
    """
    disease_key = disease.strip().lower()
    resolved_dir = _resolve_artifacts_dir(artifacts_dir)
    bundle = _load_disease_bundle(disease_key, resolved_dir)

    meta: dict[str, Any] = bundle["meta"]
    model = bundle["model"]
    explainer_bundle: dict[str, Any] = bundle["explainer_bundle"]

    normalized = normalize_features(features)
    required_features: list[str] = meta["required_features"]
    feature_specs: list[dict[str, Any]] = meta["features"]
    feature_names: list[str] = [f["name"] for f in feature_specs]
    spec_by_name = {f["name"]: f for f in feature_specs}

    missing_required = [
        fname
        for fname in required_features
        if fname not in normalized or math.isnan(normalized[fname])
    ]
    if missing_required:
        raise MissingFeaturesError(disease_key, missing_required)

    # Assemble 1-row DataFrame in exact training column order
    row_values: dict[str, float] = {}
    imputed_optional: list[str] = []
    for fname in feature_names:
        val = normalized.get(fname, float("nan"))
        if math.isnan(val):
            imputed_optional.append(fname)
        row_values[fname] = val

    input_df = pd.DataFrame([row_values], columns=feature_names)

    probability = float(model.predict_proba(input_df)[0, 1])
    probability = round(min(max(probability, 0.0), 1.0), 4)
    level = _classify_risk_level(probability, meta.get("thresholds", {}))

    # Compute SHAP attributions using the fitted training preprocessor + explainer
    preprocessor = explainer_bundle["preprocessor"]
    explainer = explainer_bundle["explainer"]
    X_imputed = preprocessor.named_steps["imputer"].transform(input_df)
    X_scaled = preprocessor.named_steps["scaler"].transform(X_imputed)

    raw_shap = explainer.shap_values(X_scaled)
    shap_row = _extract_positive_shap_row(raw_shap)

    factors: list[dict[str, Any]] = []
    for idx, fname in enumerate(feature_names):
        impact = float(shap_row[idx])
        spec = spec_by_name[fname]
        was_imputed = fname in imputed_optional
        display_val = float(X_imputed[0, idx]) if was_imputed else float(row_values[fname])
        direction = (
            "increases_risk"
            if impact > 1e-6
            else ("decreases_risk" if impact < -1e-6 else "neutral")
        )
        factors.append(
            {
                "feature": fname,
                "display_name": spec["display_name"],
                "value": round(display_val, 3),
                "unit": spec["unit"],
                "normal_range": spec["normal_range"],
                "imputed": was_imputed,
                "impact": round(impact, 4),
                "direction": direction,
            }
        )

    factors.sort(key=lambda item: abs(item["impact"]), reverse=True)

    return {
        "disease": disease_key,
        "display_name": meta["display_name"],
        "model": meta["best_model"],
        "probability": probability,
        "percentage": round(probability * 100.0, 1),
        "level": level,
        "imputed_optional_features": imputed_optional,
        "top_factors": factors[:top_n],
        "all_factors": factors,
        "disclaimer": meta.get("disclaimer", "This is a screening aid, not a diagnosis."),
    }


def predict_all(
    features: dict[str, Any],
    *,
    artifacts_dir: str | Path | None = None,
    top_n: int = 5,
) -> dict[str, Any]:
    """Predict risk across all 4 diseases, reporting any skipped due to missing inputs."""
    resolved_dir = _resolve_artifacts_dir(artifacts_dir)
    predictions: dict[str, dict[str, Any]] = {}
    not_predicted: dict[str, dict[str, Any]] = {}

    for disease in SUPPORTED_DISEASES:
        try:
            predictions[disease] = predict_one(
                disease,
                features,
                artifacts_dir=resolved_dir,
                top_n=top_n,
            )
        except MissingFeaturesError as exc:
            meta = _load_disease_bundle(disease, resolved_dir)["meta"]
            not_predicted[disease] = {
                "disease": disease,
                "display_name": meta["display_name"],
                "missing_features": exc.missing_features,
                "reason": f"Missing required inputs: {', '.join(exc.missing_features)}",
            }

    return {
        "predictions": predictions,
        "not_predicted": not_predicted,
        "predicted_count": len(predictions),
        "disclaimer": "This is a screening aid, not a diagnosis.",
    }
