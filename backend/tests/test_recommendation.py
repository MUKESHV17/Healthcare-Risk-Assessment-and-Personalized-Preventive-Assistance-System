"""Unit tests for the rule-based bilingual preventive recommendation engine."""

from __future__ import annotations

from app.services.ml_service import predict_all
from app.services.recommendation import generate_preventive_plan, run_what_if


def test_young_veg_low_risk_profile() -> None:
    """28-year-old vegetarian with all-Low risk predictions gets routine Low-risk plan."""
    values = {
        "age": 28,
        "sex": 0,
        "glucose": 86,
        "bmi": 21.8,
        "blood_pressure": 72,
        "resting_bp": 112,
        "cholesterol": 162,
        "chest_pain_type": 3,
        "exercise_angina": 0,
        "max_heart_rate": 172,
        "blood_urea": 22,
        "serum_creatinine": 0.8,
        "sodium": 140,
        "potassium": 4.1,
        "hemoglobin": 14.6,
        "hypertension": 0,
        "urine_albumin": 0,
        "total_bilirubin": 0.6,
        "direct_bilirubin": 0.2,
        "alkaline_phosphatase": 78,
        "sgpt": 22,
        "sgot": 21,
        "total_proteins": 7.3,
        "albumin": 4.4,
    }
    preds = predict_all(values)
    # Force all-Low baseline to specifically assert the all-Low routine branch
    low_preds = {
        "predictions": {
            d: {**info, "probability": 0.12, "percentage": 12.0, "level": "Low"}
            for d, info in preds["predictions"].items()
        }
    }
    plan = generate_preventive_plan(
        low_preds,
        values,
        {"diet_type": "veg", "activity": "active", "smoking": "never", "alcohol": "none"},
        language="en",
        user_profile={"age": 28, "height_cm": 162, "weight_kg": 57},
    )

    assert plan["disclaimer"] == "This is a screening aid, not a diagnosis."
    assert plan["summary"]["en"] and plan["summary"]["ta"]
    assert plan["safety"]["consult_doctor_prominent"] is False
    assert plan["diet_plan"]["diet_type"] == "veg"
    assert plan["diet_plan"]["potassium_caution"] is False
    assert plan["activity_plan"]["intensity"] == "moderate"
    assert plan["specialist_recommendations"][0]["urgency"] == "routine"
    assert "General Physician" in plan["specialist_recommendations"][0]["specialist_en"]
    assert plan["lifestyle_targets"]["target_weight_range_kg"] is not None


def test_older_non_veg_high_diabetes_and_heart_profile() -> None:
    """55-year-old non-veg user with high diabetes + heart risk gets urgent tailored plan."""
    values = {
        "age": 55,
        "sex": 1,
        "glucose": 192,
        "bmi": 33.4,
        "blood_pressure": 92,
        "resting_bp": 162,
        "cholesterol": 286,
        "chest_pain_type": 1,
        "exercise_angina": 1,
        "max_heart_rate": 118,
    }
    preds = predict_all(values)
    assert preds["predictions"]["diabetes"]["level"] == "High"
    assert preds["predictions"]["heart"]["level"] in {"Moderate", "High"}

    plan = generate_preventive_plan(
        preds,
        values,
        {"diet_type": "non_veg", "activity": "sedentary", "smoking": "current", "alcohol": "occasional"},
        language="ta",
    )

    assert plan["safety"]["consult_doctor_prominent"] is True
    assert "consult a doctor" in plan["safety"]["primary_call_to_action_en"].lower()
    assert plan["diet_plan"]["diet_type"] == "non_veg"
    assert any("grilled/steamed fish" in v["en"].lower() for v in [plan["diet_plan"]["sample_meal_plan"]["lunch"]])
    assert any("white rice" in item["en"].lower() for item in plan["diet_plan"]["limit"])
    assert plan["activity_plan"]["intensity"] == "gentle_to_moderate"
    assert plan["lifestyle_targets"]["salt_limit"].startswith("< 4")

    specialists = {s["disease"]: s for s in plan["specialist_recommendations"]}
    assert "diabetes" in specialists
    assert "heart" in specialists
    assert specialists["diabetes"]["urgency"] == "urgent"
    assert "no_prescription_note_en" in plan["safety"]
    assert "mg" not in plan["safety"]["no_prescription_note_en"].lower()


def test_ckd_high_user_with_elevated_potassium() -> None:
    """CKD High-risk user with potassium >= 5.0 triggers potassium caution and Nephrologist."""
    values = {
        "age": 61,
        "blood_pressure": 96,
        "blood_urea": 94,
        "serum_creatinine": 4.1,
        "sodium": 132,
        "potassium": 5.5,
        "hemoglobin": 9.2,
        "hypertension": 1,
        "urine_albumin": 3,
    }
    preds = predict_all(values)
    assert preds["predictions"]["kidney"]["level"] == "High"

    plan = generate_preventive_plan(
        preds,
        values,
        {"diet_type": "veg", "activity": "light", "smoking": "never"},
    )

    assert plan["safety"]["consult_doctor_prominent"] is True
    assert plan["diet_plan"]["potassium_caution"] is True
    assert "coconut water" in plan["diet_plan"]["sample_meal_plan"]["mid_morning"]["en"].lower()
    assert any("potassium" in item["en"].lower() for item in plan["diet_plan"]["limit"])
    specialists = {s["disease"]: s for s in plan["specialist_recommendations"]}
    assert specialists["kidney"]["specialist_en"] == "Nephrologist"
    assert specialists["kidney"]["urgency"] == "urgent"


def test_what_if_helper_computes_before_and_after_deltas() -> None:
    """run_what_if should report lower diabetes risk when glucose and BMI improve."""
    base = {
        "age": 50,
        "sex": 1,
        "glucose": 176,
        "bmi": 33.0,
        "blood_pressure": 88,
    }
    res = run_what_if(base, {"glucose": 94, "bmi": 23.2})
    diabetes = res["diseases"]["diabetes"]
    assert diabetes["baseline_probability"] > diabetes["new_probability"]
    assert diabetes["delta_probability"] < 0
    assert diabetes["status"] == "improved"
    assert res["disclaimer"] == "This is a screening aid, not a diagnosis."
