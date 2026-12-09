"""MedRisk AI — ML Training, Calibration, Evaluation, and SHAP Pipeline.

Trains and compares Logistic Regression, Random Forest, and XGBoost across
four chronic disease screening datasets (Diabetes, Heart Disease, Chronic
Kidney Disease, Liver Disease) using only realistic lab-report and simple
intake-form features.

Usage:
    python -m ml.train
    # or from /backend:
    python ml/train.py
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

os.environ.setdefault("MPLCONFIGDIR", "/tmp/mpl")

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shap
from imblearn.over_sampling import SMOTE
from imblearn.pipeline import Pipeline as ImbPipeline
from sklearn.base import clone
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)
from sklearn.model_selection import StratifiedKFold, cross_validate, train_test_split
from sklearn.pipeline import Pipeline as SkPipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

RANDOM_STATE = 42
TEST_SIZE = 0.20
CV_FOLDS = 5

ML_DIR = Path(__file__).resolve().parent
RAW_DATA_DIR = ML_DIR / "data" / "raw"
PROCESSED_DATA_DIR = ML_DIR / "data" / "processed"
ARTIFACTS_DIR = ML_DIR / "artifacts"
PLOTS_DIR = ARTIFACTS_DIR / "plots"
ROOT_DIR = ML_DIR.parent.parent
DOCS_DIR = ROOT_DIR / "docs"

DEFAULT_THRESHOLDS = {
    "low_max": 0.33,
    "moderate_max": 0.66,
}


@dataclass(frozen=True)
class FeatureSpec:
    """Metadata describing a single clinical/form input feature."""

    name: str
    display_name: str
    unit: str
    normal_range: str
    required: bool
    description: str
    min_valid: float | None = None
    max_valid: float | None = None


@dataclass(frozen=True)
class DiseaseConfig:
    """Dataset loader and feature schema for one disease model."""

    key: str
    display_name: str
    raw_filename: str
    target_col: str
    features: list[FeatureSpec]
    loader: Callable[[Path], pd.DataFrame]


def _load_diabetes(path: Path) -> pd.DataFrame:
    """Load Pima diabetes CSV and replace physiological zeros with NaN."""
    df = pd.read_csv(path, encoding="utf-8-sig")
    rename_map = {
        "Glucose": "glucose",
        "BMI": "bmi",
        "BloodPressure": "blood_pressure",
        "Age": "age",
        "Insulin": "insulin",
        "Pregnancies": "pregnancies",
        "Outcome": "target",
    }
    df = df.rename(columns=rename_map)
    selected = [
        "glucose",
        "bmi",
        "blood_pressure",
        "age",
        "insulin",
        "pregnancies",
        "target",
    ]
    df = df[selected].copy()

    for col in selected:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Zero is physiologically impossible for these biomarkers in Pima data
    for zero_as_nan in ("glucose", "blood_pressure", "bmi", "insulin"):
        df.loc[df[zero_as_nan] == 0, zero_as_nan] = np.nan

    df["target"] = df["target"].astype(int)
    return df


def _load_heart(path: Path) -> pd.DataFrame:
    """Load UCI Cleveland Heart CSV with realistic lab and intake features."""
    df = pd.read_csv(path, encoding="utf-8-sig")
    df.columns = [c.strip() for c in df.columns]
    rename_map = {
        "age": "age",
        "sex": "sex",
        "trestbps": "resting_bp",
        "chol": "cholesterol",
        "fbs": "fasting_blood_sugar",
        "cp": "chest_pain_type",
        "exang": "exercise_angina",
        "thalach": "max_heart_rate",
        "target": "target",
    }
    df = df.rename(columns=rename_map)
    selected = [
        "age",
        "sex",
        "resting_bp",
        "cholesterol",
        "fasting_blood_sugar",
        "chest_pain_type",
        "exercise_angina",
        "max_heart_rate",
        "target",
    ]
    df = df[selected].copy()
    df = df.replace("?", np.nan)
    for col in selected:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["target"] = (df["target"] > 0).astype(int)
    return df


def _load_kidney(path: Path) -> pd.DataFrame:
    """Load CKD CSV using standard blood/RFT/CBC + hypertension features."""
    df = pd.read_csv(path, encoding="utf-8-sig")
    df.columns = [c.strip() for c in df.columns]
    rename_map = {
        "Bp": "blood_pressure",
        "Bu": "blood_urea",
        "Sc": "serum_creatinine",
        "Sod": "sodium",
        "Pot": "potassium",
        "Hemo": "hemoglobin",
        "Htn": "hypertension",
        "Al": "urine_albumin",
        "Wbcc": "wbc_count",
        "Rbcc": "rbc_count",
        "Class": "target",
    }
    df = df.rename(columns=rename_map)
    selected = [
        "blood_pressure",
        "blood_urea",
        "serum_creatinine",
        "sodium",
        "potassium",
        "hemoglobin",
        "hypertension",
        "urine_albumin",
        "wbc_count",
        "rbc_count",
        "target",
    ]
    df = df[selected].copy()
    df = df.replace("?", np.nan)
    for col in selected:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Treat non-binary pre-imputed hypertension fractions (e.g. 0.37) as missing
    df.loc[~df["hypertension"].isin([0.0, 1.0]), "hypertension"] = np.nan
    df["target"] = df["target"].astype(int)
    return df


def _load_liver(path: Path) -> pd.DataFrame:
    """Load ILPD CSV and fix known positional header shift in raw file.

    In this CSV distribution, columns 4..9 are labeled:
        tot_proteins, albumin, ag_ratio, sgpt, sgot, alkphos
    while the actual UCI ILPD values in columns 4..9 are:
        alkphos (63-2110), sgpt (10-2000), sgot (10-4929),
        tot_proteins (2.7-9.6), albumin (0.9-5.5), ag_ratio (0.3-2.8)
    """
    raw_df = pd.read_csv(path, encoding="utf-8-sig")
    raw_df.columns = [c.strip() for c in raw_df.columns]
    raw_df = raw_df.replace("?", np.nan)

    # Read positionally to guarantee accurate clinical mapping
    df = pd.DataFrame(
        {
            "age": pd.to_numeric(raw_df.iloc[:, 0], errors="coerce"),
            "sex": (
                raw_df.iloc[:, 1]
                .astype(str)
                .str.strip()
                .str.lower()
                .map({"male": 1.0, "female": 0.0})
            ),
            "total_bilirubin": pd.to_numeric(raw_df.iloc[:, 2], errors="coerce"),
            "direct_bilirubin": pd.to_numeric(raw_df.iloc[:, 3], errors="coerce"),
            "alkaline_phosphatase": pd.to_numeric(raw_df.iloc[:, 4], errors="coerce"),
            "sgpt": pd.to_numeric(raw_df.iloc[:, 5], errors="coerce"),
            "sgot": pd.to_numeric(raw_df.iloc[:, 6], errors="coerce"),
            "total_proteins": pd.to_numeric(raw_df.iloc[:, 7], errors="coerce"),
            "albumin": pd.to_numeric(raw_df.iloc[:, 8], errors="coerce"),
            "ag_ratio": pd.to_numeric(raw_df.iloc[:, 9], errors="coerce"),
            # ILPD: 1 = liver patient (positive), 2 = healthy (negative)
            "target": (pd.to_numeric(raw_df.iloc[:, 10], errors="coerce") == 1).astype(int),
        }
    )
    return df


DISEASE_CONFIGS: dict[str, DiseaseConfig] = {
    "diabetes": DiseaseConfig(
        key="diabetes",
        display_name="Diabetes",
        raw_filename="diabetes (1).csv",
        target_col="target",
        loader=_load_diabetes,
        features=[
            FeatureSpec(
                "glucose",
                "Plasma Glucose",
                "mg/dL",
                "70 - 99 mg/dL (fasting)",
                True,
                "Sugar level in your blood.",
                30,
                600,
            ),
            FeatureSpec(
                "bmi",
                "Body Mass Index (BMI)",
                "kg/m²",
                "18.5 - 24.9 kg/m²",
                True,
                "Body weight relative to height.",
                10,
                80,
            ),
            FeatureSpec(
                "blood_pressure",
                "Diastolic Blood Pressure",
                "mmHg",
                "60 - 80 mmHg",
                True,
                "Lower blood pressure number when the heart rests.",
                30,
                160,
            ),
            FeatureSpec(
                "age",
                "Age",
                "years",
                "Adult screening (21+)",
                True,
                "Patient age in years.",
                1,
                120,
            ),
            FeatureSpec(
                "insulin",
                "Serum Insulin",
                "µU/mL",
                "2 - 25 µU/mL (fasting)",
                False,
                "Hormone that helps cells absorb sugar from blood.",
                0,
                1000,
            ),
            FeatureSpec(
                "pregnancies",
                "Pregnancies",
                "count",
                "0 - 17 (optional)",
                False,
                "Number of pregnancies (leave blank or 0 if not applicable).",
                0,
                20,
            ),
        ],
    ),
    "heart": DiseaseConfig(
        key="heart",
        display_name="Heart Disease",
        raw_filename="Heart_disease_cleveland_new 2.csv",
        target_col="target",
        loader=_load_heart,
        features=[
            FeatureSpec(
                "age",
                "Age",
                "years",
                "Adult screening",
                True,
                "Patient age in years.",
                1,
                120,
            ),
            FeatureSpec(
                "sex",
                "Biological Sex",
                "1=Male, 0=Female",
                "0 or 1",
                True,
                "Biological sex assigned for clinical reference.",
                0,
                1,
            ),
            FeatureSpec(
                "resting_bp",
                "Resting Systolic Blood Pressure",
                "mmHg",
                "90 - 120 mmHg",
                True,
                "Upper blood pressure number at rest.",
                60,
                250,
            ),
            FeatureSpec(
                "cholesterol",
                "Total Cholesterol",
                "mg/dL",
                "< 200 mg/dL",
                True,
                "Total cholesterol measured in a lipid profile.",
                80,
                650,
            ),
            FeatureSpec(
                "fasting_blood_sugar",
                "Fasting Blood Sugar > 120 mg/dL",
                "1=Yes, 0=No",
                "0 (<= 120 mg/dL)",
                True,
                "Whether fasting glucose exceeds 120 mg/dL.",
                0,
                1,
            ),
            FeatureSpec(
                "chest_pain_type",
                "Chest Pain Type",
                "0-3 scale",
                "0=Typical, 1=Atypical, 2=Non-anginal, 3=None",
                True,
                "Type of chest discomfort reported by the user.",
                0,
                3,
            ),
            FeatureSpec(
                "exercise_angina",
                "Exercise-Induced Chest Pain",
                "1=Yes, 0=No",
                "0 (No)",
                True,
                "Chest discomfort triggered by physical exertion.",
                0,
                1,
            ),
            FeatureSpec(
                "max_heart_rate",
                "Max Heart Rate Achieved",
                "bpm",
                "100 - 180 bpm (optional)",
                False,
                "Highest heart rate reached during exertion.",
                50,
                230,
            ),
        ],
    ),
    "kidney": DiseaseConfig(
        key="kidney",
        display_name="Kidney Disease",
        raw_filename="kidney_model.csv",
        target_col="target",
        loader=_load_kidney,
        features=[
            FeatureSpec(
                "blood_pressure",
                "Diastolic Blood Pressure",
                "mmHg",
                "60 - 80 mmHg",
                True,
                "Lower blood pressure number.",
                30,
                200,
            ),
            FeatureSpec(
                "blood_urea",
                "Blood Urea",
                "mg/dL",
                "15 - 45 mg/dL",
                True,
                "Waste compound filtered by the kidneys.",
                1,
                450,
            ),
            FeatureSpec(
                "serum_creatinine",
                "Serum Creatinine",
                "mg/dL",
                "0.6 - 1.3 mg/dL",
                True,
                "A waste product your kidneys filter from blood.",
                0.1,
                80,
            ),
            FeatureSpec(
                "sodium",
                "Serum Sodium",
                "mEq/L",
                "135 - 145 mEq/L",
                True,
                "Key electrolyte balancing body fluids.",
                100,
                180,
            ),
            FeatureSpec(
                "potassium",
                "Serum Potassium",
                "mEq/L",
                "3.5 - 5.1 mEq/L",
                True,
                "Electrolyte vital for heart and muscle function.",
                1.5,
                12,
            ),
            FeatureSpec(
                "hemoglobin",
                "Hemoglobin",
                "g/dL",
                "12.0 - 17.5 g/dL",
                True,
                "Oxygen-carrying protein in red blood cells.",
                2,
                22,
            ),
            FeatureSpec(
                "hypertension",
                "History of High Blood Pressure",
                "1=Yes, 0=No",
                "0 (No)",
                True,
                "Whether you have diagnosed high blood pressure.",
                0,
                1,
            ),
            FeatureSpec(
                "urine_albumin",
                "Urine Albumin",
                "0-5 dipstick",
                "0 (Normal)",
                False,
                "Protein leakage level seen in a urine dipstick test.",
                0,
                5,
            ),
            FeatureSpec(
                "wbc_count",
                "White Blood Cell Count",
                "cells/µL",
                "4000 - 11000 cells/µL",
                False,
                "Immune cells measured in a CBC report.",
                1000,
                40000,
            ),
            FeatureSpec(
                "rbc_count",
                "Red Blood Cell Count",
                "million/µL",
                "4.2 - 5.9 million/µL",
                False,
                "Red blood cells measured in a CBC report.",
                1.5,
                9,
            ),
        ],
    ),
    "liver": DiseaseConfig(
        key="liver",
        display_name="Liver Disease",
        raw_filename="Indian Liver Patient Dataset (ILPD).csv",
        target_col="target",
        loader=_load_liver,
        features=[
            FeatureSpec(
                "age",
                "Age",
                "years",
                "Adult screening",
                True,
                "Patient age in years.",
                1,
                120,
            ),
            FeatureSpec(
                "sex",
                "Biological Sex",
                "1=Male, 0=Female",
                "0 or 1",
                True,
                "Biological sex assigned for clinical reference.",
                0,
                1,
            ),
            FeatureSpec(
                "total_bilirubin",
                "Total Bilirubin",
                "mg/dL",
                "0.2 - 1.2 mg/dL",
                True,
                "Yellowish pigment processed by the liver.",
                0,
                100,
            ),
            FeatureSpec(
                "direct_bilirubin",
                "Direct Bilirubin",
                "mg/dL",
                "0.0 - 0.3 mg/dL",
                True,
                "Bilirubin already processed by liver cells.",
                0,
                50,
            ),
            FeatureSpec(
                "alkaline_phosphatase",
                "Alkaline Phosphatase (ALP)",
                "U/L",
                "44 - 147 U/L",
                True,
                "Enzyme linked to liver bile ducts and bone health.",
                10,
                3000,
            ),
            FeatureSpec(
                "sgpt",
                "SGPT / ALT",
                "U/L",
                "7 - 56 U/L",
                True,
                "Enzyme released when liver cells are stressed.",
                1,
                3000,
            ),
            FeatureSpec(
                "sgot",
                "SGOT / AST",
                "U/L",
                "10 - 40 U/L",
                True,
                "Enzyme found in liver and muscle tissue.",
                1,
                6000,
            ),
            FeatureSpec(
                "total_proteins",
                "Total Proteins",
                "g/dL",
                "6.0 - 8.3 g/dL",
                True,
                "Combined albumin and globulin protein levels in blood.",
                1,
                15,
            ),
            FeatureSpec(
                "albumin",
                "Serum Albumin",
                "g/dL",
                "3.5 - 5.0 g/dL",
                True,
                "Main protein produced by the liver.",
                0.5,
                8,
            ),
            FeatureSpec(
                "ag_ratio",
                "Albumin / Globulin Ratio",
                "ratio",
                "1.0 - 2.1",
                False,
                "Balance of albumin to globulin proteins.",
                0.1,
                5,
            ),
        ],
    ),
}


def build_candidate_pipelines(y_train: pd.Series) -> dict[str, Any]:
    """Create candidate sklearn/imblearn pipelines with zero data leakage."""
    pos_count = int((y_train == 1).sum())
    neg_count = int((y_train == 0).sum())
    scale_pos = neg_count / max(pos_count, 1)
    minority_ratio = min(pos_count, neg_count) / max(len(y_train), 1)
    use_smote = minority_ratio < 0.42

    candidates: dict[str, Any] = {}

    lr = LogisticRegression(
        max_iter=1000,
        class_weight="balanced",
        random_state=RANDOM_STATE,
    )
    rf = RandomForestClassifier(
        n_estimators=250,
        max_depth=6,
        min_samples_leaf=3,
        class_weight="balanced",
        random_state=RANDOM_STATE,
        n_jobs=-1,
    )
    xgb = XGBClassifier(
        n_estimators=200,
        max_depth=3,
        learning_rate=0.05,
        subsample=0.85,
        colsample_bytree=0.85,
        scale_pos_weight=scale_pos,
        eval_metric="logloss",
        random_state=RANDOM_STATE,
        n_jobs=1,
    )

    for name, clf in (
        ("logistic_regression", lr),
        ("random_forest", rf),
        ("xgboost", xgb),
    ):
        steps: list[tuple[str, Any]] = [
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
        if use_smote:
            steps.append(("smote", SMOTE(random_state=RANDOM_STATE)))
            steps.append(("classifier", clf))
            candidates[name] = ImbPipeline(steps)
        else:
            steps.append(("classifier", clf))
            candidates[name] = SkPipeline(steps)

    return candidates


def _extract_positive_shap(shap_vals: Any) -> np.ndarray:
    """Normalize SHAP output across versions/models to a 2D array (n_samples, n_features)."""
    if isinstance(shap_vals, list):
        # Older SHAP binary list [class0, class1]
        arr = np.asarray(shap_vals[1])
        return arr
    arr = np.asarray(shap_vals)
    if arr.ndim == 3:
        # SHAP >= 0.45 for RandomForest: (n_samples, n_features, 2)
        return arr[:, :, 1]
    return arr


def _build_shap_bundle(
    best_pipeline: Any,
    best_model_name: str,
    X_train: pd.DataFrame,
    feature_names: list[str],
) -> tuple[dict[str, Any], np.ndarray, np.ndarray]:
    """Fit an inference-ready preprocessor + SHAP explainer on X_train only."""
    # Fit a clean non-SMOTE preprocessor+classifier clone for SHAP attribution
    # (CalibratedClassifierCV uses the SMOTE pipeline for probabilities).
    fitted_pipe = clone(best_pipeline)
    fitted_pipe.fit(X_train, best_pipeline_y := None) if False else None
    raise RuntimeError("Should pass y_train")


def create_shap_bundle(
    best_pipeline: Any,
    best_model_name: str,
    X_train: pd.DataFrame,
    y_train: pd.Series,
    feature_names: list[str],
) -> tuple[dict[str, Any], Any, np.ndarray]:
    """Fit a SHAP explainer on transformed X_train and return bundle + processed X_train."""
    # Rebuild preprocessor (imputer + scaler) fit only on X_train
    preprocessor = SkPipeline(
        [
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    X_train_proc = preprocessor.fit_transform(X_train)

    # Fit classifier on resampled (if SMOTE present) or original X_train_proc
    clf = clone(best_pipeline.named_steps["classifier"])
    if "smote" in best_pipeline.named_steps:
        smote = clone(best_pipeline.named_steps["smote"])
        X_fit, y_fit = smote.fit_resample(X_train_proc, y_train)
    else:
        X_fit, y_fit = X_train_proc, y_train

    clf.fit(X_fit, y_fit)

    if best_model_name == "logistic_regression":
        explainer = shap.LinearExplainer(clf, X_train_proc)
    else:
        explainer = shap.TreeExplainer(clf)

    bundle = {
        "preprocessor": preprocessor,
        "explainer": explainer,
        "model_type": best_model_name,
        "features": feature_names,
    }
    return bundle, explainer, X_train_proc


def _save_confusion_matrix_plot(
    y_true: pd.Series,
    y_pred: np.ndarray,
    disease_display: str,
    model_name: str,
    out_path: Path,
) -> None:
    """Save held-out test confusion matrix plot."""
    cm = confusion_matrix(y_true, y_pred)
    fig, ax = plt.subplots(figsize=(5, 4))
    disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=["Low Risk", "At Risk"])
    disp.plot(ax=ax, cmap="Blues", colorbar=False)
    ax.set_title(f"{disease_display} ({model_name}) — Confusion Matrix")
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def _save_roc_curve_plot(
    y_true: pd.Series,
    roc_entries: dict[str, tuple[np.ndarray, float]],
    disease_display: str,
    out_path: Path,
) -> None:
    """Save ROC curve comparing all 3 calibrated candidate models."""
    fig, ax = plt.subplots(figsize=(6, 4.5))
    for name, (probs, auc_val) in roc_entries.items():
        fpr, tpr, _ = roc_curve(y_true, probs)
        ax.plot(fpr, tpr, label=f"{name} (AUC = {auc_val:.3f})", linewidth=2)
    ax.plot([0, 1], [0, 1], "k--", alpha=0.5, label="Random (AUC = 0.500)")
    ax.set_xlabel("False Positive Rate")
    ax.set_ylabel("True Positive Rate (Recall)")
    ax.set_title(f"{disease_display} — Calibrated ROC Curves (Test Set)")
    ax.legend(loc="lower right", fontsize=8)
    ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def _save_shap_summary_plot(
    explainer: Any,
    preprocessor: SkPipeline,
    X_test: pd.DataFrame,
    feature_names: list[str],
    disease_display: str,
    out_path: Path,
) -> None:
    """Save SHAP beeswarm summary plot on held-out test set."""
    X_test_proc = preprocessor.transform(X_test)
    raw_shap = explainer.shap_values(X_test_proc)
    shap_pos = _extract_positive_shap(raw_shap)

    fig = plt.figure(figsize=(8, 5))
    shap.summary_plot(
        shap_pos,
        features=X_test_proc,
        feature_names=feature_names,
        show=False,
        max_display=len(feature_names),
    )
    plt.title(f"{disease_display} — SHAP Feature Impact (Test Set)")
    plt.tight_layout()
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def _compute_metrics(y_true: pd.Series, y_prob: np.ndarray) -> dict[str, float]:
    """Compute classification and screening metrics at default 0.5 threshold."""
    y_pred = (y_prob >= 0.5).astype(int)
    return {
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "precision": round(float(precision_score(y_true, y_pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_true, y_pred, zero_division=0)), 4),
        "f1": round(float(f1_score(y_true, y_pred, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_true, y_prob)), 4),
    }


def train_disease(config: DiseaseConfig) -> dict[str, Any]:
    """Run full cleaning, CV comparison, calibration, SHAP, plots, and export for one disease."""
    raw_path = RAW_DATA_DIR / config.raw_filename
    df = config.loader(raw_path)

    # Persist cleaned dataset for transparency
    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(PROCESSED_DATA_DIR / f"{config.key}_clean.csv", index=False)

    feature_names = [f.name for f in config.features]
    X = df[feature_names]
    y = df[config.target_col]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=TEST_SIZE,
        stratify=y,
        random_state=RANDOM_STATE,
    )

    cv = StratifiedKFold(n_splits=CV_FOLDS, shuffle=True, random_state=RANDOM_STATE)
    candidates = build_candidate_pipelines(y_train)

    comparison_rows: list[dict[str, Any]] = []
    calibrated_models: dict[str, CalibratedClassifierCV] = {}
    roc_entries: dict[str, tuple[np.ndarray, float]] = {}

    for model_name, pipeline in candidates.items():
        cv_scores = cross_validate(
            pipeline,
            X_train,
            y_train,
            cv=cv,
            scoring=["roc_auc", "recall", "f1", "accuracy"],
            n_jobs=1,
        )
        cv_roc_auc = float(np.mean(cv_scores["test_roc_auc"]))
        cv_recall = float(np.mean(cv_scores["test_recall"]))
        cv_f1 = float(np.mean(cv_scores["test_f1"]))
        cv_acc = float(np.mean(cv_scores["test_accuracy"]))

        # Calibrate predicted probabilities via sigmoid (Platt scaling) with 5-fold CV
        calibrated = CalibratedClassifierCV(
            estimator=clone(pipeline),
            method="sigmoid",
            cv=CV_FOLDS,
        )
        calibrated.fit(X_train, y_train)
        test_probs = calibrated.predict_proba(X_test)[:, 1]
        test_metrics = _compute_metrics(y_test, test_probs)

        calibrated_models[model_name] = calibrated
        roc_entries[model_name] = (test_probs, test_metrics["roc_auc"])

        # Screening selection score balances discrimination (ROC-AUC) and sensitivity (Recall)
        selection_score = round(0.6 * cv_roc_auc + 0.4 * cv_recall, 4)
        comparison_rows.append(
            {
                "model": model_name,
                "cv_roc_auc": round(cv_roc_auc, 4),
                "cv_recall": round(cv_recall, 4),
                "cv_f1": round(cv_f1, 4),
                "cv_accuracy": round(cv_acc, 4),
                "selection_score": selection_score,
                **test_metrics,
            }
        )

    # Pick best model strictly using CV selection score (avoids test-set leakage)
    best_row = max(
        comparison_rows,
        key=lambda r: (r["selection_score"], r["cv_roc_auc"], r["cv_recall"]),
    )
    best_model_name = best_row["model"]
    best_calibrated_model = calibrated_models[best_model_name]
    best_pipeline = candidates[best_model_name]

    # Save calibrated model artifact
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)

    model_path = ARTIFACTS_DIR / f"{config.key}_model.joblib"
    joblib.dump(best_calibrated_model, model_path)

    # Create and save SHAP explainer bundle
    shap_bundle, explainer, _ = create_shap_bundle(
        best_pipeline,
        best_model_name,
        X_train,
        y_train,
        feature_names,
    )
    explainer_path = ARTIFACTS_DIR / f"{config.key}_explainer.joblib"
    joblib.dump(shap_bundle, explainer_path)

    # Save evaluation and explainability plots
    best_test_probs = roc_entries[best_model_name][0]
    best_test_preds = (best_test_probs >= 0.5).astype(int)

    cm_path = PLOTS_DIR / f"{config.key}_confusion_matrix.png"
    roc_path = PLOTS_DIR / f"{config.key}_roc_curve.png"
    shap_path = PLOTS_DIR / f"{config.key}_shap_summary.png"

    _save_confusion_matrix_plot(
        y_test,
        best_test_preds,
        config.display_name,
        best_model_name,
        cm_path,
    )
    _save_roc_curve_plot(y_test, roc_entries, config.display_name, roc_path)
    _save_shap_summary_plot(
        explainer,
        shap_bundle["preprocessor"],
        X_test,
        feature_names,
        config.display_name,
        shap_path,
    )

    # Build metadata JSON (feature defaults use training medians for safe inspection)
    train_medians = {
        col: round(float(X_train[col].median()), 4) for col in feature_names
    }
    meta = {
        "disease": config.key,
        "display_name": config.display_name,
        "best_model": best_model_name,
        "calibration_method": "sigmoid",
        "dataset_rows": int(len(df)),
        "train_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
        "positive_rate": round(float(y.mean()), 4),
        "thresholds": DEFAULT_THRESHOLDS,
        "required_features": [f.name for f in config.features if f.required],
        "optional_features": [f.name for f in config.features if not f.required],
        "features": [
            {
                "name": f.name,
                "display_name": f.display_name,
                "unit": f.unit,
                "normal_range": f.normal_range,
                "required": f.required,
                "description": f.description,
                "train_median": train_medians[f.name],
                "min_valid": f.min_valid,
                "max_valid": f.max_valid,
            }
            for f in config.features
        ],
        "metrics": {
            "best_test": {
                "accuracy": best_row["accuracy"],
                "precision": best_row["precision"],
                "recall": best_row["recall"],
                "f1": best_row["f1"],
                "roc_auc": best_row["roc_auc"],
                "cv_roc_auc": best_row["cv_roc_auc"],
                "cv_recall": best_row["cv_recall"],
            },
            "all_models": comparison_rows,
        },
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "disclaimer": "This is a screening aid, not a diagnosis.",
    }

    meta_path = ARTIFACTS_DIR / f"{config.key}_meta.json"
    meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")

    return meta


def write_model_report(all_metas: list[dict[str, Any]]) -> Path:
    """Generate /docs/MODEL_REPORT.md summarizing all 4 disease evaluations."""
    lines: list[str] = [
        "# MedRisk AI — Model Evaluation & Explainability Report",
        "",
        "> **Mandatory Disclaimer:** *This is a screening aid, not a diagnosis.*",
        "",
        "## Methodology",
        "- **Leakage Prevention:** Stratified 80/20 train-test split performed before any imputation, scaling, or resampling. Inside each 5-fold Stratified CV loop, `SimpleImputer(strategy=\"median\")`, `StandardScaler()`, and (when class minority ratio < 42%) `SMOTE` are fitted strictly on training folds.",
        "- **Candidate Models:** Logistic Regression (`class_weight=\"balanced\"`), Random Forest (`class_weight=\"balanced\"`), and XGBoost (`scale_pos_weight`).",
        "- **Probability Calibration:** Best and candidate models are calibrated using 5-fold `CalibratedClassifierCV(method=\"sigmoid\")` so predicted risk percentages align with observed probabilities.",
        "- **Model Selection Criterion:** Selected via 5-fold cross-validation using `0.6 × CV_ROC_AUC + 0.4 × CV_Recall` to prioritize high screening recall alongside discrimination.",
        "- **Risk Bands:** Low (`< 33%`), Moderate (`33% – 66%`), High (`> 66%`), configurable in each `{disease}_meta.json`.",
        "",
        "## Best Model Summary (Held-Out Test Set)",
        "",
        "| Disease | Best Model | Rows (Pos %) | Accuracy | Precision | **Recall** | F1 | ROC-AUC | CV ROC-AUC |",
        "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]

    for meta in all_metas:
        m = meta["metrics"]["best_test"]
        pos_pct = f"{meta['positive_rate'] * 100:.1f}%"
        lines.append(
            f"| {meta['display_name']} | `{meta['best_model']}` | "
            f"{meta['dataset_rows']} ({pos_pct}) | {m['accuracy']:.3f} | "
            f"{m['precision']:.3f} | **{m['recall']:.3f}** | {m['f1']:.3f} | "
            f"{m['roc_auc']:.3f} | {m['cv_roc_auc']:.3f} |"
        )

    lines.extend(["", "## Per-Disease Model Comparison", ""])

    for meta in all_metas:
        lines.extend(
            [
                f"### {meta['display_name']} (`{meta['disease']}`)",
                f"- **Selected Model:** `{meta['best_model']}` (calibrated with Platt scaling)",
                f"- **Required Features:** {', '.join(f'`{f}`' for f in meta['required_features'])}",
                f"- **Optional Features:** {', '.join(f'`{f}`' for f in meta['optional_features']) or 'None'}",
                f"- **Plots:** `backend/ml/artifacts/plots/{meta['disease']}_confusion_matrix.png`, "
                f"`{meta['disease']}_roc_curve.png`, `{meta['disease']}_shap_summary.png`",
                "",
                "| Model | CV ROC-AUC | CV Recall | Test Accuracy | Test Precision | Test Recall | Test F1 | Test ROC-AUC |",
                "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
            ]
        )
        for row in meta["metrics"]["all_models"]:
            lines.append(
                f"| `{row['model']}` | {row['cv_roc_auc']:.3f} | {row['cv_recall']:.3f} | "
                f"{row['accuracy']:.3f} | {row['precision']:.3f} | {row['recall']:.3f} | "
                f"{row['f1']:.3f} | {row['roc_auc']:.3f} |"
            )
        lines.append("")

    lines.extend(
        [
            "## Honest Limitations & Ethical Considerations",
            "1. **Small Public Benchmark Datasets:** Pima Diabetes (768 rows), UCI Heart Cleveland (303 rows), UCI CKD variant (400 rows), and ILPD Liver (583 rows) are small academic datasets with demographic and geographic biases (e.g., Pima women only, 1980s Cleveland cohort).",
            "2. **Pre-imputed CKD Variant:** `kidney_model.csv` contains previously mean-imputed values for missing electrolytes/blood counts in the source CSV, which can inflate apparent separation on benchmark splits compared to messy real-world lab PDFs.",
            "3. **Reduced Feature Set Trade-off:** Excluding invasive or specialized tests (e.g., coronary fluoroscopy, thalassemia scans, skinfold thickness) ensures real users can actually use the app, at the cost of slightly lower theoretical ceiling accuracy.",
            "4. **Not Clinically Validated:** None of these models have undergone prospective hospital validation or regulatory clearance. Output risk percentages are **screening estimates only** to encourage timely physician follow-up.",
            "",
        ]
    )

    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    report_path = DOCS_DIR / "MODEL_REPORT.md"
    report_path.write_text("\n".join(lines), encoding="utf-8")
    return report_path


def main() -> None:
    """Train all 4 disease models, save artifacts/plots, and generate docs/MODEL_REPORT.md."""
    all_metas: list[dict[str, Any]] = []
    for key, config in DISEASE_CONFIGS.items():
        print(f"[MedRisk ML] Training {config.display_name} ({key})...")
        meta = train_disease(config)
        all_metas.append(meta)
        m = meta["metrics"]["best_test"]
        print(
            f"  -> Best: {meta['best_model']} | "
            f"ROC-AUC={m['roc_auc']:.3f} | Recall={m['recall']:.3f} | "
            f"Precision={m['precision']:.3f} | F1={m['f1']:.3f} | Acc={m['accuracy']:.3f}"
        )

    report_path = write_model_report(all_metas)
    print(f"[MedRisk ML] Saved combined model report to {report_path}")


if __name__ == "__main__":
    main()
