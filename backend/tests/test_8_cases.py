"""Verification tests for the 8 clinical test cases, 4 trend PDFs, and Case 8 edge cases."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from app.schemas.assessment import BiomarkerValues
from app.services.ml_service import predict_all
from app.services.ocr_service import extract_lab_report
from app.services.recommendation import generate_preventive_plan

ROOT_DIR = Path(__file__).resolve().parents[2]
SAMPLE_DIR = ROOT_DIR / "sample_reports"


def test_expected_values_manifest_and_trend_pdfs_exist() -> None:
    """Confirm EXPECTED_VALUES.json covers all 8 cases (PDF+scan) and 4 trend PDFs."""
    manifest = json.loads((SAMPLE_DIR / "EXPECTED_VALUES.json").read_text(encoding="utf-8"))
    assert len(manifest) == 22
    for fname in manifest:
        assert (SAMPLE_DIR / fname).exists(), f"Missing generated file: {fname}"
    for trend_name in (
        "trend_1_jun_2026.pdf",
        "trend_2_aug_2026.pdf",
        "trend_3_oct_2026.pdf",
        "trend_4_dec_2026.pdf",
    ):
        assert trend_name in manifest


def test_case_5_two_column_kidney_plan_and_potassium_caution() -> None:
    """Case 5 two-column OCR scan predicts Kidney High with potassium caution + nephrologist."""
    ocr = extract_lab_report(SAMPLE_DIR / "case_5_kidney_high_scan.png")
    vals = dict(ocr["extracted_values"])
    assert vals["serum_creatinine"] == pytest.approx(3.2, abs=0.1)
    assert vals["potassium"] == pytest.approx(5.6, abs=0.1)
    vals.update({"age": 60, "sex": "Male", "hypertension": 1})

    res = predict_all(vals)
    assert res["predictions"]["kidney"]["level"] == "High"
    assert set(res["not_predicted"].keys()) == {"diabetes", "heart", "liver"}

    plan = generate_preventive_plan(res, vals, {"diet_type": "veg", "activity": "sedentary"})
    assert plan["diet_plan"]["potassium_caution"] is True
    specs = " ".join(s["specialist_en"] for s in plan["specialist_recommendations"])
    assert "Nephrologist" in specs


def test_case_6_plain_list_liver_plan_alcohol_and_hepatologist() -> None:
    """Case 6 plain-list OCR scan predicts Liver High with alcohol warning + hepatologist."""
    ocr = extract_lab_report(SAMPLE_DIR / "case_6_liver_high_scan.png")
    vals = dict(ocr["extracted_values"])
    assert vals["total_bilirubin"] == pytest.approx(3.4, abs=0.1)
    assert vals["sgot"] == pytest.approx(142.0, abs=2.0)
    vals.update({"age": 48, "sex": "Male"})

    res = predict_all(vals)
    assert res["predictions"]["liver"]["level"] == "High"

    plan = generate_preventive_plan(res, vals, {"alcohol": "regular", "diet_type": "non_veg"})
    avoid_text = " ".join(item["en"] for item in plan["diet_plan"]["avoid"]).lower()
    assert "alcohol" in avoid_text
    specs = " ".join(s["specialist_en"] for s in plan["specialist_recommendations"])
    assert "Hepatologist" in specs


def test_case_7_multi_risk_unified_plan() -> None:
    """Case 7 triggers multi-condition preventive guidance without contradictory meal plans."""
    ocr = extract_lab_report(SAMPLE_DIR / "case_7_multi_risk.pdf")
    vals = dict(ocr["extracted_values"])
    vals.update({"age": 55, "sex": "Male", "hypertension": 1, "chest_pain_type": 1, "exercise_angina": 0})
    # Include baseline electrolytes/hemoglobin for full 4-disease scoring check
    vals.update({"sodium": 137, "potassium": 4.7, "hemoglobin": 12.6, "alkaline_phosphatase": 140, "total_bilirubin": 1.4, "direct_bilirubin": 0.5, "total_proteins": 6.8, "albumin": 3.7})

    res = predict_all(vals)
    assert res["predictions"]["diabetes"]["level"] in {"Moderate", "High"}
    assert res["predictions"]["heart"]["level"] in {"Moderate", "High"}
    assert res["predictions"]["kidney"]["level"] in {"Moderate", "High"}

    plan = generate_preventive_plan(res, vals, {"diet_type": "veg", "activity": "light"})
    assert len(plan["diet_plan"]["eat_more"]) > 0
    assert "sample_meal_plan" in plan["diet_plan"]


def test_case_8_partial_and_impossible_creatinine_flagged() -> None:
    """Case 8 partial report reports missing diseases; creatinine=18 is flagged & rejected."""
    partial = extract_lab_report(SAMPLE_DIR / "case_8a_partial_report_scan.png")
    assert set(partial["extracted_values"].keys()) == {"glucose", "cholesterol"}
    assert set(partial["missing_required_by_disease"].keys()) == {
        "diabetes",
        "heart",
        "kidney",
        "liver",
    }

    pred = predict_all(partial["extracted_values"])
    assert pred["predictions"] == {}
    assert "missing_features" in pred["not_predicted"]["kidney"]

    wrong = extract_lab_report(SAMPLE_DIR / "case_8b_wrong_creatinine_scan.png")
    fields = {f["name"]: f for f in wrong["fields"]}
    assert fields["serum_creatinine"]["value"] == pytest.approx(18.0, abs=0.2)
    assert fields["serum_creatinine"]["needs_review"] is True

    with pytest.raises(ValidationError):
        BiomarkerValues(serum_creatinine=18.0)
